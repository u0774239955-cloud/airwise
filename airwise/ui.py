"""Shared page helpers so every page handles errors and layout the same way."""
import streamlit as st

from . import visuals
from .data import DatasetError


def page_setup(title: str, icon: str = "🌍") -> None:
    st.set_page_config(page_title=f"AirWise | {title}", page_icon=icon, layout="wide")
    st.markdown(visuals.CSS, unsafe_allow_html=True)


def load_or_stop(loader):
    """Call a cached loader; show a readable error instead of a traceback."""
    try:
        return loader()
    except DatasetError as exc:
        st.error(str(exc))
        st.stop()


def coming_soon(day: str, items: list[str]) -> None:
    st.info(f"Planned for {day}:\n\n" + "\n".join(f"- {i}" for i in items))


def sidebar_filters(months: list[str], single_pollutant: bool = True, default_cities=None):
    """Sidebar controls shared by the analysis pages. Returns (cities, pollutant, start, end)."""
    from . import config as C

    st.sidebar.header("Filters")
    cities = st.sidebar.multiselect("Cities", C.CITIES, default=default_cities or C.CITIES)
    pollutant = st.sidebar.selectbox("Pollutant", C.POLLUTANTS) if single_pollutant else None
    start, end = st.sidebar.select_slider("Period", options=months, value=(months[0], months[-1]))
    return cities, pollutant, start, end


def page_header(title: str, subtitle: str) -> None:
    """Compact banner at the top of an analysis page."""
    st.markdown(visuals.hero_html(title, subtitle, tall=False), unsafe_allow_html=True)


def footer() -> None:
    st.markdown('<div class="aw-foot">AirWise \u00b7 M.Sc. Data Science capstone \u00b7 Data: European Environment Agency (EEA) '
                'data viewer \u00b7 Monthly Air Quality Level in \u00b5g/m\u00b3</div>', unsafe_allow_html=True)
