"""Data quality: coverage rule, excluded records and known limitations."""
import streamlit as st

from airwise import config as C
from airwise.cached import get_full_dataset
from airwise.data import coverage_overview, excluded_records
from airwise.ui import footer, page_header, load_or_stop, page_setup

page_setup("Data Quality", "🔎")
page_header("Data Quality", "How the data were checked, what was excluded and what to keep in mind")

full = load_or_stop(get_full_dataset)

st.markdown(
    f"""
**Qualification rule.** A station-month is qualified when its number of valid days is at
least **{C.MIN_COVERAGE:.0%}** of the days in that month. Scope is
**{C.START_MONTH} to {C.END_MONTH}**; November 2026 is excluded because the month is incomplete.
"""
)

c1, c2, c3 = st.columns(3)
c1.metric("Records in scope", f"{len(full):,}")
c2.metric("Qualified", f"{int(full['qualified'].sum()):,}")
c3.metric("Excluded", f"{int((~full['qualified']).sum()):,}")

st.subheader("Coverage by city and pollutant")
st.dataframe(coverage_overview(full), hide_index=True)

st.subheader("Excluded records")
excluded = excluded_records(full)
st.dataframe(excluded, hide_index=True)
st.download_button(
    "Download excluded records (CSV)",
    excluded.to_csv(index=False).encode("utf-8"),
    file_name="airwise_excluded_records.csv",
    mime="text/csv",
)

st.subheader("Known limitations")
st.markdown(
    """
- Berlin NO2 and PM10 are monthly city averages without station identifiers or day counts, so
  they cannot be checked against the coverage rule.
- Some Berlin PM2.5 stations report more records than days in a month in 2024-2025; coverage
  for those is estimated as count / (2 x days).
- In August 2026 all Berlin PM2.5 stations have 22 days of data, so that month has no qualified Berlin PM2.5 values.
- Several Paris stations have gaps (for example RN2-PANTIN stops after October 2025).
- Amsterdam Van Diemenstraat PM10 in May 2026 (27.4 µg/m³) is high relative to other stations that month and should be reviewed.
"""
)

footer()
