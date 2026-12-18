import os

import requests


BACKEND_URL = os.getenv(
    "BACKEND_URL",
    "http://127.0.0.1:8000"
).rstrip("/")


class BackendAPIError(Exception):
    pass


def check_backend() -> bool:
    try:
        response = requests.get(
            f"{BACKEND_URL}/health",
            timeout=5
        )

        return (
            response.status_code == 200
            and response.json() == {"status": "ok"}
        )

    except requests.RequestException:
        return False


def analyze_requirements(text: str) -> dict:
    try:
        response = requests.post(
            f"{BACKEND_URL}/api/v1/analyze",
            json={"text": text},
            timeout=(5, 60),
            allow_redirects=False
        )

    except requests.Timeout:
        raise BackendAPIError(
            "The backend request timed out."
        ) from None

    except requests.RequestException:
        raise BackendAPIError(
            "Could not connect to the backend."
        ) from None

    try:
        data = response.json()

    except ValueError:
        raise BackendAPIError(
            "The backend returned an invalid response."
        ) from None

    if response.status_code != 200:
        messages = {
            "INVALID_INPUT": "Please enter valid requirements text.",
            "LLM_API_ERROR": "The AI service is currently unavailable.",
            "INVALID_AI_OUTPUT": "The AI returned an invalid result.",
            "LLM_TIMEOUT": "The AI analysis timed out.",
            "INTERNAL_ERROR": "An internal server error occurred."
        }

        code = data.get("code") if isinstance(data, dict) else None

        raise BackendAPIError(
            messages.get(code, "The analysis request failed.")
        )

    if not isinstance(data, dict) or "analysis" not in data:
        raise BackendAPIError(
            "The analysis result is missing."
        )

    return data