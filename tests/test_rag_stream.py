import importlib
import unittest
from types import ModuleType
from unittest.mock import Mock, patch

from starlette.responses import StreamingResponse


class RagStreamTests(unittest.IsolatedAsyncioTestCase):
    async def test_agent_answer_is_delivered_as_streaming_text(self):
        logger = ModuleType("app.core.logger")
        logger.logger = Mock()
        with patch.dict("sys.modules", {"app.core.logger": logger}):
            rag = importlib.import_module("app.rag.rag_chain")
        questions = []

        async def answer(question):
            questions.append(question)
            yield "你好"
            yield "，世界"

        messages = []

        async def send(message):
            messages.append(message)

        with patch.object(rag, "agent_chat_stream", answer):
            response = StreamingResponse(rag.rag_chat_stream("你好"))
            await response.stream_response(send)
        self.assertEqual(questions, ["你好"])
        body = b"".join(message.get("body", b"") for message in messages)
        self.assertEqual(body.decode("utf-8"), "你好，世界")
        self.assertFalse(messages[-1]["more_body"])


if __name__ == "__main__":
    unittest.main()
