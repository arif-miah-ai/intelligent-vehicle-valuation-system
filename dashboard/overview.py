"""Overview and entry points."""
import streamlit as st
import plotly.express as px
from dashboard.data import META, money, load_report
from dashboard.components import chart, disclaimer, history_rows, estimate_card, BLUE

def render(online):
    st.markdown("""<div class="av-hero"><div class="av-eyebrow">AutoValue AI · Vehicle intelligence</div><h2>Vehicle valuation, made practical.</h2><p>Estimate historical US vehicle asking prices, compare vehicles, and explore how specifications influence the model.</p></div>""",unsafe_allow_html=True)
    a,b,c,d=st.columns(4)
    stats=META["test_metrics"]
    a.metric("Training vehicles",f"{META['training_rows']:,}")
    b.metric("Held-out test vehicles",f"{META['test_rows']:,}")
    c.metric("Test R²",f"{stats['r2']:.4f}")
    d.metric("Test MAE",money(stats["mae"]))
    st.caption("Model v1.0.0 · Independent grouped test set · R² is not percentage accuracy.")
    a,b=st.columns([3,2])
    with a:
        st.subheader("Model performance")
        with st.container(border=True):
            data=load_report("validation_comparison.csv").sort_values("mae",ascending=False)
            fig=px.bar(data,x="mae",y="model",orientation="h",color_discrete_sequence=[BLUE],
                       labels={"mae":"Validation MAE (USD)","model":""},text_auto="$,.0f")
            fig.update_traces(textposition="inside",hovertemplate="%{y}<br>MAE: $%{x:,.2f}<extra></extra>")
            chart(fig,"overview_models",height=300)
            st.caption("Validation results used during model selection. Lower error is better.")
    with b:
        st.subheader("Latest activity")
        items=st.session_state.get("valuation_history",[])
        if items:
            estimate_card(items[0],"overview")
        else:
            with st.container(border=True):
                st.write("No estimates in this session.")
                st.caption("Start with a vehicle estimate, try a comparison, or upload a CSV.")
                st.button("Estimate a vehicle",type="primary",width="stretch",
                          on_click=lambda: st.session_state.update({"av_page":"Price estimator"}))
                st.button("Compare vehicles",width="stretch",
                          on_click=lambda: st.session_state.update({"av_page":"Vehicle comparison"}))
    disclaimer()
    if not online:
        st.warning("Live predictions are unavailable until the API is ready. Saved evaluation analytics remain accessible.")
