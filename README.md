# 🧠 MY Hyperthymesia Chatbot

An advanced AI chatbot with **perfect memory** (hyperthymesia) that never forgets anything you tell it. It combines LangChain, FastAPI, Streamlit, and PostgreSQL to create an intelligent conversational AI that learns and remembers personal information.

## ✨ Features

- **Normal Chat Mode**: Conversational AI that maintains context from last 5 messages
- **Hyper Memory Mode**: Uses perfect autobiographical memory to recall past conversations
- **Smart Keyword Extraction**: Automatically extracts 1-3 word phrases for accurate memory search
- **Persistent Storage**: All conversations stored in PostgreSQL database
- **Web UI**: Beautiful Streamlit frontend with ChatGPT-style interface
- **REST API**: FastAPI backend for extensibility

## 🏗️ Architecture

```
MY_Hyperthymesia_Chatbot/
├── main.py                 # FastAPI server entry point
├── app.py                  # Streamlit frontend
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (API keys)
│
├── routers/
│   └── chat_router.py      # Chat endpoints and logic
│
├── services/
│   ├── llm_service.py      # LangChain LLM integration
│   └── db_service.py       # PostgreSQL database operations
│
└── utils/
    └── keyword_extractor.py # Intelligent keyword extraction
```

## 📋 Prerequisites

- Python 3.9+
- PostgreSQL 12+
- OpenAI API Key
- conda or venv for virtual environment

## 🚀 Setup Instructions

### 1. Clone and Navigate
```bash
cd MY_Hyperthemsia_Chatbot
```

### 2. Create Virtual Environment
```bash
conda create -n myenv python=3.9
conda activate myenv
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment
Create a `.env` file in the project root:
```env
OPENAI_API_KEY=your_openai_api_key_here
```

### 5. Setup PostgreSQL Database
Ensure PostgreSQL is running on `localhost:5432`:
```bash
# Update credentials in services/db_service.py if needed
host="localhost"
dbname="library"
user="postgres"
password="Nabeel123"
port=5432
```

## 🎯 Running the Application

### Start the Backend API (in terminal 1)
```bash
python main.py
```
or with uvicorn directly:
```bash
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

**API will be available at**: `http://127.0.0.1:8000`
**API Docs**: `http://127.0.0.1:8000/docs`

### Start the Frontend (in terminal 2)
```bash
streamlit run app.py
```

**Streamlit will be available at**: `http://localhost:8501`

## 📖 How It Works

### Normal Mode
1. User sends a message
2. System fetches last 5 messages for context
3. LLM generates response based on conversation history
4. Response is saved to database

### Hyper Mode (Memory Recall)
1. User enables "Hyper Mode" checkbox
2. Keywords are extracted from user query
3. System searches database for past queries containing those keywords
4. Relevant past conversations are retrieved as context
5. LLM generates response using memory context
6. Falls back to "sorry brother, i don't think you ever told me that ♡" if no memories found

## 🔑 Key Components

### LLM Service (`services/llm_service.py`)
- **Normal Prompt**: Standard conversational AI with context memory
- **Hyper Prompt**: Memory-aware response generation with perfect recall

### Database Service (`services/db_service.py`)
- `init_db()`: Creates `chat_history` table on startup
- `save_message()`: Stores user queries and bot responses
- `get_last_n_messages()`: Retrieves conversation history
- `search_relevant_past_queries()`: Keyword-based memory search

### Keyword Extractor (`utils/keyword_extractor.py`)
- Extracts individual keywords (single words/numbers)
- Extracts 2-3 word phrases for better context
- Combined approach: returns both for comprehensive search
- Smart fallback for LLM failures

### Chat Router (`routers/chat_router.py`)
- POST `/chat/message`: Main chat endpoint
- Handles both normal and hyper modes
- Error handling and validation

## 🗄️ Database Schema

**Table: `chat_history`**
```sql
CREATE TABLE chat_history (
    id SERIAL PRIMARY KEY,
    user_query TEXT NOT NULL,
    bot_response TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_user_query_fts ON chat_history 
USING gin (to_tsvector('english', user_query));
```

## 🔌 API Endpoints

### POST `/chat/message`
Send a chat message and get a response.

**Request Body:**
```json
{
    "message": "My WiFi password is SecurePass2025",
    "hyper_mode": false
}
```

**Response:**
```json
{
    "response": "Got it! I'll remember your WiFi password.",
    "hyper_activated": false,
    "found_memories": null
}
```

### GET `/`
Health check endpoint.

**Response:**
```json
{
    "message": "MY Hyperthymesia Chatbot API is alive and blushing ♡",
    "hyper_mode": "ready to remember everything forever"
}
```

## 🧪 Testing the API

### Using curl
```bash
# Normal mode
curl -X POST http://localhost:8000/chat/message \
  -H "Content-Type: application/json" \
  -d '{"message": "My cat is named Luna", "hyper_mode": false}'

# Hyper mode (recall memory)
curl -X POST http://localhost:8000/chat/message \
  -H "Content-Type: application/json" \
  -d '{"message": "What is my cat name?", "hyper_mode": true}'
```

### Using Python
```python
import requests

response = requests.post(
    "http://localhost:8000/chat/message",
    json={
        "message": "Remember: my favorite color is blue",
        "hyper_mode": False
    }
)
print(response.json())
```

## 🔧 Troubleshooting

### Port already in use
```bash
# Change port in main.py or use:
python -m uvicorn main:app --host 127.0.0.1 --port 8001
```

### Database connection error
- Ensure PostgreSQL is running
- Check credentials in `services/db_service.py`
- Verify database `library` exists

### OpenAI API key error
- Verify `.env` file exists with correct API key
- Ensure `.env` is loaded before imports in `main.py`

### Module import errors
- Ensure `__init__.py` exists in all package directories
- Activate correct conda environment

## 📦 Dependencies

- **FastAPI**: Web framework for API
- **Streamlit**: Web framework for UI
- **LangChain**: LLM orchestration
- **LangChain OpenAI**: OpenAI integration
- **psycopg2-binary**: PostgreSQL driver
- **pydantic**: Data validation
- **python-dotenv**: Environment variables
- **uvicorn**: ASGI server

## 🔒 Security Notes

⚠️ **Important**: Never commit `.env` file with real API keys!
- Add `.env` to `.gitignore`
- Use environment variables in production
- Rotate API keys regularly

## 🚀 Future Enhancements

- [ ] User authentication
- [ ] Multiple user profiles
- [ ] Vector database for semantic search
- [ ] Advanced memory organization (tags, categories)
- [ ] Conversation export/import
- [ ] Analytics dashboard
- [ ] Docker containerization
- [ ] Deployment to cloud

## 📝 License

This project is open source and available for educational purposes.

## 👨‍💻 Author

Created with ❤️ by Nabeel Babar

---

**Happy chatting with your AI friend! 🧠✨**
