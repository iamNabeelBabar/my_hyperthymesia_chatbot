# main.py
import os
from dotenv import load_dotenv

# Load environment variables from .env file FIRST before any other imports
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from routers import chat_router as chat_router
from services.db_service import init_db

# Lifespan context manager for startup/shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    yield
    # Shutdown (if needed)

# Initialize FastAPI app with lifespan
app = FastAPI(
    title="MY Hyperthymesia Chatbot API",
    description="A cute friend-like chatbot that never forgets anything ♡",
    version="1.0.0",
    lifespan=lifespan
)

# Allow Streamlit frontend to talk to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, change to your domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the chat router
app.include_router(chat_router.router, prefix="/chat", tags=["chat"])

# Health check endpoint
@app.get("/")
async def root():
    return {
        "message": "MY Hyperthymesia Chatbot API is alive and blushing ♡",
        "hyper_mode": "ready to remember everything forever"
    }

# Optional: Run with uvicorn
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)