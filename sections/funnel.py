"""Conversion Funnel section — matches Figma frame "Dashboard" (23:42).

Figma specs used:
  * Title "CONVERSION FUNNEL": Archivo Expanded Black Italic 36px; subtitle Archivo Light 24px
  * Card: 1130 x 506, radius 35, fill rgba(0,157,255,0.1), shadow 0 4 4 rgba(0,0,0,.25)
  * Funnel artwork: the team's exported SVG layers (outer / middle / inner), each in two versions (v1, v2).
    The live funnel morphs slowly between v1 and v2 in a loop, each layer on its own cycle.
  * Stage labels: Archivo ExtraLight Italic 24px, two lines, centred in each third
  * Percentages: Archivo Medium 36px; captions Archivo ExtraLight Italic 14px
  * Two thin dividers between the stages
"""

from __future__ import annotations

import re
from pathlib import Path

import streamlit as st

from sections.key_metrics import _rolling_number

ASSETS = Path(__file__).resolve().parent.parent / "assets" / "funnel"
CARD_W, CARD_H = 1130, 506

# where each layer sits inside the card in Figma, and how far v2 is shifted relative to v1
LAYERS = {  # name: (x, y, v2 vertical offset, loop seconds)
    "outer": (2, 12.41, 7.09, 11),
    "middle": (5, 46.16, 19.84, 9),
    "inner": (5, 123, 12.48, 7),
}


def _parse(d: str):
    """Turn an SVG path made of M/C/L/V/H/Z into a start point and a list of cubic segments."""
    toks = re.findall(r"[MCLVHZ]|-?\d*\.?\d+(?:e-?\d+)?", d)
    segs, i, cur, start, cmd = [], 0, None, None, None
    while i < len(toks):
        if toks[i].isalpha():
            cmd = toks[i]
            i += 1
            if cmd == "Z":
                continue
        n = lambda k: float(toks[i + k])  # noqa: E731
        if cmd == "M":
            cur = start = (n(0), n(1)); i += 2
        elif cmd == "C":
            p1, p2, p3 = (n(0), n(1)), (n(2), n(3)), (n(4), n(5)); segs.append([p1, p2, p3]); cur = p3; i += 6
        else:
            p = (cur[0], n(0)) if cmd == "V" else (n(0), cur[1]) if cmd == "H" else (n(0), n(1))
            i += 1 if cmd in "VH" else 2
            segs.append([_lerp(cur, p, 1 / 3), _lerp(cur, p, 2 / 3), p]); cur = p
    return start, segs


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _to_d(start, segs, dy=0.0) -> str:
    f = lambda p: f"{p[0]:.2f} {p[1] + dy:.2f}"  # noqa: E731
    return f"M{f(start)}" + "".join(f"C{f(a)} {f(b)} {f(c)}" for a, b, c in segs) + "Z"


def _load(name: str, version: str):
    svg = (ASSETS / f"{name}{version}.svg").read_text()
    d = re.search(r' d="([^"]+)"', svg).group(1)
    fill = re.search(r'fill="(#[0-9A-Fa-f]{6})"', svg.split("<path", 1)[1]).group(1)
    opacity = re.search(r'fill-opacity="([\d.]+)"', svg).group(1)
    return _parse(d), fill, opacity


@st.cache_data(show_spinner=False)
def _layer_paths() -> list[tuple[str, str, str, str, float, float, int]]:
    """For each layer: (d for v1, d for v2, fill, opacity, x, y, seconds). Both versions get the
    same number of segments so the browser can morph one into the other."""
    out = []
    for name, (x, y, dy, secs) in LAYERS.items():
        (s1, g1), fill, op = _load(name, "v1")
        (s2, g2), _, _ = _load(name, "v2")
        if len(g2) == len(g1) + 1:  # outer v2 has one extra tiny straight piece: fold it into its neighbour
            k = next(i for i in range(len(g2) - 1)
                     if abs(g2[i][2][0] - g2[i + 1][2][0]) < 3 and abs(g2[i][2][1] - g2[i + 1][2][1]) < 3)
            g2[k][2] = g2[k + 1][2]
            del g2[k + 1]
        assert len(g1) == len(g2), name
        out.append((_to_d(s1, g1), _to_d(s2, g2, dy), fill, op, x, y, secs))
    return out


def _fmt(n: float) -> str:
    """84906356 -> 84.9M, 2559526 -> 2.6M, 320429 -> 320K"""
    if n >= 1e6:
        return f"{n / 1e6:.1f}M"
    if n >= 1e3:
        return f"{n / 1e3:.0f}K"
    return f"{n:,.0f}"


