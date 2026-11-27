"""
Random Password Generator (PyQt5)

Workflow:
    1. Take password length as input
    2. Include letters, numbers and symbols
    3. Generate a random password
    4. Display the generated password
    5. Allow the user to generate multiple passwords

Concepts used: random module (SystemRandom), string manipulation,
custom length, strong password support (guaranteed character mix + entropy meter).

Install:  pip install PyQt5
Run:      python password_generator.py
"""

import math
import random
import string
import sys

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QApplication,
    QCheckBox,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QSlider,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)


# --------------------------------------------------------------------------
# Logic layer (no UI code here, so it is easy to test or reuse)
# --------------------------------------------------------------------------
class PasswordGenerator:
    """Builds random passwords from selected character pools."""

    AMBIGUOUS = set("Il1O0o")
    DEFAULT_SYMBOLS = "!@#$%^&*()-_=+[]{};:,.<>?/~"

    def __init__(self):
        # SystemRandom pulls from the OS entropy source, which is what
        # you want for passwords (plain random.Random is predictable).
        self._rng = random.SystemRandom()

    def build_pools(self, upper, lower, digits, symbols,
                    exclude_ambiguous=False, symbol_set=None):
        """Return a list of character pools, one per enabled category."""
        pools = []
        if upper:
            pools.append(string.ascii_uppercase)
        if lower:
            pools.append(string.ascii_lowercase)
        if digits:
            pools.append(string.digits)
        if symbols:
            pools.append(symbol_set or self.DEFAULT_SYMBOLS)

        if exclude_ambiguous:
            pools = ["".join(c for c in pool if c not in self.AMBIGUOUS)
                     for pool in pools]
        return [p for p in pools if p]

    def generate(self, length, pools):
        """Generate one password with at least one char from every pool."""
        if not pools:
            raise ValueError("Select at least one character type.")
        if length < len(pools):
            raise ValueError(
                f"Length must be at least {len(pools)} for the chosen options."
            )

        # Guarantee one character from each selected category...
        chars = [self._rng.choice(pool) for pool in pools]

        # ...then fill the remaining slots from the combined pool.
        combined = "".join(pools)
        chars += [self._rng.choice(combined) for _ in range(length - len(chars))]

        # Shuffle so the guaranteed characters are not always at the start.
        self._rng.shuffle(chars)
        return "".join(chars)

    @staticmethod
    def entropy_bits(length, pools):
        """Rough entropy estimate: length * log2(size of the combined pool)."""
        pool_size = len(set("".join(pools)))
        return length * math.log2(pool_size) if pool_size > 1 else 0.0

    @staticmethod
    def rate(bits):
        """Map entropy to a (label, colour, percent) tuple."""
        if bits < 40:
            return "Weak", "#e5484d", 25
        if bits < 60:
            return "Fair", "#f5a524", 50
        if bits < 80:
            return "Strong", "#46a758", 75
        return "Very strong", "#2dd4bf", 100


