# Python Poetry Setup & Usage Guide (Ubuntu Linux)

**Poetry** is a modern dependency management and packaging tool for Python. This guide covers installing Poetry on Ubuntu, initializing projects, managing dependencies, and working with `requirements.txt` files.

---

## 1. Prerequisites

Ensure `curl` and Python 3 (along with `venv` and `pip`) are installed on your Ubuntu system:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip curl
```

---

## 2. Install Poetry

Use the official installer script to install Poetry isolated from your system Python packages:

```bash
curl -sSL https://install.python-poetry.org | python3 -
```

---

## 3. Add Poetry to your PATH

Add Poetry's binary directory to your shell configuration (`~/.bashrc`), reload it, and verify the installation:

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc

poetry --version
```

---

## 4. Recommended Configuration (Optional)

Create virtual environments inside your project directory (`.venv`) instead of the central cache folder (recommended for VS Code and PyCharm auto-detection):

```bash
poetry config virtualenvs.in-project true
```

---

## 5. Initialize Poetry in a Project

Navigate to your project directory and run the interactive setup:

```bash
cd /path/to/your-project
poetry init
```

Follow the interactive prompts to set your package name, version, description, Python compatibility, and dependencies.

*(Note: If you are using Poetry strictly for dependency management in an application rather than building a distributable Python package, add `package-mode = false` under `[tool.poetry]` in your `pyproject.toml`.)*

---

## 6. Install Packages by Name

Install standard (production) dependencies:

```bash
poetry add requests pandas fastapi
```

Install specific versions or version constraints:

```bash
poetry add "django>=4.2,<5.0"
poetry add numpy==1.26.4
```

Install development-only dependencies (e.g., linters, formatters, test runners):

```bash
poetry add --group dev pytest black ruff
```

---

## 7. Install Packages from a `requirements.txt` File

Import packages from a clean `requirements.txt` file:

```bash
poetry add $(cat requirements.txt)
```

If your `requirements.txt` contains comments (`#`) or blank lines, filter them out first:

```bash
grep -vE '^\s*#|^\s*$' requirements.txt | xargs poetry add
```

---

## 8. Other Essential Commands

| Task | Command |
| :--- | :--- |
| **Install all dependencies** from `pyproject.toml` / `poetry.lock` | `poetry install` |
| **Install only production dependencies** (skip `dev` group) | `poetry install --without dev` |
| **Run a script or command** inside Poetry's virtual environment | `poetry run python main.py` |
| **Activate the virtual environment** shell | `eval $(poetry env activate)` *(Poetry 2.0+)* or `poetry shell` *(Poetry 1.x)* |
| **Update all packages** to latest allowed versions | `poetry update` |
| **Remove a package** | `poetry remove requests` |
| **List installed packages** | `poetry show` |
| **Export to `requirements.txt`** | `poetry self add poetry-plugin-export` <br> `poetry export -f requirements.txt --output requirements.txt --without-hashes` |

---

## 9. Updating & Uninstalling Poetry

* **Update Poetry to the latest version:**
  ```bash
  poetry self update
  ```
* **Uninstall Poetry:**
  ```bash
  curl -sSL https://install.python-poetry.org | python3 - --uninstall
  ```