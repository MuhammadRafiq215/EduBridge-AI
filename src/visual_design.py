"""EduBridge's shared visual identity: editorial clarity with a vivid learning-studio accent."""
from __future__ import annotations

import streamlit as st


def apply_visual_identity() -> None:
    """Apply the shared responsive visual system after each page's base styles."""
    st.markdown(
        """
        <style>
        :root {
          --eb-ink: #10182d;
          --eb-muted: #68748b;
          --eb-paper: #f7f8fb;
          --eb-surface: #ffffff;
          --eb-line: #e5e9f1;
          --eb-blue: #4357f5;
          --eb-cyan: #31c5c8;
          --eb-lime: #d7f36a;
          --eb-coral: #ff927b;
        }
        html, body, [class*="css"] { font-family: Inter, "DM Sans", sans-serif; }
        .stApp {
          background:
            radial-gradient(ellipse at 92% 0%, rgba(67,87,245,.085), transparent 27%),
            radial-gradient(ellipse at 0% 72%, rgba(49,197,200,.055), transparent 24%),
            var(--eb-paper) !important;
          color: var(--eb-ink);
        }
        .main .block-container {
          max-width: 1380px !important;
          padding: clamp(1rem, 3vw, 2.6rem) clamp(.85rem, 3.5vw, 3.2rem) 3.5rem !important;
        }
        h1, h2, h3, h4 {
          color: var(--eb-ink) !important;
          letter-spacing: -.045em !important;
          font-family: "Space Grotesk", Inter, sans-serif !important;
        }
        h1 { font-size: clamp(2rem, 4.2vw, 3.25rem) !important; line-height: 1.04 !important; }
        h2 { font-size: clamp(1.45rem, 2.6vw, 2rem) !important; }
        p, li { line-height: 1.68; }
        header[data-testid="stHeader"] { background: rgba(247,248,251,.82) !important; }
        /* Remove Streamlit's generated multipage list; EduBridge owns one consistent navigation. */
        section[data-testid="stSidebar"] [data-testid="stSidebarNav"] { display: none !important; }
        section[data-testid="stSidebar"] {
          background: #111a32 !important;
          border-right: 1px solid rgba(255,255,255,.08) !important;
        }
        section[data-testid="stSidebar"] > div {
          height: 100vh;
          overflow-y: auto !important;
          scrollbar-width: thin;
          scrollbar-color: rgba(255,255,255,.25) transparent;
        }
        section[data-testid="stSidebar"] * { color: #f5f7ff; }
        section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color: #aeb9d2 !important; }
        section[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,.13) !important; }
        section[data-testid="stSidebar"] [data-testid="stRadio"] label {
          display:flex !important; align-items:center !important; gap:10px !important;
          min-height:44px; padding:10px 12px !important; border-radius:12px !important;
          font-weight:620 !important; transition:background .16s ease,border-color .16s ease;
        }
        /* Make the two primary navigation destinations easier to read at a glance. */
        section[data-testid="stSidebar"] [data-testid="stRadio"] label {
          min-height: 49px !important;
          padding: 12px 13px !important;
        }
        section[data-testid="stSidebar"] [data-testid="stRadio"] label p {
          font-size: 15.5px !important;
          line-height: 1.32 !important;
          font-weight: 680 !important;
          letter-spacing: .005em;
        }
        section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) p {
          font-weight: 760 !important;
        }
        section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
          background:rgba(255,255,255,.09) !important;
        }
        section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
          background:linear-gradient(105deg,#4a5cf4,#267f9d) !important;
          border:1px solid rgba(255,255,255,.14) !important;
          color:#fff !important; box-shadow:0 8px 22px rgba(45,75,210,.22);
        }
        section[data-testid="stSidebar"] [data-testid="stButton"] button,
        section[data-testid="stSidebar"] [data-testid="stPageLink"] a {
          min-height: 43px;
          border: 1px solid transparent !important;
          border-radius: 12px !important;
          background: transparent !important;
          color: #dbe3f6 !important;
          font-weight: 620 !important;
          text-align: left !important;
          transition: background .16s ease, border-color .16s ease, transform .16s ease;
        }
        section[data-testid="stSidebar"] [data-testid="stButton"] button:hover,
        section[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover {
          background: rgba(255,255,255,.09) !important;
          border-color: rgba(255,255,255,.1) !important;
        }
        section[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"] {
          background: linear-gradient(105deg, #4a5cf4, #267f9d) !important;
          border-color: rgba(255,255,255,.14) !important;
          color: white !important;
          box-shadow: 0 8px 22px rgba(45,75,210,.22);
        }
        .eb-sidebar-brand { padding: 10px 0 13px; }
        .eb-sidebar-mark {
          border-radius: 14px !important;
          background: linear-gradient(140deg, #5265ff, #27b9c4) !important;
          box-shadow: 0 8px 22px rgba(49,115,220,.28);
        }
        .eb-sidebar-section {
          color: var(--eb-lime) !important;
          font-size: 10px !important;
          font-weight: 850 !important;
          letter-spacing: 1.6px !important;
        }
        .top-brand-strip {
          border: 1px solid var(--eb-line) !important;
          border-radius: 14px !important;
          background: rgba(255,255,255,.82) !important;
          box-shadow: 0 5px 18px rgba(18,31,61,.035) !important;
          color: var(--eb-ink) !important;
          padding: 7px 12px !important;
        }
        .hero {
          border-radius: 26px !important;
          background: linear-gradient(112deg, #111a32 0%, #25356c 57%, #4357f5 100%) !important;
          box-shadow: 0 24px 58px rgba(26,43,97,.16) !important;
          border: 1px solid rgba(255,255,255,.12);
        }
        .hero .eyebrow { color: var(--eb-lime) !important; }
        .hero h1 { color: #fff !important; }
        .hero p { color: #e2e9ff !important; }
        .dash-card, .welcome-loop-card, .pathway-tile, .week-day,
        div[data-testid="stMetric"], div[data-testid="stForm"] {
          background: var(--eb-surface) !important;
          border: 1px solid var(--eb-line) !important;
          border-radius: 18px !important;
          box-shadow: 0 8px 26px rgba(19,32,62,.045) !important;
        }
        .dash-card:hover, .pathway-tile:hover, .week-day:hover {
          border-color: #c9d1ff !important;
          box-shadow: 0 15px 34px rgba(39,58,120,.09) !important;
        }
        .dash-card:before { background: linear-gradient(180deg,var(--eb-blue),var(--eb-cyan),var(--eb-lime)) !important; }
        .dash-card .card-icon, .welcome-loop-card span {
          background: #eef1ff !important;
          color: var(--eb-blue) !important;
        }
        .dash-kicker { color: var(--eb-blue) !important; }
        .dash-heading { color: var(--eb-ink) !important; }
        .dash-subheading { color: var(--eb-muted) !important; }
        div[data-testid="stMetric"] { min-height: 108px; padding: 17px !important; }
        div[data-testid="stMetricLabel"] p { color: var(--eb-muted) !important; }
        div[data-testid="stMetricValue"] { color: var(--eb-ink) !important; font-variant-numeric: tabular-nums; }
        .stButton button, .stDownloadButton button, .stLinkButton a,
        .stFormSubmitButton button {
          min-height: 44px;
          border-radius: 12px !important;
          font-weight: 700 !important;
          transition: transform .16s ease, box-shadow .16s ease, border-color .16s ease;
        }
        .stButton button[kind="primary"], .stFormSubmitButton button[kind="primary"] {
          background: linear-gradient(105deg,#4357f5,#287f9e) !important;
          border: 0 !important;
          color: #fff !important;
          box-shadow: 0 8px 20px rgba(67,87,245,.2);
        }
        .stButton button:hover, .stDownloadButton button:hover, .stLinkButton a:hover {
          transform: translateY(-1px);
          box-shadow: 0 10px 24px rgba(19,32,62,.1);
        }
        div[data-testid="stAlert"] { border-radius: 14px !important; }
        section[data-testid="stSidebar"] [data-testid="stAlert"] {
          background:#eaf1ff !important; border:1px solid #d4def8 !important;
        }
        section[data-testid="stSidebar"] [data-testid="stAlert"] * {
          color:#263653 !important; opacity:1 !important;
        }
        section[data-testid="stSidebar"] [data-testid="stAlert"] svg {
          fill:#4357f5 !important;
        }
        .stApp [data-testid="stImage"] img {
          border-radius:18px !important;
          box-shadow:0 14px 34px rgba(19,32,62,.10) !important;
        }
        .eb-about-kicker {
          display:inline-flex; padding:7px 11px; border-radius:999px;
          background:#eeedff; color:#4b4cce; font-size:10px;
          font-weight:850; letter-spacing:1.35px; text-transform:uppercase;
        }
        .eb-about-panel {
          padding:22px 23px; border:1px solid #e0e6f2; border-radius:20px;
          background:linear-gradient(145deg,#fff 0%,#f6f8ff 70%,#eefbf8 100%);
          box-shadow:0 12px 32px rgba(20,33,61,.055);
        }
        .eb-about-panel h3 { margin-top:0 !important; }
        .eb-about-panel p { color:#586780; line-height:1.72; }
        .eb-about-quote {
          padding:24px 26px; border-radius:22px; color:#fff;
          background:linear-gradient(110deg,#172344,#4145a6 58%,#087f88);
          box-shadow:0 18px 42px rgba(35,46,110,.16);
        }
        .eb-about-quote strong { color:#e4f69a; font-size:12px; letter-spacing:1.4px; }
        .eb-about-quote p { color:#f0f3ff; font-size:clamp(17px,2vw,22px); line-height:1.6; margin:10px 0 0; }
        .eb-about-section { margin:28px 0 13px; }
        .eb-about-section p { color:#65718a; }

        div[data-testid="stChatMessage"] {
          border: 1px solid var(--eb-line) !important;
          border-radius: 18px !important;
          background: #fff !important;
          box-shadow: 0 6px 20px rgba(19,32,62,.035);
        }
        div[data-testid="stChatInput"] {
          border: 1px solid #cfd6eb !important;
          border-radius: 18px !important;
          box-shadow: 0 8px 26px rgba(19,32,62,.06) !important;
        }
        input:focus-visible, textarea:focus-visible, button:focus-visible, a:focus-visible {
          outline: 3px solid rgba(49,197,200,.7) !important;
          outline-offset: 2px !important;
        }
        @media (max-width: 800px) {
          .main .block-container { padding: .9rem .8rem 2rem !important; }
          .hero { padding: 23px 21px !important; border-radius: 20px !important; }
          .hero h1 { font-size: clamp(1.8rem, 7vw, 2.35rem) !important; }
          .dash-card, .welcome-loop-card { padding: 16px !important; }
          section[data-testid="stSidebar"] > div { padding-top: .5rem; }
        }
        @media (prefers-reduced-motion: reduce) {
          *, *::before, *::after { transition-duration: .01ms !important; animation-duration: .01ms !important; }
        }
        
        /* Phase 24: a calmer, more tactile learning-studio surface. */
        .stApp {
          background:
            radial-gradient(ellipse at 82% 2%, rgba(99,102,241,.12), transparent 30%),
            radial-gradient(ellipse at 8% 42%, rgba(45,212,191,.08), transparent 26%),
            linear-gradient(180deg,#f8f9ff 0%,#f4f6fb 52%,#f8fafc 100%) !important;
        }
        .main .block-container { max-width: 1460px !important; }
        .stApp [data-testid="stVerticalBlockBorderWrapper"] {
          border-radius: 18px !important;
          border-color: #e5e9f3 !important;
        }
        .stApp [data-testid="stExpander"] {
          border: 1px solid #e4e8f2 !important;
          border-radius: 15px !important;
          background: rgba(255,255,255,.82) !important;
          overflow: hidden;
        }
        .stApp [data-testid="stExpander"] summary {
          font-weight: 700 !important;
          min-height: 44px;
        }
        .stApp [data-testid="stTextInput"] input,
        .stApp [data-testid="stTextArea"] textarea,
        .stApp [data-testid="stNumberInput"] input {
          border-radius: 12px !important;
          background: #fff !important;
        }
        .stApp [data-testid="stSelectbox"] [role="combobox"] {
          border-radius: 12px !important;
        }
        .stApp [data-testid="stChatInput"] textarea {
          min-height: 54px !important;
        }
        .stApp [data-testid="stChatMessage"] {
          border-radius: 18px !important;
          border: 1px solid #e5e9f3 !important;
          box-shadow: 0 8px 24px rgba(17,26,50,.045) !important;
        }
        .stApp .eb-nav-hero, .stApp .eb-ai-hero {
          position: relative;
          isolation: isolate;
          overflow: hidden;
          box-shadow: 0 24px 60px rgba(32,44,104,.17) !important;
        }
        .stApp .eb-nav-hero:after {
          content: "";
          position: absolute;
          z-index: -1;
          width: 250px; height: 250px;
          right: -65px; top: -155px;
          border: 1px solid rgba(255,255,255,.24);
          border-radius: 50%;
          box-shadow: 0 0 0 28px rgba(255,255,255,.045),0 0 0 58px rgba(255,255,255,.025);
        }
        .stApp .eb-nav-step {
          transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease;
          box-shadow: 0 8px 24px rgba(17,26,50,.045);
        }
        .stApp .eb-nav-step:hover {
          transform: translateY(-2px);
          border-color: #cbd3ff !important;
          box-shadow: 0 14px 32px rgba(48,61,125,.09);
        }
        @media (max-width: 700px) {
          .stApp .eb-nav-hero { padding: 21px 19px !important; border-radius: 19px !important; }
          .stApp .eb-nav-step { padding: 15px !important; }
          .stApp [data-testid="stHorizontalBlock"] { gap: .65rem !important; }
        }
        @media (prefers-reduced-motion: reduce) {
          .stApp .eb-nav-step { transition: none !important; }
        }

        /* AI Teacher receives the same signature system without changing provider behaviour. */
        .stApp .eb-ai-hero {
          border-radius: 24px !important;
          background: linear-gradient(112deg,#111a32 0%,#25356c 58%,#4357f5 100%) !important;
          box-shadow: 0 22px 54px rgba(26,43,97,.16) !important;
        }
        .stApp .eb-ai-hero h1 { color: #fff !important; }
        .stApp .eb-ai-pill {
          border-color: rgba(255,255,255,.22) !important;
          background: rgba(255,255,255,.12) !important;
          border-radius: 10px !important;
        }
        .stApp .eb-ai-note {
          background: #eef4ff !important;
          border: 1px solid #dbe5fb !important;
          border-radius: 15px !important;
          color: #34435f !important;
        }
        .stApp .eb-ai-prompt {
          border: 1px solid var(--eb-line) !important;
          border-radius: 16px !important;
          background: #fff !important;
          box-shadow: 0 8px 24px rgba(19,32,62,.045) !important;
        }

        /* Phase 25 — vivid learning studio, tuned for clarity and access. */
        :root {
          --eb-ink: #14213d; --eb-muted: #586780; --eb-paper: #f5f7fc;
          --eb-surface: #ffffff; --eb-line: #dfe6f2; --eb-blue: #4658f5;
          --eb-teal: #16a99f; --eb-coral: #f47c62; --eb-gold: #e5a92d;
          --eb-lilac: #eeeaff;
        }
        .stApp {
          background:
            radial-gradient(ellipse at 88% 1%, rgba(70,88,245,.13), transparent 28%),
            radial-gradient(ellipse at 4% 38%, rgba(22,169,159,.10), transparent 25%),
            radial-gradient(ellipse at 80% 76%, rgba(244,124,98,.055), transparent 24%),
            linear-gradient(180deg,#f8f9ff 0%,#f2f6fb 55%,#f8fafc 100%) !important;
        }
        .eb-nav-hero, .eb-ai-hero, .hero, .pathway-banner {
          border: 1px solid rgba(255,255,255,.18) !important;
          background: linear-gradient(112deg,#14213d 0%,#3943a8 54%,#087f88 100%) !important;
          box-shadow: 0 24px 58px rgba(28,45,102,.18) !important;
        }
        .eb-nav-step, .eb-ai-prompt, .dash-card, .pathway-tile, .week-day,
        div[data-testid="stMetric"], div[data-testid="stForm"] {
          border-color: var(--eb-line) !important;
          box-shadow: 0 10px 28px rgba(20,33,61,.055) !important;
        }
        .eb-nav-step.primary {
          background: linear-gradient(120deg,#f0eeff 0%,#fff 72%,#e9fbf8 100%) !important;
          border-color: #d5d4ff !important;
        }
        .eb-nav-label, .dash-kicker, .dash-card .card-meta { color: #4b4cce !important; }
        .stButton button[kind="primary"], .stFormSubmitButton button[kind="primary"] {
          background: linear-gradient(105deg,#4658f5 0%,#6651d9 52%,#138e98 100%) !important;
          box-shadow: 0 9px 22px rgba(70,88,245,.22) !important;
        }
        .stProgress > div > div > div > div { background: linear-gradient(90deg,#4658f5,#16a99f,#e5b54b) !important; }
        .stApp [data-testid="stSelectbox"] [role="combobox"],
        .stApp [data-testid="stMultiSelect"] [role="combobox"],
        .stApp [data-testid="stTextInput"] input,
        .stApp [data-testid="stTextArea"] textarea {
          min-height: 44px; border-radius: 13px !important; border-color: #d8e0ef !important;
        }
        .stApp button, .stApp a, .stApp input, .stApp textarea, .stApp [role="combobox"] { scroll-margin-block: 90px; }
        .stApp button:focus-visible, .stApp a:focus-visible, .stApp input:focus-visible,
        .stApp textarea:focus-visible, .stApp [role="combobox"]:focus-visible {
          outline: 3px solid rgba(22,169,159,.8) !important; outline-offset: 3px !important;
        }
        @media (max-width: 700px) {
          .main .block-container { padding: .75rem .7rem 1.6rem !important; }
          .eb-nav-hero, .eb-ai-hero, .hero, .pathway-banner {
            border-radius: 18px !important; padding: 20px 18px !important;
          }
          .eb-nav-step { border-radius: 15px !important; padding: 14px !important; }
          .stApp [data-testid="stHorizontalBlock"] { gap: .55rem !important; }
          .stApp [data-testid="stMetric"] { padding: 12px !important; min-height: 92px; }
          .stApp [data-testid="stMetricValue"] { font-size: 1.35rem !important; }
          .stApp [data-testid="stChatMessage"] { padding: 10px !important; }
        }
        @media (max-width: 420px) {
          .stApp [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; }
          .stApp [data-testid="stHorizontalBlock"] > [data-testid="column"] { min-width: min(100%,145px) !important; }
        }
        @media (prefers-reduced-motion: reduce) {
          .stApp *, .stApp *::before, .stApp *::after {
            scroll-behavior: auto !important; animation-duration: .01ms !important;
            transition-duration: .01ms !important;
          }
        }

        /* Phase 31 — premium learning studio: immersive imagery, purposeful motion and calmer hierarchy. */
        .stApp {
          background:
            radial-gradient(ellipse at 88% 4%, rgba(79,92,246,.12), transparent 27%),
            radial-gradient(ellipse at 4% 48%, rgba(20,169,159,.09), transparent 25%),
            linear-gradient(180deg,#f7f8fc 0%,#f1f5fa 58%,#f8fafc 100%) !important;
        }
        .hero, .eb-ai-hero, .eb-nav-hero, .pathway-banner {
          position: relative !important;
          isolation: isolate !important;
          overflow: hidden !important;
          background-image:
            linear-gradient(105deg,rgba(12,22,48,.96) 0%,rgba(25,39,91,.88) 54%,rgba(16,116,128,.62) 100%),
            url("https://images.unsplash.com/photo-1524995997946-a1c2e315a42f?auto=format&fit=crop&w=2000&q=85") !important;
          background-position: center, center 46% !important;
          background-size: cover !important;
          border: 1px solid rgba(255,255,255,.2) !important;
          box-shadow: 0 26px 68px rgba(18,31,74,.2) !important;
        }
        .hero:before, .eb-ai-hero:before, .eb-nav-hero:before, .pathway-banner:before {
          content: "";
          position: absolute; inset: 0; z-index: -1; pointer-events: none;
          background:
            radial-gradient(circle at 82% 28%,rgba(117,231,220,.24),transparent 24%),
            linear-gradient(90deg,transparent 42%,rgba(255,255,255,.045) 100%);
          animation: ebAtmosphere 11s ease-in-out infinite alternate;
        }
        .hero:after {
          content: ""; position:absolute; z-index:-1; width:310px; height:310px;
          right:5%; top:-190px; border:1px solid rgba(255,255,255,.25);
          border-radius:50%; box-shadow:0 0 0 28px rgba(255,255,255,.045),0 0 0 62px rgba(255,255,255,.025);
          animation: ebOrbit 22s linear infinite;
        }
        .hero h1, .eb-ai-hero h1, .eb-nav-hero h2, .pathway-banner h2 {
          text-wrap: balance; text-shadow: 0 2px 24px rgba(0,0,0,.16);
        }
        .hero p, .eb-ai-hero p, .eb-nav-hero p, .pathway-banner p {
          max-width: 68ch; text-wrap: pretty;
        }
        .dash-card, .welcome-loop-card, .pathway-tile, .week-day,
        .eb-loop-card, .eb-nav-step, div[data-testid="stMetric"],
        div[data-testid="stForm"], .stApp [data-testid="stExpander"] {
          transition: transform .24s cubic-bezier(.2,.75,.25,1),
                      box-shadow .24s ease,border-color .24s ease !important;
        }
        .dash-card:hover, .welcome-loop-card:hover, .pathway-tile:hover,
        .week-day:hover, .eb-loop-card:hover, .eb-nav-step:hover {
          transform: translateY(-5px) !important;
          border-color: rgba(77,91,230,.3) !important;
          box-shadow: 0 20px 42px rgba(27,43,91,.11) !important;
        }
        .stButton button, .stDownloadButton button, .stLinkButton a,
        .stFormSubmitButton button {
          position: relative; overflow: hidden;
          transition: transform .2s ease, box-shadow .2s ease, filter .2s ease !important;
        }
        .stButton button:active, .stDownloadButton button:active { transform: scale(.985) !important; }
        .stButton button[kind="primary"]:hover, .stFormSubmitButton button[kind="primary"]:hover {
          filter: saturate(1.12) brightness(1.04);
          box-shadow: 0 13px 30px rgba(70,88,245,.28) !important;
        }
        .top-brand-strip { backdrop-filter: blur(16px); }
        .stApp [data-testid="stChatInput"] {
          border: 1px solid rgba(75,91,160,.24) !important;
          box-shadow: 0 12px 34px rgba(23,39,82,.08) !important;
        }
        @keyframes ebAtmosphere { from { opacity:.55; transform:translate3d(-1%,0,0); } to { opacity:1; transform:translate3d(1%,0,0); } }
        @keyframes ebOrbit { to { transform:rotate(360deg); } }
        @keyframes ebFloat { 0%,100% { transform:translateY(0); } 50% { transform:translateY(-7px); } }
        .hero-art { animation: ebFloat 6s ease-in-out infinite; }
        @media (max-width: 700px) {
          .hero, .eb-ai-hero, .eb-nav-hero, .pathway-banner {
            background-position:center, 58% center !important;
          }
          .hero:after { right:-135px; }
        }
        @media (prefers-reduced-motion: reduce) {
          .hero-art, .hero:after, .hero:before, .eb-ai-hero:before,
          .eb-nav-hero:before, .pathway-banner:before {
            animation:none !important;
          }
          .dash-card, .welcome-loop-card, .pathway-tile, .week-day,
          .eb-loop-card, .eb-nav-step, .stButton button {
            transition:none !important;
          }
          .dash-card:hover, .welcome-loop-card:hover, .pathway-tile:hover,
          .week-day:hover, .eb-loop-card:hover, .eb-nav-step:hover {
            transform:none !important;
          }
        }


        /* Phase 32 — dashboard hierarchy and research-grade data presentation. */
        .dash-kicker {
          display:inline-flex;align-items:center;gap:8px;padding:7px 11px;
          border-radius:999px;background:#eeefff;border:1px solid #dfe0ff;
          color:#4d55c9 !important;font-size:10px !important;letter-spacing:1.45px;
        }
        .dash-heading {
          font-size:clamp(27px,3.4vw,40px) !important;line-height:1.08 !important;
          letter-spacing:-.055em !important;color:#15213d !important;
          text-wrap:balance;
        }
        .dash-subheading {
          max-width:760px;color:#63718a !important;font-size:14px !important;
          line-height:1.75 !important;
        }
        .dash-divider {
          height:1px !important;margin:30px 0 !important;
          background:linear-gradient(90deg,rgba(78,91,224,.25),#e5eaf2 58%,transparent) !important;
        }
        .dash-card {
          position:relative;isolation:isolate;overflow:hidden;
          min-height:164px;padding:22px !important;
          background:linear-gradient(145deg,#fff 0%,#fbfcff 100%) !important;
          border:1px solid #e2e8f2 !important;border-radius:21px !important;
          box-shadow:0 9px 28px rgba(18,31,61,.045) !important;
        }
        .dash-card:before {
          content:"";position:absolute;left:0;top:20px;bottom:20px;width:3px;
          border-radius:0 5px 5px 0;
          background:linear-gradient(180deg,#5965e8,#20b7b0) !important;
        }
        .dash-card:after {
          content:"";position:absolute;right:-62px;bottom:-75px;width:160px;height:160px;
          border-radius:50%;background:radial-gradient(circle,rgba(85,100,230,.10),transparent 70%);
          z-index:-1;pointer-events:none;
        }
        .dash-card .card-icon {
          width:44px !important;height:44px !important;border-radius:15px !important;
          background:linear-gradient(145deg,#eef0ff,#e8faf8) !important;
          color:#4c5bd3 !important;box-shadow:inset 0 0 0 1px rgba(81,96,207,.07);
        }
        .dash-card h3 {font-size:18px !important;color:#172440 !important;letter-spacing:-.035em !important}
        .dash-card p {color:#66738b !important;font-size:13px !important;line-height:1.7 !important}
        .dash-card .card-meta {background:#f0f2ff !important;color:#4c58c9 !important}
        .dash-band {
          position:relative;overflow:hidden;border-radius:22px !important;padding:23px 25px !important;
          background:linear-gradient(110deg,#eef0ff 0%,#eaf8f7 100%) !important;
          border:1px solid #dfe7f3 !important;
        }
        .dash-band:after {
          content:"";position:absolute;right:-50px;top:-100px;width:220px;height:220px;
          border:1px solid rgba(71,91,190,.15);border-radius:50%;
          box-shadow:0 0 0 24px rgba(71,91,190,.035),0 0 0 50px rgba(71,91,190,.025);
        }
        div[data-testid="stMetric"] {
          position:relative;overflow:hidden;border-radius:19px !important;
          border:1px solid #e2e8f2 !important;
          background:linear-gradient(145deg,#fff,#f8faff) !important;
          box-shadow:0 8px 24px rgba(18,31,61,.045) !important;
        }
        div[data-testid="stMetric"]:after {
          content:"";position:absolute;right:-28px;top:-42px;width:90px;height:90px;
          border-radius:50%;background:radial-gradient(circle,rgba(82,101,225,.12),transparent 72%);
          pointer-events:none;
        }
        div[data-testid="stMetricLabel"] p {
          color:#66738b !important;font-size:10px !important;letter-spacing:1.1px !important;
          font-weight:800 !important;text-transform:uppercase;
        }
        div[data-testid="stMetricValue"] {
          color:#182542 !important;font-size:clamp(22px,2.2vw,30px) !important;
          letter-spacing:-.04em;font-weight:750 !important;
        }
        .stPlotlyChart {border:1px solid #e5eaf3;border-radius:19px;padding:9px;background:rgba(255,255,255,.7)}
        .stApp [data-testid="stVerticalBlockBorderWrapper"] {
          background:rgba(255,255,255,.82) !important;
          border-color:#e4eaf3 !important;border-radius:18px !important;
        }
        @media(max-width:700px){
          .dash-card{min-height:0;padding:17px !important}
          .dash-divider{margin:22px 0 !important}
          .dash-band{padding:18px !important}
          div[data-testid="stMetric"]{min-height:90px !important;padding:12px !important}
        }


        /* Phase 33 — cohesive micro-interactions across every workspace. */
        .stApp [data-testid="stVerticalBlockBorderWrapper"],
        .stApp div[data-testid="stMetric"],
        .stApp .dash-card, .stApp .pathway-tile, .stApp .week-day,
        .stApp .section-card, .stApp .eb-nav-step, .stApp .eb-ai-prompt {
          transition: transform .22s ease, box-shadow .22s ease, border-color .22s ease, background .22s ease;
        }
        .stApp [data-testid="stVerticalBlockBorderWrapper"]:hover,
        .stApp div[data-testid="stMetric"]:hover,
        .stApp .dash-card:hover, .stApp .pathway-tile:hover,
        .stApp .week-day:hover, .stApp .section-card:hover,
        .stApp .eb-ai-prompt:hover {
          transform: translateY(-2px);
          border-color: rgba(91,105,224,.34) !important;
          box-shadow: 0 15px 34px rgba(23,39,82,.085) !important;
        }
        .stApp .stTabs [data-baseweb="tab"] {
          border-radius: 11px 11px 8px 8px;
          transition: color .18s ease, background .18s ease, transform .18s ease;
        }
        .stApp .stTabs [data-baseweb="tab"]:hover {
          background: rgba(78,94,220,.075);
          transform: translateY(-1px);
        }
        .stApp .stTabs [aria-selected="true"] {
          background: linear-gradient(110deg,rgba(75,91,230,.10),rgba(25,177,167,.08));
        }
        .stApp [data-testid="stExpander"] {
          transition: border-color .2s ease, box-shadow .2s ease;
        }
        .stApp [data-testid="stExpander"]:hover {
          border-color: rgba(91,105,224,.32) !important;
          box-shadow: 0 9px 25px rgba(23,39,82,.055);
        }
        .stApp .stProgress > div > div > div > div {
          background-size: 200% 100%;
          animation: ebProgressShimmer 4.5s ease-in-out infinite;
        }
        @keyframes ebProgressShimmer {
          0%,100% { background-position: 0% 50%; }
          50% { background-position: 100% 50%; }
        }
        .stApp [data-testid="stDataFrame"], .stApp .stPlotlyChart {
          transition: box-shadow .22s ease, border-color .22s ease;
        }
        .stApp [data-testid="stDataFrame"]:hover, .stApp .stPlotlyChart:hover {
          box-shadow: 0 12px 28px rgba(23,39,82,.07);
          border-color: #cbd5ee;
        }
        @media (max-width: 700px) {
          .stApp [data-testid="stVerticalBlockBorderWrapper"]:hover,
          .stApp div[data-testid="stMetric"]:hover,
          .stApp .dash-card:hover, .stApp .pathway-tile:hover,
          .stApp .week-day:hover, .stApp .section-card:hover,
          .stApp .eb-ai-prompt:hover { transform:none; }
        }
        @media (prefers-reduced-motion: reduce) {
          .stApp *, .stApp *::before, .stApp *::after {
            animation-duration: .01ms !important;
            animation-iteration-count: 1 !important;
            scroll-behavior: auto !important;
            transition-duration: .01ms !important;
          }
          .stApp [data-testid="stVerticalBlockBorderWrapper"]:hover,
          .stApp div[data-testid="stMetric"]:hover,
          .stApp .dash-card:hover, .stApp .pathway-tile:hover,
          .stApp .week-day:hover, .stApp .section-card:hover,
          .stApp .eb-ai-prompt:hover { transform:none !important; }
        }


        /* Subtle, low-contrast photographic atmosphere behind every workspace. */
        .stApp {
          background:
            radial-gradient(ellipse at 88% 4%,rgba(79,92,246,.11),transparent 27%),
            radial-gradient(ellipse at 4% 48%,rgba(20,169,159,.08),transparent 25%),
            radial-gradient(ellipse at 80% 76%,rgba(244,124,98,.045),transparent 24%),
            linear-gradient(rgba(247,248,252,.925),rgba(241,245,250,.925)),
            url("https://images.unsplash.com/photo-1524995997946-a1c2e315a42f?auto=format&fit=crop&w=2200&q=85") center/cover no-repeat !important;
          background-attachment:fixed,fixed,fixed,fixed,fixed !important;
        }
        .main .block-container { position:relative; }
        @media(max-width:700px) {
          .stApp {
            background-attachment:scroll,scroll,scroll,scroll,scroll !important;
          }
        }


        /* Phase 34 — tactile imagery, lively controls and clearer interaction feedback. */
        .stApp [data-testid="stImage"] { overflow:hidden; border-radius:18px; }
        .stApp [data-testid="stImage"] img {
          transition: transform .55s cubic-bezier(.2,.75,.25,1), filter .35s ease;
          transform: translateZ(0);
        }
        .stApp [data-testid="stImage"]:hover img { transform:scale(1.035); filter:saturate(1.08); }
        .eb-destination-photo,.eb-feature-photo {
          transition: transform .65s cubic-bezier(.2,.75,.25,1), filter .4s ease, background-position .5s ease;
        }
        .eb-destination:hover .eb-destination-photo { transform:scale(1.045); filter:saturate(1.13) contrast(1.025); }
        .eb-feature-story { transition:transform .25s ease, box-shadow .25s ease, border-color .25s ease; }
        .eb-feature-story:hover { transform:translateY(-3px); border-color:#cbd5ee; box-shadow:0 20px 44px rgba(20,33,61,.10); }
        .eb-feature-story:hover .eb-feature-photo { background-position:center 44%; filter:saturate(1.08); }
        .eb-rhythm-step { position:relative; overflow:hidden; }
        .eb-rhythm-step:after {
          content:"";position:absolute;left:0;right:100%;bottom:0;height:3px;
          background:linear-gradient(90deg,#4b5df0,#18aaa3);transition:right .3s ease;
        }
        .eb-rhythm-step:hover:after { right:0; }
        .stApp .stRadio [role="radiogroup"] { gap:9px; }
        .stApp .stRadio [role="radio"] {
          border:1px solid #dfe5f1;border-radius:13px;padding:9px 13px;
          background:rgba(255,255,255,.82);transition:background .18s ease,border-color .18s ease,transform .18s ease,box-shadow .18s ease;
        }
        .stApp .stRadio [role="radio"]:hover { transform:translateY(-2px);border-color:#aeb9f3;box-shadow:0 8px 20px rgba(45,60,130,.08); }
        .stApp .stRadio [role="radio"][aria-checked="true"] {
          background:linear-gradient(110deg,#eeefff,#e8faf8);border-color:#9ca9f1;
          box-shadow:inset 0 0 0 1px rgba(70,88,245,.12);
        }
        .stApp .stButton button,.stApp .stDownloadButton button,.stApp .stLinkButton a {
          overflow:hidden;isolation:isolate;
        }
        .stApp .stButton button:active,.stApp .stDownloadButton button:active { transform:scale(.985); }
        .stApp [data-testid="stExpander"] summary { transition:background .18s ease,color .18s ease; }
        .stApp [data-testid="stExpander"] summary:hover { background:rgba(70,88,245,.045); }
        .stApp [data-testid="stTab"] { transition:color .18s ease,background .18s ease; }
        .stApp a { text-underline-offset:3px; }
        .stApp a:hover { text-decoration-thickness:2px; }
        @media(max-width:700px) {
          .stApp .stRadio [role="radiogroup"] { flex-direction:column; align-items:stretch; }
          .stApp .stRadio [role="radio"] { width:100%; }
          .eb-feature-story:hover { transform:none; }
        }
        @media(prefers-reduced-motion:reduce) {
          .stApp [data-testid="stImage"] img,.eb-destination-photo,.eb-feature-photo,
          .eb-feature-story,.eb-rhythm-step:after,.stApp .stRadio [role="radio"] {
            transition:none!important;animation:none!important;
          }
          .stApp [data-testid="stImage"]:hover img,.eb-destination:hover .eb-destination-photo,
          .eb-feature-story:hover { transform:none!important; }
        }
        
        /* Signature sidebar refresh — editorial learning studio with a photo-led brand panel. */
        section[data-testid="stSidebar"] {
          background:
            radial-gradient(ellipse at 18% 0%,rgba(85,111,255,.30),transparent 35%),
            linear-gradient(180deg,#101a35 0%,#17254a 56%,#101b34 100%) !important;
          border-right:1px solid rgba(255,255,255,.09) !important;
        }
        .eb-sidebar-brand { display:block;padding:4px 0 18px; }
        .eb-sidebar-cover {
          height:88px;border-radius:17px;margin:0 0 12px;overflow:hidden;
          background:
            linear-gradient(100deg,rgba(13,22,48,.28),rgba(25,43,91,.12)),
            url("https://images.unsplash.com/photo-1523240795612-9a054b0db644?auto=format&fit=crop&w=900&q=85") center 43%/cover;
          border:1px solid rgba(255,255,255,.16);
          box-shadow:0 12px 28px rgba(0,0,0,.17);position:relative;
        }
        .eb-sidebar-cover:after { content:"";position:absolute;inset:0;background:linear-gradient(0deg,rgba(10,20,45,.28),transparent 70%); }
        .eb-sidebar-brand-row { display:flex;align-items:center;gap:10px;padding:1px 2px; }
        .eb-sidebar-mark {
          display:grid;place-items:center;flex:0 0 40px;height:40px;border-radius:13px;
          background:linear-gradient(140deg,#6878ff,#21bcb5) !important;
          color:#fff !important;font-size:13px;font-weight:900;letter-spacing:-.5px;
          box-shadow:0 8px 22px rgba(49,115,220,.34);
        }
        .eb-sidebar-brand-copy { display:flex;flex-direction:column;gap:3px;min-width:0; }
        .eb-sidebar-brand-copy strong { color:#fff;font-size:16px;letter-spacing:-.25px;line-height:1.1; }
        .eb-sidebar-brand-copy small { color:#aebddc;font-size:8px;font-weight:850;letter-spacing:1.15px;white-space:nowrap; }
        .eb-sidebar-studio { margin-left:auto;padding:5px 7px;border-radius:999px;color:#dff8a0;font-size:8px;font-weight:900;letter-spacing:1px;background:rgba(215,243,106,.10);border:1px solid rgba(215,243,106,.22); }
        .eb-sidebar-section { margin:8px 0 8px 3px;color:#9fe6df !important;font-size:9px !important;font-weight:900 !important;letter-spacing:1.65px !important;text-transform:uppercase;line-height:1.4; }
        section[data-testid="stSidebar"] [data-testid="stRadio"] > label { display:none; }
        section[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] { gap:5px; }
        section[data-testid="stSidebar"] [data-testid="stRadio"] label {
          display:flex !important;align-items:center !important;gap:10px !important;min-height:43px !important;
          padding:9px 11px !important;margin:0 !important;border:1px solid transparent !important;
          border-radius:12px !important;background:transparent !important;color:#dbe5fa !important;
          transition:background .18s ease,border-color .18s ease,transform .18s ease,box-shadow .18s ease;
        }
        section[data-testid="stSidebar"] [data-testid="stRadio"] label p { color:inherit !important;font-size:13px !important;line-height:1.3 !important;font-weight:680 !important; }
        section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background:rgba(255,255,255,.075) !important;border-color:rgba(255,255,255,.08) !important;transform:translateX(2px); }
        section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
          background:linear-gradient(105deg,rgba(91,105,255,.94),rgba(24,151,159,.88)) !important;
          border-color:rgba(255,255,255,.18) !important;box-shadow:0 9px 22px rgba(36,83,188,.24),inset 0 1px 0 rgba(255,255,255,.12);
        }
        section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) p { color:#fff !important;font-weight:820 !important; }
        section[data-testid="stSidebar"] [data-testid="stPageLink"] a {
          min-height:40px !important;padding:8px 10px !important;margin:2px 0 !important;border:1px solid transparent !important;
          border-radius:11px !important;color:#d6e1f5 !important;font-size:12px !important;font-weight:650 !important;
          transition:background .18s ease,border-color .18s ease,transform .18s ease;
        }
        section[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover { background:rgba(255,255,255,.075) !important;border-color:rgba(255,255,255,.10) !important;transform:translateX(2px); }
        section[data-testid="stSidebar"] hr { margin:13px 0 !important;border-color:rgba(222,232,255,.12) !important; }
        section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color:#aebbd5 !important; }
        section[data-testid="stSidebar"] [data-testid="stAlert"] { border-radius:12px !important; }
        section[data-testid="stSidebar"] [data-testid="stButton"] button { border-radius:11px !important;min-height:40px !important;font-size:12px !important; }
        @media(max-width:700px) { .eb-sidebar-cover{height:72px}.eb-sidebar-brand{padding-bottom:12px}section[data-testid="stSidebar"] [data-testid="stRadio"] label{min-height:42px !important;} }
        @media(prefers-reduced-motion:reduce) {
          section[data-testid="stSidebar"] [data-testid="stRadio"] label,section[data-testid="stSidebar"] [data-testid="stPageLink"] a { transition:none !important; }
          section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover,section[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover { transform:none !important; }
        }

        /* Expanded learning-studio navigation and richer workspace photography. */
        section[data-testid="stSidebar"] {
          width: 20rem !important;
          min-width: 20rem !important;
          max-width: 20rem !important;
        }
        section[data-testid="stSidebar"] > div {
          padding-left: 1rem !important;
          padding-right: 1rem !important;
        }
        .eb-sidebar-cover { height: 112px !important; border-radius: 18px !important; }
        .eb-sidebar-workspace {
          min-height: 116px; display:flex; flex-direction:column; justify-content:flex-end;
          gap:3px; margin:14px 0 8px; padding:14px 15px; border-radius:17px;
          border:1px solid rgba(255,255,255,.18); background-position:center 48%; background-size:cover;
          box-shadow:0 12px 27px rgba(0,0,0,.18); overflow:hidden;
        }
        .eb-sidebar-workspace span { font-size:23px; line-height:1.1; color:#fff; font-weight:800; }
        .eb-sidebar-workspace strong { font-size:14px; color:#fff; letter-spacing:.01em; }
        .eb-sidebar-workspace small { color:#e2e9f8; font-size:10px; line-height:1.4; }
        .eb-sidebar-brand-copy strong { font-size:16px !important; }
        .eb-sidebar-brand-copy small { letter-spacing:1.35px !important; }
        .eb-ai-story {
          display:grid; grid-template-columns:minmax(230px,.82fr) minmax(0,1.18fr);
          gap:24px; align-items:stretch; margin:14px 0 27px; padding:16px;
          border:1px solid #e1e7ef; border-radius:22px;
          background:linear-gradient(135deg,#f2f7f7 0%,#f4f4ff 100%);
          box-shadow:0 12px 30px rgba(20,33,61,.055);
        }
        .eb-ai-story-photo {
          min-height:260px; border-radius:17px; background:
            linear-gradient(0deg,rgba(13,24,48,.16),rgba(13,24,48,.02)),
            url("https://images.unsplash.com/photo-1516321318423-f06f85e504b3?auto=format&fit=crop&w=1200&q=86") center/cover;
          box-shadow:0 10px 25px rgba(20,33,61,.10);
        }
        .eb-ai-story-copy { padding:12px 10px 10px 0; }
        .eb-ai-story-copy > span { color:#5d61b8; font-size:10px; font-weight:850; letter-spacing:1.4px; }
        .eb-ai-story-copy h3 { color:#202b48 !important; font-size:clamp(21px,2.6vw,29px) !important; margin:10px 0 8px !important; }
        .eb-ai-story-copy p,.eb-ai-story-copy li { color:#5e6b82; font-size:13px; line-height:1.75; }
        .eb-ai-story-copy ul { padding-left:19px; margin:12px 0 0; }
        .eb-dashboard-photo-strip {
          display:grid; grid-template-columns:1.3fr .7fr; gap:13px; margin:15px 0 20px;
        }
        .eb-dashboard-photo-main,.eb-dashboard-photo-side {
          min-height:166px; display:flex; flex-direction:column; justify-content:flex-end; gap:7px;
          padding:20px; border-radius:19px; background-position:center; background-size:cover;
          box-shadow:0 12px 30px rgba(20,33,61,.10); overflow:hidden;
        }
        .eb-dashboard-photo-main {
          background-image:linear-gradient(90deg,rgba(13,24,48,.86),rgba(13,24,48,.12)),
            url("https://images.unsplash.com/photo-1509062522246-3755977927d7?auto=format&fit=crop&w=1400&q=84");
        }
        .eb-dashboard-photo-side {
          background-image:linear-gradient(0deg,rgba(13,24,48,.78),rgba(13,24,48,.06)),
            url("https://images.unsplash.com/photo-1498050108023-c5249f4df085?auto=format&fit=crop&w=1000&q=84");
        }
        .eb-dashboard-photo-strip span { color:#e4f3a0; font-size:10px; font-weight:850; letter-spacing:1.5px; }
        .eb-dashboard-photo-strip strong { color:#fff; max-width:480px; font-size:clamp(17px,2.4vw,24px); line-height:1.2; }
        @media(max-width:760px) {
          section[data-testid="stSidebar"] { width:18rem !important; min-width:18rem !important; max-width:18rem !important; }
          .eb-ai-story { grid-template-columns:1fr; gap:14px; }
          .eb-ai-story-photo { min-height:190px; }
          .eb-ai-story-copy { padding:3px 4px 7px; }
          .eb-dashboard-photo-strip { grid-template-columns:1fr; }
          .eb-dashboard-photo-main,.eb-dashboard-photo-side { min-height:135px; }
        }


        /* Clearer, more responsive workspace navigation states. */
        section[data-testid="stSidebar"] [data-testid="stRadio"] label {
          position:relative; overflow:hidden; cursor:pointer !important;
          border:1px solid transparent !important;
          transition:transform .18s ease,background .18s ease,border-color .18s ease,box-shadow .18s ease !important;
        }
        section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
          transform:translateX(3px);
          background:rgba(255,255,255,.105) !important;
          border-color:rgba(255,255,255,.13) !important;
        }
        section[data-testid="stSidebar"] [data-testid="stRadio"] label:focus-within {
          outline:2px solid #a9e9df !important; outline-offset:2px;
        }
        section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked):after {
          content:"";position:absolute;left:0;top:20%;bottom:20%;width:3px;border-radius:0 4px 4px 0;
          background:#e1ff9b;
        }
        .eb-sidebar-workspace {
          transition:transform .2s ease,box-shadow .2s ease,border-color .2s ease !important;
          border-color:rgba(255,255,255,.20) !important;
        }
        .eb-sidebar-workspace:hover {
          transform:translateY(-2px);
          box-shadow:0 16px 32px rgba(0,0,0,.25) !important;
          border-color:rgba(225,255,155,.48) !important;
        }
        @media(prefers-reduced-motion:reduce) {
          section[data-testid="stSidebar"] [data-testid="stRadio"] label,
          .eb-sidebar-workspace { transition:none !important; }
          section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover,
          .eb-sidebar-workspace:hover { transform:none !important; }
        }

</style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """<style>
        /* Balanced navigation: comfortable but no longer oversized. */
        .main .block-container { max-width: 1460px !important; }
        section[data-testid="stSidebar"] {
          width: 19rem !important;
          min-width: 19rem !important;
          max-width: 19rem !important;
        }
        section[data-testid="stSidebar"] > div {
          padding: .9rem .8rem 1.35rem !important;
        }
        section[data-testid="stSidebar"] [data-testid="stRadio"] > label {
          margin: 0 0 6px !important;
        }
        section[data-testid="stSidebar"] [data-testid="stRadio"] label {
          min-height: 51px !important;
          padding: 10px 12px !important;
          gap: 11px !important;
          border-radius: 13px !important;
        }
        section[data-testid="stSidebar"] [data-testid="stRadio"] label p {
          font-size: 15px !important;
          line-height: 1.32 !important;
          font-weight: 660 !important;
        }
        section[data-testid="stSidebar"] [data-testid="stRadio"] label p::first-letter {
          font-size: 22px !important;
          vertical-align: -1px !important;
        }
        section[data-testid="stSidebar"] .eb-sidebar-section {
          margin: 15px 4px 9px !important;
          letter-spacing: 1.55px !important;
        }
        section[data-testid="stSidebar"] [data-testid="stPageLink"] a {
          min-height: 45px !important;
          padding: 10px 12px !important;
          margin: 3px 0 !important;
          border-radius: 12px !important;
          font-size: 13.5px !important;
        }
        section[data-testid="stSidebar"] [data-testid="stPageLink"] a span[aria-hidden="true"] {
          font-size: 19px !important;
        }
        .eb-sidebar-brand { margin-bottom: 13px !important; }
        .eb-sidebar-workspace {
          margin-top: 12px !important;
          min-height: 100px !important;
          border-radius: 15px !important;
        }
        section[data-testid="stSidebar"] hr { margin: 15px 0 !important; }
        @media(max-width: 760px) {
          section[data-testid="stSidebar"] {
            width: min(19rem, 88vw) !important;
            min-width: min(19rem, 88vw) !important;
            max-width: min(19rem, 88vw) !important;
          }
          section[data-testid="stSidebar"] [data-testid="stRadio"] label {
            min-height: 49px !important;
          }
        }
        @media(prefers-reduced-motion:reduce) {
          section[data-testid="stSidebar"] [data-testid="stRadio"] label {
            transition: none !important;
          }
        }
                /* Final layout calibration: compact navigation, wider work canvas, readable controls. */
        .main .block-container {
          width: 100% !important;
          max-width: 1680px !important;
          padding: clamp(1rem, 2.2vw, 2.4rem) clamp(1rem, 2.7vw, 2.8rem) 3.2rem !important;
        }
        section[data-testid="stSidebar"] {
          width: 17.25rem !important;
          min-width: 17.25rem !important;
          max-width: 17.25rem !important;
        }
        section[data-testid="stSidebar"] > div {
          padding: .75rem .72rem 1.1rem !important;
        }
        section[data-testid="stSidebar"] [data-testid="stRadio"] label {
          min-height: 41px !important;
          padding: 7px 9px !important;
          gap: 9px !important;
          border-radius: 10px !important;
        }
        section[data-testid="stSidebar"] [data-testid="stRadio"] label p {
          font-size: 13.25px !important;
          line-height: 1.25 !important;
          font-weight: 620 !important;
        }
        section[data-testid="stSidebar"] [data-testid="stRadio"] label p::first-letter {
          font-size: 18px !important;
        }
        section[data-testid="stSidebar"] [data-testid="stRadio"] > label {
          margin-bottom: 3px !important;
        }
        section[data-testid="stSidebar"] .eb-sidebar-section {
          margin: 11px 3px 7px !important;
          font-size: 9px !important;
          letter-spacing: 1.25px !important;
        }
        section[data-testid="stSidebar"] [data-testid="stPageLink"] a {
          min-height: 38px !important;
          padding: 7px 9px !important;
          font-size: 12.5px !important;
        }
        section[data-testid="stSidebar"] [data-testid="stPageLink"] a span[aria-hidden="true"] {
          font-size: 16px !important;
        }
        .eb-sidebar-cover {
          height: 74px !important;
          margin-bottom: 9px !important;
          border-radius: 13px !important;
        }
        .eb-sidebar-brand { padding: 2px 0 10px !important; margin-bottom: 8px !important; }
        .eb-sidebar-mark { flex-basis: 34px !important; height: 34px !important; border-radius: 10px !important; }
        .eb-sidebar-brand-copy strong { font-size: 14px !important; }
        .eb-sidebar-brand-copy small { font-size: 7px !important; letter-spacing: .9px !important; }
        .eb-sidebar-studio { font-size: 7px !important; padding: 4px 6px !important; }
        .eb-sidebar-workspace {
          min-height: 78px !important;
          margin: 9px 0 6px !important;
          padding: 10px 11px !important;
          border-radius: 13px !important;
        }
        .eb-sidebar-workspace span { font-size: 19px !important; }
        .eb-sidebar-workspace strong { font-size: 12.5px !important; }
        .eb-sidebar-workspace small { font-size: 9px !important; }
        section[data-testid="stSidebar"] hr { margin: 10px 0 !important; }
        @media(max-width: 760px) {
          .main .block-container {
            padding: 1rem .9rem 2.2rem !important;
          }
          section[data-testid="stSidebar"] {
            width: min(17.25rem, 88vw) !important;
            min-width: min(17.25rem, 88vw) !important;
            max-width: min(17.25rem, 88vw) !important;
          }
          section[data-testid="stSidebar"] [data-testid="stRadio"] label {
            min-height: 40px !important;
          }
          .eb-sidebar-cover { height: 68px !important; }
        }
        @media(prefers-reduced-motion:reduce) {
          section[data-testid="stSidebar"] [data-testid="stRadio"] label,
          section[data-testid="stSidebar"] [data-testid="stPageLink"] a {
            transition: none !important;
          }
        }
</style>""",
        unsafe_allow_html=True,
    )
