import os
import time
import random
import logging
import sqlite3
from datetime import datetime, time as dt_time
from typing import List, Optional, Dict, Tuple
import pygame
import threading

from config import Config

logger = logging.getLogger(__name__)

class MusicPlayer:
    """Enhanced music player with scheduling and remote control capabilities"""
    
    def __init__(self):
        # Initialize audio with error handling
        self.audio_available = self._init_audio()
        
        self.current_song = None
        self.is_playing = False
        self.is_paused = False
        self.should_stop = False
        self.scheduler_thread = None
        self.current_category = None
        self.manual_mode = False
        self.volume = 0.7
        
        # Set initial volume if audio is available
        if self.audio_available:
            pygame.mixer.music.set_volume(self.volume)
        
        # Music collections
        self.music_collections = {}
        self._load_music_collections()
        
        # Initialize database
        self._init_database()
        
        # Start scheduler
        self._start_scheduler()
        
        logger.info(f"Music Player initialized (Audio: {'Available' if self.audio_available else 'Unavailable'})")
    
    def _init_audio(self):
        """Initialize audio with fallback options and error handling"""
        audio_drivers = ['alsa', 'pulse', 'oss', 'dummy']
        
        for driver in audio_drivers:
            try:
                os.environ['SDL_AUDIODRIVER'] = driver
                pygame.mixer.pre_init(frequency=22050, size=-16, channels=2, buffer=512)
                pygame.mixer.init()
                
                # Test if audio actually works
                pygame.mixer.music.set_volume(0.1)
                
                logger.info(f"Audio initialized successfully with {driver} driver")
                return True
                
            except pygame.error as e:
                logger.warning(f"Failed to initialize audio with {driver} driver: {e}")
                continue
            except Exception as e:
                logger.warning(f"Unexpected error with {driver} driver: {e}")
                continue
        
        # If all drivers fail, try without specifying driver
        try:
            if 'SDL_AUDIODRIVER' in os.environ:
                del os.environ['SDL_AUDIODRIVER']
            
            pygame.mixer.pre_init(frequency=22050, size=-16, channels=2, buffer=512)
            pygame.mixer.init()
            pygame.mixer.music.set_volume(0.1)
            
            logger.info("Audio initialized successfully with default driver")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize audio with any driver: {e}")
            logger.warning("Running in audio-disabled mode - API will work but no sound will play")
            return False
    
    def _load_music_collections(self):
        """Load music files from all category folders"""
        for category, folder in Config.MUSIC_CATEGORIES.items():
            self.music_collections[category] = []
            if os.path.exists(folder):
                for file in os.listdir(folder):
                    if file.lower().endswith(('.mp3', '.wav', '.ogg', '.flac')):
                        self.music_collections[category].append(os.path.join(folder, file))
            
            logger.info(f"Loaded {len(self.music_collections[category])} songs for {category}")
    
    def _init_database(self):
        """Initialize the database for logging and history"""
        db_dir = os.path.dirname(Config.DATABASE_PATH)
        if db_dir:  # Only create if there's a directory path
            os.makedirs(db_dir, exist_ok=True)
        
        with sqlite3.connect(Config.DATABASE_PATH) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS play_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    song_name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    played_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    duration INTEGER,
                    manual_play BOOLEAN DEFAULT FALSE
                )
            ''')
            
            conn.execute('''
                CREATE TABLE IF NOT EXISTS schedule_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category TEXT NOT NULL,
                    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    ended_at TIMESTAMP
                )
            ''')
            
            conn.commit()
    
    def _start_scheduler(self):
        """Start the background scheduler thread"""
        self.scheduler_thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.scheduler_thread.start()
    
    def _run_scheduler(self):
        """Main scheduler loop"""
        logger.info("Music scheduler started")
        
        while not self.should_stop:
            try:
                if not self.manual_mode:
                    current_category, description = self._get_current_schedule_slot()
                    
                    # Check if we've moved to a different time slot
                    if current_category != self.current_category:
                        if self.is_playing:
                            self.stop_music()
                            logger.info(f"Schedule change: stopping current song")
                        
                        self.current_category = current_category
                        
                        if current_category:
                            logger.info(f"Now playing: {description}")
                            self._log_schedule_change(current_category)
                        else:
                            logger.info("Outside scheduled hours")
                    
                    # Play music if we're in a scheduled slot
                    if current_category and not self.is_playing:
                        # Check if audio is busy (only if audio is available)
                        audio_busy = self.audio_available and pygame.mixer.music.get_busy()
                        if not audio_busy:
                            self._play_random_from_category(current_category, scheduled=True)
                
                time.sleep(1)
                
            except Exception as e:
                logger.error(f"Error in scheduler: {e}")
                time.sleep(5)
    
    def _get_current_schedule_slot(self) -> Tuple[Optional[str], str]:
        """Get the current schedule slot based on time"""
        now = datetime.now().time()
        
        for start_time, end_time, category, description in Config.SCHEDULE_SLOTS:
            start = dt_time.fromisoformat(start_time)
            end = dt_time.fromisoformat(end_time)
            
            # Handle overnight schedules (crossing midnight)
            if start <= end:
                if start <= now <= end:
                    return category, description
            else:
                if now >= start or now <= end:
                    return category, description
        
        return None, "Outside Schedule"
    
    def _play_random_from_category(self, category: str, scheduled: bool = False) -> bool:
        """Play a random song from specified category"""
        songs = self.music_collections.get(category, [])
        if not songs:
            logger.warning(f"No songs available in category: {category}")
            return False
            
        song = random.choice(songs)
        return self.play_song(song, category, scheduled)
    
    def play_song(self, song_path: str, category: str = None, scheduled: bool = False) -> bool:
        """Play a specific song"""
        if not self.audio_available:
            logger.warning("Audio not available - simulating playback")
            self.current_song = song_path
            self.is_playing = True
            self.is_paused = False
            song_name = os.path.basename(song_path)
            logger.info(f"Simulating playback: {song_name}")
            self._log_played_song(song_name, category or 'manual', scheduled)
            return True
            
        try:
            pygame.mixer.music.load(song_path)
            pygame.mixer.music.play()
            self.current_song = song_path
            self.is_playing = True
            self.is_paused = False
            
            song_name = os.path.basename(song_path)
            logger.info(f"Playing: {song_name}")
            
            # Log the played song
            self._log_played_song(song_name, category or 'manual', scheduled)
            
            return True
            
        except Exception as e:
            logger.error(f"Error playing {song_path}: {e}")
            return False
    
    def stop_music(self):
        """Stop current music"""
        if self.audio_available:
            pygame.mixer.music.stop()
        self.is_playing = False
        self.is_paused = False
        self.current_song = None
        logger.info("Music stopped")
    
    def pause_music(self):
        """Pause current music"""
        if self.is_playing and not self.is_paused:
            if self.audio_available:
                pygame.mixer.music.pause()
            self.is_paused = True
            logger.info("Music paused")
    
    def resume_music(self):
        """Resume paused music"""
        if self.is_playing and self.is_paused:
            if self.audio_available:
                pygame.mixer.music.unpause()
            self.is_paused = False
            logger.info("Music resumed")
    
    def next_song(self, category: str = None):
        """Play next song in category or current category"""
        if category:
            self._play_random_from_category(category, scheduled=False)
        elif self.current_category:
            self._play_random_from_category(self.current_category, scheduled=False)
        else:
            # Play from main songs if no current category
            self._play_random_from_category('main_songs', scheduled=False)
    
    def set_volume(self, volume: float):
        """Set volume (0.0 to 1.0)"""
        self.volume = max(0.0, min(1.0, volume))
        if self.audio_available:
            pygame.mixer.music.set_volume(self.volume)
        logger.info(f"Volume set to {self.volume}")
    
    def set_manual_mode(self, manual: bool):
        """Enable or disable manual mode"""
        self.manual_mode = manual
        if manual and self.is_playing:
            self.stop_music()
        logger.info(f"Manual mode: {'enabled' if manual else 'disabled'}")
    
    def get_status(self) -> Dict:
        """Get current player status"""
        current_song_name = os.path.basename(self.current_song) if self.current_song else None
        
        return {
            'is_playing': self.is_playing,
            'is_paused': self.is_paused,
            'current_song': current_song_name,
            'current_category': self.current_category,
            'manual_mode': self.manual_mode,
            'volume': self.volume,
            'audio_available': self.audio_available,
            'pi_name': Config.PI_NAME,
            'pi_location': Config.PI_LOCATION,
            'music_collections': {
                category: len(songs) 
                for category, songs in self.music_collections.items()
            }
        }
    
    def get_schedule_info(self) -> Dict:
        """Get current schedule information"""
        current_category, description = self._get_current_schedule_slot()
        now = datetime.now().strftime("%H:%M:%S")
        
        return {
            'current_time': now,
            'current_category': current_category,
            'current_description': description,
            'schedule_slots': [
                {
                    'start_time': start,
                    'end_time': end,
                    'category': category,
                    'description': desc
                }
                for start, end, category, desc in Config.SCHEDULE_SLOTS
            ]
        }
    
    def _log_played_song(self, song_name: str, category: str, scheduled: bool):
        """Log the played song to database"""
        try:
            with sqlite3.connect(Config.DATABASE_PATH) as conn:
                conn.execute('''
                    INSERT INTO play_history (song_name, category, manual_play)
                    VALUES (?, ?, ?)
                ''', (song_name, category, not scheduled))
                conn.commit()
        except Exception as e:
            logger.error(f"Error logging played song: {e}")
    
    def _log_schedule_change(self, category: str):
        """Log schedule change"""
        try:
            with sqlite3.connect(Config.DATABASE_PATH) as conn:
                conn.execute('''
                    INSERT INTO schedule_log (category)
                    VALUES (?)
                ''', (category,))
                conn.commit()
        except Exception as e:
            logger.error(f"Error logging schedule change: {e}")
    
    def get_play_history(self, limit: int = 50) -> List[Dict]:
        """Get recent play history"""
        try:
            with sqlite3.connect(Config.DATABASE_PATH) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute('''
                    SELECT song_name, category, played_at, manual_play
                    FROM play_history
                    ORDER BY played_at DESC
                    LIMIT ?
                ''', (limit,))
                
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Error getting play history: {e}")
            return []
    
    def scan_music_folders(self):
        """Rescan music folders for new files"""
        self._load_music_collections()
        logger.info("Music folders rescanned")
    
    def shutdown(self):
        """Shutdown the music player"""
        self.should_stop = True
        self.stop_music()
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=5)
        logger.info("Music player shutdown")
