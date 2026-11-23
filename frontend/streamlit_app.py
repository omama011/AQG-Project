import streamlit as st


st.set_page_config(
    page_title="AQG | Assessment Generator",
    page_icon="📘",
    layout="wide",
)

if "access_token" not in st.session_state:
    st.session_state.access_token = None

if st.session_state.access_token:
    with st.sidebar:
        st.caption("Signed in to AQG")
        if st.button("Log out", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    pages = {
        "Workspace": [
            st.Page("pages/home.py", title="Home", icon="🏠", default=True),
            st.Page("pages/generate_assessment.py", title="Generate assessment", icon="✨"),
            st.Page("pages/assessments.py", title="My assessments", icon="📚"),
        ]
    }
else:
    pages = [st.Page("pages/login.py", title="Log in", icon="🔐", default=True)]

page = st.navigation(pages, position="sidebar")
page.run()
