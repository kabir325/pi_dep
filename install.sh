#!/bin/bash
# Installation script for Pi Music Player with Remote Control

set -e

echo "========================================="
echo "Pi Music Player - Installation Script"
echo "========================================="

# Check if running as root
if [ "$EUID" -eq 0 ]; then 
   echo "Please do not run as root. Run as pi user."
   exit 1
fi

# Get current user
CURRENT_USER=$(whoami)
echo "Installing for user: $CURRENT_USER"

# Update system
echo "Updating system packages..."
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

# Create project directory
PROJECT_DIR="/home/$CURRENT_USER/pi-music-player"
echo "Creating project directory: $PROJECT_DIR"
mkdir -p $PROJECT_DIR
cd $PROJECT_DIR

# Copy files from current location
echo "Copying application files..."
cp -r /home/$CURRENT_USER/Documents/pi_deployment/* .

# Create virtual environment
echo "Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create music directories
echo "Creating music directories..."
mkdir -p music/{birds_chirping,gayatri_mantra,main_songs,goan_songs,english_songs}

# Set permissions
echo "Setting permissions..."
chmod +x install.sh
chmod +x setup_service.sh

# Create .env file from template
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    
    # Generate random secret key
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
    sed -i "s/change-this-to-a-random-secret-key/$SECRET_KEY/" .env
    
    echo "Generated SECRET_KEY in .env file"
    echo "Please edit .env file to customize your settings"
fi

# Create log directory
mkdir -p logs

echo ""
echo "========================================="
echo "Installation completed successfully!"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Edit .env file to customize your settings"
echo "2. Add music files to the music/ subdirectories"
echo "3. Run: ./setup_service.sh to install as a service"
echo "4. Start with: source venv/bin/activate && python app.py"
echo ""
echo "Music directories created:"
echo "- $PROJECT_DIR/music/birds_chirping/"
echo "- $PROJECT_DIR/music/gayatri_mantra/"
echo "- $PROJECT_DIR/music/main_songs/"
echo "- $PROJECT_DIR/music/goan_songs/"
echo "- $PROJECT_DIR/music/english_songs/"
echo ""
echo "Default admin password: admin123"
echo "Please change it in your .env file"
