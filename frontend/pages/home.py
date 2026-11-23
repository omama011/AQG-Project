import streamlit as st

from api_client import (
    APIError,
    delete_document,
    list_assessments,
    list_documents,
    upload_document,
)


st.title("Your learning workspace")
st.caption("Upload notes or course material, then generate a practice assessment.")
token = st.session_state.access_token

st.subheader("Upload a document")
with st.form("upload_form", clear_on_submit=True):
    uploaded_file = st.file_uploader("Choose a PDF, DOCX, or TXT file", type=["pdf", "docx", "txt"])
    upload_submitted = st.form_submit_button("Upload and process", type="primary")

if upload_submitted:
    if uploaded_file is None:
        st.warning("Choose a file to upload.")
    else:
        try:
            result = upload_document(token, uploaded_file)
            st.success(f"Uploaded {result['original_filename']}. Processing has started.")
        except APIError as exc:
            st.error(str(exc))

st.divider()
st.subheader("Your documents")


@st.fragment(run_every="4s")
def render_document_list():
    try:
        documents = list_documents(token)
    except APIError as exc:
        st.error(str(exc))
        return

    if not documents:
        st.info("No documents yet. Upload a file above to get started.")
        return

    ready = sum(doc.get("processing_status") == "completed" for doc in documents)
    in_progress = sum(doc.get("processing_status") in {"pending", "processing"} for doc in documents)
    failed = sum(doc.get("processing_status") == "failed" for doc in documents)
    metric_cols = st.columns(3)
    metric_cols[0].metric("Ready", ready)
    metric_cols[1].metric("Processing", in_progress)
    metric_cols[2].metric("Failed", failed)

    if in_progress:
        st.caption("Document statuses refresh automatically while files are processing.")

    for document in documents:
        status = document.get("processing_status", "unknown")
        status_icon = {
            "completed": "✅",
            "processing": "⏳",
            "pending": "◷",
            "failed": "⚠️",
        }.get(status, "•")
        with st.expander(f"{status_icon} {document['filename']} · {status.title()}"):
            st.caption(
                f"{document['file_type'].upper()} · {document['file_size'] / 1024:.0f} KB"
            )
            if document.get("processing_error"):
                st.error(document["processing_error"])
            if st.button("Delete document", key=f"delete_{document['file_id']}"):
                try:
                    delete_document(token, document["file_id"])
                    st.success("Document deleted.")
                    st.rerun()
                except APIError as exc:
                    st.error(str(exc))


render_document_list()

st.divider()
st.subheader("Recent assessments")
st.page_link(
    "pages/generate_assessment.py",
    label="Generate an assessment",
    icon="✨",
)

try:
    assessment_history = list_assessments(token, limit=5, offset=0)
    recent_assessments = assessment_history.get("items", [])
    if not recent_assessments:
        st.info("Your generated assessments will appear here.")
    else:
        for assessment in recent_assessments:
            columns = st.columns([4, 2, 1])
            columns[0].write(
                f"**#{assessment['assessment_id']} · "
                f"{assessment['assessment_type'].title()}** · "
                f"{assessment['question_count']} questions"
            )
            columns[1].caption(assessment["status"].title())
            if columns[2].button("Open", key=f"open_assessment_{assessment['assessment_id']}"):
                st.session_state.selected_assessment_id = assessment["assessment_id"]
                st.switch_page("pages/assessments.py")
except APIError as exc:
    st.error(str(exc))
