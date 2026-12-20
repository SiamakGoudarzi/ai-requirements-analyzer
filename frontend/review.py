from datetime import datetime, timezone
from uuid import uuid4

import streamlit as st


def get_review(saved_result: dict) -> dict:
    if "review_id" not in saved_result:
        saved_result["review_id"] = str(uuid4())

    review = saved_result.setdefault(
        "review",
        {
            "status": "draft",
            "approved_at": None
        }
    )

    review.setdefault("requirement_edits", {})

    return review


def render_review(saved_result: dict) -> None:
    review = get_review(saved_result)

    review_id = saved_result["review_id"]
    confirmation_key = f"confirmed_{review_id}"

    st.subheader("Analyst review")

    if review["status"] == "approved":

        st.success("Analysis approved by the analyst.")

        st.caption(
            f"Approved at: {review['approved_at']}"
        )

        if st.button("Reopen review"):
            review["status"] = "draft"
            review["approved_at"] = None

            st.session_state.pop(confirmation_key, None)

            st.rerun()

    else:

        st.warning("Status: Draft - Review required")

        confirmed = st.checkbox(
            "I have reviewed the requirements, user stories, "
            "acceptance criteria, issues and clarification questions.",
            key=confirmation_key
        )

        if st.button(
            "Approve analysis",
            type="primary",
            disabled=not confirmed
        ):
            review["status"] = "approved"

            review["approved_at"] = datetime.now(
                timezone.utc
            ).isoformat(timespec="seconds")

            st.rerun()