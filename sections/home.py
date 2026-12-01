"""Home page — built from the Figma "Home" frame.

Layout (1920px design frame):
  * Hero: full screen photo, "STRYDE" (Archivo Black Italic, extra wide) + "Outpace yesterday."
    bottom-left. The photo scrolls slower than the page (parallax).
  * About: photo on the left (713px wide), text on the right (dark navy), DASHBOARD button.

Images: put them in assets/home/ as hero.jpg and about.jpg. Until they exist,
a dark placeholder is shown so the page still works.
"""

from __future__ import annotations

import base64
from pathlib import Path

import streamlit as st

ASSETS = Path(__file__).resolve().parent.parent / "assets" / "home"


@st.cache_data(show_spinner=False)
def _image(name: str) -> str:
    """Return a CSS url() for assets/home/<name>, or '' when the file isn't there yet."""
    for ext, mime in ((".jpg", "jpeg"), (".jpeg", "jpeg"), (".png", "png"), (".webp", "webp")):
        path = ASSETS / (name + ext)
        if path.exists():
            return f"url('data:image/{mime};base64,{base64.b64encode(path.read_bytes()).decode()}')"
    return ""


def _css(hero: str, about: str) -> str:
    hero_bg = f"{hero} center 45% / cover no-repeat" if hero else \
        "radial-gradient(60% 70% at 70% 40%, #2c5a80 0%, #0b1a2a 55%, #000 100%)"
    about_bg = f"{about} center bottom / cover no-repeat" if about else "linear-gradient(#0a1520, #1a2a36)"
    # the page is scaled to the screen (see shell.py); "full screen" has to undo that scale
    full_height = "".join(
        f"@media (min-width:{w}px){{.hm-hero{{height:calc(100vh / {w / 1920:.4f})}}}}"
        for w in range(900, 2561, 40))
    return f"""
<style>
/* ---------- page frame: no padding, the hero runs edge to edge ---------- */
.block-container {{ padding: 0 !important; position: relative; }}
/* the filter panel belongs to the Dashboard: hide it on Home even if it was left open,
   and undo the "panel open" shrink so the hero runs edge to edge */
section[data-testid="stSidebar"], div[data-testid="stSidebarCollapsedControl"] {{ display: none !important; }}
.stApp:has(section[data-testid="stSidebar"]) .block-container,
.stApp:has(section[data-testid="stSidebar"][data-collapsed="false"]) .block-container {{
  zoom: 1 !important; padding: 0 !important; }}
.stApp::before {{ display: none; }}                       /* no filter rail on Home */
div[data-testid="stMainBlockContainer"] div[data-testid="stVerticalBlock"] {{ gap: 0 !important; }}
div[data-testid="stMainBlockContainer"] div[data-testid="stMarkdownContainer"] {{ margin: 0 !important; }}

/* nav: top-left glass pill floating over the hero (on the Dashboard it slides across to the right) */
div.st-key-sh-nav {{ position: absolute !important; top: 38px; left: 41px; z-index: 20; width: auto !important;
  justify-content: flex-start !important; gap: 36px !important; padding: 9px 31px; border-radius: 40px;
  background: rgba(6, 23, 32, .88); backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
  animation: hm-nav-in .7s cubic-bezier(.2, .8, .2, 1) both; }}
div.st-key-sh-nav div[data-testid="stPageLink"] a p {{ font-size: 24px !important; }}
@keyframes hm-nav-in {{ from {{ opacity: 0; transform: translateX(40px); }} to {{ opacity: 1; transform: none; }} }}

/* ---------- hero ---------- */
.hm-hero {{ position: relative; height: 100vh; overflow: hidden; background: #000; }}
.hm-hero-img {{ position: absolute; inset: -12% 0 -12% 0; will-change: transform; }}
.hm-hero-img::before {{ content: ""; position: absolute; inset: 0; background: {hero_bg};
  animation: hm-settle 2.2s cubic-bezier(.2, .7, .2, 1) both; }}
/* soft shade bottom-left so the title always reads */
.hm-hero::after {{ content: ""; position: absolute; inset: 0; pointer-events: none;
  background: linear-gradient(to top, rgba(0,0,0,.45), transparent 45%),
              linear-gradient(to right, rgba(0,0,0,.35), transparent 50%); }}
.hm-copy {{ position: absolute; left: 63px; bottom: 270px; z-index: 2; will-change: transform, opacity; }}
.hm-title {{ font-size: 172px; line-height: .9; font-weight: 900; font-style: italic; font-stretch: 112%;
  letter-spacing: -2px; color: #FFF; margin: 0; white-space: nowrap; }}
.hm-title span {{ display: inline-block; animation: hm-streak .9s cubic-bezier(.16, 1, .3, 1) both; }}
.hm-sub {{ font-size: 44px !important; line-height: 1.1 !important; font-weight: 300; font-style: italic; color: #FFF; margin: 18px 0 0 6px;
  animation: hm-wipe 1s cubic-bezier(.65, 0, .35, 1) 1s both; }}

/* letters streak in from the left with motion blur, one after another */
@keyframes hm-streak {{
  0%   {{ opacity: 0; transform: translateX(-140px) skewX(-18deg); filter: blur(14px); }}
  60%  {{ opacity: 1; filter: blur(2px); }}
  100% {{ opacity: 1; transform: none; filter: blur(0); }} }}
/* subtitle is revealed left to right */
@keyframes hm-wipe {{
  from {{ clip-path: inset(0 100% 0 0); opacity: .2; transform: translateX(-12px); }}
  to   {{ clip-path: inset(0 0 0 0); opacity: 1; transform: none; }} }}
/* photo eases in from a slight zoom */
@keyframes hm-settle {{ from {{ transform: scale(1.12); opacity: 0; }} to {{ transform: scale(1); opacity: 1; }} }}

/* ---------- about ---------- */
div.st-key-hm-about {{ display: flex; flex-direction: row !important; min-height: 911px; background: #050B13;
  gap: 0 !important; }}
.hm-about-img {{ width: 713px; min-height: 911px; height: 100%; background: {about_bg}; }}
div.st-key-hm-about > div:first-child {{ flex: 0 0 713px; }}
div.st-key-hm-about-text {{ padding: 204px 90px 120px 90px; max-width: 1180px; }}
.hm-h2 {{ font-size: 86px; line-height: 1; font-weight: 900; font-style: italic; font-stretch: 112%;
  letter-spacing: -1px; color: #FFF; margin: 0 0 56px; }}
.hm-body p {{ font-size: 30px !important; line-height: 1.22 !important; font-weight: 300; font-style: italic; color: #FFF;
  margin: 0 0 35px; max-width: 950px; }}
.hm-body b {{ font-weight: 800; }}
/* DASHBOARD → button (a real page link) */
div.st-key-hm-cta {{ margin-top: 54px; width: fit-content; }}
div.st-key-hm-cta a {{ display: inline-flex !important; align-items: center; gap: 26px; height: 60px;
  padding: 0 40px 0 44px !important; border: 1px solid #FFF; border-radius: 40px; background: transparent !important;
  transition: background .3s ease, box-shadow .3s ease, transform .3s ease; }}
div.st-key-hm-cta a p {{ font-size: 30px !important; font-style: italic; font-weight: 400; color: #FFF;
  line-height: 1 !important; }}
div.st-key-hm-cta a p::after {{ content: "\\27F6"; margin-left: 28px; display: inline-block;
  transition: transform .3s ease; font-style: normal; }}
div.st-key-hm-cta a:hover {{ background: rgba(255,255,255,.08) !important; transform: translateY(-2px);
  box-shadow: 0 0 22px rgba(0, 157, 255, .45); }}
div.st-key-hm-cta a:hover p::after {{ transform: translateX(8px); }}
/* about content rises in as it scrolls into view */
.hm-reveal {{ opacity: 0; transform: translateY(40px); transition: opacity .9s ease, transform .9s cubic-bezier(.2,.8,.2,1); }}
.hm-reveal.hm-in {{ opacity: 1; transform: none; }}

/* page swipe: Home slides in from the left (the nav stays put) */
div[data-testid="stMainBlockContainer"] > div > div[data-testid="stVerticalBlock"] > div:not(.st-key-sh-nav) {{
  animation: hm-swipe .6s cubic-bezier(.2, .8, .2, 1) backwards; }}
@keyframes hm-swipe {{ from {{ transform: translateX(-80px); opacity: 0; }} to {{ transform: none; opacity: 1; }} }}

@media (prefers-reduced-motion: reduce) {{
  .hm-title span, .hm-sub, .hm-hero-img::before,
  div[data-testid="stMainBlockContainer"] > div > div[data-testid="stVerticalBlock"] > div, div.st-key-sh-nav {{ animation: none !important; }}
  .hm-reveal {{ opacity: 1; transform: none; transition: none; }}
}}
{full_height}
</style>"""


