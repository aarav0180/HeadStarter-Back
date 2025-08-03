#!/usr/bin/env python3
"""
Test script to demonstrate detailed logging in HeadStarter Bot
This will show you exactly which URLs are being searched and scraped.
"""

import requests
import json
import time

# API base URL
BASE_URL = "http://localhost:8000"

def test_with_logging():
    """Test the API with detailed logging output"""
    print("🧪 Testing HeadStarter Bot with Detailed Logging")
    print("=" * 60)
    
    # Test query
    test_question = "How to fix 'ModuleNotFoundError: No module named requests' in Python?"
    
    print(f"📝 Test Question: {test_question}")
    print("🔄 Sending request to /query endpoint...")
    print("📊 Watch the console output for detailed logging!")
    print("-" * 60)
    
    try:
        # Send request
        response = requests.post(
            f"{BASE_URL}/query",
            json={"question": test_question},
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            solutions = result.get('solutions', [])
            
            print("\n✅ API Response Received!")
            print(f"📊 Found {len(solutions)} solutions:")
            print("-" * 60)
            
            for i, solution in enumerate(solutions, 1):
                print(f"\n🔍 Solution {i} (Rank {solution.get('rank', 'N/A')}):")
                print(f"📄 Fix: {solution.get('fix', 'No fix provided')[:200]}...")
                print(f"🔗 Source: {solution.get('source', 'No source')}")
                
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Request failed: {str(e)}")
    
    print("\n" + "=" * 60)
    print("📋 Check the console output above for detailed logging!")
    print("📄 Also check 'headstarter.log' file for complete logs")

if __name__ == "__main__":
    test_with_logging() 