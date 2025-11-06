#!/bin/bash

# US Visa Slot Monitor - Setup Script
# This script helps set up the visa slot monitoring tool

set -e

echo "======================================"
echo "US Visa Slot Monitor - Setup"
echo "======================================"
echo ""

# Check Python version
echo "Checking Python installation..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "✓ Found: $PYTHON_VERSION"
else
    echo "✗ Python 3 is not installed"
    echo "Please install Python 3.7 or higher from https://www.python.org/downloads/"
    exit 1
fi

# Check pip
echo ""
echo "Checking pip installation..."
if command -v pip3 &> /dev/null; then
    PIP_VERSION=$(pip3 --version)
    echo "✓ Found: $PIP_VERSION"
else
    echo "✗ pip3 is not installed"
    echo "Installing pip3..."
    python3 -m ensurepip --upgrade
fi

# Install dependencies
echo ""
echo "Installing Python dependencies..."
pip3 install -r requirements.txt

echo ""
echo "✓ Python dependencies installed successfully"

# Check for Chrome (optional, for Selenium version)
echo ""
echo "Checking for Google Chrome (required for Selenium version)..."
if command -v google-chrome &> /dev/null || command -v chrome &> /dev/null || command -v chromium &> /dev/null; then
    echo "✓ Chrome/Chromium found"
else
    echo "⚠ Chrome/Chromium not found"
    echo "  For the Selenium version, please install Google Chrome:"
    echo "  https://www.google.com/chrome/"
fi

# Check for ChromeDriver (optional, for Selenium version)
echo ""
echo "Checking for ChromeDriver (required for Selenium version)..."
if command -v chromedriver &> /dev/null; then
    CHROMEDRIVER_VERSION=$(chromedriver --version)
    echo "✓ Found: $CHROMEDRIVER_VERSION"
else
    echo "⚠ ChromeDriver not found"
    echo "  For the Selenium version, please install ChromeDriver:"
    echo "  https://chromedriver.chromium.org/downloads"
    echo ""
    echo "  Installation instructions:"
    echo "  1. Download ChromeDriver matching your Chrome version"
    echo "  2. Extract and move to a directory in your PATH"
    echo "  3. Make it executable: chmod +x chromedriver"
fi

# Check for notification tools (Linux only)
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo ""
    echo "Checking for notification tools (Linux)..."
    if command -v notify-send &> /dev/null; then
        echo "✓ notify-send found"
    else
        echo "⚠ notify-send not found"
        echo "  Install for desktop notifications:"
        echo "  sudo apt-get install libnotify-bin"
    fi
fi

# Create a simple test
echo ""
echo "======================================"
echo "Setup Complete!"
echo "======================================"
echo ""
echo "You can now run the monitor with:"
echo ""
echo "  Basic version:"
echo "    python3 visa_slot_monitor.py"
echo ""
echo "  Selenium version (more reliable):"
echo "    python3 visa_slot_monitor_selenium.py"
echo ""
echo "Configuration:"
echo "  Edit the scripts to change city, visa type, or check interval"
echo "  Default: Delhi, H1B, every 2 minutes"
echo ""
echo "For more information, see README.md"
echo ""
