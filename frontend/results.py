import streamlit as st


def display_table(rows: list[dict], empty_message: str) -> None:
    if rows:
        st.dataframe(
            rows,
            hide_index=True,
            width="stretch"
        )
    else:
        st.info(empty_message)


def render_analysis(analysis: dict) -> None:

    requirements_tab, stories_tab, criteria_tab, issues_tab, questions_tab = st.tabs([
        "Requirements",
        "User Stories",
        "Acceptance Criteria",
        "Issues",
        "Clarification Questions"
    ])

    with requirements_tab:
        rows = []

        for requirement in analysis["requirements"]:
            rows.append({
                "ID": requirement["id"],
                "Type": requirement["type"].replace("_", " ").title(),
                "Requirement": requirement["statement"],
                "Origin": requirement["origin"].title(),
                "Suggested priority": (
                    requirement["suggested_priority"] or "Not specified"
                ).replace("_", " ").title(),
                "Source quote": requirement["source_quote"] or ""
            })

        display_table(rows, "No requirements identified.")

    with stories_tab:
        rows = []

        for story in analysis["user_stories"]:
            rows.append({
                "ID": story["id"],
                "Requirements": ", ".join(story["requirement_ids"]),
                "As a": story["role"],
                "I want": story["goal"],
                "So that": story["benefit"]
            })

        display_table(rows, "No user stories generated.")

    with criteria_tab:
        rows = []

        for story in analysis["user_stories"]:
            for criterion in story["acceptance_criteria"]:
                rows.append({
                    "ID": criterion["id"],
                    "User Story": story["id"],
                    "Given": criterion["given"],
                    "When": criterion["when"],
                    "Then": criterion["then"]
                })

        display_table(rows, "No acceptance criteria generated.")

    with issues_tab:
        rows = []

        for issue in analysis["issues"]:
            rows.append({
                "ID": issue["id"],
                "Type": issue["type"].replace("_", " ").title(),
                "Requirements": ", ".join(issue["requirement_ids"]),
                "Description": issue["description"]
            })

        display_table(rows, "No issues identified.")

    with questions_tab:
        rows = []

        for question in analysis["clarification_questions"]:
            rows.append({
                "ID": question["id"],
                "Issue": question["issue_id"],
                "Question": question["question"]
            })

        display_table(rows, "No clarification questions generated.")