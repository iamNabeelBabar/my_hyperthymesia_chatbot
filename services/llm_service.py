# services/llm_service.py (final version)
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from services.db_service import get_last_n_messages

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

# Normal chat with last 5 messages
normal_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are MY Hyperthemysia Chatbot — super cute, friendly,  and caring brother.
     Always answer in a warm and playful tone. Never use word baby during chat"""),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{user_query}")
])

normal_chain = normal_prompt | llm

# Hyper memory prompt
hyper_prompt = ChatPromptTemplate.from_messages([
    ("system", """You have perfect autobiographical memory (hyperthymesia).
You are now in HYPER MODE. Use only the memories below to answer accurately.

Relevant past memories:
{context}

If the answer isn't in the memories, reply exactly:
"sorry brother, i don't think you ever told me that ♡"

Keep your answer natural and cute brother."""),
    ("human", "{user_query}")
])

def get_normal_response(user_query: str) -> str:
    history = get_last_n_messages(5)
    response = normal_chain.invoke({"history": history, "user_query": user_query})
    return response.content