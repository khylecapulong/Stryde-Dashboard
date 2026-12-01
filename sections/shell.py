"""Page shell — fixed gradient background, top navigation and the filter sidebar.

Built to match Figma frames "Dashboard" (23:42, sidebar closed) and
"filter panel - design" (41:281, sidebar open).

Figma specs used:
  * Background: Figma gradient, softened by Khyle: 230.66deg, black to 84%, then a soft fade to 75% blue; fixed while scrolling
  * Closed: 98px rail on the left with a thin vertical line and the "tune" icon; content starts at x=161
  * Open:   365px panel, line on its right edge; content starts at x=410 (it shifts and narrows)
  * Nav:    HOME / DASHBOARD, Archivo Italic 24px; current page white, other page 60% white
  * Filter group labels: Archivo Thin Italic 14px + small chevron
  * Options: Archivo Italic 24px, 60% white; selected option Archivo SemiBold Italic, white
  * Period chips: 44px pills, radius 27, 1px white border, Archivo Italic 24px; selected fill rgba(255,255,255,.27)
  * FROM / TO: Archivo Italic 20px, month on the right; 4px track rgba(255,255,255,.18), white fill, 13px white knob
  * Divider, then totals (14px: numbers SemiBold Italic, words ExtraLight Italic, 25px line height)
  * RESET FILTERS: 44px pill, 1px white border, Archivo Italic 24px
"""

from __future__ import annotations

import streamlit as st

PLATFORMS = ["All Platforms", "Facebook", "Instagram", "TikTok", "Google Ads", "Email"]
PLATFORM_VALUES = {"All Platforms": None, "Facebook": "Facebook", "Instagram": "Instagram",
                   "TikTok": "TikTok", "Google Ads": "Google Ads", "Email": "Email"}
THEMES = ["All Themes", "Black Friday", "Launch", "Summer", "Winter"]
PERIODS = {"Full year": (1, 12), "Q1": (1, 3), "Q2": (4, 6), "Q3": (7, 9), "Q4": (10, 12)}
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

# Material Symbols "tune" (the icon used in the Figma file), white
TUNE_SVG = ("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 -960 960 960'>"
            "<path fill='white' d='M440-120v-240h80v80h320v80H520v80h-80Zm-320-80v-80h240v80H120Zm160-160v-80H120"
            "v-80h160v-80h80v240h-80Zm160-80v-80h400v80H440Zm160-160v-240h80v80h160v80H680v80h-80Zm-480-80v-80h400"
            "v80H120Z'/></svg>")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Archivo:ital,wdth,wght@0,62..125,100..900;1,62..125,100..900&display=swap');

/* ---------- page + fixed background ---------- */
html, body, .stApp, .stApp *:not([data-testid="stIconMaterial"]) { font-family: 'Archivo', sans-serif; }
.stApp {
  /* the Figma gradient, sized to the screen and pinned: blue glow rises from the bottom-left corner */
  background: #000 linear-gradient(230.66deg, #000000 84%, rgba(77, 142, 202, 0.25) 92%, rgba(77, 142, 202, 0.75) 100%) top left / 100% 100% no-repeat fixed;
  color: #FFFFFF;
}
header[data-testid="stHeader"], header[data-testid="stHeader"] * { background: transparent; pointer-events: none !important; }
/* the screen-fit zoom shrinks anything sized to the window; stretch the page back to full height */
div[data-testid="stAppViewContainer"] > div:has(> [data-testid="stMain"]), [data-testid="stMain"],
section[data-testid="stSidebar"] { height: 100% !important; max-height: none !important; }
div[data-testid="stToolbarActions"], div[data-testid="stMainMenu"], div[data-testid="stAppDeployButton"],
div[data-testid="stDecoration"], div[data-testid="stStatusWidget"], #MainMenu, footer { display: none !important; }

/* content position: closed = starts at 161px, open = starts 45px after the 365px panel */
.block-container { max-width: none !important; padding: 20px 119px 120px 161px !important; }
div.st-key-sh-nav p { line-height: normal !important; }
/* sidebar open: scale the whole canvas down to the Figma "filters open" frame (1640 -> 1391 px wide)
   so every section keeps its proportions instead of squeezing its fixed-size internals */
.stApp:has(section[data-testid="stSidebar"][data-collapsed="false"]) .block-container {
  zoom: 0.848; padding-left: 62px !important; padding-right: 62px !important; }

