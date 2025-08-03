#!/usr/bin/env python3
"""
Test script to verify the fixes work properly
"""
import requests
import json

def test_simple_query():
    """Test with a simple query to see if search works"""
    
    url = "http://localhost:8000/query/stream"
    headers = {
        "Content-Type": "application/json",
        "Accept": "text/event-stream",
        "Cache-Control": "no-cache"
    }
    
    # Simple test query
    data = {
        "question": "Python requests install"
    }
    
    print("🔧 Testing Fixes")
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
                            message = event_data.get('message', '')
                            progress = event_data.get('progress', 0)
                            
                            # Display progress
                            progress_bar = "█" * (progress // 5) + "░" * (20 - progress // 5)
                            print(f"📊 [{progress_bar}] {progress}% - {step.upper()}")
                            print(f"💬 {message}")
                            
                            if step == 'complete':
                                solutions = event_data.get('solutions', [])
                                suggestions = event_data.get('suggestions', [])
                                
                                print(f"\n🎉 FIXES TEST RESULTS:")
                                print(f"📊 Solutions: {len(solutions)}")
                                print(f"💡 Suggestions: {len(suggestions)}")
                                
                                # Show first solution structure
                                if solutions:
                                    first_solution = solutions[0]
                                    print(f"\n🔍 First Solution Structure:")
                                    print(f"  - Rank: {first_solution.get('rank', 'N/A')}")
                                    print(f"  - Type: {first_solution.get('type', 'N/A')}")
                                    print(f"  - Source: {first_solution.get('source', 'N/A')}")
                                    print(f"  - Fix length: {len(first_solution.get('fix', ''))} chars")
                                
                                if suggestions:
                                    print(f"\n💡 Suggestions found:")
                                    for i, suggestion in enumerate(suggestions, 1):
                                        print(f"  {i}. {suggestion.get('prompt', 'No prompt')}")
                                
                                break
                                
                        except json.JSONDecodeError:
                            continue
                            
        else:
            print(f"❌ Error: HTTP {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    test_simple_query() 