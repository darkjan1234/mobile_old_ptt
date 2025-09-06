"""
Test script to verify Zello Work API connection
"""
import asyncio
import httpx
from services.zello_service import ZelloService
from config import get_settings

async def test_zello_connection():
    """Test connection to Zello Work API"""
    print("🔧 Testing Zello Work API Connection...")
    print("=" * 50)
    
    settings = get_settings()
    
    print(f"Network URL: {settings.zello_network}")
    print(f"API URL: {settings.zello_api_url}")
    print(f"Username: {settings.zello_username}")
    print(f"Password: {'*' * len(settings.zello_password)}")
    print()
    
    # Test 1: Basic network connectivity
    print("📡 Test 1: Network Connectivity")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(settings.zello_network, timeout=10.0)
            print(f"✅ Network reachable: {response.status_code}")
    except Exception as e:
        print(f"❌ Network error: {e}")
        return
    
    # Test 2: API endpoint availability
    print("\n🔌 Test 2: API Endpoint")
    try:
        async with httpx.AsyncClient() as client:
            api_url = f"{settings.zello_network}/api"
            response = await client.get(api_url, timeout=10.0)
            print(f"✅ API endpoint: {response.status_code}")
    except Exception as e:
        print(f"❌ API endpoint error: {e}")
    
    # Test 3: Authentication
    print("\n🔐 Test 3: Authentication")
    zello_service = ZelloService()
    
    try:
        auth_result = await zello_service.authenticate(
            settings.zello_username,
            settings.zello_password
        )
        
        if auth_result:
            print("✅ Authentication successful!")
            print(f"Session token: {zello_service.session_token[:20]}..." if zello_service.session_token else "No token")
            print(f"WebSocket URL: {zello_service.websocket_url}")
            
            # Test 4: Get user info
            print("\n👤 Test 4: User Information")
            user_info = await zello_service.get_user_info(zello_service.session_token)
            if user_info:
                print(f"✅ User info retrieved: {user_info.username}")
            else:
                print("❌ Failed to get user info")
            
            # Test 5: Get channels
            print("\n📡 Test 5: Channels")
            channels = await zello_service.get_channels(zello_service.session_token)
            print(f"✅ Found {len(channels)} channels")
            for channel in channels[:3]:  # Show first 3 channels
                print(f"  - {channel.name} ({channel.users_count} users)")
                
        else:
            print("❌ Authentication failed!")
            
    except Exception as e:
        print(f"❌ Authentication error: {e}")
    
    print("\n" + "=" * 50)
    print("🏁 Zello connection test completed!")

if __name__ == "__main__":
    asyncio.run(test_zello_connection())
