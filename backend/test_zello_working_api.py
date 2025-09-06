"""
Test Zello Work API with working credentials
"""
import asyncio
import httpx
import json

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
            
            # If redirected to console, we're logged in
            if "console" in str(login_response.url):
                print("✅ Successfully logged in via web interface!")
                
                # Now try to access API endpoints with session
                print("\n🔌 Test 2: Access API with session cookies")
                
                api_endpoints = [
                    "/api/users",
                    "/api/channels", 
                    "/console/api/users",
                    "/console/api/channels",
                    "/console/api/auth/status"
                ]
                
                for endpoint in api_endpoints:
                    try:
                        response = await client.get(f"{base_url}{endpoint}")
                        print(f"  {endpoint}: {response.status_code}")
                        if response.status_code == 200:
                            try:
                                data = response.json()
                                print(f"    ✅ Success! Found {len(data) if isinstance(data, list) else 'data'}")
                                if isinstance(data, list) and len(data) > 0:
                                    print(f"    Sample: {json.dumps(data[0], indent=2)[:150]}...")
                                elif isinstance(data, dict):
                                    print(f"    Data: {json.dumps(data, indent=2)[:150]}...")
                            except:
                                print(f"    Response: {response.text[:100]}...")
                    except Exception as e:
                        print(f"    Error: {e}")
                
            else:
                print("❌ Login failed - not redirected to console")
                
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_working_zello_api())
