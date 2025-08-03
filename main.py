from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import List, Dict, Any
import logging
import json
import asyncio
from config import Config
from orchestrator import Orchestrator

# Configure detailed logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('headstarter.log')
    ]
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title=Config.API_TITLE,
    description=Config.API_DESCRIPTION,
    version=Config.API_VERSION
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize orchestrator
orchestrator = Orchestrator()

# Pydantic models for request/response
class QueryRequest(BaseModel):
    question: str = Field(..., description="The developer's question or problem", min_length=1, max_length=2000)

class Solution(BaseModel):
    rank: int = Field(..., description="Rank of the solution (1 being the best)")
    fix: str = Field(..., description="Concise explanation of the solution with code snippets if applicable")
    source: str = Field(..., description="URL source of the solution")

class QueryResponse(BaseModel):
    solutions: List[Solution] = Field(..., description="List of ranked solutions")

@app.on_event("startup")
async def startup_event():
    """Initialize the application on startup"""
    try:
        # Validate configuration
        Config.validate()
        logger.info("Configuration validated successfully")
        logger.info("HeadStarter Bot API started successfully")
    except Exception as e:
        logger.error(f"Failed to start application: {str(e)}")
        raise

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "HeadStarter Bot API",
        "description": "AI-Powered Developer Assistant",
        "version": Config.API_VERSION,
        "endpoints": {
            "query": "POST /query - Submit a developer question for AI-powered solutions",
            "query_stream": "POST /query/stream - Submit a developer question with real-time SSE progress updates"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "HeadStarter Bot"}

@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """
    Process a developer query and return AI-powered solutions
    
    This endpoint takes a developer's question and uses Google's Gemini AI
    with web search capabilities to find, analyze, and rank the best solutions.
    """
    try:
        logger.info(f"Received query request: {request.question[:100]}...")
        
        # Process the query through the orchestrator
        result = await orchestrator.process_developer_query(request.question)
        
        # Handle different response structures
        if isinstance(result, dict) and "solutions" in result:
            solutions_data = result["solutions"]
            
            # Handle nested structure: {'solutions': {'solutions': [...]}}
            if isinstance(solutions_data, dict) and "solutions" in solutions_data:
                solutions_data = solutions_data["solutions"]
                
        elif isinstance(result, list):
            solutions_data = result
        else:
            raise HTTPException(
                status_code=500,
                detail="Invalid response structure from AI service"
            )
        
        # Validate the solutions data
        if not isinstance(solutions_data, list):
            raise HTTPException(
                status_code=500,
                detail="Invalid solutions data structure"
            )
        
        # Convert the response to the expected format
        solutions = []
        for solution in solutions_data:
            solutions.append(Solution(
                rank=solution.get("rank", 1),
                fix=solution.get("fix", "No solution provided"),
                source=solution.get("source", "Unknown source")
            ))
        
        logger.info(f"Successfully processed query with {len(solutions)} solutions")
        
        return QueryResponse(solutions=solutions)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@app.post("/quick")
async def quick_query(request: QueryRequest):
    """
    Get a quick response for simple tasks using the Flash model
    
    This endpoint is optimized for speed and cost for simple queries
    that don't require web search or complex reasoning.
    """
    try:
        logger.info(f"Received quick query request: {request.question[:50]}...")
        
        # Get quick response using Flash model
        response = await orchestrator.get_quick_response(request.question)
        
        return {"response": response}
        
    except Exception as e:
        logger.error(f"Error processing quick query: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@app.post("/query/stream")
async def process_query_stream(request: QueryRequest):
    """
    Process a developer query with Server-Sent Events (SSE) for real-time progress updates
    
    This endpoint streams the progress of each step to the client:
    1. Query refinement
    2. Web search
    3. URL scraping
    4. Content analysis
    5. Solution generation
    """
    
    async def generate_sse():
        try:
            # Create a queue to store progress updates
            progress_queue = asyncio.Queue()
            
            def progress_callback(step, message, progress):
                asyncio.create_task(progress_queue.put({
                    'step': step,
                    'message': message,
            'progress': progress
                }))
            
            # Start processing in background
            async def process_query():
                try:
                    result = await orchestrator.process_developer_query(request.question, progress_callback)
                    await progress_queue.put({
                        'step': 'complete',
                        'message': 'Processing complete!',
                        'progress': 100,
                        'solutions': result.get('solutions', [])
                    })
                except Exception as e:
                    await progress_queue.put({
                        'step': 'error',
                        'message': f'Error: {str(e)}',
                        'progress': 0
                    })
            
            # Start the processing task
            task = asyncio.create_task(process_query())
            
            # Stream progress updates
            while True:
                try:
                    # Wait for progress update with timeout
                    progress_data = await asyncio.wait_for(progress_queue.get(), timeout=30.0)
                    
                    if progress_data['step'] == 'complete':
                        yield f"data: {json.dumps(progress_data)}\n\n"
                        break
                    elif progress_data['step'] == 'error':
                        yield f"data: {json.dumps(progress_data)}\n\n"
                        break
                    else:
                        yield f"data: {json.dumps(progress_data)}\n\n"
                        
                except asyncio.TimeoutError:
                    # Send keepalive
                    yield f"data: {json.dumps({'step': 'keepalive', 'message': 'Processing...', 'progress': 50})}\n\n"
            
            # Wait for task to complete
            await task
            
        except Exception as e:
            error_msg = f"Error processing query: {str(e)}"
            yield f"data: {json.dumps({'step': 'error', 'message': error_msg, 'progress': 0})}\n\n"
    
    return StreamingResponse(
        generate_sse(),
        media_type="text/plain",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Content-Type": "text/event-stream",
        }
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 