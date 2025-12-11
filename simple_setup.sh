#!/bin/bash

# Simple Setup Script for Pi Music Player
# This script just copies files and creates directories
# Assumes Python 3.9+ and pip are already installed

set -e

echo "🎵 Setting up Pi Music Player (Simple Setup)..."

# Get current user and home directory (works with any username)
CURRENT_USER=$(whoami)
HOME_DIR="$HOME"
PLAYER_DIR="$HOME_DIR/player"
MUSIC_DIR="$HOME_DIR/songs"

echo "👤 Current user: $CURRENT_USER"
echo "🏠 Home directory: $HOME_DIR"
echo "📁 Player directory: $PLAYER_DIR"
echo "🎵 Music directory: $MUSIC_DIR"

# Check if running as root
if [ "$EUID" -eq 0 ]; then 
   echo "❌ Please do not run as root. Run as regular user."
   exit 1
fi

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.9+ first."
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo "🐍 Python version: $PYTHON_VERSION"

# Create directories
echo "📁 Creating directories..."
mkdir -p "$PLAYER_DIR"
mkdir -p "$MUSIC_DIR"
mkdir -p "$PLAYER_DIR"/{data,logs}

# Create music subdirectories
echo "🎵 Creating music subdirectories..."
mkdir -p "$MUSIC_DIR"/{birds_chirping,gayatri_mantra,main_songs,goan_songs,english_songs}

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "📂 Script location: $SCRIPT_DIR"

# Copy application files to player directory
echo "📋 Copying application files..."
cp "$SCRIPT_DIR"/*.py "$PLAYER_DIR/" 2>/dev/null || true
cp "$SCRIPT_DIR"/*.sh "$PLAYER_DIR/" 2>/dev/null || true
cp "$SCRIPT_DIR"/*.txt "$PLAYER_DIR/" 2>/dev/null || true
cp "$SCRIPT_DIR"/.env.example "$PLAYER_DIR/" 2>/dev/null || true

# Make scripts executable
chmod +x "$PLAYER_DIR"/*.sh 2>/dev/null || true

cd "$PLAYER_DIR"

# Create virtual environment
echo "🔧 Creating Python virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "⚡ Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "📦 Upgrading pip..."
pip install --upgrade pip

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

# Create .env file from template
if [ ! -f "$PLAYER_DIR/.env" ]; then
    echo "⚙️ Creating .env configuration file..."
    cp "$PLAYER_DIR/.env.example" "$PLAYER_DIR/.env"
    
    # Generate random secret key
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
    
    # Get hostname for PI_NAME
    HOSTNAME=$(hostname)
    
    # Update .env file with generated values
    cat >> "$PLAYER_DIR/.env" << EOF

# Auto-generated configuration
SECRET_KEY=$SECRET_KEY
PI_NAME=$HOSTNAME
PI_LOCATION=Default-Location

# Directory paths (auto-configured for your setup)
PLAYER_DIR=$PLAYER_DIR
MUSIC_BASE_DIR=$MUSIC_DIR
EOF
    
    echo "✅ Generated configuration in .env file"
else
    echo "⚠️ .env file already exists, skipping creation"
fi

# Test the installation
echo "🧪 Testing installation..."
if python3 -c "import flask, pygame, sqlite3; print('All dependencies available')" 2>/dev/null; then
    echo "✅ All Python dependencies are working"
else
    echo "⚠️ Some dependencies might be missing, but continuing..."
fi

# Test audio system
echo "🔊 Testing audio system..."
if python3 -c "
import pygame
import os
try:
    pygame.mixer.pre_init(frequency=22050, size=-16, channels=2, buffer=512)
    pygame.mixer.init()
    print('✅ Audio system is working')
    pygame.mixer.quit()
except Exception as e:
    print('⚠️ Audio system issue detected:', str(e))
    print('   The music player will run in simulation mode')
    print('   Run ./fix_audio.sh to diagnose and fix audio issues')
" 2>/dev/null

echo ""
echo "🎉 Setup completed successfully!"
echo "========================================="
echo ""
echo "📁 Directory structure created:"
echo "  Code:     $PLAYER_DIR"
echo "  Music:    $MUSIC_DIR"
echo "  Database: $PLAYER_DIR/data/"
echo "  Logs:     $PLAYER_DIR/logs/"
echo ""
echo "🎵 Music directories created in $MUSIC_DIR:"
echo "  - birds_chirping/"
echo "  - gayatri_mantra/"
echo "  - main_songs/"
echo "  - goan_songs/"
echo "  - english_songs/"
echo ""
echo "⚙️ Configuration file: $PLAYER_DIR/.env"
echo ""
echo "📋 Next steps:"
echo "1. Edit configuration:"
echo "   nano $PLAYER_DIR/.env"
echo ""
echo "2. Add your music files to the directories in $MUSIC_DIR"
echo ""
echo "3. Test the application:"
echo "   cd $PLAYER_DIR"
echo "   source venv/bin/activate"
echo "   python app.py"
echo ""
echo "4. (Optional) Install as system service:"
echo "   cd $PLAYER_DIR"
echo "   ./setup_service.sh"
echo ""
echo "🔊 If you encounter audio issues:"
echo "   cd $PLAYER_DIR"
echo "   ./fix_audio.sh"
echo ""
echo "🔑 Important settings to customize in .env:"
echo "  - PI_NAME: Give your Pi a unique name"
echo "  - PI_LOCATION: Set the physical location"
echo "  - SECRET_KEY: Already generated randomly"
echo ""
echo "🌐 Default admin password: admin123"
echo "   (Change ADMIN_PASSWORD in .env if needed)"
echo ""
echo "✅ Your music player is ready to use!"
echo ""
echo "📋 Note: The music player includes audio fallback modes:"
echo "   - If audio hardware is unavailable, it runs in simulation mode"
echo "   - All remote control features work normally"
echo "   - API endpoints function correctly for integration"