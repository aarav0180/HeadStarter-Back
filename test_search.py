#!/usr/bin/env python3
"""
Test script to demonstrate improved search functionality
This will show you which search APIs are available and being used.
"""
import asyncio
import os
from search_handler import SearchHandler
from config import Config

async def test_search_apis():
    print("🔍 Testing Improved Search Functionality")
    print("=" * 60)
    
    # Initialize search handler
    search_handler = SearchHandler()
    
    # Test query
    test_query = "How to fix 'ModuleNotFoundError: No module named requests' in Python?"
    print(f"📝 Test Query: {test_query}")
    print()
    
    # Check available APIs
    print("🔧 Checking Available Search APIs:")
    print("-" * 40)
    
    available_apis = []
    
    if hasattr(Config, 'SERPAPI_KEY') and Config.SERPAPI_KEY:
        available_apis.append("SerpAPI (Google Search)")
        print("✅ SerpAPI Key: Configured")
    else:
        print("❌ SerpAPI Key: Not configured")
    
    if hasattr(Config, 'SERPER_API_KEY') and Config.SERPER_API_KEY:
        available_apis.append("Serper (Google Search)")
        print("✅ Serper API Key: Configured")
    else:
        print("❌ Serper API Key: Not configured")
    
    print("✅ DuckDuckGo: Always available (no API key needed)")
    available_apis.append("DuckDuckGo")
    
    print(f"\n📊 Total Available APIs: {len(available_apis)}")
    print(f"🎯 APIs: {', '.join(available_apis)}")
    print()
    
    # Test smart search
    print("🚀 Testing Smart Search (Best Available API):")
    print("-" * 40)
    
    try:
        results = await search_handler.search_web(test_query, "smart")
        print(f"✅ Smart search completed! Found {len(results)} results")
        
        for i, result in enumerate(results, 1):
            print(f"\n{i}. {result.get('title', 'No title')}")
            print(f"   URL: {result.get('url', 'No URL')}")
            print(f"   Source: {result.get('source', 'Unknown')}")
            print(f"   Snippet: {result.get('snippet', 'No snippet')[:100]}...")
    
    except Exception as e:
        print(f"❌ Smart search failed: {str(e)}")
    
    print()
    
    # Test multiple sources
    print("🔄 Testing Multiple Sources (Combined Results):")
    print("-" * 40)
    
    try:
        results = await search_handler.search_web(test_query, "multiple")
        print(f"✅ Multiple sources search completed! Found {len(results)} unique results")
        
        for i, result in enumerate(results, 1):
            print(f"\n{i}. {result.get('title', 'No title')}")
            print(f"   URL: {result.get('url', 'No URL')}")
            print(f"   Source: {result.get('source', 'Unknown')}")
    
    except Exception as e:
        print(f"❌ Multiple sources search failed: {str(e)}")
    
    print()
    print("=" * 60)
    print("💡 Tips:")
    print("• Add SERPAPI_KEY to .env for Google Search via SerpAPI")
    print("• Add SERPER_API_KEY to .env for Google Search via Serper")
    print("• Smart search automatically uses the best available API")
    print("• Multiple sources combines results from all available APIs")

if __name__ == "__main__":
    asyncio.run(test_search_apis()) 