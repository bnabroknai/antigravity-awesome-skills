import unittest
from unittest.mock import MagicMock, patch
import os
import sys

# Mocking flask BEFORE importing webhook_handler
sys.modules['flask'] = MagicMock()
import flask
flask.Response = MagicMock
flask.abort = MagicMock()

# Now we can import the function to test
# We need to make sure the path is correct for imports
sys.path.append(os.path.dirname(__file__))
from webhook_handler import verify_webhook

class TestWebhookHandler(unittest.TestCase):
    def setUp(self):
        self.token = "test_token"
        self.challenge = "test_challenge"

    @patch('webhook_handler.request')
    @patch.dict(os.environ, {"VERIFY_TOKEN": "test_token"})
    def test_verify_webhook_success(self, mock_request):
        mock_request.args.get.side_effect = lambda key: {
            "hub.mode": "subscribe",
            "hub.verify_token": "test_token",
            "hub.challenge": "test_challenge"
        }.get(key)

        with patch('webhook_handler.Response') as mock_response:
            verify_webhook()
            mock_response.assert_called_with("test_challenge", status=200, mimetype="text/plain")

    @patch('webhook_handler.request')
    @patch.dict(os.environ, {"VERIFY_TOKEN": "test_token"})
    def test_verify_webhook_invalid_token(self, mock_request):
        mock_request.args.get.side_effect = lambda key: {
            "hub.mode": "subscribe",
            "hub.verify_token": "wrong_token",
            "hub.challenge": "test_challenge"
        }.get(key)

        verify_webhook()
        flask.abort.assert_called_with(403, "Verification failed")

    @patch('webhook_handler.request')
    @patch.dict(os.environ, {"VERIFY_TOKEN": "test_token"})
    def test_verify_webhook_missing_token(self, mock_request):
        mock_request.args.get.side_effect = lambda key: {
            "hub.mode": "subscribe",
            "hub.verify_token": None,
            "hub.challenge": "test_challenge"
        }.get(key)

        # This currently works but we want to make sure it doesn't crash after fix
        verify_webhook()
        flask.abort.assert_called_with(403, "Verification failed")

if __name__ == '__main__':
    unittest.main()
