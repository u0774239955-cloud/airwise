"""Seasonal baseline forecast with backtest. The project decision: a transparent baseline, not a complex model."""
import streamlit as st

from airwise import charts, forecast
from airwise import config as C
from airwise.cached import get_analysis_table, get_city_index
from airwise.ui import footer, page_header, load_or_stop, page_setup

page_setup("Forecast", "🔮")
page_header("Seasonal Baseline Forecast", "What the typical annual cycle implies for the next months, and how well that worked in 2026")
st.info("**Read this first.** With 34 monthly values per series, only a seasonal baseline is justified. It repeats the "
        "typical annual cycle and cannot anticipate pollution episodes. The range shown is approximate.")

index = load_or_stop(get_city_index)
ev = load_or_stop(lambda: get_analysis_table("forecast_evaluation"))

st.sidebar.header("Forecast settings")
city = st.sidebar.selectbox("City", C.CITIES)
pollutant = st.sidebar.selectbox("Pollutant", C.POLLUTANTS)
horizon = st.sidebar.slider("Months ahead", 1, 6, 6)

series = forecast.full_series(index, city, pollutant)
fc = forecast.seasonal_forecast(series, ev, city, pollutant, horizon)

c1, c2, c3 = st.columns(3)
r1 = forecast.backtest_rmse(ev, city, pollutant, 1)
r1_naive = forecast.backtest_rmse(ev, city, pollutant, 1, "naive")
c1.metric(f"Next month ({fc['date'].iloc[0]:%b %Y})", f"{fc['forecast'].iloc[0]:.1f} {C.UNIT}")
c2.metric("Backtest error, 1 month ahead (RMSE)", f"{r1:.1f}", f"{r1 - r1_naive:+.1f} vs naive", delta_color="inverse")
c3.metric("Backtest months", int(ev[(ev['city'] == city) & (ev['pollutant'] == pollutant) & (ev['h'] == 1)]["n_test"].iloc[0]))

st.plotly_chart(charts.forecast_chart(series, fc, city, pollutant))

show = fc.assign(month=fc["date"].dt.strftime("%b %Y"))[["month", "step", "forecast", "low", "high"]]
st.dataframe(show.rename(columns={"month": "Month", "step": "Months ahead", "forecast": "Forecast", "low": "Range low", "high": "Range high"}).round(1),
             hide_index=True)
st.download_button("Download forecast (CSV)", fc.round({"forecast": 2, "rmse": 2, "low": 2, "high": 2}).to_csv(index=False).encode("utf-8"),
                   file_name=f"forecast_{city}_{pollutant}.csv", mime="text/csv")

st.subheader("How good was it? Backtest on Jan–Oct 2026")
h = st.radio("Forecast made this many months ahead", [1, 3, 6], horizontal=True)
bt = forecast.backtest(series, h)
st.plotly_chart(charts.backtest_chart(bt, city, pollutant, h))
errs = ev[(ev["city"] == city) & (ev["pollutant"] == pollutant) & (ev["h"] == h)].set_index("model")[["MAE", "RMSE"]]
names = {"harmonic": "Seasonal baseline", "naive": "Naive (last value)", "snaive": "Seasonal naive",
         "climatology": "Climatology (mean)", "snaive_adj": "Seasonal naive + recent anomaly"}
st.dataframe(errs.rename(index=names).round(2).sort_values("RMSE"))
st.caption(f"Each forecast uses only data available {h} month(s) before the target month. Lower is better. "
           "Across all nine series the seasonal baseline has the lowest average error, but it misses episodes and "
           "abrupt changes. Method: constant plus one annual cycle, fitted by least squares, no trend term.")

footer()
