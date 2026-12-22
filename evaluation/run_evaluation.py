import argparse
import hashlib
import json

from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from backend.config import get_settings
from backend.models.request import AnalysisRequest
from backend.services.analysis_service import analyze

from backend.integrations.openai_client import (
    LLMAPIError,
    LLMTimeoutError,
    LLMOutputError
)

from backend.validators.output_validator import (
    InvalidAIOutputError
)


BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = BASE_DIR / "dataset.json"
RESULTS_DIR = BASE_DIR / "results"


def load_dataset() -> dict:

    with DATASET_PATH.open(
        "r",
        encoding="utf-8"
    ) as file:
        return json.load(file)


def run_case(case: dict) -> dict:

    result = {
        "case_id": case["id"],
        "case_name": case["name"],
        "category": case["category"],
        "input_text": case["input_text"],
        "expected_observations": (
            case["expected_observations"]
        ),
        "forbidden_observations": (
            case["forbidden_observations"]
        ),
        "technical_status": "failed",
        "duration_seconds": None,
        "analysis": None,
        "token_usage": None,
        "error": None,
        "human_evaluation": None
    }

    start_time = perf_counter()

    try:
        request = AnalysisRequest(
            text=case["input_text"]
        )

        response = analyze(request)

        result["analysis"] = (
            response.analysis.model_dump(mode="json")
        )

        if response.usage is not None:
            result["token_usage"] = (
                response.usage.model_dump(mode="json")
            )

        result["technical_status"] = "passed"

    except LLMTimeoutError:
        result["error"] = "LLM_TIMEOUT"

    except LLMAPIError:
        result["error"] = "LLM_API_ERROR"

    except (LLMOutputError, InvalidAIOutputError):
        result["error"] = "INVALID_AI_OUTPUT"

    except Exception as error:
        result["error"] = (
            f"INTERNAL_ERROR: {type(error).__name__}"
        )

    finally:
        result["duration_seconds"] = round(
            perf_counter() - start_time,
            3
        )

    return result


def summarize_run(results: list[dict]) -> dict:

    total_cases = len(results)

    successful_cases = sum(
        result["technical_status"] == "passed"
        for result in results
    )

    durations = [
        result["duration_seconds"]
        for result in results
    ]

    usage_records = [
        result["token_usage"]
        for result in results
        if result["token_usage"] is not None
    ]

    input_tokens = sum(
        usage["input_tokens"]
        for usage in usage_records
    )

    output_tokens = sum(
        usage["output_tokens"]
        for usage in usage_records
    )

    return {
        "total_cases": total_cases,
        "successful_cases": successful_cases,
        "failed_cases": total_cases - successful_cases,
        "technical_success_rate": round(
            successful_cases / total_cases * 100,
            2
        ) if total_cases else None,
        "average_duration_seconds": round(
            sum(durations) / total_cases,
            3
        ) if total_cases else None,
        "total_duration_seconds": round(
            sum(durations),
            3
        ),
        "cases_with_token_usage": len(usage_records),
        "recorded_input_tokens": input_tokens,
        "recorded_output_tokens": output_tokens,
        "recorded_total_tokens": (
            input_tokens + output_tokens
        )
    }


def save_report(report: dict, path: Path) -> None:

    path.write_text(
        json.dumps(
            report,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )


def main() -> None:

    parser = argparse.ArgumentParser(
        description="Run AI requirements evaluations."
    )

    selection = parser.add_mutually_exclusive_group()

    selection.add_argument(
        "--case",
        action="append",
        help="Select an evaluation case by ID."
    )

    selection.add_argument(
        "--all",
        action="store_true",
        help="Select all evaluation cases."
    )

    parser.add_argument(
        "--live",
        action="store_true",
        help="Enable real OpenAI API requests."
    )

    args = parser.parse_args()

    dataset = load_dataset()

    cases = dataset["cases"]

    if args.case:
        available_ids = {
            case["id"]
            for case in cases
        }

        unknown_ids = set(args.case) - available_ids

        if unknown_ids:
            parser.error(
                "Unknown evaluation case: "
                + ", ".join(sorted(unknown_ids))
            )

        cases = [
            case
            for case in cases
            if case["id"] in args.case
        ]

    print(
        f"Dataset version: {dataset['dataset_version']}"
    )

    print(f"Selected cases: {len(cases)}")

    for case in cases:
        print(f"- {case['id']}: {case['name']}")

    if not args.live:
        print("\nDry run completed.")
        print("No OpenAI API requests were sent.")
        return

    if not args.case and not args.all:
        parser.error(
            "Live execution requires --case or --all."
        )

    if not cases:
        parser.error("No evaluation cases selected.")

    settings = get_settings()

    run_id = str(uuid4())

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    report_path = (
        RESULTS_DIR / f"evaluation-{run_id}.json"
    )

    report = {
        "run_id": run_id,
        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "dataset_version": dataset["dataset_version"],
        "dataset_sha256": hashlib.sha256(
            DATASET_PATH.read_bytes()
        ).hexdigest(),
        "model": settings.model,
        "timeout_seconds": settings.timeout_seconds,
        "max_output_tokens": settings.max_output_tokens,
        "planned_cases": len(cases),
        "run_status": "running",
        "results": [],
        "summary": None
    }

    save_report(report, report_path)

    for index, case in enumerate(cases, start=1):

        print(
            f"\n[{index}/{len(cases)}] "
            f"Running {case['id']}..."
        )

        result = run_case(case)

        report["results"].append(result)

        report["summary"] = summarize_run(
            report["results"]
        )

        save_report(report, report_path)

        print(
            f"Status: {result['technical_status']}"
        )

        print(
            f"Duration: {result['duration_seconds']} seconds"
        )

        if result["error"]:
            print(f"Error: {result['error']}")

    report["run_status"] = "completed"

    save_report(report, report_path)

    print("\nTechnical evaluation summary:")

    print(
        json.dumps(
            report["summary"],
            indent=2
        )
    )

    print(f"\nReport saved to: {report_path}")


if __name__ == "__main__":
    main()