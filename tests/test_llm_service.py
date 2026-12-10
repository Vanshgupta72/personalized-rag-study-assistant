"""Tests for Ollama streaming response handling."""
from unittest.mock import MagicMock, patch

import pytest

from backend.app.services import llm_service


def _stream_response(lines):
    response = MagicMock()
    response.iter_lines.return_value = iter(lines)
    response.raise_for_status.return_value = None
    return response


def test_generate_answer_collects_streamed_content():
    response = _stream_response([
        '{"message":{"content":"Hello "},"done":false}',
        '{"message":{"content":"student"},"done":true}',
    ])
    with patch.object(llm_service.httpx, "stream") as stream:
        stream.return_value.__enter__.return_value = response
        assert llm_service.generate_answer("question", "context") == "Hello student"

    stream.assert_called_once()


def test_generate_answer_rejects_incomplete_stream():
    response = _stream_response([
        '{"message":{"content":"partial answer"},"done":false}',
    ])
    with patch.object(llm_service.httpx, "stream") as stream:
        stream.return_value.__enter__.return_value = response
        with pytest.raises(RuntimeError, match="ended before completion"):
            llm_service.generate_answer("question", "context")


def test_generate_answer_rejects_malformed_stream_json():
    response = _stream_response(["{not-json"])
    with patch.object(llm_service.httpx, "stream") as stream:
        stream.return_value.__enter__.return_value = response
        with pytest.raises(RuntimeError, match="parse Ollama"):
            llm_service.generate_answer("question", "context")


def test_generate_answer_rejects_empty_completed_response():
    response = _stream_response(['{"message":{"content":""},"done":true}'])
    with patch.object(llm_service.httpx, "stream") as stream:
        stream.return_value.__enter__.return_value = response
        with pytest.raises(RuntimeError, match="empty answer"):
            llm_service.generate_answer("question", "context")
