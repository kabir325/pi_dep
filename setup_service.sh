#!/bin/bash
# Setup script to install Pi Music Player as a systemd service

set -e

echo "========================================="
echo "Pi Music Player - Service Setup"
echo "========================================="

# Get current user and project directory
CURRENT_USER=$(whoami)
PROJECT_DIR="/home/$CURRENT_USER/pi-music-player"

# Check if project directory exists
if [ ! -d "$PROJECT_DIR" ]; then
    echo "Error: Project directory not found at $PROJECT_DIR"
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
WorkingDirectory=$PROJECT_DIR
Environment=PATH=$PROJECT_DIR/venv/bin
Environment=PYTHONPATH=$PROJECT_DIR
ExecStart=$PROJECT_DIR/venv/bin/python app.py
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
$PROJECT_DIR/logs/*.log {
    daily
    missingok
    rotate 7
    compress
    delaycompress
    notifempty
    create $CURRENT_USER $CURRENT_USER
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

# Check service status
echo ""
echo "========================================="
echo "Service setup completed!"
echo "========================================="
echo ""
echo "Service commands:"
echo "  Status:     sudo systemctl status pi-music-player"
echo "  Start:      sudo systemctl start pi-music-player"
echo "  Stop:       sudo systemctl stop pi-music-player"
echo "  Restart:    sudo systemctl restart pi-music-player"
echo "  Logs:       sudo journalctl -u pi-music-player -f"
echo ""

# Show service status
sudo systemctl status pi-music-player --no-pager
