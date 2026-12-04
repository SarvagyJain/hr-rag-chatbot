from config import GROQ_API_KEY, LLM_MODEL
from langchain_groq import ChatGroq

assert GROQ_API_KEY, "GROQ_API_KEY missing. Check your .env file"
llm = ChatGroq(model=LLM_MODEL, api_key=GROQ_API_KEY, temperature=0)
print(llm.invoke("Reply with the single word: ready").content) 