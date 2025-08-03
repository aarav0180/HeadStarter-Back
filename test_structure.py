#!/usr/bin/env python3
"""
Test script to verify the new structured response format
"""
import requests
import json

def test_structure():
    """Test the API with a simple query to see the new structure"""
    
    url = "http://localhost:8000/query/stream"
    headers = {
        "Content-Type": "application/json",
        "Accept": "text/event-stream",
        "Cache-Control": "no-cache"
    }
    
    # Simple test query
    data = {
        "question": "How to install Python requests module?"
    }
    
    print("🚀 Testing New Structure")
    print("=" * 40)
    print(f"📝 Query: {data['question']}")
    print()
    
    try:
        response = requests.post(url, json=data, headers=headers, stream=True)
        
        if response.status_code == 200:
            print("✅ Connected to SSE stream")
            print("📡 Receiving real-time updates...")
            print()
            
            for line in response.iter_lines():
                if line:
                    line = line.decode('utf-8')
                    if line.startswith('data: '):
                        try:
                            data_str = line[6:]
                            event_data = json.loads(data_str)
                            
                            step = event_data.get('step', 'unknown')
                            
                            if step == 'complete':
                                solutions = event_data.get('solutions', [])
                                suggestions = event_data.get('suggestions', [])
                                
                                print(f"\n🎉 STRUCTURE TEST RESULTS:")
                                print(f"📊 Solutions: {len(solutions)}")
                                print(f"💡 Suggestions: {len(suggestions)}")
                                
                                # Show structure
                                for i, solution in enumerate(solutions, 1):
                                    solution_type = solution.get('type', 'unknown')
                                    print(f"\n🔍 Solution {i}: Type = {solution_type}")
                                
                                if suggestions:
                                    print(f"\n💡 Suggestions found:")
                                    for suggestion in suggestions:
                                        print(f"  - {suggestion.get('prompt', 'No prompt')}")
                                
                                break
                                
                        except json.JSONDecodeError:
                            continue
                            
        else:
            print(f"❌ Error: HTTP {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    test_structure() 