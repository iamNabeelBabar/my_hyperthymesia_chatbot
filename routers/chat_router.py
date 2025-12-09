# routers/chat_router.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional

from services.db_service import save_message, search_relevant_past_queries, get_last_n_messages, get_connection
from services.llm_service import get_normal_response, llm, hyper_prompt
from utils.keyword_extractor import extract_keywords

router = APIRouter()

# Request/Response models
class ChatRequest(BaseModel):
    message: str
    hyper_mode: bool = False  # true when Hyper button is clicked

class ChatResponse(BaseModel):
    response: str
    hyper_activated: bool = False
    found_memories: Optional[List[str]] = None


@router.post("/message", response_model=ChatResponse)
async def chat_endpoint(payload: ChatRequest):
    try:
        user_query = payload.message.strip()
        if not user_query:
            raise HTTPException(400, detail="Message cannot be empty")

        hyper_mode = payload.hyper_mode

        if not hyper_mode:
            # ─── NORMAL MODE ───
            bot_response = get_normal_response(user_query)
            save_message(user_query, bot_response)
            return ChatResponse(response=bot_response, hyper_activated=False)

        else:
            # ─── HYPER MODE ACTIVATED ───
            # Step 1: Extract important keywords
            keywords = extract_keywords(user_query)
            
            # Step 2: Search past USER queries that contain these keywords
            relevant_past_queries = search_relevant_past_queries(keywords, limit=5)

            if not relevant_past_queries:
                sorry_response = "sorry brother, i don't think you ever told me that ♡"
                save_message(user_query, sorry_response)
                return ChatResponse(
                    response=sorry_response,
                    hyper_activated=True,
                    found_memories=[]
                )

            # Step 3: Build rich context from the actual past conversations around those queries
            context_lines = []
            for past_query in relevant_past_queries:
                # Get the response that followed this query
                try:
                    conn = get_connection()
                    cur = conn.cursor()
                    cur.execute("""
                        SELECT bot_response FROM chat_history 
                        WHERE user_query = %s 
                        ORDER BY timestamp DESC LIMIT 1
                    """, (past_query,))
                    row = cur.fetchone()
                    cur.close()
                    conn.close()

                    if row:
                        context_lines.append(f"You said: {past_query}")
                        context_lines.append(f"I replied: {row[0]}")
                except Exception as e:
                    pass  # Skip if there's an error fetching this particular memory

            context = "\n".join(context_lines)

            # Step 4: Final Hyper answer using full memory
            hyper_chain = hyper_prompt | llm
            final_response = hyper_chain.invoke({
                "context": context,
                "user_query": user_query
            }).content

            # Save this hyper interaction too
            save_message(user_query, final_response)

            return ChatResponse(
                response=final_response,
                hyper_activated=True,
                found_memories=relevant_past_queries
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, detail=f"Internal server error: {str(e)}")