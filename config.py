import os
from pathlib import Path
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Get user home directory (OS-independent)
    HOME_DIR = Path.home()
    
    # Project directories - using your preferred structure
    PLAYER_DIR = os.getenv('PLAYER_DIR', str(HOME_DIR / 'player'))
    MUSIC_BASE_DIR = os.getenv('MUSIC_BASE_DIR', str(HOME_DIR / 'songs'))
    
    # Music Storage Paths (relative to songs directory)
    MUSIC_FOLDER = MUSIC_BASE_DIR
    BIRDS_FOLDER = os.getenv('BIRDS_FOLDER', str(Path(MUSIC_BASE_DIR) / 'birds_chirping'))
    GAYATRI_FOLDER = os.getenv('GAYATRI_FOLDER', str(Path(MUSIC_BASE_DIR) / 'gayatri_mantra'))
    MAIN_FOLDER = os.getenv('MAIN_FOLDER', str(Path(MUSIC_BASE_DIR) / 'main_songs'))
    GOAN_FOLDER = os.getenv('GOAN_FOLDER', str(Path(MUSIC_BASE_DIR) / 'goan_songs'))
    ENGLISH_FOLDER = os.getenv('ENGLISH_FOLDER', str(Path(MUSIC_BASE_DIR) / 'english_songs'))
    
    # Database and Logging (stored in player directory)
    DATABASE_PATH = os.getenv('DATABASE_PATH', str(Path(PLAYER_DIR) / 'data' / 'music_player.db'))
    LOG_FILE = os.getenv('LOG_FILE', str(Path(PLAYER_DIR) / 'logs' / 'music_player.log'))
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    # Flask Configuration
    WEB_PORT = int(os.getenv('WEB_PORT', 5000))
    WEB_HOST = os.getenv('WEB_HOST', '0.0.0.0')
    
    # Authentication
    SECRET_KEY = os.getenv('SECRET_KEY', 'change-this-to-a-random-secret-key')
    ACCESS_TOKEN_EXPIRE_HOURS = int(os.getenv('ACCESS_TOKEN_EXPIRE_HOURS', 168))
    
    # Pi Identification
    PI_NAME = os.getenv('PI_NAME', 'Pi-Music-Player')
    PI_LOCATION = os.getenv('PI_LOCATION', 'Resort-Area')
    
    # Schedule Configuration
    START_TIME = os.getenv('START_TIME', '06:30')
    END_TIME = os.getenv('END_TIME', '23:30')
    GAYATRI_TIMES = os.getenv('GAYATRI_TIMES', '06:59,19:00').split(',')
    GAYATRI_DURATION = int(os.getenv('GAYATRI_DURATION', 240))
    
    # WebSocket Configuration
    WEBSOCKET_PING_INTERVAL = int(os.getenv('WEBSOCKET_PING_INTERVAL', 25))
    WEBSOCKET_PING_TIMEOUT = int(os.getenv('WEBSOCKET_PING_TIMEOUT', 60))
    
    # File Upload
    MAX_UPLOAD_SIZE = int(os.getenv('MAX_UPLOAD_SIZE', 104857600))
    UPLOAD_CHUNK_SIZE = int(os.getenv('UPLOAD_CHUNK_SIZE', 1048576))
    
    # Storage Monitoring
    STORAGE_CHECK_INTERVAL = int(os.getenv('STORAGE_CHECK_INTERVAL', 30))
    STORAGE_WARNING_THRESHOLD = float(os.getenv('STORAGE_WARNING_THRESHOLD', 0.9))
    
    # Music Categories
    MUSIC_CATEGORIES = {
        'birds_chirping': BIRDS_FOLDER,
        'gayatri_mantra': GAYATRI_FOLDER,
        'main_songs': MAIN_FOLDER,
        'goan_songs': GOAN_FOLDER,
        'english_songs': ENGLISH_FOLDER
    }
    
    # Schedule Time Slots
    SCHEDULE_SLOTS = [
        ('06:30', '06:59', 'birds_chirping', 'Birds Chirping'),
        ('06:59', '07:04', 'gayatri_mantra', 'Gayatri Mantra'),
        ('07:04', '09:30', 'birds_chirping', 'Birds Chirping'),
        ('09:30', '20:30', 'main_songs', 'Main Songs'),
        ('20:30', '22:30', 'goan_songs', 'Goan Songs'),
        ('22:30', '23:30', 'english_songs', 'English Songs')
    ]
