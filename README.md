# Pi Music Player - Remote Control System

A production-ready Raspberry Pi music player with remote control capabilities through your EC2 proxy and frontend web interface.

## Features

- **Remote Control**: Control music playback through web interface
- **Scheduled Playback**: Automatic music scheduling throughout the day
- **Multiple Categories**: Support for birds chirping, Gayatri mantra, main songs, Goan songs, and English songs
- **Real-time Status**: WebSocket updates for live status monitoring
- **Authentication**: Secure JWT-based authentication
- **System Monitoring**: CPU, memory, and disk usage monitoring
- **Service Integration**: Runs as a systemd service for auto-start
- **Music History**: Track played songs with timestamps
- **Manual Override**: Switch between scheduled and manual playback modes

## Architecture

```
Frontend (Vercel) ←→ EC2 Proxy ←→ Pi Music Player (Flask)
```

- **Frontend**: React/Next.js web interface hosted on Vercel
- **EC2 Proxy**: Node.js proxy server on EC2 with authentication
- **Pi Music Player**: Python Flask application on Raspberry Pi

## Installation

### Prerequisites

- Raspberry Pi with Raspberry Pi OS
- Python 3.9+ installed
- Audio output configured
- Tailscale installed and connected
- Network access to EC2 proxy

### Quick Install

1. **Copy files to Pi**:
   ```bash
   scp -r pi_deployment/ pi@your-pi-tailscale-ip:~/
   ```

2. **Run installation script**:
   ```bash
   cd ~/pi_deployment
   chmod +x install.sh
   ./install.sh
   ```

3. **Configure environment**:
   ```bash
   nano .env
   ```

4. **Add music files**:
   ```bash
   # Copy your music files to appropriate folders
   cp /path/to/birds/* ~/pi-music-player/music/birds_chirping/
   cp /path/to/gayatri/* ~/pi-music-player/music/gayatri_mantra/
   cp /path/to/main/* ~/pi-music-player/music/main_songs/
   cp /path/to/goan/* ~/pi-music-player/music/goan_songs/
   cp /path/to/english/* ~/pi-music-player/music/english_songs/
   ```

5. **Setup as service**:
   ```bash
   ./setup_service.sh
   ```

### Manual Installation

1. **Create project directory**:
   ```bash
   mkdir -p ~/pi-music-player
   cd ~/pi-music-player
   ```

2. **Setup virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

5. **Create music directories**:
   ```bash
   mkdir -p music/{birds_chirping,gayatri_mantra,main_songs,goan_songs,english_songs}
   ```

## Configuration

### Environment Variables (.env)

```bash
# Music Storage Configuration
MUSIC_FOLDER=/home/pi/music
BIRDS_FOLDER=/home/pi/music/birds_chirping
GAYATRI_FOLDER=/home/pi/music/gayatri_mantra
MAIN_FOLDER=/home/pi/music/main_songs
GOAN_FOLDER=/home/pi/music/goan_songs
ENGLISH_FOLDER=/home/pi/music/english_songs

# Database and Logging
DATABASE_PATH=/home/pi/music/music_player.db
LOG_FILE=/home/pi/music/music_player.log
LOG_LEVEL=INFO

# Flask Web Server
WEB_PORT=5000
WEB_HOST=0.0.0.0

# Authentication (must match EC2 proxy)
SECRET_KEY=your-random-secret-key-here
ACCESS_TOKEN_EXPIRE_HOURS=168

# Pi Identification
PI_NAME=Pi-Music-Player
PI_LOCATION=Resort-Area

# Schedule Configuration
START_TIME=06:30
END_TIME=23:30
GAYATRI_TIMES=06:59,19:00
GAYATRI_DURATION=240

# WebSocket Configuration
WEBSOCKET_PING_INTERVAL=25
WEBSOCKET_PING_TIMEOUT=60
```

### Important Settings

- **SECRET_KEY**: Must match the JWT_SECRET in your EC2 proxy
- **ACCESS_TOKEN_EXPIRE_HOURS**: Set to 168 for 7 days
- **PI_NAME**: Unique identifier for this Pi (used by EC2 proxy)
- **PI_LOCATION**: Physical location description

## Daily Schedule

The system follows this daily schedule:

