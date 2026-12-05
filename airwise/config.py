"""Central project settings. Change scope or thresholds here only."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
UNIFIED_CSV = DATA_PROCESSED / "airwise_unified_monthly.csv"
ANALYSIS_DIR = DATA_PROCESSED / "analysis"      # tables exported by notebooks/02_multicity_analysis.ipynb

# Analysis scope (frozen): January 2024 - October 2026.
START_MONTH = "2024-01"
END_MONTH = "2026-10"

# A station-month is "qualified" when valid days / days in month >= this value.
MIN_COVERAGE = 0.75

CITIES = ["Amsterdam", "Berlin", "Paris"]
POLLUTANTS = ["PM2.5", "PM10", "NO2"]
UNIT = "µg/m³"

# Raw-file naming: {city}_{pollutant file token}_...
POLLUTANT_FILE_TOKEN = {"NO2": "NO2", "PM2.5": "PM2_5", "PM10": "PM10"}

# Columns every processed dataset must contain.
REQUIRED_COLUMNS = [
    "country", "city", "station_name", "station_area", "station_type",
    "pollutant", "data_level", "year", "month", "year_month",
    "monthly_mean_ugm3", "valid_days", "days_in_month", "coverage",
    "qualified", "exclusion_reason", "coverage_note", "source_file",
]

# Reference values for annual means (ug/m3). Used only for orientation lines and class counts.
WHO2021 = {"PM2.5": 5, "PM10": 15, "NO2": 10}    # WHO global air quality guidelines 2021
EU2030 = {"PM2.5": 10, "PM10": 20, "NO2": 20}    # Directive (EU) 2024/2881, limit values from 2030
EU_NOW = {"PM2.5": 25, "PM10": 40, "NO2": 40}    # Directive 2008/50/EC annual limit values

# Colour-blind-safe palettes (same as the notebook figures).
CITY_COLORS = {"Amsterdam": "#0072B2", "Berlin": "#D55E00", "Paris": "#009E73"}
POLLUTANT_COLORS = {"PM2.5": "#0072B2", "PM10": "#E69F00", "NO2": "#CC79A7"}
CLASS_ORDER = ["\u2264 WHO 2021", "WHO 2021 \u2013 EU 2030", "> EU 2030"]
CLASS_COLORS = {"\u2264 WHO 2021": "#009E73", "WHO 2021 \u2013 EU 2030": "#E69F00", "> EU 2030": "#D55E00"}
