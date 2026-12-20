import pytest
from pydantic import ValidationError

from backend.models.analysis_result import AnalysisResult
from backend.models.response import AnalysisResponse, TokenUsage


@pytest.fixture
def response_data():
    return {
        "analysis": {
            "requirements": [],
            "user_stories": [],
            "issues": [],
            "clarification_questions": []
        },
        "usage": {
            "input_tokens": 450,
            "output_tokens": 320
        }
    }


def test_valid_analysis_response(response_data):
    response = AnalysisResponse.model_validate(response_data)

    assert isinstance(response.analysis, AnalysisResult)
    assert isinstance(response.usage, TokenUsage)

    assert response.model_dump(mode="json") == response_data


def test_response_without_token_usage(response_data):
    response_data["usage"] = None

    response = AnalysisResponse.model_validate(response_data)

    assert response.usage is None


@pytest.mark.parametrize(
    "field",
    ["analysis", "usage"]
)
def test_missing_response_field(response_data, field):
    response_data.pop(field)

    with pytest.raises(ValidationError):
        AnalysisResponse.model_validate(response_data)


def test_invalid_nested_analysis(response_data):
    response_data["analysis"] = {}

    with pytest.raises(ValidationError):
        AnalysisResponse.model_validate(response_data)


def test_extra_response_field_is_rejected(response_data):
    response_data["unexpected_field"] = "Test"

    with pytest.raises(ValidationError):
        AnalysisResponse.model_validate(response_data)


@pytest.mark.parametrize(
    "input_tokens, output_tokens",
    [
        (450, 320),
        (0, 0)
    ]
)
def test_valid_token_usage(input_tokens, output_tokens):
    usage = TokenUsage(
        input_tokens=input_tokens,
        output_tokens=output_tokens
    )

    assert usage.input_tokens == input_tokens
    assert usage.output_tokens == output_tokens


@pytest.mark.parametrize(
    "field, value",
    [
        ("input_tokens", -1),
        ("output_tokens", -1),
        ("input_tokens", True),
        ("output_tokens", False),
        ("input_tokens", "10"),
        ("output_tokens", "10"),
        ("input_tokens", 1.5),
        ("output_tokens", 1.5)
    ]
)
def test_invalid_token_usage(field, value):
    data = {
        "input_tokens": 450,
        "output_tokens": 320
    }

    data[field] = value

    with pytest.raises(ValidationError):
        TokenUsage.model_validate(data)


@pytest.mark.parametrize(
    "field",
    ["input_tokens", "output_tokens"]
)
def test_missing_token_usage_field(field):
    data = {
        "input_tokens": 450,
        "output_tokens": 320
    }

    data.pop(field)

    with pytest.raises(ValidationError):
        TokenUsage.model_validate(data)


def test_extra_token_usage_field_is_rejected():
    with pytest.raises(ValidationError):
        TokenUsage(
            input_tokens=450,
            output_tokens=320,
            unexpected_field="Test"
        )