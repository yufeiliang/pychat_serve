from langchain.agents import initialize_agent
from langchain.agents import AgentType

from app.llm.ollama_llm import llm
from app.agent.tools.mysql_tool import query_user_count

tools = [
    query_user_count
]

agent = initialize_agent(
    tools=tools,
    llm=llm,
    agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    verbose=True
)