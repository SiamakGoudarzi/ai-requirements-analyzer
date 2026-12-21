import json
from unittest.mock import Mock

import pytest

from backend.models.request import AnalysisRequest
from backend.models.response import AnalysisResponse, TokenUsage
from backend.services import analysis_service
from backend.services.prompt_builder import build_prompt

from backend.integrations.openai_client import (
    LLMAPIError,
    LLMTimeoutError,
    LLMOutputError
)

from backend.validators.output_validator import InvalidAIOutputError


SOURCE_TEXT = "Customers can download invoices."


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


@pytest.mark.parametrize(
    "usage",
    [
        TokenUsage(input_tokens=450, output_tokens=320),
        None
    ],
    ids=["with-token-usage", "without-token-usage"]
)
def test_successful_analysis(monkeypatch, analysis_data, usage):
    request = AnalysisRequest(text=SOURCE_TEXT)

    mock_client = Mock(
        return_value=(
            json.dumps(analysis_data),
            usage
        )
    )

    monkeypatch.setattr(
        analysis_service,
        "request_analysis",
        mock_client
    )

    response = analysis_service.analyze(request)

    assert isinstance(response, AnalysisResponse)
    assert response.analysis.model_dump(mode="json") == analysis_data
    assert response.usage == usage

    expected_instructions, expected_text = build_prompt(SOURCE_TEXT)

    mock_client.assert_called_once_with(
        expected_instructions,
        expected_text
    )


@pytest.mark.parametrize(
    "raw_output",
    [
        "Invalid JSON",
        "{}"
    ]
)
def test_invalid_ai_output(monkeypatch, raw_output):
    request = AnalysisRequest(text=SOURCE_TEXT)

    mock_client = Mock(
        return_value=(raw_output, None)
    )

    monkeypatch.setattr(
        analysis_service,
        "request_analysis",
        mock_client
    )

    with pytest.raises(InvalidAIOutputError):
        analysis_service.analyze(request)

    mock_client.assert_called_once()


def test_invented_source_quote(monkeypatch, analysis_data):
    request = AnalysisRequest(text=SOURCE_TEXT)

    analysis_data["requirements"][0]["source_quote"] = (
        "Customers can delete invoices."
    )

    mock_client = Mock(
        return_value=(
            json.dumps(analysis_data),
            None
        )
    )

    monkeypatch.setattr(
        analysis_service,
        "request_analysis",
        mock_client
    )

    with pytest.raises(InvalidAIOutputError):
        analysis_service.analyze(request)


@pytest.mark.parametrize(
    "error_type",
    [
        LLMAPIError,
        LLMTimeoutError,
        LLMOutputError
    ]
)
def test_ai_client_failure(monkeypatch, error_type):
    request = AnalysisRequest(text=SOURCE_TEXT)

    mock_client = Mock(
        side_effect=error_type("Simulated AI service error.")
    )

    monkeypatch.setattr(
        analysis_service,
        "request_analysis",
        mock_client
    )

    with pytest.raises(error_type):
        analysis_service.analyze(request)

    mock_client.assert_called_once()