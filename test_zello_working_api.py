"""
Test Zello Work API with working credentials
"""
import asyncio
import httpx
import json
from urllib.parse import urlencode

async def test_working_zello_api():
    """Test Zello API with confirmed working credentials"""
    base_url = "https://pttregion12.zellowork.com"
    username = "admin"
    password = "123qwe"
    
    print("🎯 Testing Zello Work API with Confirmed Working Credentials...")
    print("=" * 70)
    
    async with httpx.AsyncClient(follow_redirects=True) as client:
        
        # Test 1: Get session cookies first (like web login)
        print("🍪 Test 1: Establish session like web login")
        try:
            # Get login page to establish session
            login_page = await client.get(f"{base_url}/login")
            print(f"Login page: {login_page.status_code}")
            print(f"Cookies: {client.cookies}")
            
            # Try to login like the web interface does
            login_response = await client.post(
                f"{base_url}/login",
                data={
                    "username": username,
                    "password": password
                },
                headers={
                    "Content-Type": "application/x-www-form-urlencoded",
                    "Referer": f"{base_url}/login"
                }
            )
            print(f"Login response: {login_response.status_code}")
            print(f"Final URL: {login_response.url}")
            print(f"Updated cookies: {client.cookies}")
            
            # If redirected to console, we're logged in
            if "console" in str(login_response.url):
                print("✅ Successfully logged in via web interface!")
                
                # Now try to access API endpoints with session
                print("\n🔌 Test 2: Access API with session cookies")
                
                api_endpoints = [
                    "/api/users",
                    "/api/channels", 
                    "/api/auth/status",
                    "/api/user/current",
                    "/console/api/users",
                    "/console/api/channels"
                ]
                
                for endpoint in api_endpoints:
                    try:
                        response = await client.get(f"{base_url}{endpoint}")
                        print(f"  {endpoint}: {response.status_code}")
                        if response.status_code == 200:
                            try:
                                data = response.json()
                                print(f"    Success! Data: {json.dumps(data, indent=2)[:200]}...")
                            except:
                                print(f"    Response: {response.text[:100]}...")
                    except Exception as e:
                        print(f"    Error: {e}")
                
                # Test 3: Try to get user info
                print("\n👤 Test 3: Get current user info")
                try:
                    user_response = await client.get(f"{base_url}/console/users/admin")
                    print(f"User info: {user_response.status_code}")
                    if user_response.status_code == 200:
                        print(f"User data: {user_response.text[:300]}")
                except Exception as e:
                    print(f"Error: {e}")
                
                # Test 4: Try to get channels
                print("\n📡 Test 4: Get channels")
                try:
                    channels_response = await client.get(f"{base_url}/console/channels")
                    print(f"Channels: {channels_response.status_code}")
                    if channels_response.status_code == 200:
                        print(f"Channels data: {channels_response.text[:300]}")
                except Exception as e:
                    print(f"Error: {e}")
                    
            else:
                print("❌ Login failed - not redirected to console")
                print(f"Response: {login_response.text[:500]}")
                
        except Exception as e:
            print(f"Error: {e}")
        
        # Test 5: Try direct API authentication
        print("\n🔑 Test 5: Direct API authentication methods")
        
        # Method A: JSON API login
        try:
            api_login = await client.post(
                f"{base_url}/api/login",
                json={"username": username, "password": password},
                headers={"Content-Type": "application/json"}
            )
            print(f"JSON API login: {api_login.status_code}")
            if api_login.status_code == 200:
                try:
                    result = api_login.json()
                    print(f"API login result: {json.dumps(result, indent=2)}")
                except:
                    print(f"API response: {api_login.text}")
        except Exception as e:
            print(f"JSON API error: {e}")
        
        # Method B: Try with session token extraction
        print("\n🎫 Test 6: Extract session token")
        try:
            # Look for session tokens in cookies or response
            for cookie_name, cookie_value in client.cookies.items():
                if 'session' in cookie_name.lower() or 'token' in cookie_name.lower():
                    print(f"Found potential session: {cookie_name} = {cookie_value[:20]}...")
                    
                    # Try using this as API token
                    api_response = await client.get(
                        f"{base_url}/api/channels",
                        headers={"Authorization": f"Bearer {cookie_value}"}
                    )
                    print(f"API with token: {api_response.status_code}")
                    
        except Exception as e:
            print(f"Token extraction error: {e}")

if __name__ == "__main__":
    asyncio.run(test_working_zello_api())
