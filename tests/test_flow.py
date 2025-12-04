import unittest
from unittest.mock import MagicMock, patch, AsyncMock
import asyncio
from antigravity_rag.chat_agent import ChatAgent, session_manager

class TestFlow(unittest.TestCase):
    def setUp(self):
        self.agent = ChatAgent()
        # Mock OpenAI
        self.agent.client.chat.completions.create = MagicMock(return_value=MagicMock(choices=[MagicMock(message=MagicMock(content="Mock response"))]))
        # Mock Retriever
        self.agent.generate_response = MagicMock(return_value="Mock RAG response")

    def test_intent_classification(self):
        self.assertEqual(self.agent.classify_intent("I want to book an appointment"), "booking")
        self.assertEqual(self.agent.classify_intent("How do I pay?"), "payment")
        self.assertEqual(self.agent.classify_intent("What are your hours?"), "general")

    @patch("antigravity_rag.chat_agent.backend_adapter")
    def test_booking_flow(self, mock_backend):
        # Setup async mock
        mock_backend.check_slots = AsyncMock(return_value=["10:00", "11:00"])
        mock_backend.create_booking = AsyncMock(return_value={"id": 123})
        mock_backend.create_payment_link = AsyncMock(return_value="http://pay.me/123")

        async def run_flow():
            session_id = "test_session"
            
            # 1. User asks to book
            resp = await self.agent.handle_message(session_id, "I want to book a massage")
            self.assertIn("What date", resp["reply_text"])
            
            # 2. User provides date
            resp = await self.agent.handle_message(session_id, "2025-12-06")
            self.assertIn("10:00", resp["reply_text"])
            
            # 3. User picks slot
            resp = await self.agent.handle_message(session_id, "10:00")
            self.assertIn("email", resp["reply_text"])
            
            # 4. User provides email
            resp = await self.agent.handle_message(session_id, "test@example.com")
            self.assertIn("phone", resp["reply_text"])
            
            # 5. User provides phone -> Booking triggers
            resp = await self.agent.handle_message(session_id, "1234567890")
            self.assertIn("http://pay.me/123", resp["reply_text"])

        asyncio.run(run_flow())

if __name__ == "__main__":
    unittest.main()
