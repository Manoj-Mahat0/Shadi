import requests
import time

def check_server():
    try:
        response = requests.get('http://127.0.0.1:8000/')
        print(f"Server is running! Status code: {response.status_code}")
        print(f"Response: {response.json()}")
        return True
    except requests.exceptions.ConnectionError:
        print("Server is not running or not accessible")
        return False
    except Exception as e:
        print(f"Error checking server: {e}")
        return False

if __name__ == "__main__":
    print("Checking if server is running...")
    if check_server():
        print("Server is accessible!")
    else:
        print("Server is not accessible. Please start the server.")