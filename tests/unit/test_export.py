import json
from io import BytesIO

import pytest
from openpyxl import load_workbook

from frontend.export import build_export_data, export_json
from frontend.excel_export import export_excel
from frontend.markdown_export import export_markdown, format_cell


@pytest.fixture
def saved_result():
    return {
        "review_id": "test-analysis-001",
        "source_text": (
            "Customers can download invoices. "
            "The system should display invoices quickly."
        ),
        "response": {
            "analysis": {
                "requirements": [
                    {
                        "id": "REQ-001",
                        "type": "functional",
                        "statement": "Customers can download invoices.",
                        "source_quote": "Customers can download invoices.",
                        "origin": "explicit",
                        "suggested_priority": "must_have"
                    },
                    {
                        "id": "REQ-002",
                        "type": "non_functional",
                        "statement": "The system should display invoices quickly.",
                        "source_quote": "The system should display invoices quickly.",
                        "origin": "explicit",
                        "suggested_priority": None
                    }
                ],
                "user_stories": [],
                "issues": [],
                "clarification_questions": []
            },
            "usage": {
                "input_tokens": 450,
                "output_tokens": 320
            }
        },
        "review": {
            "status": "approved",
            "approved_at": "2026-12-20T13:30:00+00:00",
            "requirement_edits": {
                "REQ-001": {
                    "reviewed_statement": (
                        "Authenticated customers can download "
                        "their own invoices."
                    ),
                    "reviewed_priority": "should_have"
                }
            }
        }
    }


def test_build_export_data(saved_result):
    data = build_export_data(saved_result)

    assert data["schema_version"] == "1.0"
    assert data["analysis_id"] == "test-analysis-001"
    assert data["review"]["status"] == "approved"

    reviewed = data["reviewed_requirements"]

    assert len(reviewed) == 2

    assert reviewed[0]["id"] == "REQ-001"
    assert reviewed[0]["modified"] is True
    assert reviewed[0]["reviewed_priority"] == "should_have"

    assert reviewed[1]["id"] == "REQ-002"
    assert reviewed[1]["modified"] is False
    assert reviewed[1]["reviewed_priority"] is None

    assert reviewed[1]["reviewed_statement"] == (
        "The system should display invoices quickly."
    )


def test_original_analysis_is_unchanged(saved_result):
    data = build_export_data(saved_result)

    original = saved_result["response"]["analysis"]

    assert data["original_analysis"] == original

    data["original_analysis"]["requirements"][0]["statement"] = (
        "Changed test value."
    )

    assert original["requirements"][0]["statement"] == (
        "Customers can download invoices."
    )


@pytest.mark.parametrize(
    "status, approved_at",
    [
        ("draft", None),
        ("approved", None)
    ]
)
def test_export_requires_approval(
    saved_result, status, approved_at
):
    saved_result["review"]["status"] = status
    saved_result["review"]["approved_at"] = approved_at

    with pytest.raises(ValueError):
        build_export_data(saved_result)


def test_json_export(saved_result):
    data = build_export_data(saved_result)

    raw_json = export_json(data)
    restored = json.loads(raw_json)

    assert restored == data


def test_json_preserves_unicode(saved_result):
    saved_result["source_text"] = (
        "Kunden müssen ihre Rechnungen herunterladen können."
    )

    data = build_export_data(saved_result)

    raw_json = export_json(data)

    assert "müssen" in raw_json
    assert json.loads(raw_json) == data


def test_excel_workbook(saved_result):
    data = build_export_data(saved_result)
    excel_data = export_excel(data)

    assert isinstance(excel_data, bytes)

    workbook = load_workbook(BytesIO(excel_data))

    assert workbook.sheetnames == [
        "Overview",
        "Requirements",
        "User Stories",
        "Acceptance Criteria",
        "Issues",
        "Clarification Questions"
    ]

    sheet = workbook["Requirements"]

    assert sheet["A2"].value == "REQ-001"

    assert sheet["C2"].value == (
        "Customers can download invoices."
    )

    assert sheet["D2"].value == (
        "Authenticated customers can download "
        "their own invoices."
    )

    assert sheet["F2"].value == "must_have"
    assert sheet["G2"].value == "should_have"
    assert sheet["I2"].value is True

    assert sheet["A3"].value == "REQ-002"
    assert sheet["I3"].value is False

    for worksheet in workbook.worksheets:
        assert worksheet.freeze_panes == "A2"
        assert worksheet.auto_filter.ref is not None
        assert worksheet["A1"].font.bold is True


@pytest.mark.parametrize(
    "statement",
    [
        "=1+1",
        "+1+1",
        "-1+1",
        "@SUM(1,2)"
    ]
)
def test_excel_formula_injection(saved_result, statement):
    saved_result["review"]["requirement_edits"]["REQ-001"][
        "reviewed_statement"
    ] = statement

    data = build_export_data(saved_result)

    workbook = load_workbook(
        BytesIO(export_excel(data))
    )

    cell = workbook["Requirements"]["D2"]

    assert cell.value == statement
    assert cell.data_type == "s"


