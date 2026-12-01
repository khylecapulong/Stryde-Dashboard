"""Key Metrics section — built to match Figma frames "Dashboard" (23:42) and
"Key metrics - expanded" (140:638).

Figma specs used:
  * Section title: Archivo Expanded Black Italic, 36px, white
  * Expanded card: 475 x 199, radius 35, fill rgba(0,157,255,0.1), shadow 0 4 4 rgba(0,0,0,.25)
      - label: Archivo Medium 24px; value: Archivo Medium 70px
      - sparkline: 154 x 84 white line, right side
      - comparison line: white triangle + Archivo Light 14px, e.g. "3% higher than the 2023 average"
  * Collapsed rows: 475 x 86, radius 25, same fill; label left / value right, Archivo Medium 24px
  * Clicking a collapsed row expands it in place; the others collapse.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

KPI_ORDER = ["CPA", "CPC", "CTR", "CVR"]
FORMATS = {
    "CPA": lambda v: f"${v:,.2f}",
    "CPC": lambda v: f"${v:,.2f}",
    "CTR": lambda v: f"{v:.2f}%",
    "CVR": lambda v: f"{v:.2f}%",
}

CSS = """
<style>
.km-title { font-family: 'Archivo', sans-serif; font-weight: 900; font-style: italic; font-stretch: 125%;
  font-size: 36px; line-height: normal; color: #FFFFFF; margin: 0 0 53px 0; }

/* shared glass card */
.km-card, .km-row {
  background: rgba(0, 157, 255, 0.10);
  border: 1px solid rgba(255, 255, 255, 0.10);
  box-shadow: 0 4px 4px rgba(0, 0, 0, 0.25);
  backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
  font-family: 'Archivo', sans-serif; color: #FFFFFF; box-sizing: border-box; width: 100%;
}

/* expanded card */
.km-card { position: relative; height: 199px; border-radius: 35px; padding: 25px 23px 0 23px; }
.km-card .lab { font-weight: 500; font-size: 24px; line-height: normal; }
.km-card .val { font-weight: 500; font-size: 70px; line-height: 1; margin-top: 20px; letter-spacing: -0.5px; }
/* trend line: 154px wide in the 475px card, 116px wide in the 403px card (sidebar open), like Figma */
.km-card .spark { position: absolute; top: 58px; right: calc(41% - 144px); width: calc(52.8% - 97px); height: 84px; }
.km-card .chg { position: absolute; left: 26px; top: 150px; display: flex; align-items: center; gap: 8px;
  font-weight: 300; font-size: 14px; }

/* collapsed row */
.km-row { height: 86px; border-radius: 25px; padding: 0 31px 0 28px; display: flex;
  align-items: center; justify-content: space-between; font-weight: 500; font-size: 24px; }

/* make the whole collapsed row clickable: the (invisible) button sits on top of the row */
div[class*="st-key-kmrow-"] { position: relative; gap: 0 !important; }
div[class*="st-key-kmrow-"] div[data-testid="stElementContainer"]:has(.stButton) {
  position: absolute; inset: 0; width: 100% !important; height: 100%; z-index: 3; margin: 0; }
div[class*="st-key-kmrow-"] .stButton, div[class*="st-key-kmrow-"] .stButton button {
  width: 100%; height: 86px; opacity: 0; cursor: pointer; }
div.st-key-km-stack { gap: 17px !important; }

/* ---- hover (clickable rows only) ---- */
.km-row { transition: transform .25s ease, border-color .25s ease, background-color .25s ease, box-shadow .25s ease; }
div[class*="st-key-kmrow-"]:hover .km-row {
  transform: translateY(-3px);
  background: rgba(0, 157, 255, 0.16);
  border-color: rgba(255, 255, 255, 0.28);
  box-shadow: 0 8px 18px rgba(0, 0, 0, 0.35), 0 0 22px rgba(0, 157, 255, 0.25);
}

/* ---- loading animations ---- */
@keyframes km-fade-up { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
.km-card, .km-row { animation: km-fade-up .5s cubic-bezier(.2,.8,.2,1) both; }
/* line graph draws itself */
@keyframes km-draw { to { stroke-dashoffset: 0; } }
.km-card .spark polyline { stroke-dasharray: 1; stroke-dashoffset: 1; animation: km-draw 1.3s ease-out .35s forwards; }
/* slot-machine number: each digit is a reel that spins from 0 to its value */
.km-card .val .reel { display: inline-block; height: 1em; overflow: hidden; vertical-align: top; }
.km-card .val .strip { display: flex; flex-direction: column; animation: km-roll var(--dur) cubic-bezier(.12,.75,.2,1) .2s both; }
.km-card .val .strip span { height: 1em; line-height: 1; }
.km-card .val { font-variant-numeric: tabular-nums; }
@keyframes km-roll { from { transform: translateY(0); } to { transform: translateY(var(--to)); } }
@media (prefers-reduced-motion: reduce) {
  .km-card, .km-row, .km-card .val .strip, .km-card .spark polyline { animation: none !important; stroke-dashoffset: 0; }
  .km-card .val .strip { transform: translateY(var(--to)); }
}
div.st-key-km-stack div[data-testid="stMarkdown"], div.st-key-km-stack div[data-testid="stMarkdownContainer"] {
  margin: 0 !important; }
</style>
"""


def _sparkline(values: list[float]) -> str:
    """Quarterly trend (Q1-Q4) as a white SVG line (154 x 84), like the Figma vector.

    values: the KPI for each quarter, already computed from quarterly totals.
    """
    pts = [(i, v) for i, v in enumerate(values) if not pd.isna(v)]
    if len(pts) < 2:
        return ""
    lo, hi = min(v for _, v in pts), max(v for _, v in pts)
    span = (hi - lo) or 1
    w, h, pad = 154, 84, 2
    steps = len(values) - 1
    coords = " ".join(
        f"{pad + i / steps * (w - 2 * pad):.1f},{pad + (1 - (v - lo) / span) * (h - 2 * pad):.1f}" for i, v in pts
    )
    return (f'<svg class="spark" viewBox="0 0 {w} {h}" preserveAspectRatio="none" aria-hidden="true">'
            f'<polyline points="{coords}" pathLength="1" fill="none" stroke="#FFFFFF" stroke-width="2" '
            f'stroke-linejoin="round" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg>')


def _rolling_number(text: str) -> str:
    """Slot-machine effect: every digit spins through 0-9 twice, then stops on its value.
    Digits further right spin a little longer, like a counter settling."""
    out, i = [], 0
    for ch in text:
        if ch.isdigit():
            d = int(ch)
            digits = "".join(f"<span>{n % 10}</span>" for n in range(20 + d + 1))
            dur = 1.1 + i * 0.12
            out.append(f'<span class="reel"><span class="strip" style="--to:-{20 + d}em;--dur:{dur:.2f}s">'
                       f"{digits}</span></span>")
            i += 1
        else:
            out.append(f"<span>{ch}</span>")
    # screen readers get the plain value; the spinning reels are hidden from them
    return (f'<span style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">{text}</span>'
            f'<span aria-hidden="true">{"".join(out)}</span>')


def _comparison_line(name: str, value: float, overall: float, is_unfiltered: bool, n_campaigns: int) -> str:
    """Subtitle under the big number: how the current selection compares with the 2023 average
    across all campaigns. With no filters applied, the value *is* the average, so say that instead."""
    if is_unfiltered:
        text, tri = f"Across all {n_campaigns:,} campaigns in 2023", None
    elif value is None or pd.isna(value) or not overall:
        return ""
    else:
        pct = (value - overall) / overall * 100
        if abs(pct) < 0.5:
            text, tri = "In line with the 2023 average", None
        else:
            text = f"{abs(pct):.0f}% {'higher' if pct > 0 else 'lower'} than the 2023 average"
            tri = "0,12 7,0 14,12" if pct > 0 else "0,0 14,0 7,12"
    icon = (f'<svg width="14" height="12" viewBox="0 0 14 12" aria-hidden="true">'
            f'<polygon points="{tri}" fill="#FFFFFF"/></svg>') if tri else ""
    return f'<div class="chg">{icon}{text}</div>'


def render(kpis: dict, overall: dict, quarterly: dict[str, list[float]],
           is_unfiltered: bool, n_campaigns: int) -> None:
    """Draw the section.

    kpis:          current values for CPA, CPC, CTR, CVR (from the filtered data)
    overall:       the same KPIs for all 2023 campaigns (the comparison baseline)
    quarterly:     4 quarterly values per KPI (for the trend line)
    is_unfiltered: True when no platform/theme/time filter is applied
    n_campaigns:   number of campaigns in the current selection
    """
    st.markdown(CSS, unsafe_allow_html=True)
    st.session_state.setdefault("kpi_open", "CPA")
    st.markdown('<div class="km-title">KEY METRICS</div>', unsafe_allow_html=True)

    with st.container(key="km-stack"):
        for idx, name in enumerate(KPI_ORDER):
            value = kpis.get(name)
            shown = "–" if value is None or pd.isna(value) else FORMATS[name](value)
            if name == st.session_state.kpi_open:
                st.markdown(
                    f'<div class="km-card"><div class="lab">{name}</div><div class="val">{_rolling_number(shown)}</div>'
                    f'{_sparkline(quarterly[name])}'
                    f'{_comparison_line(name, value, overall[name], is_unfiltered, n_campaigns)}</div>',
                    unsafe_allow_html=True)
            else:
                with st.container(key=f"kmrow-{name}"):
                    st.markdown(f'<div class="km-row" style="animation-delay:{idx * 0.08:.2f}s">'
                                f'<span>{name}</span><span>{shown}</span></div>',
                                unsafe_allow_html=True)
                    if st.button(f"Expand {name}", key=f"kmbtn-{name}"):
                        st.session_state.kpi_open = name
                        st.rerun()
