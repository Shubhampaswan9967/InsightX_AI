
import unittest
from unittest.mock import patch, Mock

from modules.ai_provider import (
    AIProviderError,
    get_provider_status,
    generate_ai_response,
    explain_verified_result
)


class TestAIProvider(unittest.TestCase):

    @patch("modules.ai_provider.requests.get")
    def test_ollama_status_success(self, mock_get):
        response = Mock()
        response.status_code = 200
        response.json.return_value = {
            "models": [{"name": "llama3.2:latest"}]
        }
        mock_get.return_value = response

        result = get_provider_status(
            provider="ollama",
            model="llama3.2"
        )

        self.assertTrue(result["available"])
        self.assertTrue(result["model_available"])

    @patch("modules.ai_provider.requests.get")
    def test_ollama_status_model_missing(self, mock_get):
        response = Mock()
        response.status_code = 200
        response.json.return_value = {
            "models": [{"name": "mistral:latest"}]
        }
        mock_get.return_value = response

        result = get_provider_status(
            provider="ollama",
            model="llama3.2"
        )

        self.assertTrue(result["available"])
        self.assertFalse(result["model_available"])

    @patch("modules.ai_provider.requests.get")
    def test_ollama_connection_failure(self, mock_get):
        import requests
        mock_get.side_effect = requests.exceptions.ConnectionError()

        result = get_provider_status("ollama")

        self.assertFalse(result["available"])

    def test_openai_missing_api_key(self):
        with patch.dict("os.environ", {}, clear=True):
            result = get_provider_status(
                provider="openai",
                api_key=""
            )

        self.assertFalse(result["available"])

    def test_empty_prompt_rejected(self):
        with self.assertRaises(ValueError):
            generate_ai_response("   ")

    def test_unsupported_provider_rejected(self):
        with self.assertRaises(ValueError):
            generate_ai_response(
                "Hello",
                provider="unknown"
            )

    @patch("modules.ai_provider.requests.post")
    def test_ollama_response(self, mock_post):
        response = Mock()
        response.status_code = 200
        response.json.return_value = {
            "message": {
                "content": "Revenue increased."
            }
        }
        mock_post.return_value = response

        result = generate_ai_response(
            prompt="Explain revenue",
            provider="ollama",
            model="llama3.2"
        )

        self.assertEqual(
            result["answer"],
            "Revenue increased."
        )
        self.assertEqual(result["provider"], "ollama")

    @patch("modules.ai_provider.requests.post")
    def test_openai_response(self, mock_post):
        response = Mock()
        response.status_code = 200
        response.json.return_value = {
            "choices": [
                {
                    "message": {
                        "content": "Sales increased."
                    }
                }
            ]
        }
        mock_post.return_value = response

        result = generate_ai_response(
            prompt="Explain sales",
            provider="openai",
            api_key="test-key",
            model="gpt-4o-mini"
        )

        self.assertEqual(
            result["answer"],
            "Sales increased."
        )
        self.assertEqual(result["provider"], "openai")

        headers = mock_post.call_args.kwargs["headers"]
        self.assertEqual(
            headers["Authorization"],
            "Bearer test-key"
        )

    @patch("modules.ai_provider.requests.post")
    def test_rate_limit_error(self, mock_post):
        response = Mock()
        response.status_code = 429
        response.text = "Rate limit"
        mock_post.return_value = response

        with self.assertRaises(AIProviderError):
            generate_ai_response(
                "Test",
                provider="ollama"
            )

    @patch("modules.ai_provider.requests.post")
    def test_verified_result_explanation(self, mock_post):
        response = Mock()
        response.status_code = 200
        response.json.return_value = {
            "message": {
                "content": "The total revenue is 5000."
            }
        }
        mock_post.return_value = response

        result = explain_verified_result(
            question="Explain total revenue",
            verified_result={
                "total_revenue": 5000
            },
            provider="ollama"
        )

        self.assertIn("5000", result["answer"])

    def test_large_verified_result_rejected(self):
        large_result = {
            "data": "x" * 21000
        }

        with self.assertRaises(ValueError):
            explain_verified_result(
                question="Explain this",
                verified_result=large_result
            )


if __name__ == "__main__":
    unittest.main()
