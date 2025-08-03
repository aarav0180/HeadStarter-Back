import google.generativeai as genai
from typing import Dict, List, Any, Optional, Callable
import json
import logging
from config import Config
from search_handler import SearchHandler

logger = logging.getLogger(__name__)

class GeminiHandler:
    """Handler for Google Generative AI operations using Flash model only"""
    
    def __init__(self):
        """Initialize the Gemini handler with API key"""
        genai.configure(api_key=Config.GOOGLE_API_KEY)
        # Use only the Flash model for all operations
        self.model = genai.GenerativeModel(Config.FLASH_MODEL)
        self.search_handler = SearchHandler()
    
    async def get_grounded_response(self, question: str, progress_callback: Optional[Callable] = None) -> Dict[str, Any]:
        """
        Get a grounded response using two-stage Flash model approach:
        Stage 1: Refine query for better search results
        Stage 2: Analyze scraped content and generate solutions
        
        Args:
            question (str): The developer's question/problem
            progress_callback (Optional[Callable]): Callback for progress updates
            
        Returns:
            Dict[str, Any]: Structured response with solutions
        """
        logger.info(f"[GEMINI] Starting two-stage Gemini Flash process for question: '{question[:100]}...'")
        
        try:
            # Stage 1: Refine the query for better search results
            logger.info("[STAGE1] Stage 1: Refining query for better search results...")
            refined_query = await self._refine_query_for_search(question)
            logger.info(f"[REFINE] Query refined: '{question}' -> '{refined_query}'")
            
            # Stage 2: Search the web and scrape actual websites
            if progress_callback:
                progress_callback("web_search", "Searching the web for relevant solutions...", 30)
            logger.info("[STAGE2] Stage 2: Searching web and scraping content...")
            search_results = await self.search_handler.search_and_scrape(refined_query, api_type="multiple", max_urls=6, progress_callback=progress_callback)
            logger.info(f"[RESULTS] Found {len(search_results)} search results with scraped content")
            
            # Stage 3: Analyze scraped content and generate solutions
            if progress_callback:
                progress_callback("content_analysis", "Analyzing content and generating solutions...", 80)
            logger.info("[STAGE3] Stage 3: Analyzing content and generating solutions...")
            result = await self._analyze_content_and_generate_solutions(question, search_results)
            
            # Handle the response structure
            if isinstance(result, dict) and "solutions" in result:
                logger.info(f"[SOLUTIONS] Generated {len(result['solutions'])} solutions and {len(result.get('suggestions', []))} suggestions")
                return result
            else:
                logger.info(f"[SOLUTIONS] Generated {len(result)} solutions")
                return {"solutions": result}
            
        except Exception as e:
            logger.error(f"[ERROR] Error in two-stage process: {str(e)}")
            # Return error response
            return {
                "solutions": [
                    {
                        "rank": 1,
                        "fix": f"Error occurred while processing your request: {str(e)}",
                        "source": "HeadStarter Bot"
                    }
                ]
            }
    
    async def _refine_query_for_search(self, original_question: str) -> str:
        """
        Stage 1: Refine the query to get better search results from official docs, Stack Overflow, etc.
        
        Args:
            original_question (str): Original user question
            
        Returns:
            str: Refined search query
        """
        logger.debug(f"[REFINE] Stage 1: Refining query: '{original_question}'")
        
        prompt = f"""You are a search query optimizer. Your task is to create a simple, effective search query for the following developer question.

Original Question: {original_question}

Create a refined search query that:
1. Uses simple, clear keywords
2. Focuses on the core problem/solution
3. Includes relevant technology names
4. Is optimized for search engines

Guidelines:
- Keep it under 10 words
- Use the most important keywords only
- Include the main technology/framework name
- Focus on the specific problem or solution needed
- Avoid overly complex boolean operators

Examples:
- "Python requests install" instead of complex boolean queries
- "Tailwind CSS setup error" instead of long technical queries
- "React useState hook example" instead of verbose descriptions

Return ONLY the refined search query, no other text:"""

        try:
            logger.debug("[GEMINI] Calling Gemini Flash for query refinement...")
            response = await self.model.generate_content_async(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.1,  # Low temperature for consistent results
                    max_output_tokens=100,
                )
            )
            
            refined_query = response.text.strip()
            # Remove quotes if present
            if refined_query.startswith('"') and refined_query.endswith('"'):
                refined_query = refined_query[1:-1]
            
            logger.debug(f"[RESULT] Query refinement result: '{refined_query}'")
            return refined_query if refined_query else original_question
            
        except Exception as e:
            logger.error(f"[ERROR] Query refinement failed: {str(e)}, using original question")
            # Fallback to original question if refinement fails
            return original_question
    
    async def _analyze_content_and_generate_solutions(self, original_question: str, search_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Stage 2: Analyze scraped content and generate ranked solutions
        
        Args:
            original_question (str): Original user question
            search_results (List[Dict[str, Any]]): Search results with scraped content
            
        Returns:
            List[Dict[str, Any]]: Ranked solutions
        """
        logger.debug(f"[ANALYZE] Stage 2: Analyzing {len(search_results)} search results for solutions")
        
        # Prepare content for analysis
        content_summary = ""
        if search_results:
            content_summary = "\n\nScraped Content from Websites:\n"
            for i, result in enumerate(search_results[:6], 1):
                content_summary += f"\n--- Source {i} ---\n"
                content_summary += f"Title: {result.get('title', result.get('scraped_title', 'Unknown'))}\n"
                content_summary += f"URL: {result.get('url', 'Unknown')}\n"
                content_summary += f"Source Type: {result.get('source', 'Unknown')}\n"
                
                if result.get('scraped_content'):
                    # Include first 1200 characters of scraped content to capture code snippets
                    content = result['scraped_content'][:1200]
                    content_summary += f"Content: {content}...\n"
                    logger.debug(f"[CONTENT] Using scraped content from {result.get('url', 'Unknown')} ({len(content)} chars)")
                else:
                    snippet = result.get('snippet', 'No content available')
                    # Try to extract code snippets from snippet
                    code_snippets = self._extract_code_from_snippet(snippet)
                    if code_snippets:
                        content_summary += f"Summary: {snippet[:500]}...\n"
                        content_summary += f"Code Snippets Found: {code_snippets}\n"
                        logger.debug(f"[CODE] Found code snippets in snippet from {result.get('url', 'Unknown')}")
                    else:
                        content_summary += f"Summary: {snippet[:500]}...\n"
                    logger.debug(f"[SNIPPET] Using snippet from {result.get('url', 'Unknown')} ({len(snippet)} chars)")
        
        prompt = f"""You are an expert Senior Software Engineer. Analyze the following scraped content from websites and provide a structured response for the developer's problem.

Original Question: {original_question}

{content_summary}

Provide a response in clean JSON format with this exact structure:

{{
  "solutions": [
    {{
      "rank": 1,
      "type": "problem_identification",
      "fix": "Detailed explanation of the problem and why it occurs",
      "source": "exact URL from scraped content"
    }},
    {{
      "rank": 2,
      "type": "problem_identification", 
      "fix": "Alternative explanation or additional context about the problem",
      "source": "exact URL from scraped content"
    }},
    {{
      "rank": 3,
      "type": "solution",
      "fix": "First solution with COMPLETE code examples if found",
      "source": "exact URL from scraped content"
    }},
    {{
      "rank": 4,
      "type": "solution",
      "fix": "Second solution with COMPLETE code examples if found",
      "source": "exact URL from scraped content"
    }},
    {{
      "rank": 5,
      "type": "solution",
      "fix": "Third solution with COMPLETE code examples if found",
      "source": "exact URL from scraped content"
    }},
    {{
      "rank": 6,
      "type": "solution",
      "fix": "Fourth solution with COMPLETE code examples if found",
      "source": "exact URL from scraped content"
    }}
  ],
  "suggestions": [
    {{
      "prompt": "Alternative search query if the above solutions don't work",
      "reason": "Why this search might help"
    }},
    {{
      "prompt": "Another alternative search query",
      "reason": "Why this search might help"
    }},
    {{
      "prompt": "Third alternative search query",
      "reason": "Why this search might help"
    }}
  ]
}}

IMPORTANT RULES:
1. First 2 solutions (rank 1-2) should focus on PROBLEM IDENTIFICATION - explaining what the issue is and why it occurs
2. Next 4 solutions (rank 3-6) should provide ACTUAL SOLUTIONS with complete code examples from the scraped content
3. DO NOT create placeholder content - use actual information from the scraped URLs
4. Include COMPLETE code blocks with proper syntax highlighting and all imports/dependencies
5. Use exact URLs from the scraped content for sources
6. Suggestions should be different search queries the user can try if current solutions don't work
7. If no code is found in scraped content, explain the solution without code but still provide actionable steps

Focus on:
- Official documentation for problem identification
- Stack Overflow/GitHub for practical solutions
- Complete code examples with proper syntax
- Multiple language examples (Python, Node.js, etc.)

Return ONLY valid JSON, no other text:"""

        try:
            logger.debug("[GEMINI] Calling Gemini Flash for content analysis and solution generation...")
            response = await self.model.generate_content_async(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.2,  # Low temperature for consistent solutions
                    max_output_tokens=1500,
                )
            )
            
            response_text = response.text.strip()
            logger.debug(f"[LENGTH] Raw Gemini response length: {len(response_text)} characters")
            
            # Try to parse the JSON response
            try:
                # Clean the response text to extract JSON
                json_start = response_text.find('{')
                json_end = response_text.rfind('}') + 1
                
                if json_start != -1 and json_end != 0:
                    json_str = response_text[json_start:json_end]
                    result = json.loads(json_str)
                    
                    # Validate and return solutions with suggestions
                    if 'solutions' in result and isinstance(result['solutions'], list):
                        solutions = result['solutions']
                        suggestions = result.get('suggestions', [])
                        logger.debug(f"[SUCCESS] Successfully parsed {len(solutions)} solutions and {len(suggestions)} suggestions from JSON")
                        
                        # Return both solutions and suggestions
                        response_data = {"solutions": solutions}
                        if suggestions:
                            response_data["suggestions"] = suggestions
                        
                        return response_data
                    else:
                        logger.warning("[WARNING] Invalid JSON structure, creating fallback solutions")
                        return {"solutions": self._create_fallback_solutions(response_text)}
                else:
                    logger.warning("[WARNING] No JSON found in response, creating fallback solutions")
                    return {"solutions": self._create_fallback_solutions(response_text)}
                    
            except json.JSONDecodeError as e:
                logger.error(f"[ERROR] JSON parsing failed: {str(e)}, creating fallback solutions")
                return {"solutions": self._create_fallback_solutions(response_text)}
                
        except Exception as e:
            logger.error(f"[ERROR] Content analysis failed: {str(e)}")
            return self._create_fallback_solutions(f"Error analyzing content: {str(e)}")
    
    def _extract_code_from_snippet(self, snippet: str) -> List[str]:
        """
        Extract code snippets from search result snippets
        
        Args:
            snippet (str): Search result snippet
            
        Returns:
            List[str]: List of code snippets found
        """
        import re
        
        code_snippets = []
        
        # Look for code patterns in snippets
        patterns = [
            r'```(\w+)?\n(.*?)```',  # Markdown code blocks
            r'`([^`]+)`',  # Inline code
            r'import\s+\w+',  # Python imports
            r'const\s+\w+',  # JavaScript const
            r'function\s+\w+',  # JavaScript functions
            r'def\s+\w+',  # Python functions
            r'class\s+\w+',  # Python classes
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, snippet, re.DOTALL | re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    code_snippets.extend(match)
                else:
                    code_snippets.append(match)
        
        return code_snippets

    def _create_fallback_solutions(self, response_text: str) -> List[Dict[str, Any]]:
        """
        Create fallback solutions when JSON parsing fails
        
        Args:
            response_text (str): The raw response text from Gemini
            
        Returns:
            List[Dict[str, Any]]: Fallback solutions
        """
        return [
            {
                "rank": 1,
                "fix": f"Here's what I found: {response_text[:500]}...",
                "source": "HeadStarter Bot (Processed Response)"
            }
        ]
    
    async def get_fast_response(self, question: str) -> str:
        """
        Get a fast response using the Flash model for simple tasks
        
        Args:
            question (str): Simple question or task
            
        Returns:
            str: Quick response
        """
        try:
            response = await self.model.generate_content_async(question)
            return response.text
        except Exception as e:
            return f"Error: {str(e)}" 