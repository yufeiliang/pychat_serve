from app.agent.agent_executor import agent_chat_stream


async def rag_chat_stream(question: str):
    async for text in agent_chat_stream(question):
        yield text
