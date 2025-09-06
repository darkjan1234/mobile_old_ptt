"""
Simple test for backend login
"""
import requests
import json

# Test login
print("Testing login...")
try:
    response = requests.post(
        "http://localhost:8000/api/auth/login",
        json={
            "username": "admin",
            "password": "123qwe",
            "remember_me": False
        },
        timeout=30
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")
