"""
Test correct Zello Work login format
"""
import asyncio
import httpx
import json

async def test_zello_login():
    """Test different login formats for Zello Work"""
    base_url = "https://pttregion12.zellowork.com"
    username = "admin"
    password = "123qwe"
    
    print("🔐 Testing Zello Work Login Formats...")
    print("=" * 50)
    
    async with httpx.AsyncClient() as client:
        
        # Test 1: Form data login
        print("📝 Test 1: Form data login")
        try:
            response = await client.post(
                f"{base_url}/login",
                data={
                    "username": username,
                    "password": password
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
            else:
                print(f"Error: {response.text[:200]}")
        except Exception as e:
            print(f"Error: {e}")
        
        # Test 2: Different JSON structure
        print("\n📝 Test 2: Different JSON structure")
        try:
            response = await client.post(
                f"{base_url}/login",
                json={
                    "user": username,
                    "pass": password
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
        
        # Test 3: With additional parameters
        print("\n📝 Test 3: With additional parameters")
        try:
            response = await client.post(
                f"{base_url}/login",
                data={
                    "username": username,
                    "password": password,
                    "format": "json",
                    "api": "1"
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
        
        # Test 4: Check if we need to get a session first
        print("\n📝 Test 4: Get session first")
        try:
            # First get the login page to establish session
            session_response = await client.get(f"{base_url}/login")
            print(f"Session GET: {session_response.status_code}")
            
            # Then try to login
            response = await client.post(
                f"{base_url}/login",
                data={
                    "username": username,
                    "password": password
                },
                timeout=10.0
            )
            print(f"Login POST: {response.status_code}")
            if response.status_code == 200:
                try:
                    result = response.json()
                    print(f"Response: {json.dumps(result, indent=2)}")
                except:
                    print(f"Response: {response.text[:500]}")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_zello_login())
