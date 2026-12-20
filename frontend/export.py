import json
from copy import deepcopy

import streamlit as st
from frontend.excel_export import export_excel
from frontend.markdown_export import export_markdown


def build_export_data(saved_result: dict) -> dict:
    review = saved_result["review"]

    if review["status"] != "approved" or not review["approved_at"]:
        raise ValueError("Only approved analyses can be exported.")

    response = saved_result["response"]
    analysis = response["analysis"]
    edits = review.get("requirement_edits", {})

    reviewed_requirements = []

    for requirement in analysis["requirements"]:
        requirement_id = requirement["id"]
        edit = edits.get(requirement_id, {})

        reviewed_requirements.append({
            "id": requirement_id,
            "reviewed_statement": edit.get(
                "reviewed_statement",
                requirement["statement"]
            ),
            "reviewed_priority": edit.get(
                "reviewed_priority",
                requirement["suggested_priority"]
            ),
            "modified": requirement_id in edits
        })

    return {
        "schema_version": "1.0",
        "analysis_id": saved_result["review_id"],
        "source_text": saved_result["source_text"],
        "review": {
            "status": review["status"],
            "approved_at": review["approved_at"]
        },
        "original_analysis": deepcopy(analysis),
        "reviewed_requirements": reviewed_requirements,
        "token_usage": deepcopy(response.get("usage"))
    }


def export_json(export_data: dict) -> str:
    return json.dumps(
        export_data,
        indent=2,
        ensure_ascii=False
    )


def render_export(saved_result: dict) -> None:
    st.subheader("Export analysis")

    review = saved_result["review"]

    if review["status"] != "approved":
        st.info("Approve the analysis before exporting.")
        return

    export_data = build_export_data(saved_result)
    analysis_id = export_data["analysis_id"]

    json_col, excel_col, markdown_col = st.columns(3)

    with json_col:
        st.download_button(
            label="Download JSON",
            data=export_json(export_data),
            file_name=f"analysis-{analysis_id}.json",
            mime="application/json",
            key=f"export_json_{analysis_id}"
        )

    with excel_col:
        try:
            excel_data = export_excel(export_data)

        except ValueError as error:
            st.warning(
                f"{error} Please use the JSON export instead."
            )

        else:
            st.download_button(
                label="Download Excel",
                data=excel_data,
                file_name=f"analysis-{analysis_id}.xlsx",
                mime=(
                    "application/vnd.openxmlformats-"
                    "officedocument.spreadsheetml.sheet"
                ),
                key=f"export_excel_{analysis_id}"
            )
                
    with markdown_col:
        st.download_button(
            label="Download Markdown",
            data=export_markdown(export_data),
            file_name=f"analysis-{analysis_id}.md",
            mime="text/markdown",
            key=f"export_markdown_{analysis_id}"
        )