#!/usr/bin/env python3
"""
Test script to demonstrate code snippet extraction functionality
"""
import requests
import json

def test_code_extraction():
    """Test the API with a query that should return code snippets"""
    
    url = "http://localhost:8000/query/stream"
    headers = {
        "Content-Type": "application/json",
        "Accept": "text/event-stream",
        "Cache-Control": "no-cache"
    }
    
    # Test query that should return code snippets
    data = {
        "question": "I can't integrate Gemini in my app. Show me code examples for Python and Node.js"
    }
    
    print("🚀 Testing Code Snippet Extraction")
    print("=" * 60)
    print(f"📝 Query: {data['question']}")
    print(f"🌐 URL: {url}")
    print()
    
    try:
        # Make the request
        response = requests.post(url, json=data, headers=headers, stream=True)
        
        if response.status_code == 200:
            print("✅ Connected to SSE stream")
            print("📡 Receiving real-time updates...")
            print()
            
            # Process the stream
            for line in response.iter_lines():
                if line:
                    line = line.decode('utf-8')
                    if line.startswith('data: '):
                        try:
                            data_str = line[6:]  # Remove 'data: ' prefix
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
                                print(f"\n🎉 Processing Complete!")
                                print(f"📋 Found {len(solutions)} solutions:")
                                
                                # Display solutions with their types
                                for i, solution in enumerate(solutions, 1):
                                    solution_type = solution.get('type', 'solution')
                                    rank = solution.get('rank', i)
                                    
                                    if solution_type == 'problem_identification':
                                        print(f"\n🔍 Problem Identification {i} (Rank {rank}):")
                                    else:
                                        print(f"\n🔧 Solution {i} (Rank {rank}):")
                                    
                                    print(f"📄 {solution.get('fix', 'No fix provided')}")
                                    print(f"🔗 Source: {solution.get('source', 'Unknown')}")
                                    
                                    # Check if solution contains code
                                    fix_text = solution.get('fix', '')
                                    if any(keyword in fix_text.lower() for keyword in ['```', 'import', 'const', 'function', 'def ', 'class ']):
                                        print("✅ Contains code snippets!")
                                
                                # Display suggestions
                                if suggestions:
                                    print(f"\n💡 Suggestions for further searches:")
                                    for i, suggestion in enumerate(suggestions, 1):
                                        print(f"\n🔍 Suggestion {i}:")
                                        print(f"📝 Query: {suggestion.get('prompt', 'No prompt provided')}")
                                        print(f"💭 Reason: {suggestion.get('reason', 'No reason provided')}")
                                
                                break
                            elif step == 'error':
                                print(f"\n❌ Error: {message}")
                                break
                            else:
                                print()
                                
                        except json.JSONDecodeError:
                            print(f"⚠️  Could not parse JSON: {line}")
                        except Exception as e:
                            print(f"⚠️  Error processing line: {e}")
        else:
            print(f"❌ Error: HTTP {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to server. Make sure the server is running on http://localhost:8000")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    test_code_extraction() 