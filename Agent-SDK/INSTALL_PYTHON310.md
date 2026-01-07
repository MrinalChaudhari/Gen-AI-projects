# How to Install and Use Python 3.10+ for Jupyter Notebook

## Option 1: Using Homebrew (Recommended)

### Step 1: Install Homebrew (if not already installed)
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### Step 2: Install Python 3.10+
```bash
brew install python@3.10
# or for newer version:
brew install python@3.11
# or:
brew install python@3.12
```

### Step 3: Verify installation
```bash
python3.10 --version
```

### Step 4: Create a virtual environment with Python 3.10
```bash
cd /Users/mrinalchaudhari/projects/GEN_AI_Projects/Agent-SDK
python3.10 -m venv venv310
source venv310/bin/activate
```

### Step 5: Install required packages
```bash
pip install --upgrade pip
pip install jupyter openai-agents python-dotenv
```

### Step 6: Add Python 3.10 kernel to Jupyter
```bash
python -m ipykernel install --user --name python310 --display-name "Python 3.10"
```

### Step 7: In Jupyter Notebook
1. Go to Kernel → Change Kernel → Select "Python 3.10"

---

## Option 2: Using Official Python Installer

### Step 1: Download Python 3.10+ from python.org
Visit: https://www.python.org/downloads/
Download and install Python 3.10 or newer

### Step 2: After installation, create virtual environment
```bash
cd /Users/mrinalchaudhari/projects/GEN_AI_Projects/Agent-SDK
/usr/local/bin/python3.10 -m venv venv310
source venv310/bin/activate
```

### Step 3-6: Follow same steps as Option 1 (Steps 5-7)

---

## Option 3: Using pyenv (For Managing Multiple Python Versions)

### Step 1: Install pyenv
```bash
# Install Homebrew first, then:
brew install pyenv
```

### Step 2: Add to shell profile (~/.zshrc or ~/.bash_profile)
```bash
echo 'export PYENV_ROOT="$HOME/.pyenv"' >> ~/.zshrc
echo 'command -v pyenv >/dev/null || export PATH="$PYENV_ROOT/bin:$PATH"' >> ~/.zshrc
echo 'eval "$(pyenv init -)"' >> ~/.zshrc
source ~/.zshrc
```

### Step 3: Install Python 3.10
```bash
pyenv install 3.10.13
pyenv global 3.10.13  # or use pyenv local 3.10.13 for this project only
```

### Step 4: Create virtual environment and follow Option 1 Steps 5-7

---

## Quick Check Commands

After installation, verify:
```bash
python3.10 --version  # Should show Python 3.10.x
which python3.10      # Should show path to Python 3.10
```

---

## After Installing Python 3.10+

Once you have Python 3.10+ installed and configured as your Jupyter kernel:

1. **Restart Jupyter Notebook**
2. **Select the Python 3.10 kernel** from Kernel → Change Kernel
3. **You can remove `eval_type_backport`** from your pip install command since Python 3.10+ natively supports the `|` union syntax

Example updated install cell:
```python
%pip install openai-agents python-dotenv -qU
```
