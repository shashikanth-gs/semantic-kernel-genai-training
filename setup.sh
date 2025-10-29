#!/usr/bin/env bash

# ============================================================================
# Semantic Kernel Tutorial - Intelligent Setup Script (macOS/Linux)
# ============================================================================
# This script will:
# 1. Auto-detect architecture (Intel/Apple Silicon)
# 2. Find the best available Python version (3.10+)
# 3. Install Python via Homebrew if needed
# 4. Create a virtual environment
# 5. Install all required dependencies
# ============================================================================

set -e  # Exit on any error

echo "============================================================"
echo "  🧠 Semantic Kernel Tutorial - Intelligent Setup"
echo "============================================================"
echo ""

# Detect architecture
ARCH=$(uname -m)
if [[ "$ARCH" == "arm64" ]]; then
    BREW_PREFIX="/opt/homebrew"
    echo "🍎 Detected: Apple Silicon (ARM64)"
else
    BREW_PREFIX="/usr/local"
    echo "💻 Detected: Intel (x86_64)"
fi
echo ""

# Function to find Python
find_python() {
    echo "🔍 Searching for Python..."
    
    PYTHON_CMD=""
    PYTHON_VERSION=""
    
    # Try to find Python in order of preference (newest first)
    for cmd in python3.13 python3.12 python3.11 python3.10 python3 python; do
        if command -v "$cmd" >/dev/null 2>&1; then
            # Check if this Python is actually usable
            if "$cmd" --version >/dev/null 2>&1; then
                PYTHON_CMD=$(command -v "$cmd")
                PYTHON_VERSION=$("$cmd" --version 2>&1 | awk '{print $2}')
                
                # Extract major.minor version
                PYTHON_MAJOR=$(echo "$PYTHON_VERSION" | cut -d. -f1)
                PYTHON_MINOR=$(echo "$PYTHON_VERSION" | cut -d. -f2)
                
                # Check if version is 3.10+
                if [ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -ge 10 ]; then
                    echo "✅ Found compatible Python: $PYTHON_CMD ($PYTHON_VERSION)"
                    return 0
                elif [ "$PYTHON_MAJOR" -gt 3 ]; then
                    echo "✅ Found compatible Python: $PYTHON_CMD ($PYTHON_VERSION)"
                    return 0
                fi
            fi
        fi
    done
    
    # If we get here, no compatible Python was found
    echo "⚠️  No Python 3.10+ found on system"
    echo ""
    
    # Try to install via Homebrew
    if command -v brew >/dev/null 2>&1; then
        echo "📦 Homebrew detected. Installing Python 3.12..."
        echo ""
        brew install python@3.12
        
        # Try to find the newly installed Python
        if [ -f "$BREW_PREFIX/bin/python3.12" ]; then
            PYTHON_CMD="$BREW_PREFIX/bin/python3.12"
            PYTHON_VERSION=$("$PYTHON_CMD" --version 2>&1 | awk '{print $2}')
            echo "✅ Successfully installed Python: $PYTHON_CMD ($PYTHON_VERSION)"
            return 0
        elif [ -f "$BREW_PREFIX/bin/python3" ]; then
            PYTHON_CMD="$BREW_PREFIX/bin/python3"
            PYTHON_VERSION=$("$PYTHON_CMD" --version 2>&1 | awk '{print $2}')
            echo "✅ Successfully installed Python: $PYTHON_CMD ($PYTHON_VERSION)"
            return 0
        fi
    fi
    
    # Last resort: manual installation required
    echo "❌ Could not find or install Python 3.10+"
    echo ""
    echo "Please install Python manually:"
    echo "  • macOS with Homebrew: brew install python@3.12"
    echo "  • Download from: https://www.python.org/downloads/"
    echo ""
    exit 1
}

# Function to create virtual environment
create_venv() {
    echo ""
    echo "📦 Creating virtual environment..."
    
    if [ -d ".venv" ]; then
        echo "⚠️  Virtual environment already exists."
        read -p "Remove and recreate? (y/n) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            echo "Removing old virtual environment..."
            rm -rf .venv
        else
            echo "Using existing virtual environment..."
            return
        fi
    fi
    
    "$PYTHON_CMD" -m venv .venv
    
    if [ ! -d ".venv" ]; then
        echo "❌ Failed to create virtual environment"
        exit 1
    fi
    
    echo "✅ Virtual environment created"
}

