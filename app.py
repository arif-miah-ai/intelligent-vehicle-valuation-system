"""AutoValue AI V1.1 dashboard. The original FastAPI backend performs inference."""
import streamlit as st

st.set_page_config(page_title="AutoValue AI | Vehicle Intelligence",page_icon="🚘",layout="wide",initial_sidebar_state="expanded")

from dashboard import overview, estimator, batch_prediction, analytics, history, about
from dashboard.api_client import API, health
from dashboard.components import load_style

load_style()
if "av_page" not in st.session_state:
    st.session_state["av_page"]="Overview"

with st.sidebar:
    st.markdown("""<div class="av-brand"><div class="av-mark">AV</div><div><div class="av-brandname">AutoValue AI</div><div class="av-brandmeta">Vehicle intelligence</div></div></div>""",unsafe_allow_html=True)
    page=st.radio("Workspace",["Overview","Price estimator","Vehicle comparison","What-if analysis","Batch prediction",
                               "Model analytics","Prediction history","About & API"],key="av_page",label_visibility="collapsed")
    st.divider()
    online=health(API)
    st.markdown("**API connection**")
    if online:
        st.markdown("🟢 Ready · LightGBM")
    else:
        st.markdown("🟠 API unavailable")
    if st.button("Refresh connection",width="stretch"):
        health.clear()
        st.rerun()
    st.caption("Dashboard v1.1.0 · Model v1.0.0")

if page=="Overview":
    overview.render(online)
elif page=="Price estimator":
    estimator.single()
elif page=="Vehicle comparison":
    estimator.comparison()
elif page=="What-if analysis":
    estimator.what_if()
elif page=="Batch prediction":
    batch_prediction.render()
elif page=="Model analytics":
    analytics.render()
elif page=="Prediction history":
    history.render()
else:
    about.render(online)

st.divider()
st.caption("AutoValue AI · Developed by Arif Miah · Historical US listing data")