/* closed rail: thin line at x=98, full height, fixed */
.stApp::before { content: ""; position: fixed; top: 0; bottom: 0; left: 98px; width: 1px;
  background: rgba(255, 255, 255, 0.35); z-index: 1; pointer-events: none; transition: opacity .3s ease; }
.stApp:has(section[data-testid="stSidebar"][data-collapsed="false"])::before { opacity: 0; }

/* ---------- sidebar toggle ----------
   Streamlit's own open/close buttons are pinned to the window, so they are hidden here and
   clicked by our icon (.sh-toggle), which sits in the page and scrolls with it. */
button[data-testid="stExpandSidebarButton"], div[data-testid="stSidebarCollapsedControl"],
div[data-testid="stSidebarCollapseButton"] { position: fixed !important; left: -9999px !important;
  opacity: 0 !important; pointer-events: none !important; }
div[data-testid="stSidebarHeader"] { display: none !important; }
.sh-toggle { display: inline-flex; align-items: center; gap: 6px; height: 41px; padding: 0 8px; cursor: pointer;
  border-radius: 10px; opacity: .95; transition: transform .25s ease, opacity .25s ease, filter .25s ease; }
.sh-toggle img { width: 34px; height: 34px; display: block; }
.sh-toggle svg { width: 14px; height: 14px; display: block; transition: transform .25s ease; }
.sh-toggle:hover { opacity: 1; transform: scale(1.08); filter: drop-shadow(0 0 8px rgba(0, 157, 255, .55)); }
.sh-toggle:hover svg { transform: translateX(3px); }
.sh-toggle.sh-hide:hover svg { transform: translateX(-3px); }
/* closed: icon sits in the rail, level with HOME / DASHBOARD */
div.st-key-sh-nav { position: relative; overflow: visible; }
div.st-key-sh-nav div[data-testid="stElementContainer"]:has(.sh-toggle-wrap) { position: absolute !important;
  left: -158px; top: 50%; transform: translateY(calc(-50% - 6px)); width: auto !important; z-index: 5; }
.stApp:has(section[data-testid="stSidebar"][data-collapsed="false"]) div.st-key-sh-nav
  div[data-testid="stElementContainer"]:has(.sh-toggle-wrap) { display: none; }
/* the script holder takes no space */
div[data-testid="stElementContainer"]:has(> div[data-testid="stHtml"]) { display: none; }
/* open: icon + hide arrow at the top of the panel (scrolls with the panel) */
div.st-key-sh-side-toggle { margin: 17px 0 38px -8px; }

/* ---------- sidebar panel ---------- */
section[data-testid="stSidebar"] { background: transparent !important; }
section[data-testid="stSidebar"][data-collapsed="false"] { width: 365px !important; min-width: 365px !important;
  max-width: 365px !important; border-right: 1px solid rgba(255, 255, 255, 0.35); }
section[data-testid="stSidebar"] > div { background: transparent !important; }
div[data-testid="stSidebarContent"] { padding: 0 !important; }
div[data-testid="stSidebarUserContent"] { padding: 0 50px 60px 28px !important; }
div[data-testid="stSidebarResizer"] { display: none; }
section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] { gap: 0 !important; }

/* group label + chevron (expander) */
section[data-testid="stSidebar"] div[data-testid="stExpander"], section[data-testid="stSidebar"] details,
section[data-testid="stSidebar"] details * { border: none !important; box-shadow: none !important; }
section[data-testid="stSidebar"] details { background: transparent !important; margin: 0; }
section[data-testid="stSidebar"] details summary { padding: 0 !important; min-height: 0; }
section[data-testid="stSidebar"] details summary span { padding: 0 !important; gap: 0 !important; margin: 0 !important; }
section[data-testid="stSidebar"] details summary span > div:has([data-testid="stMarkdownContainer"]) { margin-left: -16px !important; }
section[data-testid="stSidebar"] details summary span[data-testid="stIconMaterial"],
section[data-testid="stSidebar"] details summary svg { display: none !important; }
section[data-testid="stSidebar"] details summary, section[data-testid="stSidebar"] details summary:hover {
  background: transparent !important; }
