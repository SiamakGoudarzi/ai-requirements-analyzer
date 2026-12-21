import streamlit as st

from frontend.review import get_review


PRIORITIES = {
    "not_specified": "Not specified",
    "must_have": "Must have",
    "should_have": "Should have",
    "could_have": "Could have",
    "wont_have": "Won't have"
}


def render_requirement_editor(saved_result: dict) -> None:
    review = get_review(saved_result)
    review_id = saved_result["review_id"]
    edits = review["requirement_edits"]

    requirements = saved_result["response"]["analysis"]["requirements"]

    st.subheader("Requirement review")

    if not requirements:
        st.info("No requirements available for review.")
        return

    if review["status"] == "approved":
        st.info("Reopen the review to edit requirements.")

    else:
        requirements_by_id = {
            requirement["id"]: requirement
            for requirement in requirements
        }

        selected_id = st.selectbox(
            "Select requirement",
            options=list(requirements_by_id),
            key=f"selected_requirement_{review_id}"
        )

        requirement = requirements_by_id[selected_id]
        current_edit = edits.get(selected_id, {})

        st.caption("Original requirement")
        st.text(requirement["statement"])

        st.caption(
            "AI-suggested priority: "
            + PRIORITIES[
                requirement["suggested_priority"] or "not_specified"
            ]
        )

        statement = current_edit.get(
            "reviewed_statement",
            requirement["statement"]
        )

        priority = current_edit.get(
            "reviewed_priority",
            requirement["suggested_priority"]
        )

        priority_options = list(PRIORITIES)
        editor_key = f"{review_id}_{selected_id}"

        with st.form(f"edit_requirement_{editor_key}"):

            reviewed_statement = st.text_area(
                "Reviewed requirement",
                value=statement,
                height=120,
                key=f"statement_{editor_key}"
)

            reviewed_priority = st.selectbox(
                "Reviewed priority",
                options=priority_options,
                index=priority_options.index(
                    priority or "not_specified"
                ),
                format_func=lambda value: PRIORITIES[value],
                 key=f"priority_{editor_key}"
        )

            submitted = st.form_submit_button(
                "Save changes",
                type="primary"
            )

        if submitted:
            if not reviewed_statement.strip():
                st.error("Requirement text must not be blank.")

            else:
                new_priority = (
                    None
                    if reviewed_priority == "not_specified"
                    else reviewed_priority
                )

                if (
                    reviewed_statement == statement
                    and new_priority == priority
                ):
                    st.info("No changes to save.")

                else:
                    if (
                        reviewed_statement == requirement["statement"]
                        and new_priority == requirement["suggested_priority"]
                    ):
                        edits.pop(selected_id, None)

                    else:
                        edits[selected_id] = {
                            "reviewed_statement": reviewed_statement,
                            "reviewed_priority": new_priority
                        }

                    review["status"] = "draft"
                    review["approved_at"] = None

                    st.session_state[
                        f"confirmed_{review_id}"
                    ] = False

                    st.success("Requirement changes saved.")

        st.caption(
            "Save your changes before approving the analysis."
        )

    if edits:
        st.write("Modified requirements")

        rows = []

        for requirement in requirements:
            requirement_id = requirement["id"]

            if requirement_id not in edits:
                continue

            edit = edits[requirement_id]

            rows.append({
                "ID": requirement_id,
                "Original requirement": requirement["statement"],
                "Reviewed requirement": edit["reviewed_statement"],
                "Suggested priority": PRIORITIES[
                    requirement["suggested_priority"] or "not_specified"
                ],
                "Reviewed priority": PRIORITIES[
                    edit["reviewed_priority"] or "not_specified"
                ]
            })

        st.dataframe(
            rows,
            hide_index=True,
            width="stretch"
        )

        if review["status"] == "draft":
            st.warning(
                "Check related user stories and acceptance criteria "
                "before approving the analysis."
            )