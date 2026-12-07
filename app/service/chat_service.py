from app.llm.ollama_llm import llm


async def stream_chat(question: str):

    async for chunk in llm.astream(question):

        if chunk.content:
            yield chunk.content
