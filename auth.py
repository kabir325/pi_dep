import os
import hashlib
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict
from jose import JWTError, jwt
from passlib.context import CryptContext
from config import Config

logger = logging.getLogger(__name__)

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class AuthManager:
    """Authentication manager for Pi music player"""
    
    def __init__(self):
        self.secret_key = Config.SECRET_KEY
        self.algorithm = "HS256"
        self.access_token_expire_hours = Config.ACCESS_TOKEN_EXPIRE_HOURS
        
        # Default admin credentials (should be changed)
        self.admin_password_hash = self._get_password_hash("admin123")
    
    def _get_password_hash(self, password: str) -> str:
        """Hash a password"""
        return pwd_context.hash(password)
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash"""
        return pwd_context.verify(plain_password, hashed_password)
    
    def authenticate_user(self, password: str) -> Optional[Dict]:
        """Authenticate user with password"""
        if self.verify_password(password, self.admin_password_hash):
            return {
                "id": "admin",
                "name": "Administrator",
                "role": "admin"
            }
        return None
    
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Create JWT access token"""
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(hours=self.access_token_expire_hours)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[Dict]:
        """Verify JWT token and return payload"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except JWTError as e:
            logger.warning(f"Token verification failed: {e}")
            return None
    
    def get_current_user(self, token: str) -> Optional[Dict]:
        """Get current user from token"""
        payload = self.verify_token(token)
        if payload is None:
            return None
        
        user_id = payload.get("id")
        if user_id is None:
            return None
        
        return {
            "id": user_id,
            "name": payload.get("name", "Unknown"),
            "role": payload.get("role", "user")
        }
    
    def generate_pi_token(self) -> str:
        """Generate a token for this Pi to authenticate with EC2 proxy"""
        pi_data = {
            "id": Config.PI_NAME.lower().replace(" ", "-"),
            "name": Config.PI_NAME,
            "location": Config.PI_LOCATION,
            "role": "pi",
            "type": "music_player"
        }
        
        return self.create_access_token(pi_data)
