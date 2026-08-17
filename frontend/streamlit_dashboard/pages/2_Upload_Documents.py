import time

import streamlit as st

from utils import api_client

st.set_page_config(page_title="Upload Documents", page_icon="⬆️", layout="wide")

if not api_client.is_authenticated():
    st.warning("Please log in from the home page first.")
    st.stop()

st.title("⬆️ Upload Documents")

try:
    projects = api_client.get("/api/projects/")["results"]
except Exception as exc:
    st.error(f"Failed to load projects: {exc}")
    projects = []

if not projects:
    st.info("Create a project first on the Projects page.")
    st.stop()

project_options = {p["name"]: p["id"] for p in projects}
selected_project_name = st.selectbox("Target project", list(project_options.keys()))
project_id = project_options[selected_project_name]

uploaded_files = st.file_uploader(
    "Drop PDFs, images, DOCX, or TXT files",
    type=["pdf", "png", "jpg", "jpeg", "tiff", "docx", "txt"],
    accept_multiple_files=True,
)

if uploaded_files and st.button("Upload & process", type="primary"):
    progress = st.progress(0.0, text="Uploading...")
    for i, uploaded_file in enumerate(uploaded_files):
        try:
            api_client.post(
                "/api/documents/",
                data={"project": project_id},
                files={"file": (uploaded_file.name, uploaded_file.getvalue())},
            )
        except Exception as exc:
            st.error(f"Failed to upload {uploaded_file.name}: {exc}")
        progress.progress((i + 1) / len(uploaded_files), text=f"Uploaded {uploaded_file.name}")
    st.success("Upload complete. Documents are now processing asynchronously — check "
               "Document Explorer for live status.")
    time.sleep(1)
    st.rerun()

st.divider()
st.subheader("Recent uploads in this project")
try:
    docs = api_client.get("/api/documents/", params={"project": project_id})["results"]
except Exception as exc:
    st.error(f"Failed to load documents: {exc}")
    docs = []

status_emoji = {
    "uploaded": "⏳", "scanning": "🛡️", "queued": "⏳", "extracting": "🔎",
    "chunking": "✂️", "embedding": "🧬", "classifying": "🏷️",
    "extracting_entities": "🧩", "summarizing": "📝", "ready": "✅", "failed": "❌",
}

for doc in docs:
    emoji = status_emoji.get(doc["status"], "•")
    st.write(f"{emoji} **{doc['original_filename']}** — {doc['status']}"
             + (f" ({doc['classification_label']})" if doc.get("classification_label") else ""))
