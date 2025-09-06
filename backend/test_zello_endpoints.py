"""
Test different Zello Work API endpoints to find the correct authentication method
"""
import asyncio
import httpx
import json

async def test_zello_endpoints():
    """Test various Zello Work API endpoints"""
    base_url = "https://pttregion12.zellowork.com"
    username = "admin"
    password = "123qwe"
    
    print("🔍 Testing Zello Work API Endpoints...")
    print("=" * 60)
    
    async with httpx.AsyncClient() as client:
        
        # Test 1: Check available endpoints
        print("📋 Test 1: Available API endpoints")
        endpoints_to_test = [
            "/api",
            "/api/v1",
            "/api/auth",
            "/api/login",
            "/api/auth/login",
            "/api/v1/auth/login",
            "/login",
            "/auth/login"
        ]
        
        for endpoint in endpoints_to_test:
            try:
                url = f"{base_url}{endpoint}"
                response = await client.get(url, timeout=5.0)
                print(f"  GET {endpoint}: {response.status_code}")
            except Exception as e:
                print(f"  GET {endpoint}: ERROR - {str(e)[:50]}")
        
        print("\n🔐 Test 2: Authentication attempts")
        
        # Test different auth methods
        auth_methods = [
            {
                "name": "POST /api/auth/login (JSON)",
                "method": "POST",
                "url": f"{base_url}/api/auth/login",
                "headers": {"Content-Type": "application/json"},
                "data": json.dumps({"username": username, "password": password})
            },
            {
                "name": "POST /api/login (JSON)",
                "method": "POST", 
                "url": f"{base_url}/api/login",
                "headers": {"Content-Type": "application/json"},
                "data": json.dumps({"username": username, "password": password})
            },
            {
                "name": "POST /login (JSON)",
                "method": "POST",
                "url": f"{base_url}/login", 
                "headers": {"Content-Type": "application/json"},
                "data": json.dumps({"username": username, "password": password})
            },
            {
                "name": "POST /api/auth/login (Form)",
                "method": "POST",
                "url": f"{base_url}/api/auth/login",
                "headers": {"Content-Type": "application/x-www-form-urlencoded"},
                "data": f"username={username}&password={password}"
            },
            {
                "name": "Basic Auth /api",
                "method": "GET",
                "url": f"{base_url}/api",
                "auth": (username, password)
            }
        ]
        
        for auth_method in auth_methods:
            try:
                print(f"\n  Testing: {auth_method['name']}")
                
                if auth_method['method'] == 'POST':
                    if 'auth' in auth_method:
                        response = await client.post(
                            auth_method['url'],
                            auth=auth_method['auth'],
                            timeout=10.0
                        )
                    else:
                        response = await client.post(
                            auth_method['url'],
                            headers=auth_method['headers'],
                            content=auth_method['data'],
                            timeout=10.0
                        )
                else:
                    response = await client.get(
                        auth_method['url'],
                        auth=auth_method.get('auth'),
                        timeout=10.0
                    )
                
                print(f"    Status: {response.status_code}")
                print(f"    Headers: {dict(response.headers)}")
                
                if response.status_code < 400:
                    try:
                        content = response.json()
                        print(f"    Response: {json.dumps(content, indent=2)[:200]}...")
                    except:
                        print(f"    Response: {response.text[:200]}...")
                else:
                    print(f"    Error: {response.text[:200]}")
                    
            except Exception as e:
                print(f"    ERROR: {e}")
        
        print("\n🌐 Test 3: Check for WebSocket endpoints")
        ws_endpoints = [
            "/ws",
            "/api/ws", 
            "/websocket",
            "/api/websocket"
        ]
        
        for endpoint in ws_endpoints:
            try:
                url = f"{base_url}{endpoint}"
                response = await client.get(url, timeout=5.0)
                print(f"  {endpoint}: {response.status_code}")
            except Exception as e:
                print(f"  {endpoint}: ERROR")
    
    print("\n" + "=" * 60)
    print("🏁 Endpoint testing completed!")

if __name__ == "__main__":
    asyncio.run(test_zello_endpoints())
