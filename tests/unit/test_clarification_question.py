import pytest
from pydantic import ValidationError

from backend.models.clarification_question import ClarificationQuestion


@pytest.fixture
def question_data():
    return {
        "id": "CQ-001",
        "issue_id": "ISS-001",
        "question": "What is the maximum acceptable response time?"
    }


def test_valid_clarification_question(question_data):
    question = ClarificationQuestion.model_validate(question_data)

    assert question.model_dump(mode="json") == question_data


@pytest.mark.parametrize(
    "field, value",
    [
        ("id", "CQ-01"),
        ("issue_id", "I-001"),
        ("question", ""),
        ("question", "   ")
    ]
)
def test_invalid_clarification_question_field(
    question_data, field, value
):
    question_data[field] = value

    with pytest.raises(ValidationError) as error:
        ClarificationQuestion.model_validate(question_data)

    assert error.value.errors()[0]["loc"] == (field,)


@pytest.mark.parametrize(
    "field",
    ["id", "issue_id", "question"]
)
def test_missing_clarification_question_field(
    question_data, field
):
    question_data.pop(field)

    with pytest.raises(ValidationError):
        ClarificationQuestion.model_validate(question_data)


def test_extra_field_is_rejected(question_data):
    question_data["unexpected_field"] = "Test"

    with pytest.raises(ValidationError):
        ClarificationQuestion.model_validate(question_data)