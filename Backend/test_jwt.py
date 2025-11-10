import sys
import os
from typing import Optional

# Add the Backend directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__)))

import jwt
from datetime import datetime, timedelta

# JWT configuration
SECRET_KEY = "your-secret-key-here-change-in-production"
ALGORITHM = "HS256"

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_token(token: str):
    """Decode JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        print("Token has expired")
        return None
    except jwt.InvalidTokenError as e:
        print(f"Invalid token: {e}")
        return None

# Test JWT functionality
if __name__ == "__main__":
    # Create a test token - user ID should be a string
    user_data = {"sub": "1", "email": "test@example.com"}
    
    # Create access token
    access_token = create_access_token(user_data, expires_delta=timedelta(minutes=30))
    print(f"Access Token: {access_token}")
    
    # Decode token
    try:
        decoded_access = decode_token(access_token)
        print(f"Decoded Access Token: {decoded_access}")
    except Exception as e:
        print(f"Error decoding access token: {e}")
        import traceback
        traceback.print_exc()
    
    print("JWT functionality test completed!")