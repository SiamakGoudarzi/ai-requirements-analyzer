import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from evaluation.evaluator import summarize_evaluation
from evaluation.run_evaluation import summarize_run


BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "dataset.json"
RESULTS_DIR = BASE_DIR / "results"


def load_report(path: Path) -> dict:
    report = json.loads(
        path.read_text(encoding="utf-8")
    )

    if report["run_status"] != "completed":
        raise ValueError(
            f"Evaluation run is not completed: {path.name}"
        )

    return report


def build_report(report_paths: list[Path]) -> dict:

    if not report_paths:
        raise ValueError("No evaluation reports provided.")

    reports = [
        load_report(path)
        for path in report_paths
    ]

    reports.sort(
        key=lambda report: report["created_at"]
    )

    reference = reports[0]

    dataset = json.loads(
        DATASET_PATH.read_text(encoding="utf-8")
    )

    dataset_case_ids = {
        case["id"]
        for case in dataset["cases"]
    }

    if reference["dataset_version"] != dataset["dataset_version"]:
        raise ValueError("Dataset version mismatch.")

    run_ids = set()

    for report in reports:

        if report["run_id"] in run_ids:
            raise ValueError("Duplicate evaluation run.")

        run_ids.add(report["run_id"])

        for field in (
            "dataset_version",
            "dataset_sha256",
            "model",
            "max_output_tokens"
        ):
            if report[field] != reference[field]:
                raise ValueError(
                    f"Incompatible evaluation reports: {field}"
                )

    all_attempts = []
    first_attempts = {}
    successful_results = {}

    for report in reports:

        for result in report["results"]:

            case_id = result["case_id"]

            if case_id not in dataset_case_ids:
                raise ValueError(
                    f"Unknown evaluation case: {case_id}"
                )

            attempt = {
                **result,
                "run_id": report["run_id"],
                "timeout_seconds": report["timeout_seconds"]
            }

            all_attempts.append(attempt)

            first_attempts.setdefault(
                case_id,
                attempt
            )

            if result["technical_status"] == "passed":

                successful_results.setdefault(
                    case_id,
                    attempt
                )

    if not all_attempts:
        raise ValueError("No evaluation attempts found.")

    quality_results = [
        result["human_evaluation"]
        for result in successful_results.values()
        if result["human_evaluation"] is not None
    ]

    attempted_cases = set(first_attempts)
    successful_cases = set(successful_results)

    reviewed_cases = {
        case_id
        for case_id, result in successful_results.items()
        if result["human_evaluation"] is not None
    }

    case_results = []

    for case_id in sorted(attempted_cases):

        attempts = [
            attempt
            for attempt in all_attempts
            if attempt["case_id"] == case_id
        ]

        successful_result = successful_results.get(case_id)

        quality = (
            successful_result["human_evaluation"]
            if successful_result is not None
            else None
        )

        case_results.append({
            "case_id": case_id,
            "case_name": attempts[0]["case_name"],
            "category": attempts[0]["category"],
            "attempts": len(attempts),
            "first_attempt_status": (
                first_attempts[case_id]["technical_status"]
            ),
            "eventual_technical_status": (
                "passed"
                if successful_result is not None
                else "failed"
            ),
            "successful_duration_seconds": (
                successful_result["duration_seconds"]
                if successful_result is not None
                else None
            ),
            "selected_run_id": (
                successful_result["run_id"]
                if successful_result is not None
                else None
            ),
            "quality_score": (
                quality["quality_score"]
                if quality is not None
                else None
            ),
            "violations": (
                quality["violations"]
                if quality is not None
                else None
            )
        })

    return {
        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "dataset_version": reference["dataset_version"],
        "dataset_sha256": reference["dataset_sha256"],
        "model": reference["model"],
        "max_output_tokens": reference["max_output_tokens"],

        "evaluation_runs": len(reports),

        "source_runs": [
            {
                "run_id": report["run_id"],
                "created_at": report["created_at"],
                "timeout_seconds": report["timeout_seconds"]
            }
            for report in reports
        ],

        "dataset_coverage": {
            "total_dataset_cases": len(dataset_case_ids),
            "attempted_cases": len(attempted_cases),
            "successful_cases": len(successful_cases),
            "reviewed_cases": len(reviewed_cases),

            "eventual_technical_success_rate": round(
                len(successful_cases)
                / len(dataset_case_ids) * 100,
                2
            ),

            "unattempted_cases": sorted(
                dataset_case_ids - attempted_cases
            ),

            "unreviewed_cases": sorted(
                dataset_case_ids - reviewed_cases
            )
        },

        "baseline_summary": summarize_run(
            list(first_attempts.values())
        ),

        "overall_technical_summary": summarize_run(
            all_attempts
        ),

        "quality_summary": (
            summarize_evaluation(quality_results)
            if quality_results
            else None
        ),

        "quality_selection_method": (
            "First technically successful attempt per case."
        ),

        "case_results": case_results,

        "attempt_history": [
            {
                "case_id": attempt["case_id"],
                "run_id": attempt["run_id"],
                "timeout_seconds": attempt["timeout_seconds"],
                "technical_status": attempt["technical_status"],
                "duration_seconds": attempt["duration_seconds"],
                "token_usage": attempt["token_usage"],
                "error": attempt["error"]
            }
            for attempt in all_attempts
        ]
    }


def main() -> None:

    parser = argparse.ArgumentParser(
        description="Build a consolidated AI evaluation report."
    )

    parser.add_argument(
        "reports",
        nargs="+",
        type=Path,
        help="Evaluation report files to consolidate."
    )

    args = parser.parse_args()

    report = build_report(args.reports)

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path = (
        RESULTS_DIR / "consolidated-evaluation.json"
    )

    output_path.write_text(
        json.dumps(
            report,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    for section in (
        "dataset_coverage",
        "baseline_summary",
        "overall_technical_summary",
        "quality_summary"
    ):
        print(f"\n{section}:")

        print(
            json.dumps(
                report[section],
                indent=2
            )
        )

    print(f"\nReport saved to: {output_path}")


if __name__ == "__main__":
    main()