section[data-testid="stSidebar"] details summary p { font-weight: 100 !important; font-style: italic; font-size: 14px !important;
  letter-spacing: .02em; color: #FFFFFF; display: inline-flex; align-items: center; gap: 12px; margin: 0; }
section[data-testid="stSidebar"] details summary p::after { content: ""; width: 6px; height: 6px; margin-top: -4px;
  border-right: 1px solid #FFF; border-bottom: 1px solid #FFF; transform: rotate(45deg); transition: transform .25s ease; }
section[data-testid="stSidebar"] details:not([open]) summary p::after { transform: rotate(-45deg); margin-top: 0; }
section[data-testid="stSidebar"] details > div { padding: 18px 0 0 0 !important; }
section[data-testid="stSidebar"] details summary:hover p { opacity: .8; }

/* option lists (radio) */
section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] { gap: 7px; padding-left: 27px; }
section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label { margin: 0; padding: 0; cursor: pointer; }
section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label > div > div:first-child { display: none; }
section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label p { font-style: italic; font-weight: 400; font-size: 24px !important;
  line-height: 32px; color: rgba(255, 255, 255, 0.6); transition: color .2s ease, transform .2s ease; }
section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label:hover p { color: #FFFFFF; transform: translateX(4px); }
section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) p { color: #FFFFFF; font-weight: 600; }

/* period chips (pills) */
section[data-testid="stSidebar"] div[data-testid="stButtonGroup"] { margin: 7px 0 0 -6px; }
section[data-testid="stSidebar"] div[data-testid="stButtonGroup"] > div { gap: 13px 9px; flex-wrap: wrap; }
section[data-testid="stSidebar"] div[data-testid="stButtonGroup"] button {
  height: 44px; min-height: 44px; padding: 0 22px; border-radius: 27px !important; border: 1px solid #FFFFFF !important;
  background: transparent !important; color: #FFFFFF !important; transition: background .2s ease, box-shadow .2s ease; }
section[data-testid="stSidebar"] div[data-testid="stButtonGroup"] button p { font-style: italic; font-size: 24px !important; font-weight: 400; }
section[data-testid="stSidebar"] div[data-testid="stButtonGroup"] button:hover {
  background: rgba(255, 255, 255, 0.12) !important; box-shadow: 0 0 14px rgba(0, 157, 255, 0.35); }
section[data-testid="stSidebar"] div[data-testid="stButtonGroup"] button[kind$="Active"],
section[data-testid="stSidebar"] div[data-testid="stButtonGroup"] button[aria-checked="true"] {
  background: rgba(255, 255, 255, 0.27) !important; }

/* FROM / TO */
.sh-range-row { display: flex; justify-content: space-between; font-style: italic; font-size: 20px; color: #FFF;
  margin: 0; line-height: 24px; }
.sh-range-row.first { margin-top: 56px; }
.sh-range-row.second { margin-top: 22px; }
.sh-group-gap-platform { height: 88px; } .sh-group-gap-theme { height: 70px; }
section[data-testid="stSidebar"] div[data-testid="stSlider"] { padding: 0 6px 0 4px; margin-top: -2px; }
section[data-testid="stSidebar"] div[data-testid="stSlider"] label { display: none; }
section[data-testid="stSidebar"] div[data-testid="stSliderTickBar"],
section[data-testid="stSidebar"] div[data-testid="stSliderThumbValue"] { display: none !important; }
section[data-testid="stSidebar"] div[data-baseweb="slider"] > div > div { height: 4px !important; border-radius: 2px; }
section[data-testid="stSidebar"] div[data-baseweb="slider"] div[role="slider"] {
  width: 13px !important; height: 13px !important; background: #FFFFFF !important; border: none !important;
  box-shadow: none !important; transition: box-shadow .2s ease, transform .2s ease; }
section[data-testid="stSidebar"] div[data-baseweb="slider"] div[role="slider"]:hover {
  transform: scale(1.25); box-shadow: 0 0 10px rgba(0, 157, 255, 0.8) !important; }

/* divider, totals, reset */
.sh-divider { height: 1px; background: rgba(255, 255, 255, 0.6); margin: 56px 0 14px 1px; width: 274px; }
.sh-totals { font-style: italic; font-size: 14px; line-height: 25px; color: #FFF; margin: 0 0 44px 0; }
.sh-totals b { font-weight: 600; }
.sh-totals span { font-weight: 200; }
section[data-testid="stSidebar"] .stButton button {
  width: 277px; height: 44px; min-height: 44px; border-radius: 27px; border: 1px solid #FFFFFF;
  background: transparent; color: #FFFFFF; transition: background .2s ease, box-shadow .2s ease; }
section[data-testid="stSidebar"] .stButton button p { font-style: italic; font-size: 24px !important; font-weight: 400; }
section[data-testid="stSidebar"] .stButton button:hover {
  background: rgba(255, 255, 255, 0.12); border-color: #FFFFFF; color: #FFFFFF; box-shadow: 0 0 16px rgba(0, 157, 255, 0.35); }

/* ---------- top nav ---------- */
.sh-nav { display: flex; gap: 44px; margin: 0 0 0 0; }
div.st-key-sh-nav { flex-direction: row !important; gap: 44px !important; justify-content: flex-end !important; }
/* arriving on the Dashboard, the nav swipes from the top-left (where it sits on Home) to the top-right */
div.st-key-sh-nav > div[data-testid="stLayoutWrapper"], div.st-key-sh-nav > div:has(div[data-testid="stPageLink"]) {
  animation: sh-nav-swipe .8s cubic-bezier(.65, 0, .35, 1) both; }
@keyframes sh-nav-swipe { from { transform: translateX(-1250px); } to { transform: none; } }
@media (prefers-reduced-motion: reduce) { div.st-key-sh-nav > div { animation: none !important; } }
div.st-key-sh-nav div[data-testid="stPageLink"] a { padding: 0; background: transparent !important; }
div.st-key-sh-nav div[data-testid="stPageLink"] a p { font-style: italic; font-size: 24px !important; font-weight: 400;
  color: rgba(255, 255, 255, 0.6); letter-spacing: 0; transition: color .2s ease, text-shadow .2s ease; }
div.st-key-sh-nav div[data-testid="stPageLink"] a:hover p { color: #FFFFFF; text-shadow: 0 0 12px rgba(0, 157, 255, .6); }
div.st-key-sh-nav-active div[data-testid="stPageLink"] a p { color: #FFFFFF; }

/* ---------- loading: panel content fades in ---------- */
@keyframes sh-fade { from { opacity: 0; transform: translateX(-10px); } to { opacity: 1; transform: none; } }
div[data-testid="stSidebarUserContent"] { animation: sh-fade .45s cubic-bezier(.2,.8,.2,1) both; }
@media (prefers-reduced-motion: reduce) { div[data-testid="stSidebarUserContent"] { animation: none; } }
</style>
""".replace("TUNE", TUNE_SVG) + "<style>" + "".join(
    # Scale the whole page with the screen width so it always matches the 1920px Figma frame.
    # One step every 40px (900px - 2560px screens); the largest matching step wins.
    # The height is divided by the same factor so the page still fills the window (no black strip).
    f"@media (min-width:{w}px){{.stApp{{zoom:{w / 1920:.4f}; height:calc(100vh / {w / 1920:.4f}) !important}}}}" for w in range(900, 2561, 40)
) + "</style>"


# ---------------------------------------------------------------------------
# state helpers
# ---------------------------------------------------------------------------
def init_state() -> None:
    for k, v in {"f_platform": "All Platforms", "f_theme": "All Themes", "f_period": "Full year",
                 "f_from": 1, "f_to": 12}.items():
        st.session_state.setdefault(k, v)


def _on_period() -> None:
    p = st.session_state.f_period
    if p:
        st.session_state.f_from, st.session_state.f_to = PERIODS[p]


def _sync_period() -> None:
    rng = (st.session_state.f_from, st.session_state.f_to)
    match = [k for k, v in PERIODS.items() if v == rng]
    st.session_state.f_period = match[0] if match else None


def _on_from() -> None:
    if st.session_state.f_from > st.session_state.f_to:
        st.session_state.f_to = st.session_state.f_from
    _sync_period()


def _on_to() -> None:
    if st.session_state.f_to < st.session_state.f_from:
        st.session_state.f_from = st.session_state.f_to
    _sync_period()


def _reset() -> None:
    st.session_state.f_platform = "All Platforms"
    st.session_state.f_theme = "All Themes"
    st.session_state.f_period = "Full year"
    st.session_state.f_from, st.session_state.f_to = 1, 12


def selection() -> dict:
    """Current filters in the form the charts use."""
    theme = st.session_state.f_theme
    return {"platform": PLATFORM_VALUES[st.session_state.f_platform],
            "theme": None if theme == "All Themes" else theme,
            "months": (st.session_state.f_from, st.session_state.f_to)}


def is_unfiltered() -> bool:
    s = selection()
    return s["platform"] is None and s["theme"] is None and s["months"] == (1, 12)


# ---------------------------------------------------------------------------
# render
# ---------------------------------------------------------------------------
def _toggle_html(hide: bool) -> str:
    """Tune icon + arrow. Arrow points right (show filters) when closed, left (hide) when open."""
    arrow = "M10 3 L5 8 L10 13" if hide else "M6 3 L11 8 L6 13"
    return (f'<div class="sh-toggle{" sh-hide" if hide else ""}" role="button" '
            f'aria-label="{"Hide" if hide else "Show"} filters"><img src="{TUNE_SVG}" alt="">'
            f'<svg viewBox="0 0 16 16"><path d="{arrow}" fill="none" stroke="white" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round"/></svg></div>')


# Clicking our icon presses Streamlit's own (hidden) open/close button.
TOGGLE_JS = """<script>
if (!window.__strydeToggle) {
  window.__strydeToggle = true;
  document.addEventListener('click', (e) => {
    if (!e.target.closest('.sh-toggle')) return;
    const btn = document.querySelector('[data-testid="stExpandSidebarButton"]')
             || document.querySelector('[data-testid="stSidebarCollapseButton"] button')
             || document.querySelector('[data-testid="stSidebarCollapsedControl"] button');
    if (btn) btn.click();
  });
}
</script>"""


def render_nav(home_page, dashboard_page, current: str) -> None:
    from sections import glass
    st.markdown(CSS + glass.CSS, unsafe_allow_html=True)
    if current == "dashboard":
        st.html(TOGGLE_JS, unsafe_allow_javascript=True)
    with st.container(key="sh-nav", horizontal=True):
        if current == "dashboard":
            st.markdown(f'<div class="sh-toggle-wrap">{_toggle_html(hide=False)}</div>', unsafe_allow_html=True)
        for page, label, name in [(home_page, "HOME", "home"), (dashboard_page, "DASHBOARD", "dashboard")]:
            with st.container(key="sh-nav-active" if name == current else f"sh-nav-{name}", width="content"):
                st.page_link(page, label=label)


def render_sidebar(totals: dict | None = None) -> None:
    """Filter panel. `totals` = {'campaigns', 'spend', 'conversions'} for the current selection."""
    init_state()
    with st.sidebar:
        with st.container(key="sh-side-toggle"):
            st.markdown(_toggle_html(hide=True), unsafe_allow_html=True)
        with st.expander("PLATFORM", expanded=True):
            st.radio("Platform", PLATFORMS, key="f_platform", label_visibility="collapsed")
            st.markdown('<div class="sh-group-gap-platform"></div>', unsafe_allow_html=True)
        with st.expander("CAMPAIGN THEME", expanded=True):
            st.radio("Campaign theme", THEMES, key="f_theme", label_visibility="collapsed")
            st.markdown('<div class="sh-group-gap-theme"></div>', unsafe_allow_html=True)
        with st.expander("TIME PERIOD", expanded=True):
            st.pills("Time period", list(PERIODS), key="f_period", on_change=_on_period,
                     label_visibility="collapsed")
            st.markdown(f'<p class="sh-range-row first"><span>FROM</span><span>{MONTHS[st.session_state.f_from - 1]}</span></p>',
                        unsafe_allow_html=True)
            st.slider("From", 1, 12, key="f_from", on_change=_on_from, label_visibility="collapsed")
            st.markdown(f'<p class="sh-range-row second"><span>TO</span><span>{MONTHS[st.session_state.f_to - 1]}</span></p>',
                        unsafe_allow_html=True)
            st.slider("To", 1, 12, key="f_to", on_change=_on_to, label_visibility="collapsed")
        if totals:
            st.markdown(
                f'<div class="sh-divider"></div><p class="sh-totals">'
                f'<b>{totals["campaigns"]:,}</b> <span>campaigns</span><br>'
                f'<b>${totals["spend"]:,.0f}</b><span> spend</span><br>'
                f'<b>{totals["conversions"]:,.0f}</b><span> conversions</span></p>',
                unsafe_allow_html=True)
        st.button("RESET FILTERS", on_click=_reset)