| Time | Category | Description |
|------|----------|-------------|
| 06:30 - 06:59 | Birds Chirping | Morning nature sounds |
| 06:59 - 07:04 | Gayatri Mantra | Morning mantra (4 minutes) |
| 07:04 - 09:30 | Birds Chirping | Morning nature sounds |
| 09:30 - 20:30 | Main Songs | Primary music playlist |
| 20:30 - 22:30 | Goan Songs | Evening regional music |
| 22:30 - 23:30 | English Songs | Late-night English music |

## API Endpoints

### Authentication
- `POST /api/auth/login` - Login with password

### Control
- `POST /api/control/play` - Start playback
- `POST /api/control/stop` - Stop playback
- `POST /api/control/pause` - Pause playback
- `POST /api/control/resume` - Resume playback
- `POST /api/control/next` - Play next song
- `POST /api/control/volume` - Set volume (0.0-1.0)
- `POST /api/control/manual` - Toggle manual mode

### Status
- `GET /api/status` - Get current player status
- `GET /api/health` - Health check
- `GET /api/system/info` - System information

### Music
- `GET /api/music/categories` - Get music categories
- `GET /api/music/history` - Get play history
- `POST /api/music/scan` - Rescan music folders

## WebSocket Events

### Client → Server
- `connect` - Connect to server
- `disconnect` - Disconnect from server
- `get_status` - Request current status

### Server → Client
- `status_update` - Real-time status updates
- `schedule_update` - Schedule information updates

## Service Management

### System Commands

```bash
# Check service status
sudo systemctl status pi-music-player

# Start service
sudo systemctl start pi-music-player

# Stop service
sudo systemctl stop pi-music-player

# Restart service
sudo systemctl restart pi-music-player

# View logs
sudo journalctl -u pi-music-player -f

# Enable auto-start
sudo systemctl enable pi-music-player
```

### Manual Testing

```bash
# Activate virtual environment
source venv/bin/activate

# Run manually
python app.py

# Test API endpoints
curl http://localhost:5000/api/health
curl http://localhost:5000/api/status
```

## Music File Organization

```
music/
├── birds_chirping/
│   ├── bird1.mp3
│   └── bird2.mp3
├── gayatri_mantra/
│   ├── gayatri.mp3
│   └── mantra.mp3
├── main_songs/
│   ├── song1.mp3
│   └── song2.mp3
├── goan_songs/
│   ├── goan1.mp3
│   └── goan2.mp3
└── english_songs/
    ├── english1.mp3
    └── english2.mp3
```

## Troubleshooting

### Common Issues

1. **Audio not working**:
   ```bash
   # Check audio devices
   aplay -l
   
   # Test audio output
   aplay /usr/share/sounds/alsa/Front_Left.wav
   ```

2. **Service won't start**:
   ```bash
   # Check logs
   sudo journalctl -u pi-music-player -n 50
   
   # Check permissions
   ls -la /home/pi/music/
   ```

3. **Can't connect from frontend**:
   - Check Tailscale connection
   - Verify EC2 proxy is running
   - Check firewall settings

4. **Music files not found**:
   ```bash
   # Check folder structure
   ls -la music/
   
   # Rescan folders
   curl -X POST http://localhost:5000/api/music/scan
   ```

### Debug Mode

Enable debug logging by setting in `.env`:
```bash
LOG_LEVEL=DEBUG
```

Then restart the service and check logs:
```bash
sudo systemctl restart pi-music-player
sudo journalctl -u pi-music-player -f
```

## Security

- Change default admin password
- Use strong SECRET_KEY
- Keep system updated
- Monitor access logs
- Use HTTPS in production

## Performance

- Monitor CPU and memory usage
- Check disk space regularly
- Optimize music file sizes
- Use appropriate audio quality

## Backup

Backup important data regularly:
```bash
# Backup configuration and database
tar -czf backup-$(date +%Y%m%d).tar.gz .env music_player.db

# Backup to external location
scp backup-*.tar.gz user@backup-server:/backups/
```

## Updates

To update the system:
```bash
cd ~/pi-music-player
git pull origin main
source venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart pi-music-player
```

## Support

For issues and support:
1. Check logs: `sudo journalctl -u pi-music-player -f`
2. Verify configuration in `.env`
3. Test API endpoints manually
4. Check network connectivity
5. Review system resources

## License

This project is licensed under the MIT License.
