"""Interactive charts backed by actual training/evaluation artifacts."""
import pandas as pd
import streamlit as st
import plotly.express as px
from dashboard.data import META, ROOT, load_report, money, FEATURE_LABELS, csv_bytes
from dashboard.components import page_header, chart, BLUE, TEAL

def render():
    page_header("Model analytics","Measured V1 performance, validation comparisons and held-out feature importance.")
    s=META["test_metrics"]
    a,b,c,d=st.columns(4)
    a.metric("Test MAE",money(s["mae"]))
    b.metric("Test RMSE",money(s["rmse"]))
    c.metric("Test R²",f"{s['r2']:.4f}")
    d.metric("Test MAPE",f"{s['mape_pct']:.2f}%")
    st.caption(f"{META['test_rows']:,} held-out rows · {META['training_rows']:,} final training rows · {s['mae_improvement_vs_baseline_pct']:.2f}% lower MAE than the test median baseline.")
    model_tab,importance_tab,error_tab,diagnostics_tab=st.tabs(["Validation","Feature importance","Test error segments","Diagnostics"])
    with model_tab:
        data=load_report("validation_comparison.csv")
        metrics={"MAE (USD)":"mae","RMSE (USD)":"rmse","R²":"r2","MAPE (%)":"mape_pct"}
        metric=st.selectbox("Validation metric",list(metrics),key="analytics_metric")
        f=metrics[metric]
        lower=f!="r2"
        data=data.sort_values(f,ascending=not lower)
        fig=px.bar(data,x=f,y="model",orientation="h",labels={f:metric,"model":""},color_discrete_sequence=[BLUE])
        chart(fig,"analytics_validation")
        st.caption("Lower is better for MAE, RMSE and MAPE; higher is better for R². These are validation metrics, not the final held-out test results.")
        st.dataframe(data[["model","mae","rmse","r2","mape_pct"]],hide_index=True,width="stretch")
        st.download_button("Download validation metrics",csv_bytes(data),"validation_metrics.csv","text/csv")
    with importance_tab:
        imp=load_report("permutation_importance.csv")
        top=st.slider("Number of features",3,len(imp),min(10,len(imp)),key="feature_top")
        imp=imp.sort_values("importance_usd",ascending=False).head(top).sort_values("importance_usd")
        imp["label"]=imp["feature"].map(lambda v: FEATURE_LABELS.get(v,str(v).replace("_"," ").title()))
        fig=px.bar(imp,x="importance_usd",y="label",orientation="h",error_x="std",labels={"importance_usd":"Increase in MAE (USD)","label":""},color_discrete_sequence=[TEAL])
        chart(fig,"analytics_importance",height=390)
        st.caption("Permutation importance from the saved evaluation artifact. It measures model sensitivity to shuffling a feature, not causal importance.")
        with st.expander("Saved global SHAP explanation"):
            st.image(str(ROOT/"results/shap_importance.png"),width="stretch")
    with error_tab:
        bands=load_report("test_price_band_metrics.csv")
        fig=px.bar(bands,x="price_band",y="mae",labels={"price_band":"Actual price band","mae":"MAE (USD)"},hover_data=["n","bias_actual_minus_pred"],color_discrete_sequence=[BLUE])
        chart(fig,"analytics_bands")
        st.caption("Error varies substantially across vehicle price segments. Actual price bands are retrospective evaluation groups.")
        st.dataframe(bands,hide_index=True,width="stretch")
        seg=load_report("test_segment_metrics.csv")
        if "feature" in seg and "mae" in seg:
            feature=st.selectbox("Segment feature",sorted(seg["feature"].unique()),key="analytics_segment")
            sub=seg[seg["feature"]==feature].sort_values("mae",ascending=False)
            st.dataframe(sub,hide_index=True,width="stretch")
        else:
            st.dataframe(seg,hide_index=True,width="stretch")
        st.download_button("Download segment metrics",csv_bytes(seg),"test_segment_metrics.csv","text/csv")
    with diagnostics_tab:
        st.image(str(ROOT/"results/test_diagnostics.png"),width="stretch")
        st.write(f"Negative predictions in original held-out test: {s['negative_prediction_count']}. The API rejects nonpositive estimates.")
        for limitation in META["limitations"]: st.markdown("- "+limitation)
        st.markdown("- CatBoost failed during V1 candidate evaluation because of a cloning incompatibility.")
        st.markdown(f"[Dataset & provenance]({META['dataset']})")
