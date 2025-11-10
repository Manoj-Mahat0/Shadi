import requests
import json

# Test profile creation
url = "http://localhost:8000/api/v1/profiles/"
token = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJzdWIiOjMsImVtYWlsIjoiYUBnbWFpbC5jb20iLCJleHAiOjE3NjI3MTQzNjN9.pSSCNE5V2PekvlIpPxnTqWdJWXBaVfMgYTgZEowQoRg"

headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}

data = {
    "personal_info": None,
    "education_career": None,
    "family_details": None,
    "religious_cultural_info": None,
    "partner_preferences": None,
    "about_me": None
}

response = requests.post(url, headers=headers, json=data)
print(f"Status Code: {response.status_code}")
print(f"Response: {response.text}")