CSS = """
<style>
.fn-title { font-family: 'Archivo', sans-serif; font-weight: 900; font-style: italic; font-stretch: 125%;
  font-size: 36px; line-height: normal; color: #FFF; margin: 0; }
.fn-sub { font-weight: 300; font-size: 24px; line-height: normal; color: #FFF; opacity: .97; margin: 4px 0 20px 0; }
.fn-card { position: relative; height: 506px; border-radius: 35px; overflow: hidden;
  background: rgba(0, 157, 255, 0.10); border: 1px solid rgba(255, 255, 255, 0.10);
  box-shadow: 0 4px 4px rgba(0, 0, 0, 0.25); backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
  animation: km-fade-up .5s cubic-bezier(.2,.8,.2,1) both; }
.fn-card svg.art { position: absolute; inset: 0; width: 100%; height: 100%;
  animation: fn-reveal 1.6s cubic-bezier(.3,.7,.2,1) .25s both; }
@keyframes fn-reveal { from { clip-path: inset(0 100% 0 0); } to { clip-path: inset(0 0 0 0); } }
/* centred on a Figma x position: a fixed-width box shifted back by half its width
   (margin instead of transform, so the fade-in animation can't undo the centring) */
.fn-lab, .fn-pct, .fn-cap { position: absolute; width: 320px; margin-left: -160px; text-align: center; color: #FFF;
  white-space: nowrap; }
.fn-lab { font-weight: 200; font-style: italic; font-size: 24px; line-height: normal;
  animation: km-fade-up .6s ease .5s both; }
.fn-pct { font-weight: 500; font-size: 36px; line-height: 1; font-variant-numeric: tabular-nums; }
.fn-pct .reel { display: inline-block; height: 1em; overflow: hidden; vertical-align: top; }
.fn-pct .strip { display: flex; flex-direction: column; animation: km-roll var(--dur) cubic-bezier(.12,.75,.2,1) .6s both; }
.fn-pct .strip span { height: 1em; line-height: 1; }
.fn-cap { font-weight: 200; font-style: italic; font-size: 14px; line-height: normal;
  animation: km-fade-up .6s ease .9s both; }
@media (prefers-reduced-motion: reduce) {
  .fn-card, .fn-card svg.art, .fn-lab, .fn-cap, .fn-pct .strip { animation: none !important; }
  .fn-pct .strip { transform: translateY(var(--to)); }
}
</style>
"""


def render(impressions: float, clicks: float, conversions: float) -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    ctr = clicks / impressions * 100 if impressions else 0
    end = conversions / impressions * 100 if impressions else 0
    cvr = conversions / clicks * 100 if clicks else 0

    st.markdown(f'<div class="fn-title">CONVERSION FUNNEL</div>'
                f'<div class="fn-sub">{ctr:.1f}% of impressions get a click</div>', unsafe_allow_html=True)

    shapes = ""
    for d1, d2, fill, op, x, y, secs in _layer_paths():
        shapes += (f'<g transform="translate({x} {y})"><path d="{d1}" fill="{fill}" fill-opacity="{op}" '
                   f'stroke="rgba(170,215,255,0.38)" stroke-width="1" vector-effect="non-scaling-stroke">'
                   f'<animate attributeName="d" values="{d1};{d2};{d1}" dur="{secs}s" repeatCount="indefinite" '
                   f'calcMode="spline" keyTimes="0;0.5;1" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"/></path></g>')
    lines = ('<line x1="370" y1="-3" x2="378" y2="509" stroke="rgba(255,255,255,0.35)" stroke-width="1.5" '
             'vector-effect="non-scaling-stroke"/>'
             '<line x1="769" y1="-1" x2="777" y2="511" stroke="rgba(255,255,255,0.35)" stroke-width="1.5" '
             'vector-effect="non-scaling-stroke"/>')
    svg = (f'<svg class="art" viewBox="0 0 {CARD_W} {CARD_H}" preserveAspectRatio="none" aria-hidden="true">'
           f'{shapes}{lines}</svg>')

    def pos(cx):  # Figma x (in a 1130px card) -> percent, so text stays put when the card narrows
        return f"left:{cx / CARD_W * 100:.2f}%"

    stages = [("Impressions", impressions, 193, 15, "100%", 197, "Starting point", 193),
              ("Clicks", clicks, 576.5, 20, f"{ctr:.2f}%", 579, "of impressions", 577.5),
              ("Conversions", conversions, 948, 23, f"{end:.2f}%", 960, f"{cvr:.1f}% of clicks", 960)]
    text = ""
    for label, val, lx, ly, pct, px, cap, cx in stages:
        text += (f'<div class="fn-lab" style="{pos(lx)};top:{ly}px">{label}<br>{_fmt(val)}</div>'
                 f'<div class="fn-pct" style="{pos(px)};top:418px">{_rolling_number(pct)}</div>'
                 f'<div class="fn-cap" style="{pos(cx)};top:{453 if label != "Conversions" else 452}px">{cap}</div>')
    st.markdown(f'<div class="fn-card">{svg}{text}</div>', unsafe_allow_html=True)
