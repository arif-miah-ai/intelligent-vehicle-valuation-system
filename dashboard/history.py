"""Session-only valuation log. No external storage or sensitive account data."""
import json
import streamlit as st
from dashboard.components import page_header, history_rows, estimate_card
from dashboard.data import csv_bytes, HISTORY_LIMIT

def clear_history():
    st.session_state["valuation_history"]=[]

def render():
    page_header("Prediction history","Review and export individual estimates from this browser session.")
    items=st.session_state.get("valuation_history",[])
    if not items:
        st.info("No single or comparison estimates yet. Run a valuation to start your history.")
        return
    st.caption(f"Session only · Latest {HISTORY_LIMIT} successful single/comparison estimates retained. Batch and scenario reports are exported on their own pages.")
    sources=sorted({x["source"] for x in items})
    selected=st.multiselect("Filter by source",sources,default=sources,key="history_sources")
    filtered=[x for x in items if x["source"] in selected]
    st.dataframe(history_rows(filtered),hide_index=True,width="stretch")
    a,b,c=st.columns(3)
    a.download_button("Export history · CSV",csv_bytes(history_rows(filtered)),"valuation_history.csv","text/csv",disabled=not filtered,width="stretch")
    b.download_button("Export history · JSON",json.dumps(filtered,indent=2),"valuation_history.json","application/json",disabled=not filtered,width="stretch")
    with c:
        confirm=st.checkbox("Confirm clear",key="history_confirm")
        st.button("Clear history",on_click=clear_history,disabled=not confirm,width="stretch")
    if filtered:
        i=st.selectbox("Inspect estimate",list(range(len(filtered))),format_func=lambda i:f"{filtered[i]['timestamp']} · {filtered[i]['source']} · {filtered[i]['payload'].get('manufacturer') or 'Vehicle'}",key="history_inspect")
        estimate_card(filtered[i],"history_detail")
