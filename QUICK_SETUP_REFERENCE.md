# Quick Setup Reference - Your Configuration

## Your Directory Structure

```
~/player/          # Copy all deployment files here
~/songs/           # Copy all music files here
  ├── birds_chirping/
  ├── gayatri_mantra/
  ├── main_songs/
  ├── goan_songs/
  └── english_songs/
```

## Quick Setup Commands

### 1. Create Directories
```bash
mkdir -p ~/player ~/songs
mkdir -p ~/songs/{birds_chirping,gayatri_mantra,main_songs,goan_songs,english_songs}
```

### 2. Copy Files
```bash
# Copy deployment files to ~/player/
cp /path/to/deployment/* ~/player/

# Copy music files to ~/songs/
cp /path/to/birds/* ~/songs/birds_chirping/
cp /path/to/main/* ~/songs/main_songs/
# ... etc
```

### 3. Run Setup
```bash
cd ~/player
chmod +x simple_setup.sh
./simple_setup.sh
```

### 4. Configure
```bash
nano ~/player/.env

# Set these important values:
PI_NAME=Your-Unique-Pi-Name
PI_LOCATION=Your-Location
```

### 5. Test
```bash
cd ~/player
source venv/bin/activate
python app.py
```

### 6. Test API
```bash
curl http://localhost:5000/api/health
```

## Works With Any Username

- ✅ ubuntu (Ubuntu)
- ✅ kali (Kali Linux)  
- ✅ pi (Raspberry Pi OS)
- ✅ Any other username

## Important Files

| File | Purpose |
|------|---------|
| `~/player/.env` | Configuration |
| `~/player/simple_setup.sh` | Easy setup script |
| `~/player/app.py` | Main application |
| `~/songs/` | All your music files |

## Service Commands (if installed as service)

```bash
sudo systemctl start pi-music-player
sudo systemctl stop pi-music-player  
sudo systemctl status pi-music-player
sudo journalctl -u pi-music-player -f
```

## Troubleshooting

### Python Issues:
```bash
python3 --version  # Should be 3.9+
sudo apt install python3 python3-pip python3-venv
```

### Audio Issues:
```bash
aplay -l  # List audio devices
sudo apt install alsa-utils
```

### Permission Issues:
```bash
sudo chown -R $(whoami):$(whoami) ~/player ~/songs
chmod +x ~/player/*.sh
```

### Music Not Found:
```bash
ls -la ~/songs/main_songs/  # Check files exist
# Supported: .mp3, .wav, .ogg, .flac
```

## Configuration Template

Your `~/player/.env` should have:

```bash
# REQUIRED - Make unique for each Pi
PI_NAME=Ubuntu-Player-1
PI_LOCATION=Living-Room

# Auto-generated - don't change unless needed
SECRET_KEY=auto-generated-key
PLAYER_DIR=/home/yourusername/player
MUSIC_BASE_DIR=/home/yourusername/songs

# Optional
WEB_PORT=5000
LOG_LEVEL=INFO
```

## Multiple Pi Setup

For each additional Pi:
1. Use same setup process
2. Change `PI_NAME` to be unique
3. Use same `SECRET_KEY` on all Pis
4. Add Pi IP to EC2 proxy configuration

## Ready for Integration

Once setup is complete:
- Pi will be discoverable by EC2 proxy
- Frontend can control this Pi
- Real-time status updates work
- Music scheduling works automatically

Your Pi is ready! 🎵