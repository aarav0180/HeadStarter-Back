#!/usr/bin/env python3
"""
Test script for HeadStarter Bot API
Run this script to test the API endpoints after starting the server.
"""

import requests
import json
import time
from typing import Dict, Any

# API base URL
BASE_URL = "http://localhost:8000"

def test_health_check() -> bool:
    """Test the health check endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ Health check passed")
            print(f"   Response: {response.json()}")
            return True
        else:
            print(f"❌ Health check failed with status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check failed with error: {str(e)}")
        return False

def test_quick_endpoint() -> bool:
    """Test the quick endpoint"""
    try:
        payload = {
            "question": "What is the difference between list and tuple in Python?"
        }
        
        response = requests.post(
            f"{BASE_URL}/quick",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            print("✅ Quick endpoint test passed")
            result = response.json()
            print(f"   Response: {result.get('response', 'No response')[:100]}...")
            return True
        else:
            print(f"❌ Quick endpoint failed with status {response.status_code}")
            print(f"   Error: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Quick endpoint failed with error: {str(e)}")
        return False

def test_main_query_endpoint() -> bool:
    """Test the main query endpoint"""
    try:
        payload = {
            "question": "How to fix 'ModuleNotFoundError: No module named requests' in Python?"
        }
        
        print("🔄 Testing main query endpoint (this may take a few seconds)...")
        
        response = requests.post(
            f"{BASE_URL}/query",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            print("✅ Main query endpoint test passed")
            result = response.json()
            solutions = result.get('solutions', [])
            print(f"   Found {len(solutions)} solutions:")
            
            for i, solution in enumerate(solutions, 1):
                print(f"   {i}. Rank {solution.get('rank', 'N/A')}: {solution.get('fix', 'No fix')[:80]}...")
                print(f"      Source: {solution.get('source', 'No source')}")
            
            return True
        else:
            print(f"❌ Main query endpoint failed with status {response.status_code}")
            print(f"   Error: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Main query endpoint failed with error: {str(e)}")
        return False

def test_api_documentation() -> bool:
    """Test if API documentation is accessible"""
    try:
        response = requests.get(f"{BASE_URL}/docs")
        if response.status_code == 200:
            print("✅ API documentation is accessible")
            print(f"   Visit: {BASE_URL}/docs")
            return True
        else:
            print(f"❌ API documentation not accessible (status {response.status_code})")
            return False
    except Exception as e:
        print(f"❌ API documentation test failed: {str(e)}")
        return False

def main():
    """Run all tests"""
    print("🚀 HeadStarter Bot API Test Suite")
    print("=" * 50)
    
    # Check if server is running
    print("🔍 Checking if server is running...")
    if not test_health_check():
        print("\n❌ Server is not running or not accessible!")
        print("   Please start the server first:")
        print("   python main.py")
        return
    
    print("\n📋 Running API tests...")
    
    tests = [
        ("Health Check", test_health_check),
        ("Quick Endpoint", test_quick_endpoint),
        ("Main Query Endpoint", test_main_query_endpoint),
        ("API Documentation", test_api_documentation),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🧪 Testing: {test_name}")
        if test_func():
            passed += 1
        time.sleep(1)  # Small delay between tests
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your HeadStarter Bot API is working correctly.")
        print(f"\n📚 Next steps:")
        print(f"   - Visit {BASE_URL}/docs for interactive API documentation")
        print(f"   - Start integrating with your frontend application")
        print(f"   - Check the logs for detailed information")
    else:
        print("⚠️  Some tests failed. Please check the error messages above.")
        print(f"\n🔧 Troubleshooting:")
        print(f"   - Ensure your GOOGLE_API_KEY is set correctly in .env")
        print(f"   - Check that the server is running without errors")
        print(f"   - Verify your internet connection")

if __name__ == "__main__":
    main() 