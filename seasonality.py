"""Seasonality section — matches Figma frames "Dashboard" (23:42) and "Seasonality - expanded" (140:758).

Figma specs used (card 1015 x 547, radius 35, fill rgba(0,157,255,.1)):
  * Title "SEASONALITY" (Archivo Expanded Black Italic 36px) and subtitle (Archivo Light 24px), indented 26px
  * Quarter headers Q1-Q4 and theme labels: Archivo Light Italic 24px
  * Tiles 185 x 68, radius 17, shadow 0 4 4 rgba(0,0,0,.25), no text:
      costlier rgba(255,0,26,.3) · about average rgba(255,255,255,.3) · cheaper rgba(0,132,255,.35)
  * Legend: 49 x 43 swatches (radius 10) + Archivo Light Italic 14px labels
  * Clicking a tile opens the detail panel (772 x 327, tile colour, radius 17) over the grid:
      left  - "CPA", the value (Archivo Medium 70px) and a one-sentence platform comparison (Light 14px)
      right - CPA by platform as thin bars (4px, track rgba(255,255,255,.18), white fill), labels Italic 14px 60%
              and three chips (136 x 49, radius 17) for CPC / CTR / CVR
      the selected quarter, theme and legend item stay white; everything else fades to 27%
  * Clicking the panel closes it.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from sections.key_metrics import _rolling_number

THEMES = ["Black Friday", "Launch", "Summer", "Winter"]
PLATFORMS = ["Facebook", "Instagram", "TikTok", "Google Ads", "Email"]
CARD_W, CARD_H = 1015, 547
TILE_X = [192, 387, 584, 779]          # tile left edges inside the card (Figma)
TILE_Y = [86, 173, 259, 345]           # tile top edges inside the card (Figma)
TILE_W, TILE_H = 185, 68
Q_X = [266, 463, 660, 855]             # quarter header left edges
ROW_LABEL_Y = [100, 186, 280, 366]
COLORS = {"Costlier": "rgba(255, 0, 26, 0.3)", "About average": "rgba(255, 255, 255, 0.3)",
          "Cheaper than avg": "rgba(0, 132, 255, 0.35)"}
NO_DATA = "rgba(255, 255, 255, 0.06)"


def _pct(x: float) -> str:
    return f"{x / CARD_W * 100:.3f}%"


def _category(cpa: float, overall: float) -> str | None:
    if cpa is None or pd.isna(cpa):
        return None
    diff = (cpa - overall) / overall
    if diff > 0.02:
        return "Costlier"
    if diff < -0.02:
        return "Cheaper than avg"
    return "About average"


def _kpis(d: pd.DataFrame) -> dict:
    imp, clk, spend, conv = d["Impressions"].sum(), d["Clicks"].sum(), d["Spend"].sum(), d["Conversions"].sum()
    return {"CPA": spend / conv if conv else float("nan"), "CPC": spend / clk if clk else float("nan"),
            "CTR": clk / imp * 100 if imp else float("nan"), "CVR": conv / clk * 100 if clk else float("nan")}


CSS = """
<style>
.ss-title { font-family: 'Archivo', sans-serif; font-weight: 900; font-style: italic; font-stretch: 125%;
  font-size: 36px; line-height: normal; color: #FFF; margin: 0 0 0 26px; }
.ss-sub { font-weight: 300; font-size: 24px; line-height: normal; color: #FFF; margin: 4px 0 46px 28px; }

div.st-key-ss-card { position: relative !important; height: 547px !important; min-height: 547px; border-radius: 35px; gap: 0 !important;
  background: rgba(0, 157, 255, 0.10); border: 1px solid rgba(255, 255, 255, 0.10);
  box-shadow: 0 4px 4px rgba(0, 0, 0, 0.25); backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
  animation: km-fade-up .5s cubic-bezier(.2,.8,.2,1) both; }
div.st-key-ss-card > div { position: absolute !important; margin: 0 !important; pointer-events: none; }
div.st-key-ss-card > div[class*="st-key-ss-tile-"], div.st-key-ss-card > div.st-key-ss-close { pointer-events: auto; }
div.st-key-ss-card div[data-testid="stMarkdownContainer"] { margin: 0; }

/* static artwork layer (labels, legend, detail panel) */
div.st-key-ss-card > div:has(.ss-art) { inset: 0; pointer-events: none; z-index: 1; }
.ss-art { position: absolute; inset: 0; width: 100%; height: 547px; color: #FFF; }
.ss-q, .ss-row { position: absolute; font-weight: 300; font-style: italic; font-size: 24px; line-height: normal;
  transition: opacity .3s ease; white-space: nowrap; }
.ss-row { left: 26px; }
.ss-dim { opacity: .27; }
.ss-leg { position: absolute; top: 452px; width: 49px; height: 43px; border-radius: 10px;
  box-shadow: 0 4px 4px rgba(0, 0, 0, 0.25); transition: opacity .3s ease; }
.ss-leg-l { position: absolute; top: 466px; font-weight: 300; font-style: italic; font-size: 14px; line-height: normal;
  transition: opacity .3s ease; }

/* tiles = real buttons, positioned on the Figma grid */
div[class*="st-key-ss-tile-"] .stButton button {
  width: 100%; height: 68px; min-height: 68px; padding: 0; border: none; border-radius: 17px;
  background: var(--tile); box-shadow: 0 4px 4px rgba(0, 0, 0, 0.25), inset 0 1px 0 rgba(255, 255, 255, 0.12);
  font-size: 0; color: transparent; cursor: pointer;
  transition: transform .25s ease, box-shadow .25s ease, filter .25s ease;
  animation: km-fade-up .45s cubic-bezier(.2,.8,.2,1) both; animation-delay: var(--delay); }
div[class*="st-key-ss-tile-"] .stButton button:hover {
  transform: translateY(-3px); filter: brightness(1.35) saturate(1.15);
  box-shadow: 0 10px 18px rgba(0, 0, 0, 0.4), 0 0 22px rgba(0, 157, 255, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.25); }
div[class*="st-key-ss-tile-"] .stButton button:disabled { cursor: default; opacity: .27; filter: none; transform: none; }

/* detail panel */
.ss-panel { position: absolute; top: 86px; height: 327px; border-radius: 17px; overflow: hidden;
  box-shadow: 0 4px 4px rgba(0, 0, 0, 0.25), inset 0 1px 0 rgba(255, 255, 255, 0.12); display: flex;
  animation: ss-open .55s cubic-bezier(.2,.8,.2,1) both; }
@keyframes ss-open { from { clip-path: var(--from); } to { clip-path: inset(0 0 0 0 round 17px); } }
.ss-left { position: relative; width: 284px; flex: none; border-right: 1px solid rgba(255, 255, 255, 0.35); }
.ss-left .lab { position: absolute; left: 32px; top: 127px; font-weight: 300; font-style: italic; font-size: 14px; }
.ss-left .val { position: absolute; left: 32px; top: 148px; font-weight: 500; font-size: 70px; line-height: 1;
  font-variant-numeric: tabular-nums; }
.ss-left .val .reel { display: inline-block; height: 1em; overflow: hidden; vertical-align: top; }
.ss-left .val .strip { display: flex; flex-direction: column; animation: km-roll var(--dur) cubic-bezier(.12,.75,.2,1) .25s both; }
.ss-left .val .strip span { height: 1em; line-height: 1; }
.ss-left .txt { position: absolute; left: 32px; top: 228px; width: 230px; font-weight: 300; font-size: 14px;
  line-height: normal; animation: km-fade-up .5s ease .45s both; }
.ss-left .txt b { font-weight: 700; }
.ss-right { position: relative; flex: 1; padding: 37px 25px 0 32px; }
.ss-bar-row { display: flex; align-items: center; gap: 21px; height: 17px; margin-bottom: 22px; }
.ss-bar-row .pl { width: 74px; flex: none; text-align: right; font-style: italic; font-size: 14px;
  color: rgba(255, 255, 255, 0.6); white-space: nowrap; }
.ss-bar-row .tr { position: relative; flex: 1; height: 4px; border-radius: 2px; background: rgba(255, 255, 255, 0.18); }
.ss-bar-row .fi { position: absolute; left: 0; top: 0; height: 4px; border-radius: 2px; background: #FFF;
  width: var(--w); animation: ss-grow .9s cubic-bezier(.2,.8,.2,1) both; animation-delay: var(--delay); }
@keyframes ss-grow { from { width: 0; } to { width: var(--w); } }
.ss-chips { position: absolute; right: 24px; top: 250px; display: flex; gap: 11px; }
.ss-chip { position: relative; width: 136px; height: 49px; border-radius: 17px; box-shadow: 0 4px 4px rgba(0, 0, 0, 0.25),
  inset 0 1px 0 rgba(255, 255, 255, 0.15); animation: km-fade-up .45s ease both; animation-delay: var(--delay); }
.ss-chip .k { position: absolute; right: 14px; top: 6px; font-weight: 300; font-style: italic; font-size: 12px; opacity: .6; }
.ss-chip .v { position: absolute; right: 14px; top: 19px; font-weight: 300; font-style: italic; font-size: 20px; }

/* the whole panel is one invisible close button on top */
div.st-key-ss-close { z-index: 3; top: 86px !important; height: 327px; }
div.st-key-ss-close .stButton button { width: 100%; height: 327px; opacity: 0; cursor: pointer; }
div.st-key-ss-card:has(div.st-key-ss-close:hover) .ss-panel {
  box-shadow: 0 10px 22px rgba(0, 0, 0, 0.4), 0 0 26px rgba(0, 157, 255, 0.25), inset 0 1px 0 rgba(255, 255, 255, 0.2); }

@media (prefers-reduced-motion: reduce) {
  div.st-key-ss-card, div[class*="st-key-ss-tile-"] .stButton button, .ss-panel, .ss-left .txt,
  .ss-bar-row .fi, .ss-chip, .ss-left .val .strip { animation: none !important; }
  .ss-left .val .strip { transform: translateY(var(--to)); }
}
</style>
"""


def render(df_platform: pd.DataFrame, months: tuple[int, int], theme_filter: str | None, overall_cpa: float) -> None:
    """Draw the section.

    df_platform:  campaigns after the platform filter (the time range and theme are handled here)
    months:       selected (from, to) month range
    theme_filter: selected theme, or None for all themes (other theme rows are faded)
    overall_cpa:  2023 CPA across all campaigns (the colour scale's 'average')
    """
    st.markdown(CSS, unsafe_allow_html=True)
    st.session_state.setdefault("ss_open", None)

    def q_months(q: int) -> list[int]:
        return [m for m in range(3 * q - 2, 3 * q + 1) if months[0] <= m <= months[1]]

    # subtitle: best and worst theme for the current filters
    in_range = df_platform[df_platform["Month"].between(*months)]
    ranked = sorted(((t, _kpis(in_range[in_range["Theme"] == t])["CPA"]) for t in THEMES),
                    key=lambda r: (pd.isna(r[1]), r[1]))
    ranked = [r for r in ranked if not pd.isna(r[1])]
    sub = f"{ranked[0][0]} is the most efficient theme; {ranked[-1][0]} is the least." if len(ranked) > 1 else ""
    st.markdown(f'<div class="ss-title">SEASONALITY</div><div class="ss-sub">{sub}</div>', unsafe_allow_html=True)

    # tile values
    cells = {}
    for r, theme in enumerate(THEMES):
        for c in range(4):
            ms = q_months(c + 1)
            d = df_platform[(df_platform["Theme"] == theme) & (df_platform["Month"].isin(ms))]
            k = _kpis(d) if ms else None
            cells[(r, c)] = {"months": ms, "data": d, "kpis": k,
                             "cat": _category(k["CPA"], overall_cpa) if k else None}

    opened = st.session_state.ss_open
    if opened and not cells[tuple(opened)]["months"]:
        opened = st.session_state.ss_open = None

    with st.container(key="ss-card"):
        # --- artwork: headers, row labels, legend, and the detail panel when open
        art = ""
        for c in range(4):
            dim = (opened and opened[1] != c) or not cells[(0, c)]["months"]
            art += f'<div class="ss-q{" ss-dim" if dim else ""}" style="left:{_pct(Q_X[c])};top:37px">Q{c + 1}</div>'
        for r, theme in enumerate(THEMES):
            dim = (opened and opened[0] != r) or (theme_filter and theme_filter != theme)
            art += f'<div class="ss-row{" ss-dim" if dim else ""}" style="top:{ROW_LABEL_Y[r]}px">{theme}</div>'
        open_cat = cells[tuple(opened)]["cat"] if opened else None
        for (name, color), sx, lx in zip(COLORS.items(), [199, 386, 629], [264, 465, 707]):
            dim = " ss-dim" if open_cat and open_cat != name else ""
            art += (f'<div class="ss-leg{dim}" style="left:{_pct(sx)};background:{color}"></div>'
                    f'<div class="ss-leg-l{dim}" style="left:{_pct(lx)}">{name}</div>')
        if opened:
            art += _panel(cells[tuple(opened)], tuple(opened))
        st.markdown(f'<div class="ss-art">{art}</div>', unsafe_allow_html=True)

        # --- tiles (clickable)
        css_pos = ""
        for (r, c), cell in cells.items():
            key = f"ss-tile-{r}-{c}"
            color = COLORS.get(cell["cat"], NO_DATA)
            faded = theme_filter and theme_filter != THEMES[r]
            css_pos += (f"div.st-key-{key} {{ left:{_pct(TILE_X[c])}; top:{TILE_Y[r]}px; width:{_pct(TILE_W)};"
                        f" --tile:{color}; --delay:{(r * 4 + c) * 0.03 + .15:.2f}s;"
                        f"{' opacity:.27;' if faded else ''} }}")
            if not opened:
                label = f"{THEMES[r]} Q{c + 1}"
                if st.button(label, key=key, disabled=not cell["months"] or cell["cat"] is None):
                    st.session_state.ss_open = (r, c)
                    st.rerun()
        if opened:
            css_pos += f"div.st-key-ss-close {{ left:{_pct(TILE_X[0])}; width:{_pct(772)}; }}"
            if st.button("Close tile details", key="ss-close"):
                st.session_state.ss_open = None
                st.rerun()
        st.markdown(f"<style>{css_pos}</style>", unsafe_allow_html=True)


def _panel(cell: dict, pos: tuple[int, int]) -> str:
    r, c = pos
    k, d = cell["kpis"], cell["data"]
    color = COLORS[cell["cat"]]
    by_platform = []
    for p in PLATFORMS:
        v = _kpis(d[d["Channel"] == p])["CPA"]
        if not pd.isna(v):
            by_platform.append((p, v))
    sentence = ""
    if len(by_platform) > 1:
        lo = min(by_platform, key=lambda t: t[1])
        hi = max(by_platform, key=lambda t: t[1])
        sentence = (f"Within this tile, <b>{lo[0]}</b> was the cheapest platform (${lo[1]:.2f}) and "
                    f"<b>{hi[0]}</b> the most expensive (${hi[1]:.2f}).")
    scale = max(v for _, v in by_platform) * 1.12 if by_platform else 1
    bars = "".join(f'<div class="ss-bar-row"><span class="pl">{p}</span><span class="tr">'
                   f'<span class="fi" style="--w:{v / scale * 100:.1f}%;--delay:{0.35 + i * 0.07:.2f}s"></span>'
                   f'</span></div>' for i, (p, v) in enumerate(by_platform))
    chips = "".join(f'<div class="ss-chip" style="background:{color};--delay:{0.6 + i * 0.08:.2f}s">'
                    f'<span class="k">{name}</span><span class="v">{val}</span></div>'
                    for i, (name, val) in enumerate([("CPC", f"${k['CPC']:.2f}"), ("CTR", f"{k['CTR']:.2f}%"),
                                                     ("CVR", f"{k['CVR']:.2f}%")]))
    # the panel grows out of the clicked tile
    top = TILE_Y[r] - 86
    left_pct = (TILE_X[c] - TILE_X[0]) / 772 * 100
    right_pct = 100 - (TILE_X[c] + TILE_W - TILE_X[0]) / 772 * 100
    bottom = 327 - top - TILE_H
    cpa_text = f"${k['CPA']:.2f}"
    grow_from = f"inset({top}px {right_pct:.2f}% {bottom}px {left_pct:.2f}% round 17px)"
    return (f'<div class="ss-panel" style="left:{_pct(TILE_X[0])};width:{_pct(772)};background:{color};--from:{grow_from}">'
            f'<div class="ss-left"><span class="lab">CPA</span>'
            f'<span class="val">{_rolling_number(cpa_text)}</span>'
            f'<span class="txt">{sentence}</span></div>'
            f'<div class="ss-right">{bars}<div class="ss-chips">{chips}</div></div></div>')
