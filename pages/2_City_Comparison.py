"""City comparison: multi-pollutant view, pollutant correlation, reference-value classes and key differences."""
import streamlit as st

from airwise import charts, views
from airwise import config as C
from airwise.cached import get_analysis_table, get_city_index, get_dataset
from airwise.ui import footer, page_header, load_or_stop, page_setup, sidebar_filters

page_setup("City Comparison", "🏙️")
page_header("City Comparison", "Pollutants side by side, correlations, reference values and differences between cities")

df = load_or_stop(get_dataset)
index = load_or_stop(get_city_index)
cities, _, start, end = sidebar_filters(views.month_options(df), single_pollutant=False)
if not cities:
    st.info("Select at least one city in the sidebar.")
    st.stop()

tab_multi, tab_corr, tab_ref, tab_diff = st.tabs(
    ["Multi-pollutant", "Correlation", "Reference values", "City differences & traffic"])

lo_ok = index["date"].between(f"{start}-01", f"{end}-01")
with tab_multi:
    normalise = st.toggle("Compare shapes (each series = 100 at its period mean)", value=False)
    st.plotly_chart(charts.multi_pollutant_chart(index[lo_ok], cities, normalise))
    st.caption("Balanced city index. Berlin PM10 and NO2 are city averages without station detail, so "
               "level comparisons that involve them are limited.")

with tab_corr:
    city = st.selectbox("City", cities, key="corr_city")
    method = st.radio("Method", ["pearson", "spearman"], horizontal=True)
    corr = views.pollutant_corr(index, city, start, end, method)
    if corr.empty:
        st.info("At least 6 common months are needed for a correlation. Widen the period.")
    else:
        st.plotly_chart(charts.corr_heatmap(corr, city, method))
    st.caption("Raw monthly series share the seasonal cycle, which inflates correlations. "
               "The table shows correlations after removing trend and season, with 95% block-bootstrap intervals.")
    pc = get_analysis_table("pollutant_correlations")
    pc = pc[(pc["city"] == city) & (pc["series"] == "anomaly")][["pair", "r", "ci_low", "ci_high", "n"]]
    st.dataframe(pc.round(2).rename(columns={"pair": "Pair", "r": "r (anomaly)", "ci_low": "95% low", "ci_high": "95% high"}),
                 hide_index=True)
    st.caption("Computed on the full period. Correlation is not causation.")

with tab_ref:
    pol = st.selectbox("Pollutant", C.POLLUTANTS, key="ref_pol")
    annual = get_analysis_table("annual_means_vs_thresholds")
    counts = views.threshold_counts(annual[annual["city"].isin(cities)], pol)
    st.plotly_chart(charts.threshold_chart(counts[counts["city"].isin(cities)], pol))
    st.caption(f"Annual means per station and year against the WHO 2021 guideline ({C.WHO2021[pol]} {C.UNIT}) "
               f"and the EU limit from 2030 ({C.EU2030[pol]} {C.UNIT}). 2026 covers January to October only. "
               "Berlin PM10 and NO2 count as one 'station' (city average).")

with tab_diff:
    diff = get_analysis_table("city_differences")
    st.subheader("Average monthly difference between cities")
    st.dataframe(diff[["pollutant", "pair", "months", "mean_diff", "ci_low", "ci_high", "comparable"]]
                 .round(2).rename(columns={"mean_diff": "Mean difference", "ci_low": "95% low",
                                           "ci_high": "95% high", "comparable": "Comparable"}), hide_index=True)
    st.subheader("Traffic increment (traffic minus urban background stations)")
    tr = get_analysis_table("traffic_increment")
    st.dataframe(tr[tr["scope"] == "urban only"][["city", "pollutant", "n_traffic", "n_background", "increment",
                                                  "inc_low", "inc_high", "ratio"]].round(2), hide_index=True)
    st.caption("Some groups rest on one or two stations; intervals describe month-to-month variation, "
               "not uncertainty from station selection.")

footer()
