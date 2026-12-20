import re
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


def write_sheet(workbook, name, headers, rows, widths):
    sheet = workbook.create_sheet(title=name)

    sheet.append(headers)

    for row_index, row in enumerate(rows, start=2):
        for column_index, value in enumerate(row, start=1):

            if isinstance(value, str):
                if re.search(
                    r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]",
                    value
                ):
                    raise ValueError(
                        "Excel does not support some characters in this analysis."
                    )

                if len(value.encode("utf-16-le")) // 2 > 32767:
                    raise ValueError(
                        "A text field exceeds the Excel cell length limit."
                    )

            cell = sheet.cell(
                row=row_index,
                column=column_index,
                value=value
            )

            # Store text as text, even if it starts with "=".
            if isinstance(value, str):
                cell.data_type = "s"

            cell.alignment = Alignment(
                vertical="top",
                wrap_text=True
            )

    for cell in sheet[1]:
        cell.font = Font(
            bold=True,
            color="FFFFFF"
        )

        cell.fill = PatternFill(
            fill_type="solid",
            fgColor="334155"
        )

        cell.alignment = Alignment(
            vertical="center",
            wrap_text=True
        )

    sheet.row_dimensions[1].height = 30
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions

    for index, width in enumerate(widths, start=1):
        column = get_column_letter(index)
        sheet.column_dimensions[column].width = width

    return sheet


def export_excel(export_data: dict) -> bytes:
    workbook = Workbook()
    workbook.remove(workbook.active)

    analysis = export_data["original_analysis"]
    review = export_data["review"]
    usage = export_data["token_usage"] or {}

    reviewed_by_id = {
        requirement["id"]: requirement
        for requirement in export_data["reviewed_requirements"]
    }

    # Overview
    overview_rows = [
        ["Schema version", export_data["schema_version"]],
        ["Analysis ID", export_data["analysis_id"]],
        ["Review status", review["status"]],
        ["Approved at (UTC)", review["approved_at"]],
        ["Source text", export_data["source_text"]],
        ["Requirements", len(analysis["requirements"])],
        ["User stories", len(analysis["user_stories"])],
        ["Issues", len(analysis["issues"])],
        [
            "Clarification questions",
            len(analysis["clarification_questions"])
        ],
        ["Input tokens", usage.get("input_tokens")],
        ["Output tokens", usage.get("output_tokens")],
        [
            "Review scope",
            "Requirement statements and priorities may be edited. "
            "Other entries retain the original AI-generated content."
        ]
    ]

    write_sheet(
        workbook,
        "Overview",
        ["Field", "Value"],
        overview_rows,
        [28, 90]
    )

    # Requirements
    requirement_rows = []

    for requirement in analysis["requirements"]:
        reviewed = reviewed_by_id[requirement["id"]]

        requirement_rows.append([
            requirement["id"],
            requirement["type"],
            requirement["statement"],
            reviewed["reviewed_statement"],
            requirement["origin"],
            requirement["suggested_priority"],
            reviewed["reviewed_priority"],
            requirement["source_quote"],
            reviewed["modified"]
        ])

    write_sheet(
        workbook,
        "Requirements",
        [
            "ID",
            "Type",
            "Original requirement",
            "Reviewed requirement",
            "Origin",
            "Suggested priority",
            "Reviewed priority",
            "Source quote",
            "Modified"
        ],
        requirement_rows,
        [15, 20, 60, 60, 15, 22, 22, 60, 12]
    )

    # User stories
    story_rows = []

    for story in analysis["user_stories"]:
        story_rows.append([
            story["id"],
            ", ".join(story["requirement_ids"]),
            story["role"],
            story["goal"],
            story["benefit"]
        ])

    write_sheet(
        workbook,
        "User Stories",
        ["ID", "Requirements", "As a", "I want", "So that"],
        story_rows,
        [15, 25, 30, 55, 55]
    )

    # Acceptance criteria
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

    write_sheet(
        workbook,
        "Acceptance Criteria",
        ["ID", "User Story", "Given", "When", "Then"],
        criteria_rows,
        [15, 15, 55, 55, 55]
    )

    # Issues
    issue_rows = []

    for issue in analysis["issues"]:
        issue_rows.append([
            issue["id"],
            issue["type"],
            ", ".join(issue["requirement_ids"]),
            issue["description"]
        ])

    write_sheet(
        workbook,
        "Issues",
        ["ID", "Type", "Requirements", "Description"],
        issue_rows,
        [15, 25, 25, 90]
    )

    # Clarification questions
    question_rows = []

    for question in analysis["clarification_questions"]:
        question_rows.append([
            question["id"],
            question["issue_id"],
            question["question"]
        ])

    write_sheet(
        workbook,
        "Clarification Questions",
        ["ID", "Issue", "Question"],
        question_rows,
        [15, 15, 90]
    )

    with BytesIO() as buffer:
        workbook.save(buffer)
        return buffer.getvalue()