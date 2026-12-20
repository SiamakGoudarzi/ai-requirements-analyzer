import pytest
from pydantic import ValidationError

from backend.models.analysis_issue import AnalysisIssue


@pytest.fixture
def issue_data():
    return {
        "id": "ISS-001",
        "type": "ambiguity",
        "requirement_ids": ["REQ-001"],
        "description": "The term fast is not measurable."
    }


def test_valid_analysis_issue(issue_data):
    issue = AnalysisIssue.model_validate(issue_data)

    assert issue.model_dump(mode="json") == issue_data


def test_issue_without_requirement_reference(issue_data):
    issue_data["requirement_ids"] = []

    issue = AnalysisIssue.model_validate(issue_data)

    assert issue.requirement_ids == []


@pytest.mark.parametrize(
    "field, value",
    [
        ("id", "ISS-01"),
        ("type", "technical_error"),
        ("requirement_ids", ["REQ-001", "REQ-001"]),
        ("requirement_ids", ["R-001"]),
        ("description", "   ")
    ]
)
def test_invalid_analysis_issue_field(
    issue_data, field, value
):
    issue_data[field] = value

    with pytest.raises(ValidationError):
        AnalysisIssue.model_validate(issue_data)


@pytest.mark.parametrize(
    "field",
    [
        "id",
        "type",
        "requirement_ids",
        "description"
    ]
)
def test_missing_analysis_issue_field(issue_data, field):
    issue_data.pop(field)

    with pytest.raises(ValidationError):
        AnalysisIssue.model_validate(issue_data)


def test_extra_field_is_rejected(issue_data):
    issue_data["unexpected_field"] = "Test"

    with pytest.raises(ValidationError):
        AnalysisIssue.model_validate(issue_data)