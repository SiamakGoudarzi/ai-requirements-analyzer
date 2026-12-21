import json
from copy import deepcopy

import pytest

from backend.models.analysis_result import AnalysisResult
from backend.validators.output_validator import (
    validate_output,
    InvalidAIOutputError
)


SOURCE_TEXT = (
    "Customers can download invoices. "
    "The company wants to reduce support requests."
)


@pytest.fixture
def analysis_data():
    return {
        "requirements": [
            {
                "id": "REQ-001",
                "type": "functional",
                "statement": "Customers can download invoices.",
                "source_quote": "Customers can download invoices.",
                "origin": "explicit",
                "suggested_priority": "must_have"
            }
        ],
        "user_stories": [
            {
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
                        "then": "The invoice is downloaded."
                    }
                ]
            }
        ],
        "issues": [
            {
                "id": "ISS-001",
                "type": "missing_information",
                "requirement_ids": ["REQ-001"],
                "description": "The file format is not specified."
            }
        ],
        "clarification_questions": [
            {
                "id": "CQ-001",
                "issue_id": "ISS-001",
                "question": "Which file formats should be supported?"
            }
        ]
    }


def test_valid_analysis_output(analysis_data):
    raw_output = json.dumps(analysis_data)

    result = validate_output(raw_output, SOURCE_TEXT)

    assert isinstance(result, AnalysisResult)
    assert result.model_dump(mode="json") == analysis_data


def test_empty_analysis_output():
    data = {
        "requirements": [],
        "user_stories": [],
        "issues": [],
        "clarification_questions": []
    }

    result = validate_output(json.dumps(data), SOURCE_TEXT)

    assert result.model_dump(mode="json") == data


def test_inferred_requirement_without_source_quote(analysis_data):
    requirement = analysis_data["requirements"][0]

    requirement["origin"] = "inferred"
    requirement["source_quote"] = None

    result = validate_output(
        json.dumps(analysis_data),
        SOURCE_TEXT
    )

    assert result.requirements[0].source_quote is None


@pytest.mark.parametrize(
    "raw_output",
    [
        "",
        "This is not JSON",
        "{}",
        "[]"
    ]
)
def test_invalid_json_or_schema(raw_output):
    with pytest.raises(InvalidAIOutputError):
        validate_output(raw_output, SOURCE_TEXT)


@pytest.mark.parametrize(
    "collection",
    [
        "requirements",
        "user_stories",
        "issues",
        "clarification_questions"
    ]
)
def test_duplicate_ids(analysis_data, collection):
    duplicate = deepcopy(analysis_data[collection][0])

    analysis_data[collection].append(duplicate)

    with pytest.raises(InvalidAIOutputError):
        validate_output(
            json.dumps(analysis_data),
            SOURCE_TEXT
        )


def test_duplicate_acceptance_criterion_ids(analysis_data):
    criteria = analysis_data["user_stories"][0][
        "acceptance_criteria"
    ]

    criteria.append(deepcopy(criteria[0]))

    with pytest.raises(InvalidAIOutputError):
        validate_output(
            json.dumps(analysis_data),
            SOURCE_TEXT
        )


def test_duplicate_criterion_ids_across_stories(analysis_data):
    second_story = deepcopy(
        analysis_data["user_stories"][0]
    )

    second_story["id"] = "US-002"

    analysis_data["user_stories"].append(second_story)

    with pytest.raises(InvalidAIOutputError):
        validate_output(
            json.dumps(analysis_data),
            SOURCE_TEXT
        )


@pytest.mark.parametrize(
    "collection, field, value",
    [
        ("user_stories", "requirement_ids", ["REQ-999"]),
        ("issues", "requirement_ids", ["REQ-999"]),
        ("clarification_questions", "issue_id", "ISS-999")
    ]
)
def test_invalid_references(
    analysis_data, collection, field, value
):
    analysis_data[collection][0][field] = value

    with pytest.raises(InvalidAIOutputError):
        validate_output(
            json.dumps(analysis_data),
            SOURCE_TEXT
        )


@pytest.mark.parametrize(
    "origin, source_quote",
    [
        ("explicit", None),
        ("explicit", "Customers can delete invoices."),
        ("inferred", "Invented source text.")
    ]
)
def test_invalid_source_quote(
    analysis_data, origin, source_quote
):
    requirement = analysis_data["requirements"][0]

    requirement["origin"] = origin
    requirement["source_quote"] = source_quote

    with pytest.raises(InvalidAIOutputError):
        validate_output(
            json.dumps(analysis_data),
            SOURCE_TEXT
        )