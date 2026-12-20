import pytest
from pydantic import ValidationError

from backend.models.error import ErrorResponse


@pytest.fixture
def error_data():
    return {
        "code": "INVALID_INPUT",
        "message": "Requirements text must not be blank."
    }


@pytest.mark.parametrize(
    "code",
    [
        "INVALID_INPUT",
        "LLM_API_ERROR",
        "INVALID_AI_OUTPUT",
        "LLM_TIMEOUT",
        "INTERNAL_ERROR"
    ]
)
def test_valid_error_response(error_data, code):
    error_data["code"] = code

    response = ErrorResponse.model_validate(error_data)

    assert response.model_dump(mode="json") == error_data


def test_invalid_error_code(error_data):
    error_data["code"] = "UNKNOWN_ERROR"

    with pytest.raises(ValidationError):
        ErrorResponse.model_validate(error_data)


@pytest.mark.parametrize(
    "message",
    ["", "   "]
)
def test_invalid_error_message(error_data, message):
    error_data["message"] = message

    with pytest.raises(ValidationError):
        ErrorResponse.model_validate(error_data)


@pytest.mark.parametrize(
    "field",
    ["code", "message"]
)
def test_missing_error_field(error_data, field):
    error_data.pop(field)

    with pytest.raises(ValidationError):
        ErrorResponse.model_validate(error_data)


def test_extra_error_field_is_rejected(error_data):
    error_data["unexpected_field"] = "Test"

    with pytest.raises(ValidationError):
        ErrorResponse.model_validate(error_data)