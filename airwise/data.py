"""Data access for the dashboard. Pure pandas: no Streamlit import, so it is testable."""
from pathlib import Path

import pandas as pd

from . import config as C


class DatasetError(RuntimeError):
    """Raised when the processed dataset is missing or malformed."""


def load_dataset(path: Path = C.UNIFIED_CSV, qualified_only: bool = True) -> pd.DataFrame:
    """Read the unified monthly dataset.

    qualified_only=True returns only station-months that meet the coverage rule.
    A `date` column (first day of the month) is added for time-series plots.
    """
    path = Path(path)
    if not path.exists():
        raise DatasetError(
            f"Processed data not found: {path}. "
            "Run `python scripts/build_dataset.py` first."
        )
    df = pd.read_csv(path, encoding="utf-8-sig")
    missing = [c for c in C.REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise DatasetError(f"Dataset is missing columns: {missing}")

    df["date"] = pd.to_datetime(df["year_month"] + "-01")
    df["city"] = pd.Categorical(df["city"], categories=C.CITIES, ordered=True)
    df["pollutant"] = pd.Categorical(df["pollutant"], categories=C.POLLUTANTS, ordered=True)
    df["exclusion_reason"] = df["exclusion_reason"].fillna("")
    df["coverage_note"] = df["coverage_note"].fillna("")
    if qualified_only:
        df = df[df["qualified"]]
    return df.sort_values(["city", "pollutant", "station_name", "date"]).reset_index(drop=True)


def dataset_summary(df: pd.DataFrame) -> dict:
    """Headline numbers for the Overview page."""
    return {
        "rows": int(len(df)),
        "cities": int(df["city"].nunique()),
        "pollutants": int(df["pollutant"].nunique()),
        "stations": int(df.loc[df["data_level"] == "station", "station_name"].nunique()),
        "start": df["date"].min().strftime("%b %Y"),
        "end": df["date"].max().strftime("%b %Y"),
    }


def coverage_overview(full: pd.DataFrame) -> pd.DataFrame:
    """City x pollutant table: stations, rows present, rows qualified, share qualified.

    `full` must be the dataset loaded with qualified_only=False.
    """
    g = full.groupby(["city", "pollutant"], observed=True)
    out = g.agg(
        stations=("station_name", "nunique"),
        records=("qualified", "size"),
        qualified=("qualified", "sum"),
        data_level=("data_level", "first"),
    ).reset_index()
    out["qualified_pct"] = (out["qualified"] / out["records"] * 100).round(1)
    return out


def excluded_records(full: pd.DataFrame) -> pd.DataFrame:
    """Rows removed by the coverage rule, worst coverage first."""
    cols = ["city", "pollutant", "station_name", "year_month",
            "valid_days", "days_in_month", "coverage", "exclusion_reason"]
    return full.loc[~full["qualified"], cols].sort_values("coverage").reset_index(drop=True)


def load_analysis_table(name: str) -> pd.DataFrame:
    """Read a result table exported by the analysis notebook (e.g. 'trend_seasonality')."""
    path = C.ANALYSIS_DIR / f"{name}.csv"
    if not path.exists():
        raise DatasetError(
            f"Analysis table not found: {path}. Run notebooks/02_multicity_analysis.ipynb first."
        )
    return pd.read_csv(path, encoding="utf-8-sig")


def load_city_index(index_type: str = "balanced") -> pd.DataFrame:
    """Monthly city index (date, city, pollutant, value).

    'balanced' uses only stations with data in every available month (composition-controlled);
    'all_stations' averages every qualified station of the month. Months without a value are dropped.
    """
    idx = load_analysis_table("city_monthly_index")
    idx = idx[idx["index_type"] == index_type].copy()
    idx["date"] = pd.to_datetime(idx["date"])
    return idx.dropna(subset=["value"]).sort_values(["pollutant", "city", "date"]).reset_index(drop=True)


def load_key_results() -> dict:
    """key_results.json exported by the analysis notebook."""
    import json

    path = C.ANALYSIS_DIR / "key_results.json"
    if not path.exists():
        raise DatasetError(f"Analysis results not found: {path}. Run notebooks/02_multicity_analysis.ipynb first.")
    return json.loads(path.read_text(encoding="utf-8"))
