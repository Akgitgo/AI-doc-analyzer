import streamlit as st

from utils import api_client

st.set_page_config(page_title="Chat", page_icon="💬", layout="wide")

if not api_client.is_authenticated():
    st.warning("Please log in from the home page first.")
    st.stop()

st.title("💬 Chat with your documents")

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

session_key = f"chat_session_{project_id}"
history_key = f"chat_history_{project_id}"

if session_key not in st.session_state:
    try:
        session = api_client.post("/api/chat-sessions/", json={"project": project_id})
        st.session_state[session_key] = session["id"]
        st.session_state[history_key] = []
    except Exception as exc:
        st.error(f"Failed to start chat session: {exc}")
        st.stop()

for turn in st.session_state.get(history_key, []):
    with st.chat_message(turn["role"]):
        st.write(turn["content"])
        if turn.get("sources"):
            with st.expander("Sources"):
                for s in turn["sources"]:
                    st.caption(f"Document {s['document_id']} · score {s['score']:.3f}")
                    st.write(s["chunk_text"])

query = st.chat_input("Ask a question about this project's documents...")
if query:
    st.session_state[history_key].append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.write(query)

    with st.chat_message("assistant"):
        with st.spinner("Retrieving relevant passages and generating an answer..."):
            try:
                result = api_client.post(
                    f"/api/chat-sessions/{st.session_state[session_key]}/message/",
                    json={"query": query, "top_k": 5},
                )
                st.write(result["answer"])
                if result.get("sources"):
                    with st.expander("Sources"):
                        for s in result["sources"]:
                            st.caption(f"Document {s['document_id']} · score {s['score']:.3f}")
                            st.write(s["chunk_text"])
                st.session_state[history_key].append(
                    {"role": "assistant", "content": result["answer"], "sources": result.get("sources")}
                )
            except Exception as exc:
                st.error(f"Chat failed: {exc}")
