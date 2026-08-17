import streamlit as st

from utils import api_client

st.set_page_config(page_title="Projects", page_icon="🗂️", layout="wide")

if not api_client.is_authenticated():
    st.warning("Please log in from the home page first.")
    st.stop()

st.title("🗂️ Projects")

with st.expander("➕ Create a new project"):
    with st.form("create_project"):
        name = st.text_input("Project name")
        description = st.text_area("Description")
        submitted = st.form_submit_button("Create")
    if submitted and name:
        try:
            api_client.post("/api/projects/", json={"name": name, "description": description})
            st.success(f"Project '{name}' created.")
            st.rerun()
        except Exception as exc:
            st.error(f"Failed to create project: {exc}")

st.subheader("Your projects")
try:
    projects = api_client.get("/api/projects/")["results"]
except Exception as exc:
    st.error(f"Failed to load projects: {exc}")
    projects = []

if not projects:
    st.info("No projects yet — create one above.")
else:
    for project in projects:
        with st.container(border=True):
            col1, col2, col3 = st.columns([3, 1, 1])
            col1.markdown(f"**{project['name']}**  \n{project.get('description') or '_No description_'}")
            col2.metric("Documents", project.get("document_count", 0))
            col3.caption(f"Owner: {project['owner_username']}")
