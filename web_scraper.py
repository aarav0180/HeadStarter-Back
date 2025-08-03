import asyncio
import time
from typing import List, Dict, Any, Optional
import re
import logging
from browserbase import Browserbase
from config import Config

logger = logging.getLogger(__name__)

class WebScraper:
    """Browser-based web scraper using Browserbase API for dynamic content"""
    
    def __init__(self):
        """Initialize the web scraper with Browserbase"""
        logger.info(f"[INIT] Initializing WebScraper with Browserbase API")
        logger.info(f"[KEY] Browserbase API Key: {'[SET]' if Config.BROWSERBASE_API_KEY else '[MISSING]'}")
        logger.info(f"[ID] Browserbase Project ID: {'[SET]' if Config.BROWSERBASE_PROJECT_ID else '[MISSING]'}")
        
        self.browserbase = Browserbase(
            api_key=Config.BROWSERBASE_API_KEY,
            project_id=Config.BROWSERBASE_PROJECT_ID
        )
        self.max_content_length = 50000  # 50KB limit to avoid huge pages
        self.timeout = 30  # Browserbase timeout in seconds
        
        logger.info(f"[SUCCESS] WebScraper initialized successfully with Browserbase")
    
    def scrape_url_sync(self, url: str) -> Optional[Dict[str, str]]:
        """
        Scrape content from a single URL using Browserbase (SYNC version)

        Args:
            url (str): URL to scrape

        Returns:
            Optional[Dict[str, str]]: Scraped content or None if failed
        """
        logger.info(f"[SCRAPE] Starting Browserbase scrape for URL: {url}")
        logger.info(f"[TIMEOUT] Timeout: {self.timeout}s, Wait for: networkidle")
        
        try:
            # Use Browserbase to scrape the URL with a real browser (SYNC)
            logger.debug(f"[API] Calling Browserbase API for: {url}")
            result = self.browserbase.load_url(url)

            if result and isinstance(result, str) and len(result) > 0:
                logger.info(f"[SUCCESS] Browserbase scrape successful for {url}")
                logger.debug(f"[CONTENT] Content length: {len(result)} characters")
                return self._parse_browser_content_sync({"content": result, "title": ""}, url)
            else:
                logger.warning(f"[WARNING] No content returned from Browserbase for {url}")
                return None

        except Exception as e:
            logger.error(f"[ERROR] Error scraping {url} with Browserbase: {str(e)}")
            import traceback
            logger.error(f"[ERROR] Full traceback: {traceback.format_exc()}")
            return None
    
    def _parse_browser_content_sync(self, browser_result: Dict[str, Any], url: str) -> Dict[str, str]:
        """
        Parse content from Browserbase result
        
        Args:
            browser_result (Dict[str, Any]): Result from Browserbase API
            url (str): Source URL
            
        Returns:
            Dict[str, str]: Parsed content with title, text, and metadata
        """
        try:
            # Extract title from browser result
            title = browser_result.get("title", "")
            
            # Get the main content (HTML after JavaScript rendering)
            html_content = browser_result.get("content", "")
            
            # Extract text content from the rendered HTML
            # Browserbase provides clean, rendered content
            text_content = self._extract_text_from_html(html_content)
            
            # Clean and limit content
            cleaned_content = self._clean_text(text_content)
            
            return {
                "url": url,
                "title": title,
                "content": cleaned_content[:self.max_content_length],
                "word_count": len(cleaned_content.split()),
                "scraped_at": time.time(),
                "browser_rendered": True
            }
            
        except Exception as e:
            logger.error(f"Error parsing Browserbase content from {url}: {str(e)}")
            return {
                "url": url,
                "title": "Error parsing content",
                "content": "",
                "word_count": 0,
                "scraped_at": time.time(),
                "browser_rendered": False
            }
    
    def _extract_text_from_html(self, html_content: str) -> str:
        """
        Extract text content from HTML with special focus on preserving code snippets
        
        Args:
            html_content (str): HTML content from Browserbase
            
        Returns:
            str: Extracted text content with preserved code blocks
        """
        import re
        
        # First, extract and preserve code blocks
        code_blocks = []
        
        # Find code blocks with various patterns
        code_patterns = [
            r'<pre[^>]*>(.*?)</pre>',  # <pre> tags
            r'<code[^>]*>(.*?)</code>',  # <code> tags
            r'```(.*?)```',  # Markdown code blocks
            r'`([^`]+)`',  # Inline code
        ]
        
        for pattern in code_patterns:
            matches = re.findall(pattern, html_content, re.DOTALL | re.IGNORECASE)
            for i, match in enumerate(matches):
                placeholder = f"__CODE_BLOCK_{len(code_blocks)}__"
                code_blocks.append(match.strip())
                html_content = html_content.replace(match, placeholder, 1)
        
        # Remove HTML tags but preserve structure
        text = re.sub(r'<[^>]+>', ' ', html_content)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Restore code blocks
        for i, code_block in enumerate(code_blocks):
            text = text.replace(f"__CODE_BLOCK_{i}__", f"\n\nCODE BLOCK:\n{code_block}\n\n")
        
        return text.strip()
    
    def _clean_text(self, text: str) -> str:
        """
        Clean and normalize text content
        
        Args:
            text (str): Raw text content
            
        Returns:
            str: Cleaned text
        """
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep important ones
        text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)\[\]\{\}]', ' ', text)
        
        # Remove multiple spaces
        text = re.sub(r'\s+', ' ', text)
        
        # Remove lines that are too short (likely navigation/menu items)
        lines = text.split('\n')
        cleaned_lines = []
        for line in lines:
            line = line.strip()
            if len(line) > 10:  # Keep lines with more than 10 characters
                cleaned_lines.append(line)
        
        return ' '.join(cleaned_lines).strip()
    
    async def scrape_multiple_urls(self, urls: List[str], max_concurrent: int = 5) -> List[Dict[str, str]]:
        """
        Scrape multiple URLs concurrently
        
        Args:
            urls (List[str]): List of URLs to scrape
            max_concurrent (int): Maximum concurrent requests
            
        Returns:
            List[Dict[str, str]]: List of scraped content
        """
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def scrape_with_semaphore(url: str) -> Optional[Dict[str, str]]:
            async with semaphore:
                return await self.scrape_url(url)
        
        tasks = [scrape_with_semaphore(url) for url in urls]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out None results and exceptions
        valid_results = []
        for result in results:
            if isinstance(result, dict) and result.get("content"):
                valid_results.append(result)
        
        return valid_results
    
    async def scrape_search_results(self, search_results: List[Dict[str, str]], max_urls: int = 6) -> List[Dict[str, str]]:
        """
        Scrape content from search result URLs

        Args:
            search_results (List[Dict[str, str]]): List of search results with URLs
            max_urls (int): Maximum number of URLs to scrape

        Returns:
            List[Dict[str, str]]: Enhanced search results with scraped content
        """
        logger.info(f"[SCRAPE] Starting to scrape {len(search_results)} search results (max {max_urls} URLs)")
        
        # Extract URLs from search results
        urls = []
        for result in search_results[:max_urls]:
            url = result.get("url", "")
            if url and url.startswith(("http://", "https://")):
                urls.append(url)
                logger.info(f"[URL] Added URL for scraping: {url}")

        if not urls:
            logger.warning("[WARNING] No valid URLs found in search results")
            return search_results

        logger.info(f"[TARGET] Will scrape {len(urls)} URLs using Browserbase API")

        # Scrape the URLs (enabled for code snippet extraction)
        try:
            scraped_content = await self.scrape_multiple_urls(urls)
            logger.info(f"[SUCCESS] Browserbase scraping completed successfully")
        except Exception as e:
            logger.warning(f"[WARNING] Browserbase scraping failed: {str(e)}, using fallback")
            scraped_content = []  # Fallback to search snippets

        logger.info(f"[SUCCESS] Scraping completed. Successfully scraped {len(scraped_content)} URLs")

        # Enhance search results with scraped content
        enhanced_results = []
        scraped_urls = {content["url"]: content for content in scraped_content}

        for result in search_results:
            enhanced_result = result.copy()
            url = result.get("url", "")

            if url in scraped_urls:
                scraped = scraped_urls[url]
                enhanced_result.update({
                    "scraped_title": scraped.get("title", ""),
                    "scraped_content": scraped.get("content", ""),
                    "word_count": scraped.get("word_count", 0),
                    "scraped_at": scraped.get("scraped_at", 0)
                })
                logger.debug(f"[ENHANCE] Enhanced result for {url} with {scraped.get('word_count', 0)} words")

            enhanced_results.append(enhanced_result)

        logger.info(f"[COMPLETE] Enhanced {len(enhanced_results)} search results with scraped content")
        return enhanced_results 