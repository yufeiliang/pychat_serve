import importlib
import json
import unittest
from types import ModuleType
from unittest.mock import AsyncMock, Mock, patch

from langchain_core.messages import AIMessage, AIMessageChunk, ToolMessage
from langchain_core.runnables import RunnableLambda

from app.agent.tools import web_search


class AgentStreamTests(unittest.IsolatedAsyncioTestCase):
    async def test_search_results_reach_streaming_answer(self):
        logger = ModuleType("app.core.logger")
        logger.logger = Mock()
        with patch.dict("sys.modules", {"app.core.logger": logger}):
            agent = importlib.import_module("app.agent.agent_executor")
        planner = Mock()
        planner.ainvoke = AsyncMock(side_effect=[
            AIMessage(content="", tool_calls=[{
                "name": "search_web", "args": {"query": "Python resources"}, "id": "web-1",
            }]), AIMessage(content="READY"),
        ])
        prompts = []

        async def answer(messages):
            prompts.append(messages)
            yield AIMessageChunk(content="参考 https://www.python.org")

        model = RunnableLambda(answer)
        model.bind_tools = Mock(return_value=planner)
        with patch.object(agent, "llm", model), patch.object(
            web_search, "search_web_sync", return_value={"results": [
                {"title": "Python", "url": "https://www.python.org", "snippet": "Official"}
            ]},
        ):
            output = [chunk async for chunk in agent.agent_chat_stream("找一些 Python 网上资源")]
        self.assertEqual(output, ["参考 https://www.python.org"])
        evidence = [m for m in prompts[0] if isinstance(m, ToolMessage)]
        self.assertEqual(evidence[0].tool_call_id, "web-1")
        self.assertIn("https://www.python.org", evidence[0].content)

    async def test_search_failure_is_reported_as_tool_error(self):
        logger = ModuleType("app.core.logger")
        logger.logger = Mock()
        with patch.dict("sys.modules", {"app.core.logger": logger}):
            agent = importlib.import_module("app.agent.agent_executor")
        planner = Mock()
        planner.ainvoke = AsyncMock(side_effect=[
            AIMessage(content="", tool_calls=[{
                "name": "search_web", "args": {"query": "test"}, "id": "web-2",
            }]), AIMessage(content="READY"),
        ])
        prompts = []

        async def answer(messages):
            prompts.append(messages)
            yield AIMessageChunk(content="查询未成功")

        model = RunnableLambda(answer)
        model.bind_tools = Mock(return_value=planner)
        with patch.object(agent, "llm", model), patch.object(
            web_search, "search_web_sync", side_effect=RuntimeError("offline"),
        ):
            output = [chunk async for chunk in agent.agent_chat_stream("搜索 test")]
        self.assertEqual(output, ["查询未成功"])
        evidence = next(m for m in prompts[0] if isinstance(m, ToolMessage))
        self.assertIn("error", json.loads(evidence.content))


if __name__ == "__main__":
    unittest.main()
