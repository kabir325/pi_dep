# Quick Setup Guide - Pi Music Player

## Overview

This music player system has been designed to work on any Raspberry Pi (or Linux system) with a standardized directory structure that's independent of the OS and user.

## Directory Structure

```
~/player/          # Application code (cloned from pi_deployment)
  ├── app.py
  ├── config.py
  ├── music_player.py
  ├── auth.py
  ├── .env
  ├── venv/
  ├── data/        # Database
  └── logs/        # Log files

~/songs/           # Music files (separate from code)
  ├── birds_chirping/
  ├── gayatri_mantra/
  ├── main_songs/
  ├── goan_songs/
  └── english_songs/
```

## Installation Steps

### 1. Copy Files to Raspberry Pi

```bash
# From your development machine
scp -r pi_deployment/ user@raspberry-pi-ip:~/
```

### 2. Run Installation Script

```bash
# SSH into your Raspberry Pi
ssh user@raspberry-pi-ip

# Navigate to the deployment folder
cd ~/pi_deployment

# Make script executable and run
chmod +x install.sh
./install.sh
```

The installation script will:
- Install system dependencies (Python, audio libraries, etc.)
- Create `~/player/` directory with application code
- Create `~/Music/` directory with subdirectories
- Set up Python virtual environment
- Generate `.env` configuration file with random SECRET_KEY
- Create data and logs directories

### 3. Configure Your Pi

```bash
# Edit configuration
nano ~/player/.env
```

**Important settings to customize:**
- `PI_NAME`: Give your Pi a unique name (e.g., "Resort-Main-Player")
- `PI_LOCATION`: Physical location (e.g., "Main-Hall")
- `SECRET_KEY`: Already generated, but ensure it matches your EC2 proxy

### 4. Add Music Files

```bash
# Copy music files to appropriate directories
# Example using scp:
scp /local/path/to/birds/* user@pi-ip:~/Music/birds_chirping/
scp /local/path/to/main/* user@pi-ip:~/Music/main_songs/

# Or using USB drive:
cp /media/usb/birds/* ~/Music/birds_chirping/
cp /media/usb/main/* ~/Music/main_songs/
```

Supported formats: `.mp3`, `.wav`, `.ogg`, `.flac`

### 5. Test the Application

```bash
# Navigate to player directory
cd ~/player

# Activate virtual environment
source venv/bin/activate

# Run the application
python app.py
```

You should see:
```
Starting Pi-Music-Player at Main-Hall
Server starting on 0.0.0.0:5000
```

Test from another terminal:
```bash
curl http://localhost:5000/api/health
```

### 6. Install as System Service (Optional but Recommended)

```bash
cd ~/player
./setup_service.sh
```

This will:
- Create systemd service
- Enable auto-start on boot
- Set up log rotation

## Verification Checklist

- [ ] `~/player/` directory exists with all Python files
- [ ] `~/Music/` directory exists with subdirectories
- [ ] Virtual environment created at `~/player/venv/`
- [ ] `.env` file configured with unique PI_NAME
- [ ] Music files copied to `~/Music/` subdirectories
- [ ] Application starts without errors
- [ ] Health check endpoint responds
- [ ] Service installed and running (if using systemd)

## Common Commands

```bash
# Check service status
sudo systemctl status pi-music-player

# View logs
sudo journalctl -u pi-music-player -f

# Restart service
sudo systemctl restart pi-music-player

# Stop service
sudo systemctl stop pi-music-player

# Run manually (for testing)
cd ~/player && source venv/bin/activate && python app.py
```

## Integration with EC2 Proxy

After setup, register your Pi with the EC2 proxy:

1. Get your Pi's Tailscale IP:
   ```bash
   tailscale ip -4
   ```

2. Register with EC2 proxy (the proxy should auto-discover, or manually register):
   - Pi ID: Value from `PI_NAME` in `.env`
   - Pi IP: Your Tailscale IP
   - Location: Value from `PI_LOCATION` in `.env`

## Troubleshooting

### Music not playing
- Check audio output: `aplay -l`
- Test audio: `aplay /usr/share/sounds/alsa/Front_Left.wav`
- Verify music files exist: `ls -la ~/Music/main_songs/`

### Service won't start
- Check logs: `sudo journalctl -u pi-music-player -n 50`
- Verify paths: `ls -la ~/player/`
- Check permissions: `ls -la ~/player/data/`

### Can't connect from frontend
- Verify Tailscale is running: `tailscale status`
- Check firewall: `sudo ufw status`
- Test locally first: `curl http://localhost:5000/api/health`

## Multiple Pi Setup

To set up multiple Pis:

1. Clone this setup to each Pi
2. Give each Pi a **unique** `PI_NAME` in `.env`
3. Set appropriate `PI_LOCATION` for each
4. All Pis should use the **same** `SECRET_KEY` (copy from first Pi)
5. Register each Pi with the EC2 proxy

Example naming:
- Pi 1: `PI_NAME=Resort-Main-Hall`, `PI_LOCATION=Main-Hall`
- Pi 2: `PI_NAME=Resort-Restaurant`, `PI_LOCATION=Restaurant`
- Pi 3: `PI_NAME=Resort-Pool-Area`, `PI_LOCATION=Pool-Area`

## Next Steps

After successful installation:
1. Access your frontend at your Vercel URL
2. Login with your credentials
3. Select your Pi from the list
4. Control playback from the web interface
5. Monitor status and schedule in real-time

## Support

For issues:
1. Check logs: `~/player/logs/music_player.log`
2. Check service logs: `sudo journalctl -u pi-music-player -f`
3. Verify configuration: `cat ~/player/.env`
4. Test API endpoints: `curl http://localhost:5000/api/status`
