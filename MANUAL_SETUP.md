# Manual Setup Guide - Pi Music Player

This guide is for manually setting up the music player when you want to copy files directly to specific directories.

## Your Setup Requirements

- **Username**: Any Linux username (ubuntu, kali, pi, etc.)
- **Code Location**: `~/player/` (copy all deployment files here)
- **Music Location**: `~/songs/` (copy all music files here)
- **OS**: Ubuntu, Kali Linux, Raspberry Pi OS, or any Debian-based Linux

## Prerequisites

Make sure you have Python 3.9+ installed:

```bash
# Check Python version
python3 --version

# If not installed, install it:
# Ubuntu/Debian:
sudo apt update
sudo apt install python3 python3-pip python3-venv

# Kali Linux:
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

## Step 1: Create Directory Structure

```bash
# Create the main directories
mkdir -p ~/player
mkdir -p ~/songs

# Create music subdirectories
mkdir -p ~/songs/{birds_chirping,gayatri_mantra,main_songs,goan_songs,english_songs}

# Create application subdirectories
mkdir -p ~/player/{data,logs}
```

## Step 2: Copy Files

### Copy Application Files

Copy all files from the `deployment` folder to `~/player/`:

```bash
# If you have the files locally, copy them:
cp /path/to/deployment/* ~/player/

# Or if downloading from somewhere:
# Extract your deployment files to ~/player/
```

Make sure you have these files in `~/player/`:
- `app.py`
- `config.py` 
- `music_player.py`
- `auth.py`
- `requirements.txt`
- `.env.example`
- `install.sh`
- `setup_service.sh`
- `simple_setup.sh`

### Copy Music Files

Copy your music files to the appropriate directories in `~/songs/`:

```bash
# Copy birds chirping sounds
cp /path/to/your/birds/* ~/songs/birds_chirping/

# Copy Gayatri mantra files
cp /path/to/your/gayatri/* ~/songs/gayatri_mantra/

# Copy main songs
cp /path/to/your/main/* ~/songs/main_songs/

# Copy Goan songs
cp /path/to/your/goan/* ~/songs/goan_songs/

# Copy English songs
cp /path/to/your/english/* ~/songs/english_songs/
```

## Step 3: Run Simple Setup

```bash
# Navigate to player directory
cd ~/player

# Make setup script executable
chmod +x simple_setup.sh

# Run the simple setup (this won't install system packages)
./simple_setup.sh
```

This script will:
- Create Python virtual environment
- Install Python dependencies
- Create configuration file
- Set up directory structure
- Generate secure secret key

## Step 4: Configure Your Pi

Edit the configuration file:

```bash
cd ~/player
nano .env
```

**Important settings to customize:**

```bash
# Give your Pi a unique name (REQUIRED - must be unique across all Pis)
PI_NAME=My-Ubuntu-Player-1

# Set the physical location
PI_LOCATION=Living-Room

# The secret key is auto-generated, but make sure it matches your EC2 proxy
SECRET_KEY=your-generated-secret-key

# Directory paths (should be auto-configured correctly)
PLAYER_DIR=/home/yourusername/player
MUSIC_BASE_DIR=/home/yourusername/songs

# Optional: Customize other settings
WEB_PORT=5000
LOG_LEVEL=INFO
```

## Step 5: Test the Installation

```bash
cd ~/player

# Activate virtual environment
source venv/bin/activate

# Test that all dependencies are working
python3 -c "import flask, pygame, sqlite3; print('✅ All dependencies working!')"

# Start the application
python app.py
```

You should see output like:
```
Starting My-Ubuntu-Player-1 at Living-Room
Server starting on 0.0.0.0:5000
```

## Step 6: Test the API

Open another terminal and test:

```bash
# Test health endpoint
curl http://localhost:5000/api/health

# Should return something like:
# {
#   "success": true,
#   "status": "healthy", 
#   "pi_name": "My-Ubuntu-Player-1",
#   "pi_location": "Living-Room"
# }
```

## Step 7: Install as System Service (Optional)

If you want the music player to start automatically:

```bash
cd ~/player
chmod +x setup_service.sh
./setup_service.sh
```

This will:
- Create systemd service
- Enable auto-start on boot
- Start the service

## Step 8: Verify Everything Works

### Check Service Status (if installed as service):
```bash
sudo systemctl status pi-music-player
```

### Check Logs:
```bash
# Service logs
sudo journalctl -u pi-music-player -f

# Application logs
tail -f ~/player/logs/music_player.log
```

### Test Music Playback:
```bash
# Test that music files are detected
curl http://localhost:5000/api/music/categories

# Should show your music categories with file counts
```

## Troubleshooting

### Python Dependencies Issues:
```bash
cd ~/player
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### Audio Issues:
```bash
# Run the audio diagnostics and fix script
cd ~/player
./fix_audio.sh

# Or manually check audio devices
aplay -l

# Test audio output
aplay /usr/share/sounds/alsa/Front_Left.wav

# Install audio dependencies if needed
sudo apt install alsa-utils pulseaudio libasound2-dev libportaudio2

# Add user to audio group
sudo usermod -a -G audio $(whoami)
# Then log out and log back in

# Test with specific SDL driver
SDL_AUDIODRIVER=pulse python app.py
SDL_AUDIODRIVER=alsa python app.py
SDL_AUDIODRIVER=dummy python app.py  # No sound, but app works
```

### Permission Issues:
```bash
# Make sure you own the directories
sudo chown -R $(whoami):$(whoami) ~/player ~/songs

# Make scripts executable
chmod +x ~/player/*.sh
```

### Music Files Not Found:
```bash
# Check that files exist
ls -la ~/songs/main_songs/

# Check file permissions
ls -la ~/songs/

# Supported formats: .mp3, .wav, .ogg, .flac
```

## Directory Structure Verification

After setup, your directories should look like this:

```
~/player/                    # Application code
├── app.py
├── config.py
├── music_player.py
├── auth.py
├── .env                     # Your configuration
├── requirements.txt
├── venv/                    # Python virtual environment
├── data/                    # Database files
│   └── music_player.db
└── logs/                    # Log files
    └── music_player.log

~/songs/                     # Music files
├── birds_chirping/
│   ├── bird1.mp3
│   └── bird2.mp3
├── gayatri_mantra/
│   ├── gayatri1.mp3
│   └── gayatri2.mp3
├── main_songs/
│   ├── song1.mp3
│   ├── song2.mp3
│   └── ...
├── goan_songs/
│   ├── goan1.mp3
│   └── ...
└── english_songs/
    ├── english1.mp3
    └── ...
```

## Integration with EC2 Proxy

Once your Pi is running:

1. **Get your Pi's IP address:**
   ```bash
   # If using Tailscale
   tailscale ip -4
   
   # Or regular IP
   hostname -I
   ```

2. **Add this IP to your EC2 proxy configuration**

3. **The EC2 proxy will automatically discover your Pi** through the health endpoint

## Multiple Pi Setup

To set up multiple Pis:

1. **Repeat this process on each Pi**
2. **Give each Pi a unique `PI_NAME`** in the `.env` file:
   ```bash
   # Pi 1
   PI_NAME=Ubuntu-Player-Living-Room
   PI_LOCATION=Living-Room
   
   # Pi 2  
   PI_NAME=Kali-Player-Kitchen
   PI_LOCATION=Kitchen
   
   # Pi 3
   PI_NAME=Pi-Player-Bedroom
   PI_LOCATION=Bedroom
   ```
3. **Use the same `SECRET_KEY`** on all Pis (copy from first Pi)

## Username Independence

This setup works with **any Linux username**:
- ✅ `ubuntu` (Ubuntu default)
- ✅ `kali` (Kali Linux default)  
- ✅ `pi` (Raspberry Pi OS default)
- ✅ `admin`, `user`, `music`, etc.

The configuration automatically detects your home directory using `Path.home()` in Python, so it works regardless of the username.

## Next Steps

After successful setup:
1. **Configure your EC2 proxy** to include this Pi's IP
2. **Deploy your frontend** to Vercel
3. **Test the complete system** through the web interface

Your Pi music player is now ready to be controlled remotely! 🎵