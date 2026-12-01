"""
STRYDE Marketing Campaign Dashboard
===================================

Interactive Streamlit dashboard for STRYDE, a fictional athletic apparel brand. It explores 1,703
digital marketing campaigns from 2023 across Facebook, Instagram, TikTok, Google Ads and Email.
The look follows the team's Figma design (dark glass style, Archivo font).

Pages
-----
- Home:      placeholder for now (see sections/home.py)
- Dashboard: filter sidebar + six linked sections
    1. Key metrics       - CPA / CPC / CTR / CVR; click a row to expand it
    2. Conversion funnel - impressions -> clicks -> conversions (animated artwork)
    3. Seasonality       - CPA heatmap by theme x quarter; click a tile for its breakdown
    4. Theme strength    - radar of all four KPIs by theme; follows the open heatmap tile
    5. Campaign ranking  - top / bottom 5 campaigns by a chosen KPI; click a campaign for details
  Every filter in the sidebar updates every section.

Run locally:   streamlit run app.py
Requirements:  see requirements.txt

AUTHORSHIP NOTE (for the Project 2 report)
------------------------------------------
This version was generated with Claude (Anthropic) from the team's Figma design. When GitHub Copilot
or a team member changes or adds code, mark it with:
    # === AI-GENERATED (GitHub Copilot): <what it does> ===
    # === STUDENT-WRITTEN (<name>): <what it does> ===
"""

from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

from sections import funnel, home, key_metrics, ranking, seasonality, shell, theme_strength

# ---------------------------------------------------------------------------
# WORKING DIRECTORY
# ---------------------------------------------------------------------------
# The project lives here on Khyle's computer. Change this line if the folder moves
# or if a teammate runs the app from their own computer.
#   Mac:      Path("/Users/khylecapulong/spyder/stryde_app")
#   Windows:  Path(r"C:\Users\khylecapulong\spyder\stryde_app")
PROJECT_DIR = Path("/Users/khylecapulong/spyder/stryde_app")

# Use PROJECT_DIR when it exists; otherwise fall back to the folder this file is in
# (so the app still runs on Streamlit Community Cloud or a teammate's laptop).
# (Only trusted if it really is the project folder, i.e. it contains this app.py and the data folder.)
APP_DIR = PROJECT_DIR if (PROJECT_DIR / "app.py").exists() and (PROJECT_DIR / "data").exists() \
    else Path(__file__).resolve().parent
os.chdir(APP_DIR)  # make APP_DIR the working directory for everything below

DATA_CANDIDATES = [
    APP_DIR / "data" / "cleaned_marketing_campaign_data.csv",
    APP_DIR / "data" / "cleaned_marketing_campaign_data.xlsx",
    APP_DIR / "cleaned_marketing_campaign_data.csv",
    APP_DIR / "cleaned_marketing_campaign_data.xlsx",
]
THEME_KEYS = {"BlackFriday": "Black Friday", "Launch": "Launch", "Summer": "Summer", "Winter": "Winter"}

