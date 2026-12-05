"""AirWise dashboard: Overview (entry page).

Run from the project root:  streamlit run app.py
"""
import streamlit as st

from airwise import config as C
from airwise import charts, views, visuals
from airwise.cached import get_analysis_table, get_city_index, get_dataset, get_full_dataset, get_key_results
from airwise.data import coverage_overview, dataset_summary
from airwise.ui import footer, load_or_stop, page_setup

page_setup("Overview")

st.markdown(visuals.hero_html(
    "AirWise: Air Quality in Amsterdam, Berlin and Paris",
    f"Monthly PM2.5, PM10 and NO2 levels, {C.START_MONTH} to {C.END_MONTH}. Source: European Environment Agency (EEA)."),
    unsafe_allow_html=True)

full = load_or_stop(get_full_dataset)
df = load_or_stop(get_dataset)
summary = dataset_summary(df)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Cities", summary["cities"])
c2.metric("Pollutants", summary["pollutants"])
c3.metric("Monitoring stations", summary["stations"])
c4.metric("Qualified records", f"{summary['rows']:,}")
st.caption(f"Period covered: {summary['start']} to {summary['end']}. Values in {C.UNIT}.")

snap = views.snapshot(load_or_stop(get_city_index))
cols = st.columns(3)
for col, city in zip(cols, C.CITIES):
    rows = []
    for pol in C.POLLUTANTS:
        r = snap[(snap["city"] == city) & (snap["pollutant"] == pol)].iloc[0]
        rows.append((f"{pol} (last 12 months)", f"{r['mean']:.1f} {C.UNIT} \u00b7 {r['x_who']:.1f}\u00d7 WHO"))
    col.markdown(visuals.city_card_html(city, rows), unsafe_allow_html=True)
st.caption("Mean of the last 12 available months (balanced city index) and its multiple of the WHO 2021 annual guideline.")

st.subheader("Key findings")
trend = load_or_stop(lambda: get_analysis_table("trend_seasonality"))
key = load_or_stop(get_key_results)
index = load_or_stop(get_city_index)
det = trend[trend["significant_hac"]]
episodes = sorted({m for v in key["episodes"].values() for m in v})
k1, k2, k3 = st.columns(3)
with k1, st.container(border=True):
    st.markdown("**Seasonality dominates**")
    st.write(f"Trend plus annual cycle explains {trend['r2'].min():.0%}\u2013{trend['r2'].max():.0%} of the monthly variation; "
             f"the seasonal swing is {trend['rel_amp_pct'].min():.0f}\u2013{trend['rel_amp_pct'].max():.0f}% of the mean level.")
with k2, st.container(border=True):
    st.markdown("**Few detectable trends**")
    st.write(f"{len(det)} of {len(trend)} series: " + "; ".join(
        f"{r.city} {r.pollutant} {r.slope_per_year:+.2f} {C.UNIT} per year" for r in det.itertuples())
        + ". For the others, 34 months are too few to tell.")
with k3, st.container(border=True):
    st.markdown("**Regional episodes**")
    st.write("At least two cities unusually high at the same time in: " + ", ".join(episodes) + ".")

st.plotly_chart(charts.snapshot_chart(views.snapshot(index)))
st.caption("Mean of each city's last 12 available months (balanced city index) divided by the WHO 2021 annual guideline. "
           "Bars above 1 exceed the guideline.")

st.subheader("Data available per city and pollutant")
overview = coverage_overview(full).rename(columns={
    "city": "City", "pollutant": "Pollutant", "stations": "Stations",
    "records": "Records", "qualified": "Qualified", "qualified_pct": "Qualified %",
    "data_level": "Data level",
})
st.dataframe(overview, hide_index=True)

st.warning(
    "**Comparability note.** For Berlin, NO2 and PM10 are available only as a monthly "
    "city average (no station detail), while PM2.5 has ten stations. For Amsterdam and "
    "Paris all pollutants are station-level. Station-level comparisons are therefore "
    "limited to PM2.5 in Berlin."
)

with st.expander("Preview of the qualified dataset"):
    st.dataframe(
        df[["city", "station_name", "station_type", "pollutant",
            "year_month", "monthly_mean_ugm3", "valid_days"]].head(200),
        hide_index=True,
    )

st.sidebar.markdown("### AirWise")
st.sidebar.caption("Use the pages above to explore history, compare cities and check data quality.")

footer()
