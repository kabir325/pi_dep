#!/bin/bash
# Installation script for Pi Music Player with Remote Control

set -e

echo "========================================="
echo "Pi Music Player - Installation Script"
echo "========================================="

# Check if running as root
if [ "$EUID" -eq 0 ]; then 
   echo "Please do not run as root. Run as regular user."
   exit 1
fi

# Get current user and home directory
CURRENT_USER=$(whoami)
HOME_DIR="$HOME"
echo "Installing for user: $CURRENT_USER"
echo "Home directory: $HOME_DIR"

# Update system (works on Debian/Ubuntu/Raspberry Pi OS)
echo "Updating system packages..."
if command -v apt &> /dev/null; then
    sudo apt update && sudo apt upgrade -y
    
    # Install system dependencies
    echo "Installing system dependencies..."
    sudo apt install -y \
        python3 \
        python3-pip \
        python3-venv \
        sqlite3 \
        libasound2-dev \
        libportaudio2 \
        libsdl2-mixer-2.0-0 \
        build-essential \
        git \
        curl \
        wget
else
    echo "Warning: apt not found. Please install dependencies manually."
fi

# Create project directory structure
PLAYER_DIR="$HOME_DIR/player"
MUSIC_DIR="$HOME_DIR/songs"  # Changed to 'songs' as requested

echo "Creating directory structure..."
echo "  Player directory: $PLAYER_DIR"
echo "  Music directory: $MUSIC_DIR"

mkdir -p "$PLAYER_DIR"
mkdir -p "$MUSIC_DIR"

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "Script location: $SCRIPT_DIR"

# Copy application files to player directory
echo "Copying application files to $PLAYER_DIR..."
cp "$SCRIPT_DIR"/*.py "$PLAYER_DIR/" 2>/dev/null || true
cp "$SCRIPT_DIR"/*.sh "$PLAYER_DIR/" 2>/dev/null || true
cp "$SCRIPT_DIR"/*.txt "$PLAYER_DIR/" 2>/dev/null || true
cp "$SCRIPT_DIR"/.env.example "$PLAYER_DIR/" 2>/dev/null || true

cd "$PLAYER_DIR"

# Create virtual environment
echo "Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create music directories
echo "Creating music directories in $MUSIC_DIR..."
mkdir -p "$MUSIC_DIR"/{birds_chirping,gayatri_mantra,main_songs,goan_songs,english_songs}

# Create data and logs directories
echo "Creating data and logs directories..."
mkdir -p "$PLAYER_DIR"/{data,logs}

# Set permissions
echo "Setting permissions..."
chmod +x "$PLAYER_DIR"/*.sh 2>/dev/null || true

# Create .env file from template
if [ ! -f "$PLAYER_DIR/.env" ]; then
    echo "Creating .env file from template..."
    cp "$PLAYER_DIR/.env.example" "$PLAYER_DIR/.env"
    
    # Generate random secret key
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
    
    # Add configuration to .env
    cat >> "$PLAYER_DIR/.env" << EOF

# Auto-generated configuration
SECRET_KEY=$SECRET_KEY
PI_NAME=$(hostname)
PI_LOCATION=Default-Location

# Directory paths (auto-configured)
PLAYER_DIR=$PLAYER_DIR
MUSIC_BASE_DIR=$MUSIC_DIR
EOF
    
    echo "Generated configuration in .env file"
    echo "Please edit .env file to customize your settings"
fi

echo ""
echo "========================================="
echo "Installation completed successfully!"
echo "========================================="
echo ""
echo "Directory structure:"
echo "  Code:     $PLAYER_DIR"
echo "  Music:    $MUSIC_DIR"
echo "  Database: $PLAYER_DIR/data/"
echo "  Logs:     $PLAYER_DIR/logs/"
echo ""
echo "Music directories created in $MUSIC_DIR:"
echo "  - birds_chirping/"
echo "  - gayatri_mantra/"
echo "  - main_songs/"
echo "  - goan_songs/"
echo "  - english_songs/"
echo ""
echo "Next steps:"
echo "1. Edit $PLAYER_DIR/.env to customize settings"
echo "2. Add music files to $MUSIC_DIR subdirectories"
echo "3. Run: cd $PLAYER_DIR && ./setup_service.sh (to install as service)"
echo "4. Or start manually: cd $PLAYER_DIR && source venv/bin/activate && python app.py"
echo ""
echo "Default admin password: admin123"
echo "Please change it in your .env file"
