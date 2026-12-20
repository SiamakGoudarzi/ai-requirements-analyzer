import pytest
from pydantic import ValidationError

from backend.models.acceptance_criterion import AcceptanceCriterion


@pytest.fixture
def criterion_data():
    return {
        "id": "AC-001",
        "given": "An invoice is available.",
        "when": "The customer selects download.",
        "then": "The invoice is downloaded as a PDF file."
    }


def test_valid_acceptance_criterion(criterion_data):
    criterion = AcceptanceCriterion.model_validate(criterion_data)

    assert criterion.model_dump(mode="json") == criterion_data


@pytest.mark.parametrize(
    "field, value",
    [
        ("id", "AC-01"),
        ("given", "   "),
        ("when", ""),
        ("then", "   ")
    ]
)
def test_invalid_acceptance_criterion_field(
    criterion_data, field, value
):
    criterion_data[field] = value

    with pytest.raises(ValidationError) as error:
        AcceptanceCriterion.model_validate(criterion_data)

    assert error.value.errors()[0]["loc"] == (field,)


@pytest.mark.parametrize(
    "field",
    ["id", "given", "when", "then"]
)
def test_missing_acceptance_criterion_field(
    criterion_data, field
):
    criterion_data.pop(field)

    with pytest.raises(ValidationError):
        AcceptanceCriterion.model_validate(criterion_data)


def test_extra_field_is_rejected(criterion_data):
    criterion_data["unexpected_field"] = "Test"

    with pytest.raises(ValidationError):
        AcceptanceCriterion.model_validate(criterion_data)