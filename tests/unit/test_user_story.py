import pytest
from pydantic import ValidationError

from backend.models.acceptance_criterion import AcceptanceCriterion
from backend.models.user_story import UserStory


@pytest.fixture
def story_data():
    return {
        "id": "US-001",
        "requirement_ids": ["REQ-001"],
        "role": "Customer",
        "goal": "Download invoices",
        "benefit": "Keep a copy of my invoices",
        "acceptance_criteria": [
            {
                "id": "AC-001",
                "given": "An invoice is available.",
                "when": "The customer selects download.",
                "then": "The invoice is downloaded as a PDF file."
            }
        ]
    }


def test_valid_user_story(story_data):
    story = UserStory.model_validate(story_data)

    assert story.model_dump(mode="json") == story_data

    assert isinstance(
        story.acceptance_criteria[0],
        AcceptanceCriterion
    )


def test_user_story_without_acceptance_criteria(story_data):
    story_data["acceptance_criteria"] = []

    story = UserStory.model_validate(story_data)

    assert story.acceptance_criteria == []


@pytest.mark.parametrize(
    "field, value",
    [
        ("id", "US-01"),
        ("requirement_ids", []),
        ("requirement_ids", ["REQ-001", "REQ-001"]),
        ("requirement_ids", ["R-001"]),
        ("role", "   "),
        ("goal", ""),
        ("benefit", "   ")
    ]
)
def test_invalid_user_story_field(story_data, field, value):
    story_data[field] = value

    with pytest.raises(ValidationError):
        UserStory.model_validate(story_data)


def test_invalid_nested_acceptance_criterion(story_data):
    story_data["acceptance_criteria"][0]["given"] = ""

    with pytest.raises(ValidationError) as error:
        UserStory.model_validate(story_data)

    assert error.value.errors()[0]["loc"] == (
        "acceptance_criteria",
        0,
        "given"
    )


def test_missing_acceptance_criteria_field(story_data):
    story_data.pop("acceptance_criteria")

    with pytest.raises(ValidationError):
        UserStory.model_validate(story_data)


def test_extra_field_is_rejected(story_data):
    story_data["unexpected_field"] = "Test"

    with pytest.raises(ValidationError):
        UserStory.model_validate(story_data)