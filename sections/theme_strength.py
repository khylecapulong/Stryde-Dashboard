"""Theme Strength section — radar of all four KPIs by campaign theme. Matches Figma frame "Dashboard" (23:42).

Figma specs used:
  * Title "THEME STRENGTH" (Archivo Expanded Black Italic 36px), subtitle Archivo Light 24px
  * Card 585 x 547, radius 35, fill rgba(0,157,255,.1)
  * Radar: diamond with CTR at the top, CVR right, CPC bottom, CPA left (Archivo Light Italic 14px)
  * Theme shapes (fill / outline):
      Black Friday rgba(211,52,122,.52) / #D3347A   Launch rgba(50,83,172,.43) / #3253AC
      Summer rgba(86,242,226,.25) / #56F2E2         Winter rgba(255,255,255,.26) / #FFFFFF
  * Legend: 36 x 35 swatches (radius 10, 1px outline) + Archivo Light Italic 14px labels

Each KPI is indexed so 100 = the 2023 average and further out = better (CPC and CPA are flipped,
because lower cost is better). Linked to Seasonality: when a heatmap tile is open, the radar shows that quarter.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

THEMES = {
    "Black Friday": ("rgba(211, 52, 122, 0.52)", "#D3347A"),
    "Launch": ("rgba(50, 83, 172, 0.43)", "#3253AC"),
    "Summer": ("rgba(86, 242, 226, 0.25)", "#56F2E2"),
    "Winter": ("rgba(255, 255, 255, 0.26)", "#FFFFFF"),
}
AXES = [("CTR", 0, -1, True), ("CVR", 1, 0, True), ("CPC", 0, 1, False), ("CPA", -1, 0, False)]
CX, CY, RX, RY = 299, 228, 178, 166        # radar centre and radii inside the 585 x 547 card (Figma)
LO, HI = 85, 115                            # index shown at the centre / at the outer diamond
CARD_W = 585


def _kpis(d: pd.DataFrame) -> dict:
    imp, clk, spend, conv = d["Impressions"].sum(), d["Clicks"].sum(), d["Spend"].sum(), d["Conversions"].sum()
    return {"CTR": clk / imp * 100 if imp else float("nan"), "CVR": conv / clk * 100 if clk else float("nan"),
            "CPC": spend / clk if clk else float("nan"), "CPA": spend / conv if conv else float("nan")}


CSS = """
<style>
.ts-title { font-family: 'Archivo', sans-serif; font-weight: 900; font-style: italic; font-stretch: 125%;
  font-size: 36px; line-height: normal; color: #FFF; margin: 0 0 0 4px; }
.ts-sub { font-weight: 300; font-size: 24px; line-height: normal; color: #FFF; margin: 12px 0 38px 4px; }
.ts-card { position: relative; height: 547px; border-radius: 35px; background: rgba(0, 157, 255, 0.10);
  border: 1px solid rgba(255, 255, 255, 0.10); box-shadow: 0 4px 4px rgba(0, 0, 0, 0.25);
  backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px); color: #FFF;
  animation: km-fade-up .5s cubic-bezier(.2,.8,.2,1) .1s both; }
.ts-card svg { position: absolute; left: 0; top: 0; width: 100%; height: 547px; overflow: visible; }
.ts-card svg text { font-family: 'Archivo', sans-serif; font-weight: 300; font-style: italic; font-size: 14px; fill: #FFF; }
.ts-shape { transform-box: view-box; transform-origin: 299px 228px; transition: opacity .3s ease;
  animation: ts-grow .9s cubic-bezier(.2,.8,.2,1) both; animation-delay: var(--delay); }
@keyframes ts-grow { from { transform: scale(0); opacity: 0; } to { transform: scale(1); opacity: 1; } }
.ts-leg { position: absolute; top: 472px; width: 36px; height: 35px; border-radius: 10px; box-sizing: border-box;
  box-shadow: 0 4px 4px rgba(0, 0, 0, 0.25); transition: opacity .3s ease; }
.ts-leg-l { position: absolute; top: 482px; font-weight: 300; font-style: italic; font-size: 14px; line-height: normal;
  white-space: nowrap; transition: opacity .3s ease; }
.ts-dim { opacity: .27; }
@media (prefers-reduced-motion: reduce) { .ts-card, .ts-shape { animation: none !important; } }
</style>
"""


def render(df_platform: pd.DataFrame, months: tuple[int, int], theme_filter: str | None,
           overall: dict, quarter: int | None = None) -> None:
    """df_platform: campaigns after the platform filter; months: selected range;
    theme_filter: selected theme or None; overall: 2023 KPIs (the 100 line);
    quarter: 1-4 when a Seasonality tile is open (the radar then shows that quarter)."""
    st.markdown(CSS, unsafe_allow_html=True)
    ms = [m for m in range(months[0], months[1] + 1)]
    if quarter:
        ms = [m for m in ms if (m - 1) // 3 + 1 == quarter]
    d = df_platform[df_platform["Month"].isin(ms)]

    scores = {}
    for theme in THEMES:
        k = _kpis(d[d["Theme"] == theme])
        scores[theme] = [(k[a] / overall[a] * 100) if hib else (overall[a] / k[a] * 100) if k[a] else float("nan")
                         for a, _, _, hib in AXES]

    # subtitle: the theme that leads on the most KPIs
    wins = {t: 0 for t in THEMES}
    for i in range(4):
        vals = {t: s[i] for t, s in scores.items() if not pd.isna(s[i])}
        if vals:
            wins[max(vals, key=vals.get)] += 1
    leader = max(wins, key=wins.get)
    scope = f" in Q{quarter}" if quarter else ""
    if wins[leader] == 0:
        sub = ""
    elif wins[leader] == 4:
        sub = f"{leader} leads on all KPIs{scope}"
    else:
        sub = f"{leader} leads on {wins[leader]} of 4 KPIs{scope}"
    st.markdown(f'<div class="ts-title">THEME STRENGTH</div><div class="ts-sub">{sub}</div>', unsafe_allow_html=True)

    # radar artwork (Figma coordinates; the SVG keeps its proportions when the card narrows)
    outer = " ".join(f"{CX + dx * RX},{CY + dy * RY}" for _, dx, dy, _ in AXES)
    svg = f'<polygon points="{outer}" fill="none" stroke="rgba(255,255,255,0.35)" stroke-width="1"/>'
    for i, (theme, (fill, line)) in enumerate(THEMES.items()):
        pts = []
        for (axis, dx, dy, _), v in zip(AXES, scores[theme]):
            f = 0 if pd.isna(v) else min(max((v - LO) / (HI - LO), 0.04), 1.08)
            pts.append(f"{CX + dx * RX * f:.1f},{CY + dy * RY * f:.1f}")
        dim = " ts-dim" if theme_filter and theme_filter != theme else ""
        svg += (f'<polygon class="ts-shape{dim}" points="{" ".join(pts)}" fill="{fill}" stroke="{line}" '
                f'stroke-width="1.5" stroke-linejoin="round" style="--delay:{0.25 + i * 0.12:.2f}s"/>')
    svg += (f'<text x="{CX}" y="{CY - RY - 12}" text-anchor="middle">CTR</text>'
            f'<text x="{CX}" y="{CY + RY + 24}" text-anchor="middle">CPC</text>'
            f'<text x="{CX - RX - 12}" y="{CY + 5}" text-anchor="end">CPA</text>'
            f'<text x="{CX + RX + 12}" y="{CY + 5}" text-anchor="start">CVR</text>')

    legend = ""
    for (theme, (fill, line)), sx, lx in zip(THEMES.items(), [49, 191, 312, 443], [97, 239, 360, 491]):
        dim = " ts-dim" if theme_filter and theme_filter != theme else ""
        legend += (f'<div class="ts-leg{dim}" style="left:{sx / CARD_W * 100:.2f}%;background:{fill};'
                   f'border:1px solid {line}"></div>'
                   f'<div class="ts-leg-l{dim}" style="left:{lx / CARD_W * 100:.2f}%">{theme}</div>')
    st.markdown(f'<div class="ts-card"><svg viewBox="0 0 {CARD_W} 547" preserveAspectRatio="xMidYMin meet" '
                f'role="img" aria-label="Radar of CTR, CVR, CPC and CPA by campaign theme">{svg}</svg>{legend}</div>',
                unsafe_allow_html=True)
