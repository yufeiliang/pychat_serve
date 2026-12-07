from langchain_ollama import ChatOllama

from app.config import settings


llm = ChatOllama(
    base_url=settings.OLLAMA_BASE_URL,

    model=settings.LLM_MODEL,

    temperature=settings.LLM_TEMPERATURE
)
