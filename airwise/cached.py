"""Streamlit-cached wrappers around airwise.data (imported only by app pages)."""
import pandas as pd
import streamlit as st

from . import data


@st.cache_data(show_spinner="Loading air-quality data...")
def get_full_dataset() -> pd.DataFrame:
    """All records, including those that failed the coverage rule."""
    return data.load_dataset(qualified_only=False)


@st.cache_data(show_spinner=False)
def get_dataset() -> pd.DataFrame:
    """Qualified records only: the default for every analysis page."""
    full = get_full_dataset()
    return full[full["qualified"]].reset_index(drop=True)


@st.cache_data(show_spinner=False)
def get_city_index(index_type: str = "balanced") -> pd.DataFrame:
    return data.load_city_index(index_type)


@st.cache_data(show_spinner=False)
def get_analysis_table(name: str) -> pd.DataFrame:
    return data.load_analysis_table(name)


@st.cache_data(show_spinner=False)
def get_key_results() -> dict:
    return data.load_key_results()
