# utils/keyword_extractor.py
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
from typing import List
import re

class Keywords(BaseModel):
    individual_keywords: List[str] = Field(
        description="5-8 important single words or numbers that the user mentioned. "
                    "Examples: 'wifi', 'password', 'cat', 'Luna', 'key', '8888', 'netflix', 'birthday', 'June', etc."
    )
    two_three_word_phrases: List[str] = Field(
        description="3-6 important 2-3 word phrases that capture key concepts. "
                    "Examples: 'wifi password', 'cat Luna', 'house key', 'netflix account', 'birthday June', etc. "
                    "Only include actual phrases from the message."
    )

parser = PydanticOutputParser(pydantic_object=Keywords)

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.0)  # Zero temp = no hallucination

# Strong few-shot prompt – separates individual keywords and 2-3 word phrases
prompt_template = """
You are a perfect personal memory extractor that separates keywords into two categories.

Extract ONLY real personal facts the user just shared, organized as follows:

INDIVIDUAL KEYWORDS: Single important words or numbers
- Examples: 'wifi', 'password', 'cat', 'Luna', 'key', '8888', 'netflix', 'birthday', 'June'

TWO-THREE WORD PHRASES: Important combinations that capture key concepts
- Examples: 'wifi password', 'cat Luna', 'house key', 'netflix account', 'birthday June 15'

Rules:
- If user says "my wifi password is Sunny2025!" → 
  Individual: ["wifi", "password", "Sunny2025"]
  Phrases: ["wifi password", "wifi Sunny2025"]
- If user says "my cat Luna sleeps a lot" → 
  Individual: ["cat", "Luna", "sleeps"]
  Phrases: ["cat Luna", "sleeps lot"]
- If user says "house key is 1234" → 
  Individual: ["house", "key", "1234"]
  Phrases: ["house key", "key 1234"]
- Never invent information
- Search for both 2-word AND 3-word phrases
- Include relevant numeric codes, passwords, names

Message: {query}

{format_instructions}
"""

from langchain_core.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_messages([
    ("system", prompt_template),
])

chain = prompt | llm | parser

def extract_keywords(user_query: str) -> List[str]:
    """
    Extract keywords from user query.
    Returns combined list of individual keywords AND 2-3 word phrases for comprehensive search.
    """
    if not user_query or len(user_query.strip()) < 3:
        return []

    try:
        result = chain.invoke({
            "query": user_query,
            "format_instructions": parser.get_format_instructions()
        })
        
        # Combine both individual keywords and phrases
        all_keywords = result.individual_keywords + result.two_three_word_phrases
        
        # Clean up: lowercase, strip, dedupe
        seen = set()
        final = []
        for kw in all_keywords:
            kw = kw.strip()
            if kw:
                low = kw.lower()
                if low not in seen:
                    seen.add(low)
                    final.append(low)
        
        return final

    except Exception as e:
        # Smart fallback – still catches obvious ones
        text = user_query.lower()
        candidates = []

        # Extract individual words and 2-3 word phrases
        words = text.split()
        
        # Add individual important words
        important_patterns = [
            r'\b(wifi|password|cat|dog|key|code|pin|netflix|spotify|birthday|allergy|account|name)\b',
            r'\b([a-zA-Z]{4,})\b',  # Words 4+ chars
            r'\b(\d{4,})\b',  # Numbers 4+ digits
        ]
        
        for pattern in important_patterns:
            matches = re.findall(pattern, text)
            candidates.extend(matches)
        
        # Extract 2-word phrases
        for i in range(len(words) - 1):
            phrase_2 = f"{words[i]} {words[i+1]}"
            if len(phrase_2) > 5 and phrase_2 not in candidates:
                candidates.append(phrase_2)
        
        # Extract 3-word phrases
        for i in range(len(words) - 2):
            phrase_3 = f"{words[i]} {words[i+1]} {words[i+2]}"
            if len(phrase_3) > 8 and phrase_3 not in candidates:
                candidates.append(phrase_3)
        
        # Dedupe and limit
        final_candidates = list(dict.fromkeys([c.lower().strip() for c in candidates if c.strip()]))
        return final_candidates[:15]  # Return up to 15 keywords