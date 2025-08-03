# HeadStarter Bot - AI-Powered Developer Assistant

A robust, scalable, and asynchronous backend service that intelligently finds, summarizes, and ranks solutions to developer problems using a **two-stage Gemini Flash approach** with web search and real browser scraping.

## 🚀 Features

- **Two-Stage AI Processing**: Uses Gemini Flash model for both query refinement and content analysis
- **Real Browser Web Scraping**: Uses Browserbase API with actual browser instances for JavaScript-rendered content
- **Multi-Source Web Search**: Integrates DuckDuckGo (free), Serper API, and SerpAPI for comprehensive results
- **Intelligent Query Refinement**: Stage 1 optimizes search queries for better results from official docs, Stack Overflow, etc.
- **Content Analysis & Ranking**: Stage 2 analyzes scraped content and ranks solutions by relevance and quality
- **Source Attribution**: Provides direct links to original sources
- **Asynchronous Processing**: Fast, non-blocking API responses
- **Cost-Effective**: Uses only Gemini Flash model for all operations
- **RESTful API**: Clean, well-documented FastAPI endpoints

## 🏗️ Architecture

```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐    ┌─────────────────┐    ┌─────────────┐
│   Client    │───▶│   FastAPI    │───▶│ Orchestrator│───▶│Gemini Flash     │───▶│Search Handler│
│             │    │   (main.py)  │    │             │    │(Stage 1: Query  │    │             │
└─────────────┘    └──────────────┘    └─────────────┘    │Refinement)      │    └─────────────┘
                                                          └─────────────────┘           │
                                                                                         ▼
                                                                           ┌─────────────────┐
                                                                           │  Web Scraper    │
                                                                           │ • Browserbase API│
                                                                           │ • Real Browsers │
                                                                           │ • JS Rendering  │
                                                                           └─────────────────┘
                                                                                    │
                                                                                    ▼
                                                                          ┌─────────────────┐
                                                                          │  Search APIs    │
                                                                          │ • DuckDuckGo     │
                                                                          │ • Serper        │
                                                                          │ • SerpAPI       │
                                                                          └─────────────────┘
                                                                                    │
                                                                                    ▼
                                                                          ┌─────────────────┐
                                                                          │Gemini Flash     │
                                                                          │(Stage 2: Content│
                                                                          │Analysis)        │
                                                                          └─────────────────┘
```

## 📋 Prerequisites

- Python 3.9+
- Google Generative AI API Key
- pip (Python package manager)

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd HeadStarter-Back
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   # Copy the example environment file
   cp env.example .env
   
   # Edit .env and add your Google API key
   GOOGLE_API_KEY=your_actual_api_key_here
   ```

4. **Get your Google API Key**
   - Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Create a new API key
   - Add it to your `.env` file

## 🚀 Running the Application

### Development Mode
```bash
python main.py
```

### Production Mode
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

## 📚 API Documentation

Once the server is running, visit:
- **Interactive API Docs**: `http://localhost:8000/docs`
- **ReDoc Documentation**: `http://localhost:8000/redoc`

### Endpoints

#### POST `/query`
Main endpoint for processing developer queries with AI-powered solutions.

**Request Body:**
```json
{
  "question": "How to fix 'ModuleNotFoundError: No module named 'requests'' in Python?"
}
```

**Response:**
```json
{
  "solutions": [
    {
      "rank": 1,
      "fix": "Install the requests library using pip: `pip install requests`. This is the most common solution for this error.",
      "source": "https://stackoverflow.com/questions/17309288/importerror-no-module-named-requests"
    },
    {
      "rank": 2,
      "fix": "If you're using a virtual environment, make sure it's activated before installing packages.",
      "source": "https://docs.python.org/3/tutorial/venv.html"
    }
  ]
}
```

#### POST `/quick`
Fast endpoint for simple queries using the Flash model.

**Request Body:**
```json
{
  "question": "What is the difference between list and tuple in Python?"
}
```

