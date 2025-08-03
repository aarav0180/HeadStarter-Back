#!/usr/bin/env python3
"""
Test script for the SSE endpoint
"""
import requests
import json

def test_sse_endpoint():
    """Test the SSE endpoint with real-time progress updates"""
    
    url = "http://localhost:8000/query/stream"
    headers = {
        "Content-Type": "application/json",
        "Accept": "text/event-stream",
        "Cache-Control": "no-cache"
    }
    
    data = {
        "question": "How to fix 'ModuleNotFoundError: No module named requests' in Python?"
    }
    
    print("🚀 Testing SSE Endpoint")
    print("=" * 50)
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
                            
                            # Display progress with better formatting
                            progress_bar = "█" * (progress // 5) + "░" * (20 - progress // 5)
                            print(f"📊 [{progress_bar}] {progress}% - {step.upper()}")
                            print(f"💬 {message}")
                            print()
                            
                            if step == 'complete':
                                solutions = event_data.get('solutions', [])
                                suggestions = event_data.get('suggestions', [])
                                
                                print(f"🎉 Processing Complete!")
                                print(f"📋 Found {len(solutions)} solutions:")
                                print()
                                
                                for i, solution in enumerate(solutions, 1):
                                    print(f"🔍 Solution {i} (Rank {solution.get('rank', i)}):")
                                    print(f"📄 {solution.get('fix', 'No fix provided')}")
                                    print(f"🔗 Source: {solution.get('source', 'Unknown')}")
                                    print()
                                
                                if suggestions:
                                    print(f"💡 Suggestions for further searches:")
                                    for i, suggestion in enumerate(suggestions, 1):
                                        print(f"  {i}. {suggestion.get('prompt', 'No prompt')}")
                                    print()
                                
                                break
                                
                        except json.JSONDecodeError:
                            continue
                            
        else:
            print(f"❌ Error: HTTP {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    test_sse_endpoint() 