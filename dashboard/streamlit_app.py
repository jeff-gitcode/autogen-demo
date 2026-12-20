"""Streamlit evidence dashboard (historical replay + live polling)."""

import json
from pathlib import Path

import streamlit as st

BASE = Path(__file__).resolve().parent.parent / "evidence" / "runs"

st.set_page_config(page_title="AutoGen Evidence Dashboard", layout="wide")
st.title("AutoGen Evidence & Visualization")

runs = sorted([p for p in BASE.glob("*") if p.is_dir()], key=lambda p: p.stat().st_mtime, reverse=True)
if not runs:
    st.info("No runs yet. Create one via POST /runs on the execution service.")
    st.stop()

run = st.sidebar.selectbox("Select run", [p.name for p in runs])
events_path = runs[[p.name for p in runs].index(run)] / "events.jsonl"
events = [json.loads(l) for l in events_path.read_text().splitlines()] if events_path.exists() else []

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "Overview", "Conversations", "Timeline", "LLM Observability", "Test Evidence", "Video Evidence"
])
with tab1:
    st.metric("Run ID", run)
    st.metric("Events", len(events))
    st.metric("Tool calls", sum(1 for e in events if e.get("event_type") == "tool"))
with tab2:
    for e in events:
        st.write(f"**{e.get('agent')}** · {e.get('event_type')} · {e.get('status')}")
        st.json(e.get("content", {}))
with tab3:
    for e in events:
        st.write(f"`{e.get('sequence')}` {e.get('timestamp')} — {e.get('agent')}/{e.get('event_type')}")
with tab4:
    st.write("Langfuse trace link appears when LANGFUSE_HOST is configured.")
    st.write(f"Trace URL: {__import__('os').getenv('LANGFUSE_HOST') or 'not configured'}")
with tab5:
    st.write("API, integration and browser test evidence is written to the run's tests/ folder.")
    st.code((runs[[p.name for p in runs].index(run)] / "tests").as_posix())
with tab6:
    videos = list((runs[[p.name for p in runs].index(run)] / "videos").glob("*"))
    st.write(f"Videos: {len(videos)}")
    for v in videos:
        st.video(str(v))