# Parallax + scroll reveal. The page scrolls inside Streamlit's main panel, so we listen
# for scrolls anywhere (capture) and move the hero photo at 35% of the scroll speed.
PARALLAX_JS = """<script>
if (!window.__strydeParallax) {
  window.__strydeParallax = true;
  let ticking = false;
  const update = () => {
    ticking = false;
    const main = document.querySelector('[data-testid="stMain"]');
    if (!main) return;
    const y = main.scrollTop;
    const img = document.querySelector('.hm-hero-img');
    const copy = document.querySelector('.hm-copy');
    if (img) img.style.transform = `translate3d(0, ${y * 0.35}px, 0)`;
    if (copy) { copy.style.transform = `translate3d(0, ${y * 0.15}px, 0)`; copy.style.opacity = Math.max(0, 1 - y / 700); }
    document.querySelectorAll('.hm-reveal:not(.hm-in)').forEach((el) => {
      if (el.getBoundingClientRect().top < window.innerHeight * 0.85) el.classList.add('hm-in');
    });
  };
  document.addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, true);
  setInterval(update, 400);   // also catches the first paint and page switches
}
</script>"""


def render(dashboard_page) -> None:
    st.markdown(_css(_image("hero"), _image("about")), unsafe_allow_html=True)
    st.html(PARALLAX_JS, unsafe_allow_javascript=True)

    letters = "".join(f'<span style="animation-delay:{0.25 + i * 0.07:.2f}s">{c}</span>' for i, c in enumerate("STRYDE"))
    st.markdown(
        '<section class="hm-hero"><div class="hm-hero-img"></div>'
        f'<div class="hm-copy"><div class="hm-title" role="heading" aria-level="1" aria-label="STRYDE">{letters}</div>'
        '<p class="hm-sub">Outpace yesterday.</p></div></section>',
        unsafe_allow_html=True)

    with st.container(key="hm-about", horizontal=True, gap=None):
        st.markdown('<div class="hm-about-img" role="img" aria-label="Athlete lifting a medicine ball"></div>',
                    unsafe_allow_html=True)
        with st.container(key="hm-about-text"):
            st.markdown(
                '<div class="hm-reveal"><div class="hm-h2" role="heading" aria-level="2">ABOUT</div><div class="hm-body">'
                '<p><b>STRYDE</b> is a fictional athletic apparel brand built for people who train hard and move with purpose.</p>'
                "<p>This website explores how STRYDE's 2023 digital marketing performed across 1,703 campaigns on "
                "Facebook, Instagram, TikTok, Google Ads, and Email, and where the brand should invest next.</p>"
                '</div></div>', unsafe_allow_html=True)
            with st.container(key="hm-cta"):
                st.page_link(dashboard_page, label="DASHBOARD")
