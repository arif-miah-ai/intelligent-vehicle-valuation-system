"""Single vehicle estimate, comparison, and sensitivity analysis."""
import streamlit as st
import pandas as pd
import plotly.express as px
from dashboard.api_client import request
from dashboard.data import DEFAULT, EMPTY, SAMPLE, money, vehicle_name, batch_table, scenarios, csv_bytes
from dashboard.components import page_header, vehicle_fields, set_vehicle, estimate_card, history_add, chart, disclaimer, BLUE

def single():
    page_header("Price estimator","Enter vehicle specifications and request an estimate from the LightGBM inference API.")
    form_col,result_col=st.columns([3,2])
    with form_col:
        a,b,c=st.columns(3)
        a.button("Load demo",on_click=set_vehicle,args=("single",DEFAULT),width="stretch")
        b.button("Load smoke test",on_click=set_vehicle,args=("single",SAMPLE),width="stretch")
        c.button("Reset",on_click=set_vehicle,args=("single",EMPTY),width="stretch")
        with st.form("single_estimate"):
            st.subheader("Vehicle specifications")
            payload=vehicle_fields("single")
            submit=st.form_submit_button("Estimate asking price",type="primary",width="stretch")
        if submit:
            with st.spinner("Requesting model estimate…"):
                result,error=request("POST","/predict",payload)
            st.session_state["single_error"]=error
            if not error:
                st.session_state["single_last"]=history_add(payload,result)
            else:
                st.session_state.pop("single_last",None)
    with result_col:
        if st.session_state.get("single_error"):
            st.error(st.session_state["single_error"])
        if st.session_state.get("single_last"):
            estimate_card(st.session_state["single_last"])
        elif not st.session_state.get("single_error"):
            with st.container(border=True):
                st.subheader("Your estimate")
                st.caption("Submit the vehicle form to see its estimated asking price, model version and any API warnings.")
                disclaimer()

def comparison():
    page_header("Vehicle comparison","Compare two or three vehicles using a single batch request to the same model.")
    n=st.radio("Number of vehicles",[2,3],horizontal=True,key="compare_count")
    defaults=[DEFAULT,{**DEFAULT,"manufacturer":"toyota","model":"tacoma","year":2016,"odometer":90000},
              {**DEFAULT,"manufacturer":"chevrolet","model":"silverado 1500","year":2018,"odometer":75000}]
    with st.form("compare"):
        col=st.columns(n)
        payloads=[]
        for i,c in enumerate(col):
            with c:
                st.subheader(f"Vehicle {i+1}")
                payloads.append(vehicle_fields(f"compare_{i}",defaults[i]))
        submit=st.form_submit_button("Compare estimated prices",type="primary",width="stretch")
    if submit:
        with st.spinner("Estimating vehicles…"):
            result,error=request("POST","/predict/batch",{"items":payloads})
        st.session_state["comparison_last"]={"result":result,"error":error,"payloads":payloads}
        if not error:
            for row in result["results"]:
                if row.get("prediction"):
                    history_add(payloads[row["index"]],row["prediction"],"Comparison")
    last=st.session_state.get("comparison_last")
    if last and last["error"]:
        st.error(last["error"])
    elif last:
        submitted=last["payloads"]
        report=batch_table(last["result"],submitted)
        st.subheader("Last submitted comparison")
        cards=st.columns(len(submitted))
        for i,row in enumerate(last["result"]["results"]):
            with cards[i]:
                with st.container(border=True):
                    st.caption(f"Vehicle {row['index']+1}")
                    st.write(vehicle_name(submitted[row["index"]]))
                    if row["prediction"]:
                        st.metric("Estimated asking price",money(row["prediction"]["predicted_price_usd"]))
                        for warning in row["prediction"].get("warnings",[]): st.warning(warning)
                    else:
                        st.error(row["error"] or "No price returned.")
        valid=report.dropna(subset=["estimated_usd"]).copy()
        if len(valid)>=2:
            diff=float(valid["estimated_usd"].max()-valid["estimated_usd"].min())
            st.metric("Difference between highest and lowest estimates",money(diff))
            valid["label"]=valid.apply(lambda r:f"{r['row']}. {r['vehicle']}",axis=1)
            fig=px.bar(valid,x="label",y="estimated_usd",labels={"label":"Vehicle","estimated_usd":"Estimated USD"},
                       color_discrete_sequence=[BLUE],text_auto="$,.0f")
            chart(fig,"compare_prices")
        st.dataframe(report,hide_index=True,width="stretch")
        st.download_button("Download comparison · CSV",csv_bytes(report),"vehicle_comparison.csv","text/csv")
        disclaimer()

