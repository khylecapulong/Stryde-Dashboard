"""Campaign Ranking section — matches Figma frames "Dashboard" (23:42) and "Campaign Ranking- expanded" (141:935).

Figma specs used:
  * Title "CAMPAIGN RANKING" (Archivo Expanded Black Italic 36px)
  * Tabs TOP CAMPAIGNS / BOTTOM CAMPAIGNS: Archivo Bold Italic 24px; inactive at 30% white
  * KPI selector: 152 x 54 pill, radius 24, 1px white border, "CPA" Light Italic 24px + chevron
  * Card 1640 wide, radius 35, glass fill. Five rows:
      name Archivo Italic 32px (first SemiBold, others ExtraLight), thin vertical line, bar 41px tall
      bars: first rgba(0,157,255,.3), others rgba(0,157,255,.1)
  * Click a row: it expands — its value appears at the end of the bar (Archivo Medium 70px), a line below,
    then theme · platform · impressions · clicks · spend · conversions (Light Italic 24px).
    The other rows fade to 40%. Click it again to close.

Ranking rules: campaigns with at least $1,000 in spend (smaller ones are too noisy to rank) and a known platform.
Bar length shows how each campaign compares with #1 in the list (#1 = full length).
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from sections.key_metrics import _rolling_number

KPIS = {  # name: (higher is better, formatter)
    "CPA": (False, lambda v: f"${v:,.2f}"),
    "CPC": (False, lambda v: f"${v:,.2f}"),
    "CTR": (True, lambda v: f"{v:.2f}%"),
    "CVR": (True, lambda v: f"{v:.2f}%"),
}
MIN_SPEND = 1000
N_ROWS = 5
CARD_W = 1640


def _p(x: float) -> str:
    return f"{x / CARD_W * 100:.3f}%"


CSS = f"""
<style>
.cr-title {{ font-family: 'Archivo', sans-serif; font-weight: 900; font-style: italic; font-stretch: 125%;
  font-size: 36px; line-height: normal; color: #FFF; margin: 0 0 6px 2px; }}

/* header row: tabs left, KPI pill right */
div.st-key-cr-head {{ align-items: flex-end !important; justify-content: space-between; margin-bottom: 26px; }}
div.st-key-cr-tabs {{ gap: 28px !important; padding-left: 2px; }}
div.st-key-cr-tabs .stButton button {{ padding: 0; min-height: 0; height: auto; border: none; background: transparent;
  box-shadow: none; }}
div.st-key-cr-tabs .stButton button p {{ font-weight: 700; font-style: italic; font-size: 24px !important;
  color: rgba(255,255,255,0.3); transition: color .2s ease, text-shadow .2s ease; }}
div.st-key-cr-tabs .stButton button:hover p {{ color: rgba(255,255,255,0.75); text-shadow: 0 0 12px rgba(0,157,255,.5); }}
div.st-key-cr-tab-active .stButton button p {{ color: #FFF !important; }}

div.st-key-cr-kpi div[data-testid="stPopover"] > div > button, div.st-key-cr-kpi button[data-testid="stPopoverButton"] {{
  width: 152px; height: 54px; border-radius: 24px; border: 1px solid #FFF; background: transparent;
  transition: background .2s ease, box-shadow .2s ease; }}
div.st-key-cr-kpi button [data-testid="stIconMaterial"] {{ display: none; }}
div.st-key-cr-kpi button p::after {{ content: ""; display: inline-block; width: 11px; height: 11px; margin: 0 0 -1px 22px;
  border-left: 1px solid #FFF; border-top: 1px solid #FFF; transform: rotate(45deg); transition: transform .25s ease; }}
div.st-key-cr-kpi button[aria-expanded="true"] p::after {{ transform: rotate(225deg); margin-bottom: 6px; }}
div.st-key-cr-kpi button p {{ font-weight: 300; font-style: italic; font-size: 24px !important; color: #FFF; }}
div.st-key-cr-kpi button:hover {{ background: rgba(255,255,255,0.08); box-shadow: 0 0 16px rgba(0,157,255,.35); border-color: #FFF; }}
div[data-testid="stPopoverBody"] {{ background: rgba(4, 20, 32, 0.92); border: 1px solid rgba(255,255,255,.2);
  border-radius: 18px; backdrop-filter: blur(20px); min-width: 152px; }}
div[data-testid="stPopoverBody"] div[role="radiogroup"] label > div > div:first-child {{ display: none; }}
div[data-testid="stPopoverBody"] div[role="radiogroup"] label p {{ font-style: italic; font-size: 22px !important;
  color: rgba(255,255,255,.6); }}
div[data-testid="stPopoverBody"] div[role="radiogroup"] label:hover p,
div[data-testid="stPopoverBody"] div[role="radiogroup"] label:has(input:checked) p {{ color: #FFF; }}

/* the card */
div.st-key-cr-card {{ border-radius: 35px; padding: 101px 0 120px 0; gap: 0 !important; color: #FFF;
  background: rgba(0, 157, 255, 0.10); box-shadow: 0 4px 4px rgba(0, 0, 0, 0.25);
  backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px); position: relative;
  animation: km-fade-up .5s cubic-bezier(.2,.8,.2,1) both; }}
div.st-key-cr-card::before {{ content: ""; position: absolute; inset: 0; border-radius: inherit; padding: 1px;
  pointer-events: none; background: linear-gradient(135deg, rgba(220,238,255,0.42) 0%, rgba(255,255,255,0.12) 14%,
  rgba(255,255,255,0.05) 45%, rgba(255,255,255,0.08) 75%, rgba(170,215,255,0.38) 100%);
  -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0); -webkit-mask-composite: xor;
  mask-composite: exclude; }}

/* one row = artwork + an invisible button on top */
div[class*="st-key-cr-row-"] {{ position: relative; gap: 0 !important; transition: opacity .3s ease; }}
div[class*="st-key-cr-row-"] div[data-testid="stElementContainer"]:has(.stButton) {{
  position: absolute; inset: 0; width: 100% !important; height: 100%; z-index: 3; margin: 0; }}
div[class*="st-key-cr-row-"] .stButton, div[class*="st-key-cr-row-"] .stButton button {{
  width: 100%; height: 100%; opacity: 0; cursor: pointer; }}
div.st-key-cr-card div[data-testid="stMarkdownContainer"] {{ margin: 0; }}
.cr-row {{ position: relative; height: 41px; margin: 17px 0; }}
.cr-name {{ position: absolute; left: {_p(185)}; top: -2px; font-style: italic; font-size: 32px; line-height: 41px;
  font-weight: 200; white-space: nowrap; }}
.cr-row.first .cr-name {{ font-weight: 600; }}
.cr-bar {{ position: absolute; left: {_p(425)}; top: 0; height: 41px; width: var(--w); background: rgba(0,157,255,0.10);
  box-shadow: 0 4px 4px rgba(0,0,0,0.25); transform-origin: left center;
  animation: cr-grow .8s cubic-bezier(.2,.8,.2,1) both; animation-delay: var(--delay);
  transition: background .25s ease, box-shadow .25s ease; }}
.cr-row.first .cr-bar {{ background: rgba(0,157,255,0.30); }}
@keyframes cr-grow {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
.cr-name {{ animation: km-fade-up .45s ease both; animation-delay: var(--delay); }}
div[class*="st-key-cr-row-"]:hover .cr-bar {{ background: rgba(0,157,255,0.38);
  box-shadow: 0 4px 4px rgba(0,0,0,0.25), 0 0 22px rgba(0,157,255,0.35); }}
div[class*="st-key-cr-row-"]:hover .cr-name {{ text-shadow: 0 0 14px rgba(0,157,255,.55); }}
/* thin vertical rule beside the names, drawn per row so it skips the expanded row */
.cr-row::before {{ content: ""; position: absolute; left: {_p(392)}; top: -17px; bottom: -17px; width: 1px;
  background: rgba(255,255,255,0.6); }}
.cr-row.first::before {{ top: 0; }} .cr-row.last::before {{ bottom: 0; }}
.cr-row.cr-open::before {{ display: none; }}
div.st-key-cr-list {{ position: relative; gap: 0 !important; }}

/* expanded row */
.cr-open {{ position: relative; margin-bottom: 147px !important; }}
.cr-open .cr-bar {{ background: rgba(0,157,255,0.30); }}
.cr-val {{ position: absolute; right: calc(100% - {_p(425)} - var(--w) + 6px); top: -34px; font-weight: 500;
  font-size: 70px; line-height: 1; font-variant-numeric: tabular-nums; }}
.cr-val .reel {{ display: inline-block; height: 1em; overflow: hidden; vertical-align: top; }}
.cr-val .strip {{ display: flex; flex-direction: column; animation: km-roll var(--dur) cubic-bezier(.12,.75,.2,1) .15s both; }}
.cr-val .strip span {{ height: 1em; line-height: 1; }}
.cr-line {{ position: absolute; left: {_p(163)}; right: {_p(159)}; top: 69px; height: 1px; background: rgba(255,255,255,.75);
  transform-origin: left; animation: cr-grow .6s ease .1s both; }}
.cr-facts {{ position: absolute; left: {_p(186)}; right: {_p(159)}; top: 101px; display: flex; justify-content: space-between;
  font-weight: 300; font-style: italic; font-size: 24px; white-space: nowrap; animation: km-fade-up .5s ease .3s both; }}
.cr-faded {{ opacity: .4; }}
.cr-empty {{ padding: 20px {_p(185)}; font-style: italic; font-weight: 300; font-size: 24px; opacity: .7; }}
@media (prefers-reduced-motion: reduce) {{
  .cr-bar, .cr-name, .cr-val .strip, .cr-line, .cr-facts, div.st-key-cr-card {{ animation: none !important; }}
  .cr-val .strip {{ transform: translateY(var(--to)); }}
}}
</style>
"""


def _rank(data: pd.DataFrame, kpi: str, side: str) -> pd.DataFrame:
    d = data[(data["Channel"] != "Unknown") & (data["Spend"] >= MIN_SPEND) & (data["Conversions"] > 0)].copy()
    d["CPA"] = d["Spend"] / d["Conversions"]
    d["CPC"] = d["Spend"] / d["Clicks"]
    d["CTR"] = d["Clicks"] / d["Impressions"] * 100
    d["CVR"] = d["Conversions"] / d["Clicks"] * 100
    higher_better = KPIS[kpi][0]
    best_first = d.sort_values(kpi, ascending=not higher_better)
    rows = best_first.head(N_ROWS) if side == "top" else best_first.tail(N_ROWS).iloc[::-1]
    lead = rows[kpi].iloc[0] if len(rows) else 1
    # bar length relative to #1 in this list (#1 = 100%)
    if (side == "top") == higher_better:
        rows["bar"] = rows[kpi] / lead
    else:
        rows["bar"] = lead / rows[kpi]
    return rows


def _set(**kw) -> None:
    for k, v in kw.items():
        st.session_state[k] = v


def render(filtered: pd.DataFrame) -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    for k, v in {"cr_side": "top", "cr_kpi": "CPA", "cr_open": None}.items():
        st.session_state.setdefault(k, v)

    st.markdown('<div class="cr-title">CAMPAIGN RANKING</div>', unsafe_allow_html=True)
    with st.container(key="cr-head", horizontal=True):
        with st.container(key="cr-tabs", horizontal=True, width="content"):
            for side, label in [("top", "TOP CAMPAIGNS"), ("bottom", "BOTTOM CAMPAIGNS")]:
                with st.container(key="cr-tab-active" if st.session_state.cr_side == side else f"cr-tab-{side}",
                                  width="content"):
                    st.button(label, key=f"cr-btn-{side}", on_click=_set, kwargs={"cr_side": side, "cr_open": None})
        with st.container(key="cr-kpi", width="content"):
            with st.popover(st.session_state.cr_kpi):
                st.radio("Rank by", list(KPIS), key="cr_kpi", label_visibility="collapsed",
                         on_change=_set, kwargs={"cr_open": None})

    kpi, side = st.session_state.cr_kpi, st.session_state.cr_side
    rows = _rank(filtered, kpi, side)
    fmt = KPIS[kpi][1]
    opened = st.session_state.cr_open
    if opened not in set(rows["Campaign_ID"]):
        opened = st.session_state.cr_open = None

    with st.container(key="cr-card"):
        if rows.empty:
            st.markdown('<div class="cr-empty">No campaigns with at least $1,000 in spend match these filters.</div>',
                        unsafe_allow_html=True)
            return
        with st.container(key="cr-list"):
            for i, r in enumerate(rows.itertuples()):
                w = f"{r.bar * 1000 / CARD_W * 100:.2f}%"
                name = r.Campaign_ID.replace("-", " -")
                is_open = r.Campaign_ID == opened
                cls = "cr-row" + (" first" if i == 0 else "") + (" last" if i == len(rows) - 1 else "")
                faded = " cr-faded" if opened and not is_open else ""
                html = (f'<div class="{cls}{" cr-open" if is_open else ""}{faded}" style="--w:{w};--delay:{0.15 + i * 0.08:.2f}s">'
                        f'<span class="cr-name">{name}</span><span class="cr-bar"></span>')
                if is_open:
                    html += (f'<span class="cr-val">{_rolling_number(fmt(getattr(r, kpi)))}</span>'
                             f'<span class="cr-line"></span>'
                             f'<div class="cr-facts"><span>{r.Theme}</span><span>{r.Channel}</span>'
                             f'<span>Impressions: {r.Impressions:,.0f}</span><span>Clicks: {r.Clicks:,.0f}</span>'
                             f'<span>Spend: ${r.Spend:,.0f}</span><span>Conversions: {r.Conversions:,.0f}</span></div>')
                html += "</div>"
                with st.container(key=f"cr-row-{i}"):
                    st.markdown(html, unsafe_allow_html=True)
                    st.button(f"Details for {r.Campaign_ID}", key=f"cr-rowbtn-{i}", on_click=_set,
                              kwargs={"cr_open": None if is_open else r.Campaign_ID})
