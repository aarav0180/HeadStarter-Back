import httpx
import asyncio
from typing import List, Dict, Any, Optional, Callable
import json
import logging
from config import Config
from web_scraper import WebScraper

logger = logging.getLogger(__name__)

class SearchHandler:
    """Handler for web search operations"""
    
    def __init__(self):
        """Initialize the search handler"""
        self.search_apis = {
            "duckduckgo": self._search_duckduckgo,
            "serper": self._search_serper,
            "serpapi": self._search_serpapi
        }
        self.web_scraper = WebScraper()
    
    async def search_web(self, query: str, api_type: str = "smart") -> List[Dict[str, str]]:
        """
        Perform web search using specified API or smart selection
        
        Args:
            query (str): Search query
            api_type (str): Type of search API to use ("smart", "duckduckgo", "serper", "serpapi", "multiple")
            
        Returns:
            List[Dict[str, str]]: List of search results
        """
        if api_type == "smart":
            # Smart selection: Use best available API
            return await self._smart_search(query)
        elif api_type == "multiple":
            # Use multiple sources and combine
            return await self.search_multiple_sources(query)
        elif api_type in self.search_apis:
            logger.info(f"[SEARCH] Starting web search with query: '{query}' using {api_type} API")
            results = await self.search_apis[api_type](query)
            logger.info(f"[SUCCESS] {api_type} search completed. Found {len(results)} results")
            for i, result in enumerate(results, 1):
                logger.debug(f"   {i}. {result.get('title', 'No title')} - {result.get('url', 'No URL')}")
            return results
        else:
            logger.warning(f"[WARNING] Unknown API type '{api_type}', falling back to smart search")
            return await self._smart_search(query)
    
    async def _smart_search(self, query: str) -> List[Dict[str, str]]:
        """
        Smart search: Use the best available API based on configuration
        Priority: SerpAPI > Serper > DuckDuckGo
        """
        logger.info(f"[SMART] Starting smart search for query: '{query}'")
        
        # Check which APIs are available
        available_apis = []
        
        if hasattr(Config, 'SERPAPI_KEY') and Config.SERPAPI_KEY:
            available_apis.append(("serpapi", "SerpAPI (Google Search)"))
        
        if hasattr(Config, 'SERPER_API_KEY') and Config.SERPER_API_KEY:
            available_apis.append(("serper", "Serper (Google Search)"))
        
        # DuckDuckGo is always available (no API key needed)
        available_apis.append(("duckduckgo", "DuckDuckGo"))
        
        logger.info(f"[AVAILABLE] Found {len(available_apis)} available search APIs: {[name for _, name in available_apis]}")
        
        # Try APIs in priority order
        for api_name, api_display in available_apis:
            try:
                logger.info(f"[TRYING] Attempting search with {api_display}")
                results = await self.search_apis[api_name](query)
                if results:
                    logger.info(f"[SUCCESS] {api_display} search completed. Found {len(results)} results")
                    return results
                else:
                    logger.warning(f"[WARNING] {api_display} returned 0 results")
            except Exception as e:
                logger.warning(f"[WARNING] {api_display} search failed: {str(e)}")
        
        logger.warning("[WARNING] All search APIs failed, returning empty list")
        return []
    
    async def _search_duckduckgo(self, query: str) -> List[Dict[str, str]]:
        """
        Search using DuckDuckGo Instant Answer API (free, no API key)
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    "https://api.duckduckgo.com/",
                    params={
                        "q": query,
                        "format": "json",
                        "no_html": "1",
                        "skip_disambig": "1"
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    results = []
                    
                    # Extract abstract/instant answer
                    if data.get("Abstract"):
                        results.append({
                            "title": data.get("Heading", "DuckDuckGo Result"),
                            "snippet": data.get("Abstract", ""),
                            "url": data.get("AbstractURL", ""),
                            "source": "DuckDuckGo"
                        })
                    
                    # Add related topics
                    for topic in data.get("RelatedTopics", [])[:3]:
                        if isinstance(topic, dict) and topic.get("Text"):
                            results.append({
                                "title": topic.get("FirstURL", "").split("/")[-1].replace("_", " "),
                                "snippet": topic.get("Text", ""),
                                "url": topic.get("FirstURL", ""),
                                "source": "DuckDuckGo"
                            })
                    
                    return results
                else:
                    return []
        except Exception as e:
            logger.error(f"[ERROR] DuckDuckGo search error: {e}")
            return []
    
    async def _search_serper(self, query: str) -> List[Dict[str, str]]:
        """
        Search using Serper API (requires API key)
        """
        serper_api_key = getattr(Config, 'SERPER_API_KEY', None)
        if not serper_api_key:
            logger.warning("[WARNING] Serper API key not configured, falling back to DuckDuckGo")
            return await self._search_duckduckgo(query)
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(
                    "https://google.serper.dev/search",
                    headers={"X-API-KEY": serper_api_key},
                    json={"q": query, "num": 5}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    results = []
                    
                    # Extract organic results
                    for result in data.get("organic", [])[:3]:
                        results.append({
                            "title": result.get("title", ""),
                            "snippet": result.get("snippet", ""),
                            "url": result.get("link", ""),
                            "source": "Serper"
                        })
                    
                    return results
                else:
                    return []
        except Exception as e:
            logger.error(f"[ERROR] Serper search error: {e}")
            return await self._search_duckduckgo(query)
    
    async def _search_serpapi(self, query: str) -> List[Dict[str, str]]:
        """
        Search using SerpAPI (requires API key)
        """
        serpapi_key = getattr(Config, 'SERPAPI_KEY', None)
        if not serpapi_key:
            logger.warning("[WARNING] SerpAPI key not configured, falling back to DuckDuckGo")
            return await self._search_duckduckgo(query)
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    "https://serpapi.com/search",
                    params={
                        "q": query,
                        "api_key": serpapi_key,
                        "engine": "google",
                        "num": 8
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    results = []
                    
                    # Extract organic results
                    for result in data.get("organic_results", [])[:6]:
                        results.append({
                            "title": result.get("title", ""),
                            "snippet": result.get("snippet", ""),
                            "url": result.get("link", ""),
                            "source": "SerpAPI"
                        })
                    
                    return results
                else:
                    return []
        except Exception as e:
            logger.error(f"[ERROR] SerpAPI search error: {e}")
            return await self._search_duckduckgo(query)
    
    async def search_multiple_sources(self, query: str) -> List[Dict[str, str]]:
        """
        Search using multiple sources and combine results
        """
        tasks = []
        for api_type in ["duckduckgo", "serper", "serpapi"]:
            tasks.append(self.search_web(query, api_type))
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Combine and deduplicate results
        combined_results = []
        seen_urls = set()
        
        for result_list in results:
            if isinstance(result_list, list):
                for result in result_list:
                    url = result.get("url", "")
                    if url and url not in seen_urls:
                        seen_urls.add(url)
                        combined_results.append(result)
        
        return combined_results[:6]  # Return top 6 unique results
    
    async def search_and_scrape(self, query: str, api_type: str = "smart", max_urls: int = 6, progress_callback: Optional[Callable] = None) -> List[Dict[str, str]]:
        """
        Search for results and then scrape the actual websites

        Args:
            query (str): Search query
            api_type (str): Type of search API to use ("smart", "multiple", "duckduckgo", "serper", "serpapi")
            max_urls (int): Maximum number of URLs to scrape
            progress_callback (Optional[Callable]): Callback for progress updates

        Returns:
            List[Dict[str, str]]: Search results enhanced with scraped content
        """
        logger.info(f"[START] Starting search and scrape process for query: '{query}'")
        logger.info(f"[LIMIT] Will scrape up to {max_urls} URLs using {api_type} API")
        
        # Step 1: Search for results
        if progress_callback:
            progress_callback("searching", "Searching multiple sources for relevant URLs...", 40)
        search_results = await self.search_web(query, api_type)

        if not search_results:
            logger.warning("[WARNING] No search results found, returning empty list")
            return []

        logger.info(f"[FOUND] Found {len(search_results)} search results, proceeding to scrape {min(max_urls, len(search_results))} URLs")

        # Step 2: Scrape the actual websites
        if progress_callback:
            progress_callback("scraping", f"Scraping content from {min(max_urls, len(search_results))} websites...", 60)
        enhanced_results = await self.web_scraper.scrape_search_results(search_results, max_urls)

        logger.info(f"[COMPLETE] Search and scrape completed. Enhanced {len(enhanced_results)} results with scraped content")
        return enhanced_results 