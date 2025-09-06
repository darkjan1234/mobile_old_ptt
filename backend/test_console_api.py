"""
Test Zello Work Console API endpoints directly
"""
import asyncio
import httpx
import json

async def test_console_api():
    """Test console API endpoints"""
    base_url = "https://pttregion12.zellowork.com"
    username = "admin"
    password = "123qwe"
    
    print("🖥️  Testing Zello Work Console API...")
    print("=" * 50)
    
    async with httpx.AsyncClient(follow_redirects=True) as client:
        
        # Test 1: Try to access console directly
        print("🔐 Test 1: Direct console access")
        try:
            console_response = await client.get(
                f"{base_url}/console",
                auth=(username, password)
            )
            print(f"Console access: {console_response.status_code}")
            print(f"Final URL: {console_response.url}")
            
            if console_response.status_code == 200:
                print("✅ Console accessible!")
                
                # Test console API endpoints
                print("\n📡 Test 2: Console API endpoints")
                
                endpoints = [
                    "/console/api/users",
                    "/console/api/channels",
                    "/console/api/network",
                    "/console/api/status"
                ]
                
                for endpoint in endpoints:
                    try:
                        response = await client.get(
                            f"{base_url}{endpoint}",
                            auth=(username, password)
                        )
                        print(f"  {endpoint}: {response.status_code}")
                        if response.status_code == 200:
                            try:
                                data = response.json()
                                print(f"    ✅ JSON data received")
                                if isinstance(data, list):
                                    print(f"    Found {len(data)} items")
                                    if len(data) > 0:
                                        print(f"    Sample: {json.dumps(data[0], indent=2)[:100]}...")
                                else:
                                    print(f"    Data: {json.dumps(data, indent=2)[:100]}...")
                            except:
                                print(f"    Text response: {response.text[:100]}...")
                    except Exception as e:
                        print(f"    Error: {e}")
                        
        except Exception as e:
            print(f"Console access error: {e}")
        
        # Test 2: Try session-based approach
        print("\n🍪 Test 3: Session-based API access")
        try:
            # First establish session
            session = await client.post(
                f"{base_url}/login",
                data={"username": username, "password": password}
            )
            print(f"Session login: {session.status_code}")
            
            # Then try API calls with session
            api_response = await client.get(f"{base_url}/console/api/users")
            print(f"API with session: {api_response.status_code}")
            
            if api_response.status_code == 200:
                try:
                    users = api_response.json()
                    print(f"✅ Users API working! Found {len(users)} users")
                    for user in users[:3]:  # Show first 3 users
                        print(f"  - {user.get('name', 'Unknown')} ({user.get('username', 'no-username')})")
                except:
                    print(f"Response: {api_response.text[:200]}")
                    
        except Exception as e:
            print(f"Session API error: {e}")
        
        # Test 3: Try different authentication headers
        print("\n🔑 Test 4: Different auth methods")
        
        auth_methods = [
            {"name": "Basic Auth", "headers": {"Authorization": f"Basic {username}:{password}"}},
            {"name": "Bearer Token", "headers": {"Authorization": f"Bearer {username}:{password}"}},
            {"name": "X-Auth", "headers": {"X-Auth-User": username, "X-Auth-Pass": password}},
            {"name": "Custom Headers", "headers": {"X-Username": username, "X-Password": password}}
        ]
        
        for method in auth_methods:
            try:
                response = await client.get(
                    f"{base_url}/console/api/users",
                    headers=method["headers"]
                )
                print(f"  {method['name']}: {response.status_code}")
                if response.status_code == 200:
                    print(f"    ✅ {method['name']} works!")
            except Exception as e:
                print(f"    Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_console_api())
