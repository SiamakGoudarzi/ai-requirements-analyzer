from types import SimpleNamespace
from unittest.mock import MagicMock, Mock

import pytest

from openai import APITimeoutError, APIConnectionError

from backend.integrations import openai_client

from backend.integrations.openai_client import (
    LLMAPIError,
    LLMTimeoutError,
    LLMOutputError
)

from backend.models.analysis_result import AnalysisResult
from backend.models.response import TokenUsage


INSTRUCTIONS = "Analyze the submitted requirements."
SOURCE_TEXT = "Customers can download invoices."

RAW_OUTPUT = (
    '{"requirements": [], '
    '"user_stories": [], '
    '"issues": [], '
    '"clarification_questions": []}'
)


@pytest.fixture
def mock_openai(monkeypatch):
    settings = SimpleNamespace(
        api_key="unit-test-key",
        model="test-model",
        timeout_seconds=25,
        max_output_tokens=6000
    )

    monkeypatch.setattr(
        openai_client,
        "get_settings",
        Mock(return_value=settings)
    )

    client = MagicMock()

    factory = MagicMock()
    factory.return_value.__enter__.return_value = client

    monkeypatch.setattr(
        openai_client,
        "OpenAI",
        factory
    )

    return factory, client


def test_successful_response(mock_openai):
    factory, client = mock_openai

    client.responses.create.return_value = SimpleNamespace(
        status="completed",
        output_text=RAW_OUTPUT,
        usage=SimpleNamespace(
            input_tokens=450,
            output_tokens=320
        )
    )

    raw_output, usage = openai_client.request_analysis(
        INSTRUCTIONS,
        SOURCE_TEXT
    )

    assert raw_output == RAW_OUTPUT

    assert isinstance(usage, TokenUsage)
    assert usage.input_tokens == 450
    assert usage.output_tokens == 320

    client.responses.create.assert_called_once()


def test_response_without_usage(mock_openai):
    factory, client = mock_openai

    client.responses.create.return_value = SimpleNamespace(
        status="completed",
        output_text=RAW_OUTPUT,
        usage=None
    )

    raw_output, usage = openai_client.request_analysis(
        INSTRUCTIONS,
        SOURCE_TEXT
    )

    assert raw_output == RAW_OUTPUT
    assert usage is None


def test_client_and_request_configuration(mock_openai):
    factory, client = mock_openai

    client.responses.create.return_value = SimpleNamespace(
        status="completed",
        output_text=RAW_OUTPUT,
        usage=None
    )

    openai_client.request_analysis(
        INSTRUCTIONS,
        SOURCE_TEXT
    )

    factory.assert_called_once_with(
        api_key="unit-test-key",
        timeout=25,
        max_retries=0
    )

    client.responses.create.assert_called_once()

    arguments = client.responses.create.call_args.kwargs

    assert arguments["model"] == "test-model"
    assert arguments["instructions"] == INSTRUCTIONS
    assert arguments["input"] == SOURCE_TEXT
    assert arguments["max_output_tokens"] == 6000
    assert arguments["store"] is False
    assert arguments["reasoning"]["effort"] == "low"

    output_format = arguments["text"]["format"]

    assert output_format["type"] == "json_schema"
    assert output_format["name"] == "analysis_result"
    assert output_format["strict"] is True

    assert (
        output_format["schema"]
        == AnalysisResult.model_json_schema()
    )

    factory.return_value.__exit__.assert_called_once()


@pytest.mark.parametrize(
    "status, expected_error",
    [
        ("failed", LLMAPIError),
        ("incomplete", LLMOutputError),
        ("in_progress", LLMOutputError)
    ]
)
def test_unsuccessful_response(
    mock_openai, status, expected_error
):
    factory, client = mock_openai

    client.responses.create.return_value = SimpleNamespace(
        status=status,
        output_text=RAW_OUTPUT,
        usage=None
    )

    with pytest.raises(expected_error):
        openai_client.request_analysis(
            INSTRUCTIONS,
            SOURCE_TEXT
        )


@pytest.mark.parametrize(
    "output_text",
    ["", "   "]
)
def test_empty_output(mock_openai, output_text):
    factory, client = mock_openai

    client.responses.create.return_value = SimpleNamespace(
        status="completed",
        output_text=output_text,
        usage=None
    )

    with pytest.raises(LLMOutputError):
        openai_client.request_analysis(
            INSTRUCTIONS,
            SOURCE_TEXT
        )


def test_api_timeout(mock_openai):
    factory, client = mock_openai

    client.responses.create.side_effect = APITimeoutError(
        request=Mock(headers={})
    )

    with pytest.raises(LLMTimeoutError):
        openai_client.request_analysis(
            INSTRUCTIONS,
            SOURCE_TEXT
        )


def test_api_connection_error(mock_openai):
    factory, client = mock_openai

    client.responses.create.side_effect = APIConnectionError(
        request=Mock(headers={})
    )

    with pytest.raises(LLMAPIError):
        openai_client.request_analysis(
            INSTRUCTIONS,
            SOURCE_TEXT
        )