st.set_page_config(page_title="STRYDE | Campaign Dashboard", page_icon="⚡", layout="wide",
                   initial_sidebar_state="expanded")


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_data() -> pd.DataFrame:
    """Load and clean the campaign file.

    * strip stray spaces from column names (e.g. " Campaign_ID ")
    * drop exact duplicate rows
    * parse dates and keep campaigns that start in 2023
    * take the theme from the campaign name ("Q4_Summer_CMP-00001" -> "Summer")
    * use the real start date for month and quarter (the "Q#" in names is unreliable)
    """
    path = next((p for p in DATA_CANDIDATES if p.exists()), None)
    if path is None:
        st.error("Dataset not found. Put cleaned_marketing_campaign_data.csv (or .xlsx) in a 'data' folder next to app.py.")
        st.stop()
    df = pd.read_excel(path) if path.suffix == ".xlsx" else pd.read_csv(path)
    df.columns = df.columns.str.strip()
    df = df.drop_duplicates()
    df["Campaign_ID"] = df["Campaign_ID"].astype(str).str.strip()
    df["Start_Date"] = pd.to_datetime(df["Start_Date"])
    df["End_Date"] = pd.to_datetime(df["End_Date"])
    df = df[df["Start_Date"].dt.year == 2023].copy()
    df["Theme"] = df["Campaign_Name"].str.split("_").str[1].map(THEME_KEYS)
    df["Month"] = df["Start_Date"].dt.month
    df["Quarter"] = df["Start_Date"].dt.quarter
    for col in ["Impressions", "Clicks", "Spend", "Conversions"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
    return df


def calculate_kpis(data: pd.DataFrame) -> dict:
    """CTR, CVR, CPC and CPA from summed totals (never averages of campaign rates), plus the totals."""
    imp, clk = data["Impressions"].sum(), data["Clicks"].sum()
    spend, conv = data["Spend"].sum(), data["Conversions"].sum()
    return {
        "CTR": clk / imp * 100 if imp else np.nan,
        "CVR": conv / clk * 100 if clk else np.nan,
        "CPC": spend / clk if clk else np.nan,
        "CPA": spend / conv if conv else np.nan,
        "Impressions": imp, "Clicks": clk, "Spend": spend, "Conversions": conv,
    }


def apply_filters(df: pd.DataFrame, sel: dict, use_theme: bool = True) -> pd.DataFrame:
    """Apply the sidebar filters (platform, theme, month range)."""
    out = df[df["Month"].between(*sel["months"])]
    if sel["platform"]:
        out = out[out["Channel"] == sel["platform"]]
    if use_theme and sel["theme"]:
        out = out[out["Theme"] == sel["theme"]]
    return out


def gap(px: int) -> None:
    st.markdown(f'<div style="height:{px}px"></div>', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
def dashboard_page() -> None:
    shell.init_state()
    df = load_data()
    sel = shell.selection()
    filtered = apply_filters(df, sel)
    k = calculate_kpis(filtered)
    overall = calculate_kpis(df)

    shell.render_nav(HOME_PAGE, DASHBOARD_PAGE, "dashboard")
    # page swipe: the dashboard slides in from the right (the nav stays put)
    st.markdown("""<style>
    div[data-testid="stMainBlockContainer"] > div > div[data-testid="stVerticalBlock"] > div:not(.st-key-sh-nav) {
      animation: db-swipe .6s cubic-bezier(.2, .8, .2, 1) backwards; }
    @keyframes db-swipe { from { transform: translateX(80px); opacity: 0; } to { transform: none; opacity: 1; } }
    @media (prefers-reduced-motion: reduce) {
      div[data-testid="stMainBlockContainer"] > div > div[data-testid="stVerticalBlock"] > div { animation: none; } }
    </style>""", unsafe_allow_html=True)
    shell.render_sidebar({"campaigns": len(filtered), "spend": k["Spend"], "conversions": k["Conversions"]})

    # row 1: key metrics + conversion funnel
    gap(180)
    left, _, right = st.columns([475, 35, 1130], gap=None)
    with left:
        quarterly = {n: [calculate_kpis(filtered[filtered["Quarter"] == q])[n] for q in range(1, 5)]
                     for n in key_metrics.KPI_ORDER}
        key_metrics.render(k, overall, quarterly, shell.is_unfiltered(), len(filtered))
    with right:
        funnel.render(k["Impressions"], k["Clicks"], k["Conversions"])

    # row 2: seasonality + theme strength (both use the platform filter; theme rows are faded, not removed)
    gap(65)
    by_platform = df if not sel["platform"] else df[df["Channel"] == sel["platform"]]
    left, _, right = st.columns([1015, 40, 585], gap=None)
    with left:
        seasonality.render(by_platform, sel["months"], sel["theme"], overall["CPA"])
    with right:
        open_tile = st.session_state.get("ss_open")
        theme_strength.render(by_platform, sel["months"], sel["theme"], overall,
                              open_tile[1] + 1 if open_tile else None)

    # row 3: campaign ranking
    gap(66)
    ranking.render(filtered)
    gap(160)


def home_page() -> None:
    shell.render_nav(HOME_PAGE, DASHBOARD_PAGE, "home")
    home.render(DASHBOARD_PAGE)


HOME_PAGE = st.Page(home_page, title="Home", url_path="home", default=True)
DASHBOARD_PAGE = st.Page(dashboard_page, title="Dashboard", url_path="dashboard")

if __name__ == "__main__":
    st.navigation([HOME_PAGE, DASHBOARD_PAGE], position="hidden").run()
