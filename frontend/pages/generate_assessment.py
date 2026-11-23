import streamlit as st

from api_client import APIError, generate_assessment, list_documents


st.title("Generate an assessment")
st.write("Choose one or more processed documents and your question format.")
token = st.session_state.access_token

try:
    documents = list_documents(token)
except APIError as exc:
    st.error(str(exc))
    st.stop()

ready_documents = [doc for doc in documents if doc.get("processing_status") == "completed"]
if not ready_documents:
    st.info("You need at least one processed document before generating an assessment.")
    st.page_link("pages/home.py", label="Go to your documents", icon="📄")
    st.stop()

document_by_label = {
    f"{doc['filename']} (#{doc['file_id']})": doc for doc in ready_documents
}

with st.form("generate_assessment_form"):
    selected_labels = st.multiselect("Source documents", list(document_by_label))
    question_type = st.selectbox(
        "Question type",
        options=["mcq", "subjective"],
        format_func=lambda value: "Multiple choice" if value == "mcq" else "Subjective",
    )
    num_questions = st.number_input("Number of questions", min_value=1, max_value=30, value=5)
    submitted = st.form_submit_button("Generate assessment", type="primary")

if submitted:
    if not selected_labels:
        st.warning("Select at least one source document.")
    else:
        selected_ids = [document_by_label[label]["file_id"] for label in selected_labels]
        try:
            result = generate_assessment(
                token=token,
                file_ids=selected_ids,
                question_type=question_type,
                num_questions=int(num_questions),
            )
            st.session_state.selected_assessment_id = result["assessment_id"]
            st.session_state.assessment_toast = "Assessment created. Generation is running in the background."
            st.switch_page("pages/assessments.py")
        except APIError as exc:
            st.error(str(exc))
