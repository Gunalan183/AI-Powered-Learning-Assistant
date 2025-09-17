#!/usr/bin/env python3
"""
Network connectivity test for Google AI API
"""

import requests
import socket
import time
from config import config

def test_dns_resolution():
    """Test DNS resolution for Google AI API"""
    try:
        print("🔍 Testing DNS resolution...")
        host = "generativelanguage.googleapis.com"
        ip = socket.gethostbyname(host)
        print(f"✅ DNS resolution successful: {host} -> {ip}")
        return True
    except socket.gaierror as e:
        print(f"❌ DNS resolution failed: {e}")
        print("💡 This suggests a network connectivity issue")
        return False

def test_internet_connection():
    """Test basic internet connectivity"""
    try:
        print("🌐 Testing internet connection...")
        response = requests.get("https://www.google.com", timeout=10)
        if response.status_code == 200:
            print("✅ Internet connection working")
            return True
        else:
            print(f"⚠️ Unexpected response: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Internet connection failed: {e}")
        return False

def test_google_ai_api():
    """Test Google AI API connectivity"""
    try:
        print("🤖 Testing Google AI API...")
        
        if not config.GOOGLE_API_KEY or config.GOOGLE_API_KEY == "your_google_api_key_here":
            print("❌ Google API key not configured")
            return False
        
        import google.generativeai as genai
        genai.configure(api_key=config.GOOGLE_API_KEY)
        
        # Try to list models (lightweight test)
        models = genai.list_models()
        model_list = list(models)
        
        if model_list:
            print(f"✅ Google AI API working - Found {len(model_list)} models")
            return True
        else:
            print("⚠️ API connected but no models found")
            return False
            
    except Exception as e:
        error_str = str(e)
        if "DNS" in error_str or "getaddrinfo" in error_str:
            print("❌ DNS resolution issue with Google AI API")
        elif "authentication" in error_str.lower():
            print("❌ API key authentication failed")
        elif "quota" in error_str.lower():
            print("❌ API quota exceeded")
        else:
            print(f"❌ Google AI API test failed: {e}")
        return False

def test_simple_generation():
    """Test simple text generation"""
    try:
        print("📝 Testing text generation...")
        
        import google.generativeai as genai
        genai.configure(api_key=config.GOOGLE_API_KEY)
        
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content("Say hello in one word")
        
        if response and response.text:
            print(f"✅ Text generation working: '{response.text.strip()}'")
            return True
        else:
            print("❌ Text generation failed - no response")
            return False
            
    except Exception as e:
        print(f"❌ Text generation failed: {e}")
        return False

def main():
    """Run all network tests"""
    print("🚀 Running Network Connectivity Tests\n")
    
    tests = [
        ("Internet Connection", test_internet_connection),
        ("DNS Resolution", test_dns_resolution),
        ("Google AI API", test_google_ai_api),
        ("Text Generation", test_simple_generation),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n{'='*50}")
        print(f"Testing: {test_name}")
        print('='*50)
        
        start_time = time.time()
        result = test_func()
        elapsed = time.time() - start_time
        
        results.append((test_name, result, elapsed))
        print(f"⏱️ Test completed in {elapsed:.2f}s")
    
    # Summary
    print(f"\n{'='*50}")
    print("📊 Test Results Summary")
    print('='*50)
    
    all_passed = True
    for test_name, result, elapsed in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name} ({elapsed:.2f}s)")
        if not result:
            all_passed = False
    
    if all_passed:
        print("\n🎉 All tests passed! Your network connection is working properly.")
    else:
        print("\n⚠️ Some tests failed. Check the errors above for troubleshooting.")
        print("\n🔧 Common solutions:")
        print("• Check your internet connection")
        print("• Verify your Google AI API key")
        print("• Try using a VPN if you're in a restricted network")
        print("• Check firewall settings")

if __name__ == "__main__":
    main()