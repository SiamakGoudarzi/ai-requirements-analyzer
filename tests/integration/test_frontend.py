from copy import deepcopy
from pathlib import Path
from unittest.mock import Mock

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from frontend import api_client
from frontend.api_client import BackendAPIError


APP_PATH = (
    Path(__file__).resolve().parents[2]
    / "frontend"
    / "app.py"
)

SOURCE_TEXT = "Customers can download invoices."

REVIEWED_TEXT = (
    "Authenticated customers can download "
    "their own invoices as PDF files."
)


@pytest.fixture
def analysis_response():
    return {
        "analysis": {
            "requirements": [
                {
                    "id": "REQ-001",
                    "type": "functional",
                    "statement": SOURCE_TEXT,
                    "source_quote": SOURCE_TEXT,
                    "origin": "explicit",
                    "suggested_priority": "must_have"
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
    }


@pytest.fixture
def mock_backend(monkeypatch, analysis_response):
    health_check = Mock(return_value=True)

    analyze = Mock(
        side_effect=lambda text: deepcopy(analysis_response)
    )

    monkeypatch.setattr(
        api_client,
        "check_backend",
        health_check
    )

    monkeypatch.setattr(
        api_client,
        "analyze_requirements",
        analyze
    )

    return health_check, analyze


@pytest.fixture
def mock_downloads(monkeypatch):
    downloads = Mock(return_value=False)

    monkeypatch.setattr(
        st,
        "download_button",
        downloads
    )

    return downloads


@pytest.fixture
def frontend_app(mock_backend, mock_downloads):
    return AppTest.from_file(
        str(APP_PATH),
        default_timeout=15
    )


def find_widget(widgets, label):
    return next(
        widget
        for widget in widgets
        if widget.label == label
    )


def has_message(elements, message):
    return any(
        message in element.value
        for element in elements
    )


def submit_analysis(app, text=SOURCE_TEXT):
    find_widget(
        app.text_area,
        "Requirements text"
    ).set_value(text)

    find_widget(
        app.button,
        "Analyze requirements"
    ).click().run()

    assert not app.exception


def approve_analysis(app):
    app.checkbox[0].check().run()

    find_widget(
        app.button,
        "Approve analysis"
    ).click().run()

    assert not app.exception


def test_initial_page(frontend_app):
    app = frontend_app.run()

    assert not app.exception
    assert app.title[0].value == "AI Requirements Analyzer"

    assert has_message(
        app.sidebar.success,
        "Backend online"
    )

    assert app.session_state["last_result"] is None

    analyze_button = find_widget(
        app.button,
        "Analyze requirements"
    )

    assert not analyze_button.proto.disabled


def test_backend_unavailable(frontend_app, mock_backend):
    health_check, analyze = mock_backend

    health_check.return_value = False

    app = frontend_app.run()

    assert not app.exception

    assert has_message(
        app.sidebar.error,
        "Backend unavailable"
    )

    analyze_button = find_widget(
        app.button,
        "Analyze requirements"
    )

    assert analyze_button.proto.disabled

    analyze.assert_not_called()


@pytest.mark.parametrize("text", ["", "   "])
def test_empty_requirements(
    frontend_app,
    mock_backend,
    text
):
    health_check, analyze = mock_backend

    app = frontend_app.run()

    submit_analysis(app, text)

    assert has_message(
        app.warning,
        "Please enter your business requirements."
    )

    assert app.session_state["last_result"] is None

    analyze.assert_not_called()


def test_successful_analysis(
    frontend_app,
    mock_backend,
    mock_downloads,
    analysis_response
):
    health_check, analyze = mock_backend

    app = frontend_app.run()

    submit_analysis(app)

    analyze.assert_called_once_with(SOURCE_TEXT)

    assert has_message(
        app.success,
        "Analysis completed successfully."
    )

    saved_result = app.session_state["last_result"]

    assert saved_result["source_text"] == SOURCE_TEXT
    assert saved_result["response"] == analysis_response
    assert saved_result["review"]["status"] == "draft"

    metrics = {
        metric.label: str(metric.value)
        for metric in app.metric
    }

    assert metrics["Requirements"] == "1"
    assert metrics["User Stories"] == "0"
    assert metrics["Issues"] == "0"
    assert metrics["Questions"] == "0"
    assert metrics["Input tokens"] == "450"
    assert metrics["Output tokens"] == "320"

    assert has_message(
        app.info,
        "Approve the analysis before exporting."
    )

    approve_button = find_widget(
        app.button,
        "Approve analysis"
    )

    assert approve_button.proto.disabled

    mock_downloads.assert_not_called()


def test_analysis_failure(frontend_app, mock_backend):
    health_check, analyze = mock_backend

    analyze.side_effect = BackendAPIError(
        "The AI analysis timed out."
    )

    app = frontend_app.run()

    submit_analysis(app)

    assert has_message(
        app.error,
        "The AI analysis timed out."
    )

    assert app.session_state["last_result"] is None

    analyze.assert_called_once_with(SOURCE_TEXT)


def test_edit_requirement(frontend_app, mock_backend):
    health_check, analyze = mock_backend

    app = frontend_app.run()

    submit_analysis(app)

    find_widget(
        app.text_area,
        "Reviewed requirement"
    ).set_value(REVIEWED_TEXT)

    find_widget(
        app.selectbox,
        "Reviewed priority"
    ).set_value("should_have")

    find_widget(
        app.button,
        "Save changes"
    ).click().run()

    assert not app.exception

    saved_result = app.session_state["last_result"]

    edits = saved_result["review"]["requirement_edits"]

    assert edits["REQ-001"]["reviewed_statement"] == (
        REVIEWED_TEXT
    )

    assert edits["REQ-001"]["reviewed_priority"] == (
        "should_have"
    )

    original = saved_result["response"]["analysis"]

    assert original["requirements"][0]["statement"] == (
        SOURCE_TEXT
    )

    assert (
        original["requirements"][0]["suggested_priority"]
        == "must_have"
    )

    assert saved_result["review"]["status"] == "draft"

    analyze.assert_called_once_with(SOURCE_TEXT)


def test_invalid_requirement_edit(frontend_app):
    app = frontend_app.run()

    submit_analysis(app)

    find_widget(
        app.text_area,
        "Reviewed requirement"
    ).set_value("   ")

    find_widget(
        app.button,
        "Save changes"
    ).click().run()

    assert not app.exception

    assert has_message(
        app.error,
        "Requirement text must not be blank."
    )

    review = app.session_state["last_result"]["review"]

    assert review["requirement_edits"] == {}


def test_approval_and_reopening(
    frontend_app,
    mock_backend,
    mock_downloads
):
    health_check, analyze = mock_backend

    app = frontend_app.run()

    submit_analysis(app)

    app.checkbox[0].check().run()

    approve_button = find_widget(
        app.button,
        "Approve analysis"
    )

    assert not approve_button.proto.disabled

    approve_button.click().run()

    assert not app.exception

    review = app.session_state["last_result"]["review"]

    assert review["status"] == "approved"
    assert review["approved_at"] is not None

    assert has_message(
        app.success,
        "Analysis approved by the analyst."
    )

    assert has_message(
        app.info,
        "Reopen the review to edit requirements."
    )

    download_labels = {
        call.kwargs["label"]
        for call in mock_downloads.call_args_list
    }

    assert download_labels == {
        "Download JSON",
        "Download Excel",
        "Download Markdown"
    }

    mock_downloads.reset_mock()

    find_widget(
        app.button,
        "Reopen review"
    ).click().run()

    assert not app.exception

    review = app.session_state["last_result"]["review"]

    assert review["status"] == "draft"
    assert review["approved_at"] is None

    assert app.checkbox[0].value is False

    assert has_message(
        app.info,
        "Approve the analysis before exporting."
    )

    mock_downloads.assert_not_called()

    analyze.assert_called_once_with(SOURCE_TEXT)


def test_new_analysis_resets_approval(
    frontend_app,
    mock_backend,
    mock_downloads
):
    health_check, analyze = mock_backend

    app = frontend_app.run()

    submit_analysis(app)

    approve_analysis(app)

    previous_id = app.session_state["last_result"]["review_id"]

    mock_downloads.reset_mock()

    submit_analysis(app)

    saved_result = app.session_state["last_result"]

    assert saved_result["review_id"] != previous_id
    assert saved_result["review"]["status"] == "draft"
    assert saved_result["review"]["approved_at"] is None
    assert saved_result["review"]["requirement_edits"] == {}

    assert app.checkbox[0].value is False

    assert analyze.call_count == 2

    mock_downloads.assert_not_called()

def test_complete_analysis_results(
    frontend_app,
    mock_backend,
    analysis_response
):
    health_check, analyze = mock_backend

    analysis = analysis_response["analysis"]

    analysis["requirements"].append({
        "id": "REQ-002",
        "type": "non_functional",
        "statement": "Invoice downloads should be fast.",
        "source_quote": None,
        "origin": "inferred",
        "suggested_priority": None
    })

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
                    "given": "An invoice is available.",
                    "when": "The customer selects download.",
                    "then": "The invoice is downloaded."
                }
            ]
        }
    ]

    analysis["issues"] = [
        {
            "id": "ISS-001",
            "type": "missing_information",
            "requirement_ids": ["REQ-001"],
            "description": "The invoice file format is undefined."
        }
    ]

    analysis["clarification_questions"] = [
        {
            "id": "CQ-001",
            "issue_id": "ISS-001",
            "question": "Which file format should be supported?"
        }
    ]

    analyze.side_effect = (
        lambda text: deepcopy(analysis_response)
    )

    app = frontend_app.run()

    submit_analysis(app)

    assert not app.exception

    assert [tab.label for tab in app.tabs] == [
        "Requirements",
        "User Stories",
        "Acceptance Criteria",
        "Issues",
        "Clarification Questions"
    ]

    metrics = {
        metric.label: str(metric.value)
        for metric in app.metric
    }

    assert metrics["Requirements"] == "2"
    assert metrics["User Stories"] == "1"
    assert metrics["Issues"] == "1"
    assert metrics["Questions"] == "1"

    assert len(app.dataframe) == 5

    requirements_table = app.dataframe[0].value

    assert len(requirements_table) == 2

    assert requirements_table.iloc[1][
        "Suggested priority"
    ] == "Not Specified"

    assert requirements_table.iloc[1][
        "Source quote"
    ] == ""

    stories_table = app.dataframe[1].value
    assert stories_table.iloc[0]["ID"] == "US-001"

    criteria_table = app.dataframe[2].value
    assert criteria_table.iloc[0]["ID"] == "AC-001"
    assert criteria_table.iloc[0]["User Story"] == "US-001"

    issues_table = app.dataframe[3].value
    assert issues_table.iloc[0]["ID"] == "ISS-001"

    questions_table = app.dataframe[4].value
    assert questions_table.iloc[0]["Issue"] == "ISS-001"


