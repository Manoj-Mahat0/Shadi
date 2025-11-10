import requests
import json

def test_registration():
    """Test user registration endpoint"""
    url = "http://127.0.0.1:8000/api/v1/auth/register"
    data = {
        "full_name": "John Doe",
        "email": "john.doe3@example.com",
        "phone": "+1234567896",
        "password": "Password123!",
        "gender": "MALE",
        "date_of_birth": "1998-01-01T00:00:00"
    }
    
    try:
        response = requests.post(url, json=data)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        print(f"Headers: {response.headers}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_registration()