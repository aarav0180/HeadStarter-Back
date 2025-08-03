import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for HeadStarter Bot"""
    
    # Google Generative AI Configuration
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    
    # Search API Configuration (optional)
    SERPER_API_KEY = os.getenv("SERPER_API_KEY")
    SERPAPI_KEY = os.getenv("SERPAPI_KEY")
    
    # Browserbase Configurationss
    BROWSERBASE_API_KEY = os.getenv("BROWSERBASE_API_KEY")
    BROWSERBASE_PROJECT_ID = os.getenv("BROWSERBASE_PROJECT_ID")
    
    # Model Configuration (Using only Flash model)
    FLASH_MODEL = "gemini-2.0-flash"
    
    # API Configuration
    API_TITLE = "HeadStarter Bot API"
    API_DESCRIPTION = "AI-Powered Developer Assistant"
    API_VERSION = "1.0.0"
    
    # Validation
    @classmethod
    def validate(cls):
        """Validate that all required environment variables are set"""
        if not cls.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY environment variable is required")
        
        if not cls.BROWSERBASE_API_KEY:
            raise ValueError("BROWSERBASE_API_KEY environment variable is required")
        
        if not cls.BROWSERBASE_PROJECT_ID:
            raise ValueError("BROWSERBASE_PROJECT_ID environment variable is required")
        
        return True 