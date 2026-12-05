"""Plotly figure builders. Each takes already-prepared DataFrames from airwise.views."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from . import config as C

_LAYOUT = dict(template="plotly_white", margin=dict(l=10, r=10, t=50, b=10), legend_title_text="")


def _finish(fig: go.Figure, title: str, ytitle: str | None = None, height: int = 430) -> go.Figure:
    fig.update_layout(title=title, height=height, **_LAYOUT)
    if ytitle:
        fig.update_yaxes(title_text=ytitle)
    return fig


def trend_chart(window: pd.DataFrame, pollutant: str, show_refs: bool = True) -> go.Figure:
    """Monthly city index lines with optional WHO 2021 / EU 2030 annual reference lines."""
    fig = px.line(window, x="date", y="value", color="city", markers=True,
                  color_discrete_map=C.CITY_COLORS, category_orders={"city": C.CITIES},
                  labels={"value": f"{pollutant} ({C.UNIT})", "date": "", "city": "City"})
    fig.update_traces(hovertemplate="%{x|%b %Y}: %{y:.1f} " + C.UNIT)
    if show_refs:
        fig.add_hline(y=C.WHO2021[pollutant], line_dash="dot", line_color="#555",
                      annotation_text=f"WHO 2021 annual guideline ({C.WHO2021[pollutant]})",
                      annotation_position="bottom left")
        fig.add_hline(y=C.EU2030[pollutant], line_dash="dash", line_color="#999",
                      annotation_text=f"EU 2030 annual limit ({C.EU2030[pollutant]})",
                      annotation_position="top left")
    return _finish(fig, f"{pollutant}: monthly city index")


def seasonal_chart(profile: pd.DataFrame, pollutant: str) -> go.Figure:
    names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    fig = px.line(profile, x="month", y="value", color="city", markers=True,
                  color_discrete_map=C.CITY_COLORS, category_orders={"city": C.CITIES},
                  labels={"value": f"{pollutant} ({C.UNIT})", "month": "", "city": "City"})
    fig.update_xaxes(tickmode="array", tickvals=list(range(1, 13)), ticktext=names)
    return _finish(fig, f"{pollutant}: average by calendar month (selected period)")


def station_bar(summary: pd.DataFrame, city: str, pollutant: str) -> go.Figure:
    s = summary.sort_values("mean")
    fig = px.bar(s, x="mean", y="station_name", orientation="h", color="station_type",
                 hover_data={"min": ":.1f", "max": ":.1f", "months": True, "station_area": True},
                 labels={"mean": f"Mean {pollutant} ({C.UNIT})", "station_name": "", "station_type": "Station type"})
    return _finish(fig, f"{city}: average {pollutant} by station", height=max(300, 26 * len(s) + 120))


def station_lines(series: pd.DataFrame, city: str, pollutant: str) -> go.Figure:
    fig = px.line(series, x="date", y="monthly_mean_ugm3", color="station_name",
                  labels={"monthly_mean_ugm3": f"{pollutant} ({C.UNIT})", "date": "", "station_name": "Station"})
    return _finish(fig, f"{city}: monthly {pollutant} by station")


def multi_pollutant_chart(index: pd.DataFrame, cities, normalise: bool) -> go.Figure:
    """One panel per pollutant. normalise=True rescales each series to its period mean = 100."""
    d = index[index["city"].isin(list(cities))].copy()
    ycol, ylab = "value", f"Level ({C.UNIT})"
    if normalise:
        d["rel"] = d["value"] / d.groupby(["city", "pollutant"])["value"].transform("mean") * 100
        ycol, ylab = "rel", "Index (period mean = 100)"
    fig = px.line(d, x="date", y=ycol, color="city", facet_row="pollutant",
                  color_discrete_map=C.CITY_COLORS,
                  category_orders={"city": C.CITIES, "pollutant": C.POLLUTANTS},
                  labels={ycol: ylab, "date": "", "city": "City"})
    fig.update_yaxes(matches=None)
    fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))
    fig = _finish(fig, "Pollutants side by side", height=720)
    fig.update_yaxes(title_text="")
    fig.add_annotation(text=ylab, textangle=-90, xref="paper", yref="paper", x=-0.06, y=0.5, showarrow=False)
    return fig


def corr_heatmap(corr: pd.DataFrame, city: str, method: str) -> go.Figure:
    fig = px.imshow(corr, zmin=-1, zmax=1, color_continuous_scale="RdBu_r", text_auto=".2f", aspect="auto")
    return _finish(fig, f"{city}: {method.capitalize()} correlation of monthly city index", height=360)


def anomaly_heatmap(wide: pd.DataFrame, pollutant: str) -> go.Figure:
    z = wide.copy()
    z.columns = [c.strftime("%Y-%m") for c in z.columns]
    fig = px.imshow(z, zmin=-3, zmax=3, color_continuous_scale="RdBu_r", aspect="auto",
                    labels=dict(color="Robust z"))
    fig.update_xaxes(tickangle=-60, side="bottom")
    return _finish(fig, f"{pollutant}: monthly anomaly after removing trend and season (red = unusually high)", height=300)


def threshold_chart(counts: pd.DataFrame, pollutant: str) -> go.Figure:
    fig = px.bar(counts, x="city", y="station_years", color="class",
                 color_discrete_map=C.CLASS_COLORS, category_orders={"class": C.CLASS_ORDER, "city": C.CITIES},
                 labels={"station_years": "Station-years", "city": "", "class": "Annual mean class"})
    return _finish(fig, f"{pollutant}: station-years by WHO 2021 / EU 2030 class", height=380)


def snapshot_chart(snap: pd.DataFrame) -> go.Figure:
    fig = px.bar(snap, x="pollutant", y="x_who", color="city", barmode="group",
                 color_discrete_map=C.CITY_COLORS, category_orders={"city": C.CITIES, "pollutant": C.POLLUTANTS},
                 hover_data={"mean": ":.1f", "x_eu2030": ":.2f"},
                 labels={"x_who": "Multiple of WHO 2021 annual guideline", "pollutant": "", "city": "City"})
    fig.add_hline(y=1, line_dash="dot", line_color="#555", annotation_text="WHO 2021 guideline", annotation_position="top left")
    return _finish(fig, "Last 12 months: how far above the WHO guideline?", height=400)


def episode_bar(month_rows: pd.DataFrame, month_label: str) -> go.Figure:
    fig = px.bar(month_rows, x="pollutant", y="z", color="city", barmode="group",
                 color_discrete_map=C.CITY_COLORS, category_orders={"city": C.CITIES, "pollutant": C.POLLUTANTS},
                 labels={"z": "Robust z-score", "pollutant": "", "city": "City"})
    fig.add_hline(y=0, line_color="#999")
    fig.update_yaxes(range=[-3.5, 3.5])
    return _finish(fig, f"{month_label}: deviation from the normal level (after removing trend and season)", height=380)


def sync_chart(tbl: pd.DataFrame) -> go.Figure:
    fig = px.scatter(tbl, x="r", y="pair", facet_col="pollutant", error_x="plus", error_x_minus="minus",
                     category_orders={"pollutant": C.POLLUTANTS},
                     labels={"r": "Correlation of anomalies", "pair": ""})
    fig.add_vline(x=0, line_color="#999")
    fig.update_xaxes(range=[-0.7, 1.05])
    fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))
    return _finish(fig, "Do cities have unusual months at the same time? (95% block-bootstrap interval)", height=330)


def forecast_chart(history: pd.Series, fc: pd.DataFrame, city: str, pollutant: str) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=history.index, y=history.values, mode="lines+markers", name="Observed",
                             line=dict(color=C.CITY_COLORS[city])))
    fig.add_trace(go.Scatter(x=fc["date"], y=fc["high"], mode="lines", line=dict(width=0), showlegend=False,
                             hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=fc["date"], y=fc["low"], mode="lines", line=dict(width=0), fill="tonexty",
                             fillcolor="rgba(120,120,120,0.25)", name="Approx. range (±1.96 × backtest RMSE)",
                             hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=fc["date"], y=fc["forecast"], mode="lines+markers", name="Seasonal baseline",
                             line=dict(color="#333", dash="dash")))
    fig.update_yaxes(title_text=f"{pollutant} ({C.UNIT})")
    return _finish(fig, f"{city} {pollutant}: seasonal baseline forecast")


def backtest_chart(bt: pd.DataFrame, city: str, pollutant: str, h: int) -> go.Figure:
    fig = go.Figure()
    for col, name, style in [("actual", "Observed", dict(color=C.CITY_COLORS[city])),
                             ("harmonic", "Seasonal baseline", dict(color="#333", dash="dash")),
                             ("naive", "Naive (last value)", dict(color="#999", dash="dot")),
                             ("snaive", "Seasonal naive (same month last year)", dict(color="#E69F00", dash="dot"))]:
        fig.add_trace(go.Scatter(x=bt["date"], y=bt[col], mode="lines+markers", name=name, line=style))
    fig.update_yaxes(title_text=f"{pollutant} ({C.UNIT})")
    return _finish(fig, f"{city} {pollutant}: forecasts made {h} month(s) ahead, Jan–Oct 2026", height=400)
