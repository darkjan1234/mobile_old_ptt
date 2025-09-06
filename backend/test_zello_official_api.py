"""
Test using official Zello Work API format from documentation
"""
import asyncio
import httpx
import json
import base64

async def test_official_zello_api():
    """Test using the official Zello Work API format"""
    base_url = "https://pttregion12.zellowork.com"
    username = "admin"
    password = "123qwe"
    
    print("📚 Testing Official Zello Work API Format...")
    print("=" * 60)
    
    async with httpx.AsyncClient() as client:
        
        # Test 1: Official API login format
        print("🔑 Test 1: Official API Login")
        try:
            # According to Zello Work API docs, the format should be:
            response = await client.post(
                f"{base_url}/api/auth/login",
                json={
                    "username": username,
                    "password": password
                },
                headers={
                    "Content-Type": "application/json",
                    "User-Agent": "PTT-System/1.0"
                },
                timeout=10.0
            )
            print(f"Status: {response.status_code}")
            print(f"Response: {response.text[:500]}")
        except Exception as e:
            print(f"Error: {e}")
        
        # Test 2: Try with network parameter
        print("\n🌐 Test 2: With network parameter")
        try:
            response = await client.post(
                f"{base_url}/login",
                data={
                    "username": username,
                    "password": password,
                    "network": "pttregion12"
                },
                timeout=10.0
            )
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                try:
                    result = response.json()
                    print(f"Response: {json.dumps(result, indent=2)}")
                except:
                    print(f"Response: {response.text[:500]}")
        except Exception as e:
            print(f"Error: {e}")
        
        # Test 3: Basic Authentication
        print("\n🔐 Test 3: Basic Authentication")
        try:
            auth_string = base64.b64encode(f"{username}:{password}".encode()).decode()
            response = await client.get(
                f"{base_url}/api",
                headers={
                    "Authorization": f"Basic {auth_string}",
                    "Content-Type": "application/json"
                },
                timeout=10.0
            )
            print(f"Status: {response.status_code}")
            print(f"Response: {response.text[:500]}")
        except Exception as e:
            print(f"Error: {e}")
        
        # Test 4: Check if credentials are correct by trying web login
        print("\n🌐 Test 4: Web interface check")
        try:
            # Get login page first
            login_page = await client.get(f"{base_url}/login")
            print(f"Login page: {login_page.status_code}")
            
            # Try to find any CSRF tokens or hidden fields
            if "csrf" in login_page.text.lower() or "token" in login_page.text.lower():
                print("⚠️  CSRF token might be required")
            
            # Check if there are any hints about the correct format
            if "username" in login_page.text and "password" in login_page.text:
                print("✅ Username/password fields found in web interface")
                
        except Exception as e:
            print(f"Error: {e}")
        
        # Test 5: Try different field names
        print("\n📝 Test 5: Different field names")
        field_combinations = [
            {"user": username, "pwd": password},
            {"login": username, "password": password},
            {"email": username, "password": password},
            {"username": username, "pass": password}
        ]
        
        for fields in field_combinations:
            try:
                response = await client.post(
                    f"{base_url}/login",
                    data=fields,
                    timeout=5.0
                )
                print(f"Fields {list(fields.keys())}: {response.status_code}")
                if response.status_code == 200:
                    try:
                        result = response.json()
                        if result.get("status") != "Bad request (server doesn't know how to handle it)":
                            print(f"  Success! Response: {json.dumps(result, indent=2)[:200]}")
                    except:
                        pass
            except Exception as e:
                print(f"  Error: {str(e)[:50]}")

if __name__ == "__main__":
    asyncio.run(test_official_zello_api())
