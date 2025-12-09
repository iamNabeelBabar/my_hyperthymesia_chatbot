# services/db_service.py
import psycopg2
from datetime import datetime
from typing import List, Dict

def get_connection():
    return psycopg2.connect(
        host="localhost",
        dbname="library",
        user="postgres",
        password="Nabeel123",
        port=5432
    )

def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id SERIAL PRIMARY KEY,
            user_query TEXT NOT NULL,
            bot_response TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE INDEX IF NOT EXISTS idx_user_query_fts ON chat_history 
        USING gin (to_tsvector('english', user_query));
    """)
    conn.commit()
    cur.close()
    conn.close()

def save_message(user_query: str, bot_response: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO chat_history (user_query, bot_response)
        VALUES (%s, %s)
    """, (user_query, bot_response))
    conn.commit()
    cur.close()
    conn.close()

def get_last_n_messages(n: int = 5) -> List[Dict[str, str]]:
    """Get last n messages from chat history in chronological order."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT user_query, bot_response 
        FROM chat_history 
        ORDER BY timestamp DESC 
        LIMIT %s
    """, (n,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    
    # Reverse to get chronological order (oldest first)
    reversed_rows = list(reversed(rows))
    
    # Convert to LangChain format: alternating user/assistant messages
    messages = []
    for user_query, bot_response in reversed_rows:
        messages.append({"role": "user", "content": user_query})
        messages.append({"role": "assistant", "content": bot_response})
    
    return messages

def search_relevant_past_queries(keywords: List[str], limit: int = 3) -> List[str]:
    """
    Search past USER queries that contain ANY of the keywords
    Returns list of matching user queries (not responses)
    """
    if not keywords:
        return []
    
    try:
        conn = get_connection()
        cur = conn.cursor()
        # Simple LIKE search on each keyword
        query_conditions = " OR ".join([f"user_query ILIKE %s"] * len(keywords))
        params = [f"%{kw}%" for kw in keywords]
        
        cur.execute(f"""
            SELECT user_query 
            FROM chat_history 
            WHERE {query_conditions}
            ORDER BY timestamp DESC 
            LIMIT %s
        """, params + [limit])
        
        results = [row[0] for row in cur.fetchall()]
        cur.close()
        conn.close()
        return results
    except Exception as e:
        # Fallback if database error
        return []