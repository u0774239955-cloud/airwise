"""Pollution episodes: anomaly calendar, month explorer and synchrony between cities."""
import pandas as pd
import streamlit as st

from airwise import charts, views
from airwise import config as C
from airwise.cached import get_analysis_table, get_key_results
from airwise.ui import footer, page_header, load_or_stop, page_setup

page_setup("Episodes", "🌫️")
page_header("Pollution Episodes", "Months that are unusually high or low after removing the long-term trend and the normal annual cycle")
st.caption("Scores are robust z-scores (median and MAD) of the balanced city index.")

anom = load_or_stop(lambda: get_analysis_table("anomaly_zscores"))
sync = load_or_stop(lambda: get_analysis_table("city_synchrony"))
key = load_or_stop(get_key_results)
long = views.anomaly_all(anom)

st.subheader("Anomaly calendar")
tabs = st.tabs(C.POLLUTANTS)
for tab, pol in zip(tabs, C.POLLUTANTS):
    with tab:
        st.plotly_chart(charts.anomaly_heatmap(views.anomaly_long(anom, pol), pol))
        eps = key["episodes"].get(pol, [])
        if eps:
            st.markdown("**Regional episodes** (at least two cities unusually high at once): " + ", ".join(eps))

st.subheader("Month explorer")
months = sorted(long["date"].dt.strftime("%Y-%m").unique())
month = st.select_slider("Month", options=months, value=months[months.index("2025-03")] if "2025-03" in months else months[0])
rows = views.episode_month(long, month)
label = pd.Timestamp(month + "-01").strftime("%B %Y")
high = rows[rows["z"] >= 2]
c1, c2 = st.columns([2, 1])
with c1:
    st.plotly_chart(charts.episode_bar(rows, label))
with c2:
    st.metric("Series unusually high (z ≥ 2)", f"{len(high)} of {len(rows)}")
    if len(high):
        st.write("\n".join(f"- {r.city} {r.pollutant}: z = {r.z:+.1f}" for r in high.sort_values("z", ascending=False).itertuples()))
    st.caption("z ≥ 2 is a display threshold for this page. Berlin PM2.5 has no value in August 2026.")

st.subheader("Are episodes shared between cities?")
st.plotly_chart(charts.sync_chart(views.sync_table(sync)))
st.caption("Correlations between the anomalies of two cities (trend and season removed). Intervals that include zero mean "
           "no synchrony can be shown with 34 months. Shared anomalies point to regional drivers, but the causes "
           "cannot be identified: the data contain no weather or emission information.")

footer()
