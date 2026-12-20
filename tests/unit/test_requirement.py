import pytest
from pydantic import ValidationError

from backend.models.requirement import Requirement


@pytest.fixture
def requirement_data():
    return {
        "id": "REQ-001",
        "type": "functional",
        "statement": "Customers can download invoices.",
        "source_quote": "Customers can download invoices.",
        "origin": "explicit",
        "suggested_priority": "must_have"
    }


def test_valid_requirement(requirement_data):
    requirement = Requirement.model_validate(requirement_data)

    assert requirement.model_dump(mode="json") == requirement_data


def test_inferred_requirement(requirement_data):
    requirement_data["origin"] = "inferred"
    requirement_data["source_quote"] = None
    requirement_data["suggested_priority"] = None

    requirement = Requirement.model_validate(requirement_data)

    assert requirement.origin == "inferred"
    assert requirement.source_quote is None
    assert requirement.suggested_priority is None


@pytest.mark.parametrize(
    "field, value",
    [
        ("id", "R-001"),
        ("id", "REQ-01"),
        ("type", "technical"),
        ("origin", "unknown"),
        ("suggested_priority", "urgent"),
        ("statement", ""),
        ("statement", "   "),
        ("source_quote", ""),
        ("source_quote", "   ")
    ]
)
def test_invalid_requirement_field(requirement_data, field, value):
    requirement_data[field] = value

    with pytest.raises(ValidationError) as error:
        Requirement.model_validate(requirement_data)

    assert error.value.errors()[0]["loc"] == (field,)


@pytest.mark.parametrize(
    "field",
    [
        "id",
        "type",
        "statement",
        "source_quote",
        "origin",
        "suggested_priority"
    ]
)
def test_missing_required_field(requirement_data, field):
    requirement_data.pop(field)

    with pytest.raises(ValidationError):
        Requirement.model_validate(requirement_data)


def test_extra_field_is_rejected(requirement_data):
    requirement_data["unexpected_field"] = "Test"

    with pytest.raises(ValidationError):
        Requirement.model_validate(requirement_data)