import pandas as pd
import plotly.express as px
import streamlit as st

from utils import api_client

st.set_page_config(page_title="Analytics", page_icon="📊", layout="wide")

if not api_client.is_authenticated():
    st.warning("Please log in from the home page first.")
    st.stop()

st.title("📊 Analytics")

try:
    data = api_client.get("/api/analytics/overview/")
except Exception as exc:
    st.error(f"Failed to load analytics: {exc}")
    st.stop()

col1, col2, col3 = st.columns(3)
col1.metric("Projects", data["total_projects"])
col2.metric("Documents", data["total_documents"])
avg_time = data.get("avg_processing_time_seconds")
col3.metric("Avg. processing time", f"{avg_time:.1f}s" if avg_time else "—")

st.divider()

col_a, col_b = st.columns(2)

with col_a:
    st.subheader("Status breakdown")
    status_df = pd.DataFrame(data["status_breakdown"])
    if not status_df.empty:
        fig = px.pie(status_df, names="status", values="count", hole=0.4)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No documents processed yet.")

with col_b:
    st.subheader("Classification mix")
    class_df = pd.DataFrame(data["classification_breakdown"])
    if not class_df.empty:
        fig = px.bar(class_df, x="classification_label", y="count")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No classified documents yet.")

st.subheader("Uploads over time")
daily_df = pd.DataFrame(data["daily_uploads"])
if not daily_df.empty:
    fig = px.line(daily_df, x="day", y="count", markers=True)
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No uploads yet.")
