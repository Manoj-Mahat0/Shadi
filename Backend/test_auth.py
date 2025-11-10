import sys
import os

# Add the Backend directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from app.utils.jwt_utils import create_access_token
from app.middleware.jwt_middleware import get_current_user_from_token
from datetime import timedelta

# Test authentication functionality
if __name__ == "__main__":
    # Create a test token for user ID 1
    user_data = {"sub": "1", "email": "test@example.com"}
    
    # Create access token
    access_token = create_access_token(user_data, expires_delta=timedelta(minutes=30))
    print(f"Access Token: {access_token}")
    
    # Test authentication with token
    try:
        # Format token as Bearer token
        bearer_token = f"Bearer {access_token}"
        print(f"Bearer Token: {bearer_token}")
        
        # This would normally get the user from the database
        # For now, we'll just test that the token decoding works
        from app.utils.jwt_utils import decode_token
        if bearer_token.startswith("Bearer "):
            token = bearer_token[7:]
            payload = decode_token(token)
            print(f"Decoded payload: {payload}")
            
            if payload:
                user_id = payload.get("sub")
                email = payload.get("email")
                print(f"User ID: {user_id}, Email: {email}")
                print("Authentication test completed successfully!")
            else:
                print("Failed to decode token")
        else:
            print("Invalid token format")
            
    except Exception as e:
        print(f"Error during authentication test: {e}")
        import traceback
        traceback.print_exc()