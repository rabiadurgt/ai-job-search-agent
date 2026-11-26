
from unittest.mock import MagicMock, patch

import pytest

from job_search_agent.core.exceptions import ApplicationError
from job_search_agent.services.ollama_service import OllamaService


def test_ollama_service_uses_default_model():
    service = OllamaService()

    assert service.model == "qwen2.5:7b-instruct"


def test_generate_response_success():
    service = OllamaService()

    mock_response = MagicMock()
    mock_response.response = "Test response"

    with patch.object(
        service.client,
        "generate",
        return_value=mock_response,
    ) as mock_generate:
        result = service.generate_response("Test prompt")

    assert result == "Test response"
    mock_generate.assert_called_once_with(
        model="qwen2.5:7b-instruct",
        prompt="Test prompt",
    )


def test_generate_response_with_empty_prompt():
    service = OllamaService()

    with pytest.raises(ApplicationError, match="Prompt cannot be empty"):
        service.generate_response("   ")


def test_generate_response_with_connection_error():
    service = OllamaService()

    with patch.object(
        service.client,
        "generate",
        side_effect=ConnectionError("Ollama is unavailable"),
    ):
        with pytest.raises(
            ApplicationError,
            match="Failed to generate response with Ollama",
        ):
            service.generate_response("Test prompt")


def test_generate_response_with_empty_model_response():
    service = OllamaService()

    mock_response = MagicMock()
    mock_response.response = "   "

    with patch.object(
        service.client,
        "generate",
        return_value=mock_response,
    ):
        with pytest.raises(
            ApplicationError,
            match="language model returned an empty response",
        ):
            service.generate_response("Test prompt")
