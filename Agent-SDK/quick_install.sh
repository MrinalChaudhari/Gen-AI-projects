#!/bin/bash
# Quick installation script for Python 3.10+ on macOS

echo "Step 1: Installing Homebrew (if not already installed)..."
if ! command -v brew &> /dev/null; then
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
else
    echo "Homebrew is already installed."
fi

echo ""
echo "Step 2: Installing Python 3.11..."
brew install python@3.11

echo ""
echo "Step 3: Verifying installation..."
python3.11 --version

echo ""
echo "Step 4: Creating virtual environment..."
cd "$(dirname "$0")"
python3.11 -m venv venv310
source venv310/bin/activate

echo ""
echo "Step 5: Upgrading pip..."
pip install --upgrade pip

echo ""
echo "Step 6: Installing required packages..."
pip install jupyter openai-agents python-dotenv ipykernel

echo ""
echo "Step 7: Adding Python 3.11 kernel to Jupyter..."
python -m ipykernel install --user --name python311 --display-name "Python 3.11"

echo ""
echo "✅ Installation complete!"
echo ""
echo "Next steps:"
echo "1. Restart your Jupyter Notebook"
echo "2. Go to Kernel → Change Kernel → Select 'Python 3.11'"
echo "3. Update your first cell to remove 'eval_type_backport' from pip install"
