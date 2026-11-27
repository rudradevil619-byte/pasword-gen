# 🔐 Password Generator (PyQt5)

A desktop password generator built with **Python** and **PyQt5**. Choose a length, pick the character types you want, and generate one or many strong random passwords in a clean dark-themed interface.

<!-- Add a screenshot here once you have one:
![App screenshot](screenshot.png)
-->

## ✨ Features

- **Custom length:** 4 to 64 characters, using a slider and a spin box that stay in sync
- **Character types:** uppercase, lowercase, numbers and symbols
- **Custom symbol set:** use only the symbols you want (handy for sites with symbol restrictions)
- **Exclude look-alike characters:** removes `I l 1 O 0 o` to avoid confusion
- **Guaranteed mix:** every selected character type appears at least once in each password
- **Multiple passwords:** generate 1 to 50 passwords at once
- **Strength meter:** live entropy estimate (Weak / Fair / Strong / Very strong)
- **Copy to clipboard:** use the button or double-click any password in the list
- **Save to file:** export all generated passwords to a `.txt` file
- **Input validation:** clear warnings for invalid combinations

## 🧰 Requirements

- Python 3.8 or newer
- PyQt5

## 🚀 Installation

```bash
# Clone the repository
git clone https://github.com/rudradevil619-byte/pasword-gen.git
cd pasword-gen

# (Optional) create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# Install the dependency
pip install PyQt5
```

## ▶️ Usage

```bash
python password_generator.py
```

1. Set the **password length** with the slider or the spin box.
2. Tick the **character types** to include (letters, numbers, symbols).
3. Optionally enter a **custom symbol set** or exclude look-alike characters.
4. Choose **how many passwords** to generate.
5. Click **Generate**. The selected password appears in the large display box, and all results are listed below.
6. Use **Copy selected**, **Save all...** or **Clear** as needed.

## 🧠 How It Works

1. Takes the password length from the user.
2. Builds one character pool for each selected type (letters, numbers, symbols).
3. Picks one random character from every pool, so each selected type is guaranteed to appear.
4. Fills the remaining length from the combined pool.
5. Shuffles the characters so the guaranteed ones aren't always at the start.
6. Displays the result and lets you repeat the process for multiple passwords.

**Strength estimate:** `entropy (bits) = length × log2(pool size)`

| Entropy | Rating |
|---------|--------|
| < 40 bits | Weak |
| 40 to 59 bits | Fair |
| 60 to 79 bits | Strong |
| 80+ bits | Very strong |

## 🔒 Security Notes

- Passwords are generated with `random.SystemRandom()`, which uses the operating system's secure entropy source. This is far safer for passwords than the default `random` generator.
- Passwords are generated locally. Nothing is sent over the network.
- Saved `.txt` files are plain text, so store them somewhere safe or use a proper password manager.

## 📁 Project Structure

```
pasword-gen/
├── password_generator.py   # Application (logic + PyQt5 UI)
└── README.md
```

The code is split into two layers:

- `PasswordGenerator`: pure logic (pool building, generation, entropy, rating)
- `MainWindow`: PyQt5 interface that calls the generator

## 🛠️ Built With

- [Python](https://www.python.org/)
- [PyQt5](https://pypi.org/project/PyQt5/)
- Python standard library: `random`, `string`, `math`

## 🗺️ Roadmap

- [ ] Password history tab
- [ ] Pronounceable / passphrase mode
- [ ] Auto-clear clipboard after a few seconds
- [ ] Light theme toggle

## 🤝 Contributing

Suggestions and pull requests are welcome. Fork the repo, create a branch, make your changes and open a PR.

## 👤 Author

**rudradevil619-byte**: [GitHub](https://github.com/rudradevil619-byte)