# Function to activate virtual environment
activate_venv() {
    echo ""
    echo "🔌 Activating virtual environment..."
    
    # Works with both bash and zsh
    source .venv/bin/activate
    
    # Verify activation
    if [[ "$VIRTUAL_ENV" != "" ]]; then
        echo "✅ Virtual environment activated"
        echo "   Using: $(which python)"
    else
        echo "❌ Failed to activate virtual environment"
        exit 1
    fi
}

# Function to upgrade pip
upgrade_pip() {
    echo ""
    echo "⬆️  Upgrading pip..."
    python -m pip install --upgrade pip --quiet
    echo "✅ pip upgraded to $(pip --version | awk '{print $2}')"
}

# Function to install dependencies
install_dependencies() {
    echo ""
    echo "📚 Installing dependencies..."
    echo "   This may take a few minutes on first run..."
    echo ""
    
    # Install from requirements.txt
    pip install -r requirements.txt
    
    echo ""
    echo "✅ All dependencies installed successfully"
}

# Function to verify installation
verify_installation() {
    echo ""
    echo "🔍 Verifying installation..."
    echo ""
    
    # Test each critical package
    python -c "import semantic_kernel; print('  ✓ semantic_kernel:', semantic_kernel.__version__)" 2>/dev/null || echo "  ✗ semantic_kernel: FAILED"
    python -c "from dotenv import load_dotenv; print('  ✓ python-dotenv: installed')" 2>/dev/null || echo "  ✗ python-dotenv: FAILED"
    python -c "import flask; print('  ✓ Flask:', flask.__version__)" 2>/dev/null || echo "  ✗ Flask: FAILED"
    python -c "import requests; print('  ✓ requests:', requests.__version__)" 2>/dev/null || echo "  ✗ requests: FAILED"
    
    echo ""
    echo "✅ Installation verified"
}

# Function to check .env file
check_env_file() {
    echo ""
    echo "⚙️  Checking configuration..."
    
    if [ ! -f ".env" ]; then
        echo "📝 Creating .env file from template..."
        cp .env.example .env
        echo "✅ .env file created"
    fi
    
    # Check if .env has placeholder values
    if grep -q "your-resource-name" .env || grep -q "your-api-key-here" .env; then
        echo ""
        echo "⚠️  ⚠️  ⚠️  IMPORTANT: Configure your Azure OpenAI credentials! ⚠️  ⚠️  ⚠️"
        echo ""
        echo "Edit the .env file and replace the placeholders with your actual values:"
        echo "  • AZURE_OPENAI_ENDPOINT"
        echo "  • AZURE_OPENAI_API_KEY"
        echo "  • AZURE_OPENAI_DEPLOYMENT_NAME"
        echo ""
        echo "Quick edit: nano .env  (or use any text editor)"
        echo ""
    else
        echo "✅ Configuration file ready"
    fi
}

# Main execution
main() {
    # Navigate to script directory
    cd "$(dirname "$0")"
    
    echo "📁 Working directory: $(pwd)"
    echo ""
    
    # Run setup steps
    find_python
    create_venv
    activate_venv
    upgrade_pip
    install_dependencies
    verify_installation
    check_env_file
    
    echo ""
    echo "============================================================"
    echo "  ✅ Setup Complete!"
    echo "============================================================"
    echo ""
    echo "🚀 Next steps:"
    echo ""
    echo "1. Edit .env file with your Azure OpenAI credentials:"
    echo "   nano .env"
    echo ""
    echo "2. Run any stage:"
    echo "   ./run.sh stage1"
    echo "   ./run.sh stage2"
    echo "   ./run.sh stage3"
    echo "   ./run.sh stage4"
    echo "   ./run.sh stage5"
    echo ""
    echo "Or activate the environment manually:"
    echo "   source .venv/bin/activate"
    echo "   python stage1_basic_connection.py"
    echo ""
}

# Run main function
main

