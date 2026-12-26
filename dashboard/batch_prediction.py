"""CSV upload, validation and batch inference."""
from io import BytesIO
import hashlib
import pandas as pd
import streamlit as st
import plotly.express as px
from dashboard.api_client import request
from dashboard.data import SAMPLE, csv_payloads, batch_table, csv_bytes, money
from dashboard.components import page_header, chart, disclaimer, BLUE

def render():
    page_header("Batch prediction","Upload up to 100 US vehicle records. Validate inputs, run the model, and download a report.")
    st.download_button("Download vehicle CSV template",csv_bytes(pd.DataFrame([SAMPLE])),"vehicle_template.csv","text/csv")
    uploaded=st.file_uploader("Upload vehicles CSV",type=["csv"],key="batch_upload")
    if uploaded is None:
        st.info("Choose a CSV file with year and odometer columns. Other supported vehicle fields are optional.");return
    try:
        content=uploaded.getvalue()
        file_id=hashlib.sha256(content).hexdigest()
        frame=pd.read_csv(BytesIO(content),nrows=101,dtype=str)
        payloads,local_errors,positions=csv_payloads(frame)
    except (ValueError,TypeError,pd.errors.ParserError,UnicodeError) as exc:
        st.error(f"Cannot read CSV: {exc}");return
    a,b,c=st.columns(3)
    a.metric("Uploaded rows",len(frame)); b.metric("Valid rows",len(payloads)); c.metric("Invalid rows",len(local_errors))
    with st.expander("Input preview",expanded=True):
        st.dataframe(frame,hide_index=True,width="stretch")
    if local_errors:
        st.warning("Invalid rows will not be sent to the API. They remain in the downloadable report.")
        st.dataframe(pd.DataFrame(local_errors),hide_index=True,width="stretch")
    if st.button("Run batch prediction",type="primary",disabled=not payloads):
        with st.spinner("Requesting estimates…"):
            result,error=request("POST","/predict/batch",{"items":payloads})
        if error:
            st.session_state["batch_last"]={"file_id":file_id,"error":error}
        else:
            report=pd.DataFrame.from_records(batch_table(result,payloads,positions).to_dict("records")+local_errors).sort_values("row")
            st.session_state["batch_last"]={"file_id":file_id,"report":report,"error":None}
    if not payloads:
        st.download_button("Download validation report",csv_bytes(pd.DataFrame(local_errors)),"batch_validation.csv","text/csv")
        return
    last=st.session_state.get("batch_last",{})
    if last.get("file_id")!=file_id:
        return
    if last.get("error"):
        st.error(last["error"]);return
    report=last["report"]
    valid=report.dropna(subset=["estimated_usd"])
    st.subheader("Results")
    a,b,c=st.columns(3)
    a.metric("Successful estimates",len(valid))
    b.metric("Rows without estimates",len(report)-len(valid))
    c.metric("Median estimated price",money(valid["estimated_usd"].median()) if not valid.empty else "—")
    if not valid.empty:
        fig=px.histogram(valid,x="estimated_usd",nbins=min(15,len(valid)),labels={"estimated_usd":"Estimated price (USD)"},color_discrete_sequence=[BLUE])
        chart(fig,"batch_distribution")
    st.dataframe(report,hide_index=True,width="stretch")
    st.download_button("Download complete report · CSV",csv_bytes(report),"autovalue_batch_results.csv","text/csv",type="primary")
    disclaimer()
