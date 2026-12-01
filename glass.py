"""Shared glass style, matching the Figma glass cards.

Figma's glass surfaces have:
  * a light rim that is brightest at the top-left and bottom-right corners and fades along the edges
  * a soft sheen across the surface (slightly lighter towards the bottom-right)
  * background blur, and the drop shadow 0 4 4 rgba(0,0,0,.25)
Every card, tile, chip and swatch that is glass in the Figma file uses this.
"""

SURFACES = [
    ".km-card", ".km-row", ".fn-card", "div.st-key-ss-card", ".ts-card", ".ss-panel", ".ss-chip",
    ".ss-leg", ".ts-leg", 'div[class*="st-key-ss-tile-"] .stButton button',
]

_sel = ", ".join(SURFACES)
_before = ", ".join(f"{s}::before" for s in SURFACES)

CSS = f"""
<style>
{_sel} {{ position: relative;
  backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px); }}
/* the rim: a 1px gradient ring drawn with a mask, brightest where the light hits */
{_before} {{ content: ""; position: absolute; inset: 0; border-radius: inherit; padding: 1px; pointer-events: none;
  background: linear-gradient(135deg, rgba(220,238,255,0.42) 0%, rgba(255,255,255,0.12) 14%, rgba(255,255,255,0.05) 45%,
              rgba(255,255,255,0.08) 75%, rgba(170,215,255,0.38) 100%);
  -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
  -webkit-mask-composite: xor; mask-composite: exclude; z-index: 2; }}
/* the sheen, layered on top of each surface's own fill */
.km-card, .km-row, .fn-card, div.st-key-ss-card, .ts-card {{
  background: linear-gradient(135deg, rgba(255,255,255,0.035) 0%, rgba(255,255,255,0) 35%, rgba(255,255,255,0) 60%,
              rgba(120,190,255,0.10) 100%), rgba(0, 157, 255, 0.10) !important; }}
div[class*="st-key-ss-tile-"] .stButton button, .ss-chip, .ss-leg, .ts-leg, .ss-panel {{
  background-image: linear-gradient(135deg, rgba(255,255,255,0.03) 0%, rgba(255,255,255,0) 40%,
              rgba(255,255,255,0) 65%, rgba(255,255,255,0.025) 100%) !important; }}
/* cards drop their old flat outline; the rim replaces it */
.km-card, .km-row, .fn-card, div.st-key-ss-card, .ts-card {{ border-color: transparent !important; }}
/* legend swatches keep their own coloured outline from Figma, so no extra rim on them */
.ts-leg::before {{ display: none; }}
</style>
"""
