import html
import re


def format_cell(value) -> str:
    if value is None:
        return "Not specified"

    if isinstance(value, bool):
        return "Yes" if value else "No"

    text = html.escape(str(value), quote=False)

    text = re.sub(
        r"([\\`*_{}\[\]()#+.!|~\-])",
        r"\\\1",
        text
    )

    return (
        text
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .replace("\n", "<br>")
    )


def append_table(lines: list[str], headers: list[str], rows):
    lines.append(
        "| " + " | ".join(headers) + " |"
    )

    lines.append(
        "| " + " | ".join("---" for _ in headers) + " |"
    )

    for row in rows:
        lines.append(
            "| "
            + " | ".join(format_cell(value) for value in row)
            + " |"
        )

    lines.append("")


def export_markdown(export_data: dict) -> str:
    analysis = export_data["original_analysis"]
    review = export_data["review"]
    usage = export_data["token_usage"] or {}

    reviewed_by_id = {
        requirement["id"]: requirement
        for requirement in export_data["reviewed_requirements"]
    }

    lines = [
        "# Requirements Analysis",
        "",
        "## Overview",
        ""
    ]

    append_table(
        lines,
        ["Field", "Value"],
        [
            ["Schema version", export_data["schema_version"]],
            ["Analysis ID", export_data["analysis_id"]],
            ["Review status", review["status"]],
            ["Approved at (UTC)", review["approved_at"]],
            ["Requirements", len(analysis["requirements"])],
            ["User stories", len(analysis["user_stories"])],
            ["Issues", len(analysis["issues"])],
            [
                "Clarification questions",
                len(analysis["clarification_questions"])
            ]
        ]
    )

    lines.extend([
        "Requirement statements and priorities may be edited "
        "during review. Other entries retain the original "
        "AI-generated content.",
        "",
        "## Source text",
        "",
        format_cell(export_data["source_text"]),
        "",
        "## Requirements",
        ""
    ])

    for requirement in analysis["requirements"]:
        reviewed = reviewed_by_id[requirement["id"]]

        lines.extend([
            f"### {requirement['id']}",
            ""
        ])

        append_table(
            lines,
            ["Field", "Value"],
            [
                ["Type", requirement["type"]],
                ["Original requirement", requirement["statement"]],
                ["Reviewed requirement", reviewed["reviewed_statement"]],
                ["Origin", requirement["origin"]],
                ["Source quote", requirement["source_quote"]],
                ["Suggested priority", requirement["suggested_priority"]],
                ["Reviewed priority", reviewed["reviewed_priority"]],
                ["Modified", reviewed["modified"]]
            ]
        )

    lines.extend([
        "## User Stories",
        ""
    ])

    for story in analysis["user_stories"]:
        lines.extend([
            f"### {story['id']}",
            ""
        ])

        append_table(
            lines,
            ["Field", "Value"],
            [
                ["Requirements", ", ".join(story["requirement_ids"])],
                ["As a", story["role"]],
                ["I want", story["goal"]],
                ["So that", story["benefit"]]
            ]
        )

    lines.extend([
        "## Acceptance Criteria",
        ""
    ])

    criteria_rows = []

    for story in analysis["user_stories"]:
        for criterion in story["acceptance_criteria"]:
            criteria_rows.append([
                criterion["id"],
                story["id"],
                criterion["given"],
                criterion["when"],
                criterion["then"]
            ])

    append_table(
        lines,
        ["ID", "User Story", "Given", "When", "Then"],
        criteria_rows
    )

    lines.extend([
        "## Issues",
        ""
    ])

    append_table(
        lines,
        ["ID", "Type", "Requirements", "Description"],
        [
            [
                issue["id"],
                issue["type"],
                ", ".join(issue["requirement_ids"]),
                issue["description"]
            ]
            for issue in analysis["issues"]
        ]
    )

    lines.extend([
        "## Clarification Questions",
        ""
    ])

    append_table(
        lines,
        ["ID", "Issue", "Question"],
        [
            [
                question["id"],
                question["issue_id"],
                question["question"]
            ]
            for question in analysis["clarification_questions"]
        ]
    )

    lines.extend([
        "## Token Usage",
        ""
    ])

    append_table(
        lines,
        ["Metric", "Value"],
        [
            ["Input tokens", usage.get("input_tokens")],
            ["Output tokens", usage.get("output_tokens")]
        ]
    )

    return "\n".join(lines)