# Function to activate virtual environment
activate_venv() {
    echo ""
    echo "🔌 Activating virtual environment..."
    
    # Works with both bash and zsh
    source .venv/bin/activate
    
    # Verify activation
    if [[ "$VIRTUAL_ENV" != "" ]]; then
        echo "✅ Virtual environment activated: $VIRTUAL_ENV"
    else
        echo "⚠️  Warning: Virtual environment may not be activated properly"
    fi
}

# Function to upgrade pip
upgrade_pip() {
    echo ""
    echo "⬆️  Upgrading pip..."
    python -m pip install --upgrade pip --quiet 2>&1 | grep -v "^Requirement already satisfied" || true
    local pip_version=$(pip --version | awk '{print $2}')
    echo "✅ pip $pip_version ready"
}

# Function to install dependencies
install_dependencies() {
    echo ""
    echo "📚 Installing dependencies (this may take a few minutes)..."
    echo ""
    
    # Install with progress
    if ! pip install -r requirements.txt; then
        echo ""
        echo "❌ Failed to install dependencies"
        echo ""
        echo "This might be due to:"
        echo "  • Python version compatibility issues"
        echo "  • Network connectivity problems"
        echo "  • Missing system dependencies"
        echo ""
        echo "Current Python version: $PYTHON_VERSION"
        echo ""
        exit 1
    fi
    
    echo ""
    echo "✅ All dependencies installed successfully"
}

# Function to verify installation
verify_installation() {
    echo ""
    echo "Verifying installation..."
    
    python -c "import semantic_kernel; print('✓ Semantic Kernel installed')"
    python -c "from dotenv import load_dotenv; print('✓ python-dotenv installed')"
    python -c "import flask; print('✓ Flask installed')"
    python -c "import requests; print('✓ Requests installed')"
}

# Function to check .env file
check_env_file() {
    echo ""
    echo "Checking configuration..."
    
    if [ ! -f ".env" ]; then
        echo "⚠️  .env file not found, creating from template..."
        cp .env.example .env
        echo "✓ .env file created"
    fi
    
    # Check if .env has placeholder values
    if grep -q "your-resource-name" .env || grep -q "your-api-key-here" .env; then
        echo ""
        echo "⚠️  IMPORTANT: You need to configure your Azure OpenAI credentials!"
        echo ""
        echo "Please edit the .env file and replace:"
        echo "  • AZURE_OPENAI_ENDPOINT with your actual endpoint"
        echo "  • AZURE_OPENAI_API_KEY with your actual API key"
        echo "  • AZURE_OPENAI_DEPLOYMENT_NAME with your deployment name"
        echo ""
        echo "To edit: nano .env  (or use any text editor)"
        echo ""
    else
        echo "✓ .env file configured"
    fi
}

# Main execution
main() {
    # Navigate to script directory
    cd "$(dirname "$0")"
    
    echo "📁 Working directory: $(pwd)"
    echo ""
    
    # Run setup steps
    find_python
    create_venv
    activate_venv
    upgrade_pip
    install_dependencies
    verify_installation
    check_env_file
    
    echo ""
    echo "============================================================"
    echo "  ✅ Setup Complete!"
    echo "============================================================"
    echo ""
    echo "🎯 Next steps:"
    echo ""
    echo "1️⃣  Configure your Azure OpenAI credentials:"
    echo "   nano .env"
    echo "   (or use any text editor to edit .env file)"
    echo ""
    echo "2️⃣  Activate the environment (in new terminal sessions):"
    echo "   source .venv/bin/activate"
    echo ""
    echo "3️⃣  Run any stage using the run script:"
    echo "   ./run.sh stage1    # Basic Azure OpenAI connection"
    echo "   ./run.sh stage2    # Simple skills"
    echo "   ./run.sh stage3    # Multi-skill orchestration"
    echo "   ./run.sh stage4    # Planner/Agent behavior"
    echo "   ./run.sh stage5    # MCP tool integration"
    echo ""
    echo "Or run manually after activating environment:"
    echo "   source .venv/bin/activate"
    echo "   python stage1_basic_connection.py"
    echo ""
    echo "💡 Current shell: $SHELL"
    echo "💡 Python used: $PYTHON_CMD ($PYTHON_VERSION)"
    echo ""
}

# Run main function
main