@pytest.mark.parametrize(
    "statement",
    [
        "Invalid character: \x00",
        "A" * 32768
    ]
)
def test_invalid_excel_content(saved_result, statement):
    saved_result["review"]["requirement_edits"]["REQ-001"][
        "reviewed_statement"
    ] = statement

    data = build_export_data(saved_result)

    with pytest.raises(ValueError):
        export_excel(data)


def test_markdown_export(saved_result):
    data = build_export_data(saved_result)

    markdown = export_markdown(data)

    expected_headings = [
        "# Requirements Analysis",
        "## Overview",
        "## Source text",
        "## Requirements",
        "## User Stories",
        "## Acceptance Criteria",
        "## Issues",
        "## Clarification Questions",
        "## Token Usage"
    ]

    for heading in expected_headings:
        assert heading in markdown

    assert "### REQ-001" in markdown
    assert "### REQ-002" in markdown
    assert "Original requirement" in markdown
    assert "Reviewed requirement" in markdown
    assert "Authenticated customers" in markdown
    assert "approved" in markdown


def test_markdown_special_characters():
    value = "A | B\n<b>Example</b>"

    result = format_cell(value)

    assert r"\|" in result
    assert "<br>" in result
    assert "&lt;b&gt;" in result

    assert "<b>" not in result


def test_export_without_token_usage(saved_result):
    saved_result["response"]["usage"] = None

    data = build_export_data(saved_result)

    assert data["token_usage"] is None

    assert json.loads(export_json(data))["token_usage"] is None
    assert isinstance(export_excel(data), bytes)
    assert "Not specified" in export_markdown(data)

@pytest.fixture
def complete_export_data(saved_result):
    analysis = saved_result["response"]["analysis"]

    analysis["user_stories"] = [
        {
            "id": "US-001",
            "requirement_ids": ["REQ-001"],
            "role": "customer",
            "goal": "download invoices",
            "benefit": "keep financial records",
            "acceptance_criteria": [
                {
                    "id": "AC-001",
                    "given": "An invoice is available",
                    "when": "The customer selects download",
                    "then": "The invoice is downloaded"
                }
            ]
        },
        {
            "id": "US-002",
            "requirement_ids": ["REQ-002"],
            "role": "customer",
            "goal": "view invoices quickly",
            "benefit": "save time",
            "acceptance_criteria": []
        }
    ]

    analysis["issues"] = [
        {
            "id": "ISS-001",
            "type": "ambiguity",
            "requirement_ids": ["REQ-002"],
            "description": "Invoice display time is undefined"
        }
    ]

    analysis["clarification_questions"] = [
        {
            "id": "CQ-001",
            "issue_id": "ISS-001",
            "question": "What is the required invoice display time?"
        }
    ]

    return build_export_data(saved_result)


def test_excel_complete_analysis(complete_export_data):
    workbook = load_workbook(
        BytesIO(export_excel(complete_export_data))
    )

    overview = dict(
        workbook["Overview"].iter_rows(
            min_row=2,
            values_only=True
        )
    )

    assert overview["Requirements"] == 2
    assert overview["User stories"] == 2
    assert overview["Issues"] == 1
    assert overview["Clarification questions"] == 1

    stories = list(
        workbook["User Stories"].values
    )

    assert stories[1] == (
        "US-001",
        "REQ-001",
        "customer",
        "download invoices",
        "keep financial records"
    )

    assert stories[2] == (
        "US-002",
        "REQ-002",
        "customer",
        "view invoices quickly",
        "save time"
    )

    criteria = list(
        workbook["Acceptance Criteria"].values
    )

    assert len(criteria) == 2

    assert criteria[1] == (
        "AC-001",
        "US-001",
        "An invoice is available",
        "The customer selects download",
        "The invoice is downloaded"
    )

    issues = list(
        workbook["Issues"].values
    )

    assert issues[1] == (
        "ISS-001",
        "ambiguity",
        "REQ-002",
        "Invoice display time is undefined"
    )

    questions = list(
        workbook["Clarification Questions"].values
    )

    assert questions[1] == (
        "CQ-001",
        "ISS-001",
        "What is the required invoice display time?"
    )

    workbook.close()


def test_markdown_complete_analysis(complete_export_data):
    markdown = export_markdown(complete_export_data)

    assert "### US-001" in markdown
    assert "### US-002" in markdown

    assert r"| Requirements | REQ\-001 |" in markdown
    assert r"| Requirements | REQ\-002 |" in markdown

    assert "| As a | customer |" in markdown
    assert "| I want | download invoices |" in markdown
    assert "| So that | keep financial records |" in markdown

    assert (
        r"| AC\-001 | US\-001 | An invoice is available | "
        "The customer selects download | "
        "The invoice is downloaded |"
    ) in markdown

    assert (
        r"| ISS\-001 | ambiguity | REQ\-002 | "
        "Invoice display time is undefined |"
    ) in markdown

    assert (
        r"| CQ\-001 | ISS\-001 | "
        "What is the required invoice display time? |"
    ) in markdown

    assert markdown.count(r"| AC\-001 |") == 1

    assert "| Requirements | 2 |" in markdown
    assert "| User stories | 2 |" in markdown
    assert "| Issues | 1 |" in markdown
    assert "| Clarification questions | 1 |" in markdown