def test_empty_analysis_without_usage(
    frontend_app,
    mock_backend,
    analysis_response
):
    health_check, analyze = mock_backend

    analysis_response["analysis"]["requirements"] = []
    analysis_response["usage"] = None

    analyze.side_effect = (
        lambda text: deepcopy(analysis_response)
    )

    app = frontend_app.run()

    submit_analysis(app)

    assert not app.exception

    metrics = {
        metric.label: str(metric.value)
        for metric in app.metric
    }

    assert metrics["Requirements"] == "0"

    assert "Input tokens" not in metrics
    assert "Output tokens" not in metrics

    assert has_message(
        app.info,
        "No requirements identified."
    )

    assert not any(
        widget.label == "Reviewed requirement"
        for widget in app.text_area
    )

    assert len(app.dataframe) == 0


def test_save_unchanged_requirement(frontend_app):
    app = frontend_app.run()

    submit_analysis(app)

    find_widget(
        app.button,
        "Save changes"
    ).click().run()

    assert not app.exception

    saved_result = app.session_state["last_result"]

    assert saved_result["review"]["requirement_edits"] == {}
    assert saved_result["review"]["status"] == "draft"


def test_restore_original_requirement(frontend_app):
    app = frontend_app.run()

    submit_analysis(app)

    find_widget(
        app.text_area,
        "Reviewed requirement"
    ).set_value(REVIEWED_TEXT)

    find_widget(
        app.selectbox,
        "Reviewed priority"
    ).set_value("not_specified")

    find_widget(
        app.button,
        "Save changes"
    ).click().run()

    assert not app.exception

    review = app.session_state["last_result"]["review"]

    assert review["requirement_edits"]["REQ-001"][
        "reviewed_statement"
    ] == REVIEWED_TEXT

    assert review["requirement_edits"]["REQ-001"][
        "reviewed_priority"
    ] is None

    find_widget(
        app.text_area,
        "Reviewed requirement"
    ).set_value(SOURCE_TEXT)

    find_widget(
        app.selectbox,
        "Reviewed priority"
    ).set_value("must_have")

    find_widget(
        app.button,
        "Save changes"
    ).click().run()

    assert not app.exception

    review = app.session_state["last_result"]["review"]

    assert review["requirement_edits"] == {}
    assert review["status"] == "draft"


