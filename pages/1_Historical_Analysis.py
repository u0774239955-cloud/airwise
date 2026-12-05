"""Historical analysis: trend, seasonal profile, station comparison and anomalies, with filters and KPI cards."""
import streamlit as st

from airwise import charts, views
from airwise import config as C
from airwise.cached import get_analysis_table, get_city_index, get_dataset
from airwise.ui import footer, page_header, load_or_stop, page_setup, sidebar_filters

page_setup("Historical Analysis", "📈")
page_header("Historical Analysis", "Trends, seasons, stations and anomalies for the selected cities and pollutant")

df = load_or_stop(get_dataset)
index = load_or_stop(get_city_index)
cities, pollutant, start, end = sidebar_filters(views.month_options(df))
index_note = st.sidebar.radio(
    "City index", ["Balanced stations", "All stations"], index=0,
    help="Balanced: only stations with data in every available month, so the index is not "
         "affected by stations starting or stopping. All stations: every qualified station of the month.",
)
if index_note == "All stations":
    index = load_or_stop(lambda: get_city_index("all_stations"))

if not cities:
    st.info("Select at least one city in the sidebar.")
    st.stop()

window = views.filter_index(index, cities, pollutant, start, end)
if window.empty:
    st.warning("No data for this selection.")
    st.stop()

st.caption(f"{pollutant} · {start} to {end} · values in {C.UNIT} · city index: {index_note.lower()}")

# --- KPI cards ------------------------------------------------------------------------------
kpis = views.period_kpis(index, cities, pollutant, start, end)
cols = st.columns(len(kpis))
for col, k in zip(cols, kpis):
    with col:
        if not k["n"]:
            st.metric(k["city"], "no data")
            continue
        delta = None if k["change"] is None else f"{k['change']:+.1f} vs {k['latest_date'].year - 1}"
        st.metric(f"{k['city']} · latest ({k['latest_date']:%b %Y})", f"{k['latest']:.1f}", delta, delta_color="inverse")
        st.caption(f"Period mean {k['mean']:.1f} · peak {k['peak']:.1f} ({k['peak_date']:%b %Y})")

st.sidebar.download_button("Download filtered city index (CSV)",
                           window[["date", "city", "pollutant", "value"]].to_csv(index=False).encode("utf-8"),
                           file_name=f"airwise_{pollutant}_{start}_{end}.csv", mime="text/csv")

tab_trend, tab_season, tab_station, tab_anom = st.tabs(
    ["Trend", "Seasonal profile", "Station comparison", "Anomalies"])

with tab_trend:
    show_refs = st.checkbox("Show WHO 2021 and EU 2030 annual reference lines", value=True)
    st.plotly_chart(charts.trend_chart(window, pollutant, show_refs))
    st.caption("Reference lines are annual-mean values shown for orientation; monthly values can be "
               "above them in winter even when the annual mean is below.")
    trend = get_analysis_table("trend_seasonality")
    t = trend[(trend["pollutant"] == pollutant) & trend["city"].isin(cities)]
    if not t.empty:
        with st.expander("Estimated trend over the full period (from the analysis notebook)"):
            show = t[["city", "mean", "slope_per_year", "ci_low", "ci_high", "p_value", "r2", "significant_hac"]]
            show = show.rename(columns={"mean": "Mean", "slope_per_year": "Trend per year",
                                        "ci_low": "95% low", "ci_high": "95% high", "p_value": "p",
                                        "r2": "R²", "significant_hac": "Detectable"})
            st.dataframe(show.round(3), hide_index=True)
            st.caption("Computed on all 34 months, independent of the period filter. 'Detectable' means the "
                       "95% interval excludes zero; otherwise 34 months are too few to tell.")

with tab_season:
    st.plotly_chart(charts.seasonal_chart(views.seasonal_profile(window), pollutant))
    st.caption("With a period shorter than 12 months, some calendar months are missing.")

with tab_station:
    city = st.selectbox("City", cities, key="station_city")
    summary = views.station_summary(df, city, pollutant, start, end)
    if summary.empty:
        st.info(f"No station-level data for {city} {pollutant}. "
                "Berlin PM10 and NO2 are available only as a monthly city average.")
    else:
        st.plotly_chart(charts.station_bar(summary, city, pollutant))
        chosen = st.multiselect("Stations shown in the time series", summary["station_name"].tolist(),
                                default=summary["station_name"].tolist()[:5])
        if chosen:
            st.plotly_chart(charts.station_lines(views.station_series(df, city, pollutant, start, end, chosen),
                                                 city, pollutant))
        st.dataframe(summary.round(1), hide_index=True)
        st.caption("Stations with fewer qualified months (see 'months') have means based on a different period.")

with tab_anom:
    anom = views.anomaly_long(get_analysis_table("anomaly_zscores"), pollutant)
    st.plotly_chart(charts.anomaly_heatmap(anom, pollutant))
    st.caption("Robust z-scores (median/MAD) after removing the trend and annual cycle, computed on the "
               "balanced city index for all 34 months. Months where two or more cities are red at the same "
               "time point to regional episodes; the causes cannot be identified with these data.")

footer()
