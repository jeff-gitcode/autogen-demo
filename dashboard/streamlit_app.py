"""AutoGen Evidence & Visualization dashboard — visual evidence replay + live polling."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
import streamlit as st

BASE = ROOT / "evidence" / "runs"

st.set_page_config(page_title="AutoGen Evidence Dashboard", layout="wide")
st.title("AutoGen Evidence & Visualization")
st.markdown('<div data-testid="dashboard-ready"></div>', unsafe_allow_html=True)

from src.orchestration.approvals import ApprovalManager, GATES
if "approvals" not in st.session_state:
    st.session_state.approvals = ApprovalManager()
with st.sidebar.expander("Approval gates (G1–G4)"):
    for gate in GATES:
        if st.button(f"Approve {gate}"):
            st.session_state.approvals.grant(gate)
            st.success(f"{gate} granted")
        st.caption(f"status: {'granted' if st.session_state.approvals.granted(gate) else 'pending'}")

runs = sorted([p for p in BASE.glob("*") if p.is_dir()], key=lambda p: p.stat().st_mtime, reverse=True)
if not runs:
    st.info("No runs yet. Create one via POST /runs on the execution service.")
    st.stop()

run = st.sidebar.selectbox("Select run", [p.name for p in runs])
run_dir = BASE / run
events_path = run_dir / "events.jsonl"
events = [json.loads(l) for l in events_path.read_text().splitlines() if l.strip()] if events_path.exists() else []

agent_msgs = [e for e in events if e.get("event_type") == "agent_message"]
tool_events = [e for e in events if str(e.get("event_type", "")).startswith("tool_")]
tests_dir = run_dir / "tests"
test_files = sorted(p.name for p in tests_dir.glob("*")) if tests_dir.exists() else []
trace_ref = {}
trace_file = run_dir / "observability" / "trace-reference.json"
if trace_file.exists():
    trace_ref = json.loads(trace_file.read_text())

st.caption(f"Run **{run}** · path `{run_dir.relative_to(ROOT)}`")

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "Overview", "Conversations", "Timeline", "LLM Observability", "Test Evidence", "Video Evidence"
])

with tab1:
    cols = st.columns(6)
    cols[0].metric("Run ID", run)
    cols[1].metric("Events", len(events))
    cols[2].metric("Agent messages", len(agent_msgs))
    cols[3].metric("Tool calls", len(tool_events))
    cols[4].metric("Test files", len(test_files))
    cols[5].metric("Trace", "linked" if trace_ref else "not configured")
    st.subheader("Run summary")
    summary = {"run_id": run, "events": len(events), "agents": sorted({e.get('agent') for e in events if e.get('agent')}),
               "status": "completed" if any(e.get('event_type') == 'run_completed' for e in events) else "in progress"}
    st.json(summary)

with tab2:
    st.subheader("Agent collaboration")
    for e in events:
        et = e.get("event_type", "")
        agent = e.get("agent", "system")
        if et == "agent_message":
            with st.chat_message("assistant" if agent != "system" else "user"):
                st.caption(f"{agent} · {e.get('timestamp')} · agent_message")
                st.write(e.get("content", {}).get("content", ""))
        elif et.startswith("tool_"):
            with st.chat_message("assistant"):
                st.caption(f"{agent} · {e.get('timestamp')} · {et}")
                st.json(e.get("content", {}))

with tab3:
    st.subheader("Execution timeline")
    if events:
        df = pd.DataFrame([{
            "seq": e.get("sequence"), "timestamp": e.get("timestamp"),
            "agent": e.get("agent"), "event": e.get("event_type"), "status": e.get("status"),
        } for e in events])
        st.table(df)
        st.bar_chart(df.groupby("agent").size())
    else:
        st.info("No events yet.")

with tab4:
    st.subheader("LLM observability")
    if trace_ref:
        st.success(f"Langfuse trace: {trace_ref.get('trace_id')}")
        st.markdown(f"[Open Langfuse trace]({trace_ref.get('trace_url')})")
        st.json(trace_ref)
    else:
        st.warning("Langfuse trace link appears when LANGFUSE_HOST is configured.")
        st.write(f"Trace URL: {__import__('os').getenv('LANGFUSE_HOST') or 'not configured'}")

with tab5:
    st.subheader("Test evidence")
    st.write(f"Test directory: `{tests_dir.relative_to(ROOT)}`")
    for name in test_files:
        st.write(f"- {name}")
    out = tests_dir / "pytest-output.txt"
    if out.exists():
        st.code(out.read_text()[-1500:])

with tab6:
    st.subheader("Video evidence")
    videos = sorted((run_dir / "videos").glob("*")) if (run_dir / "videos").exists() else []
    st.write(f"Videos: {len(videos)}")
    for v in videos:
        st.caption(v.name)
        st.video(str(v))
    shots = sorted((run_dir / "screenshots").glob("*")) if (run_dir / "screenshots").exists() else []
    for s in shots:
        st.image(str(s), caption=s.name)
