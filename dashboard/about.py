"""Model card, scope and links."""
import streamlit as st
from dashboard.api_client import API
from dashboard.data import META
from dashboard.components import page_header, disclaimer

def render(online):
    page_header("About & API","Technical details, provenance and integration resources.")
    a,b=st.columns([3,2])
    with a:
        with st.container(border=True):
            st.subheader("AutoValue AI")
            st.write("End-to-end machine learning regression project developed by Arif Miah.")
            st.markdown("**Stack:** LightGBM · scikit-learn · FastAPI · Streamlit · Plotly")
            st.write(f"Model v{META['version']} · Dashboard v1.1.0")
            disclaimer()
            st.markdown(f"[Training dataset]({META['dataset']})")
            st.markdown("[GitHub](https://github.com/arif-miah-ai) · [LinkedIn](https://www.linkedin.com/in/arif-miahai/) · [Kaggle](https://www.kaggle.com/miadul)")
    with b:
        with st.container(border=True):
            st.subheader("API connection")
            if online: st.success("Model ready")
            else: st.warning("Backend unavailable")
            st.caption("Configured backend")
            st.code(API,language=None)
            st.link_button("Open Swagger documentation",API+"/docs",width="stretch")
            st.link_button("Open health endpoint",API+"/health",width="stretch")
    st.subheader("Supported API endpoints")
    st.table({"Method":["GET","GET","GET","POST","POST"],"Endpoint":["/health","/metadata","/schema","/predict","/predict/batch"],
              "Purpose":["Readiness","Model card","Input contract","Single estimate","Up to 100 estimates"]})
    st.subheader("Model limitations")
    for limitation in META["limitations"]: st.markdown("- "+limitation)
