#!/bin/bash
# Quick setup script for Claude Discord Bot

set -e

echo "==================================="
echo "Claude Discord Bot - Quick Setup"
echo "==================================="
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "Found Python version: $PYTHON_VERSION"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo ""
    echo "Creating .env file from template..."
    cp .env.example .env
    echo ""
    echo "⚠️  IMPORTANT: Edit the .env file with your actual credentials!"
    echo "   Run: nano .env"
    echo ""
else
    echo ""
    echo ".env file already exists, skipping..."
fi

# Make the bot script executable
chmod +x discord_bot.py

echo ""
echo "==================================="
echo "Setup complete!"
echo "==================================="
echo ""
echo "Next steps:"
echo "1. Edit .env file with your tokens:"
echo "   nano .env"
echo ""
echo "2. Test the bot:"
echo "   source venv/bin/activate"
echo "   python discord_bot.py"
echo ""
echo "3. Set up as a service (see README.md for details):"
echo "   - Edit claude-discord-bot.service with your username"
echo "   - Copy to /etc/systemd/system/"
echo "   - Enable and start the service"
echo ""
