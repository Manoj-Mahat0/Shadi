"""
Final JWT Implementation Test
This script tests the complete JWT authentication flow for the BE Shadi platform.
"""

import sys
import os

# Add the Backend directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from app.utils.jwt_utils import create_access_token, create_refresh_token, decode_token
from datetime import timedelta

def test_jwt_implementation():
    """Test the complete JWT implementation"""
    print("=== JWT Implementation Test ===\n")
    
    # 1. Create a test user payload
    user_data = {
        "sub": "123",  # User ID as string
        "email": "test.vendor@beshadi.com",
        "role": "vendor"  # Role for authorization
    }
    
    print("1. Creating JWT tokens...")
    # 2. Create access token (30 minutes expiration)
    access_token = create_access_token(
        data=user_data, 
        expires_delta=timedelta(minutes=30)
    )
    print(f"   Access Token: {access_token[:50]}...")
    
    # 3. Create refresh token (7 days expiration)
    refresh_token = create_refresh_token(data=user_data)
    print(f"   Refresh Token: {refresh_token[:50]}...")
    
    print("\n2. Decoding JWT tokens...")
    # 4. Decode access token
    decoded_access = decode_token(access_token)
    if decoded_access:
        print(f"   Decoded Access Token: {decoded_access}")
    else:
        print("   ERROR: Failed to decode access token")
        return False
    
    # 5. Decode refresh token
    decoded_refresh = decode_token(refresh_token)
    if decoded_refresh:
        print(f"   Decoded Refresh Token: {decoded_refresh}")
    else:
        print("   ERROR: Failed to decode refresh token")
        return False
    
    print("\n3. Validating token contents...")
    # 6. Validate token contents
    if decoded_access.get("sub") == user_data["sub"] and \
       decoded_access.get("email") == user_data["email"] and \
       decoded_access.get("role") == user_data["role"]:
        print("   ✓ User data correctly encoded in token")
    else:
        print("   ✗ User data mismatch in token")
        return False
    
    # 7. Check expiration
    if "exp" in decoded_access:
        print("   ✓ Expiration timestamp present in token")
    else:
        print("   ✗ Missing expiration timestamp")
        return False
    
    print("\n4. Testing token security...")
    # 8. Test token tampering detection
    tampered_token = access_token[:-5] + "XXXXX"
    tampered_decode = decode_token(tampered_token)
    if tampered_decode is None:
        print("   ✓ Token tampering correctly detected")
    else:
        print("   ✗ Token tampering not detected")
        return False
    
    print("\n=== JWT Implementation Test PASSED ===")
    print("All security features are working correctly!")
    return True

if __name__ == "__main__":
    try:
        success = test_jwt_implementation()
        if success:
            print("\n🎉 JWT security implementation is ready for production!")
        else:
            print("\n❌ JWT security implementation has issues that need fixing.")
    except Exception as e:
        print(f"\n💥 Unexpected error during JWT test: {e}")
        import traceback
        traceback.print_exc()