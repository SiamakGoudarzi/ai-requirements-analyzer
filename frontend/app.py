import streamlit as st
from frontend.results import render_analysis

from frontend.api_client import (
    check_backend,
    analyze_requirements,
    BackendAPIError
)
from frontend.review import render_review
from frontend.requirement_editor import render_requirement_editor
from frontend.export import render_export


st.set_page_config(
    page_title="AI Requirements Analyzer",
    layout="wide"
)

st.title("AI Requirements Analyzer")

st.write(
    "Analyze business requirements and review "
    "the generated results."
)

st.sidebar.header("System status")
st.sidebar.button("Refresh status")

backend_available = check_backend()

if backend_available:
    st.sidebar.success("Backend online")
else:
    st.sidebar.error("Backend unavailable")

if "last_result" not in st.session_state:
    st.session_state.last_result = None

st.subheader("Business requirements")

st.caption(
    "Use sample requirements only. "
    "Do not enter confidential or personal data."
)

with st.form("analysis_form", enter_to_submit=False):

    requirements_text = st.text_area(
        "Requirements text",
        height=200,
        max_chars=5000,
        placeholder="Enter your business requirements here..."
    )

    submitted = st.form_submit_button(
        "Analyze requirements",
        type="primary",
        disabled=not backend_available
    )

if submitted:
    st.session_state.last_result = None

    if not requirements_text.strip():
        st.warning("Please enter your business requirements.")

    else:
        try:
            with st.spinner("Analyzing requirements..."):
                result = analyze_requirements(requirements_text)

            st.session_state.last_result = {
                "source_text": requirements_text,
                "response": result
            }

        except BackendAPIError as error:
            st.error(str(error))

if st.session_state.last_result is not None:

    saved_result = st.session_state.last_result
    result = saved_result["response"]
    analysis = result["analysis"]

    st.success("Analysis completed successfully.")

    st.subheader("Analysis results")
    st.caption(
    "AI-generated analysis. Review the results before approval."
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Requirements", len(analysis["requirements"]))
    col2.metric("User Stories", len(analysis["user_stories"]))
    col3.metric("Issues", len(analysis["issues"]))
    col4.metric("Questions", len(analysis["clarification_questions"]))

    with st.expander("Analyzed input"):
        st.text(saved_result["source_text"])

    render_analysis(analysis)

    with st.expander("Raw JSON"):
        st.json(analysis)

    render_requirement_editor(saved_result)

    render_review(saved_result)
    
    render_export(saved_result)
    
    usage = result.get("usage")

    if usage is not None:
        st.subheader("Token usage")

        input_col, output_col = st.columns(2)

        input_col.metric("Input tokens", usage["input_tokens"])
        output_col.metric("Output tokens", usage["output_tokens"])