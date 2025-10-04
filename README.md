# Tour Guide API

## Overview
This project is a FastAPI-based web service that generates detailed travel itineraries using AI and web search tools. It integrates hotel recommendations and uses a large language model to create custom travel plans.

## Features
- **FastAPI** backend for serving travel plans via REST API
- **LangGraph** for orchestrating workflow between input collection, hotel search, and itinerary generation
- **Hotel recommendations** using Tavily web search
- **AI itinerary generation** using ChatGroq (LLM)
- **Environment variable support** via `.env` file

## File Structure
- `app.py`: Main FastAPI app and workflow logic
- `app1.py`, `interface.py`: Additional/related code (not described here)
- `hotel/`: Python virtual environment (excluded from git)
- `.env`: Environment variables (excluded from git)

## API Usage
### Endpoint
`POST /plan`

#### Request Body
```json
{
  "To": "Destination city",
  "From": "Origin city",
  "days": 5,
  "plan_type": "middle" // budget: low, middle, or high
}
```

#### Response
```json
{
  "plan": "...detailed itinerary..."
}
```

## Setup Instructions
1. **Clone the repository**
2. **Create and activate a Python virtual environment** (recommended)
3. **Install dependencies**:
   ```sh
   pip install -r requirements.txt
   ```
4. **Create a `.env` file** for any required environment variables (API keys, etc.)
5. **Run the app**:
   ```sh
   uvicorn app:app --reload
   ```

## Dependencies
- fastapi
- uvicorn
- pydantic
- langgraph
- langchain
- langchain_groq
- langchain_community
- python-dotenv

## Notes
- The `hotel/` folder is a local virtual environment and should not be committed.
- The `.env` file is required for secrets and API keys.
- The app uses external APIs/services (Tavily, Groq LLM) and may require API keys.

## License
Specify your license here.
