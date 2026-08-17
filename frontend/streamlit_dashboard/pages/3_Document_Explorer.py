import streamlit as st

from utils import api_client

st.set_page_config(page_title="Document Explorer", page_icon="🔍", layout="wide")

if not api_client.is_authenticated():
    st.warning("Please log in from the home page first.")
    st.stop()

st.title("🔍 Document Explorer")

try:
    projects = api_client.get("/api/projects/")["results"]
except Exception as exc:
    st.error(f"Failed to load projects: {exc}")
    projects = []

if not projects:
    st.info("Create a project and upload documents first.")
    st.stop()

project_options = {p["name"]: p["id"] for p in projects}
selected_project_name = st.selectbox("Project", list(project_options.keys()))
project_id = project_options[selected_project_name]

try:
    docs = api_client.get("/api/documents/", params={"project": project_id})["results"]
except Exception as exc:
    st.error(f"Failed to load documents: {exc}")
    docs = []

if not docs:
    st.info("No documents in this project yet.")
    st.stop()

doc_options = {f"{d['original_filename']} ({d['status']})": d["id"] for d in docs}
selected_doc_label = st.selectbox("Document", list(doc_options.keys()))
doc_id = doc_options[selected_doc_label]

try:
    detail = api_client.get(f"/api/documents/{doc_id}/")
except Exception as exc:
    st.error(f"Failed to load document detail: {exc}")
    st.stop()

col1, col2, col3 = st.columns(3)
col1.metric("Status", detail["status"])
col2.metric("Classification", detail.get("classification_label") or "—")
col3.metric("Pages", detail.get("page_count") or "—")

tab_summary, tab_text, tab_entities, tab_search = st.tabs(
    ["📝 Summary", "📄 Full Text", "🧩 Entities", "🔎 Semantic Search"]
)

extracted = detail.get("extracted_text") or {}

with tab_summary:
    st.write(extracted.get("summary") or "_Not summarized yet — pipeline still processing._")

with tab_text:
    st.text_area("Extracted text", extracted.get("raw_text", ""), height=400)
    st.caption(f"OCR engine: {extracted.get('ocr_engine') or '—'}")

with tab_entities:
    entities = detail.get("entities", [])
    if entities:
        st.dataframe(
            [{"Label": e["label"], "Text": e["text"], "Confidence": e.get("confidence")} for e in entities],
            use_container_width=True,
        )
    else:
        st.info("No entities extracted yet.")

with tab_search:
    query = st.text_input("Search across this project's documents")
    if query and st.button("Search"):
        try:
            results = api_client.post(f"/api/projects/{project_id}/search/", json={"query": query, "top_k": 10})
            for r in results.get("results", []):
                with st.container(border=True):
                    st.caption(f"Document: {r['document_id']} · Score: {r['score']:.3f}")
                    st.write(r["chunk_text"])
        except Exception as exc:
            st.error(f"Search failed: {exc}")
