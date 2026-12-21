from unittest.mock import Mock

import pytest
import requests

from frontend import api_client
from frontend.api_client import BackendAPIError


SOURCE_TEXT = "Customers can download invoices."


@pytest.fixture
def mock_get(monkeypatch):
    mocked_get = Mock()

    monkeypatch.setattr(
        api_client.requests,
        "get",
        mocked_get
    )

    return mocked_get


@pytest.fixture
def mock_post(monkeypatch):
    mocked_post = Mock()

    monkeypatch.setattr(
        api_client.requests,
        "post",
        mocked_post
    )

    return mocked_post


@pytest.fixture
def analysis_response():
    return {
        "analysis": {
            "requirements": [],
            "user_stories": [],
            "issues": [],
            "clarification_questions": []
        },
        "usage": None
    }


def make_response(status_code, data):
    response = Mock()
    response.status_code = status_code
    response.json.return_value = data

    return response


def test_backend_available(mock_get):
    mock_get.return_value = make_response(
        200,
        {"status": "ok"}
    )

    assert api_client.check_backend() is True

    mock_get.assert_called_once_with(
        f"{api_client.BACKEND_URL}/health",
        timeout=5
    )


@pytest.mark.parametrize(
    "status_code, data",
    [
        (500, {"status": "ok"}),
        (200, {"status": "error"}),
        (200, {})
    ]
)
def test_backend_unavailable(mock_get, status_code, data):
    mock_get.return_value = make_response(
        status_code,
        data
    )

    assert api_client.check_backend() is False


@pytest.mark.parametrize(
    "error_type",
    [
        requests.Timeout,
        requests.ConnectionError
    ]
)
def test_backend_connection_failure(mock_get, error_type):
    mock_get.side_effect = error_type("Connection failed")

    assert api_client.check_backend() is False


def test_invalid_health_response(mock_get):
    response = Mock()
    response.status_code = 200

    response.json.side_effect = (
        requests.exceptions.JSONDecodeError(
            "Invalid JSON",
            "",
            0
        )
    )

    mock_get.return_value = response

    assert api_client.check_backend() is False


def test_successful_analysis(mock_post, analysis_response):
    mock_post.return_value = make_response(
        200,
        analysis_response
    )

    result = api_client.analyze_requirements(SOURCE_TEXT)

    assert result == analysis_response

    mock_post.assert_called_once_with(
        f"{api_client.BACKEND_URL}/api/v1/analyze",
        json={"text": SOURCE_TEXT},
        timeout=(5, 60),
        allow_redirects=False
    )


@pytest.mark.parametrize(
    "status_code, error_code, expected_message",
    [
        (
            422,
            "INVALID_INPUT",
            "Please enter valid requirements text."
        ),
        (
            502,
            "LLM_API_ERROR",
            "The AI service is currently unavailable."
        ),
        (
            502,
            "INVALID_AI_OUTPUT",
            "The AI returned an invalid result."
        ),
        (
            504,
            "LLM_TIMEOUT",
            "The AI analysis timed out."
        ),
        (
            500,
            "INTERNAL_ERROR",
            "An internal server error occurred."
        )
    ]
)
def test_backend_error_messages(
    mock_post,
    status_code,
    error_code,
    expected_message
):
    mock_post.return_value = make_response(
        status_code,
        {
            "code": error_code,
            "message": "Backend error details."
        }
    )

    with pytest.raises(BackendAPIError) as error:
        api_client.analyze_requirements(SOURCE_TEXT)

    assert str(error.value) == expected_message


@pytest.mark.parametrize(
    "data",
    [
        {"code": "UNKNOWN_ERROR"},
        {},
        []
    ]
)
def test_unknown_backend_error(mock_post, data):
    mock_post.return_value = make_response(500, data)

    with pytest.raises(BackendAPIError) as error:
        api_client.analyze_requirements(SOURCE_TEXT)

    assert str(error.value) == "The analysis request failed."


def test_analysis_timeout(mock_post):
    mock_post.side_effect = requests.Timeout(
        "Request timed out"
    )

    with pytest.raises(BackendAPIError) as error:
        api_client.analyze_requirements(SOURCE_TEXT)

    assert str(error.value) == (
        "The backend request timed out."
    )


def test_analysis_connection_error(mock_post):
    mock_post.side_effect = requests.ConnectionError(
        "Connection failed"
    )

    with pytest.raises(BackendAPIError) as error:
        api_client.analyze_requirements(SOURCE_TEXT)

    assert str(error.value) == (
        "Could not connect to the backend."
    )


def test_invalid_json_response(mock_post):
    response = Mock()
    response.status_code = 200
    response.json.side_effect = ValueError("Invalid JSON")

    mock_post.return_value = response

    with pytest.raises(BackendAPIError) as error:
        api_client.analyze_requirements(SOURCE_TEXT)

    assert str(error.value) == (
        "The backend returned an invalid response."
    )


@pytest.mark.parametrize(
    "data",
    [
        {},
        [],
        {"usage": None}
    ]
)
def test_missing_analysis_result(mock_post, data):
    mock_post.return_value = make_response(200, data)

    with pytest.raises(BackendAPIError) as error:
        api_client.analyze_requirements(SOURCE_TEXT)

    assert str(error.value) == (
        "The analysis result is missing."
    )