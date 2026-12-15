"""Streamlit dashboard for AMANAH (optional: pip install streamlit)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from models.vulnerability_model import assess, load_rows  # noqa: E402

try:
    import streamlit as st
except ImportError:
    raise SystemExit("Install Streamlit first: pip install streamlit")

st.title("AMANAH — Humanitarian Needs Assessment")
st.caption("Synthetic illustrative data. Not for real aid decisions.")
results = assess(load_rows())
st.dataframe([{
    "Community": r["community"], "Region": r["region"], "Score": r["score"],
    "Priority": r["level"], "Urgent needs": ", ".join(r["needs"]),
} for r in results])
st.bar_chart({r["community"]: r["score"] for r in results})
