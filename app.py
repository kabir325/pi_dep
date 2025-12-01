import os
import sys
import logging
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import threading
import time
from datetime import datetime

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config
from music_player import MusicPlayer
from auth import AuthManager

# Ensure log directory exists
log_dir = os.path.dirname(Config.LOG_FILE)
if log_dir:
    os.makedirs(log_dir, exist_ok=True)

# Configure logging
logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(Config.LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = Config.SECRET_KEY
CORS(app)

# Initialize SocketIO
socketio = SocketIO(app, cors_allowed_origins="*", ping_interval=Config.WEBSOCKET_PING_INTERVAL, ping_timeout=Config.WEBSOCKET_PING_TIMEOUT)

# Initialize components
music_player = MusicPlayer()
auth_manager = AuthManager()

# Global variables
connected_clients = set()

def setup_routes():
    """Setup all API routes"""
    
    @app.route('/api/health', methods=['GET'])
    def health_check():
        """Health check endpoint"""
        return jsonify({
            'success': True,
            'status': 'healthy',
            'pi_name': Config.PI_NAME,
            'pi_location': Config.PI_LOCATION,
            'timestamp': datetime.now().isoformat()
        })
    
    @app.route('/api/auth/login', methods=['POST'])
    def login():
        """Login endpoint"""
        try:
            data = request.get_json()
            password = data.get('password')
            
            if not password:
                return jsonify({'success': False, 'error': 'Password required'}), 400
            
            user = auth_manager.authenticate_user(password)
            if not user:
                return jsonify({'success': False, 'error': 'Invalid password'}), 401
            
            access_token = auth_manager.create_access_token(data=user)
            
            return jsonify({
                'success': True,
                'access_token': access_token,
                'token_type': 'bearer',
                'user': user
            })
            
        except Exception as e:
            logger.error(f"Login error: {e}")
            return jsonify({'success': False, 'error': 'Internal server error'}), 500
    
    @app.route('/api/status', methods=['GET'])
    def get_status():
        """Get current player status"""
        try:
            status = music_player.get_status()
            schedule_info = music_player.get_schedule_info()
            
            return jsonify({
                'success': True,
                'status': status,
                'schedule': schedule_info,
                'timestamp': datetime.now().isoformat()
            })
        except Exception as e:
            logger.error(f"Status error: {e}")
            return jsonify({'success': False, 'error': 'Internal server error'}), 500
    
    @app.route('/api/control/play', methods=['POST'])
    def play():
        """Play music"""
        try:
            data = request.get_json() or {}
            song_path = data.get('song_path')
            category = data.get('category')
            
            if song_path:
                success = music_player.play_song(song_path, category)
            elif category:
                success = music_player._play_random_from_category(category)
            else:
                success = music_player.next_song()
            
            if success:
                _broadcast_status()
                return jsonify({'success': True, 'message': 'Music started'})
            else:
                return jsonify({'success': False, 'error': 'Failed to play music'}), 400
                
        except Exception as e:
            logger.error(f"Play error: {e}")
            return jsonify({'success': False, 'error': 'Internal server error'}), 500
    
    @app.route('/api/control/stop', methods=['POST'])
    def stop():
        """Stop music"""
        try:
            music_player.stop_music()
            _broadcast_status()
            return jsonify({'success': True, 'message': 'Music stopped'})
        except Exception as e:
            logger.error(f"Stop error: {e}")
            return jsonify({'success': False, 'error': 'Internal server error'}), 500
    
    @app.route('/api/control/pause', methods=['POST'])
    def pause():
        """Pause music"""
        try:
            music_player.pause_music()
            _broadcast_status()
            return jsonify({'success': True, 'message': 'Music paused'})
        except Exception as e:
            logger.error(f"Pause error: {e}")
            return jsonify({'success': False, 'error': 'Internal server error'}), 500
    
    @app.route('/api/control/resume', methods=['POST'])
    def resume():
        """Resume music"""
        try:
            music_player.resume_music()
            _broadcast_status()
            return jsonify({'success': True, 'message': 'Music resumed'})
        except Exception as e:
            logger.error(f"Resume error: {e}")
            return jsonify({'success': False, 'error': 'Internal server error'}), 500
    
    @app.route('/api/control/next', methods=['POST'])
    def next_song():
        """Play next song"""
        try:
            data = request.get_json() or {}
            category = data.get('category')
            
            music_player.next_song(category)
            _broadcast_status()
            return jsonify({'success': True, 'message': 'Next song started'})
        except Exception as e:
            logger.error(f"Next song error: {e}")
            return jsonify({'success': False, 'error': 'Internal server error'}), 500
    
    @app.route('/api/control/volume', methods=['POST'])
    def set_volume():
        """Set volume"""
        try:
            data = request.get_json()
            volume = data.get('volume')
            
            if volume is None:
                return jsonify({'success': False, 'error': 'Volume required'}), 400
            
            if not isinstance(volume, (int, float)) or not 0 <= volume <= 1:
                return jsonify({'success': False, 'error': 'Volume must be between 0 and 1'}), 400
            
            music_player.set_volume(volume)
            _broadcast_status()
            return jsonify({'success': True, 'message': f'Volume set to {volume}'})
            
        except Exception as e:
            logger.error(f"Volume error: {e}")
            return jsonify({'success': False, 'error': 'Internal server error'}), 500
    
    @app.route('/api/control/manual', methods=['POST'])
    def set_manual_mode():
        """Set manual mode"""
        try:
            data = request.get_json()
            manual = data.get('manual')
            
            if manual is None:
                return jsonify({'success': False, 'error': 'Manual mode required'}), 400
            
            music_player.set_manual_mode(bool(manual))
            _broadcast_status()
            return jsonify({'success': True, 'message': f'Manual mode {"enabled" if manual else "disabled"}'})
            
        except Exception as e:
            logger.error(f"Manual mode error: {e}")
            return jsonify({'success': False, 'error': 'Internal server error'}), 500
    
    @app.route('/api/music/categories', methods=['GET'])
    def get_categories():
        """Get music categories and song counts"""
        try:
            categories = {}
            for category, folder in Config.MUSIC_CATEGORIES.items():
                songs = music_player.music_collections.get(category, [])
                categories[category] = {
                    'name': category.replace('_', ' ').title(),
                    'folder': folder,
                    'song_count': len(songs),
                    'songs': [os.path.basename(song) for song in songs[:10]]  # First 10 songs
                }
            
            return jsonify({'success': True, 'categories': categories})
            
        except Exception as e:
            logger.error(f"Categories error: {e}")
            return jsonify({'success': False, 'error': 'Internal server error'}), 500
    
    @app.route('/api/music/history', methods=['GET'])
    def get_history():
        """Get play history"""
        try:
            limit = request.args.get('limit', 50, type=int)
            history = music_player.get_play_history(limit)
            
            return jsonify({'success': True, 'history': history})
            
        except Exception as e:
            logger.error(f"History error: {e}")
            return jsonify({'success': False, 'error': 'Internal server error'}), 500
    
    @app.route('/api/music/scan', methods=['POST'])
    def scan_music():
        """Rescan music folders"""
        try:
            music_player.scan_music_folders()
            _broadcast_status()
            return jsonify({'success': True, 'message': 'Music folders rescanned'})
            
        except Exception as e:
            logger.error(f"Scan error: {e}")
            return jsonify({'success': False, 'error': 'Internal server error'}), 500
    
    @app.route('/api/system/info', methods=['GET'])
    def get_system_info():
        """Get system information"""
        try:
            import psutil
            
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Memory usage
            memory = psutil.virtual_memory()
            
            # Disk usage
            disk = psutil.disk_usage(Config.MUSIC_FOLDER)
            
            # System uptime
            uptime = time.time() - psutil.boot_time()
            
            return jsonify({
                'success': True,
                'system': {
                    'cpu_percent': cpu_percent,
                    'memory_percent': memory.percent,
                    'memory_total_gb': round(memory.total / (1024**3), 2),
                    'memory_available_gb': round(memory.available / (1024**3), 2),
                    'disk_total_gb': round(disk.total / (1024**3), 2),
                    'disk_free_gb': round(disk.free / (1024**3), 2),
                    'disk_usage_percent': round((disk.used / disk.total) * 100, 1),
                    'uptime_hours': round(uptime / 3600, 2)
                },
                'pi': {
                    'name': Config.PI_NAME,
                    'location': Config.PI_LOCATION,
                    'music_folder': Config.MUSIC_FOLDER
                }
            })
            
        except Exception as e:
            logger.error(f"System info error: {e}")
            return jsonify({'success': False, 'error': 'Internal server error'}), 500

def setup_websocket():
    """Setup WebSocket handlers"""
    
    @socketio.on('connect')
    def handle_connect():
        """Handle client connection"""
        connected_clients.add(request.sid)
        logger.info(f"Client connected: {request.sid}")
        
        # Send current status to new client
        emit('status_update', music_player.get_status())
        emit('schedule_update', music_player.get_schedule_info())
    
    @socketio.on('disconnect')
    def handle_disconnect():
        """Handle client disconnection"""
        connected_clients.discard(request.sid)
        logger.info(f"Client disconnected: {request.sid}")
    
    @socketio.on('get_status')
    def handle_get_status():
        """Handle status request"""
        emit('status_update', music_player.get_status())
        emit('schedule_update', music_player.get_schedule_info())

def _broadcast_status():
    """Broadcast status update to all connected clients"""
    try:
        socketio.emit('status_update', music_player.get_status())
    except Exception as e:
        logger.error(f"Error broadcasting status: {e}")

def _broadcast_schedule():
    """Broadcast schedule update to all connected clients"""
    try:
        socketio.emit('schedule_update', music_player.get_schedule_info())
    except Exception as e:
        logger.error(f"Error broadcasting schedule: {e}")

def status_broadcaster():
    """Background thread to broadcast status updates"""
    while True:
        try:
            _broadcast_status()
            time.sleep(5)  # Broadcast every 5 seconds
        except Exception as e:
            logger.error(f"Error in status broadcaster: {e}")
            time.sleep(10)

def main():
    """Main application entry point"""
    logger.info(f"Starting {Config.PI_NAME} at {Config.PI_LOCATION}")
    
    # Setup routes and WebSocket
    setup_routes()
    setup_websocket()
    
    # Start status broadcaster thread
    broadcaster_thread = threading.Thread(target=status_broadcaster, daemon=True)
    broadcaster_thread.start()
    
    # Create music directories if they don't exist
    for folder in Config.MUSIC_CATEGORIES.values():
        os.makedirs(folder, exist_ok=True)
    
    logger.info(f"Server starting on {Config.WEB_HOST}:{Config.WEB_PORT}")
    
    try:
        socketio.run(
            app,
            host=Config.WEB_HOST,
            port=Config.WEB_PORT,
            debug=False,
            use_reloader=False
        )
    except KeyboardInterrupt:
        logger.info("Shutting down...")
        music_player.shutdown()
    except Exception as e:
        logger.error(f"Server error: {e}")
        music_player.shutdown()

if __name__ == '__main__':
    main()
