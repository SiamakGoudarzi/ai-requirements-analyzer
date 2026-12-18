from pydantic import ValidationError

from backend.models.analysis_result import AnalysisResult
from backend.models.requirement import RequirementOrigin


class InvalidAIOutputError(ValueError):
    pass


def collect_unique_ids(ids: list[str], label: str) -> set[str]:
    unique_ids = set(ids)

    if len(ids) != len(unique_ids):
        raise InvalidAIOutputError(f"Duplicate {label} IDs.")

    return unique_ids


def validate_references(
    references: list[str],
    valid_ids: set[str],
    label: str
) -> None:
    if not set(references).issubset(valid_ids):
        raise InvalidAIOutputError(f"Invalid {label} reference.")


def validate_output(raw_output: str, source_text: str) -> AnalysisResult:
    try:
        result = AnalysisResult.model_validate_json(raw_output)
    except ValidationError:
        raise InvalidAIOutputError(
            "AI output does not match the expected schema."
        ) from None

    requirement_ids = collect_unique_ids(
        [requirement.id for requirement in result.requirements],
        "requirement"
    )

    collect_unique_ids(
        [story.id for story in result.user_stories],
        "user story"
    )

    collect_unique_ids(
        [
            criterion.id
            for story in result.user_stories
            for criterion in story.acceptance_criteria
        ],
        "acceptance criterion"
    )

    issue_ids = collect_unique_ids(
        [issue.id for issue in result.issues],
        "issue"
    )

    collect_unique_ids(
        [question.id for question in result.clarification_questions],
        "clarification question"
    )

    for requirement in result.requirements:
        if (
            requirement.origin == RequirementOrigin.EXPLICIT
            and requirement.source_quote is None
        ):
            raise InvalidAIOutputError(
                "Explicit requirement has no source quote."
            )

        if (
            requirement.source_quote is not None
            and requirement.source_quote not in source_text
        ):
            raise InvalidAIOutputError(
                "Source quote does not match the original text."
            )

    for story in result.user_stories:
        validate_references(
            story.requirement_ids,
            requirement_ids,
            "requirement"
        )

    for issue in result.issues:
        validate_references(
            issue.requirement_ids,
            requirement_ids,
            "requirement"
        )

    for question in result.clarification_questions:
        validate_references(
            [question.issue_id],
            issue_ids,
            "issue"
        )

    return result