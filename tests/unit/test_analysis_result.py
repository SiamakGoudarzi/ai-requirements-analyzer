import pytest
from pydantic import ValidationError

from backend.models.analysis_result import AnalysisResult
from backend.models.requirement import Requirement


@pytest.fixture
def analysis_data():
    return {
        "requirements": [],
        "user_stories": [],
        "issues": [],
        "clarification_questions": []
    }


def test_empty_analysis_result(analysis_data):
    result = AnalysisResult.model_validate(analysis_data)

    assert result.model_dump(mode="json") == analysis_data


def test_analysis_result_with_requirement(analysis_data):
    analysis_data["requirements"].append({
        "id": "REQ-001",
        "type": "functional",
        "statement": "Customers can download invoices.",
        "source_quote": "Customers can download invoices.",
        "origin": "explicit",
        "suggested_priority": "must_have"
    })

    result = AnalysisResult.model_validate(analysis_data)

    assert len(result.requirements) == 1

    assert isinstance(
        result.requirements[0],
        Requirement
    )

    assert result.model_dump(mode="json") == analysis_data


@pytest.mark.parametrize(
    "field",
    [
        "requirements",
        "user_stories",
        "issues",
        "clarification_questions"
    ]
)
def test_missing_analysis_field(analysis_data, field):
    analysis_data.pop(field)

    with pytest.raises(ValidationError):
        AnalysisResult.model_validate(analysis_data)


@pytest.mark.parametrize(
    "field",
    [
        "requirements",
        "user_stories",
        "issues",
        "clarification_questions"
    ]
)
def test_invalid_analysis_collection(analysis_data, field):
    analysis_data[field] = None

    with pytest.raises(ValidationError):
        AnalysisResult.model_validate(analysis_data)


def test_invalid_nested_requirement(analysis_data):
    analysis_data["requirements"].append({
        "id": "REQ-001"
    })

    with pytest.raises(ValidationError):
        AnalysisResult.model_validate(analysis_data)


def test_extra_field_is_rejected(analysis_data):
    analysis_data["unexpected_field"] = "Test"

    with pytest.raises(ValidationError):
        AnalysisResult.model_validate(analysis_data)