import pytest
from pydantic import ValidationError

from backend.models.request import AnalysisRequest


def test_valid_requirements_text():
    text = "Customers must be able to download invoices."

    request = AnalysisRequest(text=text)

    assert request.text == text


def test_maximum_text_length():
    text = "A" * 5000

    request = AnalysisRequest(text=text)

    assert len(request.text) == 5000


@pytest.mark.parametrize(
    "text",
    [
        "",
        "   ",
        "\n\t",
        "A" * 5001,
        12345,
        None
    ]
)
def test_invalid_requirements_text(text):
    with pytest.raises(ValidationError):
        AnalysisRequest(text=text)


def test_missing_text_field():
    with pytest.raises(ValidationError):
        AnalysisRequest()


def test_extra_field_is_rejected():
    with pytest.raises(ValidationError):
        AnalysisRequest(
            text="Valid requirement",
            extra_field="Unexpected field"
        )