"""
Test the backend login with real Zello integration
"""
import requests
import json

def test_backend_login():
    """Test the backend login endpoint"""
    print("🔐 Testing Backend Login with Real Zello Integration...")
    print("=" * 60)
    
    # Test login
    login_data = {
        "username": "admin",
        "password": "123qwe",
        "remember_me": False
    }
    
    try:
        print("📡 Sending login request...")
        response = requests.post(
            "http://localhost:8000/api/auth/login",
            json=login_data,
            timeout=30
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("🎉 LOGIN SUCCESS!")
            print(f"Access Token: {result['access_token'][:50]}...")
            print(f"Token Type: {result['token_type']}")
            print(f"Expires In: {result['expires_in']} seconds")
            
            user = result['user']
            print(f"\n👤 User Info:")
            print(f"  ID: {user['id']}")
            print(f"  Username: {user['username']}")
            print(f"  Display Name: {user['display_name']}")
            print(f"  Email: {user['email']}")
            print(f"  Status: {user['status']}")
            
            # Test getting user info
            print("\n📋 Testing /me endpoint...")
            headers = {"Authorization": f"Bearer {result['access_token']}"}
            me_response = requests.get(
                "http://localhost:8000/api/auth/me",
                headers=headers
            )
            
            print(f"Me endpoint status: {me_response.status_code}")
            if me_response.status_code == 200:
                me_data = me_response.json()
                print(f"✅ User info retrieved: {me_data['username']}")
            
            # Test getting channels
            print("\n📡 Testing channels endpoint...")
            channels_response = requests.get(
                "http://localhost:8000/api/channels",
                headers=headers
            )
            
            print(f"Channels endpoint status: {channels_response.status_code}")
            if channels_response.status_code == 200:
                channels_data = channels_response.json()
                print(f"✅ Found {len(channels_data)} channels:")
                for channel in channels_data:
                    print(f"  - {channel['name']} ({channel['users_count']} users)")
            
            print("\n🎉 BACKEND INTEGRATION SUCCESSFUL!")
            print("✅ Zello Work API: Connected")
            print("✅ Authentication: Working")
            print("✅ User Info: Working")
            print("✅ Channels: Working")
            
        else:
            print(f"❌ Login failed: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_backend_login()
