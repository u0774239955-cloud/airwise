# AirWise: Air Quality Dashboard

Interactive Streamlit dashboard for monthly air-quality levels (PM2.5, PM10, NO2) in
Amsterdam, Berlin and Paris, January 2024 - October 2026. Data: European Environment
Agency (EEA) data viewer. Unit: µg/m³ (Air Quality Level, not an index).

## Run

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt        # dashboard only (use requirements-dev.txt for tests and the notebook)
python scripts/build_dataset.py        # raw exports -> data/processed (already included)
streamlit run app.py
pytest                                 # data layer + page data-preparation tests
```

## Online deployment (Streamlit Community Cloud)

1. Push this folder to a GitHub repository (include `data/processed/`, which the app reads).
2. On share.streamlit.io choose the repository, branch `main` and main file `app.py`.
3. Streamlit installs `requirements.txt` automatically; the app link can then be shared.

## Look and photos

The pages use a banner with drawn skylines and city cards (`airwise/visuals.py`). To use photos instead, copy
`amsterdam.jpg`, `berlin.jpg`, `paris.jpg` and optionally `hero.jpg` into `assets/photos/` and list their source and
licence in `assets/photos/CREDITS.md`. They replace the drawings automatically.

## Structure

```
app.py                      Overview page (entry point): key findings, WHO snapshot
pages/
  1_Historical_Analysis.py  KPI cards, trend, seasonal profile, station comparison, anomalies; filters
  2_City_Comparison.py      multi-pollutant view, correlation, WHO/EU classes, city differences
  3_Episodes.py             anomaly calendar, month explorer, synchrony between cities
  4_Forecast.py             seasonal baseline forecast with backtest
  5_Data_Quality.py         coverage rule, excluded records, limitations
airwise/
  config.py                 scope, coverage threshold, paths (edit settings here)
  data.py                   load_dataset(), summaries (pure pandas, tested)
  cached.py                 st.cache_data wrappers
  views.py                  data preparation for the pages (pure pandas, tested)
  forecast.py               seasonal baseline forecast and backtest (numpy, tested)
  charts.py                 Plotly figure builders
  ui.py                     shared page setup, error handling, sidebar filters, page header
  visuals.py                drawn skylines, banner and city-card HTML, CSS theme (tested)
scripts/build_dataset.py    reproducible raw -> unified dataset
data/raw/                   original EEA exports (read-only copies)
data/processed/             airwise_unified_monthly.csv
data/processed/analysis/    result tables exported by notebook 02 (read by the dashboard)
notebooks/                  01_data_loading.ipynb (Berlin EDA), 02_multicity_analysis.ipynb
figures/                    static figures from notebook 02
docs/                       project plan, progress reports, progress_log.md
tests/                      pytest checks
```

## Data rules

- Scope: 2024-01 to 2026-10. November 2026 is dropped (incomplete month).
- A station-month is `qualified` when valid days / days in month >= 75%.
  Filter with `df[df.qualified]`; the full file keeps the excluded rows and the reason.
- Berlin NO2 and PM10 exist only as city averages (`data_level = city_average`); they have
  no station detail or day counts and are treated as qualified.
- Some Berlin PM2.5 stations report more records than days in a month in 2024-2025;
  coverage for those is count / (2 x days) (see `coverage_note`).
- Exact duplicate rows in the Berlin NO2 / PM10 exports are removed.

## Known limitations

- Station composition differs by city and pollutant; compare cities with care.
- Several Paris stations have gaps (for example RN2-PANTIN after 2025-10).
- Berlin PM2.5 has no qualified data for 2026-08 (22 of 31 days at every station).
- Amsterdam Van Diemenstraat PM10 in 2026-05 (27.4 µg/m³) is unusually high and unverified.
