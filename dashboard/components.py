"""Shared dashboard widgets, safe presentation helpers and session history."""
from datetime import datetime, timezone
import json
import streamlit as st
import pandas as pd
import plotly.express as px
from dashboard.data import ROOT, META, OPTIONS, STATES, DEFAULT, EMPTY, FIELDS, HISTORY_LIMIT, money, vehicle_name, normalize_payload, csv_bytes

BLUE = "#2563EB"
NAVY = "#0F172A"
TEAL = "#0D9488"
GRAY = "#64748B"

def load_style():
    st.markdown("<style>" + (ROOT / "dashboard/styles.css").read_text(encoding="utf-8") + "</style>", unsafe_allow_html=True)

def page_header(title, detail):
    st.title(title)
    st.caption(detail)

def disclaimer():
    st.caption("Historical US listing asking-price estimate in USD. Not a current-market appraisal, guaranteed sale price, or calibrated prediction interval.")

def option(label, field, prefix, default, options=None):
    choices = [None] + list(dict.fromkeys(options if options is not None else OPTIONS.get(field, [])))
    if default not in choices:
        default = None
    return st.selectbox(label, choices, index=choices.index(default), format_func=lambda x: "Not specified" if x is None else (x.upper() if field == "state" else x.title()), key=f"{prefix}_{field}")

def set_vehicle(prefix, payload):
    for field,value in payload.items():
        if field == "size":
            continue
        st.session_state[f"{prefix}_{field}"] = value if value is not None else ("" if field == "model" else None)

def vehicle_fields(prefix, default=None):
    """Widget values remain on one page; use distinct prefixes for each vehicle."""
    d = {**DEFAULT, **(default or {})}
    a,b = st.columns(2)
    with a:
        manufacturer = option("Manufacturer","manufacturer",prefix,d.get("manufacturer"))
        year = st.number_input("Model year",1980,2022,value=int(d["year"]),step=1,key=f"{prefix}_year")
        condition = option("Condition","condition",prefix,d.get("condition"))
    with b:
        model = st.text_input("Model / trim",value=d.get("model") or "",max_chars=160,placeholder="e.g. F-150",key=f"{prefix}_model")
        odometer = st.number_input("Odometer (miles)",0,300000,value=int(d["odometer"]),step=1000,key=f"{prefix}_odometer")
        vehicle_type = option("Body type","type",prefix,d.get("type"))
    with st.expander("Engine, drivetrain and listing details"):
        a,b,c = st.columns(3)
        with a:
            fuel = option("Fuel","fuel",prefix,d.get("fuel"))
            cylinders = option("Cylinders","cylinders",prefix,d.get("cylinders"))
            transmission = option("Transmission","transmission",prefix,d.get("transmission"))
        with b:
            drive = option("Drive","drive",prefix,d.get("drive"))
            title = option("Title status","title_status",prefix,d.get("title_status"))
        with c:
            color = option("Paint color","paint_color",prefix,d.get("paint_color"))
            state = option("US state","state",prefix,d.get("state"),STATES)
    return normalize_payload({"year":year,"odometer":odometer,"manufacturer":manufacturer,"model":model,
            "condition":condition,"cylinders":cylinders,"fuel":fuel,"title_status":title,
            "transmission":transmission,"drive":drive,"size":None,"type":vehicle_type,"paint_color":color,"state":state})

def history_add(payload, result, source="Single estimate"):
    item = {"timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"), "source": source,
            "payload": dict(payload), "result": dict(result)}
    history = st.session_state.setdefault("valuation_history", [])
    history.insert(0, item)
    del history[HISTORY_LIMIT:]
    return item

def history_rows(items):
    return pd.DataFrame([{"timestamp_utc":i["timestamp"],"source":i["source"],"vehicle":vehicle_name(i["payload"]),
                          "year":i["payload"]["year"],"odometer_miles":i["payload"]["odometer"],"condition":i["payload"].get("condition"),
                          "estimated_usd":i["result"]["predicted_price_usd"],"model_version":i["result"]["model_version"]}
                          for i in items], columns=["timestamp_utc","source","vehicle","year","odometer_miles","condition","estimated_usd","model_version"])

def estimate_card(item, key="single"):
    payload,result=item["payload"],item["result"]
    with st.container(border=True):
        st.caption("LAST SUBMITTED ESTIMATE")
        st.subheader(vehicle_name(payload))
        st.metric("Estimated historical asking price", money(result["predicted_price_usd"]))
        a,b = st.columns(2)
        a.caption("Mileage"); a.write(f"{payload['odometer']:,.0f} mi")
        b.caption("Model"); b.write(f"{result['model']} · v{result['model_version']}")
        for warning in result.get("warnings",[]):
            st.warning(warning)
        disclaimer()
        with st.expander("Submitted vehicle details"):
            st.json(payload,expanded=False)
        st.download_button("Download estimate · JSON",json.dumps(item,indent=2),f"autovalue_{key}.json","application/json",key=f"download_{key}",width="stretch")

def chart(fig, key, height=345):
    fig.update_layout(template="plotly_white", height=height, margin=dict(l=15,r=15,t=25,b=20),
                      font=dict(family="Arial, sans-serif",color=NAVY), colorway=[BLUE,TEAL,GRAY],
                      hoverlabel=dict(bgcolor=NAVY,font_color="white"),
                      legend=dict(orientation="h",y=-0.2), paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig,width="stretch",key=key,config={"displaylogo":False,"scrollZoom":False})