def test_edit_requires_new_confirmation(frontend_app):
    app = frontend_app.run()

    submit_analysis(app)

    app.checkbox[0].check().run()

    assert app.checkbox[0].value is True

    find_widget(
        app.text_area,
        "Reviewed requirement"
    ).set_value(REVIEWED_TEXT)

    find_widget(
        app.button,
        "Save changes"
    ).click().run()

    assert not app.exception

    assert app.checkbox[0].value is False

    approve_button = find_widget(
        app.button,
        "Approve analysis"
    )

    assert approve_button.proto.disabled

    approve_analysis(app)

    review = app.session_state["last_result"]["review"]

    assert review["status"] == "approved"

    assert review["requirement_edits"]["REQ-001"][
        "reviewed_statement"
    ] == REVIEWED_TEXT

    assert not any(
        widget.label == "Reviewed requirement"
        for widget in app.text_area
    )


def test_excel_export_failure(
    frontend_app,
    mock_downloads,
    monkeypatch
):
    from frontend import export

    failed_export = Mock(
        side_effect=ValueError("Invalid Excel content.")
    )

    monkeypatch.setattr(
        export,
        "export_excel",
        failed_export
    )

    app = frontend_app.run()

    submit_analysis(app)

    approve_analysis(app)

    assert not app.exception

    assert has_message(
        app.warning,
        "Please use the JSON export instead."
    )

    download_labels = {
        call.kwargs["label"]
        for call in mock_downloads.call_args_list
    }

    assert download_labels == {
        "Download JSON",
        "Download Markdown"
    }

    failed_export.assert_called_once()

