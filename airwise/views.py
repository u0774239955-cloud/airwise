"""Data preparation for dashboard pages. Pure pandas (no Streamlit/Plotly), so it is unit-tested."""
import pandas as pd

from . import config as C


def month_options(df: pd.DataFrame) -> list[str]:
    """Sorted 'YYYY-MM' strings available in the data (for the period slider)."""
    return sorted(df["year_month"].unique())


def filter_index(index: pd.DataFrame, cities, pollutant: str, start: str, end: str) -> pd.DataFrame:
    """City index rows for the chosen cities, one pollutant and a 'YYYY-MM' period (inclusive)."""
    lo, hi = pd.Timestamp(start + "-01"), pd.Timestamp(end + "-01")
    m = (index["pollutant"] == pollutant) & index["city"].isin(list(cities)) & index["date"].between(lo, hi)
    return index[m].sort_values(["city", "date"]).reset_index(drop=True)


def period_kpis(index: pd.DataFrame, cities, pollutant: str, start: str, end: str) -> list[dict]:
    """One dict per city: period mean, peak month, latest value and change vs the same month a year earlier.

    The year-earlier value is looked up in the full index, so it also works when the period
    starts at the latest month. `change` is None when that month has no value.
    """
    out = []
    window = filter_index(index, cities, pollutant, start, end)
    for city in cities:
        w = window[window["city"] == city]
        if w.empty:
            out.append({"city": city, "n": 0})
            continue
        last = w.iloc[-1]
        peak = w.loc[w["value"].idxmax()]
        prior = index[(index["city"] == city) & (index["pollutant"] == pollutant)
                      & (index["date"] == last["date"] - pd.DateOffset(years=1))]
        out.append({
            "city": city, "n": int(len(w)),
            "mean": float(w["value"].mean()),
            "peak": float(peak["value"]), "peak_date": peak["date"],
            "latest": float(last["value"]), "latest_date": last["date"],
            "change": float(last["value"] - prior["value"].iloc[0]) if len(prior) else None,
        })
    return out


def seasonal_profile(window: pd.DataFrame) -> pd.DataFrame:
    """Mean value by calendar month (1-12) and city for the months in `window`."""
    g = window.assign(month=window["date"].dt.month).groupby(["city", "month"], as_index=False)["value"].mean()
    return g


def station_summary(df: pd.DataFrame, city: str, pollutant: str, start: str, end: str) -> pd.DataFrame:
    """Per-station mean, min, max and number of qualified months in the period (station-level rows only)."""
    s = df[(df["city"] == city) & (df["pollutant"] == pollutant) & (df["data_level"] == "station")
           & df["year_month"].between(start, end)]
    if s.empty:
        return pd.DataFrame(columns=["station_name", "station_area", "station_type", "mean", "min", "max", "months"])
    g = s.groupby("station_name", observed=True).agg(
        station_area=("station_area", "first"), station_type=("station_type", "first"),
        mean=("monthly_mean_ugm3", "mean"), min=("monthly_mean_ugm3", "min"),
        max=("monthly_mean_ugm3", "max"), months=("monthly_mean_ugm3", "size"),
    ).reset_index()
    return g.sort_values("mean", ascending=False).reset_index(drop=True)


def station_series(df: pd.DataFrame, city: str, pollutant: str, start: str, end: str, stations=None) -> pd.DataFrame:
    s = df[(df["city"] == city) & (df["pollutant"] == pollutant) & (df["data_level"] == "station")
           & df["year_month"].between(start, end)]
    if stations is not None:
        s = s[s["station_name"].isin(list(stations))]
    return s[["date", "station_name", "monthly_mean_ugm3"]].sort_values(["station_name", "date"]).reset_index(drop=True)


def pollutant_corr(index: pd.DataFrame, city: str, start: str, end: str, method: str = "pearson") -> pd.DataFrame:
    """Correlation matrix between pollutants for one city's monthly index over the period.

    Needs at least 6 common months, otherwise an empty matrix is returned.
    """
    lo, hi = pd.Timestamp(start + "-01"), pd.Timestamp(end + "-01")
    w = index[(index["city"] == city) & index["date"].between(lo, hi)]
    wide = w.pivot(index="date", columns="pollutant", values="value")
    wide = wide[[p for p in C.POLLUTANTS if p in wide.columns]].dropna()
    if len(wide) < 6:
        return pd.DataFrame()
    return wide.corr(method=method)


def threshold_counts(annual: pd.DataFrame, pollutant: str) -> pd.DataFrame:
    """Station-years per city and reference class (WHO 2021 / EU 2030) for one pollutant."""
    a = annual[annual["pollutant"] == pollutant]
    t = a.groupby(["city", "class"]).size().rename("station_years").reset_index()
    full = pd.MultiIndex.from_product([C.CITIES, C.CLASS_ORDER], names=["city", "class"]).to_frame(index=False)
    return full.merge(t, how="left", on=["city", "class"]).fillna({"station_years": 0}).astype({"station_years": int})


def anomaly_long(anom: pd.DataFrame, pollutant: str) -> pd.DataFrame:
    """Robust z-scores in wide form (rows = city series, columns = months) for one pollutant."""
    rows = anom[anom["series"].str.endswith(f"· {pollutant}")].copy()
    rows["city"] = rows["series"].str.split(" · ").str[0]
    wide = rows.drop(columns="series").set_index("city")
    wide.columns = pd.to_datetime(wide.columns)
    return wide.reindex([c for c in C.CITIES if c in wide.index])


def snapshot(index: pd.DataFrame, months: int = 12) -> pd.DataFrame:
    """Mean of each city's last `months` available index values per pollutant, as multiples of
    the WHO 2021 and EU 2030 annual reference values."""
    out = []
    for (city, pol), g in index.groupby(["city", "pollutant"]):
        g = g.sort_values("date").tail(months)
        mean = float(g["value"].mean())
        out.append({"city": city, "pollutant": pol, "mean": mean, "months": int(len(g)),
                    "x_who": mean / C.WHO2021[pol], "x_eu2030": mean / C.EU2030[pol]})
    return pd.DataFrame(out)


def anomaly_all(anom: pd.DataFrame) -> pd.DataFrame:
    """All robust z-scores in long form: date, city, pollutant, z."""
    long = anom.melt(id_vars="series", var_name="date", value_name="z")
    long["date"] = pd.to_datetime(long["date"])
    parts = long["series"].str.split(" · ", expand=True)
    long["city"], long["pollutant"] = parts[0], parts[1]
    return long.drop(columns="series").dropna(subset=["z"])


def episode_month(long: pd.DataFrame, month: str) -> pd.DataFrame:
    """z-scores of all city-pollutant series in one 'YYYY-MM' month."""
    return long[long["date"] == pd.Timestamp(month + "-01")].reset_index(drop=True)


def sync_table(sync: pd.DataFrame, series: str = "anomaly") -> pd.DataFrame:
    s = sync[sync["series"] == series].copy()
    s["plus"], s["minus"] = s["ci_high"] - s["r"], s["r"] - s["ci_low"]
    return s.reset_index(drop=True)
