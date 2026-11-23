import streamlit as st

from api_client import APIError, get_assessment, list_assessments


st.title("My assessments")
token = st.session_state.access_token

toast = st.session_state.pop("assessment_toast", None)
if toast:
    st.success(toast)

try:
    history = list_assessments(token, limit=100, offset=0)
except APIError as exc:
    st.error(str(exc))
    st.stop()

items = history.get("items", [])
st.caption(f"{history.get('total', len(items))} assessment(s) in your history")

if not items:
    st.info("No assessments yet. Generate one from your processed documents.")
    st.page_link("pages/generate_assessment.py", label="Generate an assessment", icon="✨")
    st.stop()

selected_id = st.session_state.get("selected_assessment_id")
item_ids = [item["assessment_id"] for item in items]
if selected_id not in item_ids:
    selected_id = item_ids[0]
selected_index = item_ids.index(selected_id)

labels = {
    item["assessment_id"]: (
        f"#{item['assessment_id']} · {item['assessment_type'].title()} · "
        f"{item['question_count']} questions · {item['status'].title()}"
    )
    for item in items
}
selected_id = st.selectbox(
    "Select an assessment",
    options=item_ids,
    index=selected_index,
    format_func=lambda assessment_id: labels[assessment_id],
)
st.session_state.selected_assessment_id = selected_id


def render_assessment(assessment: dict):
    status = assessment["status"]
    if status in {"pending", "processing"}:
        st.info(f"Generation status: {status.title()}. This page refreshes automatically.")
        st.caption("Question generation can take a little while. You can leave this page and return later.")
        return False
    if status == "failed":
        st.error(assessment.get("error_message") or "Assessment generation failed.")
        return True

    st.success("Assessment ready")
    st.caption(
        f"{assessment['assessment_type'].title()} · "
        f"{assessment['question_count']} questions"
    )
    for index, question in enumerate(assessment.get("questions", []), start=1):
        with st.expander(f"Question {index}: {question['question_text']}", expanded=index == 1):
            options = question.get("options", [])
            if options:
                for option in options:
                    marker = "✅" if option["is_correct"] else "○"
                    st.write(f"{marker} {option['option_text']}")
            if question.get("correct_answer"):
                st.markdown("**Reference answer**")
                st.write(question["correct_answer"])
            if question.get("explanation"):
                st.markdown("**Explanation**")
                st.write(question["explanation"])
    return True


try:
    initial_assessment = get_assessment(token, selected_id)
except APIError as exc:
    st.error(str(exc))
    st.stop()

if initial_assessment["status"] in {"pending", "processing"}:
    @st.fragment(run_every="3s")
    def poll_assessment():
        try:
            assessment = get_assessment(token, selected_id)
            terminal = render_assessment(assessment)
            if terminal:
                # Re-run the full page so this assessment no longer polls.
                st.rerun()
        except APIError as exc:
            st.error(str(exc))

    poll_assessment()
else:
    render_assessment(initial_assessment)
