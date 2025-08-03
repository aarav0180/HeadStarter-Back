from typing import Dict, Any, Optional, Callable
from gemini_handler import GeminiHandler
import logging

# Configure logging
logger = logging.getLogger(__name__)

class Orchestrator:
    """Main orchestrator for HeadStarter Bot operations"""
    
    def __init__(self):
        """Initialize the orchestrator with Gemini handler"""
        self.gemini_handler = GeminiHandler()
    
    async def process_developer_query(self, question: str, progress_callback: Optional[Callable] = None) -> Dict[str, Any]:
        """
        Process a developer query through the complete pipeline
        
        Args:
            question (str): The developer's question/problem
            
        Returns:
            Dict[str, Any]: Structured response with solutions
        """
        try:
            logger.info(f"[START] Starting to process developer query: '{question[:100]}...'")
            
            if progress_callback:
                progress_callback("start", "Starting to process your query...", 5)
            
            # Step 1: Query refinement
            if progress_callback:
                progress_callback("query_refinement", "Refining your query for better search results...", 15)
            
            # Step 2: Get grounded response from Gemini
            logger.info("[GEMINI] Calling Gemini handler for grounded response...")
            response = await self.gemini_handler.get_grounded_response(question, progress_callback)
            
            if progress_callback:
                progress_callback("complete", "Processing complete!", 100)
            
            # Handle response structure
            if isinstance(response, dict) and "solutions" in response:
                solutions = response["solutions"]
                suggestions = response.get("suggestions", [])
                logger.info(f"[COMPLETE] Query processing completed. Generated {len(solutions)} solutions and {len(suggestions)} suggestions")
                return response
            elif isinstance(response, list):
                # Handle case where response is a list of solutions
                logger.info(f"[COMPLETE] Query processing completed. Generated {len(response)} solutions")
                return {"solutions": response}
            else:
                # Fallback for old structure
                solutions_count = len(response.get('solutions', []))
                logger.info(f"[COMPLETE] Query processing completed. Generated {solutions_count} solutions")
                return response
            
        except Exception as e:
            logger.error(f"[ERROR] Error processing query: {str(e)}")
            
            # Return error response
            return {
                "solutions": [
                    {
                        "rank": 1,
                        "fix": f"An error occurred while processing your request. Please try again later. Error: {str(e)}",
                        "source": "HeadStarter Bot"
                    }
                ]
            }
    
    async def get_quick_response(self, question: str) -> str:
        """
        Get a quick response for simple tasks using the Flash model
        
        Args:
            question (str): Simple question or task
            
        Returns:
            str: Quick response
        """
        try:
            logger.info(f"Processing quick query: {question[:50]}...")
            response = await self.gemini_handler.get_fast_response(question)
            return response
        except Exception as e:
            logger.error(f"Error processing quick query: {str(e)}")
            return f"Error: {str(e)}" 