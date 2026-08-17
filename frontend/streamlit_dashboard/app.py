import streamlit as st

from utils import api_client

st.set_page_config(page_title="AI Document Intelligence", page_icon="📄", layout="wide")


def render_login():
    st.title("📄 AI Document Intelligence Platform")
    st.caption("Enterprise document processing: OCR, classification, entity extraction, "
               "summarization, and RAG-powered chat over your document library.")

    tab_login, tab_register = st.tabs(["Log in", "Create account"])

    with tab_login:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in", use_container_width=True)
        if submitted:
            try:
                result = api_client.login(username, password)
                st.session_state["access_token"] = result["access"]
                st.session_state["refresh_token"] = result["refresh"]
                st.session_state["user"] = result["user"]
                st.rerun()
            except Exception as exc:
                st.error(f"Login failed: {exc}")

    with tab_register:
        with st.form("register_form"):
            r_username = st.text_input("Username", key="r_username")
            r_email = st.text_input("Email", key="r_email")
            r_first = st.text_input("First name", key="r_first")
            r_last = st.text_input("Last name", key="r_last")
            r_password = st.text_input("Password", type="password", key="r_password")
            r_submitted = st.form_submit_button("Create account", use_container_width=True)
        if r_submitted:
            try:
                api_client.register(r_username, r_email, r_password, r_first, r_last)
                st.success("Account created — you can now log in.")
            except Exception as exc:
                st.error(f"Registration failed: {exc}")


def render_home():
    user = st.session_state.get("user", {})
    st.title(f"Welcome back, {user.get('first_name') or user.get('username')} 👋")
    st.caption(f"Role: {user.get('role', 'analyst')} · Organization: {user.get('organization') or '—'}")

    st.markdown(
        """
        Use the sidebar to navigate:
        - **Projects** — create and manage document projects
        - **Upload Documents** — upload files and watch the processing pipeline
        - **Document Explorer** — browse extracted text, entities, and classifications
        - **Chat** — ask questions across a project's documents (RAG)
        - **Analytics** — platform-wide processing metrics
        """
    )

    if st.button("Log out"):
        for key in ("access_token", "refresh_token", "user"):
            st.session_state.pop(key, None)
        st.rerun()


if not api_client.is_authenticated():
    render_login()
else:
    render_home()
