"""Seasonal baseline forecast and its backtest. Pure numpy/pandas (no Streamlit), tested.

Model: monthly level = constant + one annual harmonic (sin/cos of 2*pi*t/12), fitted by least squares to the
city index. This is the 'harmonic' model of the analysis notebook (no trend term). The forecast range is
+/- 1.96 x the backtest RMSE (rolling origin, Jan-Oct 2026) for the nearest evaluated horizon (1, 3 or 6 months).
With only ten test months this range is approximate.
"""
import numpy as np
import pandas as pd

from . import config as C

Z = 1.96


def _design(t) -> np.ndarray:
    t = np.asarray(t, float)
    return np.column_stack([np.ones_like(t), np.sin(2 * np.pi * t / 12), np.cos(2 * np.pi * t / 12)])


def full_series(index: pd.DataFrame, city: str, pollutant: str) -> pd.Series:
    """The 34 analysis months as a Series (NaN where the index has no value)."""
    dates = pd.date_range(C.START_MONTH + "-01", C.END_MONTH + "-01", freq="MS")
    s = index[(index["city"] == city) & (index["pollutant"] == pollutant)].set_index("date")["value"]
    return s.reindex(dates)


def _fit(y: np.ndarray, upto: int | None = None) -> np.ndarray:
    y = y[: upto + 1] if upto is not None else y
    t = np.arange(len(y))
    m = ~np.isnan(y)
    return np.linalg.lstsq(_design(t[m]), y[m], rcond=None)[0]


def horizon_for_step(step: int) -> int:
    """Evaluated horizon (1, 3 or 6 months) whose error is used for a forecast `step` months ahead."""
    return 1 if step <= 1 else 3 if step <= 3 else 6


def backtest_rmse(eval_table: pd.DataFrame, city: str, pollutant: str, step: int, model: str = "harmonic") -> float:
    h = horizon_for_step(step)
    r = eval_table[(eval_table["city"] == city) & (eval_table["pollutant"] == pollutant)
                   & (eval_table["model"] == model) & (eval_table["h"] == h)]
    return float(r["RMSE"].iloc[0])


def seasonal_forecast(series: pd.Series, eval_table: pd.DataFrame, city: str, pollutant: str, horizon: int = 6) -> pd.DataFrame:
    """Forecast `horizon` months after the last month of `series`, with an approximate range."""
    y = series.to_numpy(float)
    beta = _fit(y)
    steps = np.arange(1, horizon + 1)
    fc = np.maximum(_design(len(y) - 1 + steps) @ beta, 0)
    rmse = np.array([backtest_rmse(eval_table, city, pollutant, int(s)) for s in steps])
    dates = pd.date_range(series.index[-1] + pd.offsets.MonthBegin(1), periods=horizon, freq="MS")
    return pd.DataFrame({"date": dates, "step": steps, "forecast": fc, "rmse": rmse,
                         "low": np.maximum(fc - Z * rmse, 0), "high": fc + Z * rmse})


def backtest(series: pd.Series, h: int = 1, first: int = 24) -> pd.DataFrame:
    """Rolling-origin forecasts for months `first`..end made `h` months earlier (same as the notebook)."""
    y = series.to_numpy(float)
    rows = []
    for tgt in range(first, len(y)):
        if np.isnan(y[tgt]):
            continue
        o = tgt - h
        hist = y[: o + 1]
        last = hist[~np.isnan(hist)][-1]
        sn = y[tgt - 12] if not np.isnan(y[tgt - 12]) else last
        harm = float((_design([tgt]) @ _fit(y, o))[0])
        rows.append({"date": series.index[tgt], "actual": y[tgt], "harmonic": harm, "naive": last, "snaive": sn})
    return pd.DataFrame(rows)
