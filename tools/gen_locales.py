#!/usr/bin/env python3
"""Generates every page of the vela-app site — landing (home), support, privacy,
accessibility and changelog — for all 12 locales (en, es, ca, eu, gl, fr, de,
it, pt, cs, el, ja) from a single content dictionary. Run from anywhere; SITE is
the repo root (tools/..). The site is served from the domain root (see CNAME),
so URLs have no path prefix: EN lives at the root, other locales under
/<code>/."""

import json
import re
from datetime import date
from pathlib import Path

SITE = Path(__file__).parent.parent
MAIL = "xaviercampsnovi@gmail.com"
ORDER = ["es", "en", "ca", "eu", "gl", "fr", "de", "it", "pt", "cs", "el", "ja"]
APPSTORE_URL = "https://apps.apple.com/app/vela-hrv/id6762096428"
TOUR_IMAGES = ["watch-shot-score.png", "watch-shot-trend.png", "watch-shot-explain.png"]
SITE_URL = "https://velahrv.com"
DEFAULT_LOCALE = "en"  # served at the domain root; used as the x-default hreflang target
BUILD_DATE = date.today().isoformat()
PAGES = ["landing", "support", "privacy", "accessibility", "changelog", "legal"]

# BCP47 tag Google/Bing expect for each site locale in hreflang and og:locale
HREFLANG_TAG = {
    "es": "es", "en": "en", "ca": "ca", "eu": "eu", "gl": "gl", "fr": "fr",
    "de": "de", "it": "it", "pt": "pt-PT", "cs": "cs", "el": "el", "ja": "ja",
}
OG_LOCALE = {
    "es": "es_ES", "en": "en_US", "ca": "ca_ES", "eu": "eu_ES", "gl": "gl_ES", "fr": "fr_FR",
    "de": "de_DE", "it": "it_IT", "pt": "pt_PT", "cs": "cs_CZ", "el": "el_GR", "ja": "ja_JP",
}

def path_for(code: str, page: str) -> str:
    """page is one of: landing, support, privacy, accessibility, changelog, legal."""
    base = "/" if code == "en" else f"/{code}/"
    return base if page == "landing" else f"{base}{page}/"

def abs_url(code: str, page: str) -> str:
    return SITE_URL + path_for(code, page)

def out_path(code: str, page: str) -> Path:
    rel = path_for(code, page).strip("/")
    return (SITE / rel / "index.html") if rel else (SITE / "index.html")

def lang_row(page: str, current: str, aria: str) -> str:
    parts = []
    for c in ORDER:
        label = c.upper()
        if c == current:
            parts.append(f'<span aria-current="true">{label}</span>')
        else:
            parts.append(f'<a href="{path_for(c, page)}" hreflang="{c}">{label}</a>')
    return f'<nav class="lang-row" aria-label="{aria}">{" · ".join(parts)}</nav>'

def esc_attr(s: str) -> str:
    return s.replace("&", "&amp;").replace('"', "&quot;")

def plain(s: str) -> str:
    """Copy reused as a meta description: drop inline markup and entities."""
    return re.sub(r"<[^>]+>", "", s).replace("&nbsp;", " ")

def seo_head(code: str, page: str, title: str, desc: str, image: str = "og-image.png") -> str:
    """Canonical link, full hreflang cluster (+ x-default), and Open Graph /
    Twitter Card tags for a single page. Shared by every page type so the
    12 locales x 5 pages all carry the same SEO scaffolding."""
    canonical = abs_url(code, page)
    title_a, desc_a = esc_attr(plain(title)), esc_attr(plain(desc))
    alternates = "\n".join(
        f'<link rel="alternate" hreflang="{HREFLANG_TAG[c]}" href="{abs_url(c, page)}">'
        for c in ORDER)
    alternates += f'\n<link rel="alternate" hreflang="x-default" href="{abs_url(DEFAULT_LOCALE, page)}">'
    image_url = f"{SITE_URL}/assets/{image}"
    locales = "".join(f'<meta property="og:locale:alternate" content="{OG_LOCALE[c]}">\n'
                      for c in ORDER if c != code)
    return f"""<meta name="description" content="{desc_a}">
<link rel="canonical" href="{canonical}">
{alternates}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Vela HRV">
<meta property="og:url" content="{canonical}">
<meta property="og:title" content="{title_a}">
<meta property="og:description" content="{desc_a}">
<meta property="og:image" content="{image_url}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{OG_LOCALE[code]}">
{locales}<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title_a}">
<meta name="twitter:description" content="{desc_a}">
<meta name="twitter:image" content="{image_url}">"""

def app_json_ld(code: str, t: dict) -> str:
    """SoftwareApplication structured data for the landing page, one per
    locale. The app is free to download (Vela Pro is an in-app purchase), so
    the offer is price 0. No aggregateRating is emitted: fabricating one
    would violate Google's structured-data guidelines. Add it once real App
    Store review data exists (see README)."""
    L = t["landing"]
    data = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": "Vela HRV",
        "description": plain(L["meta_desc"]),
        "applicationCategory": "HealthApplication",
        "operatingSystem": "watchOS 26",
        "url": abs_url(code, "landing"),
        "image": f"{SITE_URL}/assets/icon-1024.png",
        "downloadUrl": APPSTORE_URL,
        "inLanguage": HREFLANG_TAG[code],
        "offers": {
            "@type": "Offer",
            "price": "0",
            "priceCurrency": "EUR",
            "url": APPSTORE_URL,
        },
    }
    return f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'

LANG_ROW_CSS = """    .lang-row { margin-top: 1rem; }
    .lang-row a, .lang-row span {
      color: var(--text-tertiary);
      text-decoration: none;
      font-size: 0.78rem;
      letter-spacing: 0.06em;
    }
    .lang-row a:hover { color: var(--primary-bright); }
    .lang-row span { color: var(--primary-bright); }
"""

REDUCED_MOTION_CSS = """    @media (prefers-reduced-motion: reduce) {
      html { scroll-behavior: auto; }
      .fade-in, .hero-icon { animation: none; opacity: 1; transform: none; }
    }
"""

# ---------------------------------------------------------------- templates

HERO_SVG = """<svg class="hero-icon" viewBox="0 0 80 80" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
        <circle cx="40" cy="40" r="30" stroke="#4A9EFF" stroke-width="1.2" opacity="0.5" filter="url(#glow)"/>
        <circle cx="40" cy="40" r="30" stroke="#8ECFFF" stroke-width="0.6" opacity="0.3"/>
        <path d="M8 40 C14 40 16 32 22 32 C28 32 30 48 36 48 C42 48 44 28 50 28 C56 28 58 44 64 44 C68 44 70 40 72 40"
              stroke="white" stroke-width="1.4" stroke-linecap="round" fill="none" opacity="0.9"/>
        <circle cx="40" cy="38" r="2" fill="white" opacity="0.9"/>
        <defs>
          <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur stdDeviation="3" result="blur"/>
            <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
          </filter>
        </defs>
      </svg>"""

SUPPORT_CSS = """    :root {
      --bg: #0A1628;
      --bg-deep: #060D1A;
      --primary: #4A9EFF;
      --primary-bright: #8ECFFF;
      --text: #FFFFFF;
      --text-secondary: rgba(255,255,255,0.6);
      --text-tertiary: rgba(255,255,255,0.35);
      --surface: rgba(255,255,255,0.06);
      --border: rgba(255,255,255,0.08);
    }
    * { margin: 0; padding: 0; box-sizing: border-box; }
    html { scroll-behavior: smooth; }
    body {
      background: var(--bg);
      color: var(--text);
      font-family: 'DM Sans', sans-serif;
      font-weight: 300;
      min-height: 100vh;
      overflow-x: hidden;
    }
    body::before {
      content: '';
      position: fixed;
      top: -200px;
      left: 50%;
      transform: translateX(-50%);
      width: 800px;
      height: 800px;
      background: radial-gradient(ellipse, rgba(74,158,255,0.08) 0%, transparent 70%);
      pointer-events: none;
      z-index: 0;
    }
    .hero-icon {
      width: 80px;
      height: 80px;
      margin: 0 auto 2rem;
      animation: pulse 4s ease-in-out infinite;
    }
    @keyframes pulse {
      0%, 100% { opacity: 1; transform: scale(1); }
      50% { opacity: 0.85; transform: scale(0.97); }
    }
    .container {
      max-width: 640px;
      margin: 0 auto;
      padding: 0 1.5rem;
      position: relative;
      z-index: 1;
    }
    header {
      padding: 5rem 0 4rem;
      text-align: center;
    }
    .back-link {
      display: inline-block;
      color: var(--primary-bright);
      text-decoration: none;
      font-size: 0.85rem;
      font-weight: 400;
      letter-spacing: 0.04em;
      margin-bottom: 2.5rem;
      opacity: 0.7;
      transition: opacity 0.2s;
    }
    .back-link:hover { opacity: 1; }
    .app-name {
      font-family: 'DM Serif Display', serif;
      font-size: clamp(2.2rem, 6vw, 3rem);
      font-weight: 400;
      letter-spacing: -0.02em;
      color: var(--text);
      margin-bottom: 0.5rem;
    }
    .app-tagline {
      font-size: 0.95rem;
      color: var(--text-secondary);
      letter-spacing: 0.08em;
      text-transform: uppercase;
      font-weight: 400;
    }
    .divider {
      width: 40px;
      height: 1px;
      background: linear-gradient(90deg, transparent, var(--primary), transparent);
      margin: 3rem auto;
    }
    section { margin-bottom: 3rem; }
    h2 {
      font-family: 'DM Serif Display', serif;
      font-size: 1.4rem;
      font-weight: 400;
      color: var(--text);
      margin-bottom: 1rem;
      letter-spacing: -0.01em;
    }
    p {
      font-size: 0.95rem;
      line-height: 1.75;
      color: var(--text-secondary);
    }
    p + p { margin-top: 0.75rem; }
    .faq-item {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 1.25rem 1.5rem;
      margin-bottom: 0.75rem;
      transition: border-color 0.2s;
    }
    .faq-item:hover { border-color: rgba(74,158,255,0.2); }
    .faq-item h3 {
      font-size: 0.9rem;
      font-weight: 500;
      color: var(--text);
      margin-bottom: 0.5rem;
      letter-spacing: 0.01em;
    }
    .faq-item p { font-size: 0.88rem; line-height: 1.65; }
    .faq-item p a { color: var(--primary-bright); }
    .contact-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 2rem;
      text-align: center;
    }
    .contact-card p { margin-bottom: 1.25rem; }
    .contact-link {
      display: inline-block;
      color: var(--primary-bright);
      text-decoration: none;
      font-size: 0.95rem;
      font-weight: 500;
      border-bottom: 1px solid rgba(142,207,255,0.3);
      padding-bottom: 2px;
      transition: border-color 0.2s, color 0.2s;
    }
    .contact-link:hover { color: #fff; border-color: rgba(255,255,255,0.4); }
    footer {
      padding: 3rem 0 4rem;
      text-align: center;
      border-top: 1px solid var(--border);
    }
    footer p { font-size: 0.8rem; color: var(--text-tertiary); }
    footer p a { color: inherit; text-decoration: none; }
    footer p a:hover { color: var(--primary-bright); }
""" + LANG_ROW_CSS + """    .fade-in {
      opacity: 0;
      transform: translateY(16px);
      animation: fadeUp 0.6s ease forwards;
    }
    .fade-in:nth-child(1) { animation-delay: 0.1s; }
    .fade-in:nth-child(2) { animation-delay: 0.2s; }
    .fade-in:nth-child(3) { animation-delay: 0.3s; }
    .fade-in:nth-child(4) { animation-delay: 0.4s; }
    @keyframes fadeUp { to { opacity: 1; transform: translateY(0); } }
""" + REDUCED_MOTION_CSS

SUB_CSS = """    :root {
      --bg: #0A1628;
      --bg-deep: #060D1A;
      --primary: #4A9EFF;
      --primary-bright: #8ECFFF;
      --text: #FFFFFF;
      --text-secondary: rgba(255,255,255,0.6);
      --text-tertiary: rgba(255,255,255,0.35);
      --surface: rgba(255,255,255,0.06);
      --border: rgba(255,255,255,0.08);
    }
    * { margin: 0; padding: 0; box-sizing: border-box; }
    html { scroll-behavior: smooth; }
    body {
      background: var(--bg);
      color: var(--text);
      font-family: 'DM Sans', sans-serif;
      font-weight: 300;
      min-height: 100vh;
      overflow-x: hidden;
    }
    body::before {
      content: '';
      position: fixed;
      top: -200px;
      left: 50%;
      transform: translateX(-50%);
      width: 800px;
      height: 800px;
      background: radial-gradient(ellipse, rgba(74,158,255,0.08) 0%, transparent 70%);
      pointer-events: none;
      z-index: 0;
    }
    .container {
      max-width: 640px;
      margin: 0 auto;
      padding: 0 1.5rem;
      position: relative;
      z-index: 1;
    }
    header {
      padding: 5rem 0 3rem;
      text-align: center;
    }
    .back-link {
      display: inline-block;
      color: var(--primary-bright);
      text-decoration: none;
      font-size: 0.85rem;
      font-weight: 400;
      letter-spacing: 0.04em;
      margin-bottom: 2.5rem;
      opacity: 0.7;
      transition: opacity 0.2s;
    }
    .back-link:hover { opacity: 1; }
    .page-title {
      font-family: 'DM Serif Display', serif;
      font-size: clamp(2rem, 6vw, 2.8rem);
      font-weight: 400;
      letter-spacing: -0.02em;
      color: var(--text);
      margin-bottom: 0.5rem;
    }
    .page-meta {
      font-size: 0.85rem;
      color: var(--text-tertiary);
      letter-spacing: 0.04em;
    }
    .divider {
      width: 40px;
      height: 1px;
      background: linear-gradient(90deg, transparent, var(--primary), transparent);
      margin: 3rem auto;
    }
    section { margin-bottom: 2.5rem; }
    h2 {
      font-family: 'DM Serif Display', serif;
      font-size: 1.3rem;
      font-weight: 400;
      color: var(--text);
      margin-bottom: 0.85rem;
      letter-spacing: -0.01em;
    }
    p {
      font-size: 0.93rem;
      line-height: 1.75;
      color: var(--text-secondary);
    }
    p + p { margin-top: 0.75rem; }
    ul {
      list-style: none;
      margin-top: 0.75rem;
    }
    li {
      font-size: 0.93rem;
      line-height: 1.75;
      color: var(--text-secondary);
      padding-left: 1.4rem;
      position: relative;
      margin-bottom: 0.6rem;
    }
    li::before {
      content: '·';
      position: absolute;
      left: 0.4rem;
      color: var(--primary-bright);
    }
    li strong { color: var(--text); font-weight: 500; }
    .highlight-card {
      background: var(--surface);
      border: 1px solid rgba(74,158,255,0.15);
      border-radius: 12px;
      padding: 1.25rem 1.5rem;
      margin: 1.5rem 0;
    }
    .highlight-card p {
      font-size: 0.9rem;
      color: var(--primary-bright);
    }
    .contact-link {
      color: var(--primary-bright);
      text-decoration: none;
      border-bottom: 1px solid rgba(142,207,255,0.3);
      padding-bottom: 2px;
      transition: border-color 0.2s, color 0.2s;
    }
    .contact-link:hover { color: #fff; border-color: rgba(255,255,255,0.4); }
    footer {
      padding: 3rem 0 4rem;
      text-align: center;
      border-top: 1px solid var(--border);
    }
    footer p { font-size: 0.8rem; color: var(--text-tertiary); }
    footer p a { color: inherit; text-decoration: none; }
    footer p a:hover { color: var(--primary-bright); }
""" + LANG_ROW_CSS + """    .fade-in {
      opacity: 0;
      transform: translateY(16px);
      animation: fadeUp 0.6s ease forwards;
    }
    .fade-in:nth-child(1) { animation-delay: 0.05s; }
    .fade-in:nth-child(2) { animation-delay: 0.15s; }
    .fade-in:nth-child(3) { animation-delay: 0.25s; }
    .fade-in:nth-child(4) { animation-delay: 0.35s; }
    .fade-in:nth-child(5) { animation-delay: 0.45s; }
    @keyframes fadeUp { to { opacity: 1; transform: translateY(0); } }
""" + REDUCED_MOTION_CSS

CHANGELOG_CSS = SUB_CSS + """    .release { margin-bottom: 2.75rem; }
    .release + .release { border-top: 1px solid var(--border); padding-top: 2.75rem; }
    .release-head { display: flex; align-items: baseline; gap: 0.75rem; flex-wrap: wrap; margin-bottom: 0.4rem; }
    .release-head h2 { margin-bottom: 0; }
    .release-date { font-size: 0.82rem; color: var(--text-tertiary); letter-spacing: 0.02em; }
    .badge {
      display: inline-block; font-size: 0.72rem; font-weight: 500;
      letter-spacing: 0.06em; text-transform: uppercase;
      padding: 0.28rem 0.62rem; border-radius: 999px; margin-bottom: 1rem;
      border: 1px solid rgba(74,158,255,0.35); color: var(--primary-bright);
    }
    .badge.review { border-color: rgba(255,190,90,0.5); color: #FFCF8E; }
    .badge.beta { border-color: rgba(61,207,207,0.5); color: #7EEAEA; }
    .release p a { color: var(--primary-bright); }
"""

LANDING_CSS = """  :root{
    --bg: #0A1628;
    --bg-deep: #060D14;
    --surface: rgba(245,248,252,0.045);
    --hairline: rgba(245,248,252,0.09);
    --teal: #3DCFCF;
    --teal-dim: rgba(61,207,207,0.18);
    --score-low: #4A9EFF;
    --score-mid: #A78BFA;
    --score-high: #FF5E5E;
    --text-1: #F5F8FC;
    --text-2: rgba(245,248,252,0.64);
    --text-3: rgba(245,248,252,0.38);
    --display: 'Fraunces', serif;
    --body: 'Work Sans', sans-serif;
    --mono: 'JetBrains Mono', monospace;
  }

  *{ box-sizing:border-box; margin:0; padding:0; }

  html{ scroll-behavior:smooth; }

  body{
    background:var(--bg);
    color:var(--text-1);
    font-family:var(--body);
    line-height:1.5;
    -webkit-font-smoothing:antialiased;
    overflow-x:hidden;
  }

  a{ color:inherit; }

  img{ max-width:100%; display:block; }

  :focus-visible{
    outline:2px solid var(--teal);
    outline-offset:3px;
    border-radius:4px;
  }

  .wrap{
    max-width:1080px;
    margin:0 auto;
    padding:0 24px;
  }

  .eyebrow{
    font-family:var(--mono);
    font-size:12px;
    letter-spacing:0.14em;
    text-transform:uppercase;
    color:var(--teal);
    display:flex;
    align-items:center;
    gap:10px;
  }
  .eyebrow::before{
    content:'';
    width:6px; height:6px;
    border-radius:50%;
    background:var(--teal);
    box-shadow:0 0 8px var(--teal);
  }

  h1,h2,h3{
    font-family:var(--display);
    font-weight:500;
    letter-spacing:-0.01em;
  }

  /* ---------- NAV ---------- */
  header{
    position:sticky; top:0; z-index:50;
    background:rgba(10,22,40,0.72);
    backdrop-filter:blur(14px);
    -webkit-backdrop-filter:blur(14px);
    border-bottom:1px solid var(--hairline);
  }
  nav{
    display:flex; align-items:center; justify-content:space-between;
    padding:16px 24px;
    max-width:1080px; margin:0 auto;
  }
  .brand{
    display:flex; align-items:center; gap:10px;
    font-family:var(--display); font-weight:600; font-size:19px;
    text-decoration:none;
  }
  .brand img{ width:26px; height:26px; border-radius:7px; }
  .pulse-dot{
    width:6px; height:6px; border-radius:50%;
    background:var(--teal);
    box-shadow:0 0 8px var(--teal);
    animation:pulse 2.6s ease-in-out infinite;
  }
  @keyframes pulse{
    0%,100%{ opacity:1; }
    50%{ opacity:0.35; }
  }
  .nav-cta{
    font-family:var(--mono);
    font-size:13px;
    padding:9px 18px;
    border:1px solid var(--teal);
    border-radius:100px;
    text-decoration:none;
    color:var(--teal);
    transition:background .18s ease, color .18s ease;
    white-space:nowrap;
  }
  .nav-cta:hover{ background:var(--teal); color:var(--bg-deep); }
  .beta-cta{
    display:inline-block;
    margin-top:28px;
    font-family:var(--mono);
    font-size:14px;
    padding:12px 22px;
    border-radius:100px;
    text-decoration:none;
    background:var(--teal);
    color:var(--bg-deep);
    transition:opacity .18s ease;
  }
  .beta-cta:hover{ opacity:0.85; }
  .v2-showcase{ max-width:960px; margin:0 auto; }
  .v2-showcase img{ border-radius:18px; }
  .v2-zoom{ cursor:zoom-in; }
  .v2-zoom:focus-visible{ outline:2px solid var(--teal); outline-offset:4px; border-radius:18px; }
  .v2-hint{ margin-top:12px; text-align:center; font-size:13px; color:var(--text-3); }
  .v2-lightbox{
    border:0; padding:0; margin:0; width:100vw; height:100vh; max-width:none; max-height:none;
    background:rgba(6,13,20,0.96); color:var(--text-1);
  }
  .v2-lightbox::backdrop{ background:rgba(6,13,20,0.96); }
  .v2-lightbox-scroll{ width:100%; height:100%; overflow:auto; display:flex; align-items:center; cursor:zoom-out; }
  .v2-lightbox-scroll img{ display:block; margin:auto; width:min(96vw, 1800px); height:auto; border-radius:12px; }
  @media (max-width:700px){
    /* The overview's small print needs real pixels on a phone: scroll it sideways. */
    .v2-lightbox-scroll img{ width:1400px; max-width:none; margin:24px; }
  }
  .v2-close{
    position:fixed; top:16px; right:16px; z-index:1;
    width:44px; height:44px; border-radius:50%;
    border:1px solid var(--hairline); background:rgba(6,13,20,0.8); color:var(--text-1);
    font-size:26px; line-height:1; cursor:pointer;
  }
  .v2-close:focus-visible{ outline:2px solid var(--teal); outline-offset:2px; }

  /* ---------- HERO ---------- */
  .hero{
    padding:88px 0 64px;
    position:relative;
  }
  .hero-grid{
    display:grid;
    grid-template-columns:1.05fr 0.95fr;
    gap:56px;
    align-items:center;
  }
  .hero h1{
    font-size:clamp(34px, 5vw, 58px);
    line-height:1.06;
    margin:18px 0 22px;
    color:var(--text-1);
  }
  .hero h1 em{
    font-style:italic;
    color:var(--teal);
  }
  .hero p{
    font-size:17px;
    color:var(--text-2);
    max-width:46ch;
    margin-bottom:34px;
  }
  .cta-row{
    display:flex; gap:14px; flex-wrap:wrap;
  }
  .btn{
    font-family:var(--mono);
    font-size:14px;
    padding:13px 22px;
    border-radius:10px;
    text-decoration:none;
    display:inline-flex;
    align-items:center;
    gap:8px;
    transition:transform .16s ease, box-shadow .16s ease, opacity .16s ease;
  }
  .btn-primary{
    background:var(--teal);
    color:var(--bg-deep);
    font-weight:500;
  }
  .btn-primary:hover{ transform:translateY(-1px); box-shadow:0 8px 24px rgba(61,207,207,0.28); }
  .btn-ghost{
    border:1px solid var(--hairline);
    color:var(--text-2);
  }
  .btn-ghost:hover{ border-color:var(--teal); color:var(--teal); }

  .badge-link{ display:inline-block; }
  .badge-appstore{
    height:52px;
    width:auto;
    border-radius:10px;
    transition:transform .16s ease, box-shadow .16s ease;
  }
  .badge-appstore:hover{
    transform:translateY(-1px);
    box-shadow:0 8px 24px rgba(0,0,0,0.4);
  }

  .wave-panel{
    background:var(--bg-deep);
    border:1px solid var(--hairline);
    border-radius:20px;
    padding:22px 20px 18px;
  }
  .wave-panel-head{
    display:flex; justify-content:space-between; align-items:baseline;
    font-family:var(--mono); font-size:11px; color:var(--text-3);
    letter-spacing:0.06em; margin-bottom:10px;
  }
  .wave-panel-head span:last-child{ color:var(--teal); }
  canvas#hero-wave{
    width:100%; height:180px; display:block;
  }
  .wave-readout{
    display:flex; justify-content:space-between;
    margin-top:14px;
    font-family:var(--mono);
    font-size:12px;
    color:var(--text-3);
  }
  .wave-readout b{ color:var(--text-1); font-weight:500; }

  /* ---------- SECTION SHELL ---------- */
  section{ padding:96px 0; }
  .section-head{ max-width:640px; margin-bottom:52px; }
  .section-head h2{
    font-size:clamp(26px, 3.4vw, 38px);
    line-height:1.14;
    margin-top:16px;
    color:var(--text-1);
  }
  .section-head p{
    color:var(--text-2);
    margin-top:16px;
    font-size:16px;
    max-width:56ch;
  }

  /* ---------- BASELINE / PROBLEM ---------- */
  .baseline{ background:var(--bg-deep); border-top:1px solid var(--hairline); border-bottom:1px solid var(--hairline); }
  .baseline-figure{
    border:1px solid var(--hairline);
    border-radius:20px;
    padding:32px 28px;
    background:rgba(245,248,252,0.02);
  }
  .baseline-figure svg{ width:100%; height:auto; display:block; }
  .baseline-legend{
    display:flex; gap:28px; margin-top:22px; flex-wrap:wrap;
    font-family:var(--mono); font-size:12.5px; color:var(--text-2);
  }
  .legend-item{ display:flex; align-items:center; gap:8px; }
  .legend-swatch{ width:22px; height:2px; }
  .legend-swatch.dashed{ background:repeating-linear-gradient(90deg, var(--text-3) 0 6px, transparent 6px 11px); }
  .legend-swatch.solid{ background:var(--teal); box-shadow:0 0 6px var(--teal); }

  /* ---------- PRINCIPLES ---------- */
  .principles-grid{
    display:grid;
    grid-template-columns:repeat(2, 1fr);
    gap:1px;
    background:var(--hairline);
    border:1px solid var(--hairline);
    border-radius:20px;
    overflow:hidden;
  }
  .principle{
    background:var(--bg);
    padding:32px 28px;
  }
  .principle .tag{
    font-family:var(--mono);
    font-size:11px;
    letter-spacing:0.08em;
    color:var(--teal);
    text-transform:uppercase;
    margin-bottom:14px;
    display:block;
  }
  .principle p{
    color:var(--text-2);
    font-size:15px;
  }
  .principle strong{ color:var(--text-1); font-weight:500; }

  /* ---------- WATCH SHOWCASE ---------- */
  .shot-card{
    display:block;
  }
  .shot-card img{ width:100%; height:auto; display:block; }

  .watch-showcase{ max-width:720px; margin:0 auto; }

  .tour-grid{
    display:grid;
    grid-template-columns:repeat(3, 1fr);
    gap:28px;
  }
  .tour-item .shot-card{ margin-bottom:20px; }
  .tour-item .tag{
    font-family:var(--mono);
    font-size:11px;
    letter-spacing:0.08em;
    color:var(--teal);
    text-transform:uppercase;
    display:block;
    margin-bottom:8px;
  }
  .tour-item p{
    color:var(--text-2);
    font-size:14.5px;
  }

  /* ---------- CLOSING ---------- */
  .closing{
    text-align:center;
    padding:110px 0 100px;
    background:radial-gradient(ellipse at 50% 0%, rgba(61,207,207,0.08), transparent 60%);
  }
  .closing h2{
    font-size:clamp(30px, 5vw, 48px);
    margin-bottom:16px;
  }
  .closing h2 em{ font-style:italic; color:var(--teal); }
  .closing p{
    color:var(--text-2);
    max-width:50ch;
    margin:0 auto 36px;
    font-size:16px;
  }
  .closing .cta-row{ justify-content:center; }

  /* ---------- FOOTER ---------- */
  footer{
    border-top:1px solid var(--hairline);
    padding:36px 0;
  }
  .footer-row{
    display:flex; justify-content:space-between; align-items:center;
    flex-wrap:wrap; gap:16px;
    font-family:var(--mono); font-size:12px; color:var(--text-3);
  }
  .footer-links{ display:flex; gap:22px; flex-wrap:wrap; }
  .footer-links a{ text-decoration:none; color:var(--text-3); transition:color .16s ease; }
  .footer-links a:hover{ color:var(--teal); }
  .lang-row{ margin-top:14px; font-family:var(--mono); font-size:11px; letter-spacing:0.04em; color:var(--text-3); }
  .lang-row a, .lang-row span{ color:var(--text-3); text-decoration:none; }
  .lang-row a:hover{ color:var(--teal); }
  .lang-row span{ color:var(--teal); }

  @media (max-width:820px){
    .hero-grid{ grid-template-columns:1fr; }
    .principles-grid{ grid-template-columns:1fr; }
    .tour-grid{ grid-template-columns:1fr; gap:40px; }
    .hero{ padding-top:56px; }
    section{ padding:72px 0; }
  }

  @media (prefers-reduced-motion: reduce){
    .pulse-dot{ animation:none; }
    *{ scroll-behavior:auto !important; }
  }
"""

HEAD = """<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
{seo}
  <link rel="icon" href="/assets/icon-1024.png" />
  <link rel="stylesheet" href="/assets/webfonts/fonts.css" />
  <style>
{css}  </style>
</head>
"""

LANDING_HEAD = """<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
{seo}
{jsonld}
<link rel="icon" href="/assets/icon-1024.png">
<link rel="stylesheet" href="/assets/webfonts/fonts.css">
<style>
{css}</style>
</head>
"""

def footer(t, page, code):
    return f"""    <footer>
      <p>© 2026 Vela HRV · {t['rights']} · <a href="{path_for(code, 'legal')}">{LEGAL[code]['footer']}</a></p>
      {lang_row(page, code, t['lang_label'])}
    </footer>"""

def render_support(code, t):
    faqs = "\n\n".join(
        f'''        <div class="faq-item">
          <h3>{q}</h3>
          <p>{a}</p>
        </div>'''
        for q, a in t["faq"])
    return HEAD.format(lang=code, title=t["support_title"], css=SUPPORT_CSS,
                       seo=seo_head(code, "support", t["support_title"], t["about_p1"])) + f"""<body>
  <div class="container">
    <header>
      <a class="back-link" href="{path_for(code, 'landing')}">{t['back_home']}</a>
      {HERO_SVG}
      <h1 class="app-name">Vela HRV</h1>
      <p class="app-tagline">Apple Watch · Stress Tracking</p>
    </header>

    <div class="fade-in">
      <section>
        <h2>{t['about_h']}</h2>
        <p>{t['about_p1']}</p>
        <p>{t['about_p2']}</p>
      </section>
    </div>

    <div class="divider"></div>

    <div class="fade-in">
      <section>
        <h2>{t['faq_h']}</h2>

{faqs}
      </section>
    </div>

    <div class="divider"></div>

    <div class="fade-in">
      <section>
        <h2>{t['contact_h']}</h2>
        <div class="contact-card">
          <p>{t['contact_p']}</p>
          <a class="contact-link" href="mailto:{MAIL}">{MAIL}</a>
        </div>
      </section>
    </div>

{footer(t, 'support', code)}
  </div>
</body>
</html>
"""

def render_privacy(code, t):
    p = t["privacy"]
    sections = "\n".join(
        f"""    <div class="fade-in">
      <section>
        <h2>{h}</h2>
        {"".join(f'<p>{x}</p>' for x in ps)}
      </section>
    </div>"""
        for h, ps in p["sections"])
    return HEAD.format(lang=code, title=p["title_tag"], css=SUB_CSS,
                       seo=seo_head(code, "privacy", p["title_tag"], p["highlight"])) + f"""<body>
  <div class="container">
    <header>
      <a class="back-link" href="{path_for(code, 'support')}">{t['back']}</a>
      <h1 class="page-title">{p['title']}</h1>
      <p class="page-meta">{p['updated']}</p>
    </header>

    <div class="highlight-card fade-in">
      <p>{p['highlight']}</p>
    </div>

    <div class="divider"></div>

{sections}
    <div class="fade-in">
      <section>
        <h2>{p['contact_h']}</h2>
        <p>{p['contact_pre']}<a class="contact-link" href="mailto:{MAIL}">{MAIL}</a>{p['contact_post']}</p>
      </section>
    </div>

{footer(t, 'privacy', code)}
  </div>
</body>
</html>
"""

def render_a11y(code, t):
    a = t["a11y"]
    lis = "\n".join(f"          <li><strong>{s}</strong> {d}</li>" for s, d in a["items"])
    return HEAD.format(lang=code, title=a["title_tag"], css=SUB_CSS,
                       seo=seo_head(code, "accessibility", a["title_tag"], a["highlight"])) + f"""<body>
  <div class="container">
    <header>
      <a class="back-link" href="{path_for(code, 'support')}">{t['back']}</a>
      <h1 class="page-title">{a['title']}</h1>
      <p class="page-meta">{a['updated']}</p>
    </header>

    <div class="highlight-card fade-in">
      <p>{a['highlight']}</p>
    </div>

    <div class="divider"></div>

    <div class="fade-in">
      <section>
        <h2>{a['approach_h']}</h2>
        <p>{a['approach_p']}</p>
      </section>
    </div>

    <div class="fade-in">
      <section>
        <h2>{a['supported_h']}</h2>
        <ul>
{lis}
        </ul>
        <p>{a['no_media']}</p>
      </section>
    </div>

    <div class="fade-in">
      <section>
        <h2>{a['verify_h']}</h2>
        <p>{a['verify_p']}</p>
      </section>
    </div>

    <div class="fade-in">
      <section>
        <h2>{a['feedback_h']}</h2>
        <p>{a['feedback_pre']}<a class="contact-link" href="mailto:{MAIL}">{MAIL}</a>{a['feedback_post']}</p>
      </section>
    </div>

{footer(t, 'accessibility', code)}
  </div>
</body>
</html>
"""

def render_changelog(code, t):
    c = t["changelog"]
    blocks = []
    for e in c["entries"]:
        status = e.get("status")
        if status == "review":
            badge = f'\n        <span class="badge review">{c["status_review"]}</span>'
            note = f'\n        <p>{c["unreleased_note"]}</p>'
        elif status == "beta":
            badge = f'\n        <span class="badge beta">{c["status_beta"]}</span>'
            note = f'\n        <p>{c["beta_note"]}</p>'
        else:
            badge = note = ""
        changes = "\n".join(f"          <li>{x}</li>" for x in e["changes"])
        blocks.append(f"""    <div class="fade-in">
      <section class="release">
        <div class="release-head">
          <h2>{e['version']}</h2>
          <span class="release-date">{e['date']}</span>
        </div>{badge}{note}
        <ul>
{changes}
        </ul>
      </section>
    </div>""")
    body = "\n".join(blocks)
    return HEAD.format(lang=code, title=c["title_tag"], css=CHANGELOG_CSS,
                       seo=seo_head(code, "changelog", c["title_tag"], c["intro"])) + f"""<body>
  <div class="container">
    <header>
      <a class="back-link" href="{path_for(code, 'landing')}">{t['back_home']}</a>
      <h1 class="page-title">{c['title']}</h1>
      <p class="page-meta">{c['intro']}</p>
    </header>

    <div class="divider"></div>

{body}

{footer(t, 'changelog', code)}
  </div>
</body>
</html>
"""

def render_landing(code, t):
    L = t["landing"]
    V = L["v2"]
    principles = "\n".join(
        f'''        <div class="principle">
          <span class="tag">{tag}</span>
          <p><strong>{strong}</strong> {rest}</p>
        </div>'''
        for tag, strong, rest in L["principles"])
    tour = "\n".join(
        f'''        <div class="tour-item">
          <div class="shot-card">
            <img src="/assets/{img}" alt="{alt}" width="1920" height="1920" loading="lazy" decoding="async">
          </div>
          <span class="tag">{tag}</span>
          <p>{p}</p>
        </div>'''
        for (tag, p, alt), img in zip(L["tour"], TOUR_IMAGES))
    return LANDING_HEAD.format(lang=code, title=L["title_tag"], css=LANDING_CSS,
                               seo=seo_head(code, "landing", L["title_tag"], L["meta_desc"]),
                               jsonld=app_json_ld(code, t)) + f"""<body>

<header>
  <nav>
    <a class="brand" href="#top">
      <img src="/assets/icon-1024.png" alt="">
      vela
    </a>
    <a class="nav-cta" href="{APPSTORE_URL}" target="_blank" rel="noopener">{L['nav_cta']}</a>
  </nav>
</header>

<main id="top">

  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <p class="eyebrow">{L['eyebrow1']}</p>
        <h1>{L['h1']}</h1>
        <p>{L['hero_p']}</p>
        <div class="cta-row">
          <a class="badge-link" href="{APPSTORE_URL}" target="_blank" rel="noopener">
            <img class="badge-appstore" src="/assets/app-store-badge-white.svg" alt="{L['badge_alt']}">
          </a>
        </div>
      </div>
      <div class="wave-panel">
        <div class="wave-panel-head">
          <span>{L['wave_kicker']}</span>
          <span>{L['wave_state']}</span>
        </div>
        <canvas id="hero-wave" width="480" height="180"></canvas>
        <div class="wave-readout">
          <span>{L['wave_left']}</span>
          <span>{L['wave_right_html']}</span>
        </div>
      </div>
    </div>
  </section>

  <section class="v2">
    <div class="wrap">
      <div class="section-head">
        <p class="eyebrow">{V['eyebrow']}</p>
        <h2>{V['h2']}</h2>
        <p>{V['p']}</p>
        <a class="beta-cta" href="{TESTFLIGHT_URL}" target="_blank" rel="noopener">{V['cta']}</a>
      </div>
      <div class="watch-showcase v2-showcase">
        <a class="shot-card v2-zoom" href="/assets/{V2_IMAGE}" aria-haspopup="dialog">
          <img src="/assets/{V2_IMAGE}" alt="{V['alt']}" width="3840" height="2160" loading="lazy" decoding="async">
        </a>
        <p class="v2-hint">{V['zoom']}</p>
      </div>
      <dialog class="v2-lightbox" id="v2-lightbox" aria-label="{V['h2']}">
        <button class="v2-close" type="button" aria-label="{V['close']}">×</button>
        <div class="v2-lightbox-scroll">
          <img src="/assets/{V2_IMAGE}" alt="{V['alt']}" width="3840" height="2160" loading="lazy" decoding="async">
        </div>
      </dialog>
    </div>
  </section>

  <section>
    <div class="wrap">
      <div class="section-head">
        <p class="eyebrow">{L['story_eyebrow']}</p>
        <h2>{L['story_h2']}</h2>
        <p>{L['story_p']}</p>
      </div>
    </div>
  </section>

  <section class="baseline">
    <div class="wrap">
      <div class="section-head">
        <p class="eyebrow">{L['baseline_eyebrow']}</p>
        <h2>{L['baseline_h2']}</h2>
        <p>{L['baseline_p']}</p>
      </div>
      <div class="baseline-figure">
        <svg viewBox="0 0 800 180" preserveAspectRatio="none">
          <line x1="0" y1="70" x2="800" y2="70" stroke="rgba(245,248,252,0.28)" stroke-width="1.5" stroke-dasharray="6 7"/>
          <path d="M0,120 C40,60 80,150 120,90 C160,40 200,140 240,100 C280,50 320,130 360,80 C400,110 440,55 480,120 C520,70 560,150 600,90 C640,50 680,130 720,95 C750,75 780,110 800,90"
                fill="none" stroke="var(--score-mid)" stroke-width="2" opacity="0.75"/>
          <path d="M0,95 C60,88 120,100 180,92 C240,85 300,96 360,90 C420,86 480,93 540,88 C600,85 660,90 720,87 C750,86 780,88 800,87"
                fill="none" stroke="#3DCFCF" stroke-width="2.5" style="filter:drop-shadow(0 0 6px rgba(61,207,207,0.55))"/>
        </svg>
        <div class="baseline-legend">
          <div class="legend-item"><span class="legend-swatch dashed"></span> {L['legend1']}</div>
          <div class="legend-item"><span class="legend-swatch" style="background:var(--score-mid)"></span> {L['legend2']}</div>
          <div class="legend-item"><span class="legend-swatch solid"></span> {L['legend3']}</div>
        </div>
      </div>
    </div>
  </section>

  <section>
    <div class="wrap">
      <div class="section-head">
        <p class="eyebrow">{L['principles_eyebrow']}</p>
        <h2>{L['principles_h2']}</h2>
      </div>
      <div class="principles-grid">
{principles}
      </div>
    </div>
  </section>

  <section>
    <div class="wrap">
      <div class="section-head">
        <p class="eyebrow">{L['showcase_eyebrow']}</p>
        <h2>{L['showcase_h2']}</h2>
        <p>{L['showcase_p']}</p>
      </div>
      <div class="watch-showcase">
        <div class="shot-card">
          <img src="/assets/watch-mockup-combined.png" alt="{L['showcase_alt']}" width="1920" height="1920" loading="lazy" decoding="async">
        </div>
      </div>
    </div>
  </section>

  <section>
    <div class="wrap">
      <div class="section-head">
        <p class="eyebrow">{L['tour_eyebrow']}</p>
        <h2>{L['tour_h2']}</h2>
      </div>
      <div class="tour-grid">
{tour}
      </div>
    </div>
  </section>

  <section>
    <div class="wrap">
      <div class="section-head">
        <p class="eyebrow">{L['onboarding_eyebrow']}</p>
        <h2>{L['onboarding_h2']}</h2>
        <p>{L['onboarding_p']}</p>
      </div>
      <div class="watch-showcase">
        <div class="shot-card">
          <img src="/assets/watch-onboarding.png" alt="{L['onboarding_alt']}" width="1920" height="1920" loading="lazy" decoding="async">
        </div>
      </div>
    </div>
  </section>

  <section class="closing">
    <div class="wrap">
      <p class="eyebrow" style="justify-content:center">{L['closing_eyebrow']}</p>
      <h2>{L['closing_h2']}</h2>
      <p>{L['closing_p']}</p>
      <div class="cta-row">
        <a class="badge-link" href="{APPSTORE_URL}" target="_blank" rel="noopener">
          <img class="badge-appstore" src="/assets/app-store-badge-white.svg" alt="{L['badge_alt']}">
        </a>
      </div>
    </div>
  </section>

</main>

<footer>
  <div class="wrap footer-row">
    <span>© 2026 Vela</span>
    <div class="footer-links">
      <a href="{path_for(code, 'support')}">{L['footer_support']}</a>
      <a href="{path_for(code, 'changelog')}">{L['footer_changelog']}</a>
      <a href="{path_for(code, 'privacy')}">{L['footer_privacy']}</a>
      <a href="{path_for(code, 'legal')}">{LEGAL[code]['footer']}</a>
      <a href="mailto:{MAIL}">{L['footer_contact']}</a>
    </div>
  </div>
  <div class="wrap">
    {lang_row('landing', code, t['lang_label'])}
  </div>
</footer>

<script>
(function(){{
  var zoom = document.querySelector('.v2-zoom');
  var box = document.getElementById('v2-lightbox');
  if(!zoom || !box || typeof box.showModal !== 'function') return;  // no dialog support: the link opens the image
  zoom.addEventListener('click', function(e){{ e.preventDefault(); box.showModal(); }});
  box.querySelector('.v2-close').addEventListener('click', function(){{ box.close(); }});
  box.addEventListener('click', function(e){{
    // On a phone the image is scrolled sideways, so only a tap off the image closes.
    if(e.target === box || e.target.classList.contains('v2-lightbox-scroll') || window.innerWidth > 700) box.close();
  }});
  box.addEventListener('close', function(){{ zoom.focus(); }});
}})();
</script>

<script>
(function(){{
  var canvas = document.getElementById('hero-wave');
  var ctx = canvas.getContext('2d');
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var W, H, dpr = Math.min(window.devicePixelRatio || 1, 2);

  function resize(){{
    var rect = canvas.getBoundingClientRect();
    W = rect.width; H = rect.height;
    canvas.width = W * dpr; canvas.height = H * dpr;
    ctx.setTransform(dpr,0,0,dpr,0,0);
  }}
  window.addEventListener('resize', resize);
  resize();

  var t = 0;
  var noise = 1;

  function drawWave(offsetY, amp, freq, phase, color, glow, lineWidth){{
    ctx.beginPath();
    for(var x=0; x<=W; x+=4){{
      var n = reduceMotion ? 0 : (Math.random()-0.5) * noise * 6;
      var y = offsetY + Math.sin((x*freq) + phase) * amp + n;
      if(x===0) ctx.moveTo(x,y); else ctx.lineTo(x,y);
    }}
    ctx.strokeStyle = color;
    ctx.lineWidth = lineWidth;
    if(glow){{
      ctx.shadowColor = color;
      ctx.shadowBlur = 8;
    }} else {{
      ctx.shadowBlur = 0;
    }}
    ctx.stroke();
  }}

  function frame(){{
    ctx.clearRect(0,0,W,H);
    t += 0.02;
    if(!reduceMotion && noise > 0){{ noise = Math.max(0, noise - 0.0018); }}

    ctx.beginPath();
    ctx.setLineDash([6,7]);
    ctx.moveTo(0, H*0.5);
    ctx.lineTo(W, H*0.5);
    ctx.strokeStyle = 'rgba(245,248,252,0.18)';
    ctx.lineWidth = 1;
    ctx.shadowBlur = 0;
    ctx.stroke();
    ctx.setLineDash([]);

    drawWave(H*0.5, H*0.22, 0.045, t, '#3DCFCF', true, 2.4);

    if(!reduceMotion){{
      requestAnimationFrame(frame);
    }}
  }}

  if(reduceMotion){{
    noise = 0;
    frame();
  }} else {{
    requestAnimationFrame(frame);
  }}
}})();
</script>

</body>
</html>
"""

# ---------------------------------------------------------------- content

L = {}

L["es"] = {
  "lang_label": "Idioma", "back": "← Volver al soporte", "back_home": "← Volver a Vela", "rights": "Todos los derechos reservados",
  "support_title": "Vela HRV — Soporte",
  "about_h": "Sobre la app",
  "about_p1": "Vela mide tu nivel de estrés usando la variabilidad de la frecuencia cardíaca (HRV) directamente desde tu Apple Watch. Todo el procesamiento ocurre en tu dispositivo — tus datos no salen de tu Apple Watch ni de tu iCloud privado.",
  "about_p2": "Durante los primeros días, Vela construye tu baseline personal para que cada lectura tenga sentido para tu cuerpo, no para una media estadística.",
  "faq_h": "Preguntas frecuentes",
  "faq": [
    ("¿Qué Apple Watch necesito?", "Vela requiere Apple Watch con watchOS 26 o superior. Funciona como app independiente — no necesita el iPhone abierto para medir."),
    ("¿Por qué tarda unos días en mostrar mi score?", "Vela necesita conocer tu HRV personal antes de calcular un score con sentido. Durante los primeros 7–14 días construye tu baseline — a partir de ahí, cada lectura refleja tu estado real."),
    ("¿Dónde se guardan mis datos?", "Los datos de salud que lee Vela se quedan en tu Apple Watch. A tu iCloud privado solo van los resultados que calcula, para que los veas también en tus otros relojes. Vela no tiene servidores, y puedes borrarlo todo desde Ajustes → Borrar mis datos. Los detalles están en la <a href=\"/es/privacy/\">política de privacidad</a>."),
    ("¿Qué permisos necesita Vela?", "Vela solicita acceso de solo lectura a HealthKit: la variabilidad de frecuencia cardíaca para tu score de estrés, y el sueño, los pasos, la energía activa, los entrenos y la frecuencia cardíaca para tu Batería. Son datos que tu Apple Watch ya recoge automáticamente. Si quieres, también te pide permiso para enviarte notificaciones con los avisos de estrés. Puedes cambiar el acceso a Salud cuando quieras desde el iPhone, en la app Salud: toca tu foto de perfil y, en Privacidad, Apps → Vela."),
  ],
  "contact_h": "Contacto y soporte",
  "contact_p": "¿Tienes alguna pregunta, has encontrado un error o quieres compartir feedback? Escríbenos directamente.",
  "privacy": {
    "title_tag": "Vela HRV — Política de Privacidad", "title": "Política de Privacidad",
    "updated": "Última actualización: diciembre 2026",
    "highlight": "Vela no tiene servidores y no recopila ningún dato personal. Los datos de salud que lee se quedan en tu Apple Watch, y a tu iCloud privado solo van los resultados que calcula.",
    "sections": [
      ("Qué datos utiliza Vela", [
        "Vela lee datos de Apple HealthKit, solo en modo lectura: la variabilidad de frecuencia cardíaca (HRV) para calcular tu score de estrés personal y la tendencia de tu HRV, y el sueño, los pasos, la energía activa, los entrenos, la frecuencia cardíaca y la frecuencia cardíaca en reposo para calcular tu Batería: cuánto la carga el sueño y qué la gasta durante el día. Estos datos ya los recoge automáticamente tu Apple Watch. Vela nunca escribe en HealthKit."]),
      ("Qué guarda Vela y dónde", [
        "Solo en tu Apple Watch: una copia de tus muestras de HRV de los últimos 15 días y la media de cada día de los últimos 120, con las que Vela calcula tu línea base personal y la tendencia de tu HRV, y esa línea base. Nada de esto se sincroniza, y la copia de tus muestras queda fuera de las copias de seguridad. El reloj guarda también tu score y tu Batería del día para las complicaciones de la esfera.",
        "En tu iCloud privado, para que los veas también en tus otros relojes: los resultados que calcula Vela, es decir, tu historial de score de estrés (con la hora y la fiabilidad de cada lectura), los niveles de tu Batería y tus análisis semanales. Ningún dato de HealthKit. La sincronización usa CloudKit, de Apple, en la base de datos privada de tu cuenta.",
        "Vela no tiene servidores: ningún dato pasa por sistemas propiedad de Vela. Solo tú puedes acceder a tus datos. Ni nosotros ni terceros."]),
      ("Cuánto tiempo se guardan", [
        "Las muestras de HRV del reloj se descartan a los 15 días, y las medias diarias, a los 120. Tu historial de estrés se borra solo al cumplir un año. Los niveles de la Batería y los análisis semanales se guardan hasta que los borres."]),
      ("Cómo borrar tus datos", [
        "Desde la app, en Ajustes → Borrar mis datos: borra tu historial de estrés y de Batería y tus análisis semanales de este reloj, de iCloud y de tus otros relojes, además de la copia de tus muestras de HRV y tu línea base. Tus datos de la app Salud no se tocan. Después, Vela deja de calcular hasta que pulses «Empezar de nuevo».",
        "Desde el iPhone, en los ajustes de tu cuenta de iCloud, en el apartado de almacenamiento: Vela aparece como «watchkitapp», y desde ahí puedes borrar lo que guarda en iCloud.",
        "Si desinstalas Vela, lo que guarda en el reloj se borra con la app, pero lo de iCloud se queda hasta que lo borres de una de estas dos formas.",
        "Puedes retirarle a Vela el acceso a tus datos de Salud, o volver a dárselo, cuando quieras desde el iPhone: en la app Salud, toca tu foto de perfil, arriba, y en Privacidad, toca Apps → Vela. Ahí lo cambias para cada tipo de dato o para todos a la vez."]),
      ("Terceros", [
        "Vela no comparte ningún dato con terceros. No utilizamos servicios de analítica, SDKs publicitarios ni herramientas de seguimiento externas.",
        "Si en tu iPhone has aceptado compartir datos de análisis con los desarrolladores de apps, Apple puede enviarnos informes de fallos y estadísticas de uso anónimos. Los gestiona Apple y no incluyen tus datos de salud."]),
      ("Datos de salud", [
        "Vela usa los datos de salud únicamente para sus funciones: tu nivel de estrés, la tendencia de tu HRV y tu Batería. Nunca se usan con fines publicitarios, ni se venden ni se comparten con nadie. Vela es una app de bienestar, no un dispositivo médico."]),
      ("Compras", [
        "Vela Pro es una compra única dentro de la app que gestiona Apple a través del App Store. Vela nunca recibe tus datos de pago: la app solo comprueba en tu dispositivo, mediante StoreKit de Apple, si Vela Pro está desbloqueado."]),
      ("Menores", [
        "Vela no está diseñada específicamente para niños. Como no recopila datos de nadie, tampoco recopila datos de menores."]),
      ("Cambios en esta política", [
        "Si esta política de privacidad cambia, publicaremos la versión actualizada en esta URL, con su fecha."]),
    ],
    "contact_h": "Contacto",
    "contact_pre": "¿Preguntas sobre esta política de privacidad? Escríbenos a ", "contact_post": ".",
  },
  "a11y": {
    "title_tag": "Vela HRV — Accesibilidad", "title": "Accesibilidad",
    "updated": "Última actualización: julio 2026",
    "highlight": "Vela está diseñada para poder usarse por completo sin ver la pantalla: todas las pantallas funcionan con VoiceOver y ninguna información depende únicamente del color.",
    "approach_h": "Nuestro enfoque",
    "approach_p": "Vela mide el estrés a través de la variabilidad de la frecuencia cardiaca en el Apple Watch. Entender tu propio cuerpo no debería depender de cómo ves, así que la accesibilidad se trata como una funcionalidad central: el principio rector es que una persona ciega pueda consultar su nivel de estrés, explorar su historial, leer sus análisis semanales y configurar la app de forma completamente autónoma.",
    "supported_h": "Compatibilidad en Apple Watch",
    "items": [
      ("VoiceOver.", "Todos los elementos tienen etiqueta, valor y descripción con significado. Los gráficos se exponen como Audio Graphs: el historial de estrés puede explorarse mediante sonido con la corona digital."),
      ("Texto más grande.", "La interfaz usa Dynamic Type en toda la app. Los indicadores compactos, como el anillo de puntuación, ofrecen el visor de contenido ampliado."),
      ("Interfaz oscura.", "La interfaz de Vela es oscura por diseño en todas las pantallas, sin destellos brillantes."),
      ("Diferenciar no solo con color.", "Los niveles de estrés se refuerzan siempre con una cifra y una palabra — nunca solo con color. Los gráficos añaden líneas de zona al activar “Diferenciar sin color”."),
      ("Contraste suficiente.", "Todo el texto cumple la ratio de contraste WCAG AA (4,5:1 o superior) sobre el fondo oscuro."),
      ("Reducir movimiento.", "Las animaciones se desactivan o se sustituyen por alternativas estáticas con “Reducir movimiento” activado. Vela también respeta Reducir transparencia y Texto en negrita."),
    ],
    "no_media": "Vela no contiene audio ni vídeo, por lo que los subtítulos y las audiodescripciones no aplican.",
    "verify_h": "Cómo lo verificamos",
    "verify_p": "Todas las pantallas pasan por las auditorías automáticas de accesibilidad de Apple — etiquetas, contraste, tamaño de las áreas táctiles y escalado de texto — como parte de la batería de tests de la app, junto con revisión manual con VoiceOver. Estas comprobaciones se repiten con cada cambio de interfaz, de modo que la accesibilidad no se degrada silenciosamente entre versiones.",
    "feedback_h": "Comentarios",
    "feedback_pre": "Si algo en Vela resulta difícil de usar con tecnología de asistencia, es un bug. Escríbenos a ",
    "feedback_post": " — los reportes de accesibilidad se priorizan para la siguiente versión.",
  },
  "landing": {
    "nav_cta": "Descargar",
    "title_tag": "Vela — HRV para Apple Watch. Sin suscripción. Nunca.",
    "meta_desc": "Vela mide tu variabilidad de ritmo cardíaco (HRV/SDNN) en Apple Watch y construye tu propia línea base personal. Todo se procesa en el reloj. Sincroniza con tu iCloud. Sin suscripción, nunca.",
    "eyebrow1": "HRV para Apple Watch",
    "h1": "Tu calma no es <em>la media</em> de nadie.",
    "hero_p": "Vela mide tu variabilidad de ritmo cardíaco (SDNN) directamente en tu Apple Watch y construye una línea base propia — no un umbral genérico de población. Todo el cálculo ocurre en el reloj. Nada pasa por nuestros servidores, porque no los tenemos.",
    "badge_alt": "Descargar en el App Store",
    "wave_kicker": "SDNN · TIEMPO REAL", "wave_state": "EN REPOSO",
    "wave_left": "ruido de población", "wave_right_html": "<b>tu línea base</b> se asienta",
    "story_eyebrow": "Sobre el nombre", "story_h2": "Por qué “Vela”",
    "story_p": "“Vela” también es la vela de un barco — del latín velum. Un velero no lucha contra el viento: lo lee y ajusta el rumbo. Esa es la idea detrás de la app. En lugar de compararte con un estándar externo, Vela lee tu propia línea base personal y te ayuda a entender tus propios patrones. El estrés no se combate, se lee y se ajusta.",
    "baseline_eyebrow": "Por qué el promedio no sirve",
    "baseline_h2": "25&nbsp;ms de HRV puede ser alto para ti y bajo para otra persona.",
    "baseline_p": "El HRV varía enormemente entre personas. Un umbral de población trata a todo el mundo igual — y por eso casi siempre se equivoca. Vela construye tu propia línea base a partir de tu historial real: si ya tienes datos de HRV en tu Apple Watch, puede empezar desde el primer día; si eres nuevo, tarda entre 7 y 14 días en asentarse.",
    "legend1": "Umbral genérico de población", "legend2": "Muestras individuales", "legend3": "Tu línea base personal",
    "principles_eyebrow": "Cómo funciona", "principles_h2": "Cuatro decisiones, tomadas para no cambiar de idea.",
    "principles": [
      ("On-device", "Todo el cálculo ocurre en tu Watch.", "HealthKit entrega los datos, el reloj hace el resto. Ningún dato de HRV sale de tu dispositivo hacia un servidor de Vela."),
      ("Tu iCloud, no el nuestro", "La sincronización usa tu propia cuenta de iCloud", "vía CloudKit. Vela no aloja tus datos en ningún sitio — no puede, porque no tiene dónde."),
      ("Sin suscripción. Nunca.", "Sin cuotas mensuales ni anuales.", "Vela es gratis hoy. En el futuro habrá una versión Pro de pago único — nunca una suscripción."),
      ("Accesible de serie", "VoiceOver, Dynamic Type, Reduce Motion", "y 12 idiomas: castellano, català, euskara, galego, English, français, Deutsch, italiano, português, čeština, ελληνικά y 日本語."),
    ],
    "showcase_eyebrow": "En tu muñeca", "showcase_h2": "Un score, un estado, una tendencia.",
    "showcase_p": "El color y la etiqueta de texto siempre van juntos — también pensado para quienes no distinguen bien los colores. Cada score se explica: qué rango es “Normal”, cuándo pasa a “Alto” y por qué.",
    "showcase_alt": "Tres pantallas de Vela en Apple Watch Ultra: score de estrés actual con estado Normal, tendencia semanal con la media del día, y pantalla de explicación de los rangos Normal y Alto.",
    "tour_eyebrow": "Recorrido rápido", "tour_h2": "Tres pantallas, cada una con un único trabajo.",
    "tour": [
      ("Score actual", "Un número, un estado, calculado enteramente en el reloj — sin esperar a que nada sincronice.", "Pantalla principal de Vela mostrando un score de estrés de 68, estado Normal, calculado en el momento."),
      ("Tendencia", "Cada lectura del día, comparada contra tu propia línea discontinua — no contra la de nadie más.", "Gráfico de tendencia con la media de estrés del día y las lecturas de cada hora, comparadas contra la línea base personal."),
      ("Rangos explicados", "Nada de cifras crípticas: cada rango dice qué significa y qué esperar de él.", "Pantalla de explicación de los rangos de estrés: Normal entre 40 y 69, Alto entre 70 y 100."),
    ],
    "onboarding_eyebrow": "Así empiezas", "onboarding_h2": "Te pedimos permiso antes de medir nada.",
    "onboarding_p": "Vela pide acceso a tu HRV de forma explícita, no en la letra pequeña. Y si eres nuevo midiendo HRV, te dice cuánto falta para tener una línea base fiable — sin fingir que el primer día ya sabe quién eres.",
    "onboarding_alt": "Flujo de bienvenida de Vela en Apple Watch: pantalla de bienvenida, solicitud explícita de acceso a los datos de variabilidad cardíaca, y pantalla de construcción de la línea base con 7 días restantes.",
    "closing_eyebrow": "Descárgala hoy", "closing_h2": "Sin suscripción. <em>Nunca.</em>",
    "closing_p": "Vela está disponible gratis en el App Store para Apple Watch.",
    "footer_support": "Soporte", "footer_privacy": "Privacidad", "footer_contact": "Contacto",
  },
}

L["en"] = {
  "lang_label": "Language", "back": "← Back to support", "back_home": "← Back to Vela", "rights": "All rights reserved",
  "support_title": "Vela HRV — Support",
  "about_h": "About the app",
  "about_p1": "Vela measures your stress level using heart rate variability (HRV) directly from your Apple Watch. All processing happens on your device — your data never leaves your Apple Watch or your private iCloud.",
  "about_p2": "During the first few days, Vela builds your personal baseline so every reading makes sense for your body, not for a statistical average.",
  "faq_h": "Frequently asked questions",
  "faq": [
    ("Which Apple Watch do I need?", "Vela requires Apple Watch with watchOS 26 or later. It works as a standalone app — your iPhone doesn't need to be nearby to take a measurement."),
    ("Why does it take a few days to show my score?", "Vela needs to learn your personal HRV before it can calculate a meaningful score. During the first 7–14 days it builds your baseline — from then on, every reading reflects your actual state."),
    ("Where is my data stored?", "The health data Vela reads stays on your Apple Watch. Only the results it calculates go to your private iCloud, so you can see them on your other watches too. Vela has no servers, and you can delete it all from Settings → Delete my data. The details are in the <a href=\"/privacy/\">privacy policy</a>."),
    ("What permissions does Vela need?", "Vela requests read-only access to HealthKit: heart rate variability for your stress score, and sleep, steps, active energy, workouts and heart rate for your Battery. This is data your Apple Watch already collects automatically. If you want, it also asks for permission to send you notifications for stress alerts. You can change its Health access at any time from your iPhone, in the Health app: tap your profile picture, then under Privacy, Apps → Vela."),
  ],
  "contact_h": "Contact & support",
  "contact_p": "Have a question, found a bug, or want to share feedback? Reach out directly.",
  "privacy": {
    "title_tag": "Vela HRV — Privacy Policy", "title": "Privacy Policy",
    "updated": "Last updated: December 2026",
    "highlight": "Vela has no servers and collects no personal data. The health data it reads stays on your Apple Watch, and only the results it calculates go to your private iCloud.",
    "sections": [
      ("What data Vela uses", [
        "Vela reads data from Apple HealthKit, read-only: heart rate variability (HRV) to calculate your personal stress score and your HRV trend, and sleep, steps, active energy, workouts, heart rate and resting heart rate to calculate your Battery — how much sleep charges it and what drains it during the day. Your Apple Watch already collects this data automatically. Vela never writes to HealthKit."]),
      ("What Vela stores, and where", [
        "Only on your Apple Watch: a copy of your HRV samples from the last 15 days and the average of each day over the last 120, which Vela uses to calculate your personal baseline and your HRV trend, plus that baseline. None of this is synced, and the copy of your samples is excluded from backups. The watch also keeps today's score and Battery for your watch face complications.",
        "In your private iCloud, so you can also see them on your other watches: the results Vela calculates — your stress score history (with the time and confidence of each reading), your Battery levels and your weekly insights. No HealthKit data. Syncing uses Apple's CloudKit, in your account's private database.",
        "Vela has no servers: no data ever passes through systems owned or operated by Vela. Only you can access your data. Not us, not third parties."]),
      ("How long your data is kept", [
        "The HRV samples on your watch are discarded after 15 days, and the daily averages after 120. Your stress history is deleted automatically after one year. Your Battery levels and weekly insights are kept until you delete them."]),
      ("How to delete your data", [
        "In the app, under Settings → Delete my data: it deletes your stress and Battery history and your weekly insights from this watch, from iCloud and from your other watches, along with the copy of your HRV samples and your baseline. Your data in the Health app is not touched. Afterwards, Vela stops calculating until you tap “Start over”.",
        "On your iPhone, in your iCloud account settings, under storage: Vela appears as “watchkitapp”, and from there you can delete what it keeps in iCloud.",
        "If you uninstall Vela, what it keeps on the watch is deleted with the app, but what's in iCloud stays until you delete it in one of these two ways.",
        "You can withdraw Vela's access to your Health data, or give it back, at any time from your iPhone: in the Health app, tap your profile picture at the top, then under Privacy, tap Apps → Vela. There you can change it for each type of data or for all of them at once."]),
      ("Third parties", [
        "Vela does not share any data with third parties. We do not use analytics services, advertising SDKs, or any external tracking tools.",
        "If you've agreed on your iPhone to share analytics with app developers, Apple may send us anonymous crash reports and usage statistics. Apple handles them, and they don't include your health data."]),
      ("Health data", [
        "Vela uses health data solely for its features: your stress level, your HRV trend and your Battery. Health data is never used for advertising, sold or shared with anyone. Vela is a wellness app, not a medical device."]),
      ("Purchases", [
        "Vela Pro is a one-time in-app purchase processed by Apple through the App Store. Vela never receives your payment details: the app only checks on your device, through Apple's StoreKit, whether Vela Pro is unlocked."]),
      ("Children", [
        "Vela is not designed specifically for children. Because it does not collect data from anyone, it does not collect data from children either."]),
      ("Changes to this policy", [
        "If this privacy policy changes, we'll publish the updated version at this URL, with its date."]),
    ],
    "contact_h": "Contact",
    "contact_pre": "Questions about this privacy policy? Reach out at ", "contact_post": ".",
  },
  "a11y": {
    "title_tag": "Vela HRV — Accessibility", "title": "Accessibility",
    "updated": "Last updated: July 2026",
    "highlight": "Vela is designed to be fully usable without sight: every screen works with VoiceOver, and no information is ever conveyed by color alone.",
    "approach_h": "Our approach",
    "approach_p": "Vela measures stress through heart rate variability on Apple Watch. Understanding your own body should not depend on how you see, so accessibility is treated as a core feature: the guiding principle is that a blind user can check their stress level, explore their history, read their weekly insights and configure the app completely on their own.",
    "supported_h": "Supported on Apple Watch",
    "items": [
      ("VoiceOver.", "Every element has a meaningful label, value and hint. Charts are exposed as Audio Graphs, so stress history can be explored by sound with the Digital Crown."),
      ("Larger text.", "The interface uses Dynamic Type throughout. Compact displays, such as the stress score ring, offer the Large Content Viewer."),
      ("Dark interface.", "Vela's interface is dark by design on every screen, with no bright flashes."),
      ("Differentiate without color.", "Stress levels are always reinforced with a number and a word — never color alone. Charts add zone lines when “Differentiate Without Color” is enabled."),
      ("Sufficient contrast.", "All text meets the WCAG AA contrast ratio (4.5:1 or better) against the dark background."),
      ("Reduced motion.", "Animations are disabled or replaced with static alternatives when “Reduce Motion” is on. Vela also honors Reduce Transparency and Bold Text."),
    ],
    "no_media": "Vela contains no audio or video content, so captions and audio descriptions do not apply.",
    "verify_h": "How we verify it",
    "verify_p": "Every screen runs through Apple's automated accessibility audits — checking labels, contrast, tap target sizes and text scaling — as part of the app's test suite, alongside manual VoiceOver review. These checks run again whenever the interface changes, so accessibility does not regress silently between versions.",
    "feedback_h": "Feedback",
    "feedback_pre": "If anything in Vela is hard to use with assistive technology, that is a bug. Please write to ",
    "feedback_post": " — accessibility reports are prioritized for the next release.",
  },
  "landing": {
    "nav_cta": "Download",
    "title_tag": "Vela — HRV for Apple Watch. No subscription. Ever.",
    "meta_desc": "Vela measures your heart rate variability (HRV/SDNN) on Apple Watch and builds your own personal baseline. Everything is processed on the watch. Syncs with your iCloud. No subscription, ever.",
    "eyebrow1": "HRV for Apple Watch",
    "h1": "Your calm isn't <em>anyone else's average</em>.",
    "hero_p": "Vela measures your heart rate variability (SDNN) directly on your Apple Watch and builds a baseline that's yours — not a generic population threshold. All the computation happens on the watch. Nothing ever passes through our servers, because we don't have any.",
    "badge_alt": "Download on the App Store",
    "wave_kicker": "SDNN · LIVE", "wave_state": "AT REST",
    "wave_left": "population noise", "wave_right_html": "<b>your baseline</b> settles",
    "story_eyebrow": "About the name", "story_h2": "Why “Vela”",
    "story_p": "“Vela” is also the Spanish word for a boat's sail — from the Latin velum. A sailboat doesn't fight the wind: it reads it and adjusts course. That's the idea behind the app. Instead of comparing you to an external standard, Vela reads your own personal baseline and helps you understand your own patterns. Stress isn't something to fight — it's something to read and adjust to.",
    "baseline_eyebrow": "Why the average doesn't work",
    "baseline_h2": "25&nbsp;ms of HRV can be high for you and low for someone else.",
    "baseline_p": "HRV varies enormously between people. A population threshold treats everyone the same — which is exactly why it's almost always wrong. Vela builds your own baseline from your real history: if you already have HRV data on your Apple Watch, it can start from day one; if you're new, it takes 7–14 days to settle.",
    "legend1": "Generic population threshold", "legend2": "Individual samples", "legend3": "Your personal baseline",
    "principles_eyebrow": "How it works", "principles_h2": "Four decisions, made to not change our minds.",
    "principles": [
      ("On-device", "All the computation happens on your Watch.", "HealthKit provides the data, the watch does the rest. No HRV data ever leaves your device toward a Vela server."),
      ("Your iCloud, not ours", "Syncing uses your own iCloud account", "via CloudKit. Vela doesn't host your data anywhere — it can't, because it has nowhere to."),
      ("No subscription. Ever.", "No monthly or yearly fees.", "Vela is free today. In the future there will be a paid Pro version — never a subscription."),
      ("Accessible by default", "VoiceOver, Dynamic Type, Reduce Motion", "and 12 languages: Spanish, Catalan, Basque, Galician, English, French, German, Italian, Portuguese, Czech, Greek, and Japanese."),
    ],
    "showcase_eyebrow": "On your wrist", "showcase_h2": "One score, one state, one trend.",
    "showcase_p": "Color and text label always go together — designed with color blindness in mind too. Every score is explained: which range counts as “Normal”, when it becomes “High”, and why.",
    "showcase_alt": "Three Vela screens on Apple Watch Ultra: current stress score with Normal status, weekly trend with the day's average, and a screen explaining the Normal and High ranges.",
    "tour_eyebrow": "Quick tour", "tour_h2": "Three screens, each with a single job.",
    "tour": [
      ("Current score", "One number, one state, computed entirely on the watch — no waiting for anything to sync.", "Vela's main screen showing a stress score of 68, Normal status, calculated in the moment."),
      ("Trend", "Every reading of the day, compared against your own dashed line — not anyone else's.", "Trend chart with the day's average stress and hourly readings, compared against the personal baseline."),
      ("Ranges explained", "No cryptic numbers: every range says what it means and what to expect.", "Screen explaining the stress ranges: Normal between 40 and 69, High between 70 and 100."),
    ],
    "onboarding_eyebrow": "Getting started", "onboarding_h2": "We ask permission before measuring anything.",
    "onboarding_p": "Vela asks for access to your HRV explicitly, not in the fine print. And if you're new to measuring HRV, it tells you how long until you have a reliable baseline — without pretending it knows who you are on day one.",
    "onboarding_alt": "Vela's onboarding flow on Apple Watch: a welcome screen, an explicit request for access to heart rate variability data, and a baseline-building screen showing 7 days remaining.",
    "closing_eyebrow": "Download it today", "closing_h2": "No subscription. <em>Ever.</em>",
    "closing_p": "Vela is available for free on the App Store for Apple Watch.",
    "footer_support": "Support", "footer_privacy": "Privacy", "footer_contact": "Contact",
  },
}

L["ca"] = {
  "lang_label": "Idioma", "back": "← Torna al suport", "back_home": "← Torna a Vela", "rights": "Tots els drets reservats",
  "support_title": "Vela HRV — Suport",
  "about_h": "Sobre l'app",
  "about_p1": "Vela mesura el teu nivell d'estrès mitjançant la variabilitat de la freqüència cardíaca (HRV) directament des del teu Apple Watch. Tot el processament passa al teu dispositiu — les teves dades no surten del teu Apple Watch ni del teu iCloud privat.",
  "about_p2": "Durant els primers dies, Vela construeix la teva línia base personal perquè cada lectura tingui sentit per al teu cos, no per a una mitjana estadística.",
  "faq_h": "Preguntes freqüents",
  "faq": [
    ("Quin Apple Watch necessito?", "Vela requereix un Apple Watch amb watchOS 26 o superior. Funciona com a app independent — no cal tenir l'iPhone a prop per mesurar."),
    ("Per què triga uns dies a mostrar el meu score?", "Vela necessita conèixer la teva HRV personal abans de calcular un score amb sentit. Durant els primers 7–14 dies construeix la teva línia base — a partir d'aquí, cada lectura reflecteix el teu estat real."),
    ("On es guarden les meves dades?", "Les dades de salut que llegeix Vela es queden al teu Apple Watch. Al teu iCloud privat només hi van els resultats que calcula, perquè també els vegis als teus altres rellotges. Vela no té servidors, i pots esborrar-ho tot des d'Ajustos → Esborra les meves dades. Els detalls són a la <a href=\"/ca/privacy/\">política de privadesa</a>."),
    ("Quins permisos necessita Vela?", "Vela sol·licita accés només de lectura a HealthKit: la variabilitat de la freqüència cardíaca per al teu score d'estrès, i la son, els passos, l'energia activa, els entrenaments i la freqüència cardíaca per a la teva Bateria. Són dades que el teu Apple Watch ja recull automàticament. Si vols, també et demana permís per enviar-te notificacions amb els avisos d'estrès. Pots canviar l'accés a Salut quan vulguis des de l'iPhone, a l'app Salut: toca la teva foto de perfil i, a Privadesa, Apps → Vela."),
  ],
  "contact_h": "Contacte i suport",
  "contact_p": "Tens cap pregunta, has trobat un error o vols compartir feedback? Escriu-nos directament.",
  "privacy": {
    "title_tag": "Vela HRV — Política de privadesa", "title": "Política de privadesa",
    "updated": "Última actualització: desembre 2026",
    "highlight": "Vela no té servidors i no recull cap dada personal. Les dades de salut que llegeix es queden al teu Apple Watch, i al teu iCloud privat només hi van els resultats que calcula.",
    "sections": [
      ("Quines dades fa servir Vela", [
        "Vela llegeix dades d'Apple HealthKit, només en mode lectura: la variabilitat de la freqüència cardíaca (HRV) per calcular el teu score d'estrès personal i la tendència de la teva HRV, i la son, els passos, l'energia activa, els entrenaments, la freqüència cardíaca i la freqüència cardíaca en repòs per calcular la teva Bateria — quant la carrega la son i què la gasta durant el dia. Aquestes dades ja les recull automàticament el teu Apple Watch. Vela mai no escriu a HealthKit."]),
      ("Què guarda Vela i on", [
        "Només al teu Apple Watch: una còpia de les teves mostres d'HRV dels últims 15 dies i la mitjana de cada dia dels últims 120, amb què Vela calcula la teva línia base personal i la tendència de la teva HRV, i aquesta línia base. Res d'això no se sincronitza, i la còpia de les mostres queda fora de les còpies de seguretat. El rellotge també guarda el teu score i la Bateria del dia per a les complicacions de l'esfera.",
        "Al teu iCloud privat, perquè també els vegis als teus altres rellotges: els resultats que calcula Vela, és a dir, l'historial del teu score d'estrès (amb l'hora i la fiabilitat de cada lectura), els nivells de la teva Bateria i les teves anàlisis setmanals. Cap dada de HealthKit. La sincronització fa servir CloudKit, d'Apple, a la base de dades privada del teu compte.",
        "Vela no té servidors: cap dada no passa per sistemes propietat de Vela. Només tu pots accedir a les teves dades. Ni nosaltres, ni tercers."]),
      ("Quant de temps es guarden", [
        "Les mostres d'HRV del rellotge es descarten als 15 dies, i les mitjanes diàries, als 120. L'historial d'estrès s'esborra sol quan fa un any. Els nivells de la Bateria i les anàlisis setmanals es guarden fins que els esborris."]),
      ("Com esborrar les teves dades", [
        "Des de l'app, a Ajustos → Esborra les meves dades: esborra l'historial d'estrès i de Bateria i les anàlisis setmanals d'aquest rellotge, d'iCloud i dels teus altres rellotges, a més de la còpia de les teves mostres d'HRV i la teva línia base. Les teves dades de l'app Salut no es toquen. Després, Vela deixa de calcular fins que premis «Torna a començar».",
        "Des de l'iPhone, als ajustos del teu compte d'iCloud, a l'apartat d'emmagatzematge: Vela hi apareix com a «watchkitapp», i des d'allà pots esborrar el que guarda a iCloud.",
        "Si desinstal·les Vela, el que guarda al rellotge s'esborra amb l'app, però el que hi ha a iCloud s'hi queda fins que l'esborris d'una d'aquestes dues maneres.",
        "Pots retirar a Vela l'accés a les teves dades de Salut, o tornar-l'hi a donar, quan vulguis des de l'iPhone: a l'app Salut, toca la teva foto de perfil, a dalt, i a Privadesa, toca Apps → Vela. Allà el canvies per a cada tipus de dada o per a totes alhora."]),
      ("Tercers", [
        "Vela no comparteix cap dada amb tercers. No fem servir serveis d'analítica, SDK publicitaris ni cap eina de seguiment externa.",
        "Si a l'iPhone has acceptat compartir dades d'anàlisi amb els desenvolupadors d'apps, Apple ens pot enviar informes d'errors i estadístiques d'ús anònims. Els gestiona Apple i no inclouen les teves dades de salut."]),
      ("Dades de salut", [
        "Vela fa servir les dades de salut únicament per a les seves funcions: el teu nivell d'estrès, la tendència de la teva HRV i la teva Bateria. Mai no s'utilitzen per a publicitat, ni es venen ni es comparteixen amb ningú. Vela és una app de benestar, no un dispositiu mèdic."]),
      ("Compres", [
        "Vela Pro és una compra única dins de l'app que gestiona Apple a través de l'App Store. Vela mai no rep les teves dades de pagament: l'app només comprova al teu dispositiu, mitjançant StoreKit d'Apple, si Vela Pro està desbloquejat."]),
      ("Menors", [
        "Vela no està dissenyada específicament per a infants. Com que no recull dades de ningú, tampoc no en recull de menors."]),
      ("Canvis en aquesta política", [
        "Si aquesta política de privadesa canvia, publicarem la versió actualitzada en aquesta URL, amb la seva data."]),
    ],
    "contact_h": "Contacte",
    "contact_pre": "Tens preguntes sobre aquesta política de privadesa? Escriu a ", "contact_post": ".",
  },
  "a11y": {
    "title_tag": "Vela HRV — Accessibilitat", "title": "Accessibilitat",
    "updated": "Última actualització: juliol 2026",
    "highlight": "Vela està dissenyada per poder utilitzar-se completament sense veure la pantalla: totes les pantalles funcionen amb VoiceOver i cap informació depèn únicament del color.",
    "approach_h": "El nostre enfocament",
    "approach_p": "Vela mesura l'estrès a través de la variabilitat de la freqüència cardíaca a l'Apple Watch. Entendre el teu propi cos no hauria de dependre de com veus, així que l'accessibilitat es tracta com una funcionalitat central: el principi gu io és que una persona cega pugui consultar el seu nivell d'estrès, explorar el seu historial, llegir les seves anàlisis setmanals i configurar l'app de manera completament autònoma.",
    "supported_h": "Compatibilitat a l'Apple Watch",
    "items": [
      ("VoiceOver.", "Tots els elements tenen etiqueta, valor i descripció amb significat. Els gràfics s'exposen com a Audio Graphs: l'historial d'estrès es pot explorar mitjançant so amb la corona digital."),
      ("Text més gran.", "La interfície fa servir Dynamic Type a tota l'app. Els indicadors compactes, com l'anell de puntuació, ofereixen el visor de contingut ampliat."),
      ("Interfície fosca.", "La interfície de Vela és fosca per disseny a totes les pantalles, sense llampades brillants."),
      ("Diferenciar sense només color.", "Els nivells d'estrès es reforcen sempre amb una xifra i una paraula — mai només amb color. Els gràfics afegeixen línies de zona en activar «Diferenciar sense color»."),
      ("Contrast suficient.", "Tot el text compleix la ràtio de contrast WCAG AA (4,5:1 o superior) sobre el fons fosc."),
      ("Reduir el moviment.", "Les animacions es desactiven o se substitueixen per alternatives estàtiques amb «Reduir el moviment» activat. Vela també respecta Reduir la transparència i Text en negreta."),
    ],
    "no_media": "Vela no conté àudio ni vídeo, per la qual cosa els subtítols i les audiodescripcions no apliquen.",
    "verify_h": "Com ho verifiquem",
    "verify_p": "Totes les pantalles passen per les auditories automàtiques d'accessibilitat d'Apple — etiquetes, contrast, mida de les àrees tàctils i escalat del text — com a part de la bateria de tests de l'app, juntament amb la revisió manual amb VoiceOver. Aquestes comprovacions es repeteixen amb cada canvi d'interfície, de manera que l'accessibilitat no es degrada silenciosament entre versions.",
    "feedback_h": "Comentaris",
    "feedback_pre": "Si alguna cosa a Vela resulta difícil d'utilitzar amb tecnologia d'assistència, és un bug. Escriu-nos a ",
    "feedback_post": " — els informes d'accessibilitat es prioritzen per a la versió següent.",
  },
  "landing": {
    "nav_cta": "Descarrega",
    "title_tag": "Vela — HRV per a l'Apple Watch. Sense subscripció. Mai.",
    "meta_desc": "Vela mesura la teva variabilitat de la freqüència cardíaca (HRV/SDNN) a l'Apple Watch i construeix la teva pròpia línia base personal. Tot es processa al rellotge. Se sincronitza amb el teu iCloud. Sense subscripció, mai.",
    "eyebrow1": "HRV per a l'Apple Watch",
    "h1": "La teva calma no és <em>la mitjana</em> de ningú.",
    "hero_p": "Vela mesura la teva variabilitat de la freqüència cardíaca (SDNN) directament al teu Apple Watch i construeix una línia base pròpia — no un llindar genèric de població. Tot el càlcul passa al rellotge. Res no passa pels nostres servidors, perquè no en tenim.",
    "badge_alt": "Descarrega-la a l'App Store",
    "wave_kicker": "SDNN · EN TEMPS REAL", "wave_state": "EN REPÒS",
    "wave_left": "soroll de població", "wave_right_html": "<b>la teva línia base</b> s'assenta",
    "story_eyebrow": "Sobre el nom", "story_h2": "Per què «Vela»",
    "story_p": "«Vela» també és la vela d'un vaixell — del llatí velum. Un veler no lluita contra el vent: el llegeix i ajusta el rumb. Aquesta és la idea darrere de l'aplicació. En lloc de comparar-te amb un estàndard extern, Vela llegeix la teva pròpia línia base personal i t'ajuda a entendre els teus propis patrons. L'estrès no es combat: es llegeix i s'ajusta.",
    "baseline_eyebrow": "Per què el promig no serveix",
    "baseline_h2": "25&nbsp;ms d'HRV pot ser alt per a tu i baix per a una altra persona.",
    "baseline_p": "L'HRV varia enormement entre persones. Un llindar de població tracta tothom igual — i per això gairebé sempre s'equivoca. Vela construeix la teva pròpia línia base a partir del teu historial real: si ja tens dades d'HRV al teu Apple Watch, pot començar des del primer dia; si ets nou, triga entre 7 i 14 dies a assentar-se.",
    "legend1": "Llindar genèric de població", "legend2": "Mostres individuals", "legend3": "La teva línia base personal",
    "principles_eyebrow": "Com funciona", "principles_h2": "Quatre decisions, preses per no canviar d'opinió.",
    "principles": [
      ("On-device", "Tot el càlcul passa al teu Watch.", "HealthKit lliura les dades, el rellotge fa la resta. Cap dada d'HRV surt del teu dispositiu cap a un servidor de Vela."),
      ("El teu iCloud, no el nostre", "La sincronització fa servir el teu propi compte d'iCloud", "via CloudKit. Vela no allotja les teves dades enlloc — no pot, perquè no té on."),
      ("Sense subscripció. Mai.", "Sense quotes mensuals ni anuals.", "Vela és gratuïta avui. En el futur hi haurà una versió Pro de pagament únic — mai una subscripció."),
      ("Accessible de sèrie", "VoiceOver, Dynamic Type, Reduce Motion", "i 12 idiomes: castellà, català, èuscar, gallec, English, français, Deutsch, italiano, português, čeština, ελληνικά i 日本語."),
    ],
    "showcase_eyebrow": "Al teu canell", "showcase_h2": "Un score, un estat, una tendència.",
    "showcase_p": "El color i l'etiqueta de text sempre van junts — pensat també per a qui no distingeix bé els colors. Cada score s'explica: quin rang és «Normal», quan passa a «Alt» i per què.",
    "showcase_alt": "Tres pantalles de Vela a l'Apple Watch Ultra: score d'estrès actual amb estat Normal, tendència setmanal amb la mitjana del dia, i pantalla d'explicació dels rangs Normal i Alt.",
    "tour_eyebrow": "Recorregut ràpid", "tour_h2": "Tres pantalles, cadascuna amb una única feina.",
    "tour": [
      ("Score actual", "Un número, un estat, calculat íntegrament al rellotge — sense esperar que res se sincronitzi.", "Pantalla principal de Vela mostrant un score d'estrès de 68, estat Normal, calculat en el moment."),
      ("Tendència", "Cada lectura del dia, comparada amb la teva pròpia línia discontínua — no amb la de ningú més.", "Gràfic de tendència amb la mitjana d'estrès del dia i les lectures de cada hora, comparades amb la línia base personal."),
      ("Rangs explicats", "Res de xifres críptiques: cada rang diu què significa i què esperar-ne.", "Pantalla d'explicació dels rangs d'estrès: Normal entre 40 i 69, Alt entre 70 i 100."),
    ],
    "onboarding_eyebrow": "Així comences", "onboarding_h2": "Et demanem permís abans de mesurar res.",
    "onboarding_p": "Vela demana accés al teu HRV de manera explícita, no en la lletra petita. I si ets nou mesurant HRV, et diu quant falta per tenir una línia base fiable — sense fingir que el primer dia ja sap qui ets.",
    "onboarding_alt": "Flux de benvinguda de Vela a l'Apple Watch: pantalla de benvinguda, sol·licitud explícita d'accés a les dades de variabilitat cardíaca, i pantalla de construcció de la línia base amb 7 dies restants.",
    "closing_eyebrow": "Descarrega-la avui", "closing_h2": "Sense subscripció. <em>Mai.</em>",
    "closing_p": "Vela està disponible gratis a l'App Store per a l'Apple Watch.",
    "footer_support": "Suport", "footer_privacy": "Privadesa", "footer_contact": "Contacte",
  },
}

L["eu"] = {
  "lang_label": "Hizkuntza", "back": "← Itzuli laguntzara", "back_home": "← Itzuli Velara", "rights": "Eskubide guztiak erreserbatuta",
  "support_title": "Vela HRV — Laguntza",
  "about_h": "Aplikazioari buruz",
  "about_p1": "Velak zure estres-maila neurtzen du bihotz-maiztasunaren aldakortasuna (HRV) erabiliz, zuzenean zure Apple Watch-etik. Prozesamendu guztia zure gailuan gertatzen da — zure datuak ez dira inoiz ateratzen zure Apple Watch-etik edo zure iCloud pribatutik.",
  "about_p2": "Lehen egunetan, Velak zure oinarri-lerro pertsonala eraikitzen du, irakurketa bakoitzak zure gorputzarentzat zentzua izan dezan, ez batez besteko estatistiko batentzat.",
  "faq_h": "Ohiko galderak",
  "faq": [
    ("Zein Apple Watch behar dut?", "Velak Apple Watch bat behar du, watchOS 26 edo berriagoarekin. Aplikazio independente gisa dabil — ez duzu iPhonea gertu izan behar neurtzeko."),
    ("Zergatik behar ditu egun batzuk nire puntuazioa erakusteko?", "Velak zure HRV pertsonala ezagutu behar du zentzuzko puntuazio bat kalkulatu aurretik. Lehen 7–14 egunetan zure oinarri-lerroa eraikitzen du — hortik aurrera, irakurketa bakoitzak zure benetako egoera islatzen du."),
    ("Non gordetzen dira nire datuak?", "Velak irakurtzen dituen osasun-datuak zure Apple Watch-ean geratzen dira. Zure iCloud pribatura kalkulatzen dituen emaitzak baino ez doaz, beste erlojuetan ere ikus ditzazun. Velak ez du zerbitzaririk, eta dena ezaba dezakezu Ezarpenak → Ezabatu nire datuak atalean. Xehetasunak <a href=\"/eu/privacy/\">pribatutasun-politikan</a> daude."),
    ("Zein baimen behar ditu Velak?", "Velak HealthKit-erako irakurtzeko sarbidea soilik eskatzen du: bihotz-maiztasunaren aldakortasuna zure estres-puntuaziorako, eta loa, urratsak, energia aktiboa, entrenamenduak eta bihotz-maiztasuna zure Bateriarako. Zure Apple Watch-ak dagoeneko automatikoki biltzen dituen datuak dira. Nahi baduzu, estres-abisuen jakinarazpenak bidaltzeko baimena ere eskatzen dizu. Osasunerako sarbidea nahi duzunean alda dezakezu iPhone-tik, Osasuna aplikazioan: sakatu zure profileko argazkia eta, pribatutasunaren atalean, Apps → Vela."),
  ],
  "contact_h": "Kontaktua eta laguntza",
  "contact_p": "Galderaren bat duzu, errore bat aurkitu duzu edo feedbacka partekatu nahi duzu? Idatzi zuzenean.",
  "privacy": {
    "title_tag": "Vela HRV — Pribatutasun-politika", "title": "Pribatutasun-politika",
    "updated": "Azken eguneratzea: 2026ko abendua",
    "highlight": "Velak ez du zerbitzaririk eta ez du datu pertsonalik biltzen. Irakurtzen dituen osasun-datuak zure Apple Watch-ean geratzen dira, eta zure iCloud pribatura kalkulatzen dituen emaitzak bakarrik joaten dira.",
    "sections": [
      ("Zein datu erabiltzen ditu Velak", [
        "Velak Apple HealthKit-eko datuak irakurtzen ditu, irakurtzeko moduan soilik: bihotz-maiztasunaren aldakortasuna (HRV) zure estres-puntuazio pertsonala eta zure HRVaren joera kalkulatzeko, eta loa, urratsak, energia aktiboa, entrenamenduak, bihotz-maiztasuna eta atseden-egoerako bihotz-maiztasuna zure Bateria kalkulatzeko — loak zenbat kargatzen duen eta egunean zehar zerk husten duen. Datu horiek zure Apple Watch-ak automatikoki biltzen ditu dagoeneko. Velak ez du inoiz HealthKit-en idazten."]),
      ("Zer gordetzen du Velak, eta non", [
        "Zure Apple Watch-ean bakarrik: azken 15 egunetako zure HRV laginen kopia bat eta azken 120 egunetako egun bakoitzaren batez bestekoa —horiekin kalkulatzen ditu Velak zure oinarri-lerro pertsonala eta zure HRVaren joera—, eta oinarri-lerro hori bera. Horietako ezer ez da sinkronizatzen, eta laginen kopia segurtasun-kopietatik kanpo geratzen da. Erlojuak zure eguneko puntuazioa eta Bateria ere gordetzen ditu esferaren konplikazioetarako.",
        "Zure iCloud pribatuan, zure beste erlojuetan ere ikus ditzazun: Velak kalkulatzen dituen emaitzak, hau da, zure estres-puntuazioaren historiala (irakurketa bakoitzaren ordua eta fidagarritasuna barne), zure Bateriaren mailak eta zure asteko analisiak. HealthKit-eko daturik ez. Sinkronizazioak Appleren CloudKit erabiltzen du, zure kontuaren datu-base pribatuan.",
        "Velak ez du zerbitzaririk: daturik ez da inoiz Velaren jabetzako sistemetatik pasatzen. Zuk bakarrik atzi ditzakezu zure datuak. Ez guk, ez hirugarrenek."]),
      ("Zenbat denboraz gordetzen dira", [
        "Erlojuko HRV laginak 15 egunen buruan baztertzen dira, eta eguneko batez bestekoak, 120 egunen buruan. Zure estres-historiala bere kabuz ezabatzen da urtebete betetzean. Bateriaren mailak eta asteko analisiak zuk ezabatu arte gordetzen dira."]),
      ("Nola ezabatu zure datuak", [
        "Aplikaziotik, Ezarpenak → Ezabatu nire datuak atalean: zure estres- eta Bateria-historiala eta asteko analisiak ezabatzen ditu erloju honetatik, iCloud-etik eta zure beste erlojuetatik, baita zure HRV laginen kopia eta zure oinarri-lerroa ere. Osasuna aplikazioko zure datuak ez dira ukitzen. Ondoren, Velak kalkulatzeari uzten dio «Hasi berriro» sakatu arte.",
        "iPhone-tik, zure iCloud kontuaren ezarpenetan, biltegiratzearen atalean: Vela «watchkitapp» gisa agertzen da, eta handik ezaba dezakezu iCloud-en gordetzen duena.",
        "Vela desinstalatzen baduzu, erlojuan gordetzen duena aplikazioarekin batera ezabatzen da, baina iCloud-en dagoena bertan geratzen da bi bide horietako batekin ezabatu arte.",
        "Edozein unetan ken diezaiokezu Velari zure Osasuna datuetarako sarbidea, edo berriro eman, iPhone-tik: Osasuna aplikazioan, sakatu zure profileko argazkia, goian, eta pribatutasunaren atalean, sakatu Apps → Vela. Han datu mota bakoitzerako edo guztietarako batera alda dezakezu."]),
      ("Hirugarrenak", [
        "Velak ez du daturik partekatzen hirugarrenekin. Ez dugu analitika-zerbitzurik, publizitate-SDKrik edo kanpoko jarraipen-tresnarik erabiltzen.",
        "iPhone-an aplikazioen garatzaileekin analisi-datuak partekatzea onartu baduzu, Applek akatsen txosten eta erabilera-estatistika anonimoak bidal diezazkiguke. Applek kudeatzen ditu, eta ez dute zure osasun-daturik."]),
      ("Osasun-datuak", [
        "Velak osasun-datuak bere funtzioetarako bakarrik erabiltzen ditu: zure estres-maila, zure HRVaren joera eta zure Bateria. Ez dira inoiz publizitaterako erabiltzen, ez saltzen, ez inorekin partekatzen. Vela ongizate-aplikazio bat da, ez gailu mediko bat."]),
      ("Erosketak", [
        "Vela Pro aplikazio barneko erosketa bakarra da, eta Applek kudeatzen du App Store-aren bidez. Velak ez ditu inoiz zure ordainketa-datuak jasotzen: aplikazioak zure gailuan bakarrik egiaztatzen du, Appleren StoreKit-en bidez, Vela Pro desblokeatuta dagoen."]),
      ("Adingabeak", [
        "Vela ez dago berariaz haurrentzat diseinatuta. Inoren daturik biltzen ez duenez, ez du adingabeen daturik biltzen ere."]),
      ("Politika honen aldaketak", [
        "Pribatutasun-politika hau aldatzen bada, bertsio eguneratua URL honetan argitaratuko dugu, bere datarekin."]),
    ],
    "contact_h": "Kontaktua",
    "contact_pre": "Galderarik baduzu pribatutasun-politika honi buruz? Idatzi hona: ", "contact_post": ".",
  },
  "a11y": {
    "title_tag": "Vela HRV — Irisgarritasuna", "title": "Irisgarritasuna",
    "updated": "Azken eguneratzea: 2026ko uztaila",
    "highlight": "Vela pantaila ikusi gabe erabat erabiltzeko diseinatuta dago: pantaila guztiek VoiceOver-ekin funtzionatzen dute, eta informaziorik ez dago inoiz kolorearen mende bakarrik.",
    "approach_h": "Gure ikuspegia",
    "approach_p": "Velak estresa neurtzen du bihotz-maiztasunaren aldakortasunaren bidez Apple Watch-ean. Zure gorputza ulertzea ez litzateke egon behar nola ikusten duzunaren mende; horregatik, irisgarritasuna oinarrizko funtzionaltasun gisa tratatzen da: printzipio gidaria da pertsona itsu batek bere estres-maila kontsultatu, bere historiala arakatu, bere asteko analisiak irakurri eta aplikazioa erabat modu autonomoan konfiguratu ahal izatea.",
    "supported_h": "Bateragarritasuna Apple Watch-ean",
    "items": [
      ("VoiceOver.", "Elementu guztiek etiketa, balio eta deskribapen esanguratsuak dituzte. Grafikoak Audio Graph gisa azaltzen dira: estres-historiala soinuaren bidez araka daiteke koroa digitalarekin."),
      ("Testu handiagoa.", "Interfazeak Dynamic Type erabiltzen du aplikazio osoan. Adierazle trinkoek, puntuazio-eraztunak adibidez, eduki handituaren ikustailea eskaintzen dute."),
      ("Interfaze iluna.", "Velaren interfazea iluna da diseinuz pantaila guztietan, distira-argirik gabe."),
      ("Bereizi kolorea ez den zerbaitekin.", "Estres-mailak beti indartzen dira zenbaki batekin eta hitz batekin — inoiz ez kolorearekin bakarrik. Grafikoek zona-lerroak gehitzen dituzte «Bereizi kolorerik gabe» aktibatzean."),
      ("Kontraste nahikoa.", "Testu guztiak WCAG AA kontraste-ratioa betetzen du (4,5:1 edo handiagoa) hondo ilunaren gainean."),
      ("Mugimendua murriztu.", "Animazioak desaktibatu egiten dira edo alternatiba estatikoekin ordezkatzen dira «Mugimendua murriztu» aktibatuta dagoenean. Velak Gardentasuna murriztu eta Testu lodia ere errespetatzen ditu."),
    ],
    "no_media": "Velak ez du audiorik edo bideorik, beraz azpitituluak eta audio-deskribapenak ez dira aplikagarriak.",
    "verify_h": "Nola egiaztatzen dugun",
    "verify_p": "Pantaila guztiek Apple-ren irisgarritasun-auditoria automatikoak pasatzen dituzte — etiketak, kontrastea, ukipen-eremuen tamaina eta testuaren eskalatzea — aplikazioaren test-multzoaren barruan, VoiceOver-ekin eskuzko berrikuspenarekin batera. Egiaztapen horiek interfaze-aldaketa bakoitzarekin errepikatzen dira, irisgarritasuna bertsioen artean isilean degrada ez dadin.",
    "feedback_h": "Iruzkinak",
    "feedback_pre": "Velan zerbait zaila bada laguntza-teknologiarekin erabiltzeko, bug bat da. Idatzi hona: ",
    "feedback_post": " — irisgarritasun-txostenak lehenesten dira hurrengo bertsiorako.",
  },
  "landing": {
    "nav_cta": "Deskargatu",
    "title_tag": "Vela — HRV Apple Watch-erako. Harpidetzarik gabe. Inoiz ez.",
    "meta_desc": "Velak zure bihotz-maiztasunaren aldakortasuna (HRV/SDNN) neurtzen du Apple Watch-en eta zure oinarri-lerro pertsonala eraikitzen du. Dena erlojuan prozesatzen da. Zure iCloudekin sinkronizatzen da. Harpidetzarik gabe, inoiz ez.",
    "eyebrow1": "HRV Apple Watch-erako",
    "h1": "Zure lasaitasuna ez da <em>inoren batez bestekoa</em>.",
    "hero_p": "Velak zure bihotz-maiztasunaren aldakortasuna (SDNN) neurtzen du zuzenean zure Apple Watch-en, eta zure oinarri-lerro propioa eraikitzen du — ez populazioaren atalase generiko bat. Kalkulu guztia erlojuan gertatzen da. Ezer ez da gure zerbitzarietatik pasatzen, ez baititugu.",
    "badge_alt": "Deskargatu App Store-n",
    "wave_kicker": "SDNN · ZUZENEAN", "wave_state": "ATSEDENEAN",
    "wave_left": "populazioaren zarata", "wave_right_html": "<b>zure oinarri-lerroa</b> finkatzen",
    "story_eyebrow": "Izenari buruz", "story_h2": "Zergatik «Vela»",
    "story_p": "«Vela» gaztelaniazko hitza da itsasontzi baten belarako — latinezko velum hitzetik dator. Belaontzi bat ez da haizearen aurka borrokatzen: irakurri egiten du eta norabidea doitzen du. Hori da aplikazioaren atzean dagoen ideia. Kanpoko estandar batekin alderatu beharrean, Velak zure oinarri-lerro pertsonala irakurtzen du eta zeure patroiak ulertzen laguntzen dizu. Estresa ez da borrokatzen: irakurri eta doitu egiten da.",
    "baseline_eyebrow": "Zergatik ez duen batez bestekoak balio",
    "baseline_h2": "25&nbsp;ms-ko HRV altua izan daiteke zuretzat eta baxua beste norbaitentzat.",
    "baseline_p": "HRV asko aldatzen da pertsonen artean. Populazio-atalase batek denak berdin tratatzen ditu — eta horregatik huts egiten du ia beti. Velak zure oinarri-lerro propioa eraikitzen du zure benetako historialetik abiatuta: dagoeneko HRV daturik baduzu Apple Watch-en, lehen egunetik has daiteke; berria bazara, 7-14 egun behar ditu finkatzeko.",
    "legend1": "Populazioaren atalase generikoa", "legend2": "Banakako laginak", "legend3": "Zure oinarri-lerro pertsonala",
    "principles_eyebrow": "Nola funtzionatzen duen", "principles_h2": "Lau erabaki, iritziz ez aldatzeko hartuak.",
    "principles": [
      ("On-device", "Kalkulu guztia zure Watch-ean gertatzen da.", "HealthKitek datuak ematen ditu, erlojuak gainerakoa egiten du. HRV daturik ez da inoiz zure gailutik ateratzen Velaren zerbitzari batera."),
      ("Zure iCloud, ez gurea", "Sinkronizazioak zure iCloud kontu propioa erabiltzen du", "CloudKit bidez. Velak ez ditu zure datuak inon gordetzen — ezin du, ez baitu non."),
      ("Harpidetzarik gabe. Inoiz ez.", "Hileroko edo urteroko kuotarik gabe.", "Vela gaur doakoa da. Etorkizunean ordainpeko Pro bertsio bat egongo da — inoiz ez harpidetza bat."),
      ("Berez irisgarria", "VoiceOver, Dynamic Type, Reduce Motion", "eta 12 hizkuntza: gaztelania, katalana, euskara, galiziera, English, français, Deutsch, italiano, português, čeština, ελληνικά eta 日本語."),
    ],
    "showcase_eyebrow": "Zure eskumuturrean", "showcase_h2": "Puntuazio bat, egoera bat, joera bat.",
    "showcase_p": "Kolorea eta testu-etiketa beti batera doaz — kolore-itsutasuna kontuan hartuta ere. Puntuazio bakoitza azaltzen da: zein tarte den «Normal», noiz bihurtzen den «Altu» eta zergatik.",
    "showcase_alt": "Velaren hiru pantaila Apple Watch Ultran: uneko estres-puntuazioa Normal egoerarekin, asteko joera egunaren batez bestekoarekin, eta Normal eta Altu tarteak azaltzen dituen pantaila.",
    "tour_eyebrow": "Bira azkarra", "tour_h2": "Hiru pantaila, bakoitza lan bakar batekin.",
    "tour": [
      ("Uneko puntuazioa", "Zenbaki bat, egoera bat, erlojuan bertan kalkulatua — ezer sinkronizatzeko itxaron gabe.", "Velaren pantaila nagusia, 68ko estres-puntuazioa eta Normal egoera erakusten, unean kalkulatua."),
      ("Joera", "Eguneko irakurketa bakoitza, zure marra etenarekin alderatuta — ez beste inorenarekin.", "Joera-grafikoa eguneko estres-batez bestekoarekin eta orduroko irakurketekin, oinarri-lerro pertsonalarekin alderatuta."),
      ("Tarteak azalduta", "Zifra kriptikorik ez: tarte bakoitzak esan nahi duena eta zer espero eskaintzen du.", "Estres-tarteak azaltzen dituen pantaila: Normal 40 eta 69 artean, Altu 70 eta 100 artean."),
    ],
    "onboarding_eyebrow": "Horrela hasten zara", "onboarding_h2": "Baimena eskatzen dizugu ezer neurtu aurretik.",
    "onboarding_p": "Velak zure HRVrako sarbidea modu esplizituan eskatzen du, ez letra txikian. Eta HRV neurtzen berria bazara, oinarri-lerro fidagarri bat izateko zenbat falta den esaten dizu — lehen egunetik nor zaren jakingo balu bezala itxuratu gabe.",
    "onboarding_alt": "Velaren ongietorri-fluxua Apple Watch-en: ongietorri-pantaila, bihotz-maiztasunaren aldakortasun-datuetarako sarbidearen eskaera esplizitua, eta 7 egun falta direla erakusten duen oinarri-lerroa eraikitzeko pantaila.",
    "closing_eyebrow": "Deskargatu gaur", "closing_h2": "Harpidetzarik gabe. <em>Inoiz ez.</em>",
    "closing_p": "Vela doan dago eskuragarri App Store-n, Apple Watch-erako.",
    "footer_support": "Laguntza", "footer_privacy": "Pribatutasuna", "footer_contact": "Kontaktua",
  },
}

L["gl"] = {
  "lang_label": "Idioma", "back": "← Volver ao soporte", "back_home": "← Volver a Vela", "rights": "Todos os dereitos reservados",
  "support_title": "Vela HRV — Soporte",
  "about_h": "Sobre a app",
  "about_p1": "Vela mide o teu nivel de estrés usando a variabilidade da frecuencia cardíaca (HRV) directamente desde o teu Apple Watch. Todo o procesamento ocorre no teu dispositivo — os teus datos non saen do teu Apple Watch nin do teu iCloud privado.",
  "about_p2": "Durante os primeiros días, Vela constrúe a túa liña base persoal para que cada lectura teña sentido para o teu corpo, non para unha media estatística.",
  "faq_h": "Preguntas frecuentes",
  "faq": [
    ("Que Apple Watch necesito?", "Vela require un Apple Watch con watchOS 26 ou superior. Funciona como app independente — non precisa o iPhone preto para medir."),
    ("Por que tarda uns días en amosar a miña puntuación?", "Vela necesita coñecer a túa HRV persoal antes de calcular unha puntuación con sentido. Durante os primeiros 7–14 días constrúe a túa liña base — a partir de aí, cada lectura reflicte o teu estado real."),
    ("Onde se gardan os meus datos?", "Os datos de saúde que le Vela quedan no teu Apple Watch. Ao teu iCloud privado só van os resultados que calcula, para que os vexas tamén nos teus outros reloxos. Vela non ten servidores, e podes borralo todo desde Axustes → Borrar os meus datos. Os detalles están na <a href=\"/gl/privacy/\">política de privacidade</a>."),
    ("Que permisos necesita Vela?", "Vela solicita acceso só de lectura a HealthKit: a variabilidade da frecuencia cardíaca para a túa puntuación de estrés, e o sono, os pasos, a enerxía activa, os adestramentos e a frecuencia cardíaca para a túa Batería. Son datos que o teu Apple Watch xa recolle automaticamente. Se queres, tamén che pide permiso para enviarche notificacións cos avisos de estrés. Podes cambiar o acceso a Saúde cando queiras desde o iPhone, na app Saúde: toca a túa foto de perfil e, en Privacidade, Apps → Vela."),
  ],
  "contact_h": "Contacto e soporte",
  "contact_p": "Tes algunha pregunta, atopaches un erro ou queres compartir feedback? Escríbenos directamente.",
  "privacy": {
    "title_tag": "Vela HRV — Política de privacidade", "title": "Política de privacidade",
    "updated": "Última actualización: decembro 2026",
    "highlight": "Vela non ten servidores e non recolle ningún dato persoal. Os datos de saúde que le quedan no teu Apple Watch, e ao teu iCloud privado só van os resultados que calcula.",
    "sections": [
      ("Que datos usa Vela", [
        "Vela le datos de Apple HealthKit, só en modo lectura: a variabilidade da frecuencia cardíaca (HRV) para calcular a túa puntuación de estrés persoal e a tendencia do teu HRV, e o sono, os pasos, a enerxía activa, os adestramentos, a frecuencia cardíaca e a frecuencia cardíaca en repouso para calcular a túa Batería — canto a carga o sono e que a gasta durante o día. Estes datos xa os recolle automaticamente o teu Apple Watch. Vela nunca escribe en HealthKit."]),
      ("Que garda Vela e onde", [
        "Só no teu Apple Watch: unha copia das túas mostras de HRV dos últimos 15 días e a media de cada día dos últimos 120, coas que Vela calcula a túa liña base persoal e a tendencia do teu HRV, e esa liña base. Nada disto se sincroniza, e a copia das mostras queda fóra das copias de seguridade. O reloxo garda tamén a túa puntuación e a Batería do día para as complicacións da esfera.",
        "No teu iCloud privado, para que os vexas tamén nos teus outros reloxos: os resultados que calcula Vela, é dicir, o historial da túa puntuación de estrés (coa hora e a fiabilidade de cada lectura), os niveis da túa Batería e as túas análises semanais. Ningún dato de HealthKit. A sincronización usa CloudKit, de Apple, na base de datos privada da túa conta.",
        "Vela non ten servidores: ningún dato pasa por sistemas propiedade de Vela. Só ti podes acceder aos teus datos. Nin nós, nin terceiros."]),
      ("Canto tempo se gardan", [
        "As mostras de HRV do reloxo descártanse aos 15 días, e as medias diarias, aos 120. O teu historial de estrés bórrase só ao cumprir un ano. Os niveis da Batería e as análises semanais gárdanse ata que os borres."]),
      ("Como borrar os teus datos", [
        "Desde a app, en Axustes → Borrar os meus datos: borra o teu historial de estrés e de Batería e as túas análises semanais deste reloxo, de iCloud e dos teus outros reloxos, ademais da copia das túas mostras de HRV e a túa liña base. Os teus datos da app Saúde non se tocan. Despois, Vela deixa de calcular ata que premas «Comezar de novo».",
        "Desde o iPhone, nos axustes da túa conta de iCloud, no apartado de almacenamento: Vela aparece como «watchkitapp», e desde aí podes borrar o que garda en iCloud.",
        "Se desinstalas Vela, o que garda no reloxo bórrase coa app, pero o de iCloud queda alí ata que o borres dunha destas dúas formas.",
        "Podes retirarlle a Vela o acceso aos teus datos de Saúde, ou volver darllo, cando queiras desde o iPhone: na app Saúde, toca a túa foto de perfil, arriba, e en Privacidade, toca Apps → Vela. Aí podes cambialo para cada tipo de dato ou para todos á vez."]),
      ("Terceiros", [
        "Vela non comparte ningún dato con terceiros. Non usamos servizos de analítica, SDK publicitarios nin ningunha ferramenta de seguimento externa.",
        "Se no teu iPhone aceptaches compartir datos de análise cos desenvolvedores de apps, Apple pode enviarnos informes de erros e estatísticas de uso anónimos. Xestiónaos Apple e non inclúen os teus datos de saúde."]),
      ("Datos de saúde", [
        "Vela usa os datos de saúde unicamente para as súas funcións: o teu nivel de estrés, a tendencia do teu HRV e a túa Batería. Nunca se usan para publicidade, nin se venden nin se comparten con ninguén. Vela é unha app de benestar, non un dispositivo médico."]),
      ("Compras", [
        "Vela Pro é unha compra única dentro da app que xestiona Apple a través da App Store. Vela nunca recibe os teus datos de pagamento: a app só comproba no teu dispositivo, mediante StoreKit de Apple, se Vela Pro está desbloqueado."]),
      ("Menores", [
        "Vela non está deseñada especificamente para nenos. Como non recolle datos de ninguén, tampouco recolle datos de menores."]),
      ("Cambios nesta política", [
        "Se esta política de privacidade cambia, publicaremos a versión actualizada nesta URL, coa súa data."]),
    ],
    "contact_h": "Contacto",
    "contact_pre": "Tes preguntas sobre esta política de privacidade? Escribe a ", "contact_post": ".",
  },
  "a11y": {
    "title_tag": "Vela HRV — Accesibilidade", "title": "Accesibilidade",
    "updated": "Última actualización: xullo 2026",
    "highlight": "Vela está deseñada para poder usarse por completo sen ver a pantalla: todas as pantallas funcionan con VoiceOver e ningunha información depende unicamente da cor.",
    "approach_h": "O noso enfoque",
    "approach_p": "Vela mide o estrés a través da variabilidade da frecuencia cardíaca no Apple Watch. Entender o teu propio corpo non debería depender de como ves, así que a accesibilidade trátase como unha funcionalidade central: o principio reitor é que unha persoa cega poida consultar o seu nivel de estrés, explorar o seu historial, ler as súas análises semanais e configurar a app de forma completamente autónoma.",
    "supported_h": "Compatibilidade no Apple Watch",
    "items": [
      ("VoiceOver.", "Todos os elementos teñen etiqueta, valor e descrición con significado. As gráficas expóñense como Audio Graphs: o historial de estrés pode explorarse mediante son coa coroa dixital."),
      ("Texto máis grande.", "A interface usa Dynamic Type en toda a app. Os indicadores compactos, como o anel de puntuación, ofrecen o visor de contido ampliado."),
      ("Interface escura.", "A interface de Vela é escura por deseño en todas as pantallas, sen escintileos brillantes."),
      ("Diferenciar non só coa cor.", "Os niveis de estrés refórzanse sempre cunha cifra e unha palabra — nunca só con cor. As gráficas engaden liñas de zona ao activar «Diferenciar sen cor»."),
      ("Contraste suficiente.", "Todo o texto cumpre a ratio de contraste WCAG AA (4,5:1 ou superior) sobre o fondo escuro."),
      ("Reducir o movemento.", "As animacións desactívanse ou substitúense por alternativas estáticas con «Reducir o movemento» activado. Vela tamén respecta Reducir a transparencia e Texto en grosa."),
    ],
    "no_media": "Vela non contén audio nin vídeo, polo que os subtítulos e as audiodescricións non aplican.",
    "verify_h": "Como o verificamos",
    "verify_p": "Todas as pantallas pasan polas auditorías automáticas de accesibilidade de Apple — etiquetas, contraste, tamaño das áreas táctiles e escalado do texto — como parte da batería de tests da app, xunto coa revisión manual con VoiceOver. Estas comprobacións repítense con cada cambio de interface, de xeito que a accesibilidade non se degrada silenciosamente entre versións.",
    "feedback_h": "Comentarios",
    "feedback_pre": "Se algo en Vela resulta difícil de usar con tecnoloxía de asistencia, é un bug. Escríbenos a ",
    "feedback_post": " — os informes de accesibilidade priorízanse para a seguinte versión.",
  },
  "landing": {
    "nav_cta": "Descargar",
    "title_tag": "Vela — HRV para Apple Watch. Sen subscrición. Nunca.",
    "meta_desc": "Vela mide a túa variabilidade da frecuencia cardíaca (HRV/SDNN) no Apple Watch e constrúe a túa propia liña base persoal. Todo se procesa no reloxo. Sincroniza co teu iCloud. Sen subscrición, nunca.",
    "eyebrow1": "HRV para Apple Watch",
    "h1": "A túa calma non é <em>a media</em> de ninguén.",
    "hero_p": "Vela mide a túa variabilidade da frecuencia cardíaca (SDNN) directamente no teu Apple Watch e constrúe unha liña base propia — non un limiar xenérico de poboación. Todo o cálculo ocorre no reloxo. Nada pasa polos nosos servidores, porque non os temos.",
    "badge_alt": "Descárgao na App Store",
    "wave_kicker": "SDNN · EN TEMPO REAL", "wave_state": "EN REPOUSO",
    "wave_left": "ruído de poboación", "wave_right_html": "<b>a túa liña base</b> aséntase",
    "story_eyebrow": "Sobre o nome", "story_h2": "Por que «Vela»",
    "story_p": "«Vela» tamén é a vela dun barco — do latín velum. Un veleiro non loita contra o vento: lee o vento e axusta o rumbo. Esa é a idea detrás da aplicación. No canto de compararte cun estándar externo, Vela le a túa propia liña base persoal e axúdache a comprender os teus propios patróns. O estrés non se combate: lese e axústase.",
    "baseline_eyebrow": "Por que a media non serve",
    "baseline_h2": "25&nbsp;ms de HRV pode ser alto para ti e baixo para outra persoa.",
    "baseline_p": "A HRV varía enormemente entre persoas. Un limiar de poboación trata a todos igual — e por iso case sempre falla. Vela constrúe a túa propia liña base a partir do teu historial real: se xa tes datos de HRV no teu Apple Watch, pode empezar dende o primeiro día; se es novo, tarda entre 7 e 14 días en asentarse.",
    "legend1": "Limiar xenérico de poboación", "legend2": "Mostras individuais", "legend3": "A túa liña base persoal",
    "principles_eyebrow": "Como funciona", "principles_h2": "Catro decisións, tomadas para non cambiar de opinión.",
    "principles": [
      ("On-device", "Todo o cálculo ocorre no teu Watch.", "HealthKit entrega os datos, o reloxo fai o resto. Ningún dato de HRV sae do teu dispositivo cara a un servidor de Vela."),
      ("O teu iCloud, non o noso", "A sincronización usa a túa propia conta de iCloud", "vía CloudKit. Vela non aloxa os teus datos en ningures — non pode, porque non ten onde."),
      ("Sen subscrición. Nunca.", "Sen cotas mensuais nin anuais.", "Vela é gratis hoxe. No futuro haberá unha versión Pro de pago único — nunca unha subscrición."),
      ("Accesible de serie", "VoiceOver, Dynamic Type, Reduce Motion", "e 12 idiomas: castelán, catalán, éuscaro, galego, English, français, Deutsch, italiano, português, čeština, ελληνικά e 日本語."),
    ],
    "showcase_eyebrow": "No teu pulso", "showcase_h2": "Unha puntuación, un estado, unha tendencia.",
    "showcase_p": "A cor e a etiqueta de texto van sempre xuntas — pensado tamén para quen non distingue ben as cores. Cada puntuación explícase: que rango é «Normal», cando pasa a «Alto» e por que.",
    "showcase_alt": "Tres pantallas de Vela no Apple Watch Ultra: puntuación de estrés actual con estado Normal, tendencia semanal coa media do día, e pantalla de explicación dos rangos Normal e Alto.",
    "tour_eyebrow": "Percorrido rápido", "tour_h2": "Tres pantallas, cada unha cun único traballo.",
    "tour": [
      ("Puntuación actual", "Un número, un estado, calculado enteiramente no reloxo — sen esperar a que nada sincronice.", "Pantalla principal de Vela amosando unha puntuación de estrés de 68, estado Normal, calculado no momento."),
      ("Tendencia", "Cada lectura do día, comparada coa túa propia liña discontinua — non coa de ninguén máis.", "Gráfico de tendencia coa media de estrés do día e as lecturas de cada hora, comparadas coa liña base persoal."),
      ("Rangos explicados", "Nada de cifras crípticas: cada rango di que significa e que esperar del.", "Pantalla de explicación dos rangos de estrés: Normal entre 40 e 69, Alto entre 70 e 100."),
    ],
    "onboarding_eyebrow": "Así comezas", "onboarding_h2": "Pedímosche permiso antes de medir nada.",
    "onboarding_p": "Vela pide acceso á túa HRV de forma explícita, non na letra pequena. E se es novo medindo HRV, dicheche canto falta para ter unha liña base fiable — sen finxir que o primeiro día xa sabe quen es.",
    "onboarding_alt": "Fluxo de benvida de Vela no Apple Watch: pantalla de benvida, solicitude explícita de acceso aos datos de variabilidade cardíaca, e pantalla de construción da liña base con 7 días restantes.",
    "closing_eyebrow": "Descárgaa hoxe", "closing_h2": "Sen subscrición. <em>Nunca.</em>",
    "closing_p": "Vela está dispoñible gratis na App Store para Apple Watch.",
    "footer_support": "Soporte", "footer_privacy": "Privacidade", "footer_contact": "Contacto",
  },
}

L["fr"] = {
  "lang_label": "Langue", "back": "← Retour à l'assistance", "back_home": "← Retour à Vela", "rights": "Tous droits réservés",
  "support_title": "Vela HRV — Assistance",
  "about_h": "À propos de l'app",
  "about_p1": "Vela mesure votre niveau de stress à partir de la variabilité de la fréquence cardiaque (VFC), directement depuis votre Apple Watch. Tout le traitement se fait sur votre appareil — vos données ne quittent jamais votre Apple Watch ni votre iCloud privé.",
  "about_p2": "Pendant les premiers jours, Vela construit votre référence personnelle pour que chaque mesure ait du sens pour votre corps, et non pour une moyenne statistique.",
  "faq_h": "Questions fréquentes",
  "faq": [
    ("De quelle Apple Watch ai-je besoin ?", "Vela nécessite une Apple Watch sous watchOS 26 ou ultérieur. Elle fonctionne de manière autonome — votre iPhone n'a pas besoin d'être à proximité pour prendre une mesure."),
    ("Pourquoi faut-il quelques jours avant de voir mon score ?", "Vela doit apprendre votre VFC personnelle avant de pouvoir calculer un score pertinent. Pendant les 7 à 14 premiers jours, elle construit votre référence — ensuite, chaque mesure reflète votre état réel."),
    ("Où sont stockées mes données ?", "Les données de santé que lit Vela restent sur votre Apple Watch. Seuls les résultats qu'elle calcule vont dans votre iCloud privé, pour que vous les voyiez aussi sur vos autres montres. Vela n'a pas de serveurs, et vous pouvez tout effacer depuis Réglages → Supprimer mes données. Les détails sont dans la <a href=\"/fr/privacy/\">politique de confidentialité</a>."),
    ("Quelles autorisations Vela demande-t-elle ?", "Vela demande un accès en lecture seule à HealthKit : la variabilité de la fréquence cardiaque pour votre score de stress, et le sommeil, les pas, l'énergie active, les séances d'entraînement et la fréquence cardiaque pour votre Batterie. Ce sont des données que votre Apple Watch collecte déjà automatiquement. Si vous le souhaitez, elle demande aussi l'autorisation de vous envoyer des notifications pour les alertes de stress. Vous pouvez modifier son accès à Santé à tout moment depuis l'iPhone, dans l'app Santé : touchez votre photo de profil puis, sous Confidentialité, Apps → Vela."),
  ],
  "contact_h": "Contact et assistance",
  "contact_p": "Une question, un bug ou un retour à partager ? Écrivez-nous directement.",
  "privacy": {
    "title_tag": "Vela HRV — Politique de confidentialité", "title": "Politique de confidentialité",
    "updated": "Dernière mise à jour : décembre 2026",
    "highlight": "Vela n'a pas de serveurs et ne collecte aucune donnée personnelle. Les données de santé qu'elle lit restent sur votre Apple Watch, et seuls les résultats qu'elle calcule vont dans votre iCloud privé.",
    "sections": [
      ("Quelles données Vela utilise", [
        "Vela lit des données d'Apple HealthKit, en lecture seule : la variabilité de la fréquence cardiaque (VFC) pour calculer votre score de stress personnel et la tendance de votre VFC, ainsi que le sommeil, les pas, l'énergie active, les séances d'entraînement, la fréquence cardiaque et la fréquence cardiaque au repos pour calculer votre Batterie — ce que le sommeil recharge et ce qui la vide au fil de la journée. Ces données sont déjà collectées automatiquement par votre Apple Watch. Vela n'écrit jamais dans HealthKit."]),
      ("Ce que Vela conserve, et où", [
        "Uniquement sur votre Apple Watch : une copie de vos échantillons de VFC des 15 derniers jours et la moyenne de chaque jour sur les 120 derniers, avec lesquels Vela calcule votre référence personnelle et la tendance de votre VFC, ainsi que cette référence. Rien de tout cela n'est synchronisé, et la copie de vos échantillons est exclue des sauvegardes. La montre conserve aussi votre score et la Batterie du jour pour les complications du cadran.",
        "Dans votre iCloud privé, pour que vous les retrouviez sur vos autres montres : les résultats calculés par Vela, c'est-à-dire l'historique de votre score de stress (avec l'heure et la fiabilité de chaque mesure), les niveaux de votre Batterie et vos analyses hebdomadaires. Aucune donnée HealthKit. La synchronisation utilise CloudKit, d'Apple, dans la base de données privée de votre compte.",
        "Vela n'a pas de serveurs : aucune donnée ne transite par des systèmes appartenant à Vela. Vous seul pouvez accéder à vos données. Ni nous, ni des tiers."]),
      ("Durée de conservation", [
        "Les échantillons de VFC de la montre sont supprimés au bout de 15 jours, et les moyennes quotidiennes au bout de 120. L'historique de votre stress s'efface de lui-même au bout d'un an. Les niveaux de la Batterie et les analyses hebdomadaires sont conservés jusqu'à ce que vous les supprimiez."]),
      ("Comment supprimer vos données", [
        "Depuis l'app, dans Réglages → Supprimer mes données : l'historique de votre stress et de votre Batterie et vos analyses hebdomadaires sont supprimés de cette montre, d'iCloud et de vos autres montres, ainsi que la copie de vos échantillons de VFC et votre référence. Vos données de l'app Santé ne sont pas touchées. Ensuite, Vela cesse de calculer jusqu'à ce que vous touchiez « Recommencer ».",
        "Depuis l'iPhone, dans les réglages de votre compte iCloud, à la rubrique stockage : Vela y apparaît sous le nom « watchkitapp », et vous pouvez y supprimer ce qu'elle conserve dans iCloud.",
        "Si vous désinstallez Vela, ce qu'elle conserve sur la montre est supprimé avec l'app, mais ce qui se trouve dans iCloud y reste jusqu'à ce que vous le supprimiez de l'une de ces deux façons.",
        "Vous pouvez retirer à Vela l'accès à vos données Santé, ou le lui redonner, à tout moment depuis l'iPhone : dans l'app Santé, touchez votre photo de profil en haut, puis, sous Confidentialité, touchez Apps → Vela. Vous pouvez le modifier pour chaque type de données ou pour tous à la fois."]),
      ("Tiers", [
        "Vela ne partage aucune donnée avec des tiers. Nous n'utilisons aucun service d'analyse, aucun SDK publicitaire ni aucun outil de suivi externe.",
        "Si vous avez accepté sur votre iPhone de partager les données d'analyse avec les développeurs d'apps, Apple peut nous envoyer des rapports de plantage et des statistiques d'utilisation anonymes. Apple les gère, et ils ne contiennent pas vos données de santé."]),
      ("Données de santé", [
        "Vela utilise les données de santé uniquement pour ses fonctionnalités : votre niveau de stress, la tendance de votre VFC et votre Batterie. Elles ne sont jamais utilisées à des fins publicitaires, ni vendues, ni partagées avec qui que ce soit. Vela est une app de bien-être, pas un dispositif médical."]),
      ("Achats", [
        "Vela Pro est un achat intégré unique, traité par Apple via l'App Store. Vela ne reçoit jamais vos données de paiement : l'app vérifie seulement sur votre appareil, via StoreKit d'Apple, si Vela Pro est débloqué."]),
      ("Enfants", [
        "Vela n'est pas conçue spécifiquement pour les enfants. Comme elle ne collecte les données de personne, elle ne collecte pas non plus celles des mineurs."]),
      ("Modifications de cette politique", [
        "Si cette politique de confidentialité change, nous publierons la version mise à jour à cette URL, avec sa date."]),
    ],
    "contact_h": "Contact",
    "contact_pre": "Des questions sur cette politique de confidentialité ? Écrivez à ", "contact_post": ".",
  },
  "a11y": {
    "title_tag": "Vela HRV — Accessibilité", "title": "Accessibilité",
    "updated": "Dernière mise à jour : juillet 2026",
    "highlight": "Vela est conçue pour être entièrement utilisable sans voir l'écran : chaque écran fonctionne avec VoiceOver, et aucune information ne repose uniquement sur la couleur.",
    "approach_h": "Notre approche",
    "approach_p": "Vela mesure le stress à travers la variabilité de la fréquence cardiaque sur Apple Watch. Comprendre son propre corps ne devrait pas dépendre de la façon dont on voit ; l'accessibilité est donc traitée comme une fonctionnalité centrale : le principe directeur est qu'une personne aveugle puisse consulter son niveau de stress, explorer son historique, lire ses analyses hebdomadaires et configurer l'app en toute autonomie.",
    "supported_h": "Prise en charge sur Apple Watch",
    "items": [
      ("VoiceOver.", "Chaque élément a une étiquette, une valeur et une description pertinentes. Les graphiques sont exposés en Audio Graphs : l'historique de stress peut être exploré par le son avec la couronne digitale."),
      ("Texte plus grand.", "L'interface utilise Dynamic Type partout. Les affichages compacts, comme l'anneau de score, offrent le visualiseur de contenu agrandi."),
      ("Interface sombre.", "L'interface de Vela est sombre par conception sur tous les écrans, sans flashs lumineux."),
      ("Différencier sans la couleur.", "Les niveaux de stress sont toujours renforcés par un chiffre et un mot — jamais par la couleur seule. Les graphiques ajoutent des lignes de zone lorsque « Différencier sans couleur » est activé."),
      ("Contraste suffisant.", "Tout le texte respecte le ratio de contraste WCAG AA (4,5:1 ou mieux) sur le fond sombre."),
      ("Réduire les animations.", "Les animations sont désactivées ou remplacées par des alternatives statiques quand « Réduire les animations » est activé. Vela respecte aussi Réduire la transparence et Texte en gras."),
    ],
    "no_media": "Vela ne contient ni audio ni vidéo ; les sous-titres et l'audiodescription ne s'appliquent donc pas.",
    "verify_h": "Comment nous le vérifions",
    "verify_p": "Chaque écran passe par les audits d'accessibilité automatisés d'Apple — étiquettes, contraste, taille des zones tactiles et mise à l'échelle du texte — dans le cadre de la suite de tests de l'app, en complément d'une revue manuelle avec VoiceOver. Ces vérifications sont relancées à chaque changement d'interface, pour que l'accessibilité ne régresse pas silencieusement entre les versions.",
    "feedback_h": "Vos retours",
    "feedback_pre": "Si quelque chose dans Vela est difficile à utiliser avec une technologie d'assistance, c'est un bug. Écrivez à ",
    "feedback_post": " — les signalements d'accessibilité sont prioritaires pour la version suivante.",
  },
  "landing": {
    "nav_cta": "Télécharger",
    "title_tag": "Vela — VFC pour Apple Watch. Sans abonnement. Jamais.",
    "meta_desc": "Vela mesure votre variabilité de la fréquence cardiaque (VFC/SDNN) sur Apple Watch et construit votre propre référence personnelle. Tout est traité sur la montre. Se synchronise avec votre iCloud. Sans abonnement, jamais.",
    "eyebrow1": "VFC pour Apple Watch",
    "h1": "Votre calme n'est <em>la moyenne</em> de personne.",
    "hero_p": "Vela mesure votre variabilité de la fréquence cardiaque (SDNN) directement sur votre Apple Watch et construit une référence qui vous est propre — pas un seuil générique de population. Tout le calcul se fait sur la montre. Rien ne transite par nos serveurs, car nous n'en avons pas.",
    "badge_alt": "Télécharger dans l'App Store",
    "wave_kicker": "VFC · EN DIRECT", "wave_state": "AU REPOS",
    "wave_left": "bruit de population", "wave_right_html": "<b>votre référence</b> se stabilise",
    "story_eyebrow": "À propos du nom", "story_h2": "Pourquoi « Vela »",
    "story_p": "« Vela » est le mot espagnol pour désigner la voile d'un bateau — du latin velum. Un voilier ne lutte pas contre le vent : il le lit et ajuste son cap. C'est l'idée qui sous-tend l'application. Plutôt que de vous comparer à une norme extérieure, Vela lit votre propre référence personnelle et vous aide à comprendre vos propres schémas. Le stress ne se combat pas : il se lit et s'ajuste.",
    "baseline_eyebrow": "Pourquoi la moyenne ne fonctionne pas",
    "baseline_h2": "25&nbsp;ms de VFC peut être élevé pour vous et bas pour quelqu'un d'autre.",
    "baseline_p": "La VFC varie énormément d'une personne à l'autre. Un seuil de population traite tout le monde de la même façon — et c'est précisément pour ça qu'il se trompe presque toujours. Vela construit votre propre référence à partir de votre historique réel : si vous avez déjà des données VFC sur votre Apple Watch, elle peut démarrer dès le premier jour ; si vous êtes nouveau, il faut 7 à 14 jours pour qu'elle se stabilise.",
    "legend1": "Seuil générique de population", "legend2": "Échantillons individuels", "legend3": "Votre référence personnelle",
    "principles_eyebrow": "Comment ça marche", "principles_h2": "Quatre décisions, prises pour ne pas changer d'avis.",
    "principles": [
      ("On-device", "Tout le calcul se fait sur votre Watch.", "HealthKit fournit les données, la montre fait le reste. Aucune donnée VFC ne quitte jamais votre appareil vers un serveur Vela."),
      ("Votre iCloud, pas le nôtre", "La synchronisation utilise votre propre compte iCloud", "via CloudKit. Vela n'héberge vos données nulle part — elle ne peut pas, faute d'endroit où les mettre."),
      ("Sans abonnement. Jamais.", "Aucun frais mensuel ni annuel.", "Vela est gratuite aujourd'hui. Une version Pro à paiement unique arrivera plus tard — jamais un abonnement."),
      ("Accessible par défaut", "VoiceOver, Dynamic Type, Reduce Motion", "et 12 langues : espagnol, catalan, basque, galicien, anglais, français, allemand, italien, portugais, tchèque, grec et japonais."),
    ],
    "showcase_eyebrow": "À votre poignet", "showcase_h2": "Un score, un état, une tendance.",
    "showcase_p": "La couleur et l'étiquette textuelle vont toujours ensemble — pensé aussi pour les personnes daltoniennes. Chaque score est expliqué : quelle plage est « Normale », quand elle devient « Élevée », et pourquoi.",
    "showcase_alt": "Trois écrans de Vela sur Apple Watch Ultra : score de stress actuel avec statut Normal, tendance hebdomadaire avec la moyenne du jour, et un écran expliquant les plages Normale et Élevée.",
    "tour_eyebrow": "Visite rapide", "tour_h2": "Trois écrans, chacun avec un seul rôle.",
    "tour": [
      ("Score actuel", "Un chiffre, un état, calculé entièrement sur la montre — sans attendre la moindre synchronisation.", "Écran principal de Vela affichant un score de stress de 68, statut Normal, calculé à l'instant."),
      ("Tendance", "Chaque mesure de la journée, comparée à votre propre ligne pointillée — pas à celle de quelqu'un d'autre.", "Graphique de tendance avec la moyenne de stress du jour et les mesures horaires, comparées à la référence personnelle."),
      ("Plages expliquées", "Fini les chiffres cryptiques : chaque plage indique ce qu'elle signifie et ce à quoi s'attendre.", "Écran expliquant les plages de stress : Normale entre 40 et 69, Élevée entre 70 et 100."),
    ],
    "onboarding_eyebrow": "Comment ça démarre", "onboarding_h2": "Nous demandons la permission avant de mesurer quoi que ce soit.",
    "onboarding_p": "Vela demande l'accès à votre VFC de façon explicite, pas dans les petits caractères. Et si vous débutez avec la mesure de la VFC, elle vous indique combien de temps il reste avant d'avoir une référence fiable — sans prétendre savoir qui vous êtes dès le premier jour.",
    "onboarding_alt": "Parcours d'accueil de Vela sur Apple Watch : écran de bienvenue, demande explicite d'accès aux données de variabilité de la fréquence cardiaque, et écran de construction de la référence indiquant 7 jours restants.",
    "closing_eyebrow": "Téléchargez-la aujourd'hui", "closing_h2": "Sans abonnement. <em>Jamais.</em>",
    "closing_p": "Vela est disponible gratuitement sur l'App Store pour Apple Watch.",
    "footer_support": "Assistance", "footer_privacy": "Confidentialité", "footer_contact": "Contact",
  },
}

L["de"] = {
  "lang_label": "Sprache", "back": "← Zurück zum Support", "back_home": "← Zurück zu Vela", "rights": "Alle Rechte vorbehalten",
  "support_title": "Vela HRV — Support",
  "about_h": "Über die App",
  "about_p1": "Vela misst dein Stressniveau anhand der Herzfrequenzvariabilität (HRV) direkt über deine Apple Watch. Die gesamte Verarbeitung findet auf deinem Gerät statt — deine Daten verlassen weder deine Apple Watch noch deine private iCloud.",
  "about_p2": "In den ersten Tagen erstellt Vela deine persönliche Baseline, damit jede Messung für deinen Körper Sinn ergibt — nicht für einen statistischen Durchschnitt.",
  "faq_h": "Häufige Fragen",
  "faq": [
    ("Welche Apple Watch brauche ich?", "Vela erfordert eine Apple Watch mit watchOS 26 oder neuer. Die App läuft eigenständig — dein iPhone muss für eine Messung nicht in der Nähe sein."),
    ("Warum dauert es ein paar Tage, bis mein Score erscheint?", "Vela muss zuerst deine persönliche HRV kennenlernen, um einen aussagekräftigen Score zu berechnen. In den ersten 7–14 Tagen entsteht deine Baseline — danach spiegelt jede Messung deinen tatsächlichen Zustand wider."),
    ("Wo werden meine Daten gespeichert?", "Die Gesundheitsdaten, die Vela liest, bleiben auf deiner Apple Watch. In dein privates iCloud gehen nur die Ergebnisse, die Vela berechnet, damit du sie auch auf deinen anderen Uhren siehst. Vela hat keine Server, und du kannst alles unter Einstellungen → Meine Daten löschen entfernen. Die Details stehen in der <a href=\"/de/privacy/\">Datenschutzerklärung</a>."),
    ("Welche Berechtigungen braucht Vela?", "Vela bittet um reinen Lesezugriff auf HealthKit: die Herzfrequenzvariabilität für deinen Stress-Score sowie Schlaf, Schritte, aktive Energie, Trainings und Herzfrequenz für deine Batterie. Das sind Daten, die deine Apple Watch bereits automatisch erfasst. Wenn du möchtest, bittet Vela außerdem um die Erlaubnis, dir Mitteilungen für Stresshinweise zu senden. Den Zugriff auf Health kannst du jederzeit auf dem iPhone ändern, in der Health-App: Tippe auf dein Profilbild und dann unter „Datenschutz“ auf „Apps“ → Vela."),
  ],
  "contact_h": "Kontakt & Support",
  "contact_p": "Du hast eine Frage, einen Fehler gefunden oder Feedback? Schreib uns direkt.",
  "privacy": {
    "title_tag": "Vela HRV — Datenschutzerklärung", "title": "Datenschutzerklärung",
    "updated": "Zuletzt aktualisiert: Dezember 2026",
    "highlight": "Vela hat keine Server und erhebt keinerlei personenbezogene Daten. Die Gesundheitsdaten, die Vela liest, bleiben auf deiner Apple Watch, und in deine private iCloud gehen nur die Ergebnisse, die Vela berechnet.",
    "sections": [
      ("Welche Daten Vela nutzt", [
        "Vela liest Daten aus Apple HealthKit, ausschließlich lesend: die Herzfrequenzvariabilität (HRV), um deinen persönlichen Stress-Score und den Trend deiner HRV zu berechnen, sowie Schlaf, Schritte, aktive Energie, Trainings, Herzfrequenz und Ruheherzfrequenz, um deine Batterie zu berechnen — wie viel der Schlaf auflädt und was sie im Laufe des Tages verbraucht. Diese Daten erfasst deine Apple Watch bereits automatisch. Vela schreibt nie in HealthKit."]),
      ("Was Vela speichert, und wo", [
        "Nur auf deiner Apple Watch: eine Kopie deiner HRV-Messwerte der letzten 15 Tage und der Durchschnitt jedes Tages der letzten 120 Tage, mit denen Vela deine persönliche Baseline und den Trend deiner HRV berechnet, sowie diese Baseline. Nichts davon wird synchronisiert, und die Kopie deiner Messwerte ist von Backups ausgenommen. Außerdem speichert die Uhr deinen Score und die Batterie des Tages für die Komplikationen des Zifferblatts.",
        "In deiner privaten iCloud, damit du sie auch auf deinen anderen Uhren siehst: die Ergebnisse, die Vela berechnet — den Verlauf deines Stress-Scores (mit Uhrzeit und Zuverlässigkeit jeder Messung), die Stände deiner Batterie und deine Wochenanalysen. Keine HealthKit-Daten. Die Synchronisierung nutzt Apples CloudKit, in der privaten Datenbank deines Accounts.",
        "Vela hat keine Server: Keine Daten laufen über Systeme, die Vela gehören oder von Vela betrieben werden. Nur du kannst auf deine Daten zugreifen. Weder wir noch Dritte."]),
      ("Wie lange Daten gespeichert werden", [
        "Die HRV-Messwerte auf der Uhr werden nach 15 Tagen verworfen, die Tagesdurchschnitte nach 120. Dein Stressverlauf wird nach einem Jahr automatisch gelöscht. Die Stände der Batterie und die Wochenanalysen bleiben gespeichert, bis du sie löschst."]),
      ("So löschst du deine Daten", [
        "In der App unter Einstellungen → Meine Daten löschen: Damit werden dein Stress- und Batterieverlauf und deine Wochenanalysen von dieser Uhr, aus iCloud und von deinen anderen Uhren gelöscht, dazu die Kopie deiner HRV-Messwerte und deine Baseline. Deine Daten in der Health-App bleiben unberührt. Danach berechnet Vela nichts mehr, bis du auf „Neu beginnen“ tippst.",
        "Auf dem iPhone, in den Einstellungen deines iCloud-Accounts unter Speicher: Dort erscheint Vela als „watchkitapp“, und du kannst löschen, was die App in iCloud speichert.",
        "Wenn du Vela deinstallierst, wird das, was auf der Uhr gespeichert ist, mit der App gelöscht. Was in iCloud liegt, bleibt, bis du es auf einem dieser beiden Wege löschst.",
        "Du kannst Vela den Zugriff auf deine Health-Daten jederzeit auf dem iPhone entziehen oder wieder erteilen: Tippe in der Health-App oben auf dein Profilbild und dann unter „Datenschutz“ auf „Apps“ → Vela. Dort änderst du ihn für jeden Datentyp einzeln oder für alle auf einmal."]),
      ("Dritte", [
        "Vela teilt keine Daten mit Dritten. Wir verwenden keine Analysedienste, keine Werbe-SDKs und keine externen Tracking-Tools.",
        "Wenn du auf deinem iPhone zugestimmt hast, Analysedaten mit App-Entwicklern zu teilen, kann Apple uns anonyme Absturzberichte und Nutzungsstatistiken senden. Apple verwaltet sie, und sie enthalten keine Gesundheitsdaten von dir."]),
      ("Gesundheitsdaten", [
        "Vela nutzt Gesundheitsdaten ausschließlich für seine Funktionen: dein Stressniveau, den Trend deiner HRV und deine Batterie. Sie werden nie für Werbung genutzt, verkauft oder mit jemandem geteilt. Vela ist eine Wellness-App, kein Medizinprodukt."]),
      ("Käufe", [
        "Vela Pro ist ein einmaliger In-App-Kauf, den Apple über den App Store abwickelt. Vela erhält nie deine Zahlungsdaten: Die App prüft nur auf deinem Gerät über Apples StoreKit, ob Vela Pro freigeschaltet ist."]),
      ("Kinder", [
        "Vela ist nicht speziell für Kinder gedacht. Da Vela von niemandem Daten erhebt, erhebt es auch keine Daten von Minderjährigen."]),
      ("Änderungen an dieser Erklärung", [
        "Wenn sich diese Datenschutzerklärung ändert, veröffentlichen wir die aktualisierte Fassung unter dieser URL, mit ihrem Datum."]),
    ],
    "contact_h": "Kontakt",
    "contact_pre": "Fragen zu dieser Datenschutzerklärung? Schreib an ", "contact_post": ".",
  },
  "a11y": {
    "title_tag": "Vela HRV — Barrierefreiheit", "title": "Barrierefreiheit",
    "updated": "Zuletzt aktualisiert: Juli 2026",
    "highlight": "Vela ist so gestaltet, dass es vollständig ohne Blick auf das Display nutzbar ist: Jeder Bildschirm funktioniert mit VoiceOver, und keine Information wird jemals nur über Farbe vermittelt.",
    "approach_h": "Unser Ansatz",
    "approach_p": "Vela misst Stress über die Herzfrequenzvariabilität auf der Apple Watch. Den eigenen Körper zu verstehen sollte nicht davon abhängen, wie man sieht — deshalb wird Barrierefreiheit als Kernfunktion behandelt: Das Leitprinzip ist, dass eine blinde Person ihr Stressniveau prüfen, ihren Verlauf erkunden, ihre wöchentlichen Analysen lesen und die App vollständig eigenständig konfigurieren kann.",
    "supported_h": "Unterstützung auf der Apple Watch",
    "items": [
      ("VoiceOver.", "Jedes Element hat eine aussagekräftige Beschriftung, einen Wert und einen Hinweis. Diagramme sind als Audiodiagramme verfügbar: Der Stressverlauf lässt sich per Klang mit der Digital Crown erkunden."),
      ("Größerer Text.", "Die Oberfläche nutzt durchgehend Dynamic Type. Kompakte Anzeigen wie der Score-Ring bieten die vergrößerte Inhaltsanzeige."),
      ("Dunkle Oberfläche.", "Velas Oberfläche ist auf jedem Bildschirm bewusst dunkel gestaltet, ohne helle Blitze."),
      ("Ohne Farbe differenzieren.", "Stressniveaus werden immer durch eine Zahl und ein Wort verstärkt — niemals nur durch Farbe. Diagramme blenden Zonenlinien ein, wenn „Ohne Farben differenzieren“ aktiviert ist."),
      ("Ausreichender Kontrast.", "Sämtlicher Text erfüllt das WCAG-AA-Kontrastverhältnis (4,5:1 oder besser) auf dem dunklen Hintergrund."),
      ("Bewegung reduzieren.", "Animationen werden deaktiviert oder durch statische Alternativen ersetzt, wenn „Bewegung reduzieren“ aktiv ist. Vela respektiert auch „Transparenz reduzieren“ und „Fetter Text“."),
    ],
    "no_media": "Vela enthält weder Audio- noch Videoinhalte; Untertitel und Audiodeskriptionen sind daher nicht anwendbar.",
    "verify_h": "Wie wir das überprüfen",
    "verify_p": "Jeder Bildschirm durchläuft Apples automatisierte Barrierefreiheits-Audits — Beschriftungen, Kontrast, Größe der Berührungsflächen und Textskalierung — als Teil der Test-Suite der App, ergänzt durch manuelle VoiceOver-Prüfungen. Diese Checks laufen bei jeder Änderung der Oberfläche erneut, damit sich die Barrierefreiheit zwischen Versionen nicht unbemerkt verschlechtert.",
    "feedback_h": "Feedback",
    "feedback_pre": "Wenn etwas in Vela mit assistiven Technologien schwer zu bedienen ist, ist das ein Bug. Schreib an ",
    "feedback_post": " — Barrierefreiheits-Meldungen werden für das nächste Release priorisiert.",
  },
  "landing": {
    "nav_cta": "Herunterladen",
    "title_tag": "Vela — HRV für Apple Watch. Kein Abo. Niemals.",
    "meta_desc": "Vela misst deine Herzfrequenzvariabilität (HRV/SDNN) auf der Apple Watch und erstellt deine eigene persönliche Baseline. Alles wird auf der Uhr verarbeitet. Synchronisiert mit deiner iCloud. Kein Abo, niemals.",
    "eyebrow1": "HRV für Apple Watch",
    "h1": "Deine Ruhe ist <em>niemandes Durchschnitt</em>.",
    "hero_p": "Vela misst deine Herzfrequenzvariabilität (SDNN) direkt auf deiner Apple Watch und erstellt eine Baseline, die wirklich dir gehört — kein generischer Bevölkerungsschwellenwert. Die gesamte Berechnung läuft auf der Uhr. Nichts läuft über unsere Server, weil wir keine haben.",
    "badge_alt": "Laden im App Store",
    "wave_kicker": "SDNN · LIVE", "wave_state": "IN RUHE",
    "wave_left": "Bevölkerungsrauschen", "wave_right_html": "<b>deine Baseline</b> stabilisiert sich",
    "story_eyebrow": "Über den Namen", "story_h2": "Warum „Vela“",
    "story_p": "„Vela“ ist das spanische Wort für das Segel eines Bootes — vom lateinischen velum. Ein Segelboot kämpft nicht gegen den Wind: Es liest ihn und passt den Kurs an. Das ist die Idee hinter der App. Statt dich mit einem externen Standard zu vergleichen, liest Vela deine eigene persönliche Baseline und hilft dir, deine eigenen Muster zu verstehen. Stress wird nicht bekämpft, sondern gelesen und angepasst.",
    "baseline_eyebrow": "Warum der Durchschnitt nicht funktioniert",
    "baseline_h2": "25&nbsp;ms HRV können für dich hoch und für jemand anderen niedrig sein.",
    "baseline_p": "HRV variiert enorm zwischen Menschen. Ein Bevölkerungsschwellenwert behandelt alle gleich — und liegt genau deshalb fast immer falsch. Vela erstellt deine eigene Baseline aus deiner echten Historie: Hast du bereits HRV-Daten auf deiner Apple Watch, kann sie ab Tag eins starten; bist du neu, dauert es 7–14 Tage, bis sie sich stabilisiert.",
    "legend1": "Generischer Bevölkerungsschwellenwert", "legend2": "Einzelne Messwerte", "legend3": "Deine persönliche Baseline",
    "principles_eyebrow": "So funktioniert's", "principles_h2": "Vier Entscheidungen, getroffen, um sie nicht mehr zu ändern.",
    "principles": [
      ("On-device", "Die gesamte Berechnung läuft auf deiner Watch.", "HealthKit liefert die Daten, die Uhr erledigt den Rest. Keine HRV-Daten verlassen jemals dein Gerät in Richtung eines Vela-Servers."),
      ("Deine iCloud, nicht unsere", "Die Synchronisierung nutzt dein eigenes iCloud-Konto", "über CloudKit. Vela speichert deine Daten nirgendwo — das kann es gar nicht, weil es keinen Ort dafür hat."),
      ("Kein Abo. Niemals.", "Keine monatlichen oder jährlichen Gebühren.", "Vela ist heute kostenlos. In Zukunft wird es eine kostenpflichtige Pro-Version mit Einmalzahlung geben — niemals ein Abo."),
      ("Barrierefrei von Haus aus", "VoiceOver, Dynamic Type, Reduce Motion", "und 12 Sprachen: Spanisch, Katalanisch, Baskisch, Galicisch, Englisch, Französisch, Deutsch, Italienisch, Portugiesisch, Tschechisch, Griechisch und Japanisch."),
    ],
    "showcase_eyebrow": "An deinem Handgelenk", "showcase_h2": "Ein Score, ein Zustand, ein Trend.",
    "showcase_p": "Farbe und Textlabel gehören immer zusammen — auch für Menschen mit Farbsehschwäche gedacht. Jeder Score wird erklärt: welcher Bereich „Normal“ ist, wann er zu „Hoch“ wird, und warum.",
    "showcase_alt": "Drei Vela-Bildschirme auf der Apple Watch Ultra: aktueller Stress-Score mit Status Normal, Wochentrend mit Tagesdurchschnitt, und ein Bildschirm, der die Bereiche Normal und Hoch erklärt.",
    "tour_eyebrow": "Kurzer Rundgang", "tour_h2": "Drei Bildschirme, jeder mit genau einer Aufgabe.",
    "tour": [
      ("Aktueller Score", "Eine Zahl, ein Zustand, vollständig auf der Uhr berechnet — ohne auf eine Synchronisierung zu warten.", "Velas Hauptbildschirm mit einem Stress-Score von 68, Status Normal, im Moment berechnet."),
      ("Trend", "Jede Messung des Tages, verglichen mit deiner eigenen gestrichelten Linie — mit niemand anderem.", "Trenddiagramm mit dem Tagesdurchschnitt des Stresses und stündlichen Messwerten, verglichen mit der persönlichen Baseline."),
      ("Bereiche erklärt", "Keine kryptischen Zahlen: Jeder Bereich sagt, was er bedeutet und was zu erwarten ist.", "Bildschirm, der die Stressbereiche erklärt: Normal zwischen 40 und 69, Hoch zwischen 70 und 100."),
    ],
    "onboarding_eyebrow": "So startest du", "onboarding_h2": "Wir fragen um Erlaubnis, bevor wir irgendetwas messen.",
    "onboarding_p": "Vela bittet ausdrücklich um Zugriff auf deine HRV — nicht im Kleingedruckten. Und wenn du neu im Messen von HRV bist, sagt dir Vela, wie lange es noch dauert, bis du eine verlässliche Baseline hast — ohne so zu tun, als würde es dich schon am ersten Tag kennen.",
    "onboarding_alt": "Velas Onboarding-Ablauf auf der Apple Watch: ein Willkommensbildschirm, eine ausdrückliche Zugriffsanfrage für Herzfrequenzvariabilitätsdaten und ein Bildschirm zum Aufbau der Baseline mit noch 7 verbleibenden Tagen.",
    "closing_eyebrow": "Heute herunterladen", "closing_h2": "Kein Abo. <em>Niemals.</em>",
    "closing_p": "Vela ist kostenlos im App Store für Apple Watch erhältlich.",
    "footer_support": "Support", "footer_privacy": "Datenschutz", "footer_contact": "Kontakt",
  },
}

L["it"] = {
  "lang_label": "Lingua", "back": "← Torna al supporto", "back_home": "← Torna a Vela", "rights": "Tutti i diritti riservati",
  "support_title": "Vela HRV — Supporto",
  "about_h": "Informazioni sull'app",
  "about_p1": "Vela misura il tuo livello di stress usando la variabilità della frequenza cardiaca (HRV) direttamente dal tuo Apple Watch. Tutta l'elaborazione avviene sul tuo dispositivo — i tuoi dati non lasciano mai il tuo Apple Watch né il tuo iCloud privato.",
  "about_p2": "Durante i primi giorni, Vela costruisce la tua baseline personale perché ogni misurazione abbia senso per il tuo corpo, non per una media statistica.",
  "faq_h": "Domande frequenti",
  "faq": [
    ("Quale Apple Watch mi serve?", "Vela richiede un Apple Watch con watchOS 26 o successivo. Funziona come app indipendente — l'iPhone non deve essere nelle vicinanze per effettuare una misurazione."),
    ("Perché servono alcuni giorni prima di vedere il mio punteggio?", "Vela deve conoscere la tua HRV personale prima di calcolare un punteggio significativo. Nei primi 7–14 giorni costruisce la tua baseline — da lì in poi, ogni misurazione riflette il tuo stato reale."),
    ("Dove vengono salvati i miei dati?", "I dati sulla salute che legge Vela restano sul tuo Apple Watch. Sul tuo iCloud privato vanno solo i risultati che calcola, così li vedi anche sugli altri tuoi orologi. Vela non ha server, e puoi cancellare tutto da Impostazioni → Elimina i miei dati. I dettagli sono nell'<a href=\"/it/privacy/\">informativa sulla privacy</a>."),
    ("Quali permessi richiede Vela?", "Vela richiede l'accesso in sola lettura a HealthKit: la variabilità della frequenza cardiaca per il tuo punteggio di stress, e il sonno, i passi, l'energia attiva, gli allenamenti e la frequenza cardiaca per la tua Batteria. Sono dati che il tuo Apple Watch raccoglie già automaticamente. Se vuoi, chiede anche il permesso di inviarti notifiche per gli avvisi di stress. Puoi cambiare l'accesso a Salute quando vuoi dall'iPhone, nell'app Salute: tocca la tua foto del profilo e, sotto Privacy, App → Vela."),
  ],
  "contact_h": "Contatti e supporto",
  "contact_p": "Hai una domanda, hai trovato un bug o vuoi condividere un feedback? Scrivici direttamente.",
  "privacy": {
    "title_tag": "Vela HRV — Informativa sulla privacy", "title": "Informativa sulla privacy",
    "updated": "Ultimo aggiornamento: dicembre 2026",
    "highlight": "Vela non ha server e non raccoglie alcun dato personale. I dati sanitari che legge restano sul tuo Apple Watch, e nel tuo iCloud privato vanno solo i risultati che calcola.",
    "sections": [
      ("Quali dati usa Vela", [
        "Vela legge dati da Apple HealthKit, in sola lettura: la variabilità della frequenza cardiaca (HRV) per calcolare il tuo punteggio di stress personale e l'andamento della tua HRV, e il sonno, i passi, l'energia attiva, gli allenamenti, la frequenza cardiaca e la frequenza cardiaca a riposo per calcolare la tua Batteria — quanto la ricarica il sonno e cosa la consuma durante il giorno. Questi dati vengono già raccolti automaticamente dal tuo Apple Watch. Vela non scrive mai in HealthKit."]),
      ("Cosa conserva Vela, e dove", [
        "Solo sul tuo Apple Watch: una copia dei tuoi campioni HRV degli ultimi 15 giorni e la media di ogni giorno degli ultimi 120, con cui Vela calcola la tua baseline personale e l'andamento della tua HRV, oltre a quella baseline. Niente di tutto questo viene sincronizzato, e la copia dei campioni è esclusa dai backup. L'orologio conserva anche il tuo punteggio e la Batteria del giorno per le complicazioni del quadrante.",
        "Nel tuo iCloud privato, perché tu li veda anche sugli altri tuoi orologi: i risultati che calcola Vela, cioè lo storico del tuo punteggio di stress (con l'ora e l'affidabilità di ogni misurazione), i livelli della tua Batteria e le tue analisi settimanali. Nessun dato di HealthKit. La sincronizzazione usa CloudKit di Apple, nel database privato del tuo account.",
        "Vela non ha server: nessun dato passa per sistemi di proprietà di Vela. Solo tu puoi accedere ai tuoi dati. Né noi, né terze parti."]),
      ("Per quanto tempo vengono conservati", [
        "I campioni HRV dell'orologio vengono eliminati dopo 15 giorni, e le medie giornaliere dopo 120. Il tuo storico dello stress si cancella da solo dopo un anno. I livelli della Batteria e le analisi settimanali restano finché non li elimini."]),
      ("Come eliminare i tuoi dati", [
        "Dall'app, in Impostazioni → Elimina i miei dati: elimina lo storico dello stress e della Batteria e le analisi settimanali da questo orologio, da iCloud e dagli altri tuoi orologi, insieme alla copia dei tuoi campioni HRV e alla tua baseline. I tuoi dati nell'app Salute non vengono toccati. Dopo, Vela smette di calcolare finché non tocchi «Ricomincia».",
        "Dall'iPhone, nelle impostazioni del tuo account iCloud, alla voce archiviazione: Vela compare come «watchkitapp», e da lì puoi eliminare ciò che conserva in iCloud.",
        "Se disinstalli Vela, ciò che conserva sull'orologio viene eliminato con l'app, ma ciò che è in iCloud resta finché non lo elimini in uno di questi due modi.",
        "Puoi revocare a Vela l'accesso ai tuoi dati di Salute, o ridarglielo, in qualsiasi momento dall'iPhone: nell'app Salute, tocca la tua foto del profilo in alto e, sotto Privacy, tocca App → Vela. Lì puoi cambiarlo per ogni tipo di dato o per tutti insieme."]),
      ("Terze parti", [
        "Vela non condivide alcun dato con terze parti. Non usiamo servizi di analisi, SDK pubblicitari né strumenti di tracciamento esterni.",
        "Se sul tuo iPhone hai accettato di condividere i dati di analisi con gli sviluppatori di app, Apple può inviarci rapporti sugli arresti anomali e statistiche di utilizzo anonimi. Li gestisce Apple e non includono i tuoi dati sanitari."]),
      ("Dati sanitari", [
        "Vela usa i dati sanitari esclusivamente per le sue funzioni: il tuo livello di stress, l'andamento della tua HRV e la tua Batteria. Non vengono mai usati per pubblicità, né venduti né condivisi con nessuno. Vela è un'app di benessere, non un dispositivo medico."]),
      ("Acquisti", [
        "Vela Pro è un acquisto in-app unico, gestito da Apple tramite l'App Store. Vela non riceve mai i tuoi dati di pagamento: l'app verifica solo sul tuo dispositivo, tramite StoreKit di Apple, se Vela Pro è sbloccato."]),
      ("Minori", [
        "Vela non è pensata specificamente per i bambini. Poiché non raccoglie dati di nessuno, non raccoglie nemmeno quelli dei minori."]),
      ("Modifiche a questa informativa", [
        "Se questa informativa sulla privacy cambia, pubblicheremo la versione aggiornata a questo URL, con la sua data."]),
    ],
    "contact_h": "Contatti",
    "contact_pre": "Domande su questa informativa? Scrivi a ", "contact_post": ".",
  },
  "a11y": {
    "title_tag": "Vela HRV — Accessibilità", "title": "Accessibilità",
    "updated": "Ultimo aggiornamento: luglio 2026",
    "highlight": "Vela è progettata per essere completamente utilizzabile senza guardare lo schermo: ogni schermata funziona con VoiceOver e nessuna informazione dipende mai soltanto dal colore.",
    "approach_h": "Il nostro approccio",
    "approach_p": "Vela misura lo stress attraverso la variabilità della frequenza cardiaca su Apple Watch. Capire il proprio corpo non dovrebbe dipendere da come si vede: per questo l'accessibilità è trattata come una funzionalità centrale. Il principio guida è che una persona cieca possa controllare il proprio livello di stress, esplorare lo storico, leggere le analisi settimanali e configurare l'app in totale autonomia.",
    "supported_h": "Supporto su Apple Watch",
    "items": [
      ("VoiceOver.", "Ogni elemento ha etichetta, valore e descrizione significativi. I grafici sono esposti come Audio Graph: lo storico dello stress può essere esplorato con il suono tramite la corona digitale."),
      ("Testo più grande.", "L'interfaccia usa Dynamic Type ovunque. Gli indicatori compatti, come l'anello del punteggio, offrono il visualizzatore di contenuti ingranditi."),
      ("Interfaccia scura.", "L'interfaccia di Vela è scura per design in ogni schermata, senza lampi luminosi."),
      ("Differenziare senza colore.", "I livelli di stress sono sempre rinforzati da un numero e una parola — mai solo dal colore. I grafici aggiungono linee di zona quando « Differenzia senza colore » è attivo."),
      ("Contrasto sufficiente.", "Tutto il testo rispetta il rapporto di contrasto WCAG AA (4,5:1 o superiore) sullo sfondo scuro."),
      ("Riduci movimento.", "Le animazioni vengono disattivate o sostituite con alternative statiche quando « Riduci movimento » è attivo. Vela rispetta anche Riduci trasparenza e Testo in grassetto."),
    ],
    "no_media": "Vela non contiene audio né video, quindi sottotitoli e audiodescrizioni non si applicano.",
    "verify_h": "Come lo verifichiamo",
    "verify_p": "Ogni schermata passa attraverso gli audit di accessibilità automatici di Apple — etichette, contrasto, dimensione delle aree tattili e ridimensionamento del testo — come parte della suite di test dell'app, insieme alla revisione manuale con VoiceOver. Questi controlli vengono ripetuti a ogni modifica dell'interfaccia, così l'accessibilità non regredisce silenziosamente tra le versioni.",
    "feedback_h": "Feedback",
    "feedback_pre": "Se qualcosa in Vela è difficile da usare con le tecnologie assistive, è un bug. Scrivi a ",
    "feedback_post": " — le segnalazioni di accessibilità hanno priorità per la versione successiva.",
  },
  "landing": {
    "nav_cta": "Scarica",
    "title_tag": "Vela — HRV per Apple Watch. Senza abbonamento. Mai.",
    "meta_desc": "Vela misura la tua variabilità della frequenza cardiaca (HRV/SDNN) su Apple Watch e costruisce la tua baseline personale. Tutto viene elaborato sull'orologio. Si sincronizza con il tuo iCloud. Senza abbonamento, mai.",
    "eyebrow1": "HRV per Apple Watch",
    "h1": "La tua calma non è <em>la media</em> di nessuno.",
    "hero_p": "Vela misura la tua variabilità della frequenza cardiaca (SDNN) direttamente sul tuo Apple Watch e costruisce una baseline tutta tua — non una soglia generica di popolazione. Tutto il calcolo avviene sull'orologio. Nulla passa dai nostri server, perché non ne abbiamo.",
    "badge_alt": "Scarica su App Store",
    "wave_kicker": "SDNN · IN TEMPO REALE", "wave_state": "A RIPOSO",
    "wave_left": "rumore di popolazione", "wave_right_html": "<b>la tua baseline</b> si assesta",
    "story_eyebrow": "Sul nome", "story_h2": "Perché «Vela»",
    "story_p": "«Vela» è anche la vela di una barca — dal latino velum. Una barca a vela non lotta contro il vento: lo legge e regola la rotta. È l'idea alla base dell'app. Invece di confrontarti con uno standard esterno, Vela legge la tua baseline personale e ti aiuta a capire i tuoi schemi. Lo stress non si combatte: si legge e si regola.",
    "baseline_eyebrow": "Perché la media non funziona",
    "baseline_h2": "25&nbsp;ms di HRV può essere alto per te e basso per un'altra persona.",
    "baseline_p": "L'HRV varia enormemente da persona a persona. Una soglia di popolazione tratta tutti allo stesso modo — ed è proprio per questo che quasi sempre sbaglia. Vela costruisce la tua baseline a partire dalla tua storia reale: se hai già dati HRV sul tuo Apple Watch, può partire dal primo giorno; se sei nuovo, ci vogliono 7–14 giorni per assestarsi.",
    "legend1": "Soglia generica di popolazione", "legend2": "Campioni individuali", "legend3": "La tua baseline personale",
    "principles_eyebrow": "Come funziona", "principles_h2": "Quattro decisioni, prese per non cambiare idea.",
    "principles": [
      ("On-device", "Tutto il calcolo avviene sul tuo Watch.", "HealthKit fornisce i dati, l'orologio fa il resto. Nessun dato HRV lascia mai il tuo dispositivo verso un server Vela."),
      ("Il tuo iCloud, non il nostro", "La sincronizzazione usa il tuo account iCloud", "tramite CloudKit. Vela non ospita i tuoi dati da nessuna parte — non può, perché non ha dove."),
      ("Senza abbonamento. Mai.", "Nessuna quota mensile o annuale.", "Vela è gratis oggi. In futuro ci sarà una versione Pro a pagamento unico — mai un abbonamento."),
      ("Accessibile di serie", "VoiceOver, Dynamic Type, Reduce Motion", "e 12 lingue: spagnolo, catalano, basco, galiziano, inglese, francese, tedesco, italiano, portoghese, ceco, greco e giapponese."),
    ],
    "showcase_eyebrow": "Al tuo polso", "showcase_h2": "Un punteggio, uno stato, una tendenza.",
    "showcase_p": "Colore ed etichetta testuale vanno sempre insieme — pensato anche per chi non distingue bene i colori. Ogni punteggio è spiegato: quale intervallo è «Normale», quando diventa «Alto» e perché.",
    "showcase_alt": "Tre schermate di Vela su Apple Watch Ultra: punteggio di stress attuale con stato Normale, tendenza settimanale con la media del giorno, e una schermata che spiega gli intervalli Normale e Alto.",
    "tour_eyebrow": "Tour rapido", "tour_h2": "Tre schermate, ognuna con un solo compito.",
    "tour": [
      ("Punteggio attuale", "Un numero, uno stato, calcolato interamente sull'orologio — senza aspettare alcuna sincronizzazione.", "Schermata principale di Vela con un punteggio di stress di 68, stato Normale, calcolato al momento."),
      ("Tendenza", "Ogni rilevazione del giorno, confrontata con la tua linea tratteggiata — non con quella di nessun altro.", "Grafico della tendenza con la media di stress del giorno e le rilevazioni orarie, confrontate con la baseline personale."),
      ("Intervalli spiegati", "Niente numeri criptici: ogni intervallo dice cosa significa e cosa aspettarsi.", "Schermata che spiega gli intervalli di stress: Normale tra 40 e 69, Alto tra 70 e 100."),
    ],
    "onboarding_eyebrow": "Così inizi", "onboarding_h2": "Ti chiediamo il permesso prima di misurare qualsiasi cosa.",
    "onboarding_p": "Vela chiede l'accesso alla tua HRV in modo esplicito, non nelle note in piccolo. E se sei nuovo nella misurazione dell'HRV, ti dice quanto manca per avere una baseline affidabile — senza fingere di sapere già chi sei il primo giorno.",
    "onboarding_alt": "Flusso di benvenuto di Vela su Apple Watch: schermata di benvenuto, richiesta esplicita di accesso ai dati di variabilità della frequenza cardiaca, e schermata di costruzione della baseline con 7 giorni rimanenti.",
    "closing_eyebrow": "Scaricala oggi", "closing_h2": "Senza abbonamento. <em>Mai.</em>",
    "closing_p": "Vela è disponibile gratuitamente su App Store per Apple Watch.",
    "footer_support": "Supporto", "footer_privacy": "Privacy", "footer_contact": "Contatti",
  },
}

L["pt"] = {
  "lang_label": "Idioma", "back": "← Voltar ao suporte", "back_home": "← Voltar à Vela", "rights": "Todos os direitos reservados",
  "support_title": "Vela HRV — Suporte",
  "about_h": "Sobre a app",
  "about_p1": "A Vela mede o seu nível de stress usando a variabilidade da frequência cardíaca (HRV) diretamente a partir do seu Apple Watch. Todo o processamento acontece no seu dispositivo — os seus dados nunca saem do seu Apple Watch nem do seu iCloud privado.",
  "about_p2": "Durante os primeiros dias, a Vela constrói a sua linha de base pessoal para que cada leitura faça sentido para o seu corpo, e não para uma média estatística.",
  "faq_h": "Perguntas frequentes",
  "faq": [
    ("De que Apple Watch preciso?", "A Vela requer um Apple Watch com watchOS 26 ou posterior. Funciona como app independente — o iPhone não precisa de estar por perto para fazer uma medição."),
    ("Porque demora alguns dias a mostrar a minha pontuação?", "A Vela precisa de conhecer a sua HRV pessoal antes de calcular uma pontuação com significado. Durante os primeiros 7–14 dias constrói a sua linha de base — a partir daí, cada leitura reflete o seu estado real."),
    ("Onde ficam guardados os meus dados?", "Os dados de saúde que a Vela lê ficam no seu Apple Watch. Para o seu iCloud privado só vão os resultados que calcula, para que os veja também nos seus outros relógios. A Vela não tem servidores, e pode apagar tudo em Definições → Apagar os meus dados. Os detalhes estão na <a href=\"/pt/privacy/\">política de privacidade</a>."),
    ("Que permissões precisa a Vela?", "A Vela pede acesso apenas de leitura ao HealthKit: a variabilidade da frequência cardíaca para a sua pontuação de stress, e o sono, os passos, a energia ativa, os treinos e a frequência cardíaca para a sua Bateria. São dados que o seu Apple Watch já recolhe automaticamente. Se quiser, também pede permissão para lhe enviar notificações com os avisos de stress. Pode alterar o acesso à Saúde quando quiser no iPhone, na app Saúde: toque na sua fotografia de perfil e, em Privacidade, Aplicações → Vela."),
  ],
  "contact_h": "Contacto e suporte",
  "contact_p": "Tem alguma pergunta, encontrou um erro ou quer partilhar feedback? Escreva-nos diretamente.",
  "privacy": {
    "title_tag": "Vela HRV — Política de privacidade", "title": "Política de privacidade",
    "updated": "Última atualização: dezembro de 2026",
    "highlight": "A Vela não tem servidores e não recolhe quaisquer dados pessoais. Os dados de saúde que lê ficam no seu Apple Watch, e para o seu iCloud privado só vão os resultados que calcula.",
    "sections": [
      ("Que dados usa a Vela", [
        "A Vela lê dados do Apple HealthKit, apenas em modo de leitura: a variabilidade da frequência cardíaca (HRV) para calcular a sua pontuação de stress pessoal e a tendência da sua HRV, e o sono, os passos, a energia ativa, os treinos, a frequência cardíaca e a frequência cardíaca em repouso para calcular a sua Bateria — quanto o sono a carrega e o que a gasta ao longo do dia. Estes dados já são recolhidos automaticamente pelo seu Apple Watch. A Vela nunca escreve no HealthKit."]),
      ("O que a Vela guarda, e onde", [
        "Só no seu Apple Watch: uma cópia das suas amostras de HRV dos últimos 15 dias e a média de cada dia dos últimos 120, com as quais a Vela calcula a sua linha de base pessoal e a tendência da sua HRV, e essa linha de base. Nada disto é sincronizado, e a cópia das amostras fica fora das cópias de segurança. O relógio guarda também a sua pontuação e a Bateria do dia para as complicações do mostrador.",
        "No seu iCloud privado, para que também os veja nos seus outros relógios: os resultados que a Vela calcula, ou seja, o histórico da sua pontuação de stress (com a hora e a fiabilidade de cada leitura), os níveis da sua Bateria e as suas análises semanais. Nenhum dado do HealthKit. A sincronização usa o CloudKit, da Apple, na base de dados privada da sua conta.",
        "A Vela não tem servidores: nenhum dado passa por sistemas detidos ou operados pela Vela. Só você pode aceder aos seus dados. Nem nós, nem terceiros."]),
      ("Durante quanto tempo são guardados", [
        "As amostras de HRV do relógio são descartadas ao fim de 15 dias, e as médias diárias ao fim de 120. O seu histórico de stress é apagado automaticamente ao fim de um ano. Os níveis da Bateria e as análises semanais ficam guardados até os apagar."]),
      ("Como apagar os seus dados", [
        "Na app, em Definições → Apagar os meus dados: apaga o histórico de stress e de Bateria e as análises semanais deste relógio, do iCloud e dos seus outros relógios, bem como a cópia das suas amostras de HRV e a sua linha de base. Os seus dados da app Saúde não são tocados. Depois, a Vela deixa de calcular até tocar em «Começar de novo».",
        "No iPhone, nas definições da sua conta iCloud, na secção de armazenamento: a Vela aparece como «watchkitapp», e a partir daí pode apagar o que ela guarda no iCloud.",
        "Se desinstalar a Vela, o que ela guarda no relógio é apagado com a app, mas o que está no iCloud fica lá até o apagar de uma destas duas formas.",
        "Pode retirar à Vela o acesso aos seus dados de Saúde, ou voltar a dá-lo, a qualquer momento no iPhone: na app Saúde, toque na sua fotografia de perfil, em cima, e, em Privacidade, toque em Aplicações → Vela. Aí pode alterá-lo para cada tipo de dados ou para todos de uma vez."]),
      ("Terceiros", [
        "A Vela não partilha quaisquer dados com terceiros. Não usamos serviços de análise, SDK de publicidade nem ferramentas de rastreio externas.",
        "Se no seu iPhone aceitou partilhar dados de análise com os programadores de apps, a Apple pode enviar-nos relatórios de falhas e estatísticas de utilização anónimos. São geridos pela Apple e não incluem os seus dados de saúde."]),
      ("Dados de saúde", [
        "A Vela usa os dados de saúde exclusivamente para as suas funcionalidades: o seu nível de stress, a tendência da sua HRV e a sua Bateria. Nunca são usados para publicidade, nem vendidos nem partilhados com ninguém. A Vela é uma app de bem-estar, não um dispositivo médico."]),
      ("Compras", [
        "O Vela Pro é uma compra única na app, processada pela Apple através da App Store. A Vela nunca recebe os seus dados de pagamento: a app apenas verifica no seu dispositivo, através do StoreKit da Apple, se o Vela Pro está desbloqueado."]),
      ("Crianças", [
        "A Vela não foi concebida especificamente para crianças. Como não recolhe dados de ninguém, também não recolhe dados de menores."]),
      ("Alterações a esta política", [
        "Se esta política de privacidade mudar, publicaremos a versão atualizada neste URL, com a respetiva data."]),
    ],
    "contact_h": "Contacto",
    "contact_pre": "Tem perguntas sobre esta política de privacidade? Escreva para ", "contact_post": ".",
  },
  "a11y": {
    "title_tag": "Vela HRV — Acessibilidade", "title": "Acessibilidade",
    "updated": "Última atualização: julho de 2026",
    "highlight": "A Vela foi desenhada para poder ser usada por completo sem ver o ecrã: todos os ecrãs funcionam com o VoiceOver e nenhuma informação depende apenas da cor.",
    "approach_h": "A nossa abordagem",
    "approach_p": "A Vela mede o stress através da variabilidade da frequência cardíaca no Apple Watch. Compreender o próprio corpo não deveria depender de como se vê, por isso a acessibilidade é tratada como uma funcionalidade central: o princípio orientador é que uma pessoa cega possa consultar o seu nível de stress, explorar o histórico, ler as análises semanais e configurar a app de forma totalmente autónoma.",
    "supported_h": "Compatibilidade no Apple Watch",
    "items": [
      ("VoiceOver.", "Todos os elementos têm etiqueta, valor e descrição com significado. Os gráficos são expostos como Audio Graphs: o histórico de stress pode ser explorado por som com a coroa digital."),
      ("Texto maior.", "A interface usa Dynamic Type em toda a app. Os indicadores compactos, como o anel de pontuação, oferecem o visualizador de conteúdo ampliado."),
      ("Interface escura.", "A interface da Vela é escura por design em todos os ecrãs, sem flashes brilhantes."),
      ("Diferenciar sem ser só pela cor.", "Os níveis de stress são sempre reforçados com um número e uma palavra — nunca apenas com cor. Os gráficos acrescentam linhas de zona ao ativar «Diferenciar sem cor»."),
      ("Contraste suficiente.", "Todo o texto cumpre o rácio de contraste WCAG AA (4,5:1 ou superior) sobre o fundo escuro."),
      ("Reduzir movimento.", "As animações são desativadas ou substituídas por alternativas estáticas com «Reduzir movimento» ativado. A Vela também respeita Reduzir transparência e Texto a negrito."),
    ],
    "no_media": "A Vela não contém áudio nem vídeo, pelo que as legendas e as audiodescrições não se aplicam.",
    "verify_h": "Como o verificamos",
    "verify_p": "Todos os ecrãs passam pelas auditorias automáticas de acessibilidade da Apple — etiquetas, contraste, tamanho das áreas de toque e escalado do texto — como parte da bateria de testes da app, juntamente com revisão manual com o VoiceOver. Estas verificações repetem-se a cada alteração da interface, para que a acessibilidade não se degrade silenciosamente entre versões.",
    "feedback_h": "Comentários",
    "feedback_pre": "Se algo na Vela for difícil de usar com tecnologia de apoio, é um bug. Escreva para ",
    "feedback_post": " — os relatórios de acessibilidade têm prioridade para a versão seguinte.",
  },
  "landing": {
    "nav_cta": "Transferir",
    "title_tag": "Vela — HRV para Apple Watch. Sem subscrição. Nunca.",
    "meta_desc": "A Vela mede a sua variabilidade da frequência cardíaca (HRV/SDNN) no Apple Watch e constrói a sua própria linha de base pessoal. Tudo é processado no relógio. Sincroniza com o seu iCloud. Sem subscrição, nunca.",
    "eyebrow1": "HRV para Apple Watch",
    "h1": "A sua calma não é <em>a média</em> de ninguém.",
    "hero_p": "A Vela mede a sua variabilidade da frequência cardíaca (SDNN) diretamente no seu Apple Watch e constrói uma linha de base própria — não um limiar genérico de população. Todo o cálculo acontece no relógio. Nada passa pelos nossos servidores, porque não os temos.",
    "badge_alt": "Transferir da App Store",
    "wave_kicker": "SDNN · EM TEMPO REAL", "wave_state": "EM REPOUSO",
    "wave_left": "ruído de população", "wave_right_html": "<b>a sua linha de base</b> assenta",
    "story_eyebrow": "Sobre o nome", "story_h2": "Porquê «Vela»",
    "story_p": "«Vela» também é a vela de um barco — do latim velum. Um veleiro não luta contra o vento: lê-o e ajusta o rumo. Essa é a ideia por trás da aplicação. Em vez de impor um padrão externo, a Vela lê a sua própria linha de base pessoal e ajuda a perceber os seus próprios padrões. O stress não se combate: lê-se e ajusta-se.",
    "baseline_eyebrow": "Porque é que a média não serve",
    "baseline_h2": "25&nbsp;ms de HRV pode ser alto para si e baixo para outra pessoa.",
    "baseline_p": "A HRV varia enormemente entre pessoas. Um limiar de população trata todos da mesma forma — e é precisamente por isso que quase sempre falha. A Vela constrói a sua própria linha de base a partir do seu histórico real: se já tem dados de HRV no seu Apple Watch, pode começar desde o primeiro dia; se é novo, demora entre 7 e 14 dias a assentar.",
    "legend1": "Limiar genérico de população", "legend2": "Amostras individuais", "legend3": "A sua linha de base pessoal",
    "principles_eyebrow": "Como funciona", "principles_h2": "Quatro decisões, tomadas para não mudar de ideias.",
    "principles": [
      ("On-device", "Todo o cálculo acontece no seu Watch.", "O HealthKit fornece os dados, o relógio faz o resto. Nenhum dado de HRV sai do seu dispositivo em direção a um servidor da Vela."),
      ("O seu iCloud, não o nosso", "A sincronização usa a sua própria conta iCloud", "via CloudKit. A Vela não aloja os seus dados em lado nenhum — não pode, porque não tem onde."),
      ("Sem subscrição. Nunca.", "Sem quotas mensais nem anuais.", "A Vela é gratuita hoje. No futuro haverá uma versão Pro de pagamento único — nunca uma subscrição."),
      ("Acessível por predefinição", "VoiceOver, Dynamic Type, Reduce Motion", "e 12 idiomas: castelhano, catalão, basco, galego, inglês, francês, alemão, italiano, português, checo, grego e japonês."),
    ],
    "showcase_eyebrow": "No seu pulso", "showcase_h2": "Uma pontuação, um estado, uma tendência.",
    "showcase_p": "A cor e a etiqueta de texto andam sempre juntas — pensado também para quem não distingue bem as cores. Cada pontuação é explicada: que intervalo é «Normal», quando passa a «Alto» e porquê.",
    "showcase_alt": "Três ecrãs da Vela no Apple Watch Ultra: pontuação de stress atual com estado Normal, tendência semanal com a média do dia, e um ecrã a explicar os intervalos Normal e Alto.",
    "tour_eyebrow": "Percurso rápido", "tour_h2": "Três ecrãs, cada um com uma única função.",
    "tour": [
      ("Pontuação atual", "Um número, um estado, calculado inteiramente no relógio — sem esperar que nada sincronize.", "Ecrã principal da Vela a mostrar uma pontuação de stress de 68, estado Normal, calculado no momento."),
      ("Tendência", "Cada leitura do dia, comparada com a sua própria linha tracejada — não com a de mais ninguém.", "Gráfico de tendência com a média de stress do dia e as leituras de cada hora, comparadas com a linha de base pessoal."),
      ("Intervalos explicados", "Nada de números crípticos: cada intervalo diz o que significa e o que esperar.", "Ecrã a explicar os intervalos de stress: Normal entre 40 e 69, Alto entre 70 e 100."),
    ],
    "onboarding_eyebrow": "Assim começa", "onboarding_h2": "Pedimos permissão antes de medir seja o que for.",
    "onboarding_p": "A Vela pede acesso à sua HRV de forma explícita, não na letra pequena. E se é novo a medir HRV, diz-lhe quanto falta para ter uma linha de base fiável — sem fingir que já sabe quem é no primeiro dia.",
    "onboarding_alt": "Fluxo de boas-vindas da Vela no Apple Watch: ecrã de boas-vindas, pedido explícito de acesso aos dados de variabilidade da frequência cardíaca, e ecrã de construção da linha de base com 7 dias restantes.",
    "closing_eyebrow": "Transfira-a hoje", "closing_h2": "Sem subscrição. <em>Nunca.</em>",
    "closing_p": "A Vela está disponível gratuitamente na App Store para Apple Watch.",
    "footer_support": "Suporte", "footer_privacy": "Privacidade", "footer_contact": "Contacto",
  },
}

L["cs"] = {
  "lang_label": "Jazyk", "back": "← Zpět na podporu", "back_home": "← Zpět na Vela", "rights": "Všechna práva vyhrazena",
  "support_title": "Vela HRV — Podpora",
  "about_h": "O aplikaci",
  "about_p1": "Vela měří vaši úroveň stresu pomocí variability srdečního tepu (HRV) přímo z vašich Apple Watch. Veškeré zpracování probíhá ve vašem zařízení — vaše data nikdy neopustí vaše Apple Watch ani váš soukromý iCloud.",
  "about_p2": "Během prvních dní si Vela vytvoří vaši osobní základní linii, aby každé měření dávalo smysl pro vaše tělo, ne pro statistický průměr.",
  "faq_h": "Časté dotazy",
  "faq": [
    ("Jaké Apple Watch potřebuji?", "Vela vyžaduje Apple Watch s watchOS 26 nebo novějším. Funguje jako samostatná aplikace — pro měření nemusíte mít iPhone poblíž."),
    ("Proč trvá několik dní, než se zobrazí moje skóre?", "Vela se nejdřív musí naučit vaše osobní HRV, než dokáže spočítat smysluplné skóre. Během prvních 7–14 dní si vytváří vaši základní linii — od té chvíle každé měření odráží váš skutečný stav."),
    ("Kde se ukládají moje data?", "Zdravotní data, která Vela čte, zůstávají ve vašich Apple Watch. Do vašeho soukromého iCloudu jdou jen výsledky, které spočítá, abyste je viděli i na dalších hodinkách. Vela nemá žádné servery a všechno můžete smazat v Nastavení → Smazat moje data. Podrobnosti najdete v <a href=\"/cs/privacy/\">zásadách ochrany soukromí</a>."),
    ("Jaká oprávnění Vela potřebuje?", "Vela žádá o přístup k HealthKitu pouze pro čtení: variabilitu srdečního tepu pro vaše skóre stresu a spánek, kroky, aktivní energii, tréninky a srdeční tep pro vaši Baterii. Jsou to data, která vaše Apple Watch už automaticky shromažďují. Pokud chcete, požádá také o povolení posílat vám oznámení s upozorněními na stres. Přístup ke Zdraví můžete kdykoli změnit v iPhonu, v aplikaci Zdraví: klepněte na svůj profilový obrázek a v části Soukromí na Aplikace → Vela."),
  ],
  "contact_h": "Kontakt a podpora",
  "contact_p": "Máte dotaz, našli jste chybu nebo se chcete podělit o zpětnou vazbu? Napište nám přímo.",
  "privacy": {
    "title_tag": "Vela HRV — Zásady ochrany soukromí", "title": "Zásady ochrany soukromí",
    "updated": "Poslední aktualizace: prosinec 2026",
    "highlight": "Vela nemá žádné servery a neshromažďuje žádné osobní údaje. Zdravotní data, která čte, zůstávají ve vašich Apple Watch a do vašeho soukromého iCloudu jdou jen výsledky, které spočítá.",
    "sections": [
      ("Jaká data Vela používá", [
        "Vela čte data z Apple HealthKitu, pouze pro čtení: variabilitu srdečního tepu (HRV), aby spočítala vaše osobní skóre stresu a trend vaší HRV, a spánek, kroky, aktivní energii, tréninky, srdeční tep a klidový srdeční tep, aby spočítala vaši Baterii — kolik ji nabije spánek a co ji během dne vybíjí. Tato data už vaše Apple Watch shromažďují automaticky. Vela do HealthKitu nikdy nezapisuje."]),
      ("Co Vela ukládá a kde", [
        "Pouze ve vašich Apple Watch: kopii vašich vzorků HRV za posledních 15 dní a průměr každého dne za posledních 120 dní, z nichž Vela počítá vaši osobní základní linii a trend vaší HRV, a tuto základní linii. Nic z toho se nesynchronizuje a kopie vzorků je vyloučena ze záloh. Hodinky také ukládají vaše dnešní skóre a Baterii pro komplikace ciferníku.",
        "Ve vašem soukromém iCloudu, abyste je viděli i na svých dalších hodinkách: výsledky, které Vela spočítá — historii vašeho skóre stresu (s časem a spolehlivostí každého měření), úrovně vaší Baterie a vaše týdenní analýzy. Žádná data z HealthKitu. Synchronizace používá CloudKit od Applu, v soukromé databázi vašeho účtu.",
        "Vela nemá žádné servery: žádná data neprocházejí systémy, které vlastní nebo provozuje Vela. K vašim datům máte přístup jen vy. Ne my, ne třetí strany."]),
      ("Jak dlouho se data uchovávají", [
        "Vzorky HRV v hodinkách se po 15 dnech zahazují a denní průměry po 120 dnech. Historie stresu se sama smaže po roce. Úrovně Baterie a týdenní analýzy zůstávají uložené, dokud je nesmažete."]),
      ("Jak smazat svá data", [
        "V aplikaci v Nastavení → Smazat moje data: smaže historii stresu a Baterie a týdenní analýzy z těchto hodinek, z iCloudu i z vašich dalších hodinek, spolu s kopií vašich vzorků HRV a vaší základní linií. Vaše data v aplikaci Zdraví zůstanou nedotčena. Potom Vela přestane počítat, dokud neklepnete na „Začít znovu“.",
        "V iPhonu, v nastavení vašeho účtu iCloud, v části úložiště: Vela se tam zobrazuje jako „watchkitapp“ a odtud můžete smazat, co ukládá v iCloudu.",
        "Pokud Velu odinstalujete, to, co ukládá v hodinkách, se smaže spolu s aplikací, ale data v iCloudu tam zůstanou, dokud je nesmažete jedním z těchto dvou způsobů.",
        "Přístup Vely k vašim datům ze Zdraví můžete kdykoli odebrat nebo znovu povolit v iPhonu: v aplikaci Zdraví klepněte nahoře na svůj profilový obrázek a v části Soukromí na Aplikace → Vela. Tam ho můžete změnit pro každý typ dat zvlášť nebo pro všechny najednou."]),
      ("Třetí strany", [
        "Vela nesdílí žádná data se třetími stranami. Nepoužíváme analytické služby, reklamní SDK ani žádné externí sledovací nástroje.",
        "Pokud jste v iPhonu souhlasili se sdílením analytických dat s vývojáři aplikací, může nám Apple posílat anonymní hlášení o pádech a statistiky používání. Spravuje je Apple a neobsahují vaše zdravotní data."]),
      ("Zdravotní data", [
        "Vela používá zdravotní data výhradně pro své funkce: vaši úroveň stresu, trend vaší HRV a vaši Baterii. Nikdy se nepoužívají k reklamě, neprodávají se ani se s nikým nesdílejí. Vela je aplikace pro wellbeing, ne zdravotnický prostředek."]),
      ("Nákupy", [
        "Vela Pro je jednorázový nákup v aplikaci, který zpracovává Apple prostřednictvím App Storu. Vela nikdy nedostává vaše platební údaje: aplikace pouze ve vašem zařízení ověří přes Apple StoreKit, zda je Vela Pro odemčená."]),
      ("Děti", [
        "Vela není navržena speciálně pro děti. Protože neshromažďuje data od nikoho, neshromažďuje je ani od nezletilých."]),
      ("Změny těchto zásad", [
        "Pokud se tyto zásady ochrany soukromí změní, zveřejníme aktualizovanou verzi na této adrese URL s jejím datem."]),
    ],
    "contact_h": "Kontakt",
    "contact_pre": "Máte dotazy k těmto zásadám ochrany soukromí? Napište na ", "contact_post": ".",
  },
  "a11y": {
    "title_tag": "Vela HRV — Přístupnost", "title": "Přístupnost",
    "updated": "Poslední aktualizace: červenec 2026",
    "highlight": "Vela je navržena tak, aby byla plně použitelná i bez zraku: každá obrazovka funguje s VoiceOverem a žádná informace není nikdy sdělována pouze barvou.",
    "approach_h": "Náš přístup",
    "approach_p": "Vela měří stres prostřednictvím variability srdečního tepu na Apple Watch. Porozumění vlastnímu tělu by nemělo záviset na tom, jak vidíte, a proto je přístupnost považována za základní funkci: hlavní zásadou je, aby si nevidomý uživatel mohl zkontrolovat úroveň stresu, procházet svou historii, číst týdenní přehledy a nastavit aplikaci zcela samostatně.",
    "supported_h": "Podpora na Apple Watch",
    "items": [
      ("VoiceOver.", "Každý prvek má smysluplný popisek, hodnotu a nápovědu. Grafy jsou dostupné jako zvukové grafy (Audio Graphs), takže historii stresu lze prozkoumat sluchem pomocí Digital Crown."),
      ("Větší text.", "Rozhraní všude používá Dynamic Type. Kompaktní prvky, jako je prstenec skóre, nabízejí Prohlížeč velkého obsahu."),
      ("Tmavé rozhraní.", "Rozhraní Vely je záměrně tmavé na každé obrazovce, bez jasných záblesků."),
      ("Rozlišení bez barvy.", "Úrovně stresu jsou vždy doplněny číslem a slovem — nikdy jen barvou. Grafy přidávají linie pásem, když je zapnuto „Rozlišovat bez barvy“."),
      ("Dostatečný kontrast.", "Veškerý text splňuje kontrastní poměr WCAG AA (4,5:1 nebo lepší) na tmavém pozadí."),
      ("Omezení pohybu.", "Animace se vypnou nebo nahradí statickými alternativami, když je zapnuto „Omezit pohyb“. Vela také respektuje Omezit průhlednost a Tučný text."),
    ],
    "no_media": "Vela neobsahuje žádný zvuk ani video, takže titulky a zvukové popisy se neuplatňují.",
    "verify_h": "Jak to ověřujeme",
    "verify_p": "Každá obrazovka prochází automatickými audity přístupnosti od Applu — kontrola popisků, kontrastu, velikosti dotykových cílů a škálování textu — jako součást testovací sady aplikace, spolu s ruční kontrolou pomocí VoiceOveru. Tyto kontroly se spouští znovu při každé změně rozhraní, aby se přístupnost mezi verzemi tiše nezhoršila.",
    "feedback_h": "Zpětná vazba",
    "feedback_pre": "Pokud se něco ve Vele obtížně používá s asistivními technologiemi, je to chyba. Napište prosím na ",
    "feedback_post": " — hlášení o přístupnosti mají prioritu pro další vydání.",
  },
  "landing": {
    "nav_cta": "Stáhnout",
    "title_tag": "Vela — HRV pro Apple Watch. Žádné předplatné. Nikdy.",
    "meta_desc": "Vela měří vaši variabilitu srdečního tepu (HRV/SDNN) na Apple Watch a vytváří vaši vlastní osobní základní linii. Vše se zpracovává na hodinkách. Synchronizuje se s vaším iCloudem. Žádné předplatné, nikdy.",
    "eyebrow1": "HRV pro Apple Watch",
    "h1": "Váš klid není <em>ničí průměr</em>.",
    "hero_p": "Vela měří vaši variabilitu srdečního tepu (SDNN) přímo na vašich Apple Watch a vytváří základní linii, která patří vám — ne obecný populační práh. Veškerý výpočet probíhá na hodinkách. Nic nikdy neprochází našimi servery, protože žádné nemáme.",
    "badge_alt": "Stáhnout v App Store",
    "wave_kicker": "SDNN · ŽIVĚ", "wave_state": "V KLIDU",
    "wave_left": "populační šum", "wave_right_html": "<b>vaše základní linie</b> se ustálí",
    "story_eyebrow": "O názvu", "story_h2": "Proč „Vela“",
    "story_p": "„Vela“ je španělsky také plachta lodi — z latinského velum. Plachetnice s větrem nebojuje: čte ho a upravuje kurz. To je myšlenka celé aplikace. Místo aby vás srovnávala s vnějším standardem, Vela čte vaši vlastní osobní základní linii a pomáhá vám pochopit vaše vlastní vzorce. Se stresem se nebojuje — čte se a přizpůsobuje.",
    "baseline_eyebrow": "Proč průměr nefunguje",
    "baseline_h2": "25&nbsp;ms HRV může být pro vás vysoká a pro někoho jiného nízká.",
    "baseline_p": "HRV se mezi lidmi enormně liší. Populační práh zachází se všemi stejně — a přesně proto se skoro vždy mýlí. Vela vytváří vaši vlastní základní linii z vaší skutečné historie: pokud už na Apple Watch data HRV máte, může začít hned první den; pokud jste noví, ustálí se za 7–14 dní.",
    "legend1": "Obecný populační práh", "legend2": "Jednotlivé vzorky", "legend3": "Vaše osobní základní linie",
    "principles_eyebrow": "Jak to funguje", "principles_h2": "Čtyři rozhodnutí, učiněná tak, abychom je neměnili.",
    "principles": [
      ("On-device", "Veškerý výpočet probíhá na vašich Watch.", "HealthKit poskytuje data, hodinky udělají zbytek. Žádná data HRV nikdy neopustí vaše zařízení směrem k serveru Vely."),
      ("Váš iCloud, ne náš", "Synchronizace používá váš vlastní účet iCloud", "přes CloudKit. Vela vaše data nikde nehostuje — nemůže, protože nemá kde."),
      ("Žádné předplatné. Nikdy.", "Žádné měsíční ani roční poplatky.", "Vela je dnes zdarma. V budoucnu bude placená verze Pro s jednorázovou platbou — nikdy ne předplatné."),
      ("Přístupná ve výchozím stavu", "VoiceOver, Dynamic Type, Reduce Motion", "a 12 jazyků: španělština, katalánština, baskičtina, galicijština, angličtina, francouzština, němčina, italština, portugalština, čeština, řečtina a japonština."),
    ],
    "showcase_eyebrow": "Na vašem zápěstí", "showcase_h2": "Jedno skóre, jeden stav, jeden trend.",
    "showcase_p": "Barva a textový popisek jdou vždy spolu — navrženo i s ohledem na barvoslepost. Každé skóre je vysvětleno: který rozsah se počítá jako „Normální“, kdy se stává „Vysokým“ a proč.",
    "showcase_alt": "Tři obrazovky Vely na Apple Watch Ultra: aktuální skóre stresu se stavem Normální, týdenní trend s denním průměrem a obrazovka vysvětlující rozsahy Normální a Vysoký.",
    "tour_eyebrow": "Rychlá prohlídka", "tour_h2": "Tři obrazovky, každá s jediným úkolem.",
    "tour": [
      ("Aktuální skóre", "Jedno číslo, jeden stav, spočítané kompletně na hodinkách — bez čekání na jakoukoli synchronizaci.", "Hlavní obrazovka Vely se skóre stresu 68, stav Normální, spočítáno v daném okamžiku."),
      ("Trend", "Každé měření dne, porovnané s vaší vlastní přerušovanou čárou — ne s ničí jinou.", "Graf trendu s denním průměrem stresu a hodinovými měřeními, porovnanými s osobní základní linií."),
      ("Vysvětlené rozsahy", "Žádná záhadná čísla: každý rozsah říká, co znamená a co čekat.", "Obrazovka vysvětlující rozsahy stresu: Normální mezi 40 a 69, Vysoký mezi 70 a 100."),
    ],
    "onboarding_eyebrow": "Jak začít", "onboarding_h2": "Než začneme cokoli měřit, požádáme o svolení.",
    "onboarding_p": "Vela žádá o přístup k vaší HRV výslovně, ne v drobném písmu. A pokud s měřením HRV začínáte, řekne vám, jak dlouho potrvá, než budete mít spolehlivou základní linii — aniž by předstírala, že vás zná už první den.",
    "onboarding_alt": "Úvodní průvodce Vely na Apple Watch: uvítací obrazovka, výslovná žádost o přístup k datům variability srdečního tepu a obrazovka budování základní linie se zbývajícími 7 dny.",
    "closing_eyebrow": "Stáhněte si ji dnes", "closing_h2": "Žádné předplatné. <em>Nikdy.</em>",
    "closing_p": "Vela je k dispozici zdarma v App Store pro Apple Watch.",
    "footer_support": "Podpora", "footer_privacy": "Soukromí", "footer_contact": "Kontakt",
  },
}

L["el"] = {
  "lang_label": "Γλώσσα", "back": "← Επιστροφή στην υποστήριξη", "back_home": "← Επιστροφή στο Vela", "rights": "Με την επιφύλαξη παντός δικαιώματος",
  "support_title": "Vela HRV — Υποστήριξη",
  "about_h": "Σχετικά με την εφαρμογή",
  "about_p1": "Το Vela μετρά το επίπεδο άγχους σας χρησιμοποιώντας τη μεταβλητότητα του καρδιακού ρυθμού (HRV) απευθείας από το Apple Watch σας. Όλη η επεξεργασία γίνεται στη συσκευή σας — τα δεδομένα σας δεν φεύγουν ποτέ από το Apple Watch σας ή το ιδιωτικό σας iCloud.",
  "about_p2": "Τις πρώτες ημέρες, το Vela χτίζει το προσωπικό σας baseline ώστε κάθε μέτρηση να έχει νόημα για το σώμα σας, όχι για έναν στατιστικό μέσο όρο.",
  "faq_h": "Συχνές ερωτήσεις",
  "faq": [
    ("Ποιο Apple Watch χρειάζομαι;", "Το Vela απαιτεί Apple Watch με watchOS 26 ή νεότερο. Λειτουργεί ως αυτόνομη εφαρμογή — το iPhone σας δεν χρειάζεται να είναι κοντά για να γίνει μια μέτρηση."),
    ("Γιατί χρειάζονται μερικές ημέρες για να εμφανιστεί το σκορ μου;", "Το Vela πρέπει πρώτα να μάθει το προσωπικό σας HRV για να υπολογίσει ένα ουσιαστικό σκορ. Τις πρώτες 7–14 ημέρες χτίζει το baseline σας — από εκεί και πέρα, κάθε μέτρηση αντικατοπτρίζει την πραγματική σας κατάσταση."),
    ("Πού αποθηκεύονται τα δεδομένα μου;", "Τα δεδομένα υγείας που διαβάζει το Vela μένουν στο Apple Watch σας. Στο ιδιωτικό σας iCloud πηγαίνουν μόνο τα αποτελέσματα που υπολογίζει, για να τα βλέπετε και στα άλλα ρολόγια σας. Το Vela δεν έχει διακομιστές, και μπορείτε να τα διαγράψετε όλα από τις Ρυθμίσεις → Διαγραφή δεδομένων μου. Οι λεπτομέρειες βρίσκονται στην <a href=\"/el/privacy/\">πολιτική απορρήτου</a>."),
    ("Ποιες άδειες χρειάζεται το Vela;", "Το Vela ζητά πρόσβαση μόνο για ανάγνωση στο HealthKit: τη μεταβλητότητα καρδιακού ρυθμού για το σκορ άγχους σας, και τον ύπνο, τα βήματα, την ενεργή ενέργεια, τις προπονήσεις και τον καρδιακό ρυθμό για την Μπαταρία σας. Είναι δεδομένα που το Apple Watch σας συλλέγει ήδη αυτόματα. Αν θέλετε, ζητά επίσης άδεια να σας στέλνει ειδοποιήσεις για το άγχος. Μπορείτε να αλλάξετε την πρόσβαση στην Υγεία όποτε θέλετε από το iPhone, στην εφαρμογή Υγεία: αγγίξτε τη φωτογραφία του προφίλ σας και, στην ενότητα «Απόρρητο», «Εφαρμογές» → Vela."),
  ],
  "contact_h": "Επικοινωνία & υποστήριξη",
  "contact_p": "Έχετε μια ερώτηση, βρήκατε ένα σφάλμα ή θέλετε να μοιραστείτε σχόλια; Επικοινωνήστε απευθείας.",
  "privacy": {
    "title_tag": "Vela HRV — Πολιτική απορρήτου", "title": "Πολιτική απορρήτου",
    "updated": "Τελευταία ενημέρωση: Δεκέμβριος 2026",
    "highlight": "Το Vela δεν έχει διακομιστές και δεν συλλέγει κανένα προσωπικό δεδομένο. Τα δεδομένα υγείας που διαβάζει μένουν στο Apple Watch σας, και στο ιδιωτικό σας iCloud πηγαίνουν μόνο τα αποτελέσματα που υπολογίζει.",
    "sections": [
      ("Ποια δεδομένα χρησιμοποιεί το Vela", [
        "Το Vela διαβάζει δεδομένα από το Apple HealthKit, μόνο για ανάγνωση: τη μεταβλητότητα καρδιακού ρυθμού (HRV) για να υπολογίσει το προσωπικό σας σκορ άγχους και την τάση της HRV σας, καθώς και τον ύπνο, τα βήματα, την ενεργή ενέργεια, τις προπονήσεις, τον καρδιακό ρυθμό και τον καρδιακό ρυθμό ηρεμίας για να υπολογίσει την Μπαταρία σας — πόσο τη φορτίζει ο ύπνος και τι την αδειάζει μέσα στη μέρα. Αυτά τα δεδομένα συλλέγονται ήδη αυτόματα από το Apple Watch σας. Το Vela δεν γράφει ποτέ στο HealthKit."]),
      ("Τι αποθηκεύει το Vela και πού", [
        "Μόνο στο Apple Watch σας: ένα αντίγραφο των δειγμάτων HRV σας των τελευταίων 15 ημερών και τον μέσο όρο κάθε ημέρας των τελευταίων 120, με τα οποία το Vela υπολογίζει το προσωπικό σας baseline και την τάση της HRV σας, καθώς και αυτό το baseline. Τίποτα από αυτά δεν συγχρονίζεται, και το αντίγραφο των δειγμάτων εξαιρείται από τα αντίγραφα ασφαλείας. Το ρολόι κρατά επίσης το σκορ και την Μπαταρία της ημέρας για τις επιπλοκές της πρόσοψης.",
        "Στο ιδιωτικό σας iCloud, ώστε να τα βλέπετε και στα άλλα ρολόγια σας: τα αποτελέσματα που υπολογίζει το Vela, δηλαδή το ιστορικό του σκορ άγχους σας (με την ώρα και την αξιοπιστία κάθε μέτρησης), τα επίπεδα της Μπαταρίας σας και τις εβδομαδιαίες αναλύσεις σας. Κανένα δεδομένο του HealthKit. Ο συγχρονισμός χρησιμοποιεί το CloudKit της Apple, στην ιδιωτική βάση δεδομένων του λογαριασμού σας.",
        "Το Vela δεν έχει διακομιστές: κανένα δεδομένο δεν περνά από συστήματα που ανήκουν ή λειτουργούν από το Vela. Μόνο εσείς έχετε πρόσβαση στα δεδομένα σας. Ούτε εμείς, ούτε τρίτοι."]),
      ("Πόσο καιρό διατηρούνται", [
        "Τα δείγματα HRV στο ρολόι διαγράφονται μετά από 15 ημέρες και οι ημερήσιοι μέσοι όροι μετά από 120. Το ιστορικό άγχους σας διαγράφεται αυτόματα όταν κλείσει έναν χρόνο. Τα επίπεδα της Μπαταρίας και οι εβδομαδιαίες αναλύσεις διατηρούνται μέχρι να τα διαγράψετε."]),
      ("Πώς να διαγράψετε τα δεδομένα σας", [
        "Από την εφαρμογή, στις Ρυθμίσεις → Διαγραφή δεδομένων μου: διαγράφει το ιστορικό άγχους και Μπαταρίας και τις εβδομαδιαίες αναλύσεις από αυτό το ρολόι, από το iCloud και από τα άλλα ρολόγια σας, μαζί με το αντίγραφο των δειγμάτων HRV σας και το baseline σας. Τα δεδομένα σας στην εφαρμογή Υγεία δεν αγγίζονται. Μετά, το Vela σταματά να υπολογίζει μέχρι να πατήσετε «Ξεκίνα ξανά».",
        "Από το iPhone, στις ρυθμίσεις του λογαριασμού σας iCloud, στην ενότητα αποθηκευτικού χώρου: το Vela εμφανίζεται ως «watchkitapp», και από εκεί μπορείτε να διαγράψετε ό,τι αποθηκεύει στο iCloud.",
        "Αν απεγκαταστήσετε το Vela, ό,τι αποθηκεύει στο ρολόι διαγράφεται μαζί με την εφαρμογή, αλλά ό,τι βρίσκεται στο iCloud παραμένει εκεί μέχρι να το διαγράψετε με έναν από αυτούς τους δύο τρόπους.",
        "Μπορείτε να ανακαλέσετε ανά πάσα στιγμή την πρόσβαση του Vela στα δεδομένα Υγείας σας, ή να την επιτρέψετε ξανά, από το iPhone: στην εφαρμογή Υγεία, αγγίξτε τη φωτογραφία του προφίλ σας επάνω και, στην ενότητα «Απόρρητο», αγγίξτε «Εφαρμογές» → Vela. Εκεί μπορείτε να την αλλάξετε για κάθε τύπο δεδομένων ή για όλους μαζί."]),
      ("Τρίτα μέρη", [
        "Το Vela δεν μοιράζεται κανένα δεδομένο με τρίτους. Δεν χρησιμοποιούμε υπηρεσίες ανάλυσης, διαφημιστικά SDK ή οποιαδήποτε εξωτερικά εργαλεία παρακολούθησης.",
        "Αν στο iPhone σας έχετε αποδεχτεί την κοινοποίηση δεδομένων ανάλυσης στους προγραμματιστές εφαρμογών, η Apple μπορεί να μας στέλνει ανώνυμες αναφορές σφαλμάτων και στατιστικά χρήσης. Τα διαχειρίζεται η Apple και δεν περιέχουν δεδομένα υγείας σας."]),
      ("Δεδομένα υγείας", [
        "Το Vela χρησιμοποιεί τα δεδομένα υγείας αποκλειστικά για τις λειτουργίες του: το επίπεδο άγχους σας, την τάση της HRV σας και την Μπαταρία σας. Δεν χρησιμοποιούνται ποτέ για διαφήμιση, ούτε πωλούνται ούτε κοινοποιούνται σε κανέναν. Το Vela είναι εφαρμογή ευεξίας, όχι ιατροτεχνολογικό προϊόν."]),
      ("Αγορές", [
        "Το Vela Pro είναι μια εφάπαξ αγορά εντός της εφαρμογής, την οποία διεκπεραιώνει η Apple μέσω του App Store. Το Vela δεν λαμβάνει ποτέ τα στοιχεία πληρωμής σας: η εφαρμογή ελέγχει μόνο στη συσκευή σας, μέσω του StoreKit της Apple, αν το Vela Pro είναι ξεκλείδωτο."]),
      ("Παιδιά", [
        "Το Vela δεν έχει σχεδιαστεί ειδικά για παιδιά. Αφού δεν συλλέγει δεδομένα από κανέναν, δεν συλλέγει ούτε από ανηλίκους."]),
      ("Αλλαγές σε αυτήν την πολιτική", [
        "Αν αυτή η πολιτική απορρήτου αλλάξει, θα δημοσιεύσουμε την ενημερωμένη έκδοση σε αυτή τη διεύθυνση URL, με την ημερομηνία της."]),
    ],
    "contact_h": "Επικοινωνία",
    "contact_pre": "Ερωτήσεις σχετικά με αυτήν την πολιτική απορρήτου; Γράψτε στο ", "contact_post": ".",
  },
  "a11y": {
    "title_tag": "Vela HRV — Προσβασιμότητα", "title": "Προσβασιμότητα",
    "updated": "Τελευταία ενημέρωση: Ιούλιος 2026",
    "highlight": "Το Vela είναι σχεδιασμένο ώστε να μπορεί να χρησιμοποιηθεί πλήρως χωρίς όραση: κάθε οθόνη λειτουργεί με το VoiceOver και καμία πληροφορία δεν μεταδίδεται ποτέ μόνο με χρώμα.",
    "approach_h": "Η προσέγγισή μας",
    "approach_p": "Το Vela μετρά το άγχος μέσω της μεταβλητότητας του καρδιακού ρυθμού στο Apple Watch. Η κατανόηση του σώματός σας δεν θα έπρεπε να εξαρτάται από το πώς βλέπετε, γι’ αυτό η προσβασιμότητα αντιμετωπίζεται ως βασική λειτουργία: η κατευθυντήρια αρχή είναι ότι ένας τυφλός χρήστης μπορεί να ελέγξει το επίπεδο άγχους του, να εξερευνήσει το ιστορικό του, να διαβάσει τις εβδομαδιαίες αναλύσεις του και να ρυθμίσει την εφαρμογή εντελώς μόνος του.",
    "supported_h": "Υποστήριξη στο Apple Watch",
    "items": [
      ("VoiceOver.", "Κάθε στοιχείο έχει ουσιαστική ετικέτα, τιμή και υπόδειξη. Τα γραφήματα παρουσιάζονται ως Audio Graphs: το ιστορικό άγχους μπορεί να εξερευνηθεί με ήχο μέσω του Digital Crown."),
      ("Μεγαλύτερο κείμενο.", "Η διεπαφή χρησιμοποιεί Dynamic Type παντού. Οι συμπαγείς ενδείξεις, όπως ο δακτύλιος σκορ, προσφέρουν το πρόγραμμα προβολής μεγάλου περιεχομένου."),
      ("Σκούρα διεπαφή.", "Η διεπαφή του Vela είναι σκούρα εκ σχεδιασμού σε κάθε οθόνη, χωρίς έντονες αναλαμπές."),
      ("Διαφοροποίηση χωρίς χρώμα.", "Τα επίπεδα άγχους ενισχύονται πάντα με έναν αριθμό και μια λέξη — ποτέ μόνο με χρώμα. Τα γραφήματα προσθέτουν γραμμές ζωνών όταν είναι ενεργή η επιλογή «Διαφοροποίηση χωρίς χρώμα»."),
      ("Επαρκής αντίθεση.", "Όλο το κείμενο πληροί τον λόγο αντίθεσης WCAG AA (4,5:1 ή καλύτερο) πάνω στο σκούρο φόντο."),
      ("Μείωση κίνησης.", "Οι κινήσεις απενεργοποιούνται ή αντικαθίστανται από στατικές εναλλακτικές όταν είναι ενεργή η «Μείωση κίνησης». Το Vela σέβεται επίσης τη Μείωση διαφάνειας και το Έντονο κείμενο."),
    ],
    "no_media": "Το Vela δεν περιέχει ήχο ή βίντεο, επομένως οι υπότιτλοι και οι ηχητικές περιγραφές δεν ισχύουν.",
    "verify_h": "Πώς το επαληθεύουμε",
    "verify_p": "Κάθε οθόνη περνά από τους αυτοματοποιημένους ελέγχους προσβασιμότητας της Apple — έλεγχος ετικετών, αντίθεσης, μεγέθους περιοχών αφής και κλιμάκωσης κειμένου — ως μέρος της σουίτας δοκιμών της εφαρμογής, μαζί με χειροκίνητο έλεγχο με το VoiceOver. Αυτοί οι έλεγχοι εκτελούνται ξανά σε κάθε αλλαγή της διεπαφής, ώστε η προσβασιμότητα να μην υποβαθμίζεται σιωπηλά μεταξύ των εκδόσεων.",
    "feedback_h": "Σχόλια",
    "feedback_pre": "Αν κάτι στο Vela είναι δύσκολο να χρησιμοποιηθεί με υποστηρικτική τεχνολογία, αυτό είναι σφάλμα. Παρακαλούμε γράψτε στο ",
    "feedback_post": " — οι αναφορές προσβασιμότητας έχουν προτεραιότητα για την επόμενη έκδοση.",
  },
  "landing": {
    "nav_cta": "Λήψη",
    "title_tag": "Vela — HRV για Apple Watch. Χωρίς συνδρομή. Ποτέ.",
    "meta_desc": "Το Vela μετρά τη μεταβλητότητα του καρδιακού σας ρυθμού (HRV/SDNN) στο Apple Watch και χτίζει το δικό σας προσωπικό baseline. Όλα επεξεργάζονται στο ρολόι. Συγχρονίζεται με το iCloud σας. Χωρίς συνδρομή, ποτέ.",
    "eyebrow1": "HRV για Apple Watch",
    "h1": "Η ηρεμία σας δεν είναι <em>ο μέσος όρος κανενός</em>.",
    "hero_p": "Το Vela μετρά τη μεταβλητότητα του καρδιακού σας ρυθμού (SDNN) απευθείας στο Apple Watch σας και χτίζει ένα baseline που είναι δικό σας — όχι ένα γενικό όριο πληθυσμού. Όλος ο υπολογισμός γίνεται στο ρολόι. Τίποτα δεν περνά ποτέ από τους διακομιστές μας, γιατί δεν έχουμε.",
    "badge_alt": "Λήψη από το App Store",
    "wave_kicker": "SDNN · ΖΩΝΤΑΝΑ", "wave_state": "ΣΕ ΗΡΕΜΙΑ",
    "wave_left": "θόρυβος πληθυσμού", "wave_right_html": "<b>το baseline σας</b> σταθεροποιείται",
    "story_eyebrow": "Σχετικά με το όνομα", "story_h2": "Γιατί «Vela»",
    "story_p": "«Vela» είναι επίσης η ισπανική λέξη για το πανί ενός σκάφους — από το λατινικό velum. Ένα ιστιοφόρο δεν παλεύει με τον άνεμο: τον διαβάζει και προσαρμόζει την πορεία του. Αυτή είναι η ιδέα πίσω από την εφαρμογή. Αντί να σας συγκρίνει με ένα εξωτερικό πρότυπο, το Vela διαβάζει το δικό σας προσωπικό baseline και σας βοηθά να κατανοήσετε τα δικά σας μοτίβα. Το άγχος δεν το πολεμάς — το διαβάζεις και προσαρμόζεσαι.",
    "baseline_eyebrow": "Γιατί ο μέσος όρος δεν λειτουργεί",
    "baseline_h2": "25&nbsp;ms HRV μπορεί να είναι υψηλά για εσάς και χαμηλά για κάποιον άλλον.",
    "baseline_p": "Το HRV διαφέρει τεράστια από άνθρωπο σε άνθρωπο. Ένα όριο πληθυσμού αντιμετωπίζει τους πάντες το ίδιο — και ακριβώς γι’ αυτό σχεδόν πάντα κάνει λάθος. Το Vela χτίζει το δικό σας baseline από το πραγματικό σας ιστορικό: αν έχετε ήδη δεδομένα HRV στο Apple Watch σας, μπορεί να ξεκινήσει από την πρώτη ημέρα· αν είστε νέος, χρειάζονται 7–14 ημέρες για να σταθεροποιηθεί.",
    "legend1": "Γενικό όριο πληθυσμού", "legend2": "Μεμονωμένα δείγματα", "legend3": "Το προσωπικό σας baseline",
    "principles_eyebrow": "Πώς λειτουργεί", "principles_h2": "Τέσσερις αποφάσεις, που πάρθηκαν για να μην τις αλλάξουμε.",
    "principles": [
      ("On-device", "Όλος ο υπολογισμός γίνεται στο Watch σας.", "Το HealthKit παρέχει τα δεδομένα, το ρολόι κάνει τα υπόλοιπα. Κανένα δεδομένο HRV δεν φεύγει ποτέ από τη συσκευή σας προς διακομιστή του Vela."),
      ("Το iCloud σας, όχι το δικό μας", "Ο συγχρονισμός χρησιμοποιεί τον δικό σας λογαριασμό iCloud", "μέσω CloudKit. Το Vela δεν φιλοξενεί τα δεδομένα σας πουθενά — δεν μπορεί, γιατί δεν έχει πού."),
      ("Χωρίς συνδρομή. Ποτέ.", "Χωρίς μηνιαίες ή ετήσιες χρεώσεις.", "Το Vela είναι δωρεάν σήμερα. Στο μέλλον θα υπάρξει μια πληρωμένη έκδοση Pro με εφάπαξ πληρωμή — ποτέ συνδρομή."),
      ("Προσβάσιμο από προεπιλογή", "VoiceOver, Dynamic Type, Reduce Motion", "και 12 γλώσσες: ισπανικά, καταλανικά, βασκικά, γαλικιανά, αγγλικά, γαλλικά, γερμανικά, ιταλικά, πορτογαλικά, τσέχικα, ελληνικά και ιαπωνικά."),
    ],
    "showcase_eyebrow": "Στον καρπό σας", "showcase_h2": "Ένα σκορ, μία κατάσταση, μία τάση.",
    "showcase_p": "Το χρώμα και η ετικέτα κειμένου πάνε πάντα μαζί — σχεδιασμένο και με γνώμονα την αχρωματοψία. Κάθε σκορ εξηγείται: ποιο εύρος θεωρείται «Φυσιολογικό», πότε γίνεται «Υψηλό» και γιατί.",
    "showcase_alt": "Τρεις οθόνες του Vela σε Apple Watch Ultra: τρέχον σκορ άγχους με κατάσταση Φυσιολογικό, εβδομαδιαία τάση με τον μέσο όρο της ημέρας και μια οθόνη που εξηγεί τα εύρη Φυσιολογικό και Υψηλό.",
    "tour_eyebrow": "Γρήγορη περιήγηση", "tour_h2": "Τρεις οθόνες, καθεμία με μία μόνο δουλειά.",
    "tour": [
      ("Τρέχον σκορ", "Ένας αριθμός, μία κατάσταση, υπολογισμένα εξ ολοκλήρου στο ρολόι — χωρίς αναμονή για κανέναν συγχρονισμό.", "Η κύρια οθόνη του Vela δείχνει σκορ άγχους 68, κατάσταση Φυσιολογικό, υπολογισμένο τη στιγμή εκείνη."),
      ("Τάση", "Κάθε μέτρηση της ημέρας, σε σύγκριση με τη δική σας διακεκομμένη γραμμή — όχι κανενός άλλου.", "Γράφημα τάσης με τον μέσο όρο άγχους της ημέρας και τις ωριαίες μετρήσεις, σε σύγκριση με το προσωπικό baseline."),
      ("Εξήγηση των εύρων", "Χωρίς κρυπτικούς αριθμούς: κάθε εύρος λέει τι σημαίνει και τι να περιμένετε.", "Οθόνη που εξηγεί τα εύρη άγχους: Φυσιολογικό μεταξύ 40 και 69, Υψηλό μεταξύ 70 και 100."),
    ],
    "onboarding_eyebrow": "Ξεκινώντας", "onboarding_h2": "Ζητάμε άδεια πριν μετρήσουμε οτιδήποτε.",
    "onboarding_p": "Το Vela ζητά πρόσβαση στο HRV σας ρητά, όχι στα ψιλά γράμματα. Και αν είστε νέος στη μέτρηση HRV, σας λέει πόσος χρόνος απομένει μέχρι να έχετε ένα αξιόπιστο baseline — χωρίς να προσποιείται ότι σας γνωρίζει από την πρώτη ημέρα.",
    "onboarding_alt": "Η ροή εισαγωγής του Vela στο Apple Watch: μια οθόνη υποδοχής, ένα ρητό αίτημα πρόσβασης στα δεδομένα μεταβλητότητας καρδιακού ρυθμού και μια οθόνη δημιουργίας baseline που δείχνει 7 ημέρες να απομένουν.",
    "closing_eyebrow": "Κατεβάστε το σήμερα", "closing_h2": "Χωρίς συνδρομή. <em>Ποτέ.</em>",
    "closing_p": "Το Vela διατίθεται δωρεάν στο App Store για Apple Watch.",
    "footer_support": "Υποστήριξη", "footer_privacy": "Απόρρητο", "footer_contact": "Επικοινωνία",
  },
}

L["ja"] = {
  "lang_label": "言語", "back": "← サポートに戻る", "back_home": "← Vela に戻る", "rights": "無断複写・転載を禁じます",
  "support_title": "Vela HRV — サポート",
  "about_h": "アプリについて",
  "about_p1": "Vela は心拍変動（HRV）を使って、Apple Watch から直接ストレスレベルを測定します。すべての処理はデバイス上で行われ、データが Apple Watch やプライベートな iCloud の外に出ることはありません。",
  "about_p2": "最初の数日間で、Vela はあなた個人のベースラインを構築します。こうして、それぞれの測定値が統計的な平均ではなく、あなたの身体にとって意味を持つようになります。",
  "faq_h": "よくある質問",
  "faq": [
    ("どの Apple Watch が必要ですか？", "Vela には watchOS 26 以降の Apple Watch が必要です。単体で動作するため、測定に iPhone が近くにある必要はありません。"),
    ("スコアが表示されるまで数日かかるのはなぜですか？", "意味のあるスコアを算出するには、Vela がまずあなた個人の HRV を学習する必要があります。最初の 7〜14 日間でベースラインを構築し、それ以降は各測定値が実際の状態を反映します。"),
    ("データはどこに保存されますか？", "Vela が読み取る健康データは、あなたの Apple Watch の中にとどまります。あなたのプライベートな iCloud に送られるのは Vela が計算した結果だけで、ほかの時計でも見られるようにするためです。Vela はサーバーを持っておらず、設定 → データを削除 からすべて削除できます。詳しくは<a href=\"/ja/privacy/\">プライバシーポリシー</a>をご覧ください。"),
    ("Vela はどの権限を必要としますか？", "Vela は HealthKit への読み取り専用アクセスを求めます。ストレススコアのために心拍変動を、バッテリーのために睡眠・歩数・アクティブエネルギー・ワークアウト・心拍数を読み取ります。いずれも Apple Watch がすでに自動的に収集しているデータです。ご希望の場合は、ストレスの通知を送るための許可も求めます。ヘルスケアへのアクセスは、iPhone のヘルスケアアプリでいつでも変更できます。プロフィール写真をタップし、「プライバシー」の「アプリ」→「Vela」を選びます。"),
  ],
  "contact_h": "お問い合わせとサポート",
  "contact_p": "ご質問、不具合の報告、フィードバックの共有などがあれば、直接ご連絡ください。",
  "privacy": {
    "title_tag": "Vela HRV — プライバシーポリシー", "title": "プライバシーポリシー",
    "updated": "最終更新：2026年12月",
    "highlight": "Vela はサーバーを持たず、個人データを一切収集しません。Vela が読み取る健康データは Apple Watch の中にとどまり、プライベートな iCloud に送られるのは Vela が算出した結果だけです。",
    "sections": [
      ("Vela が使用するデータ", [
        "Vela は Apple HealthKit のデータを読み取り専用で利用します。心拍変動（HRV）からあなた個人のストレススコアと HRV の傾向を、睡眠・歩数・アクティブエネルギー・ワークアウト・心拍数・安静時心拍数からバッテリー（睡眠でどれだけ充電され、日中に何で消費されたか）を算出します。これらのデータはすでに Apple Watch によって自動的に収集されています。Vela が HealthKit に書き込むことはありません。"]),
      ("Vela が保存するデータと保存場所", [
        "Apple Watch の中だけに保存するもの：直近15日間の HRV サンプルのコピーと、直近120日間の1日ごとの平均値（Vela はこれを使ってあなた個人のベースラインと HRV の傾向を算出します）、そしてそのベースライン。これらは同期されず、サンプルのコピーはバックアップの対象外です。また、文字盤のコンプリケーション用に、当日のスコアとバッテリーも Apple Watch に保存します。",
        "プライベートな iCloud に保存するもの（ほかの Apple Watch でも見られるようにするため）：Vela が算出した結果、つまりストレススコアの履歴（各測定の時刻と信頼度を含む）、バッテリーのレベル、週ごとの分析です。HealthKit のデータは含まれません。同期には Apple の CloudKit を使い、あなたのアカウントのプライベートデータベースに保存されます。",
        "Vela はサーバーを持ちません。Vela が所有・運用するシステムをデータが通過することは一切ありません。あなたのデータにアクセスできるのはあなただけです。私たちも第三者もアクセスできません。"]),
      ("保存期間", [
        "Apple Watch の HRV サンプルは15日後に、1日ごとの平均値は120日後に破棄されます。ストレスの履歴は1年経つと自動的に削除されます。バッテリーのレベルと週ごとの分析は、あなたが削除するまで保存されます。"]),
      ("データの削除方法", [
        "アプリの「設定」→「データを削除」から：この Apple Watch、iCloud、ほかの Apple Watch から、ストレスとバッテリーの履歴、週ごとの分析を削除し、HRV サンプルのコピーとベースラインも削除します。「ヘルスケア」App のデータには影響しません。削除後は、「最初からやり直す」をタップするまで Vela は算出を停止します。",
        "iPhone から：iCloud アカウントの設定のストレージの項目に、Vela は「watchkitapp」として表示されます。そこから iCloud に保存されたデータを削除できます。",
        "Vela をアンインストールすると、Apple Watch に保存されたデータはアプリと一緒に削除されますが、iCloud のデータは上記のいずれかの方法で削除するまで残ります。",
        "Vela による「ヘルスケア」データへのアクセスは、iPhone からいつでも取り消したり、もう一度許可したりできます。ヘルスケアアプリで上部のプロフィール写真をタップし、「プライバシー」の「アプリ」→「Vela」を選びます。データの種類ごとに、またはすべてまとめて変更できます。"]),
      ("第三者", [
        "Vela はいかなるデータも第三者と共有しません。分析サービス、広告 SDK、外部のトラッキングツールは一切使用していません。",
        "iPhone で App デベロッパとの解析データの共有に同意している場合、Apple から匿名のクラッシュレポートと利用統計が届くことがあります。これらは Apple が管理しており、あなたの健康データは含まれません。"]),
      ("健康データ", [
        "Vela が健康データを使うのは、ストレスレベル、HRV の傾向、バッテリーという機能を提供するためだけです。健康データが広告に使われたり、販売されたり、誰かと共有されたりすることはありません。Vela はウェルネスアプリであり、医療機器ではありません。"]),
      ("購入", [
        "Vela Pro は買い切りのアプリ内課金で、App Store を通じて Apple が処理します。Vela があなたの支払い情報を受け取ることはありません。アプリはデバイス上で Apple の StoreKit を通じて、Vela Pro が解除されているかどうかを確認するだけです。"]),
      ("子ども", [
        "Vela は子ども向けに特別に設計されたアプリではありません。誰のデータも収集しないため、未成年者のデータも収集しません。"]),
      ("本ポリシーの変更", [
        "このプライバシーポリシーを変更する場合は、更新版を日付とともにこの URL で公開します。"]),
    ],
    "contact_h": "お問い合わせ",
    "contact_pre": "本プライバシーポリシーについてのご質問は ", "contact_post": " までご連絡ください。",
  },
  "a11y": {
    "title_tag": "Vela HRV — アクセシビリティ", "title": "アクセシビリティ",
    "updated": "最終更新：2026年7月",
    "highlight": "Vela は画面を見なくても完全に使えるように設計されています。すべての画面が VoiceOver に対応し、色だけで情報を伝えることは一切ありません。",
    "approach_h": "私たちの考え方",
    "approach_p": "Vela は Apple Watch 上で心拍変動を通じてストレスを測定します。自分の身体を理解できるかどうかが、見え方によって左右されるべきではありません。だからこそアクセシビリティを中核機能として扱っています。指針となるのは、目の見えない利用者がストレスレベルを確認し、履歴を調べ、週ごとの分析を読み、アプリを完全に自力で設定できることです。",
    "supported_h": "Apple Watch での対応",
    "items": [
      ("VoiceOver。", "すべての要素に意味のあるラベル、値、ヒントが付いています。グラフは Audio Graph として提供され、Digital Crown を使って音でストレス履歴を探索できます。"),
      ("大きな文字。", "インターフェースは全体で Dynamic Type に対応しています。スコアリングのようなコンパクトな表示では、拡大コンテンツビューアを利用できます。"),
      ("ダークなインターフェース。", "Vela のインターフェースはすべての画面で意図的にダークに設計されており、まぶしい点滅はありません。"),
      ("色以外での区別。", "ストレスレベルは常に数値と語で補強され、色だけで示されることはありません。「色を使わずに区別」をオンにすると、グラフにゾーンの線が追加されます。"),
      ("十分なコントラスト。", "すべてのテキストが、ダークな背景に対して WCAG AA のコントラスト比（4.5:1 以上）を満たしています。"),
      ("視差効果を減らす。", "「視差効果を減らす」がオンのとき、アニメーションは無効化されるか、静的な代替に置き換えられます。Vela は「透明度を下げる」と「文字を太くする」にも対応します。"),
    ],
    "no_media": "Vela には音声や動画が含まれないため、字幕や音声解説は該当しません。",
    "verify_h": "検証方法",
    "verify_p": "すべての画面は、アプリのテストスイートの一部として Apple の自動アクセシビリティ監査（ラベル、コントラスト、タップ領域のサイズ、テキストの拡大縮小のチェック）を通過し、あわせて VoiceOver による手動レビューも行っています。これらのチェックはインターフェースが変わるたびに再実行され、バージョン間でアクセシビリティが静かに後退しないようにしています。",
    "feedback_h": "フィードバック",
    "feedback_pre": "Vela の中に支援技術で使いにくい箇所があれば、それはバグです。",
    "feedback_post": " までご連絡ください。アクセシビリティに関する報告は次のリリースで優先的に対応します。",
  },
  "landing": {
    "nav_cta": "ダウンロード",
    "title_tag": "Vela — Apple Watch 用 HRV。サブスクなし。ずっと。",
    "meta_desc": "Vela は Apple Watch で心拍変動（HRV/SDNN）を測定し、あなた自身の個人ベースラインを構築します。すべては時計上で処理されます。iCloud と同期します。サブスクリプションは、ずっとありません。",
    "eyebrow1": "Apple Watch 用 HRV",
    "h1": "あなたの穏やかさは、<em>誰かの平均</em>ではない。",
    "hero_p": "Vela は Apple Watch 上で直接あなたの心拍変動（SDNN）を測定し、一般的な集団のしきい値ではなく、あなただけのベースラインを構築します。すべての計算は時計上で行われます。私たちのサーバーを経由するものは何もありません。サーバーがないからです。",
    "badge_alt": "App Store でダウンロード",
    "wave_kicker": "SDNN · ライブ", "wave_state": "安静時",
    "wave_left": "集団のノイズ", "wave_right_html": "<b>あなたのベースライン</b>が定まる",
    "story_eyebrow": "名前について", "story_h2": "なぜ「Vela」なのか",
    "story_p": "「Vela」はスペイン語で船の帆のことでもあり、ラテン語の velum に由来します。ヨットは風と戦いません。風を読み、針路を調整します。それがこのアプリの考え方です。外部の基準と比べるのではなく、Vela はあなた自身の個人ベースラインを読み取り、あなた自身のパターンを理解する手助けをします。ストレスは戦うものではなく、読み取って合わせていくものです。",
    "baseline_eyebrow": "なぜ平均では不十分なのか",
    "baseline_h2": "同じ 25&nbsp;ms の HRV でも、ある人には高く、別の人には低いことがあります。",
    "baseline_p": "HRV は人によって大きく異なります。集団のしきい値は誰もを同じように扱うため、ほとんどの場合それが外れる原因になります。Vela はあなたの実際の履歴からあなた自身のベースラインを構築します。Apple Watch にすでに HRV データがあれば初日から始められ、初めての場合は定まるまで 7〜14 日かかります。",
    "legend1": "一般的な集団のしきい値", "legend2": "個々のサンプル", "legend3": "あなたの個人ベースライン",
    "principles_eyebrow": "しくみ", "principles_h2": "考えを変えないために下した、4つの決定。",
    "principles": [
      ("On-device", "すべての計算は Watch 上で行われます。", "HealthKit がデータを提供し、残りは時計が処理します。HRV データが Vela のサーバーへ向けてデバイスの外に出ることはありません。"),
      ("私たちのではなく、あなたの iCloud", "同期にはあなた自身の iCloud アカウントを使います。", "CloudKit 経由です。Vela はあなたのデータをどこにも保管しません。保管する場所がないため、できないのです。"),
      ("サブスクなし。ずっと。", "月額も年額もありません。", "Vela は今は無料です。将来的には買い切りの Pro 版が登場します。サブスクリプションにはしません。"),
      ("はじめからアクセシブル", "VoiceOver、Dynamic Type、視差効果を減らす。", "対応言語は12：スペイン語、カタルーニャ語、バスク語、ガリシア語、英語、フランス語、ドイツ語、イタリア語、ポルトガル語、チェコ語、ギリシャ語、日本語。"),
    ],
    "showcase_eyebrow": "手首の上で", "showcase_h2": "1つのスコア、1つの状態、1つのトレンド。",
    "showcase_p": "色とテキストのラベルは常にセットで表示されます。色覚特性にも配慮した設計です。どのスコアにも説明があります。どの範囲が「正常」なのか、いつ「高い」になるのか、そしてその理由まで。",
    "showcase_alt": "Apple Watch Ultra に表示された Vela の3画面：正常ステータスの現在のストレススコア、その日の平均を示す週間トレンド、正常と高いの範囲を説明する画面。",
    "tour_eyebrow": "クイックツアー", "tour_h2": "3つの画面、それぞれに役割は1つ。",
    "tour": [
      ("現在のスコア", "1つの数字、1つの状態。すべて時計上で計算され、同期を待つ必要はありません。", "ストレススコア68、正常ステータスを表示する Vela のメイン画面。その場で計算されたもの。"),
      ("トレンド", "その日のすべての測定値を、他の誰でもない、あなた自身の破線と比較します。", "その日の平均ストレスと1時間ごとの測定値を、個人ベースラインと比較したトレンドチャート。"),
      ("範囲の説明", "分かりにくい数字はなし。どの範囲にも、意味と何を予期すべきかが書かれています。", "ストレスの範囲を説明する画面：正常は40〜69、高いは70〜100。"),
    ],
    "onboarding_eyebrow": "使い始める", "onboarding_h2": "何かを測定する前に、許可を求めます。",
    "onboarding_p": "Vela は細かい文字の中ではなく、はっきりと HRV へのアクセスを求めます。そして HRV の測定が初めてなら、信頼できるベースラインができるまでの日数を伝えます。初日からあなたを知っているふりはしません。",
    "onboarding_alt": "Apple Watch での Vela のオンボーディングの流れ：ようこそ画面、心拍変動データへのアクセスを求める明示的なリクエスト、残り7日と表示されたベースライン構築中の画面。",
    "closing_eyebrow": "今すぐダウンロード", "closing_h2": "サブスクなし。<em>ずっと。</em>",
    "closing_p": "Vela は Apple Watch 向けに App Store で無料で入手できます。",
    "footer_support": "サポート", "footer_privacy": "プライバシー", "footer_contact": "お問い合わせ",
  },
}

# ---------------------------------------------------------------- changelog
# Public changelog. Version history is derived from the app repo's version tags
# (1.0.0 … 1.3.1). A build in App Store review carries a "review" status and a build
# in public beta a "beta" status (see the Vela 2.0 block below); both show as
# not-yet-available for transparency.

_FOOTER_CHANGELOG = {
  "es": "Novedades", "en": "Changelog", "ca": "Novetats", "eu": "Berritasunak",
  "gl": "Novidades", "fr": "Nouveautés", "de": "Neuigkeiten", "it": "Novità",
  "pt": "Novidades", "cs": "Novinky", "el": "Νέα", "ja": "変更履歴",
}

CHANGELOG = {}

CHANGELOG["en"] = {
  "title_tag": "Vela HRV — Changelog", "title": "Changelog",
  "intro": "Every version of Vela, and what changed.",
  "status_review": "In review · App Store",
  "unreleased_note": "This build is with Apple for review and can't be downloaded yet.",
  "entries": [
    {"version": "1.3.1", "date": "15 September 2026", "status": "released", "changes": [
      "Fixed a bug where updating from an older version could temporarily leave the app without your data until it finished resyncing."]},
    {"version": "1.3.0", "date": "14 September 2026", "status": "released", "changes": [
      "New ring-style complication showing your stress score on your watch face.",
      "Three new languages — Czech, Greek and Japanese. Vela now speaks 12.",
      "Fixed repeated notifications when Vela catches up on older readings.",
      "Notifications can be turned off inside the app even when the system permission is on.",
      "The month view in History now refreshes when you reopen the app."]},
    {"version": "1.2.3", "date": "6 September 2026", "status": "released", "changes": [
      "Turn notifications on or off inside the app when the system permission is already granted."]},
    {"version": "1.2.2", "date": "23 August 2026", "status": "released", "changes": [
      "Dates now follow your language.",
      "Vela falls back to English on devices set to an unsupported language."]},
    {"version": "1.2.1", "date": "8 August 2026", "status": "released", "changes": [
      "Removed a weekly-analysis notification that fired right after opening the app.",
      "The baseline-building ring now appears on fresh installs."]},
    {"version": "1.2.0", "date": "8 July 2026", "status": "released", "changes": [
      "Seven more languages: Catalan, Basque, Galician, French, German, Italian and Portuguese.",
      "Full VoiceOver support across every screen.",
      "Dynamic Type, Reduce Transparency, Differentiate Without Color and the Large Content Viewer.",
      "Higher text contrast to meet WCAG AA."]},
    {"version": "1.1.1", "date": "16 June 2026", "status": "released", "changes": [
      "Fixed the weekly-insight notification not always being delivered."]},
    {"version": "1.1.0", "date": "26 May 2026", "status": "released", "changes": [
      "Weekly Insights: Vela spots patterns in your stress and explains them in plain words.",
      "Redesigned History with day, week and month drill-down.",
      "New HRV complication with a bar chart for your watch face.",
      "Overnight readings are recovered, so your history has fewer gaps."]},
    {"version": "1.0.0", "date": "26 April 2026", "status": "released", "changes": [
      "First release. On-device stress score from HRV on Apple Watch, your own baseline, trends and clear range explanations — no account, no servers, no subscription."]},
  ],
}

CHANGELOG["es"] = {
  "title_tag": "Vela HRV — Registro de cambios", "title": "Registro de cambios",
  "intro": "Todas las versiones de Vela y qué cambió en cada una.",
  "status_review": "En revisión · App Store",
  "unreleased_note": "Esta versión está en revisión por Apple y todavía no se puede descargar.",
  "entries": [
    {"version": "1.3.1", "date": "15 de septiembre de 2026", "status": "released", "changes": [
      "Corregido un fallo por el que actualizar desde una versión anterior podía dejar la app sin tus datos temporalmente hasta que terminaba de sincronizar."]},
    {"version": "1.3.0", "date": "14 de septiembre de 2026", "status": "released", "changes": [
      "Nueva complicación circular con tu puntuación de estrés en la esfera del reloj.",
      "Tres idiomas nuevos: checo, griego y japonés. Vela ya está en 12 idiomas.",
      "Corregidas las notificaciones repetidas cuando Vela recupera lecturas antiguas.",
      "Las notificaciones se pueden desactivar dentro de la app aunque el permiso del sistema esté activado.",
      "La vista de mes en el historial ahora se actualiza al volver a abrir la app."]},
    {"version": "1.2.3", "date": "6 de septiembre de 2026", "status": "released", "changes": [
      "Activa o desactiva las notificaciones dentro de la app cuando el permiso del sistema ya está concedido."]},
    {"version": "1.2.2", "date": "23 de agosto de 2026", "status": "released", "changes": [
      "Las fechas ahora siguen tu idioma.",
      "Vela usa el inglés en dispositivos con un idioma no compatible."]},
    {"version": "1.2.1", "date": "8 de agosto de 2026", "status": "released", "changes": [
      "Eliminada una notificación de análisis semanal que aparecía justo al abrir la app.",
      "El anillo de construcción de la línea base vuelve a aparecer en instalaciones nuevas."]},
    {"version": "1.2.0", "date": "8 de julio de 2026", "status": "released", "changes": [
      "Siete idiomas más: catalán, euskera, gallego, francés, alemán, italiano y portugués.",
      "Compatibilidad completa con VoiceOver en todas las pantallas.",
      "Dynamic Type, Reducir transparencia, Diferenciar sin color y el visor de contenido ampliado.",
      "Mayor contraste de texto para cumplir WCAG AA."]},
    {"version": "1.1.1", "date": "16 de junio de 2026", "status": "released", "changes": [
      "Corregido el envío poco fiable de la notificación de análisis semanal."]},
    {"version": "1.1.0", "date": "26 de mayo de 2026", "status": "released", "changes": [
      "Análisis semanales: Vela detecta patrones en tu estrés y te los explica con palabras claras.",
      "Historial rediseñado con navegación por día, semana y mes.",
      "Nueva complicación de HRV con gráfico de barras para la esfera del reloj.",
      "Se recuperan las lecturas nocturnas, así el historial tiene menos huecos."]},
    {"version": "1.0.0", "date": "26 de abril de 2026", "status": "released", "changes": [
      "Primera versión. Score de estrés a partir del HRV en el Apple Watch, tu propia línea base, tendencias y explicación clara de los rangos — sin cuenta, sin servidores, sin suscripción."]},
  ],
}

CHANGELOG["ca"] = {
  "title_tag": "Vela HRV — Registre de canvis", "title": "Registre de canvis",
  "intro": "Totes les versions de Vela i què va canviar a cadascuna.",
  "status_review": "En revisió · App Store",
  "unreleased_note": "Aquesta versió està en revisió per Apple i encara no es pot descarregar.",
  "entries": [
    {"version": "1.3.1", "date": "15 de setembre de 2026", "status": "released", "changes": [
      "Corregit un error pel qual actualitzar des d'una versió anterior podia deixar l'app sense les teves dades temporalment fins que acabava de sincronitzar-se."]},
    {"version": "1.3.0", "date": "14 de setembre de 2026", "status": "released", "changes": [
      "Nova complicació circular amb la teva puntuació d'estrès a l'esfera del rellotge.",
      "Tres idiomes nous: txec, grec i japonès. Vela ja està en 12 idiomes.",
      "Corregides les notificacions repetides quan Vela recupera lectures antigues.",
      "Les notificacions es poden desactivar dins de l'app encara que el permís del sistema estigui activat.",
      "La vista de mes a l'historial ara s'actualitza en tornar a obrir l'app."]},
    {"version": "1.2.3", "date": "6 de setembre de 2026", "status": "released", "changes": [
      "Activa o desactiva les notificacions dins de l'app quan el permís del sistema ja està concedit."]},
    {"version": "1.2.2", "date": "23 d'agost de 2026", "status": "released", "changes": [
      "Les dates ara segueixen el teu idioma.",
      "Vela fa servir l'anglès en dispositius amb un idioma no compatible."]},
    {"version": "1.2.1", "date": "8 d'agost de 2026", "status": "released", "changes": [
      "Eliminada una notificació d'anàlisi setmanal que apareixia just en obrir l'app.",
      "L'anell de construcció de la línia base torna a aparèixer en instal·lacions noves."]},
    {"version": "1.2.0", "date": "8 de juliol de 2026", "status": "released", "changes": [
      "Set idiomes més: català, èuscar, gallec, francès, alemany, italià i portuguès.",
      "Compatibilitat completa amb VoiceOver a totes les pantalles.",
      "Dynamic Type, Reduir la transparència, Diferenciar sense color i el visor de contingut ampliat.",
      "Més contrast de text per complir WCAG AA."]},
    {"version": "1.1.1", "date": "16 de juny de 2026", "status": "released", "changes": [
      "Corregit l'enviament poc fiable de la notificació d'anàlisi setmanal."]},
    {"version": "1.1.0", "date": "26 de maig de 2026", "status": "released", "changes": [
      "Anàlisis setmanals: Vela detecta patrons en el teu estrès i te'ls explica amb paraules clares.",
      "Historial redissenyat amb navegació per dia, setmana i mes.",
      "Nova complicació d'HRV amb gràfic de barres per a l'esfera del rellotge.",
      "Es recuperen les lectures nocturnes, així l'historial té menys buits."]},
    {"version": "1.0.0", "date": "26 d'abril de 2026", "status": "released", "changes": [
      "Primera versió. Score d'estrès a partir de l'HRV a l'Apple Watch, la teva pròpia línia base, tendències i explicació clara dels rangs — sense compte, sense servidors, sense subscripció."]},
  ],
}

CHANGELOG["eu"] = {
  "title_tag": "Vela HRV — Aldaketen erregistroa", "title": "Aldaketen erregistroa",
  "intro": "Velaren bertsio guztiak eta bakoitzean zer aldatu zen.",
  "status_review": "Berrikuspenean · App Store",
  "unreleased_note": "Bertsio hau Apple-k berrikusten ari da eta oraindik ezin da deskargatu.",
  "entries": [
    {"version": "1.3.1", "date": "2026ko irailaren 15a", "status": "released", "changes": [
      "Konpondu da akats bat: bertsio zaharrago batetik eguneratzean, aplikazioa aldi baterako datu gabe gera zitekeen berriro sinkronizatu arte."]},
    {"version": "1.3.0", "date": "2026ko irailaren 14a", "status": "released", "changes": [
      "Erlojuaren aurpegian zure estres-puntuazioa erakusten duen konplikazio biribil berria.",
      "Hiru hizkuntza berri: txekiera, greziera eta japoniera. Vela 12 hizkuntzatan dago orain.",
      "Konpondu dira jakinarazpen errepikatuak Velak irakurketa zaharrak berreskuratzean.",
      "Jakinarazpenak aplikaziotik desaktiba daitezke sistemaren baimena aktibatuta egon arren.",
      "Historialeko hilabete-ikuspegia orain eguneratu egiten da aplikazioa berriz irekitzean."]},
    {"version": "1.2.3", "date": "2026ko irailaren 6a", "status": "released", "changes": [
      "Aktibatu edo desaktibatu jakinarazpenak aplikaziotik sistemaren baimena jada emanda dagoenean."]},
    {"version": "1.2.2", "date": "2026ko abuztuaren 23a", "status": "released", "changes": [
      "Datek orain zure hizkuntza jarraitzen dute.",
      "Velak ingelesa erabiltzen du bateragarria ez den hizkuntza duten gailuetan."]},
    {"version": "1.2.1", "date": "2026ko abuztuaren 8a", "status": "released", "changes": [
      "Kendu da aplikazioa irekitzean berehala agertzen zen asteko analisiaren jakinarazpen bat.",
      "Oinarri-lerroa eraikitzeko eraztuna berriz agertzen da instalazio berrietan."]},
    {"version": "1.2.0", "date": "2026ko uztailaren 8a", "status": "released", "changes": [
      "Beste zazpi hizkuntza: katalana, euskara, galiziera, frantsesa, alemana, italiera eta portugesa.",
      "VoiceOver-en euskarri osoa pantaila guztietan.",
      "Dynamic Type, Gardentasuna murriztu, Bereizi kolorerik gabe eta eduki handituaren ikustailea.",
      "Testu-kontraste handiagoa WCAG AA betetzeko."]},
    {"version": "1.1.1", "date": "2026ko ekainaren 16a", "status": "released", "changes": [
      "Konpondu da asteko analisiaren jakinarazpena beti bidaltzen ez zena."]},
    {"version": "1.1.0", "date": "2026ko maiatzaren 26a", "status": "released", "changes": [
      "Asteko analisiak: Velak zure estresaren patroiak antzematen ditu eta hitz argiekin azaltzen dizkizu.",
      "Historial birdiseinatua egun, aste eta hilabeteko nabigazioarekin.",
      "HRV konplikazio berria barra-grafikoarekin erlojuaren esferarako.",
      "Gaueko irakurketak berreskuratzen dira, beraz historialak hutsune gutxiago ditu."]},
    {"version": "1.0.0", "date": "2026ko apirilaren 26a", "status": "released", "changes": [
      "Lehen bertsioa. Estres-puntuazioa HRVtik Apple Watch-en, zure oinarri-lerroa, joerak eta tarteen azalpen argia — konturik gabe, zerbitzaririk gabe, harpidetzarik gabe."]},
  ],
}

CHANGELOG["gl"] = {
  "title_tag": "Vela HRV — Rexistro de cambios", "title": "Rexistro de cambios",
  "intro": "Todas as versións de Vela e que cambiou en cada unha.",
  "status_review": "En revisión · App Store",
  "unreleased_note": "Esta versión está en revisión por Apple e aínda non se pode descargar.",
  "entries": [
    {"version": "1.3.1", "date": "15 de setembro de 2026", "status": "released", "changes": [
      "Corrixido un erro polo que actualizar desde unha versión anterior podía deixar a app sen os teus datos temporalmente ata que remataba de sincronizar."]},
    {"version": "1.3.0", "date": "14 de setembro de 2026", "status": "released", "changes": [
      "Nova complicación circular coa túa puntuación de estrés na esfera do reloxo.",
      "Tres idiomas novos: checo, grego e xaponés. Vela xa está en 12 idiomas.",
      "Corrixidas as notificacións repetidas cando Vela recupera lecturas antigas.",
      "As notificacións pódense desactivar dentro da app aínda que o permiso do sistema estea activado.",
      "A vista de mes no historial agora actualízase ao volver abrir a app."]},
    {"version": "1.2.3", "date": "6 de setembro de 2026", "status": "released", "changes": [
      "Activa ou desactiva as notificacións dentro da app cando o permiso do sistema xa está concedido."]},
    {"version": "1.2.2", "date": "23 de agosto de 2026", "status": "released", "changes": [
      "As datas agora seguen o teu idioma.",
      "Vela usa o inglés en dispositivos cun idioma non compatible."]},
    {"version": "1.2.1", "date": "8 de agosto de 2026", "status": "released", "changes": [
      "Eliminada unha notificación de análise semanal que aparecía xusto ao abrir a app.",
      "O anel de construción da liña base volve aparecer en instalacións novas."]},
    {"version": "1.2.0", "date": "8 de xullo de 2026", "status": "released", "changes": [
      "Sete idiomas máis: catalán, éuscaro, galego, francés, alemán, italiano e portugués.",
      "Compatibilidade completa con VoiceOver en todas as pantallas.",
      "Dynamic Type, Reducir a transparencia, Diferenciar sen cor e o visor de contido ampliado.",
      "Maior contraste de texto para cumprir WCAG AA."]},
    {"version": "1.1.1", "date": "16 de xuño de 2026", "status": "released", "changes": [
      "Corrixido o envío pouco fiable da notificación de análise semanal."]},
    {"version": "1.1.0", "date": "26 de maio de 2026", "status": "released", "changes": [
      "Análises semanais: Vela detecta patróns no teu estrés e explícachos con palabras claras.",
      "Historial redeseñado con navegación por día, semana e mes.",
      "Nova complicación de HRV con gráfico de barras para a esfera do reloxo.",
      "Recupéranse as lecturas nocturnas, así o historial ten menos ocos."]},
    {"version": "1.0.0", "date": "26 de abril de 2026", "status": "released", "changes": [
      "Primeira versión. Puntuación de estrés a partir do HRV no Apple Watch, a túa propia liña base, tendencias e explicación clara dos rangos — sen conta, sen servidores, sen subscrición."]},
  ],
}

CHANGELOG["fr"] = {
  "title_tag": "Vela HRV — Journal des modifications", "title": "Journal des modifications",
  "intro": "Toutes les versions de Vela et ce qui a changé dans chacune.",
  "status_review": "En cours d'examen · App Store",
  "unreleased_note": "Cette version est en cours d'examen par Apple et ne peut pas encore être téléchargée.",
  "entries": [
    {"version": "1.3.1", "date": "15 septembre 2026", "status": "released", "changes": [
      "Correction d'un bug où la mise à jour depuis une version antérieure pouvait temporairement priver l'app de vos données jusqu'à la fin de la resynchronisation."]},
    {"version": "1.3.0", "date": "14 septembre 2026", "status": "released", "changes": [
      "Nouvelle complication circulaire affichant votre score de stress sur le cadran de la montre.",
      "Trois nouvelles langues : tchèque, grec et japonais. Vela parle désormais 12 langues.",
      "Correction des notifications répétées quand Vela rattrape d'anciennes mesures.",
      "Les notifications peuvent être désactivées dans l'app même si l'autorisation système est active.",
      "La vue par mois de l'historique se rafraîchit désormais à la réouverture de l'app."]},
    {"version": "1.2.3", "date": "6 septembre 2026", "status": "released", "changes": [
      "Activez ou désactivez les notifications dans l'app quand l'autorisation système est déjà accordée."]},
    {"version": "1.2.2", "date": "23 août 2026", "status": "released", "changes": [
      "Les dates suivent désormais votre langue.",
      "Vela bascule en anglais sur les appareils réglés sur une langue non prise en charge."]},
    {"version": "1.2.1", "date": "8 août 2026", "status": "released", "changes": [
      "Suppression d'une notification d'analyse hebdomadaire qui apparaissait juste après l'ouverture de l'app.",
      "L'anneau de construction de la référence réapparaît sur les nouvelles installations."]},
    {"version": "1.2.0", "date": "8 juillet 2026", "status": "released", "changes": [
      "Sept langues de plus : catalan, basque, galicien, français, allemand, italien et portugais.",
      "Prise en charge complète de VoiceOver sur tous les écrans.",
      "Dynamic Type, Réduire la transparence, Différencier sans couleur et le visualiseur de contenu agrandi.",
      "Contraste du texte renforcé pour respecter WCAG AA."]},
    {"version": "1.1.1", "date": "16 juin 2026", "status": "released", "changes": [
      "Correction de la notification d'analyse hebdomadaire qui n'était pas toujours envoyée."]},
    {"version": "1.1.0", "date": "26 mai 2026", "status": "released", "changes": [
      "Analyses hebdomadaires : Vela repère des tendances dans votre stress et les explique simplement.",
      "Historique repensé avec navigation par jour, semaine et mois.",
      "Nouvelle complication VFC avec un graphique à barres pour votre cadran.",
      "Les mesures nocturnes sont récupérées, l'historique a donc moins de trous."]},
    {"version": "1.0.0", "date": "26 avril 2026", "status": "released", "changes": [
      "Première version. Score de stress à partir de la VFC sur Apple Watch, votre propre référence, tendances et explication claire des plages — sans compte, sans serveurs, sans abonnement."]},
  ],
}

CHANGELOG["de"] = {
  "title_tag": "Vela HRV — Änderungsprotokoll", "title": "Änderungsprotokoll",
  "intro": "Alle Versionen von Vela und was sich jeweils geändert hat.",
  "status_review": "In Prüfung · App Store",
  "unreleased_note": "Diese Version wird gerade von Apple geprüft und kann noch nicht geladen werden.",
  "entries": [
    {"version": "1.3.1", "date": "15. September 2026", "status": "released", "changes": [
      "Ein Fehler behoben, durch den ein Update von einer älteren Version die App vorübergehend ohne deine Daten zeigen konnte, bis die Synchronisierung abgeschlossen war."]},
    {"version": "1.3.0", "date": "14. September 2026", "status": "released", "changes": [
      "Neue runde Komplikation mit deinem Stresswert auf dem Zifferblatt.",
      "Drei neue Sprachen: Tschechisch, Griechisch und Japanisch. Vela spricht jetzt 12 Sprachen.",
      "Wiederholte Benachrichtigungen behoben, wenn Vela ältere Messwerte nachholt.",
      "Benachrichtigungen lassen sich in der App abschalten, auch wenn die Systemberechtigung aktiv ist.",
      "Die Monatsansicht im Verlauf aktualisiert sich jetzt beim erneuten Öffnen der App."]},
    {"version": "1.2.3", "date": "6. September 2026", "status": "released", "changes": [
      "Benachrichtigungen in der App ein- oder ausschalten, wenn die Systemberechtigung bereits erteilt ist."]},
    {"version": "1.2.2", "date": "23. August 2026", "status": "released", "changes": [
      "Datumsangaben folgen jetzt deiner Sprache.",
      "Vela wechselt zu Englisch auf Geräten mit nicht unterstützter Sprache."]},
    {"version": "1.2.1", "date": "8. August 2026", "status": "released", "changes": [
      "Eine Benachrichtigung zur Wochenanalyse entfernt, die direkt nach dem Öffnen der App erschien.",
      "Der Ring zum Aufbau der Baseline erscheint wieder bei Neuinstallationen."]},
    {"version": "1.2.0", "date": "8. Juli 2026", "status": "released", "changes": [
      "Sieben weitere Sprachen: Katalanisch, Baskisch, Galicisch, Französisch, Deutsch, Italienisch und Portugiesisch.",
      "Vollständige VoiceOver-Unterstützung auf jedem Bildschirm.",
      "Dynamic Type, Transparenz reduzieren, Ohne Farben differenzieren und die vergrößerte Inhaltsanzeige.",
      "Höherer Textkontrast zur Erfüllung von WCAG AA."]},
    {"version": "1.1.1", "date": "16. Juni 2026", "status": "released", "changes": [
      "Behoben, dass die Benachrichtigung zur Wochenanalyse nicht immer zugestellt wurde."]},
    {"version": "1.1.0", "date": "26. Mai 2026", "status": "released", "changes": [
      "Wochenanalysen: Vela erkennt Muster in deinem Stress und erklärt sie in klaren Worten.",
      "Neu gestalteter Verlauf mit Aufschlüsselung nach Tag, Woche und Monat.",
      "Neue HRV-Komplikation mit Balkendiagramm für dein Zifferblatt.",
      "Nächtliche Messwerte werden nachgetragen, dein Verlauf hat weniger Lücken."]},
    {"version": "1.0.0", "date": "26. April 2026", "status": "released", "changes": [
      "Erste Version. Stress-Score aus der HRV auf der Apple Watch, deine eigene Baseline, Trends und klare Erklärung der Bereiche — kein Account, keine Server, kein Abo."]},
  ],
}

CHANGELOG["it"] = {
  "title_tag": "Vela HRV — Registro delle modifiche", "title": "Registro delle modifiche",
  "intro": "Tutte le versioni di Vela e cosa è cambiato in ognuna.",
  "status_review": "In revisione · App Store",
  "unreleased_note": "Questa versione è in revisione da parte di Apple e non è ancora scaricabile.",
  "entries": [
    {"version": "1.3.1", "date": "15 settembre 2026", "status": "released", "changes": [
      "Corretto un bug per cui l'aggiornamento da una versione precedente poteva lasciare temporaneamente l'app senza i tuoi dati fino al termine della risincronizzazione."]},
    {"version": "1.3.0", "date": "14 settembre 2026", "status": "released", "changes": [
      "Nuova complicazione circolare con il tuo punteggio di stress sul quadrante.",
      "Tre nuove lingue: ceco, greco e giapponese. Vela ora parla 12 lingue.",
      "Corrette le notifiche ripetute quando Vela recupera letture più vecchie.",
      "Le notifiche si possono disattivare dall'app anche se il permesso di sistema è attivo.",
      "La vista per mese nello storico ora si aggiorna riaprendo l'app."]},
    {"version": "1.2.3", "date": "6 settembre 2026", "status": "released", "changes": [
      "Attiva o disattiva le notifiche dall'app quando il permesso di sistema è già concesso."]},
    {"version": "1.2.2", "date": "23 agosto 2026", "status": "released", "changes": [
      "Le date ora seguono la tua lingua.",
      "Vela passa all'inglese sui dispositivi impostati su una lingua non supportata."]},
    {"version": "1.2.1", "date": "8 agosto 2026", "status": "released", "changes": [
      "Rimossa una notifica di analisi settimanale che compariva subito dopo l'apertura dell'app.",
      "L'anello di costruzione della baseline ricompare sulle nuove installazioni."]},
    {"version": "1.2.0", "date": "8 luglio 2026", "status": "released", "changes": [
      "Altre sette lingue: catalano, basco, galiziano, francese, tedesco, italiano e portoghese.",
      "Supporto completo di VoiceOver in ogni schermata.",
      "Dynamic Type, Riduci trasparenza, Differenzia senza colore e il visualizzatore di contenuti ingranditi.",
      "Maggiore contrasto del testo per soddisfare WCAG AA."]},
    {"version": "1.1.1", "date": "16 giugno 2026", "status": "released", "changes": [
      "Corretta la notifica di analisi settimanale che non veniva sempre recapitata."]},
    {"version": "1.1.0", "date": "26 maggio 2026", "status": "released", "changes": [
      "Analisi settimanali: Vela individua schemi nel tuo stress e li spiega con parole semplici.",
      "Storico ridisegnato con navigazione per giorno, settimana e mese.",
      "Nuova complication HRV con grafico a barre per il quadrante.",
      "Le letture notturne vengono recuperate, così lo storico ha meno vuoti."]},
    {"version": "1.0.0", "date": "26 aprile 2026", "status": "released", "changes": [
      "Prima versione. Punteggio di stress dall'HRV su Apple Watch, la tua baseline, tendenze e spiegazione chiara degli intervalli — senza account, senza server, senza abbonamento."]},
  ],
}

CHANGELOG["pt"] = {
  "title_tag": "Vela HRV — Registo de alterações", "title": "Registo de alterações",
  "intro": "Todas as versões da Vela e o que mudou em cada uma.",
  "status_review": "Em revisão · App Store",
  "unreleased_note": "Esta versão está em revisão pela Apple e ainda não pode ser transferida.",
  "entries": [
    {"version": "1.3.1", "date": "15 de setembro de 2026", "status": "released", "changes": [
      "Corrigido um erro em que atualizar a partir de uma versão anterior podia deixar a app temporariamente sem os teus dados até terminar de sincronizar."]},
    {"version": "1.3.0", "date": "14 de setembro de 2026", "status": "released", "changes": [
      "Nova complicação circular com a tua pontuação de stress no mostrador do relógio.",
      "Três novos idiomas: checo, grego e japonês. A Vela já está em 12 idiomas.",
      "Corrigidas as notificações repetidas quando a Vela recupera leituras antigas.",
      "As notificações podem ser desativadas dentro da app mesmo com a permissão do sistema ativa.",
      "A vista por mês no histórico passa a atualizar ao reabrir a app."]},
    {"version": "1.2.3", "date": "6 de setembro de 2026", "status": "released", "changes": [
      "Ative ou desative as notificações dentro da app quando a permissão do sistema já está concedida."]},
    {"version": "1.2.2", "date": "23 de agosto de 2026", "status": "released", "changes": [
      "As datas passam a seguir o teu idioma.",
      "A Vela recorre ao inglês em dispositivos com um idioma não suportado."]},
    {"version": "1.2.1", "date": "8 de agosto de 2026", "status": "released", "changes": [
      "Removida uma notificação de análise semanal que surgia logo ao abrir a app.",
      "O anel de construção da linha de base volta a aparecer em instalações novas."]},
    {"version": "1.2.0", "date": "8 de julho de 2026", "status": "released", "changes": [
      "Mais sete idiomas: catalão, basco, galego, francês, alemão, italiano e português.",
      "Suporte completo de VoiceOver em todos os ecrãs.",
      "Dynamic Type, Reduzir transparência, Diferenciar sem cor e o visualizador de conteúdo ampliado.",
      "Maior contraste de texto para cumprir WCAG AA."]},
    {"version": "1.1.1", "date": "16 de junho de 2026", "status": "released", "changes": [
      "Corrigido o envio pouco fiável da notificação de análise semanal."]},
    {"version": "1.1.0", "date": "26 de maio de 2026", "status": "released", "changes": [
      "Análises semanais: a Vela deteta padrões no teu stress e explica-os por palavras simples.",
      "Histórico redesenhado com navegação por dia, semana e mês.",
      "Nova complicação de HRV com gráfico de barras para o mostrador.",
      "As leituras noturnas são recuperadas, por isso o histórico tem menos falhas."]},
    {"version": "1.0.0", "date": "26 de abril de 2026", "status": "released", "changes": [
      "Primeira versão. Pontuação de stress a partir do HRV no Apple Watch, a tua própria linha de base, tendências e explicação clara dos intervalos — sem conta, sem servidores, sem subscrição."]},
  ],
}

CHANGELOG["cs"] = {
  "title_tag": "Vela HRV — Seznam změn", "title": "Seznam změn",
  "intro": "Všechny verze Vely a co se v každé změnilo.",
  "status_review": "V kontrole · App Store",
  "unreleased_note": "Tato verze je v kontrole u Applu a zatím ji nelze stáhnout.",
  "entries": [
    {"version": "1.3.1", "date": "15. září 2026", "status": "released", "changes": [
      "Opravena chyba, kvůli které mohla aktualizace ze starší verze dočasně ponechat aplikaci bez tvých dat, dokud se znovu nesynchronizovala."]},
    {"version": "1.3.0", "date": "14. září 2026", "status": "released", "changes": [
      "Nová kruhová komplikace se skóre stresu na ciferníku hodinek.",
      "Tři nové jazyky: čeština, řečtina a japonština. Vela teď mluví 12 jazyky.",
      "Opraveny opakované notifikace, když Vela dohání starší měření.",
      "Notifikace lze vypnout přímo v aplikaci, i když je systémové oprávnění zapnuté.",
      "Měsíční přehled v historii se nyní obnoví po opětovném otevření aplikace."]},
    {"version": "1.2.3", "date": "6. září 2026", "status": "released", "changes": [
      "Zapněte nebo vypněte notifikace v aplikaci, když je systémové oprávnění už uděleno."]},
    {"version": "1.2.2", "date": "23. srpna 2026", "status": "released", "changes": [
      "Data se nyní řídí vaším jazykem.",
      "Vela se přepne do angličtiny na zařízeních s nepodporovaným jazykem."]},
    {"version": "1.2.1", "date": "8. srpna 2026", "status": "released", "changes": [
      "Odebrána notifikace týdenní analýzy, která se objevila hned po otevření aplikace.",
      "Prstenec budování základní linie se znovu zobrazuje u nových instalací."]},
    {"version": "1.2.0", "date": "8. července 2026", "status": "released", "changes": [
      "Dalších sedm jazyků: katalánština, baskičtina, galicijština, francouzština, němčina, italština a portugalština.",
      "Plná podpora VoiceOveru na každé obrazovce.",
      "Dynamic Type, Omezit průhlednost, Rozlišovat bez barvy a Prohlížeč velkého obsahu.",
      "Vyšší kontrast textu pro splnění WCAG AA."]},
    {"version": "1.1.1", "date": "16. června 2026", "status": "released", "changes": [
      "Opraveno nespolehlivé doručování notifikace týdenní analýzy."]},
    {"version": "1.1.0", "date": "26. května 2026", "status": "released", "changes": [
      "Týdenní přehledy: Vela odhalí vzorce ve vašem stresu a vysvětlí je srozumitelně.",
      "Přepracovaná historie s procházením po dnech, týdnech a měsících.",
      "Nová komplikace HRV se sloupcovým grafem pro ciferník.",
      "Noční měření se dopočítají, takže historie má méně mezer."]},
    {"version": "1.0.0", "date": "26. dubna 2026", "status": "released", "changes": [
      "První verze. Skóre stresu z HRV na Apple Watch, vaše vlastní základní linie, trendy a srozumitelné vysvětlení rozsahů — bez účtu, bez serverů, bez předplatného."]},
  ],
}

CHANGELOG["el"] = {
  "title_tag": "Vela HRV — Αρχείο αλλαγών", "title": "Αρχείο αλλαγών",
  "intro": "Όλες οι εκδόσεις του Vela και τι άλλαξε σε καθεμία.",
  "status_review": "Υπό έλεγχο · App Store",
  "unreleased_note": "Αυτή η έκδοση βρίσκεται υπό έλεγχο από την Apple και δεν είναι ακόμη διαθέσιμη για λήψη.",
  "entries": [
    {"version": "1.3.1", "date": "15 Σεπτεμβρίου 2026", "status": "released", "changes": [
      "Διορθώθηκε ένα σφάλμα όπου η ενημέρωση από παλαιότερη έκδοση μπορούσε να αφήσει προσωρινά την εφαρμογή χωρίς τα δεδομένα σας μέχρι να ολοκληρωθεί ο επανασυγχρονισμός."]},
    {"version": "1.3.0", "date": "14 Σεπτεμβρίου 2026", "status": "released", "changes": [
      "Νέα κυκλική επιπλοκή (complication) με τη βαθμολογία άγχους σας στο καντράν του ρολογιού.",
      "Τρεις νέες γλώσσες: τσέχικα, ελληνικά και ιαπωνικά. Το Vela μιλά πλέον 12 γλώσσες.",
      "Διορθώθηκαν οι επαναλαμβανόμενες ειδοποιήσεις όταν το Vela καλύπτει παλαιότερες μετρήσεις.",
      "Οι ειδοποιήσεις μπορούν να απενεργοποιηθούν μέσα στην εφαρμογή ακόμη κι αν η άδεια του συστήματος είναι ενεργή.",
      "Η προβολή μήνα στο ιστορικό ανανεώνεται πλέον όταν ανοίγετε ξανά την εφαρμογή."]},
    {"version": "1.2.3", "date": "6 Σεπτεμβρίου 2026", "status": "released", "changes": [
      "Ενεργοποιήστε ή απενεργοποιήστε τις ειδοποιήσεις μέσα στην εφαρμογή όταν η άδεια του συστήματος έχει ήδη δοθεί."]},
    {"version": "1.2.2", "date": "23 Αυγούστου 2026", "status": "released", "changes": [
      "Οι ημερομηνίες ακολουθούν πλέον τη γλώσσα σας.",
      "Το Vela επιστρέφει στα αγγλικά σε συσκευές με μη υποστηριζόμενη γλώσσα."]},
    {"version": "1.2.1", "date": "8 Αυγούστου 2026", "status": "released", "changes": [
      "Αφαιρέθηκε μια ειδοποίηση εβδομαδιαίας ανάλυσης που εμφανιζόταν αμέσως μετά το άνοιγμα της εφαρμογής.",
      "Ο δακτύλιος δημιουργίας baseline εμφανίζεται ξανά σε νέες εγκαταστάσεις."]},
    {"version": "1.2.0", "date": "8 Ιουλίου 2026", "status": "released", "changes": [
      "Άλλες επτά γλώσσες: καταλανικά, βασκικά, γαλικιανά, γαλλικά, γερμανικά, ιταλικά και πορτογαλικά.",
      "Πλήρης υποστήριξη VoiceOver σε κάθε οθόνη.",
      "Dynamic Type, Μείωση διαφάνειας, Διαφοροποίηση χωρίς χρώμα και πρόγραμμα προβολής μεγάλου περιεχομένου.",
      "Υψηλότερη αντίθεση κειμένου για συμμόρφωση με το WCAG AA."]},
    {"version": "1.1.1", "date": "16 Ιουνίου 2026", "status": "released", "changes": [
      "Διορθώθηκε η ειδοποίηση εβδομαδιαίας ανάλυσης που δεν παραδιδόταν πάντα."]},
    {"version": "1.1.0", "date": "26 Μαΐου 2026", "status": "released", "changes": [
      "Εβδομαδιαίες αναλύσεις: το Vela εντοπίζει μοτίβα στο άγχος σας και τα εξηγεί με απλά λόγια.",
      "Επανασχεδιασμένο ιστορικό με ανάλυση ανά ημέρα, εβδομάδα και μήνα.",
      "Νέο complication HRV με ραβδόγραμμα για το καντράν σας.",
      "Οι νυχτερινές μετρήσεις ανακτώνται, ώστε το ιστορικό να έχει λιγότερα κενά."]},
    {"version": "1.0.0", "date": "26 Απριλίου 2026", "status": "released", "changes": [
      "Πρώτη έκδοση. Σκορ άγχους από το HRV στο Apple Watch, το δικό σας baseline, τάσεις και σαφής εξήγηση των εύρων — χωρίς λογαριασμό, χωρίς διακομιστές, χωρίς συνδρομή."]},
  ],
}

CHANGELOG["ja"] = {
  "title_tag": "Vela HRV — 変更履歴", "title": "変更履歴",
  "intro": "Vela のすべてのバージョンと、それぞれの変更点。",
  "status_review": "審査中 · App Store",
  "unreleased_note": "このバージョンは現在 Apple の審査中で、まだダウンロードできません。",
  "entries": [
    {"version": "1.3.1", "date": "2026年9月15日", "status": "released", "changes": [
      "古いバージョンからのアップデート時に、再同期が終わるまで一時的にデータが表示されなくなる不具合を修正しました。"]},
    {"version": "1.3.0", "date": "2026年9月14日", "status": "released", "changes": [
      "文字盤に表示するストレススコアの新しい円形コンプリケーションを追加。",
      "3つの新しい言語（チェコ語、ギリシャ語、日本語）を追加。Vela は12言語に対応しました。",
      "過去の測定値を取り込む際に通知が繰り返される問題を修正。",
      "システムの許可がオンでも、アプリ内で通知をオフにできるようになりました。",
      "履歴の月表示が、アプリを開き直したときに更新されるようになりました。"]},
    {"version": "1.2.3", "date": "2026年9月6日", "status": "released", "changes": [
      "システムの許可がすでに与えられている場合に、アプリ内で通知のオン・オフを切り替えられます。"]},
    {"version": "1.2.2", "date": "2026年8月23日", "status": "released", "changes": [
      "日付が使用言語に合わせて表示されるようになりました。",
      "非対応の言語に設定されたデバイスでは、Vela は英語で表示されます。"]},
    {"version": "1.2.1", "date": "2026年8月8日", "status": "released", "changes": [
      "アプリを開いた直後に表示される週間分析の通知を削除。",
      "新規インストール時にベースライン構築リングが再び表示されるようになりました。"]},
    {"version": "1.2.0", "date": "2026年7月8日", "status": "released", "changes": [
      "さらに7言語を追加：カタルーニャ語、バスク語、ガリシア語、フランス語、ドイツ語、イタリア語、ポルトガル語。",
      "すべての画面で VoiceOver に完全対応。",
      "Dynamic Type、透明度を下げる、色を使わずに区別、拡大コンテンツビューアに対応。",
      "WCAG AA を満たすようテキストのコントラストを向上。"]},
    {"version": "1.1.1", "date": "2026年6月16日", "status": "released", "changes": [
      "週間分析の通知が常には届かない問題を修正。"]},
    {"version": "1.1.0", "date": "2026年5月26日", "status": "released", "changes": [
      "週間分析：Vela があなたのストレスのパターンを見つけ、分かりやすい言葉で説明します。",
      "履歴を刷新し、日・週・月で掘り下げられるように。",
      "文字盤用の棒グラフ付き HRV コンプリケーションを追加。",
      "夜間の測定値を補完し、履歴の欠けが少なくなりました。"]},
    {"version": "1.0.0", "date": "2026年4月26日", "status": "released", "changes": [
      "最初のリリース。Apple Watch 上で HRV からストレススコアを算出し、あなた自身のベースライン、トレンド、範囲の分かりやすい説明を提供します。アカウント不要、サーバーなし、サブスクなし。"]},
  ],
}

for _code, _cl in CHANGELOG.items():
    L[_code]["changelog"] = _cl
    L[_code]["landing"]["footer_changelog"] = _FOOTER_CHANGELOG[_code]

# ---------------------------------------------------------------- vela 2.0 (public beta)
# Vela 2.0 is in public beta on TestFlight ahead of the 1 December 2026 release. Its
# changelog entry carries a "beta" status (badge + join link) and the landing shows a
# "New in 2.0" section right after the hero. On release: set the entry's status to
# "released", give it the real date and drop the landing section or point it at the
# App Store.

TESTFLIGHT_URL = "https://testflight.apple.com/join/pJ3esgGy"
V2_IMAGE = "vela-2-beta.png"

_V2 = {
  "en": {
    "date": "Expected 1 December 2026",
    "changes": [
      "Battery: an estimate of the energy you have left today, built on your own HRV baseline. Only sleep charges it, naps and daytime sleep after a night shift included.",
      "Free: your charge after each sleep, and what went into it: how long you slept and your HRV that night.",
      "Vela Pro, a one-time purchase with no subscription: the live battery, the day's curve, history, and what drained you most today.",
      "Three new complications: last night's charge for everyone, plus the live battery and today's hourly bars with Pro."],
    "status_beta": "Public beta · TestFlight",
    "beta_note": "This version is in public beta and not on the App Store yet. {link}Join the beta on TestFlight{end} to try it and help calibrate the battery.",
    "eyebrow": "New in Vela 2.0 · Public beta",
    "h2": "A battery for you, not for your watch.",
    "p": "Vela 2.0 adds Battery: it charges only while you sleep and drains with stress, activity and workouts, measured against your own HRV baseline. It's in public beta on TestFlight now, ahead of the December release.",
    "cta": "Join the beta on TestFlight",
    "zoom": "Tap the image to see it full size",
    "close": "Close",
    "alt": "Vela 2.0 overview: Battery at 78 with the day's curve; only sleep recharges it; naps and night shifts count; based on SDNN; what drained you most today, a 45-minute workout at −18; a free morning snapshot; Vela Pro as a one-time purchase; on-device processing and no Vela servers; and an invitation to join the public beta on TestFlight.",
  },
  "es": {
    "date": "Prevista: 1 de diciembre de 2026",
    "changes": [
      "Batería: una estimación de la energía que te queda hoy, construida sobre tu propia línea base de HRV. Solo la carga el sueño, incluidas las siestas y el sueño de día tras un turno de noche.",
      "Gratis: tu carga después de cada sueño y de dónde sale: cuánto dormiste y tu HRV de esa noche.",
      "Vela Pro, compra única y sin suscripción: la batería en directo, la curva del día, el histórico y lo que más te ha gastado hoy.",
      "Tres complicaciones nuevas: la carga de la noche para todos, y con Pro la batería en directo y las barras por hora de hoy."],
    "status_beta": "Beta pública · TestFlight",
    "beta_note": "Esta versión está en beta pública y todavía no está en la App Store. {link}Únete a la beta en TestFlight{end} para probarla y ayudar a calibrar la batería.",
    "eyebrow": "Nuevo en Vela 2.0 · Beta pública",
    "h2": "Una batería para ti, no para tu reloj.",
    "p": "Vela 2.0 añade la Batería: se carga solo mientras duermes y se gasta con el estrés, la actividad y los entrenos, medida contra tu propia línea base de HRV. Ya está en beta pública en TestFlight, antes del lanzamiento de diciembre.",
    "cta": "Únete a la beta en TestFlight",
    "zoom": "Toca la imagen para verla a tamaño completo",
    "close": "Cerrar",
    "alt": "Resumen de Vela 2.0: la Batería a 78 con la curva del día; solo se recarga durmiendo; cuentan las siestas y los turnos de noche; basada en SDNN; lo que más te ha gastado hoy, un entreno de 45 minutos con −18; resumen de la mañana gratis; Vela Pro como compra única; procesamiento en el dispositivo y sin servidores de Vela; e invitación a la beta pública en TestFlight.",
  },
  "ca": {
    "date": "Prevista: 1 de desembre de 2026",
    "changes": [
      "Bateria: una estimació de l'energia que et queda avui, construïda sobre la teva pròpia línia base d'HRV. Només la carrega el son, incloses les migdiades i el son de dia després d'un torn de nit.",
      "Gratis: la teva càrrega després de cada son i d'on surt: quant vas dormir i la teva HRV d'aquella nit.",
      "Vela Pro, compra única i sense subscripció: la bateria en directe, la corba del dia, l'historial i el que més t'ha gastat avui.",
      "Tres complicacions noves: la càrrega de la nit per a tothom, i amb Pro la bateria en directe i les barres per hores d'avui."],
    "status_beta": "Beta pública · TestFlight",
    "beta_note": "Aquesta versió és en beta pública i encara no és a l'App Store. {link}Uneix-te a la beta a TestFlight{end} per provar-la i ajudar a calibrar la bateria.",
    "eyebrow": "Novetat a Vela 2.0 · Beta pública",
    "h2": "Una bateria per a tu, no per al teu rellotge.",
    "p": "Vela 2.0 afegeix la Bateria: només es carrega mentre dorms i es gasta amb l'estrès, l'activitat i els entrenaments, mesurada contra la teva pròpia línia base d'HRV. Ja és en beta pública a TestFlight, abans del llançament de desembre.",
    "cta": "Uneix-te a la beta a TestFlight",
    "zoom": "Toca la imatge per veure-la a mida completa",
    "close": "Tanca",
    "alt": "Resum de Vela 2.0: la Bateria a 78 amb la corba del dia; només es recarrega dormint; compten les migdiades i els torns de nit; basada en SDNN; el que més t'ha gastat avui, un entrenament de 45 minuts amb −18; resum del matí gratis; Vela Pro com a compra única; processament al dispositiu i sense servidors de Vela; i invitació a la beta pública a TestFlight.",
  },
  "eu": {
    "date": "Aurreikusia: 2026ko abenduaren 1a",
    "changes": [
      "Bateria: gaur geratzen zaizun energiaren estimazioa, zure HRV oinarri-lerro pertsonalaren gainean eraikia. Loak bakarrik kargatzen du, siestak eta gaueko txandaren ondorengo eguneko loa barne.",
      "Doan: lo bakoitzaren ondorengo karga eta nondik datorren: zenbat lo egin zenuen eta gau horretako zure HRV.",
      "Vela Pro, behin ordaintzekoa eta harpidetzarik gabe: bateria zuzenean, eguneko kurba, historia eta gaur gehien gastatu dizuna.",
      "Hiru konplikazio berri: gaueko karga guztientzat, eta Pro-rekin bateria zuzenean eta gaurko orduko barrak."],
    "status_beta": "Beta publikoa · TestFlight",
    "beta_note": "Bertsio hau beta publikoan dago eta oraindik ez dago App Store-n. {link}Batu beta-ra TestFlight-en{end} probatzeko eta bateria kalibratzen laguntzeko.",
    "eyebrow": "Berria Vela 2.0-n · Beta publikoa",
    "h2": "Zuretzako bateria bat, ez zure erlojuarentzat.",
    "p": "Vela 2.0-k Bateria gehitzen du: lo egiten duzun bitartean bakarrik kargatzen da eta estresarekin, jarduerarekin eta entrenamenduekin gastatzen da, zure HRV oinarri-lerroaren arabera neurtuta. Beta publikoan dago dagoeneko TestFlight-en, abenduko argitalpenaren aurretik.",
    "cta": "Batu beta-ra TestFlight-en",
    "zoom": "Ukitu irudia tamaina osoan ikusteko",
    "close": "Itxi",
    "alt": "Vela 2.0-ren laburpena: Bateria 78an eguneko kurbarekin; loak bakarrik kargatzen du; siestak eta gaueko txandak kontatzen dira; SDNN-n oinarritua; gaur gehien gastatu dizuna, 45 minutuko entrenamendua −18rekin; goizeko laburpena doan; Vela Pro behin ordaintzekoa; gailuan prozesatua eta Velaren zerbitzaririk gabe; eta TestFlight-eko beta publikora batzeko gonbidapena.",
  },
  "gl": {
    "date": "Prevista: 1 de decembro de 2026",
    "changes": [
      "Batería: unha estimación da enerxía que che queda hoxe, construída sobre a túa propia liña base de HRV. Só a carga o sono, incluídas as sestas e o sono de día despois dunha quenda de noite.",
      "De balde: a túa carga despois de cada sono e de onde sae: canto durmiches e a túa HRV desa noite.",
      "Vela Pro, compra única e sen subscrición: a batería en directo, a curva do día, o historial e o que máis che gastou hoxe.",
      "Tres complicacións novas: a carga da noite para todos, e con Pro a batería en directo e as barras por hora de hoxe."],
    "status_beta": "Beta pública · TestFlight",
    "beta_note": "Esta versión está en beta pública e aínda non está na App Store. {link}Únete á beta en TestFlight{end} para probala e axudar a calibrar a batería.",
    "eyebrow": "Novo en Vela 2.0 · Beta pública",
    "h2": "Unha batería para ti, non para o teu reloxo.",
    "p": "Vela 2.0 engade a Batería: só se carga mentres dormes e gástase co estrés, a actividade e os adestramentos, medida contra a túa propia liña base de HRV. Xa está en beta pública en TestFlight, antes do lanzamento de decembro.",
    "cta": "Únete á beta en TestFlight",
    "zoom": "Toca a imaxe para vela a tamaño completo",
    "close": "Pechar",
    "alt": "Resumo de Vela 2.0: a Batería a 78 coa curva do día; só se recarga durmindo; contan as sestas e as quendas de noite; baseada en SDNN; o que máis che gastou hoxe, un adestramento de 45 minutos con −18; resumo da mañá de balde; Vela Pro como compra única; procesamento no dispositivo e sen servidores de Vela; e invitación á beta pública en TestFlight.",
  },
  "fr": {
    "date": "Prévue : 1er décembre 2026",
    "changes": [
      "Batterie : une estimation de l'énergie qu'il vous reste aujourd'hui, calculée à partir de votre propre référence de VFC. Seul le sommeil la recharge, siestes et sommeil de jour après un poste de nuit compris.",
      "Gratuit : votre charge après chaque sommeil, et ce qui l'explique : combien de temps vous avez dormi et votre VFC cette nuit-là.",
      "Vela Pro, en achat unique et sans abonnement : la batterie en direct, la courbe de la journée, l'historique et ce qui vous a le plus fatigué aujourd'hui.",
      "Trois nouvelles complications : la charge de la nuit pour tous, et avec Pro la batterie en direct et les barres horaires du jour."],
    "status_beta": "Bêta publique · TestFlight",
    "beta_note": "Cette version est en bêta publique et n'est pas encore sur l'App Store. {link}Rejoignez la bêta sur TestFlight{end} pour l'essayer et aider à calibrer la batterie.",
    "eyebrow": "Nouveau dans Vela 2.0 · Bêta publique",
    "h2": "Une batterie pour vous, pas pour votre montre.",
    "p": "Vela 2.0 ajoute la Batterie : elle ne se recharge que pendant votre sommeil et se vide avec le stress, l'activité et les entraînements, mesurée par rapport à votre propre référence de VFC. Elle est déjà en bêta publique sur TestFlight, avant la sortie de décembre.",
    "cta": "Rejoindre la bêta sur TestFlight",
    "zoom": "Touchez l'image pour l'afficher en grand",
    "close": "Fermer",
    "alt": "Aperçu de Vela 2.0 : la Batterie à 78 avec la courbe de la journée ; seul le sommeil la recharge ; les siestes et les postes de nuit comptent ; basée sur le SDNN ; ce qui vous a le plus fatigué aujourd'hui, un entraînement de 45 minutes à −18 ; le résumé du matin gratuit ; Vela Pro en achat unique ; traitement sur l'appareil et aucun serveur Vela ; et une invitation à rejoindre la bêta publique sur TestFlight.",
  },
  "de": {
    "date": "Geplant: 1. Dezember 2026",
    "changes": [
      "Batterie: eine Schätzung, wie viel Energie dir heute noch bleibt, aufgebaut auf deiner eigenen HRV-Baseline. Nur Schlaf lädt sie auf, auch Nickerchen und Tagschlaf nach einer Nachtschicht.",
      "Kostenlos: deine Ladung nach jedem Schlaf und woraus sie sich ergibt: wie lange du geschlafen hast und deine HRV in dieser Nacht.",
      "Vela Pro, als Einmalkauf ohne Abo: die Live-Batterie, die Tageskurve, der Verlauf und was dich heute am meisten Energie gekostet hat.",
      "Drei neue Komplikationen: die Ladung der Nacht für alle, dazu mit Pro die Live-Batterie und die Stundenbalken von heute."],
    "status_beta": "Öffentliche Beta · TestFlight",
    "beta_note": "Diese Version ist in der öffentlichen Beta und noch nicht im App Store. {link}Mach bei der Beta auf TestFlight mit{end}, um sie auszuprobieren und die Batterie mitzukalibrieren.",
    "eyebrow": "Neu in Vela 2.0 · Öffentliche Beta",
    "h2": "Eine Batterie für dich, nicht für deine Uhr.",
    "p": "Vela 2.0 bringt die Batterie: Sie lädt sich nur im Schlaf auf und leert sich durch Stress, Aktivität und Trainings, gemessen an deiner eigenen HRV-Baseline. Schon jetzt gibt es sie als öffentliche Beta auf TestFlight, vor dem Start im Dezember.",
    "cta": "Zur Beta auf TestFlight",
    "zoom": "Tippe auf das Bild, um es in voller Größe zu sehen",
    "close": "Schließen",
    "alt": "Überblick über Vela 2.0: die Batterie bei 78 mit der Tageskurve; nur Schlaf lädt sie auf; Nickerchen und Nachtschichten zählen; auf Basis von SDNN; was dich heute am meisten Energie gekostet hat, ein 45-minütiges Training mit −18; der Morgen-Überblick kostenlos; Vela Pro als Einmalkauf; Verarbeitung auf dem Gerät und keine Vela-Server; und eine Einladung zur öffentlichen Beta auf TestFlight.",
  },
  "it": {
    "date": "Prevista: 1 dicembre 2026",
    "changes": [
      "Batteria: una stima dell'energia che ti resta oggi, costruita sulla tua baseline di HRV. Solo il sonno la ricarica, compresi i pisolini e il sonno diurno dopo un turno di notte.",
      "Gratis: la tua carica dopo ogni sonno e da cosa dipende: quanto hai dormito e la tua HRV di quella notte.",
      "Vela Pro, acquisto unico e senza abbonamento: la batteria in tempo reale, la curva della giornata, lo storico e cosa ti ha consumato di più oggi.",
      "Tre nuove complicazioni: la carica della notte per tutti, e con Pro la batteria in tempo reale e le barre orarie di oggi."],
    "status_beta": "Beta pubblica · TestFlight",
    "beta_note": "Questa versione è in beta pubblica e non è ancora sull'App Store. {link}Unisciti alla beta su TestFlight{end} per provarla e aiutare a calibrare la batteria.",
    "eyebrow": "Novità in Vela 2.0 · Beta pubblica",
    "h2": "Una batteria per te, non per il tuo orologio.",
    "p": "Vela 2.0 aggiunge la Batteria: si ricarica solo mentre dormi e si consuma con lo stress, l'attività e gli allenamenti, misurata rispetto alla tua baseline di HRV. È già in beta pubblica su TestFlight, prima del lancio di dicembre.",
    "cta": "Unisciti alla beta su TestFlight",
    "zoom": "Tocca l'immagine per vederla a grandezza intera",
    "close": "Chiudi",
    "alt": "Panoramica di Vela 2.0: la Batteria a 78 con la curva della giornata; solo il sonno la ricarica; contano i pisolini e i turni di notte; basata sull'SDNN; cosa ti ha consumato di più oggi, un allenamento di 45 minuti a −18; il riepilogo del mattino gratis; Vela Pro come acquisto unico; elaborazione sul dispositivo e nessun server Vela; e un invito alla beta pubblica su TestFlight.",
  },
  "pt": {
    "date": "Prevista: 1 de dezembro de 2026",
    "changes": [
      "Bateria: uma estimativa da energia que lhe resta hoje, construída sobre a sua própria linha de base de HRV. Só o sono a carrega, incluindo as sestas e o sono de dia depois de um turno da noite.",
      "Grátis: a sua carga depois de cada sono e de onde vem: quanto tempo dormiu e a sua HRV nessa noite.",
      "Vela Pro, compra única e sem subscrição: a bateria em direto, a curva do dia, o histórico e o que mais lhe gastou energia hoje.",
      "Três novas complicações: a carga da noite para todos e, com o Pro, a bateria em direto e as barras por hora de hoje."],
    "status_beta": "Beta pública · TestFlight",
    "beta_note": "Esta versão está em beta pública e ainda não está na App Store. {link}Junte-se à beta no TestFlight{end} para a experimentar e ajudar a calibrar a bateria.",
    "eyebrow": "Novo no Vela 2.0 · Beta pública",
    "h2": "Uma bateria para si, não para o seu relógio.",
    "p": "O Vela 2.0 acrescenta a Bateria: só carrega enquanto dorme e gasta-se com o stress, a atividade e os treinos, medida face à sua própria linha de base de HRV. Já está em beta pública no TestFlight, antes do lançamento de dezembro.",
    "cta": "Junte-se à beta no TestFlight",
    "zoom": "Toque na imagem para a ver em tamanho real",
    "close": "Fechar",
    "alt": "Resumo do Vela 2.0: a Bateria a 78 com a curva do dia; só o sono a recarrega; as sestas e os turnos da noite contam; baseada no SDNN; o que mais lhe gastou energia hoje, um treino de 45 minutos com −18; o resumo da manhã grátis; Vela Pro como compra única; processamento no dispositivo e sem servidores do Vela; e um convite para a beta pública no TestFlight.",
  },
  "cs": {
    "date": "Očekáváno: 1. prosince 2026",
    "changes": [
      "Baterie: odhad, kolik energie vám dnes zbývá, postavený na vaší vlastní základní linii HRV. Nabíjí ji jen spánek, včetně zdřímnutí a denního spánku po noční směně.",
      "Zdarma: vaše nabití po každém spánku a z čeho vychází: jak dlouho jste spali a vaše HRV té noci.",
      "Vela Pro, jednorázový nákup bez předplatného: baterie v reálném čase, křivka dne, historie a co vás dnes vyčerpalo nejvíc.",
      "Tři nové komplikace: noční nabití pro všechny, s Pro navíc baterie v reálném čase a dnešní hodinové sloupce."],
    "status_beta": "Veřejná beta · TestFlight",
    "beta_note": "Tato verze je ve veřejné betě a zatím není v App Storu. {link}Připojte se k betě v TestFlightu{end}, vyzkoušejte ji a pomozte kalibrovat baterii.",
    "eyebrow": "Novinka ve Vela 2.0 · Veřejná beta",
    "h2": "Baterie pro vás, ne pro vaše hodinky.",
    "p": "Vela 2.0 přidává Baterii: nabíjí se jen ve spánku a vybíjí se stresem, aktivitou a tréninky, měřeno vůči vaší vlastní základní linii HRV. Už teď je ve veřejné betě v TestFlightu, před vydáním v prosinci.",
    "cta": "Připojit se k betě v TestFlightu",
    "zoom": "Klepnutím na obrázek ho zobrazíte v plné velikosti",
    "close": "Zavřít",
    "alt": "Přehled Vela 2.0: Baterie na 78 s křivkou dne; nabíjí ji jen spánek; počítají se zdřímnutí i noční směny; založeno na SDNN; co vás dnes vyčerpalo nejvíc, 45minutový trénink za −18; ranní přehled zdarma; Vela Pro jako jednorázový nákup; zpracování v zařízení a žádné servery Vely; a pozvánka do veřejné bety v TestFlightu.",
  },
  "el": {
    "date": "Αναμένεται: 1 Δεκεμβρίου 2026",
    "changes": [
      "Μπαταρία: μια εκτίμηση της ενέργειας που σας απομένει σήμερα, με βάση το προσωπικό σας baseline HRV. Μόνο ο ύπνος τη φορτίζει, μαζί με τους υπνάκους και τον ημερήσιο ύπνο μετά από νυχτερινή βάρδια.",
      "Δωρεάν: η φόρτισή σας μετά από κάθε ύπνο και από τι προκύπτει: πόσο κοιμηθήκατε και το HRV σας εκείνη τη νύχτα.",
      "Vela Pro, εφάπαξ αγορά χωρίς συνδρομή: η μπαταρία σε πραγματικό χρόνο, η καμπύλη της ημέρας, το ιστορικό και τι σας κούρασε περισσότερο σήμερα.",
      "Τρεις νέες επιπλοκές (complications): η φόρτιση της νύχτας για όλους, και με το Pro η μπαταρία σε πραγματικό χρόνο και οι ωριαίες μπάρες της ημέρας."],
    "status_beta": "Δημόσια beta · TestFlight",
    "beta_note": "Αυτή η έκδοση βρίσκεται σε δημόσια beta και δεν είναι ακόμη στο App Store. {link}Μπείτε στη beta στο TestFlight{end} για να τη δοκιμάσετε και να βοηθήσετε στη βαθμονόμηση της μπαταρίας.",
    "eyebrow": "Νέο στο Vela 2.0 · Δημόσια beta",
    "h2": "Μια μπαταρία για εσάς, όχι για το ρολόι σας.",
    "p": "Το Vela 2.0 προσθέτει την Μπαταρία: φορτίζει μόνο όσο κοιμάστε και αδειάζει με το άγχος, τη δραστηριότητα και τις προπονήσεις, με μέτρο το δικό σας baseline HRV. Είναι ήδη σε δημόσια beta στο TestFlight, πριν από την κυκλοφορία του Δεκεμβρίου.",
    "cta": "Μπείτε στη beta στο TestFlight",
    "zoom": "Πατήστε την εικόνα για να τη δείτε σε πλήρες μέγεθος",
    "close": "Κλείσιμο",
    "alt": "Επισκόπηση του Vela 2.0: η Μπαταρία στο 78 με την καμπύλη της ημέρας· μόνο ο ύπνος τη φορτίζει· μετράνε οι υπνάκοι και οι νυχτερινές βάρδιες· βασισμένη στο SDNN· τι σας κούρασε περισσότερο σήμερα, μια προπόνηση 45 λεπτών με −18· η πρωινή σύνοψη δωρεάν· το Vela Pro ως εφάπαξ αγορά· επεξεργασία στη συσκευή και χωρίς διακομιστές του Vela· και πρόσκληση στη δημόσια beta στο TestFlight.",
  },
  "ja": {
    "date": "公開予定：2026年12月1日",
    "changes": [
      "バッテリー：あなた自身の HRV ベースラインをもとに、今日残っているエネルギーを推定します。充電されるのは睡眠中だけで、昼寝や夜勤明けの日中の睡眠も含みます。",
      "無料：睡眠ごとの充電量と、その内訳（睡眠時間とその夜の HRV）を表示します。",
      "Vela Pro は買い切りで、サブスクリプションはありません。リアルタイムのバッテリー、1日のカーブ、履歴、今日いちばん消耗した原因を表示します。",
      "3つの新しいコンプリケーション：夜間の充電はすべての方に、リアルタイムのバッテリーと今日の時間別バーは Pro で。"],
    "status_beta": "パブリックベータ · TestFlight",
    "beta_note": "このバージョンはパブリックベータ中で、まだ App Store では配信されていません。{link}TestFlight でベータに参加{end}して、バッテリーの調整にご協力ください。",
    "eyebrow": "Vela 2.0 の新機能 · パブリックベータ",
    "h2": "時計のためではなく、あなたのためのバッテリー。",
    "p": "Vela 2.0 にはバッテリーが加わりました。充電されるのは眠っている間だけで、ストレス、活動量、ワークアウトで減っていきます。基準になるのは、あなた自身の HRV ベースラインです。12月の公開に先立ち、TestFlight でパブリックベータを公開中です。",
    "cta": "TestFlight でベータに参加",
    "zoom": "画像をタップすると拡大表示されます",
    "close": "閉じる",
    "alt": "Vela 2.0 の概要：1日のカーブとともに 78 を示すバッテリー、充電は睡眠中だけ、昼寝や夜勤も対象、SDNN に基づく計算、今日いちばん消耗した原因（45分のワークアウトで −18）、無料の朝のスナップショット、買い切りの Vela Pro、デバイス上での処理と Vela のサーバーなし、そして TestFlight のパブリックベータへの招待。",
  },
}

_V2_LINK = f'<a href="{TESTFLIGHT_URL}" target="_blank" rel="noopener">'

for _code, _v in _V2.items():
    _cl = CHANGELOG[_code]
    _cl["status_beta"] = _v["status_beta"]
    _cl["beta_note"] = _v["beta_note"].format(link=_V2_LINK, end="</a>")
    _cl["entries"].insert(0, {"version": "2.0.0", "date": _v["date"], "status": "beta", "changes": _v["changes"]})
    L[_code]["landing"]["v2"] = {k: _v[k] for k in ("eyebrow", "h2", "p", "cta", "alt", "zoom", "close")}

# ------------------------------------------------------------ generation

def write(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"  {path.relative_to(SITE)}")


# ---------------------------------------------------------------------------
# Aviso legal (LSSI, Ley 34/2002, art. 10). Los datos del titular son los mismos
# que se declaran como comerciante en App Store Connect (DSA): si cambian allí,
# cambiarlos aquí también.
OWNER = {
    "name": "Xavier Camps Novi",
    "nif": "46992142Z",
    "address": "Calle José Salarrulla, 24, 22520 Fraga (Huesca)",
}

LEGAL = {
  "es": {
    "footer": "Aviso legal", "title": "Aviso legal", "title_tag": "Vela HRV — Aviso legal",
    "updated": "Última actualización: noviembre 2026",
    "highlight": "En cumplimiento de la Ley 34/2002, de servicios de la sociedad de la información y de comercio electrónico (LSSI), estos son los datos del titular de este sitio web y de la app Vela HRV.",
    "owner_h": "Titular", "name": "Nombre", "nif": "NIF", "address": "Dirección", "email": "Correo electrónico", "country": "España",
    "sections": [
      ("Objeto", ["Este sitio web presenta la app Vela HRV para Apple Watch y ofrece su soporte, su política de privacidad y su historial de versiones. La app se distribuye únicamente a través del App Store de Apple, que gestiona las descargas y la compra de Vela Pro."]),
      ("Propiedad intelectual", ["Los textos, las imágenes, el diseño y la marca Vela de este sitio pertenecen a su titular. Apple, Apple Watch, App Store y HealthKit son marcas de Apple Inc."]),
      ("Responsabilidad", ["Vela es una app de bienestar, no un dispositivo médico, y no ofrece diagnósticos. La información de la app y de este sitio no sustituye el consejo de un profesional sanitario."]),
      ("Legislación aplicable", ["Este aviso legal se rige por la legislación española."]),
    ],
  },
  "en": {
    "footer": "Legal notice", "title": "Legal notice", "title_tag": "Vela HRV — Legal notice",
    "updated": "Last updated: November 2026",
    "highlight": "In compliance with Spanish Law 34/2002 on information society services and electronic commerce (LSSI), these are the details of the owner of this website and of the Vela HRV app.",
    "owner_h": "Owner", "name": "Name", "nif": "Tax ID (NIF)", "address": "Address", "email": "Email", "country": "Spain",
    "sections": [
      ("Purpose", ["This website presents the Vela HRV app for Apple Watch and provides its support, privacy policy and version history. The app is distributed only through Apple's App Store, which handles downloads and the purchase of Vela Pro."]),
      ("Intellectual property", ["The texts, images, design and the Vela brand on this site belong to its owner. Apple, Apple Watch, App Store and HealthKit are trademarks of Apple Inc."]),
      ("Liability", ["Vela is a wellness app, not a medical device, and does not provide diagnoses. The information in the app and on this site is not a substitute for advice from a healthcare professional."]),
      ("Governing law", ["This legal notice is governed by Spanish law."]),
    ],
  },
  "ca": {
    "footer": "Avís legal", "title": "Avís legal", "title_tag": "Vela HRV — Avís legal",
    "updated": "Última actualització: novembre 2026",
    "highlight": "En compliment de la Llei 34/2002, de serveis de la societat de la informació i de comerç electrònic (LSSI), aquestes són les dades del titular d'aquest lloc web i de l'app Vela HRV.",
    "owner_h": "Titular", "name": "Nom", "nif": "NIF", "address": "Adreça", "email": "Correu electrònic", "country": "Espanya",
    "sections": [
      ("Objecte", ["Aquest lloc web presenta l'app Vela HRV per a Apple Watch i n'ofereix el suport, la política de privadesa i l'historial de versions. L'app es distribueix únicament a través de l'App Store d'Apple, que gestiona les descàrregues i la compra de Vela Pro."]),
      ("Propietat intel·lectual", ["Els textos, les imatges, el disseny i la marca Vela d'aquest lloc pertanyen al seu titular. Apple, Apple Watch, App Store i HealthKit són marques d'Apple Inc."]),
      ("Responsabilitat", ["Vela és una app de benestar, no un dispositiu mèdic, i no ofereix diagnòstics. La informació de l'app i d'aquest lloc no substitueix el consell d'un professional sanitari."]),
      ("Legislació aplicable", ["Aquest avís legal es regeix per la legislació espanyola."]),
    ],
  },
  "eu": {
    "footer": "Lege-oharra", "title": "Lege-oharra", "title_tag": "Vela HRV — Lege-oharra",
    "updated": "Azken eguneratzea: 2026ko azaroa",
    "highlight": "Informazioaren gizartearen zerbitzuei eta merkataritza elektronikoari buruzko 34/2002 Legea (LSSI) betez, hauek dira webgune honen eta Vela HRV aplikazioaren titularraren datuak.",
    "owner_h": "Titularra", "name": "Izena", "nif": "IFZ (NIF)", "address": "Helbidea", "email": "Helbide elektronikoa", "country": "Espainia",
    "sections": [
      ("Xedea", ["Webgune honek Apple Watch-erako Vela HRV aplikazioa aurkezten du, eta haren laguntza, pribatutasun-politika eta bertsioen historia eskaintzen ditu. Aplikazioa Appleren App Store-aren bidez soilik banatzen da, eta hark kudeatzen ditu deskargak eta Vela Pro-ren erosketa."]),
      ("Jabetza intelektuala", ["Webgune honetako testuak, irudiak, diseinua eta Vela marka bere titularrarenak dira. Apple, Apple Watch, App Store eta HealthKit Apple Inc.-en markak dira."]),
      ("Erantzukizuna", ["Vela ongizaterako aplikazio bat da, ez gailu mediko bat, eta ez du diagnostikorik ematen. Aplikazioko eta webgune honetako informazioak ez du osasun-profesional baten aholkua ordezten."]),
      ("Legeria aplikagarria", ["Lege-ohar hau Espainiako legeriak arautzen du."]),
    ],
  },
  "gl": {
    "footer": "Aviso legal", "title": "Aviso legal", "title_tag": "Vela HRV — Aviso legal",
    "updated": "Última actualización: novembro 2026",
    "highlight": "En cumprimento da Lei 34/2002, de servizos da sociedade da información e de comercio electrónico (LSSI), estes son os datos do titular deste sitio web e da app Vela HRV.",
    "owner_h": "Titular", "name": "Nome", "nif": "NIF", "address": "Enderezo", "email": "Correo electrónico", "country": "España",
    "sections": [
      ("Obxecto", ["Este sitio web presenta a app Vela HRV para Apple Watch e ofrece o seu soporte, a súa política de privacidade e o seu historial de versións. A app distribúese unicamente a través da App Store de Apple, que xestiona as descargas e a compra de Vela Pro."]),
      ("Propiedade intelectual", ["Os textos, as imaxes, o deseño e a marca Vela deste sitio pertencen ao seu titular. Apple, Apple Watch, App Store e HealthKit son marcas de Apple Inc."]),
      ("Responsabilidade", ["Vela é unha app de benestar, non un dispositivo médico, e non ofrece diagnósticos. A información da app e deste sitio non substitúe o consello dun profesional sanitario."]),
      ("Lexislación aplicable", ["Este aviso legal réxese pola lexislación española."]),
    ],
  },
  "fr": {
    "footer": "Mentions légales", "title": "Mentions légales", "title_tag": "Vela HRV — Mentions légales",
    "updated": "Dernière mise à jour : novembre 2026",
    "highlight": "Conformément à la loi espagnole 34/2002 sur les services de la société de l'information et le commerce électronique (LSSI), voici les informations sur le titulaire de ce site et de l'app Vela HRV.",
    "owner_h": "Titulaire", "name": "Nom", "nif": "Identifiant fiscal (NIF)", "address": "Adresse", "email": "E-mail", "country": "Espagne",
    "sections": [
      ("Objet", ["Ce site présente l'app Vela HRV pour Apple Watch et propose son assistance, sa politique de confidentialité et l'historique de ses versions. L'app est distribuée uniquement via l'App Store d'Apple, qui gère les téléchargements et l'achat de Vela Pro."]),
      ("Propriété intellectuelle", ["Les textes, les images, le design et la marque Vela de ce site appartiennent à son titulaire. Apple, Apple Watch, App Store et HealthKit sont des marques d'Apple Inc."]),
      ("Responsabilité", ["Vela est une app de bien-être, pas un dispositif médical, et ne pose aucun diagnostic. Les informations de l'app et de ce site ne remplacent pas l'avis d'un professionnel de santé."]),
      ("Droit applicable", ["Les présentes mentions légales sont régies par le droit espagnol."]),
    ],
  },
  "de": {
    "footer": "Impressum", "title": "Impressum", "title_tag": "Vela HRV — Impressum",
    "updated": "Zuletzt aktualisiert: November 2026",
    "highlight": "Gemäß dem spanischen Gesetz 34/2002 über Dienste der Informationsgesellschaft und den elektronischen Geschäftsverkehr (LSSI) sind dies die Angaben zum Inhaber dieser Website und der App Vela HRV.",
    "owner_h": "Inhaber", "name": "Name", "nif": "Steuernummer (NIF)", "address": "Anschrift", "email": "E-Mail", "country": "Spanien",
    "sections": [
      ("Zweck", ["Diese Website stellt die App Vela HRV für die Apple Watch vor und bietet Support, Datenschutzerklärung und Versionsverlauf. Die App wird ausschließlich über den App Store von Apple vertrieben, der die Downloads und den Kauf von Vela Pro abwickelt."]),
      ("Urheberrecht", ["Die Texte, Bilder, das Design und die Marke Vela auf dieser Website gehören ihrem Inhaber. Apple, Apple Watch, App Store und HealthKit sind Marken von Apple Inc."]),
      ("Haftung", ["Vela ist eine Wellness-App, kein Medizinprodukt, und stellt keine Diagnosen. Die Informationen in der App und auf dieser Website ersetzen nicht den Rat medizinischer Fachleute."]),
      ("Anwendbares Recht", ["Dieses Impressum unterliegt spanischem Recht."]),
    ],
  },
  "it": {
    "footer": "Note legali", "title": "Note legali", "title_tag": "Vela HRV — Note legali",
    "updated": "Ultimo aggiornamento: novembre 2026",
    "highlight": "In conformità con la legge spagnola 34/2002 sui servizi della società dell'informazione e sul commercio elettronico (LSSI), questi sono i dati del titolare di questo sito e dell'app Vela HRV.",
    "owner_h": "Titolare", "name": "Nome", "nif": "Codice fiscale (NIF)", "address": "Indirizzo", "email": "E-mail", "country": "Spagna",
    "sections": [
      ("Oggetto", ["Questo sito presenta l'app Vela HRV per Apple Watch e ne offre il supporto, l'informativa sulla privacy e lo storico delle versioni. L'app è distribuita esclusivamente tramite l'App Store di Apple, che gestisce i download e l'acquisto di Vela Pro."]),
      ("Proprietà intellettuale", ["I testi, le immagini, il design e il marchio Vela di questo sito appartengono al suo titolare. Apple, Apple Watch, App Store e HealthKit sono marchi di Apple Inc."]),
      ("Responsabilità", ["Vela è un'app per il benessere, non un dispositivo medico, e non fornisce diagnosi. Le informazioni dell'app e di questo sito non sostituiscono il parere di un professionista sanitario."]),
      ("Legge applicabile", ["Le presenti note legali sono regolate dalla legge spagnola."]),
    ],
  },
  "pt": {
    "footer": "Aviso legal", "title": "Aviso legal", "title_tag": "Vela HRV — Aviso legal",
    "updated": "Última atualização: novembro de 2026",
    "highlight": "Em cumprimento da lei espanhola 34/2002, de serviços da sociedade da informação e de comércio eletrónico (LSSI), estes são os dados do titular deste site e da app Vela HRV.",
    "owner_h": "Titular", "name": "Nome", "nif": "NIF", "address": "Morada", "email": "E-mail", "country": "Espanha",
    "sections": [
      ("Objeto", ["Este site apresenta a app Vela HRV para Apple Watch e oferece o seu suporte, a sua política de privacidade e o seu histórico de versões. A app é distribuída apenas através da App Store da Apple, que gere as transferências e a compra do Vela Pro."]),
      ("Propriedade intelectual", ["Os textos, as imagens, o design e a marca Vela deste site pertencem ao seu titular. Apple, Apple Watch, App Store e HealthKit são marcas da Apple Inc."]),
      ("Responsabilidade", ["A Vela é uma app de bem-estar, não um dispositivo médico, e não faz diagnósticos. A informação da app e deste site não substitui o conselho de um profissional de saúde."]),
      ("Lei aplicável", ["Este aviso legal rege-se pela lei espanhola."]),
    ],
  },
  "cs": {
    "footer": "Právní informace", "title": "Právní informace", "title_tag": "Vela HRV — Právní informace",
    "updated": "Poslední aktualizace: listopad 2026",
    "highlight": "V souladu se španělským zákonem 34/2002 o službách informační společnosti a elektronickém obchodu (LSSI) uvádíme údaje o provozovateli tohoto webu a aplikace Vela HRV.",
    "owner_h": "Provozovatel", "name": "Jméno", "nif": "Daňové identifikační číslo (NIF)", "address": "Adresa", "email": "E-mail", "country": "Španělsko",
    "sections": [
      ("Účel", ["Tento web představuje aplikaci Vela HRV pro Apple Watch a nabízí její podporu, zásady ochrany soukromí a historii verzí. Aplikace se distribuuje výhradně přes App Store společnosti Apple, který zajišťuje stahování i nákup Vela Pro."]),
      ("Duševní vlastnictví", ["Texty, obrázky, design a značka Vela na tomto webu patří jeho provozovateli. Apple, Apple Watch, App Store a HealthKit jsou ochranné známky společnosti Apple Inc."]),
      ("Odpovědnost", ["Vela je wellness aplikace, nikoli zdravotnický prostředek, a nestanovuje diagnózy. Informace v aplikaci a na tomto webu nenahrazují radu zdravotnického odborníka."]),
      ("Rozhodné právo", ["Tyto právní informace se řídí španělským právem."]),
    ],
  },
  "el": {
    "footer": "Νομικές πληροφορίες", "title": "Νομικές πληροφορίες", "title_tag": "Vela HRV — Νομικές πληροφορίες",
    "updated": "Τελευταία ενημέρωση: Νοέμβριος 2026",
    "highlight": "Σύμφωνα με τον ισπανικό νόμο 34/2002 για τις υπηρεσίες της κοινωνίας της πληροφορίας και το ηλεκτρονικό εμπόριο (LSSI), αυτά είναι τα στοιχεία του κατόχου αυτού του ιστότοπου και της εφαρμογής Vela HRV.",
    "owner_h": "Κάτοχος", "name": "Όνομα", "nif": "Αριθμός φορολογικού μητρώου (NIF)", "address": "Διεύθυνση", "email": "Email", "country": "Ισπανία",
    "sections": [
      ("Σκοπός", ["Αυτός ο ιστότοπος παρουσιάζει την εφαρμογή Vela HRV για Apple Watch και προσφέρει την υποστήριξή της, την πολιτική απορρήτου και το ιστορικό εκδόσεων. Η εφαρμογή διανέμεται αποκλειστικά μέσω του App Store της Apple, που διαχειρίζεται τις λήψεις και την αγορά του Vela Pro."]),
      ("Πνευματική ιδιοκτησία", ["Τα κείμενα, οι εικόνες, ο σχεδιασμός και το σήμα Vela αυτού του ιστότοπου ανήκουν στον κάτοχό του. Τα Apple, Apple Watch, App Store και HealthKit είναι εμπορικά σήματα της Apple Inc."]),
      ("Ευθύνη", ["Το Vela είναι εφαρμογή ευεξίας, όχι ιατροτεχνολογικό προϊόν, και δεν κάνει διαγνώσεις. Οι πληροφορίες της εφαρμογής και αυτού του ιστότοπου δεν αντικαθιστούν τη συμβουλή επαγγελματία υγείας."]),
      ("Εφαρμοστέο δίκαιο", ["Οι παρούσες νομικές πληροφορίες διέπονται από το ισπανικό δίκαιο."]),
    ],
  },
  "ja": {
    "footer": "法的情報", "title": "法的情報", "title_tag": "Vela HRV — 法的情報",
    "updated": "最終更新：2026年11月",
    "highlight": "スペインの情報社会サービスおよび電子商取引に関する法律（Ley 34/2002、LSSI）に基づき、本サイトおよびアプリ Vela HRV の運営者情報を記載します。",
    "owner_h": "運営者", "name": "氏名", "nif": "納税者番号（NIF）", "address": "住所", "email": "メール", "country": "スペイン",
    "sections": [
      ("目的", ["本サイトは Apple Watch 用アプリ Vela HRV を紹介し、サポート、プライバシーポリシー、バージョン履歴を提供します。アプリは Apple の App Store のみで配信され、ダウンロードと Vela Pro の購入は App Store が処理します。"]),
      ("知的財産", ["本サイトの文章、画像、デザイン、および Vela のブランドは運営者に帰属します。Apple、Apple Watch、App Store、HealthKit は Apple Inc. の商標です。"]),
      ("免責", ["Vela はウェルネスアプリであり、医療機器ではなく、診断を行うものではありません。アプリおよび本サイトの情報は、医療専門家の助言に代わるものではありません。"]),
      ("準拠法", ["本法的情報はスペイン法に準拠します。"]),
    ],
  },
}

def render_legal(code, t):
    g = LEGAL[code]
    rows = [(g["name"], OWNER["name"]), (g["nif"], OWNER["nif"]),
            (g["address"], f'{OWNER["address"]}, {g["country"]}'),
            (g["email"], f'<a class="contact-link" href="mailto:{MAIL}">{MAIL}</a>')]
    owner = "".join(f"<p><strong>{k}:</strong> {v}</p>" for k, v in rows)
    sections = "\n".join(
        f"""    <div class="fade-in">
      <section>
        <h2>{h}</h2>
        {"".join(f'<p>{x}</p>' for x in ps)}
      </section>
    </div>"""
        for h, ps in g["sections"])
    return HEAD.format(lang=code, title=g["title_tag"], css=SUB_CSS,
                       seo=seo_head(code, "legal", g["title_tag"], g["highlight"])) + f"""<body>
  <div class="container">
    <header>
      <a class="back-link" href="{path_for(code, 'landing')}">{t['back_home']}</a>
      <h1 class="page-title">{g['title']}</h1>
      <p class="page-meta">{g['updated']}</p>
    </header>

    <div class="highlight-card fade-in">
      <p>{g['highlight']}</p>
    </div>

    <div class="divider"></div>

    <div class="fade-in">
      <section>
        <h2>{g['owner_h']}</h2>
        {owner}
      </section>
    </div>
{sections}

{footer(t, 'legal', code)}
  </div>
</body>
</html>
"""

def render_sitemap() -> str:
    """One <url> per locale x page, each carrying the full hreflang alternate
    cluster (+ x-default) so crawlers can resolve the whole translation set
    from a single sitemap entry, per Google's hreflang-in-sitemap format."""
    urls = []
    for page in PAGES:
        for code in ORDER:
            alternates = "\n".join(
                f'    <xhtml:link rel="alternate" hreflang="{HREFLANG_TAG[c]}" href="{abs_url(c, page)}"/>'
                for c in ORDER)
            alternates += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{abs_url(DEFAULT_LOCALE, page)}"/>'
            urls.append(f"""  <url>
    <loc>{abs_url(code, page)}</loc>
    <lastmod>{BUILD_DATE}</lastmod>
{alternates}
  </url>""")
    body = "\n".join(urls)
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:xhtml="http://www.w3.org/1999/xhtml">
{body}
</urlset>
'''

def render_robots() -> str:
    return f"""User-agent: *
Allow: /

Sitemap: {SITE_URL}/sitemap.xml
"""

def main():
    print("Generando páginas del sitio (12 idiomas x 6 páginas):")
    for code in ORDER:
        t = L[code]
        write(out_path(code, "landing"), render_landing(code, t))
        write(out_path(code, "support"), render_support(code, t))
        write(out_path(code, "privacy"), render_privacy(code, t))
        write(out_path(code, "accessibility"), render_a11y(code, t))
        write(out_path(code, "changelog"), render_changelog(code, t))
        write(out_path(code, "legal"), render_legal(code, t))
    write(SITE / "sitemap.xml", render_sitemap())
    write(SITE / "robots.txt", render_robots())

if __name__ == "__main__":
    main()
