#!/usr/bin/env python3
"""
Simple test for the /query endpoint
"""
import requests
import json

def test_query_endpoint():
    """Test the /query endpoint"""
    
    url = "http://localhost:8000/query"
    headers = {
        "Content-Type": "application/json"
    }
    
    data = {
        "question": "Tailwind CSS configuration error"
    }
    
    print("🔧 Testing /query endpoint")
    print("=" * 40)
    print(f"📝 Query: {data['question']}")
    print()
    
    try:
        response = requests.post(url, json=data, headers=headers)
        
        print(f"📊 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            solutions = result.get('solutions', [])
            
            print(f"✅ Success! Found {len(solutions)} solutions")
            
            for i, solution in enumerate(solutions, 1):
                print(f"\n🔍 Solution {i}:")
                print(f"  - Rank: {solution.get('rank', 'N/A')}")
                print(f"  - Source: {solution.get('source', 'N/A')}")
                print(f"  - Fix: {solution.get('fix', 'N/A')[:100]}...")
                
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    test_query_endpoint() 