def test_only_modified_requirements_are_displayed(
    frontend_app,
    mock_backend,
    analysis_response
):
    health_check, analyze = mock_backend

    analysis_response["analysis"]["requirements"].append({
        "id": "REQ-002",
        "type": "non_functional",
        "statement": "Invoices should be displayed quickly.",
        "source_quote": None,
        "origin": "inferred",
        "suggested_priority": None
    })

    analyze.side_effect = (
        lambda text: deepcopy(analysis_response)
    )

    app = frontend_app.run()

    submit_analysis(app)

    find_widget(
        app.text_area,
        "Reviewed requirement"
    ).set_value(REVIEWED_TEXT)

    find_widget(
        app.button,
        "Save changes"
    ).click().run()

    assert not app.exception

    saved_result = app.session_state["last_result"]

    assert len(
        saved_result["response"]["analysis"]["requirements"]
    ) == 2

    edits = saved_result["review"]["requirement_edits"]

    assert set(edits) == {"REQ-001"}

    assert len(app.dataframe) == 2

    modified_requirements = app.dataframe[-1].value

    assert len(modified_requirements) == 1

    assert modified_requirements.iloc[0]["ID"] == "REQ-001"

    assert modified_requirements.iloc[0][
        "Reviewed requirement"
    ] == REVIEWED_TEXT

    assert "REQ-002" not in list(
        modified_requirements["ID"]
    )