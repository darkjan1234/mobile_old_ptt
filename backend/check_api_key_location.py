"""
Check where to find the API key in Zello Work admin console
"""
import asyncio
import httpx

async def check_api_key_location():
    """Check admin console for API key location"""
    base_url = "https://pttregion12.zellowork.com"
    username = "admin"
    password = "123qwe"
    
    print("🔍 Checking Zello Work Admin Console for API Key...")
    print("=" * 60)
    
    async with httpx.AsyncClient(follow_redirects=True) as client:
        
        # Login to admin console
        print("🔐 Logging into admin console...")
        try:
            # Get login page
            login_page = await client.get(f"{base_url}/login")
            
            # Login
            login_response = await client.post(
                f"{base_url}/login",
                data={
                    "username": username,
                    "password": password
                }
            )
            
            print(f"Login: {login_response.status_code}")
            print(f"Final URL: {login_response.url}")
            
            if "console" in str(login_response.url):
                print("✅ Successfully logged into admin console!")
                
                # Check dashboard
                print("\n📊 Checking dashboard...")
                dashboard_response = await client.get(f"{base_url}/console/dashboard")
                print(f"Dashboard: {dashboard_response.status_code}")
                
                if dashboard_response.status_code == 200:
                    dashboard_content = dashboard_response.text
                    
                    # Look for API key related content
                    api_key_indicators = [
                        "api key", "API key", "API Key", "apikey", "api_key",
                        "Get API key", "Generate API key", "API access",
                        "api-key", "getapikey"
                    ]
                    
                    found_indicators = []
                    for indicator in api_key_indicators:
                        if indicator.lower() in dashboard_content.lower():
                            found_indicators.append(indicator)
                    
                    if found_indicators:
                        print(f"✅ Found API key indicators: {found_indicators}")
                        
                        # Look for specific links or buttons
                        import re
                        
                        # Look for links containing api key
                        api_links = re.findall(r'href="([^"]*api[^"]*)"', dashboard_content, re.IGNORECASE)
                        if api_links:
                            print(f"API-related links found: {api_links}")
                        
                        # Look for buttons or elements
                        api_buttons = re.findall(r'(Get API key|Generate API key|API access)', dashboard_content, re.IGNORECASE)
                        if api_buttons:
                            print(f"API buttons found: {api_buttons}")
                            
                    else:
                        print("❌ No API key indicators found on dashboard")
                
                # Check other admin pages
                print("\n🔍 Checking other admin pages...")
                admin_pages = [
                    "/console/settings",
                    "/console/account", 
                    "/console/api",
                    "/console/integration",
                    "/console/developer"
                ]
                
                for page in admin_pages:
                    try:
                        response = await client.get(f"{base_url}{page}")
                        print(f"  {page}: {response.status_code}")
                        
                        if response.status_code == 200 and "api" in response.text.lower():
                            print(f"    ✅ Contains API-related content")
                            
                            # Look for API key in this page
                            if "api key" in response.text.lower():
                                print(f"    🔑 Contains 'API key' text!")
                                
                    except Exception as e:
                        print(f"    Error: {e}")
                        
            else:
                print("❌ Failed to access admin console")
                
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(check_api_key_location())
