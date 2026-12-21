import json
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.models.response import TokenUsage
from backend.services import analysis_service

from backend.integrations.openai_client import (
    LLMAPIError,
    LLMTimeoutError,
    LLMOutputError
)


SOURCE_TEXT = "Customers can download invoices."
ANALYZE_URL = "/api/v1/analyze"


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def mock_ai(monkeypatch):
    mock_client = Mock(
        side_effect=AssertionError(
            "Unexpected AI client call."
        )
    )

    monkeypatch.setattr(
        analysis_service,
        "request_analysis",
        mock_client
    )

    return mock_client


@pytest.fixture
def analysis_data():
    return {
        "requirements": [
            {
                "id": "REQ-001",
                "type": "functional",
                "statement": SOURCE_TEXT,
                "source_quote": SOURCE_TEXT,
                "origin": "explicit",
                "suggested_priority": "must_have"
            }
        ],
        "user_stories": [],
        "issues": [],
        "clarification_questions": []
    }


def test_health_endpoint(client, mock_ai):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

    mock_ai.assert_not_called()


@pytest.mark.parametrize(
    "usage",
    [
        TokenUsage(input_tokens=450, output_tokens=320),
        None
    ],
    ids=["with-usage", "without-usage"]
)
def test_successful_analysis(
    client, mock_ai, analysis_data, usage
):
    mock_ai.side_effect = None

    mock_ai.return_value = (
        json.dumps(analysis_data),
        usage
    )

    response = client.post(
        ANALYZE_URL,
        json={"text": SOURCE_TEXT}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["analysis"] == analysis_data

    expected_usage = (
        usage.model_dump(mode="json")
        if usage is not None
        else None
    )

    assert data["usage"] == expected_usage

    mock_ai.assert_called_once()


@pytest.mark.parametrize(
    "payload",
    [
        {"text": ""},
        {"text": "   "},
        {"text": "A" * 5001},
        {"text": 12345},
        {"text": None},
        {},
        {
            "text": SOURCE_TEXT,
            "unexpected_field": "Test"
        }
    ]
)
def test_invalid_analysis_request(
    client, mock_ai, payload
):
    response = client.post(
        ANALYZE_URL,
        json=payload
    )

    assert response.status_code == 422
    assert response.json()["code"] == "INVALID_INPUT"

    mock_ai.assert_not_called()


def test_malformed_json(client, mock_ai):
    response = client.post(
        ANALYZE_URL,
        content="{",
        headers={
            "Content-Type": "application/json"
        }
    )

    assert response.status_code == 422
    assert response.json()["code"] == "INVALID_INPUT"

    mock_ai.assert_not_called()


@pytest.mark.parametrize(
    "error_type, expected_status, expected_code",
    [
        (LLMAPIError, 502, "LLM_API_ERROR"),
        (LLMTimeoutError, 504, "LLM_TIMEOUT"),
        (LLMOutputError, 502, "INVALID_AI_OUTPUT")
    ]
)
def test_ai_service_errors(
    client,
    mock_ai,
    error_type,
    expected_status,
    expected_code
):
    mock_ai.side_effect = error_type(
        "Simulated AI service error."
    )

    response = client.post(
        ANALYZE_URL,
        json={"text": SOURCE_TEXT}
    )

    assert response.status_code == expected_status

    data = response.json()

    assert data["code"] == expected_code
    assert isinstance(data["message"], str)
    assert data["message"].strip()

    mock_ai.assert_called_once()


@pytest.mark.parametrize(
    "raw_output",
    [
        "Invalid JSON",
        "{}"
    ]
)
def test_invalid_ai_response(
    client, mock_ai, raw_output
):
    mock_ai.side_effect = None
    mock_ai.return_value = (raw_output, None)

    response = client.post(
        ANALYZE_URL,
        json={"text": SOURCE_TEXT}
    )

    assert response.status_code == 502
    assert response.json()["code"] == "INVALID_AI_OUTPUT"

    mock_ai.assert_called_once()


def test_unexpected_internal_error(client, mock_ai):
    internal_message = "Private internal diagnostic details."

    mock_ai.side_effect = RuntimeError(
        internal_message
    )

    response = client.post(
        ANALYZE_URL,
        json={"text": SOURCE_TEXT}
    )

    assert response.status_code == 500
    assert response.json()["code"] == "INTERNAL_ERROR"

    assert internal_message not in response.text

    mock_ai.assert_called_once()