# --------------------------------------------------------------------------
# UI layer
# --------------------------------------------------------------------------
class MainWindow(QMainWindow):
    MIN_LEN, MAX_LEN, DEFAULT_LEN = 4, 64, 16

    def __init__(self):
        super().__init__()
        self.generator = PasswordGenerator()
        self.setWindowTitle("Password Generator")
        self.setMinimumSize(760, 520)

        self._build_ui()
        self._apply_style()
        self._update_strength()
        self.generate_passwords()

    # ---------------------------------------------------------- building UI
    def _build_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        layout = QHBoxLayout(root)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(16)

        layout.addWidget(self._build_options_panel(), 4)
        layout.addWidget(self._build_results_panel(), 5)

        self.statusBar().showMessage("Ready")

    def _build_options_panel(self):
        box = QGroupBox("Options")
        v = QVBoxLayout(box)
        v.setSpacing(12)

        # Step 1: length (slider + spinbox kept in sync)
        v.addWidget(QLabel("Password length"))
        row = QHBoxLayout()
        self.length_slider = QSlider(Qt.Horizontal)
        self.length_slider.setRange(self.MIN_LEN, self.MAX_LEN)
        self.length_slider.setValue(self.DEFAULT_LEN)
        self.length_spin = QSpinBox()
        self.length_spin.setRange(self.MIN_LEN, self.MAX_LEN)
        self.length_spin.setValue(self.DEFAULT_LEN)
        self.length_slider.valueChanged.connect(self.length_spin.setValue)
        self.length_spin.valueChanged.connect(self.length_slider.setValue)
        self.length_spin.valueChanged.connect(self._update_strength)
        row.addWidget(self.length_slider, 1)
        row.addWidget(self.length_spin)
        v.addLayout(row)

        # Step 2: character types
        self.cb_upper = QCheckBox("Uppercase letters (A-Z)")
        self.cb_lower = QCheckBox("Lowercase letters (a-z)")
        self.cb_digits = QCheckBox("Numbers (0-9)")
        self.cb_symbols = QCheckBox("Symbols (!@#$...)")
        self.cb_ambiguous = QCheckBox("Exclude look-alike characters (Il1O0o)")
        for cb in (self.cb_upper, self.cb_lower, self.cb_digits, self.cb_symbols):
            cb.setChecked(True)
        for cb in (self.cb_upper, self.cb_lower, self.cb_digits,
                   self.cb_symbols, self.cb_ambiguous):
            cb.toggled.connect(self._update_strength)
            v.addWidget(cb)

        v.addWidget(QLabel("Custom symbol set (optional)"))
        self.symbol_edit = QLineEdit()
        self.symbol_edit.setPlaceholderText(PasswordGenerator.DEFAULT_SYMBOLS)
        self.symbol_edit.textChanged.connect(self._update_strength)
        v.addWidget(self.symbol_edit)

        # Step 5: multiple passwords
        v.addWidget(QLabel("How many passwords?"))
        self.count_spin = QSpinBox()
        self.count_spin.setRange(1, 50)
        self.count_spin.setValue(5)
        v.addWidget(self.count_spin)

        # Strength meter
        v.addWidget(QLabel("Estimated strength"))
        self.strength_bar = QProgressBar()
        self.strength_bar.setRange(0, 100)
        self.strength_bar.setTextVisible(True)
        v.addWidget(self.strength_bar)

        v.addStretch(1)

        self.generate_btn = QPushButton("Generate")
        self.generate_btn.setObjectName("primary")
        self.generate_btn.setCursor(Qt.PointingHandCursor)
        self.generate_btn.clicked.connect(self.generate_passwords)
        v.addWidget(self.generate_btn)
        return box

    def _build_results_panel(self):
        box = QGroupBox("Generated passwords")
        v = QVBoxLayout(box)

        # Step 4: display
        self.main_output = QLineEdit()
        self.main_output.setReadOnly(True)
        self.main_output.setObjectName("output")
        self.main_output.setAlignment(Qt.AlignCenter)
        self.main_output.setFont(QFont("Consolas", 14))
        v.addWidget(self.main_output)

        hint = QLabel("Double-click any password in the list to copy it.")
        hint.setObjectName("hint")
        v.addWidget(hint)

        self.results = QListWidget()
        self.results.setFont(QFont("Consolas", 11))
        self.results.itemDoubleClicked.connect(self._copy_item)
        self.results.currentItemChanged.connect(self._show_selected)
        v.addWidget(self.results, 1)

        buttons = QHBoxLayout()
        self.copy_btn = QPushButton("Copy selected")
        self.copy_btn.clicked.connect(self.copy_selected)
        self.save_btn = QPushButton("Save all...")
        self.save_btn.clicked.connect(self.save_all)
        self.clear_btn = QPushButton("Clear")
        self.clear_btn.clicked.connect(self.clear_results)
        for b in (self.copy_btn, self.save_btn, self.clear_btn):
            b.setCursor(Qt.PointingHandCursor)
            buttons.addWidget(b)
        v.addLayout(buttons)
        return box

    # --------------------------------------------------------------- helpers
    def _current_pools(self):
        custom = self.symbol_edit.text().strip()
        # Drop duplicate characters from a custom set but keep their order.
        custom = "".join(dict.fromkeys(custom)) or None
        return self.generator.build_pools(
            upper=self.cb_upper.isChecked(),
            lower=self.cb_lower.isChecked(),
            digits=self.cb_digits.isChecked(),
            symbols=self.cb_symbols.isChecked(),
            exclude_ambiguous=self.cb_ambiguous.isChecked(),
            symbol_set=custom,
        )

    def _update_strength(self):
        pools = self._current_pools()
        bits = self.generator.entropy_bits(self.length_spin.value(), pools)
        label, colour, percent = self.generator.rate(bits)
        self.strength_bar.setValue(percent if pools else 0)
        self.strength_bar.setFormat(
            f"{label}  ({bits:.0f} bits)" if pools else "Select a character type"
        )
        self.strength_bar.setStyleSheet(
            f"QProgressBar::chunk {{ background-color: {colour}; border-radius: 6px; }}"
        )

    def _set_status(self, text):
        self.statusBar().showMessage(text, 3000)

    # --------------------------------------------------------------- actions
    def generate_passwords(self):
        pools = self._current_pools()
        length = self.length_spin.value()
        try:
            passwords = [self.generator.generate(length, pools)
                         for _ in range(self.count_spin.value())]
        except ValueError as err:
            QMessageBox.warning(self, "Cannot generate", str(err))
            return

        self.results.clear()
        for pw in passwords:
            self.results.addItem(QListWidgetItem(pw))
        self.results.setCurrentRow(0)
        self._set_status(f"Generated {len(passwords)} password(s)")

    def _show_selected(self, current, _previous):
        self.main_output.setText(current.text() if current else "")

    def _copy_text(self, text):
        if not text:
            return
        QApplication.clipboard().setText(text)
        self._set_status("Copied to clipboard")

    def _copy_item(self, item):
        self._copy_text(item.text())

    def copy_selected(self):
        self._copy_text(self.main_output.text())

    def save_all(self):
        if self.results.count() == 0:
            self._set_status("Nothing to save")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save passwords", "passwords.txt", "Text files (*.txt)"
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("\n".join(self.results.item(i).text()
                                   for i in range(self.results.count())))
        except OSError as err:
            QMessageBox.critical(self, "Save failed", str(err))
            return
        self._set_status(f"Saved to {path}")

    def clear_results(self):
        self.results.clear()
        self.main_output.clear()

    # ----------------------------------------------------------------- style
    def _apply_style(self):
        self.setStyleSheet("""
            QMainWindow, QWidget { background: #14161b; color: #e6e8ee; font-size: 13px; }
            QGroupBox {
                border: 1px solid #2a2e38; border-radius: 10px;
                margin-top: 14px; padding: 14px; font-weight: 600;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 14px; padding: 0 6px; }
            QLabel#hint { color: #8a90a0; font-size: 12px; font-weight: 400; }
            QLineEdit, QSpinBox, QListWidget {
                background: #1c1f26; border: 1px solid #2a2e38;
                border-radius: 8px; padding: 6px 8px;
            }
            QLineEdit#output { font-size: 16px; padding: 12px; color: #7dd3fc; }
            QListWidget::item { padding: 6px; }
            QListWidget::item:selected { background: #2563eb; color: white; border-radius: 6px; }
            QPushButton {
                background: #232733; border: 1px solid #2f3442;
                border-radius: 8px; padding: 8px 14px;
            }
            QPushButton:hover { background: #2c3140; }
            QPushButton#primary {
                background: #2563eb; border: none; font-weight: 700; padding: 11px;
            }
            QPushButton#primary:hover { background: #3b74f0; }
            QSlider::groove:horizontal { height: 6px; background: #2a2e38; border-radius: 3px; }
            QSlider::handle:horizontal {
                background: #2563eb; width: 16px; margin: -6px 0; border-radius: 8px;
            }
            QSlider::sub-page:horizontal { background: #2563eb; border-radius: 3px; }
            QProgressBar {
                background: #1c1f26; border: 1px solid #2a2e38;
                border-radius: 8px; text-align: center; height: 18px;
            }
            QCheckBox::indicator { width: 16px; height: 16px; }
        """)


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