def what_if():
    page_header("What-if analysis","Change one vehicle specification at a time; every point is a real model estimate from the API.")
    source=st.radio("Base vehicle",["Previous single estimate" ,"Custom / sample vehicle"],horizontal=True,
                    index=0 if st.session_state.get("single_last") else 1)
    previous=st.session_state.get("single_last")
    default=previous["payload"] if source=="Previous single estimate" and previous else DEFAULT
    if source=="Previous single estimate" and not previous:
        st.info("No previous single estimate. The sample vehicle is used.")
    # Separate keys preserve user editing per base type.
    with st.form("scenario"):
        st.subheader("Base vehicle")
        base=vehicle_fields("scenario_previous" if source=="Previous single estimate" else "scenario_custom",default)
        field_label=st.selectbox("Change this feature",["Mileage","Model year","Condition"],key="scenario_field")
        with st.expander("Scenario range settings",expanded=True):
            a,b,c=st.columns(3)
            low_miles,high_miles=a.slider("Mileage range (miles)",0,300000,(30000,180000),step=5000,key="scenario_miles")
            low_year,high_year=b.slider("Year range",1980,2022,(2005,2022),step=1,key="scenario_year")
            steps=c.select_slider("Number of points",options=[5,7,9,11],value=7,key="scenario_points")
            st.caption("Only the selected feature's range is used. Condition uses the six supported categories.")
        submit=st.form_submit_button("Run what-if analysis",type="primary",width="stretch")
    if submit:
        if field_label=="Mileage":
            field="odometer"; vals=sorted(set(round(low_miles+(high_miles-low_miles)*i/(steps-1)) for i in range(steps)))
        elif field_label=="Model year":
            field="year"; vals=sorted(set(round(low_year+(high_year-low_year)*i/(steps-1)) for i in range(steps)))
        else:
            field="condition"; vals=["salvage","fair","good","excellent","like new","new"]
        # Include baseline request in the same batch, independently of the scenario grid.
        payloads=[base]+scenarios(base,field,vals)
        with st.spinner("Requesting scenario estimates…"):
            result,error=request("POST","/predict/batch",{"items":payloads})
        st.session_state["scenario_last"]={"result":result,"error":error,"base":base,"feature":field,"values":vals,"label":field_label}
    last=st.session_state.get("scenario_last")
    if not last:
        st.info("Choose a base vehicle, scenario feature and range, then run the analysis.")
        return
    if last["error"]:
        st.error(last["error"]);return
    base_result=None
    rows=[]
    field=last["feature"]; vals=last["values"]
    for entry in last["result"]["results"]:
        p=entry.get("prediction")
        if entry["index"]==0:
            base_result=p
            if not p: st.warning("Base estimate unavailable: "+str(entry.get("error") or "Unknown error"))
            continue
        rows.append({"scenario":vals[entry["index"]-1],"estimated_usd":p["predicted_price_usd"] if p else None,
                     "warnings":"; ".join(p.get("warnings",[])) if p else "", "error":entry.get("error") or ""})
    report=pd.DataFrame(rows)
    st.subheader(f"Last analysis · {last['label']} · {vehicle_name(last['base'])}")
    if base_result:
        st.metric("Base vehicle estimate",money(base_result["predicted_price_usd"]))
        for warning in base_result.get("warnings",[]): st.warning(warning)
        report["change_vs_base_usd"]=report["estimated_usd"]-base_result["predicted_price_usd"]
    valid=report.dropna(subset=["estimated_usd"])
    if not valid.empty:
        labels={"scenario":last["label"],"estimated_usd":"Estimated asking price (USD)"}
        if field=="condition":
            fig=px.bar(valid,x="scenario",y="estimated_usd",labels=labels,color_discrete_sequence=[BLUE])
        else:
            fig=px.line(report,x="scenario",y="estimated_usd",markers=True,labels=labels,color_discrete_sequence=[BLUE])
            fig.update_traces(connectgaps=False)
        chart(fig,"scenario_chart")
    st.dataframe(report,hide_index=True,width="stretch")
    st.download_button("Download scenario results · CSV",csv_bytes(report),"vehicle_scenarios.csv","text/csv")
    st.caption("These are model sensitivity estimates, not evidence of a causal change in actual market prices.")
    disclaimer()
