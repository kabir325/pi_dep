#!/bin/bash

# Audio Fix Script for Pi Music Player
# This script helps diagnose and fix common audio issues on Linux systems

echo "🔊 Pi Music Player - Audio Diagnostics & Fix"
echo "============================================="

# Check if running as root
if [ "$EUID" -eq 0 ]; then 
   echo "❌ Please do not run as root. Run as regular user."
   exit 1
fi

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check current user
echo "👤 Current user: $(whoami)"
echo "🏠 Home directory: $HOME"

# Check audio system
echo ""
echo "🔍 Checking audio system..."

# Check if PulseAudio is running
if pgrep -x "pulseaudio" > /dev/null; then
    echo "✅ PulseAudio is running"
    AUDIO_SYSTEM="pulseaudio"
elif pgrep -x "pipewire" > /dev/null; then
    echo "✅ PipeWire is running"
    AUDIO_SYSTEM="pipewire"
else
    echo "⚠️ No audio server detected"
    AUDIO_SYSTEM="none"
fi

# Check ALSA devices
echo ""
echo "🔍 Checking ALSA audio devices..."
if command_exists aplay; then
    echo "Available audio devices:"
    aplay -l 2>/dev/null || echo "❌ No audio devices found or permission denied"
else
    echo "❌ aplay not found - installing ALSA utilities..."
    sudo apt update && sudo apt install -y alsa-utils
fi

# Check audio groups
echo ""
echo "🔍 Checking user audio permissions..."
if groups | grep -q audio; then
    echo "✅ User is in audio group"
else
    echo "❌ User is NOT in audio group"
    echo "💡 Adding user to audio group..."
    sudo usermod -a -G audio $(whoami)
    echo "⚠️ You need to log out and log back in for this to take effect"
fi

# Check for audio packages
echo ""
echo "🔍 Checking audio packages..."

PACKAGES_TO_CHECK=("alsa-utils" "pulseaudio" "libasound2-dev" "libportaudio2" "libsdl2-mixer-2.0-0")
MISSING_PACKAGES=()

for package in "${PACKAGES_TO_CHECK[@]}"; do
    if dpkg -l | grep -q "^ii.*$package"; then
        echo "✅ $package is installed"
    else
        echo "❌ $package is missing"
        MISSING_PACKAGES+=("$package")
    fi
done

# Install missing packages
if [ ${#MISSING_PACKAGES[@]} -gt 0 ]; then
    echo ""
    echo "📦 Installing missing audio packages..."
    sudo apt update
    sudo apt install -y "${MISSING_PACKAGES[@]}"
fi

# Test audio output
echo ""
echo "🧪 Testing audio output..."

# Test with speaker-test (if available)
if command_exists speaker-test; then
    echo "Testing with speaker-test (2 seconds)..."
    timeout 2s speaker-test -t sine -f 1000 -c 2 2>/dev/null && echo "✅ Speaker test completed" || echo "❌ Speaker test failed"
fi

# Test with aplay (if test file exists)
if [ -f "/usr/share/sounds/alsa/Front_Left.wav" ]; then
    echo "Testing with ALSA test sound..."
    aplay /usr/share/sounds/alsa/Front_Left.wav 2>/dev/null && echo "✅ ALSA test sound played" || echo "❌ ALSA test sound failed"
fi

# Check SDL audio drivers
echo ""
echo "🔍 Testing SDL audio drivers..."

cd ~/player 2>/dev/null || { echo "❌ Player directory not found at ~/player"; exit 1; }

if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
    
    # Test different SDL audio drivers
    for driver in alsa pulse oss dummy; do
        echo "Testing SDL driver: $driver"
        SDL_AUDIODRIVER=$driver python3 -c "
import pygame
import os
try:
    pygame.mixer.pre_init(frequency=22050, size=-16, channels=2, buffer=512)
    pygame.mixer.init()
    print('✅ $driver driver works')
    pygame.mixer.quit()
except Exception as e:
    print('❌ $driver driver failed:', str(e))
" 2>/dev/null
    done
else
    echo "❌ Python virtual environment not found"
fi

# Audio configuration recommendations
echo ""
echo "🔧 Audio Configuration Recommendations:"
echo "======================================"

case "$AUDIO_SYSTEM" in
    "pulseaudio")
        echo "📋 PulseAudio detected - recommended settings:"
        echo "   export SDL_AUDIODRIVER=pulse"
        ;;
    "pipewire")
        echo "📋 PipeWire detected - recommended settings:"
        echo "   export SDL_AUDIODRIVER=pulse  # PipeWire has PulseAudio compatibility"
        ;;
    "none")
        echo "📋 No audio server detected - try:"
        echo "   1. Install PulseAudio: sudo apt install pulseaudio"
        echo "   2. Start PulseAudio: pulseaudio --start"
        echo "   3. Or use ALSA directly: export SDL_AUDIODRIVER=alsa"
        ;;
esac

# Check for common issues
echo ""
echo "🔍 Checking for common issues..."

# Check if audio device is muted
if command_exists amixer; then
    if amixer get Master | grep -q "\[off\]"; then
        echo "❌ Master volume is muted"
        echo "💡 Unmuting master volume..."
        amixer set Master unmute
        amixer set Master 70%
    else
        echo "✅ Master volume is not muted"
    fi
fi

# Check for conflicting processes
if pgrep -f "pulseaudio.*system" > /dev/null; then
    echo "⚠️ System-wide PulseAudio detected - this can cause issues"
    echo "💡 Consider using user-session PulseAudio instead"
fi

# Final recommendations
echo ""
echo "🎯 Final Recommendations:"
echo "========================"
echo ""

if [ ${#MISSING_PACKAGES[@]} -gt 0 ] || ! groups | grep -q audio; then
    echo "⚠️ RESTART REQUIRED:"
    echo "   Some changes require a system restart or re-login"
    echo "   Please restart your system and try again"
    echo ""
fi

echo "🔧 To test the music player with audio fixes:"
echo "   cd ~/player"
echo "   source venv/bin/activate"
echo "   python app.py"
echo ""

echo "🔧 If audio still doesn't work, try running with specific driver:"
echo "   SDL_AUDIODRIVER=pulse python app.py"
echo "   SDL_AUDIODRIVER=alsa python app.py"
echo "   SDL_AUDIODRIVER=dummy python app.py  # No sound, but app will work"
echo ""

echo "📋 The music player now includes audio fallback modes:"
echo "   - If audio fails, it will run in 'simulation mode'"
echo "   - All API functions will work normally"
echo "   - No sound will play, but remote control still works"
echo ""

echo "✅ Audio diagnostics complete!"