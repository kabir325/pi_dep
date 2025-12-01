#!/bin/bash
# Setup script to install Pi Music Player as a systemd service

set -e

echo "========================================="
echo "Pi Music Player - Service Setup"
echo "========================================="

# Get current user and home directory
CURRENT_USER=$(whoami)
HOME_DIR="$HOME"
PLAYER_DIR="$HOME_DIR/player"

# Check if project directory exists
if [ ! -d "$PLAYER_DIR" ]; then
    echo "Error: Player directory not found at $PLAYER_DIR"
    echo "Please run install.sh first"
    exit 1
fi

# Check if venv exists
if [ ! -d "$PLAYER_DIR/venv" ]; then
    echo "Error: Virtual environment not found at $PLAYER_DIR/venv"
    echo "Please run install.sh first"
    exit 1
fi

# Create service file
echo "Creating systemd service..."
sudo tee /etc/systemd/system/pi-music-player.service > /dev/null <<EOF
[Unit]
Description=Pi Music Player with Remote Control
After=network.target sound.target

[Service]
Type=simple
User=$CURRENT_USER
WorkingDirectory=$PLAYER_DIR
Environment=PATH=$PLAYER_DIR/venv/bin
Environment=PYTHONPATH=$PLAYER_DIR
Environment=HOME=$HOME_DIR
ExecStart=$PLAYER_DIR/venv/bin/python $PLAYER_DIR/app.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

# Audio permissions
SupplementaryGroups=audio

[Install]
WantedBy=multi-user.target
EOF

# Create logrotate configuration
echo "Setting up log rotation..."
sudo tee /etc/logrotate.d/pi-music-player > /dev/null <<EOF
$PLAYER_DIR/logs/*.log {
    daily
    missingok
    rotate 7
    compress
    delaycompress
    notifempty
    create 0644 $CURRENT_USER $CURRENT_USER
    postrotate
        systemctl reload pi-music-player || true
    endscript
}
EOF

# Reload systemd
echo "Reloading systemd..."
sudo systemctl daemon-reload

# Enable service
echo "Enabling service..."
sudo systemctl enable pi-music-player

# Start service
echo "Starting service..."
sudo systemctl start pi-music-player

# Wait a moment for service to start
sleep 2

# Check service status
echo ""
echo "========================================="
echo "Service setup completed!"
echo "========================================="
echo ""
echo "Installation paths:"
echo "  Player:   $PLAYER_DIR"
echo "  Music:    $HOME_DIR/Music"
echo "  Logs:     $PLAYER_DIR/logs"
echo ""
echo "Service commands:"
echo "  Status:     sudo systemctl status pi-music-player"
echo "  Start:      sudo systemctl start pi-music-player"
echo "  Stop:       sudo systemctl stop pi-music-player"
echo "  Restart:    sudo systemctl restart pi-music-player"
echo "  Logs:       sudo journalctl -u pi-music-player -f"
echo "  Disable:    sudo systemctl disable pi-music-player"
echo ""

# Show service status
sudo systemctl status pi-music-player --no-pager || true