**Response:**
```json
{
  "response": "Lists are mutable (can be changed), tuples are immutable (cannot be changed). Lists use square brackets [], tuples use parentheses ()."
}
```

#### GET `/health`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "HeadStarter Bot"
}
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `GOOGLE_API_KEY` | Google Generative AI API Key | Yes | - |
| `BROWSERBASE_API_KEY` | Browserbase API Key (web scraping) | Yes | - |
| `SERPER_API_KEY` | Serper API Key (enhanced search) | No | - |
| `SERPAPI_KEY` | SerpAPI Key (enhanced search) | No | - |
| `PRIMARY_MODEL` | Model for complex queries | No | `gemini-1.5-pro` |
| `FAST_MODEL` | Model for simple queries | No | `gemini-1.5-flash` |

### Model Selection

- **Primary Model** (`gemini-1.5-pro`): Used for complex developer queries requiring web search and deep reasoning
- **Fast Model** (`gemini-1.5-flash`): Used for simple tasks, optimized for speed and cost

### Search Capabilities

The system now uses **smart search** by default, automatically selecting the best available API:

#### Available Search APIs
- **SerpAPI** (Priority 1): Google Search results, requires API key from [serpapi.com](https://serpapi.com/)
- **Serper API** (Priority 2): Google Search results, requires API key from [serper.dev](https://serper.dev/)
- **DuckDuckGo** (Priority 3): Free, no API key required, provides instant answers and related topics

#### Search Modes
- **`"smart"`** (default): Automatically uses the best available API
- **`"multiple"`**: Combines results from all available APIs
- **`"serpapi"`**: Uses only SerpAPI
- **`"serper"`**: Uses only Serper
- **`"duckduckgo"`**: Uses only DuckDuckGo

#### Testing Search APIs
```bash
python test_search.py
```

### Web Scraping Features

- **Real Browser Scraping**: Uses Browserbase API with actual browser instances
- **JavaScript Rendering**: Handles React, Vue, SPA, and dynamic content
- **Anti-Bot Protection**: Bypasses modern anti-bot measures
- **Concurrent Scraping**: Scrapes multiple websites simultaneously for faster results
- **Content Cleaning**: Normalizes and cleans extracted text for better AI processing

## 🧪 Testing

### Using curl

```bash
# Test the main query endpoint
curl -X POST "http://localhost:8000/query" \
     -H "Content-Type: application/json" \
     -d '{"question": "How to handle CORS errors in React?"}'

# Test the quick endpoint
curl -X POST "http://localhost:8000/quick" \
     -H "Content-Type: application/json" \
     -d '{"question": "What is async/await in JavaScript?"}'

# Test health check
curl "http://localhost:8000/health"
```

### Using Python requests

```python
import requests

# Test main query
response = requests.post(
    "http://localhost:8000/query",
    json={"question": "How to fix 'npm install' errors?"}
)
print(response.json())

# Test quick query
response = requests.post(
    "http://localhost:8000/quick",
    json={"question": "What is a REST API?"}
)
print(response.json())
```

## 🔍 Error Handling

The API includes comprehensive error handling:

- **400 Bad Request**: Invalid request format
- **500 Internal Server Error**: AI service errors or configuration issues
- **Graceful Fallbacks**: If JSON parsing fails, returns structured fallback responses

## 📝 Logging

The application includes detailed logging for debugging and monitoring:

- Request processing logs
- AI service interaction logs
- Error logs with stack traces
- Performance metrics

## 🚀 Deployment

### Docker (Recommended)

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Environment Variables for Production

```bash
# Production environment variables
GOOGLE_API_KEY=your_production_api_key
PRIMARY_MODEL=gemini-1.5-pro-preview-0514
FAST_MODEL=gemini-1.5-flash-preview-0514
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the API documentation at `/docs`
- Review the logs for debugging information

## 🔮 Future Enhancements

- [ ] Caching layer for common queries
- [ ] Rate limiting and API key management
- [ ] Multi-language support
- [ ] Advanced filtering and sorting options
- [ ] Integration with additional AI models
- [ ] Real-time streaming responses 