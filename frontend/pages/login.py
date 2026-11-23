import streamlit as st

from api_client import APIError, login, register


st.title("Welcome to AQG")
st.write("Upload your learning material and turn it into a practice assessment.")

login_tab, register_tab = st.tabs(["Log in", "Create account"])

with login_tab:
    with st.form("login_form"):
        email = st.text_input("Email", key="login_email", autocomplete="email")
        password = st.text_input(
            "Password", type="password", key="login_password", autocomplete="current-password"
        )
        submitted = st.form_submit_button("Log in", type="primary", use_container_width=True)

    if submitted:
        if not email.strip() or not password:
            st.error("Enter your email and password.")
        else:
            try:
                result = login(email.strip(), password)
                st.session_state.access_token = result["access_token"]
                st.rerun()
            except APIError as exc:
                st.error(str(exc))

with register_tab:
    with st.form("register_form"):
        first_name = st.text_input("First name")
        last_name = st.text_input("Last name")
        new_email = st.text_input("Email", key="register_email", autocomplete="email")
        new_password = st.text_input(
            "Password", type="password", key="register_password", autocomplete="new-password"
        )
        submitted = st.form_submit_button("Create account", use_container_width=True)

    if submitted:
        if not all((first_name.strip(), last_name.strip(), new_email.strip(), new_password)):
            st.error("Complete all fields to create an account.")
        else:
            try:
                register(first_name.strip(), last_name.strip(), new_email.strip(), new_password)
                st.success("Account created. Log in with your email and password.")
            except APIError as exc:
                st.error(str(exc))
