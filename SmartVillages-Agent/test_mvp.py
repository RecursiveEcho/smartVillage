import json
import unittest
from unittest.mock import Mock, patch

from fastapi.testclient import TestClient


class SyncTests(unittest.TestCase):
    @patch("sync_announcements.httpx.get")
    def test_fetches_all_pages(self, get):
        first = Mock()
        first.json.return_value = {
            "code": 200,
            "data": {"records": [{"id": 1}], "pages": 2},
        }
        second = Mock()
        second.json.return_value = {
            "code": 200,
            "data": {"records": [{"id": 2}], "pages": 2},
        }
        get.side_effect = [first, second]

        from sync_announcements import fetch_published_announcements

        self.assertEqual(fetch_published_announcements(), [{"id": 1}, {"id": 2}])
        self.assertEqual(get.call_count, 2)


class ApiTests(unittest.TestCase):
    @patch("app.run_agent", return_value=("回答", ["source"], [{"id": "1"}]))
    def test_chat_rejects_blank_and_returns_session_id(self, run_agent):
        from app import app, session_history

        session_history.clear()
        client = TestClient(app)
        self.assertEqual(client.post("/ai/chat", json={"message": " "}).status_code, 422)
        response = client.post(
            "/ai/chat",
            json={"message": "询问", "session_id": "session-1"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            "answer": "回答",
            "sources": ["source"],
            "session_id": "session-1",
        })
        run_agent.assert_called_once_with("询问", history=[])


if __name__ == "__main__":
    unittest.main()
