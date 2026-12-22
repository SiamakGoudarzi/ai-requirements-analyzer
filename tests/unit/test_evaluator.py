import json
from pathlib import Path

import pytest

from evaluation.evaluator import (
    validate_ratings,
    evaluate_case,
    summarize_evaluation
)


DATASET_PATH = (
    Path(__file__).resolve().parents[2]
    / "evaluation"
    / "dataset.json"
)


@pytest.fixture
def evaluation_case():

    dataset = json.loads(
        DATASET_PATH.read_text(encoding="utf-8")
    )

    return next(
        case
        for case in dataset["cases"]
        if case["id"] == "EVAL-001"
    )


def test_valid_ratings():

    validate_ratings(
        ["First observation", "Second observation"],
        [True, False]
    )


@pytest.mark.parametrize(
    "observations, ratings",
    [
        ([], []),
        (["Observation"], []),
        (["Observation"], [True, False]),
        (["Observation"], [1]),
        (["Observation"], ["true"]),
        (["Observation"], [None])
    ]
)
def test_invalid_ratings(observations, ratings):

    with pytest.raises(ValueError):

        validate_ratings(
            observations,
            ratings
        )


def test_complete_success(evaluation_case):

    result = evaluate_case(
        evaluation_case,
        expected_matches=[True] * 5,
        forbidden_matches=[False] * 3
    )

    assert result["case_id"] == "EVAL-001"
    assert result["expected_total"] == 5
    assert result["expected_fulfilled"] == 5
    assert result["forbidden_total"] == 3
    assert result["violations"] == 0
    assert result["quality_score"] == 100.0
    assert result["status"] == "passed"


def test_partial_success(evaluation_case):

    result = evaluate_case(
        evaluation_case,
        expected_matches=[
            True, True, True, True, False
        ],
        forbidden_matches=[False] * 3
    )

    assert result["expected_fulfilled"] == 4
    assert result["quality_score"] == 80.0
    assert result["violations"] == 0
    assert result["status"] == "failed"


def test_complete_failure(evaluation_case):

    result = evaluate_case(
        evaluation_case,
        expected_matches=[False] * 5,
        forbidden_matches=[False] * 3
    )

    assert result["expected_fulfilled"] == 0
    assert result["quality_score"] == 0.0
    assert result["status"] == "failed"


def test_forbidden_behavior(evaluation_case):

    result = evaluate_case(
        evaluation_case,
        expected_matches=[True] * 5,
        forbidden_matches=[
            False, True, False
        ]
    )

    assert result["quality_score"] == 100.0
    assert result["violations"] == 1
    assert result["status"] == "failed"


def test_observation_details(evaluation_case):

    result = evaluate_case(
        evaluation_case,
        expected_matches=[
            True, False, True, True, True
        ],
        forbidden_matches=[
            False, True, False
        ]
    )

    assert len(result["expected_results"]) == 5
    assert len(result["forbidden_results"]) == 3

    assert (
        result["expected_results"][0]["fulfilled"]
        is True
    )

    assert (
        result["expected_results"][1]["fulfilled"]
        is False
    )

    assert (
        result["forbidden_results"][1]["detected"]
        is True
    )


def test_evaluation_summary(evaluation_case):

    passed_result = evaluate_case(
        evaluation_case,
        expected_matches=[True] * 5,
        forbidden_matches=[False] * 3
    )

    failed_result = evaluate_case(
        evaluation_case,
        expected_matches=[
            True, True, True, True, False
        ],
        forbidden_matches=[
            False, True, False
        ]
    )

    summary = summarize_evaluation([
        passed_result,
        failed_result
    ])

    assert summary["total_cases"] == 2
    assert summary["passed_cases"] == 1
    assert summary["failed_cases"] == 1
    assert summary["case_pass_rate"] == 50.0
    assert summary["expected_total"] == 10
    assert summary["expected_fulfilled"] == 9
    assert summary["expected_observation_coverage"] == 90.0
    assert summary["total_violations"] == 1


def test_empty_summary():

    with pytest.raises(ValueError):

        summarize_evaluation([])