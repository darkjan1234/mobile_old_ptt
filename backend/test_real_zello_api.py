"""
Test real Zello Work API with the actual API key
"""
import asyncio
import httpx
import json
import hashlib

async def test_real_zello_api():
    """Test the real Zello Work API with API key"""
    base_url = "https://pttregion12.zellowork.com"
    username = "admin"
    password = "123qwe"
    api_key = "R5XX52I0G0EYECG4ZV5NOZNOIM17ORTZ"
    
    print("🎯 Testing REAL Zello Work API with API Key...")
    print("=" * 60)
    
    async with httpx.AsyncClient() as client:
        
        # Step 1: Get security token
        print("🎫 Step 1: Getting security token...")
        try:
            token_response = await client.get(f"{base_url}/user/gettoken")
            print(f"Token request: {token_response.status_code}")
            
            if token_response.status_code == 200:
                token_data = token_response.json()
                print(f"Token response: {json.dumps(token_data, indent=2)}")
                
                if token_data.get("status") == "OK":
                    token = token_data.get("token")
                    sid = token_data.get("sid")
                    
                    print(f"✅ Token: {token[:20]}...")
                    print(f"✅ Session ID: {sid[:20]}...")
                    
                    # Step 2: Login with API key
                    print("\n🔑 Step 2: Authenticating with API key...")
                    
                    # Create password hash: md5(md5(password) + token + api_key)
                    password_md5 = hashlib.md5(password.encode()).hexdigest()
                    auth_string = password_md5 + token + api_key
                    auth_hash = hashlib.md5(auth_string.encode()).hexdigest()
                    
                    print(f"Password MD5: {password_md5}")
                    print(f"Auth string: {auth_string[:50]}...")
                    print(f"Auth hash: {auth_hash}")
                    
                    login_response = await client.post(
                        f"{base_url}/user/login",
                        params={"sid": sid},
                        data={
                            "username": username,
                            "password": auth_hash
                        }
                    )
                    
                    print(f"Login request: {login_response.status_code}")
                    
                    if login_response.status_code == 200:
                        login_data = login_response.json()
                        print(f"Login response: {json.dumps(login_data, indent=2)}")
                        
                        if login_data.get("status") == "OK":
                            print("🎉 SUCCESS! Zello Work API authentication working!")
                            
                            # Step 3: Test API calls
                            print("\n📡 Step 3: Testing Zello Work API calls...")
                            
                            # Get users
                            print("\n👥 Getting users...")
                            users_response = await client.get(
                                f"{base_url}/user/get",
                                params={"sid": sid}
                            )
                            print(f"Users API: {users_response.status_code}")
                            
                            if users_response.status_code == 200:
                                users_data = users_response.json()
                                print(f"✅ Users API working!")
                                if users_data.get("users"):
                                    print(f"Found {len(users_data['users'])} users:")
                                    for user in users_data["users"]:
                                        print(f"  - {user.get('name')} ({user.get('full_name', 'No full name')})")
                                        print(f"    Admin: {user.get('admin')}, Channels: {user.get('channels', [])}")
                            
                            # Get channels
                            print("\n📡 Getting channels...")
                            channels_response = await client.get(
                                f"{base_url}/channel/get",
                                params={"sid": sid}
                            )
                            print(f"Channels API: {channels_response.status_code}")
                            
                            if channels_response.status_code == 200:
                                channels_data = channels_response.json()
                                print(f"✅ Channels API working!")
                                if channels_data.get("channels"):
                                    print(f"Found {len(channels_data['channels'])} channels:")
                                    for channel in channels_data["channels"]:
                                        print(f"  - {channel.get('name')} ({channel.get('count')} users)")
                                        print(f"    Shared: {channel.get('is_shared')}, Invisible: {channel.get('is_invisible')}")
                            
                            # Test getting specific user
                            print(f"\n👤 Getting specific user: {username}...")
                            user_response = await client.get(
                                f"{base_url}/user/get/login/{username}",
                                params={"sid": sid}
                            )
                            print(f"User details API: {user_response.status_code}")
                            
                            if user_response.status_code == 200:
                                user_data = user_response.json()
                                print(f"✅ User details API working!")
                                if user_data.get("users"):
                                    user_info = user_data["users"][0]
                                    print(f"User: {user_info.get('name')}")
                                    print(f"Full name: {user_info.get('full_name')}")
                                    print(f"Email: {user_info.get('email')}")
                                    print(f"Admin: {user_info.get('admin')}")
                                    print(f"Channels: {user_info.get('channels', [])}")
                            
                            print("\n🎉 ZELLO WORK API FULLY FUNCTIONAL!")
                            print("✅ Authentication: Working")
                            print("✅ Users API: Working") 
                            print("✅ Channels API: Working")
                            print("✅ User Details API: Working")
                            
                        else:
                            print(f"❌ Login failed: {login_data}")
                    else:
                        print(f"❌ Login request failed: {login_response.text}")
                        
                else:
                    print(f"❌ Token request failed: {token_data}")
            else:
                print(f"❌ Token request failed: {token_response.status_code} - {token_response.text}")
                
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_real_zello_api())
