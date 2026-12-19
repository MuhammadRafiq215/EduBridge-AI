from __future__ import annotations

import json
from datetime import date, timedelta
from urllib.parse import quote

import pandas as pd
import plotly.express as px
import streamlit as st

from src.account_store import (get_supabase_client, restore_auth_session, save_auth_session, clear_auth_session, load_learner_profile, save_learner_profile, delete_learner_profile)
from src.student_intelligence import build_student_intelligence
from src.student_guidance import LEVELS, LEVEL_SUBJECTS, PATHWAYS, build_learning_snapshot, build_weekly_plan, build_personalised_recommendations, search_pathways
from src.modeling import ARTIFACTS, run_experiment
from src.profile_export import build_profile_pdf
from src.research_ui import render_research_lab
from src.feedback import ALLOWED_CATEGORIES, ALLOWED_WORKSPACES, validate_feedback
from src.global_education import get_countries, get_qualification_options, get_subject_options, FIELDS_OF_INTEREST
from src.ai_teacher_ui import render_ai_teacher, render_student_navigator
from src.visual_design import apply_visual_identity

st.set_page_config(page_title="EduBridge AI", page_icon="🎓", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');
:root {
  --ink:#171a35; --muted:#68708d; --paper:#f6f7ff; --line:#e7e9f5;
  --violet:#6757f5; --cyan:#27c9d2; --lime:#c7f36b; --coral:#ff8d75;
}
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:radial-gradient(circle at 88% 4%,rgba(103,87,245,.09),transparent 24%),var(--paper);color:var(--ink);}
header[data-testid="stHeader"] {background:rgba(246,247,255,.78);}
.main .block-container {max-width:1440px;padding:2rem 2.5rem 3.5rem;}
section[data-testid="stSidebar"] {background:linear-gradient(180deg,#171a35 0%,#242653 100%);border-right:0;}
section[data-testid="stSidebar"] * {color:#f6f7ff;}
section[data-testid="stSidebar"] [data-testid="stRadio"] label {padding:10px 12px;border-radius:12px;transition:background .18s ease;}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {background:rgba(255,255,255,.10);}
section[data-testid="stSidebar"] [data-testid="stRadio"] label {display:flex;align-items:center;gap:10px;min-height:44px;font-weight:600;}
section[data-testid="stSidebar"] [data-testid="stRadio"] label p {font-size:14px;line-height:1.25;}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {color:#b9bddb;}
section[data-testid="stSidebar"] hr {border-color:rgba(255,255,255,.14);}
h1,h2,h3,h4 {font-family:'Space Grotesk',sans-serif;color:var(--ink)!important;letter-spacing:-.035em;}
h2 {font-size:1.8rem!important;} h3 {font-size:1.3rem!important;}
.hero {position:relative;isolation:isolate;overflow:hidden;padding:38px 42px;border-radius:28px;background:linear-gradient(112deg,#171a35 0%,#292b67 58%,#5144c9 100%);color:#fff;margin:4px 0 28px;box-shadow:0 22px 55px rgba(44,42,112,.18);min-height:220px;}
.hero:before {content:"";position:absolute;z-index:-1;width:330px;height:330px;right:8%;top:-185px;border:1px solid rgba(255,255,255,.16);border-radius:50%;box-shadow:0 0 0 28px rgba(255,255,255,.035),0 0 0 58px rgba(255,255,255,.025);}
.hero:after {content:"";position:absolute;z-index:-1;width:250px;height:250px;right:13%;bottom:-190px;border-radius:50%;background:radial-gradient(circle,rgba(39,201,210,.45),rgba(39,201,210,0) 68%);}
.hero-inner {display:flex;align-items:center;justify-content:space-between;gap:24px;}
.hero-copy {max-width:760px;}
.hero .eyebrow {display:inline-flex;align-items:center;gap:8px;font-size:11px;letter-spacing:1.8px;font-weight:800;color:#d5f879;text-transform:uppercase;background:rgba(199,243,107,.12);border:1px solid rgba(199,243,107,.25);padding:7px 11px;border-radius:999px;}
.hero h1 {color:#fff!important;font-size:clamp(30px,4.3vw,49px);line-height:1.08;margin:15px 0 12px;max-width:760px;}
.hero p {color:#e0e3ff;font-size:16px;line-height:1.65;max-width:720px;margin:0;}
.hero-art {width:210px;min-width:170px;filter:drop-shadow(0 16px 24px rgba(0,0,0,.16));}
.hero-art svg {width:100%;height:auto;display:block;}
.section-card {background:#fff;border:1px solid var(--line);border-radius:20px;padding:22px 24px;margin-bottom:14px;box-shadow:0 8px 24px rgba(34,38,82,.045);}
.small-muted {color:var(--muted);font-size:13px;}
div[data-testid="stMetric"] {background:linear-gradient(145deg,#fff,#fbfbff);border:1px solid var(--line);border-radius:18px;padding:18px 18px;box-shadow:0 8px 22px rgba(34,38,82,.045);min-height:112px;}
div[data-testid="stMetricLabel"] p {color:#747b99;font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.07em;}
div[data-testid="stMetricValue"] {font-family:'Space Grotesk',sans-serif;color:#252653;font-weight:700;}
.stButton button,.stDownloadButton button {border-radius:12px;font-weight:700;min-height:44px;border:1px solid #dedff2;transition:transform .16s ease,box-shadow .16s ease;}
.stButton button[kind="primary"],.stFormSubmitButton button[kind="primary"] {background:linear-gradient(100deg,#6556ed,#8a62f5);border:0;color:white;box-shadow:0 8px 18px rgba(103,87,245,.22);}
.stButton button:hover,.stDownloadButton button:hover {transform:translateY(-1px);box-shadow:0 10px 22px rgba(45,45,100,.12);border-color:#b8b6f5;}
.stTabs [data-baseweb="tab"] {font-weight:700;}
.stTabs [aria-selected="true"] {color:#6556ed!important;}
div[data-testid="stForm"] {background:#fff;border:1px solid var(--line);border-radius:20px;padding:22px;box-shadow:0 8px 24px rgba(34,38,82,.04);}
div[data-baseweb="input"]>div,div[data-baseweb="select"]>div,div[data-testid="stTextInput"] input {border-radius:11px!important;}
div[data-testid="stDataFrame"],div[data-testid="stTable"] {border:1px solid var(--line);border-radius:16px;overflow:hidden;}
div[data-testid="stAlert"] {border-radius:14px;}
.stProgress>div>div>div>div {background:linear-gradient(90deg,#6757f5,#27c9d2);}
@media (max-width:800px) {
 .main .block-container {padding:1rem 1rem 2rem;}
 .hero {padding:26px 24px;border-radius:22px;min-height:0;}
 .hero-art {width:120px;min-width:100px;}
 .hero h1 {font-size:32px;}
 .hero p {font-size:14px;}
}
@media (max-width:520px) {.hero-art {display:none;}}

/* Phase 3: career studio + weekly planner */

/* Study Planner: calm, photo-led focus studio. */
.planner-visual-hero {
  position:relative; isolation:isolate; overflow:hidden; min-height:270px;
  display:flex; align-items:center; padding:34px 38px; margin:4px 0 26px;
  border-radius:25px; color:#fff;
  background:linear-gradient(90deg,rgba(13,24,49,.96) 0%,rgba(23,39,75,.88) 48%,rgba(30,72,104,.30) 100%),
    url("https://images.unsplash.com/photo-1498050108023-c5249f4df085?auto=format&fit=crop&w=1800&q=85") center 48%/cover no-repeat;
  box-shadow:0 20px 48px rgba(22,39,75,.16);
}
.planner-visual-copy {max-width:690px;position:relative;z-index:1;}
.planner-kicker {display:inline-flex;padding:7px 11px;border-radius:999px;background:rgba(215,243,106,.13);border:1px solid rgba(215,243,106,.28);color:#e0f58b;font-size:10px;font-weight:850;letter-spacing:1.7px;}
.planner-visual-hero h2 {color:#fff!important;font-size:clamp(25px,3.4vw,39px)!important;line-height:1.1;margin:15px 0 10px;}
.planner-visual-hero p {color:#e5ecff;max-width:610px;font-size:14px;line-height:1.7;margin:0;}
.planner-visual-tags {display:flex;flex-wrap:wrap;gap:8px;margin-top:18px;}
.planner-visual-tags span {padding:7px 10px;border:1px solid rgba(255,255,255,.23);border-radius:999px;background:rgba(255,255,255,.10);font-size:11px;font-weight:650;color:#f5f7ff;}
.planner-principle {display:flex;align-items:flex-start;gap:12px;padding:14px 0;border-bottom:1px solid #e9ebf5;}
.planner-principle:last-child {border-bottom:0;}
.planner-principle>span {display:grid;place-items:center;flex:0 0 32px;height:32px;border-radius:10px;background:#efefff;color:#6255e9;font-size:11px;font-weight:850;}
.planner-principle strong {display:block;color:#202247;font-size:13px;margin:1px 0 4px;}
.planner-principle p {margin:0;color:#707792;font-size:12px;line-height:1.5;}
@media(max-width:700px) {
  .planner-visual-hero {min-height:240px;padding:24px 21px;border-radius:20px;background-position:58% center;}
  .planner-visual-hero p {font-size:13px;}
  .planner-visual-tags {gap:6px;}
}
@media(prefers-reduced-motion:reduce) {
  .planner-visual-hero,.planner-principle {scroll-behavior:auto!important;transition:none!important;}
}

.pathway-banner {position:relative;overflow:hidden;border-radius:24px;padding:28px 30px;color:#fff;background:linear-gradient(115deg,#1b1d3d 0%,#4d43b8 58%,#1e9ca8 100%);box-shadow:0 18px 42px rgba(47,47,115,.15);margin:12px 0 22px;}
.pathway-banner:after {content:"";position:absolute;width:220px;height:220px;right:-45px;top:-115px;border:1px solid rgba(255,255,255,.25);border-radius:50%;box-shadow:0 0 0 22px rgba(255,255,255,.05),0 0 0 48px rgba(255,255,255,.035);}
.pathway-icon {font-size:42px;line-height:1;margin-bottom:14px;}
.pathway-banner h2 {color:#fff!important;margin:0 0 8px;font-size:clamp(24px,3vw,34px)!important;}
.pathway-banner p {color:#e8eaff;margin:0;max-width:760px;line-height:1.65;}
.pathway-chip {display:inline-block;margin:5px 5px 5px 0;padding:8px 12px;border-radius:999px;background:#f0efff;border:1px solid #e4e1ff;color:#5145c4;font-size:12px;font-weight:700;}
.pathway-tile {height:100%;min-height:150px;background:#fff;border:1px solid #e7e9f5;border-radius:18px;padding:19px;box-shadow:0 8px 22px rgba(34,38,82,.04);}
.pathway-tile .tile-icon {font-size:25px;margin-bottom:10px;}
.pathway-tile h4 {font-size:15px;margin:0 0 7px;}
.pathway-tile p {font-size:12px;color:#69718f;line-height:1.55;margin:0;}
.week-day {height:100%;min-height:180px;background:#fff;border:1px solid #e7e9f5;border-radius:17px;padding:15px;box-shadow:0 7px 20px rgba(34,38,82,.035);}
.week-day .day-label {font-size:11px;font-weight:800;letter-spacing:1px;text-transform:uppercase;color:#6657df;}
.week-day .day-count {font-family:'Space Grotesk',sans-serif;font-size:25px;font-weight:700;color:#202247;margin:4px 0 10px;}
.week-day .day-empty {font-size:12px;color:#8a90a8;line-height:1.5;}
.planner-progress {border-radius:18px;padding:20px 22px;background:linear-gradient(105deg,#f0efff,#e7fbfc);border:1px solid #e2e5fa;}
@media (max-width:800px) {.pathway-banner {padding:22px;border-radius:20px;} .week-day {min-height:0;padding:13px;}}

/* Phase 2 dashboard system */
.dash-kicker {display:inline-flex;align-items:center;gap:8px;color:#6255e9;font-size:11px;font-weight:800;letter-spacing:1.6px;text-transform:uppercase;margin:2px 0 10px;}
.dash-heading {font-family:'Space Grotesk',sans-serif;font-size:clamp(25px,3vw,36px);font-weight:700;letter-spacing:-1.4px;color:#1b1d3d;line-height:1.12;margin:0 0 8px;}
.dash-subheading {font-size:15px;color:#69718f;line-height:1.65;margin:0 0 20px;}
.dash-card {height:100%;background:linear-gradient(145deg,#fff 0%,#fbfbff 100%);border:1px solid #e7e9f5;border-radius:20px;padding:22px;box-shadow:0 10px 28px rgba(35,38,85,.055);}
.dash-card .card-icon {display:grid;place-items:center;width:42px;height:42px;border-radius:14px;background:#efedff;color:#6255e9;font-size:21px;margin-bottom:15px;}
.dash-card .card-icon {font-family:"Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif;line-height:1;flex:0 0 42px;}
.dash-card h3 {font-family:'Space Grotesk',sans-serif;font-size:18px;color:#202247;margin:0 0 8px;letter-spacing:-.4px;}
.dash-card p {font-size:13px;line-height:1.6;color:#6c7390;margin:0;}
.dash-card .card-meta {display:inline-block;margin-top:15px;padding:5px 9px;border-radius:999px;background:#f0efff;color:#6255e9;font-size:10px;font-weight:800;letter-spacing:.7px;text-transform:uppercase;}
.dash-band {border-radius:22px;padding:23px 25px;background:linear-gradient(105deg,#f0efff 0%,#e9fbfc 100%);border:1px solid #e2e5fa;}
.dash-band strong {color:#262858;}
.dash-divider {height:1px;background:#e9eaf5;margin:22px 0;}
.dash-stat-note {font-size:11px;color:#7c829d;margin-top:4px;}
div[data-testid="stPlotlyChart"] {background:#fff;border:1px solid #e9eaf5;border-radius:18px;padding:8px 8px 0;box-shadow:0 8px 24px rgba(34,38,82,.035);}
@media (max-width:800px) {.dash-card {padding:17px;border-radius:17px;} .dash-heading {font-size:27px;}}

/* Student-pilot polish: subtle depth, clear focus states and motion-safe hover feedback. */
.dash-card {
  position:relative;
  overflow:hidden;
  transition:transform .18s ease, box-shadow .18s ease, border-color .18s ease;
}
.dash-card:before {
  content:"";
  position:absolute;
  inset:0 auto 0 0;
  width:4px;
  background:linear-gradient(180deg,#6757f5,#27c9d2,#c7f36b);
  opacity:.85;
}
.dash-card:hover {
  transform:translateY(-4px);
  border-color:#c9c5ff;
  box-shadow:0 16px 34px rgba(47,45,118,.11);
}
.dash-card .card-icon {
  background:linear-gradient(135deg,#efedff 0%,#e5fbfc 100%);
  box-shadow:inset 0 0 0 1px rgba(103,87,245,.07);
}
.pathway-tile,.week-day {
  transition:transform .18s ease, box-shadow .18s ease, border-color .18s ease;
}
.pathway-tile:hover,.week-day:hover {
  transform:translateY(-3px);
  border-color:#c9c5ff;
  box-shadow:0 14px 30px rgba(47,45,118,.09);
}
.stButton button:focus-visible,.stDownloadButton button:focus-visible,
input:focus-visible,textarea:focus-visible {
  outline:3px solid rgba(39,201,210,.65)!important;
  outline-offset:2px!important;
}
@media (prefers-reduced-motion: reduce) {
  .dash-card,.pathway-tile,.week-day,.stButton button,.stDownloadButton button {
    transition:none!important;
  }
  .dash-card:hover,.pathway-tile:hover,.week-day:hover,.stButton button:hover,.stDownloadButton button:hover {
    transform:none!important;
  }
}

/* Keep the first two toolbar actions (Share and Star).
   Hide the three actions after them (GitHub, Edit and the overflow menu).
   Target action positions rather than icon labels, which vary by Streamlit version. */
header[data-testid="stHeader"] [data-testid="stToolbarActions"] > :nth-child(n+3),
header[data-testid="stHeader"] [data-testid="stToolbar"] [data-testid="stToolbarActions"] > :nth-child(n+3),
header[data-testid="stHeader"] [data-testid="stToolbar"] > div > div > :nth-child(n+3) {
  display: none !important;
  visibility: hidden !important;
}

/* Branded identity stays inside the app, not in Streamlit's protected header. */
.top-brand-strip {
  display:flex; align-items:center; gap:10px; width:fit-content;
  margin:0 0 16px; padding:8px 14px; border:1px solid #e3e5f6;
  border-radius:999px; background:rgba(255,255,255,.82);
  color:#292b67; font-size:13px; font-weight:800; letter-spacing:.2px;
  box-shadow:0 5px 16px rgba(34,38,82,.045);
}
.top-brand-strip .brand-mark {
  display:grid; place-items:center; width:25px; height:25px;
  border-radius:9px; background:linear-gradient(135deg,#6757f5,#27c9d2);
  color:#fff; font-size:14px;
}

.welcome-practice-band {display:flex;align-items:center;justify-content:space-between;gap:16px;margin:20px 0 26px;padding:22px 24px;border:1px solid #dfe4f5;border-radius:21px;background:linear-gradient(110deg,#f0efff 0%,#e8fbfc 100%);}
.welcome-practice-band span {display:block;margin-bottom:6px;color:#6255e9;font-size:10px;font-weight:850;letter-spacing:1.5px;}
.welcome-practice-band strong {display:block;color:#202247;font-family:'Space Grotesk',sans-serif;font-size:18px;}
.welcome-practice-band p {margin:5px 0 0;color:#68708d;font-size:13px;line-height:1.55;}
.welcome-loop-title {font-family:'Space Grotesk',sans-serif;font-size:clamp(23px,2.8vw,31px);font-weight:700;letter-spacing:-1px;color:#202247;margin:28px 0 7px;}
.welcome-loop-card {height:100%;min-height:165px;padding:21px;border-radius:19px;background:linear-gradient(145deg,#fff,#f7f8ff);border:1px solid #e5e8f5;box-shadow:0 10px 25px rgba(34,38,82,.045);position:relative;overflow:hidden;}
.welcome-loop-card:after {content:"";position:absolute;width:110px;height:110px;right:-52px;bottom:-58px;border-radius:50%;background:radial-gradient(circle,rgba(39,201,210,.15),transparent 70%);}
.welcome-loop-card span {display:inline-grid;place-items:center;width:32px;height:32px;border-radius:10px;background:#efedff;color:#6255e9;font-size:11px;font-weight:800;}
.welcome-loop-card h3 {margin:15px 0 7px;font-size:18px!important;}
.welcome-loop-card p {margin:0;color:#6c7390;font-size:13px;line-height:1.6;}
.welcome-footer-band {margin:20px 0 6px;padding:22px 24px;border-radius:20px;background:linear-gradient(105deg,#1b1d3d,#343579 62%,#168d9a);color:#fff;}
.welcome-footer-band strong {font-family:'Space Grotesk',sans-serif;font-size:17px;color:#fff;}
.welcome-footer-band p {margin:6px 0 0;color:#e4e8ff;font-size:13px;line-height:1.55;}
@media(max-width:700px){.welcome-loop-card{min-height:0;padding:17px}.welcome-footer-band{padding:18px}}


/* Phase 19: responsive learning loop — grid reflows instead of squeezing three columns on phones. */
.eb-learning-loop{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin:16px 0 12px;}
.eb-loop-card{min-width:0;min-height:190px;padding:22px;border:1px solid #e4e9f4;border-radius:22px;background:linear-gradient(150deg,#fff 0%,#f9fbff 72%,#eefbfb 100%);box-shadow:0 12px 30px rgba(25,39,76,.055);position:relative;overflow:hidden;}
.eb-loop-card:after{content:"";position:absolute;width:150px;height:150px;right:-80px;bottom:-95px;border-radius:50%;background:radial-gradient(circle,rgba(67,87,245,.13),transparent 70%);pointer-events:none;}
.eb-loop-top{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:22px;}
.eb-loop-number{display:grid;place-items:center;width:36px;height:36px;border-radius:12px;background:#eef1ff;color:#4357f5;font-size:12px;font-weight:850;}
.eb-loop-icon{display:grid;place-items:center;width:48px;height:48px;border-radius:15px;background:linear-gradient(140deg,#edf0ff,#e6fbfa);font-size:24px;}
.eb-loop-card h3{font-size:clamp(18px,2vw,22px)!important;margin:0 0 7px!important;white-space:normal;overflow-wrap:normal;word-break:normal;}
.eb-loop-card p{font-size:13px;line-height:1.6;color:#68748b;margin:0;max-width:34ch;}
@media(max-width:900px){.eb-learning-loop{grid-template-columns:repeat(2,minmax(0,1fr));}}
@media(max-width:600px){.eb-learning-loop{grid-template-columns:minmax(0,1fr);gap:12px;margin:12px 0;}.eb-loop-card{min-height:0;padding:18px;border-radius:18px;}.eb-loop-top{margin-bottom:14px;}.eb-loop-card h3{font-size:20px!important;}.eb-loop-card p{font-size:14px;max-width:none;}.welcome-loop-title{margin-top:22px!important;}}


/* Dashboard & onboarding studio */
.eb-dashboard-stage {
  position:relative;isolation:isolate;overflow:hidden;min-height:255px;
  display:flex;align-items:center;padding:clamp(25px,4vw,40px);
  margin:6px 0 25px;border-radius:25px;color:#fff;
  background:linear-gradient(100deg,rgba(12,22,49,.96) 0%,rgba(24,42,83,.88) 53%,rgba(25,105,117,.42) 100%),
    url("https://images.unsplash.com/photo-1523240795612-9a054b0db644?auto=format&fit=crop&w=1900&q=88") center 46%/cover no-repeat;
  box-shadow:0 22px 55px rgba(22,39,75,.16);
}
.eb-dashboard-stage-copy{max-width:740px;position:relative;z-index:1;}
.eb-dashboard-kicker{display:inline-flex;padding:7px 11px;border-radius:999px;border:1px solid rgba(215,243,106,.3);background:rgba(215,243,106,.12);color:#e4f89a;font-size:10px;font-weight:850;letter-spacing:1.6px;}
.eb-dashboard-stage h2{color:#fff!important;font-size:clamp(27px,3.8vw,42px)!important;line-height:1.08!important;margin:15px 0 10px!important;max-width:680px;}
.eb-dashboard-stage p{color:#e7edff!important;font-size:14px;line-height:1.7;max-width:650px;margin:0;}
.eb-dash-action,.eb-dash-tool,.eb-onboard-card{height:100%;min-height:145px;padding:19px;border:1px solid #e4e9f4;border-radius:19px;background:linear-gradient(145deg,#fff 0%,#fbfcff 70%,#effafa 100%);box-shadow:0 9px 25px rgba(25,39,76,.05);transition:transform .2s ease,box-shadow .2s ease,border-color .2s ease;}
.eb-dash-action:hover,.eb-dash-tool:hover,.eb-onboard-card:hover{transform:translateY(-3px);border-color:#c9d1ff;box-shadow:0 15px 32px rgba(25,39,76,.09);}
.eb-dash-action>span,.eb-dash-tool>span,.eb-onboard-icon{display:grid;place-items:center;width:40px;height:40px;border-radius:13px;background:linear-gradient(140deg,#eef0ff,#e5fbfa);font-size:21px;margin-bottom:12px;}
.eb-dash-action strong,.eb-dash-tool strong{display:block;color:#20264a;font-size:15px;margin:0 0 5px;}
.eb-dash-action p,.eb-dash-tool p,.eb-onboard-card p{color:#69748b;font-size:12px;line-height:1.6;margin:0;}
.eb-onboard-card{min-height:190px;padding:21px;}
.eb-onboard-number{display:grid;place-items:center;width:36px;height:36px;border-radius:12px;background:#eef0ff;color:#4e59d9;font-size:12px;font-weight:850;margin-bottom:16px;}
.eb-onboard-card h3{font-size:17px!important;margin:0 0 8px!important;}
.eb-onboard-note{padding:19px 21px;border:1px solid #dce5f2;border-radius:18px;background:linear-gradient(110deg,#f0f1ff,#e9fbf8);margin:18px 0;}
.eb-onboard-note strong{color:#27315e;}
.eb-onboard-note p{margin:6px 0 0;color:#68748b;font-size:13px;line-height:1.65;}
@media(max-width:700px){
  .eb-dashboard-stage{min-height:225px;padding:23px 20px;border-radius:20px;background-position:58% center;}
  .eb-dashboard-stage p{font-size:13px;}
  .eb-dash-action,.eb-dash-tool,.eb-onboard-card{min-height:0;padding:17px;border-radius:17px;}
  .eb-onboard-card h3{font-size:16px!important;}
}
@media(prefers-reduced-motion:reduce){
  .eb-dash-action,.eb-dash-tool,.eb-onboard-card{transition:none!important;}
  .eb-dash-action:hover,.eb-dash-tool:hover,.eb-onboard-card:hover{transform:none!important;}
}

</style>
""", unsafe_allow_html=True)

apply_visual_identity()

supabase = get_supabase_client()
user = restore_auth_session(supabase) if supabase else None
if "learner_profile" not in st.session_state:
    st.session_state.learner_profile = None
if user and st.session_state.get("profile_loaded_for") != str(user.id):
    try:
        st.session_state.learner_profile = load_learner_profile(supabase, str(user.id))
        st.session_state["profile_loaded_for"] = str(user.id)
        st.session_state.pop("profile_load_error", None)
    except Exception:
        st.session_state.learner_profile = None
        st.session_state["profile_load_error"] = True

if "workspace" not in st.session_state:
    st.session_state["workspace"] = "Welcome"

with st.sidebar:
    st.markdown("""
    <div class="eb-sidebar-brand">
      <div class="eb-sidebar-cover" role="img" aria-label="Students learning together"></div>
      <div class="eb-sidebar-brand-row">
        <span class="eb-sidebar-mark">EB</span>
        <span class="eb-sidebar-brand-copy"><strong>EduBridge AI</strong><small>LEARN · EXPLORE · GROW</small></span>
        <span class="eb-sidebar-studio">STUDIO</span>
      </div>
    </div>
    """, unsafe_allow_html=True)
    if st.session_state.pop("navigate_to_profile", False):
        st.session_state["workspace"] = "My learning profile"
    if st.session_state.pop("navigate_to_account", False):
        st.session_state["workspace"] = "Account & privacy"
    pending_workspace = st.session_state.pop("navigate_to_workspace", None)
    if pending_workspace in ["Welcome", "Dashboard", "AI Teacher", "Student Navigator", "My learning profile", "Career pathways", "Study planner", "Research insights", "Student feedback", "Account & privacy", "About EduBridge"]:
        st.session_state["workspace"] = pending_workspace
    workspace_icons = {
        "Welcome": "✨",
        "Dashboard": "🏠",
        "AI Teacher": "🤖",
        "Student Navigator": "🧭",
        "My learning profile": "👤",
        "Career pathways": "🧭",
        "Study planner": "📅",
        "Research insights": "🧪",
        "Student feedback": "💬",
        "Account & privacy": "🔒",
        "About EduBridge": "ℹ️",
    }
    st.markdown('<div class="eb-sidebar-section">YOUR LEARNING SPACE</div>', unsafe_allow_html=True)
    page = st.radio(
        "WORKSPACE",
        list(workspace_icons),
        format_func=lambda workspace: f"{workspace_icons[workspace]}  {workspace}",
        label_visibility="collapsed",
        key="workspace",
    )
    workspace_visuals = {
        "Welcome": ("A welcoming place to begin", "photo-1509062522246-3755977927d7", "✨"),
        "Dashboard": ("Your learning at a glance", "photo-1498050108023-c5249f4df085", "⌂"),
        "AI Teacher": ("Understand ideas step by step", "photo-1516321318423-f06f85e504b3", "✦"),
        "Student Navigator": ("Find your next learning step", "photo-1434030216411-0b793f4b4173", "↗"),
        "My learning profile": ("Your subjects and goals", "photo-1521737711867-e3b97375f902", "◎"),
        "Career pathways": ("Explore what comes next", "photo-1521737711867-e3b97375f902", "↗"),
        "Study planner": ("Make time for learning", "photo-1498050108023-c5249f4df085", "▦"),
        "Research insights": ("Explore data and evidence", "photo-1551288049-bebda4e38f71", "⌁"),
        "Student feedback": ("Help shape the experience", "photo-1523240795612-9a054b0db644", "♡"),
        "Account & privacy": ("Keep your account in control", "photo-1516321318423-f06f85e504b3", "⌑"),
        "About EduBridge": ("Learn about the platform", "photo-1507842217343-583bb7270b66", "✦"),
    }
    visual_title, visual_photo, visual_mark = workspace_visuals[page]
    st.markdown(
        f'<div class="eb-sidebar-workspace" style="background-image:linear-gradient(0deg,rgba(12,22,45,.86),rgba(12,22,45,.12)),url(https://images.unsplash.com/{visual_photo}?auto=format&fit=crop&w=900&q=82)">'
        f'<span>{visual_mark}</span><strong>{page}</strong><small>{visual_title}</small></div>',
        unsafe_allow_html=True,
    )
    st.divider()
    st.markdown('<div class="eb-sidebar-section">EXPLORE THE WORLD</div>', unsafe_allow_html=True)
    st.page_link("pages/1_Global_Knowledge_Hub.py", label="Global Knowledge Hub", icon="🌍")
    st.page_link("pages/2_Academic_Profile_Analyzer.py", label="Academic Profile Analyzer", icon="📊")
    st.page_link("pages/3_Subject_Catalogue.py", label="Subject Catalogue", icon="📚")
    st.divider()
    st.markdown('<div class="eb-sidebar-section">ACCOUNT & SUPPORT</div>', unsafe_allow_html=True)
    if user:
        st.success("Signed in")
        st.caption(user.email or "Student account")
        if st.button("Sign out", use_container_width=True):
            try:
                supabase.auth.sign_out()
            finally:
                clear_auth_session()
                st.rerun()
    elif supabase:
        st.info("Sign in to save your learning profile.")
    else:
        st.warning("Student accounts need Supabase setup.")
    st.caption("A student-centred learning companion")
    st.caption("Your profile stays in this browser session unless you download it.")

st.markdown('<div class="top-brand-strip"><span class="brand-mark">✦</span><span>EduBridge AI</span><span style="font-weight:500;color:#737a99">· Learn · Explore · Grow</span></div>', unsafe_allow_html=True)

def render_quick_navigation(active_page: str) -> None:
    """Keep the three most-used student destinations reachable on compact screens."""
    st.markdown(
        """
        <style>
        .eb-quick-nav-heading {
          display: flex; align-items: center; gap: 10px; margin: 2px 0 9px;
          color: #4e4baf; font-size: 10px; font-weight: 800; letter-spacing: 1.35px;
        }
        .eb-quick-nav-heading span {
          color: #7b849b; font-size: 10px; font-weight: 500; letter-spacing: 0;
        }
        @media (max-width: 520px) {
          .eb-quick-nav-heading { flex-wrap: wrap; gap: 3px 8px; }
          .eb-quick-nav-heading span { width: 100%; }
        }
        </style>
        <div class="eb-quick-nav-heading">QUICK ACCESS <span>Switch workspace without reopening the sidebar</span></div>
        """,
        unsafe_allow_html=True,
    )
    destinations = [
        ("Dashboard", "🏠  Dashboard"),
        ("AI Teacher", "🤖  AI Teacher"),
        ("Student Navigator", "🧭  Student Navigator"),
    ]
    columns = st.columns(3, gap="small")
    for column, (destination, label) in zip(columns, destinations):
        with column:
            if st.button(
                label,
                key=f"quick_nav_{destination.lower().replace(' ', '_')}",
                type="primary" if active_page == destination else "secondary",
                use_container_width=True,
            ):
                st.session_state["navigate_to_workspace"] = destination
                st.rerun()

render_quick_navigation(page)

def hero(title: str, subtitle: str, eyebrow: str = "LEARN · EXPLORE · GROW"):
    st.markdown(f"""
    <div class="hero">
      <div class="hero-inner">
        <div class="hero-copy">
          <div class="eyebrow">✦ {eyebrow}</div>
          <h1>{title}</h1>
          <p>{subtitle}</p>
        </div>
        <div class="hero-art" aria-hidden="true">
          <svg viewBox="0 0 220 190" role="img" xmlns="http://www.w3.org/2000/svg">
            <defs>
              <linearGradient id="ebGlow" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#c7f36b"/><stop offset="1" stop-color="#27c9d2"/></linearGradient>
              <linearGradient id="ebCard" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity=".98"/><stop offset="1" stop-color="#dfe5ff" stop-opacity=".92"/></linearGradient>
            </defs>
            <circle cx="112" cy="92" r="77" fill="none" stroke="#ffffff" stroke-opacity=".20" stroke-width="1.5" stroke-dasharray="4 7"/>
            <circle cx="112" cy="92" r="57" fill="url(#ebGlow)" opacity=".18"/>
            <rect x="53" y="48" width="118" height="91" rx="17" fill="url(#ebCard)" transform="rotate(-7 112 94)"/>
            <rect x="69" y="67" width="38" height="38" rx="12" fill="#6656ed"/>
            <path d="M80 87l8 8 14-18" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
            <rect x="116" y="70" width="39" height="7" rx="3.5" fill="#292b67" opacity=".82"/>
            <rect x="116" y="84" width="29" height="6" rx="3" fill="#9ba1c7"/>
            <rect x="69" y="117" width="86" height="7" rx="3.5" fill="#c6cbe4"/>
            <circle cx="174" cy="37" r="13" fill="#c7f36b"/><path d="M174 30v14M167 37h14" stroke="#20234d" stroke-width="2.5" stroke-linecap="round"/>
            <circle cx="38" cy="137" r="10" fill="#27c9d2"/><path d="M34 137l3 3 6-7" fill="none" stroke="#172044" stroke-width="2" stroke-linecap="round"/>
            <circle cx="183" cy="151" r="5" fill="#ff8d75"/><circle cx="40" cy="42" r="4" fill="#c7f36b"/>
          </svg>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

def auth_error_message(error: Exception, action: str) -> str:
    """Map common Supabase Auth failures to safe, actionable user guidance."""
    message = str(error).lower()
    if any(token in message for token in ("email_not_authorized", "email address not authorized", "not authorized to send")):
        return "Supabase's default email service only sends to authorised project-team addresses. Configure a custom SMTP provider in Supabase Auth → SMTP Settings before expecting confirmation emails to reach other addresses."
    if any(token in message for token in ("over_email_send_rate_limit", "email rate limit", "429")):
        return "Supabase's email limit has been reached. Please wait before requesting another message; repeated clicks will not speed up delivery."
    if any(token in message for token in ("already registered", "user already exists")):
        return "An account may already exist for this address. Try signing in, or use the resend-confirmation form if the address is still unverified."
    if any(token in message for token in ("invalid login credentials", "email not confirmed")):
        return "Sign-in was not completed. Check the email and password, and make sure the email address has been confirmed."
    if any(token in message for token in ("password", "weak_password")):
        return "Supabase rejected that password. Choose a longer password that meets the project's password policy."
    if action == "signup":
        return "Account creation could not be completed. Check Supabase Authentication logs for the exact provider error, then try again later."
    if action == "resend":
        return "The confirmation message could not be requested. Check the Auth logs and email-provider settings, and avoid repeated requests."
    return "Sign-in could not be completed. Check your credentials and Supabase Auth logs."

def profile_ready() -> bool:
    return isinstance(st.session_state.learner_profile, dict) and bool(st.session_state.learner_profile.get("confidence"))

profile = st.session_state.learner_profile

def render_share_strip() -> None:
    """Offer social share links without collecting recipient addresses."""
    app_url = "https://educationbridge-ai.streamlit.app/"
    title = "Try EduBridge AI"
    message = "Explore EduBridge AI, a student-centred learning and career companion."
    encoded_url = quote(app_url, safe="")
    encoded_title = quote(title, safe="")
    encoded_message = quote(message, safe="")
    st.markdown(
        '<div class="dash-kicker">✦ PASS IT FORWARD</div>'
        '<div class="dash-heading" style="font-size:22px">Know someone who would find this useful?</div>'
        '<p class="dash-subheading">Share the public website. No recipient email address is collected or displayed here.</p>',
        unsafe_allow_html=True,
    )
    share_cols = st.columns(5, gap="small")
    share_links = [
        ("Facebook", f"https://www.facebook.com/sharer/sharer.php?u={encoded_url}"),
        ("WhatsApp", f"https://wa.me/?text={encoded_message}%20{encoded_url}"),
        ("LinkedIn", f"https://www.linkedin.com/sharing/share-offsite/?url={encoded_url}"),
        ("X", f"https://twitter.com/intent/tweet?text={encoded_title}&url={encoded_url}"),
        ("Email", f"mailto:?subject={encoded_title}&body={encoded_message}%0A{encoded_url}"),
    ]
    for column, (label, target) in zip(share_cols, share_links):
        with column:
            st.link_button(label, target, use_container_width=True)
    with st.expander("Share on Instagram"):
        st.caption("Copy the website address below and paste it into an Instagram message, story link or bio.")
        st.code(app_url, language=None)


if page == "Welcome":
    st.markdown("""
    <style>
    .eb-welcome {
      position:relative;isolation:isolate;overflow:hidden;
      width:100%;padding:clamp(38px,6vw,88px);border-radius:32px;color:#fff;
      margin:8px 0 34px;min-height:480px;display:flex;align-items:center;
      background:
        linear-gradient(100deg,rgba(10,19,43,.96) 0%,rgba(20,34,82,.86) 48%,rgba(20,116,128,.42) 100%),
        url("https://images.unsplash.com/photo-1509062522246-3755977927d7?auto=format&fit=crop&w=2200&q=88") center 48%/cover;
      box-shadow:0 30px 80px rgba(18,31,74,.24);border:1px solid rgba(255,255,255,.22);
    }
    .eb-welcome:before,.eb-welcome:after{content:"";position:absolute;pointer-events:none;z-index:-1}
    .eb-welcome:before{width:390px;height:390px;right:-100px;top:-210px;border:1px solid #ffffff45;border-radius:50%;box-shadow:0 0 0 32px #ffffff10,0 0 0 68px #ffffff08}
    .eb-welcome:after{width:320px;height:320px;right:13%;bottom:-245px;border-radius:50%;background:radial-gradient(circle,#42dfd0a0,transparent 68%)}
    .eb-welcome-copy{max-width:900px;position:relative;z-index:1}
    .eb-welcome-kicker{display:inline-flex;align-items:center;gap:9px;font-size:11px;letter-spacing:2.2px;font-weight:850;color:#d9ff91;text-transform:uppercase;padding:9px 13px;border:1px solid #d9ff9140;background:#d9ff9114;border-radius:999px}
    .eb-welcome h1{color:#fff!important;font-size:clamp(44px,6.4vw,82px)!important;max-width:820px;margin:23px 0 17px;line-height:.99!important;letter-spacing:-.065em!important;text-wrap:balance}
    .eb-welcome h1 em{font-style:normal;color:#83e6dc}
    .eb-welcome p{color:#e4eaff;max-width:680px;font-size:clamp(15px,1.5vw,18px);line-height:1.78;margin:0}
    .eb-welcome-chips{display:flex;gap:9px;flex-wrap:wrap;margin-top:27px}
    .eb-welcome-chips span{padding:9px 13px;border:1px solid #ffffff38;background:#ffffff17;border-radius:999px;font-size:12px;font-weight:700;color:#f5f7ff;backdrop-filter:blur(12px)}
    .eb-welcome-orbit{position:absolute;right:7%;top:22%;width:220px;height:220px;border:1px solid #ffffff38;border-radius:50%;box-shadow:0 0 0 24px #ffffff0c,0 0 0 52px #ffffff08;animation:ebWelcomeOrbit 34s linear infinite}
    .eb-welcome-orbit:after{content:"✦";position:absolute;right:22px;top:27px;color:#d9ff91;font-size:25px;text-shadow:0 0 28px #d9ff91}
    @keyframes ebWelcomeOrbit{to{transform:rotate(360deg)}}
    @keyframes ebWelcomeRise{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:translateY(0)}}
    @keyframes ebWelcomeGlow{0%,100%{background-position:0% 50%}50%{background-position:100% 50%}}
    .eb-section-heading{display:flex;justify-content:space-between;align-items:end;gap:16px;margin:38px 0 18px}
    .eb-section-heading h2{margin:0!important;font-size:clamp(25px,3.2vw,36px)!important;letter-spacing:-.045em!important}
    .eb-section-heading p{margin:7px 0 0;color:#68748b;font-size:14px;line-height:1.65}
    .eb-destination{height:100%;min-height:340px;padding:22px;border-radius:23px;border:1px solid #e2e7f1;background:linear-gradient(150deg,#fff,#f7f9ff);box-shadow:0 10px 30px rgba(18,31,61,.055);position:relative;overflow:hidden;transition:transform .26s ease,box-shadow .26s ease,border-color .26s ease;animation:ebWelcomeRise .65s both}
    .eb-destination:after{content:"";position:absolute;width:160px;height:160px;right:-82px;bottom:-92px;border-radius:50%;background:radial-gradient(circle,var(--tile-glow,rgba(70,88,245,.18)),transparent 70%);pointer-events:none}
    .eb-destination:hover{transform:translateY(-6px);border-color:#bfcafa;box-shadow:0 22px 46px rgba(27,43,91,.13)}
    .eb-destination.ai{--tile-glow:rgba(91,78,235,.3);background:linear-gradient(145deg,#f0efff,#fff 76%);border-color:#dcd8ff}
    .eb-destination.nav{--tile-glow:rgba(20,169,159,.25);background:linear-gradient(145deg,#e9fbf8,#fff 76%);border-color:#ccefe9}
    .eb-destination.career{--tile-glow:rgba(244,124,98,.22);background:linear-gradient(145deg,#fff2ed,#fff 76%);border-color:#ffe2d7}
    .eb-destination.research{--tile-glow:rgba(66,128,220,.24);background:linear-gradient(145deg,#edf5ff,#fff 76%)}
    .eb-destination-photo{height:148px;margin:-22px -22px 17px;border-radius:22px 22px 13px 13px;background-size:cover;background-position:center;box-shadow:inset 0 -28px 38px rgba(16,24,45,.15);transition:transform .4s ease,filter .4s ease}
    .eb-destination:hover .eb-destination-photo{filter:saturate(1.12);background-position:center 44%}
    .eb-destination-icon{display:grid;place-items:center;width:47px;height:47px;border-radius:15px;background:#fff;box-shadow:0 5px 16px rgba(25,39,80,.09);font-size:23px}
    .eb-destination h3{margin:14px 0 7px;font-size:20px!important;letter-spacing:-.035em!important}
    .eb-destination p{font-size:13px;color:#68748b;line-height:1.68;min-height:62px;margin:0}
    .eb-destination-tag{display:inline-block;margin-top:13px;color:#5663c9;font-size:9px;font-weight:850;letter-spacing:1.25px}
    .eb-welcome-button{margin-top:12px}
    .eb-feature-story{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);gap:0;overflow:hidden;margin:18px 0;border:1px solid #e1e7f1;border-radius:25px;background:#fff;box-shadow:0 14px 36px rgba(18,31,61,.06);animation:ebWelcomeRise .7s both}
    .eb-feature-story.reverse{grid-template-columns:minmax(0,.95fr) minmax(0,1.05fr)}
    .eb-feature-story.reverse .eb-feature-photo{order:2}
    .eb-feature-photo{min-height:290px;background-size:cover;background-position:center}
    .eb-feature-copy{padding:clamp(22px,3vw,38px);align-self:center}
    .eb-feature-kicker{color:#5a5fd1;font-size:10px;font-weight:850;letter-spacing:1.6px;text-transform:uppercase}
    .eb-feature-copy h3{font-size:clamp(22px,2.7vw,30px)!important;margin:10px 0 9px}
    .eb-feature-copy p{font-size:14px;color:#68748b;line-height:1.75;margin:0}
    .eb-feature-points{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:9px;margin-top:17px}
    .eb-feature-points span{padding:10px 12px;border:1px solid #e7eaf3;border-radius:12px;background:#f8f9ff;color:#35415f;font-size:12px;font-weight:650}
    .eb-info-band{margin:24px 0;padding:24px 26px;border:1px solid #dfe6f1;border-radius:22px;background:linear-gradient(110deg,#f0efff,#e8fbfc);box-shadow:0 10px 28px rgba(35,48,92,.045)}
    .eb-info-band strong{display:block;color:#202747;font-family:'Space Grotesk',sans-serif;font-size:19px}
    .eb-info-band p{margin:7px 0 0;color:#68748b;font-size:13px;line-height:1.7}
    .eb-rhythm{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:16px 0 24px}
    .eb-rhythm-step{padding:21px;border:1px solid #e2e7f1;border-radius:19px;background:rgba(255,255,255,.88);box-shadow:0 8px 24px rgba(18,31,61,.035);transition:transform .2s ease,box-shadow .2s ease}
    .eb-rhythm-step:hover{transform:translateY(-4px);box-shadow:0 16px 32px rgba(27,43,91,.09)}
    .eb-rhythm-step span{font-size:10px;font-weight:850;letter-spacing:1.4px;color:#5963d7}
    .eb-rhythm-step strong{display:block;margin:8px 0 5px;color:#17213d;font-size:17px}
    .eb-rhythm-step p{margin:0;color:#68748b;font-size:13px;line-height:1.65}
    .eb-ai-status{display:grid;grid-template-columns:52px 1fr;gap:15px;align-items:start;padding:21px;border:1px solid #f0dfb7;border-radius:19px;background:linear-gradient(110deg,#fff9eb,#fff)}
    .eb-ai-status-icon{display:grid;place-items:center;width:48px;height:48px;border-radius:15px;background:#fff0c9;font-size:24px}
    .eb-ai-status h3{margin:0 0 6px;font-size:18px!important;color:#5a4213!important}
    .eb-ai-status p{margin:0;color:#6f6043;font-size:13px;line-height:1.7}
    .eb-welcome-footer{position:relative;overflow:hidden;margin:25px 0 4px;padding:25px 28px;border-radius:23px;background:linear-gradient(105deg,#121d3b,#283b79 58%,#087f83);color:#fff;box-shadow:0 16px 38px rgba(20,39,86,.13)}
    .eb-welcome-footer strong{font-family:'Space Grotesk',sans-serif;font-size:19px;color:#fff}
    .eb-welcome-footer p{margin:7px 0 0;color:#e3ebff;font-size:13px;line-height:1.7;max-width:850px}
    @media(max-width:900px){.eb-feature-story,.eb-feature-story.reverse{grid-template-columns:1fr}.eb-feature-story.reverse .eb-feature-photo{order:0}.eb-feature-photo{min-height:230px}.eb-welcome{min-height:370px}}
    @media(max-width:850px){.eb-welcome-orbit{right:-65px;opacity:.6}}
    @media(max-width:650px){.eb-welcome{border-radius:23px;padding:28px 22px;min-height:0;background-position:center,62% center}.eb-welcome h1{font-size:clamp(40px,10vw,56px)!important}.eb-welcome-orbit{width:130px;height:130px;right:-60px;top:8%;opacity:.45}.eb-destination{min-height:0;padding:18px}.eb-destination-photo{height:128px;margin:-18px -18px 14px;border-radius:17px 17px 11px 11px}.eb-destination p{min-height:0}.eb-rhythm{grid-template-columns:1fr;gap:10px}.eb-section-heading{display:block}.eb-feature-points{grid-template-columns:1fr}.eb-feature-photo{min-height:190px}.eb-ai-status{grid-template-columns:1fr}.eb-info-band{padding:19px}}
    @media(prefers-reduced-motion:reduce){.eb-welcome-orbit{animation:none}.eb-destination,.eb-rhythm-step{transition:none}.eb-destination:hover,.eb-rhythm-step:hover{transform:none}.eb-destination,.eb-feature-story{animation:none}}
    </style>
    <section class="eb-welcome">
      <div class="eb-welcome-orbit" aria-hidden="true"></div>
      <div class="eb-welcome-copy">
        <div class="eb-welcome-kicker">✦ A LEARNING STUDIO FOR CURIOUS MINDS</div>
        <h1>Make learning<br><em>move you forward.</em></h1>
        <p>Understand what feels difficult. Build confidence through practice. Discover possibilities beyond the classroom — all in one connected learning space designed to help you take your next step.</p>
        <div class="eb-welcome-chips"><span>✦ Guided learning</span><span>◎ Your progress, your control</span><span>↗ Explore future possibilities</span></div>
      </div>
    </section>

    <div class="eb-section-heading"><div><h2>Explore your learning workspaces</h2><p>Each space has a different purpose. Choose one, explore it, and return whenever you need another kind of support.</p></div></div>
    """, unsafe_allow_html=True)

    cards = [
        ("🤖", "AI Teacher", "Ask a learning question, unpack a difficult idea, request a worked explanation and use curated subject evidence where available.", "GUIDED LEARNING", "ai", "Open AI Teacher", "photo-1516321318423-f06f85e504b3"),
        ("🧭", "Student Navigator", "Choose a subject, tell EduBridge what you need today and get a practical next action based on your own priorities and topic reflections.", "YOUR NEXT STEP", "nav", "Open Student Navigator", "photo-1523240795612-9a054b0db644"),
        ("👤", "My learning profile", "Bring your qualification, subjects, interests and goals together. Add only the information you need for learning guidance.", "YOUR LEARNING CONTEXT", "", "Open My learning profile", "photo-1434030216411-0b793f4b4173"),
        ("🧩", "Career pathways", "Explore degree directions, compare subject connections and find starter projects that help turn curiosity into practical experience.", "CAREER DISCOVERY", "career", "Explore Career pathways", "photo-1521737711867-e3b97375f902"),
        ("📅", "Study planner", "Organise a flexible week around your available time, priorities and study sessions. Adjust it as your week changes.", "YOUR WEEKLY PLAN", "", "Open Study planner", "photo-1498050108023-c5249f4df085"),
        ("🌍", "Research insights", "Explore public education indicators and transparent data-science experiments. Learn what the data can—and cannot—tell you.", "DATA & DISCOVERY", "research", "Open Research insights", "photo-1551288049-bebda4e38f71"),
        ("📊", "Global Knowledge Hub", "Browse international education information and discovery resources to understand learning systems around the world.", "GLOBAL EDUCATION", "", "Open Global Knowledge Hub", "photo-1523580494863-6f3031224c94"),
        ("🧠", "Academic Profile Analyzer", "Review your self-entered academic profile and explore structured guidance. It is a planning aid, not an admissions decision or grade prediction.", "ACADEMIC DISCOVERY", "", "Open Academic Profile Analyzer", "photo-1454165804606-c3d57bc86b40"),
        ("📚", "Subject Catalogue", "Explore subject areas, descriptions and linked reference material to help you understand what different fields cover.", "SUBJECT EXPLORER", "", "Open Subject Catalogue", "photo-1507842217343-583bb7270b66"),
    ]
    for start_index in range(0, len(cards), 3):
        cols = st.columns(3, gap="medium")
        for col, card in zip(cols, cards[start_index:start_index + 3]):
            icon, title, description, tag, style, label, photo = card
            with col:
                st.markdown(
                    f'<div class="eb-destination {style}">'
                    f'<div class="eb-destination-photo" role="img" aria-label="{title} visual" style="background-image:url(https://images.unsplash.com/{photo}?auto=format&fit=crop&w=1000&q=84)"></div>'
                    f'<div class="eb-destination-icon">{icon}</div>'
                    f'<h3>{title}</h3><p>{description}</p><span class="eb-destination-tag">{tag}</span></div>',
                    unsafe_allow_html=True,
                )
                if st.button(label, key=f"welcome_{title}", use_container_width=True):
                    page_routes = {
                        "Global Knowledge Hub": "pages/1_Global_Knowledge_Hub.py",
                        "Academic Profile Analyzer": "pages/2_Academic_Profile_Analyzer.py",
                        "Subject Catalogue": "pages/3_Subject_Catalogue.py",
                    }
                    if title in page_routes:
                        st.switch_page(page_routes[title])
                    else:
                        st.session_state["navigate_to_workspace"] = title
                        st.rerun()

    st.markdown("""
    <style>
    .eb-launch-panel {
      position:relative;isolation:isolate;overflow:hidden;
      display:grid;grid-template-columns:minmax(0,1.25fr) minmax(190px,.75fr);
      gap:20px;align-items:center;margin:30px 0 34px;padding:clamp(22px,3vw,34px);
      border:1px solid #dfe6f2;border-radius:25px;
      background:linear-gradient(105deg,#f0f2ff 0%,#eaf9f7 65%,#fff 100%);
      box-shadow:0 16px 38px rgba(20,33,61,.07);
    }
    .eb-launch-panel:after {
      content:"";position:absolute;z-index:-1;right:-70px;top:-120px;width:260px;height:260px;
      border:1px solid rgba(70,88,245,.16);border-radius:50%;
      box-shadow:0 0 0 26px rgba(70,88,245,.035),0 0 0 55px rgba(70,88,245,.025);
      animation:ebLaunchOrbit 32s linear infinite;
    }
    .eb-launch-copy{position:relative;z-index:1}
    .eb-launch-kicker{display:inline-flex;padding:7px 11px;border-radius:999px;
      background:#e7e9ff;color:#4b52c7;font-size:10px;font-weight:850;letter-spacing:1.4px}
    .eb-launch-copy h2{margin:12px 0 7px!important;font-size:clamp(23px,3vw,32px)!important}
    .eb-launch-copy p{margin:0;color:#66738b;font-size:13px;line-height:1.7;max-width:620px}
    .eb-launch-art{min-height:155px;border-radius:19px;background:
      linear-gradient(100deg,rgba(17,29,60,.25),rgba(17,29,60,.05)),
      url("https://images.unsplash.com/photo-1509062522246-3755977927d7?auto=format&fit=crop&w=900&q=85") center/cover;
      box-shadow:0 12px 28px rgba(20,33,61,.12);animation:ebLaunchFloat 6s ease-in-out infinite}
    .eb-launch-hint{margin:10px 0 13px;padding:12px 15px;border:1px solid #e1e7f2;
      border-radius:14px;background:rgba(255,255,255,.82);color:#596780;font-size:13px;line-height:1.6}
    @keyframes ebLaunchOrbit{to{transform:rotate(360deg)}}
    @keyframes ebLaunchFloat{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}
    @media(max-width:700px){.eb-launch-panel{grid-template-columns:1fr;padding:20px;border-radius:20px}
      .eb-launch-art{min-height:125px;grid-row:1}.eb-launch-panel:after{right:-150px}}
    @media(prefers-reduced-motion:reduce){.eb-launch-panel:after,.eb-launch-art{animation:none!important}}
    </style>
    <section class="eb-launch-panel">
      <div class="eb-launch-copy">
        <span class="eb-launch-kicker">✦ INTERACTIVE LEARNING LAUNCHPAD</span>
        <h2>What would help you most today?</h2>
        <p>Choose the kind of support you need right now. EduBridge will take you directly to the workspace built for that next step.</p>
      </div>
      <div class="eb-launch-art" role="img" aria-label="Students learning together"></div>
    </section>
    """, unsafe_allow_html=True)
    launch_routes = {
        "Understand a topic": ("AI Teacher", "Open a guided learning space for concept explanations and worked examples."),
        "Choose my next learning step": ("Student Navigator", "Turn a subject or topic priority into a manageable action."),
        "Plan my study week": ("Study planner", "Build a flexible weekly plan around your own available time."),
        "Explore future pathways": ("Career pathways", "Discover degree directions, subject connections and starter projects."),
    }
    selected_launch = st.radio(
        "Choose your learning focus",
        list(launch_routes),
        horizontal=True,
        key="welcome_learning_launchpad",
        label_visibility="collapsed",
    )
    launch_destination, launch_description = launch_routes[selected_launch]
    st.markdown(f'<div class="eb-launch-hint">✦ <strong>{launch_destination}:</strong> {launch_description}</div>', unsafe_allow_html=True)
    if st.button(f"Continue to {launch_destination}  →", key="welcome_launch_continue", type="primary", use_container_width=True):
        st.session_state["navigate_to_workspace"] = launch_destination
        st.rerun()

    st.markdown("""
    <div class="eb-section-heading"><div><h2>Meet the two spaces that guide your learning</h2><p>One helps you understand a topic. The other helps you decide what to do next.</p></div></div>
    <article class="eb-feature-story">
      <div class="eb-feature-photo" role="img" aria-label="Student learning with a laptop" style="background-image:url(https://images.unsplash.com/photo-1516321318423-f06f85e504b3?auto=format&fit=crop&w=1400&q=88)"></div>
      <div class="eb-feature-copy">
        <span class="eb-feature-kicker">01 · AI TEACHER</span>
        <h3>Learn through questions, not just answers.</h3>
        <p>Use the AI Teacher workspace to ask about a concept, request a step-by-step explanation, work through an example, or explore a question with relevant subject context. The experience is designed as study support: check important details against your teacher, textbook and official specification.</p>
        <div class="eb-feature-points"><span>Ask and clarify concepts</span><span>Request worked examples</span><span>Explore curated evidence</span><span>Keep learning age-appropriate</span></div>
      </div>
    </article>
    <article class="eb-feature-story reverse">
      <div class="eb-feature-photo" role="img" aria-label="Students planning their studies together" style="background-image:url(https://images.unsplash.com/photo-1523240795612-9a054b0db644?auto=format&fit=crop&w=1400&q=88)"></div>
      <div class="eb-feature-copy">
        <span class="eb-feature-kicker">02 · STUDENT NAVIGATOR</span>
        <h3>Turn a big goal into one manageable action.</h3>
        <p>Choose a subject, select what would help most—understanding a concept, practising, reviewing or exploring careers—and set the time you have available. The Navigator uses your chosen subjects and topic reflections to suggest a next step. Its study signals are not formal grades or predictions.</p>
        <div class="eb-feature-points"><span>Choose a subject and focus</span><span>Set your available time</span><span>Record topic reflections</span><span>Build a revision queue</span></div>
      </div>
    </article>

    <div class="eb-section-heading"><div><h2>How the other workspaces fit together</h2><p>EduBridge connects academic discovery, planning and research without pretending to replace teachers or official sources.</p></div></div>
    <div class="eb-rhythm">
      <div class="eb-rhythm-step"><span>03 / YOUR PROFILE</span><strong>Give guidance useful context</strong><p>Add your subjects, interests and goals if you want. Your profile is a planning aid, not an official academic record.</p></div>
      <div class="eb-rhythm-step"><span>04 / CAREER PATHWAYS</span><strong>Explore possible directions</strong><p>Compare fields, degree routes and starter projects. Use the results as ideas to research, not guaranteed outcomes.</p></div>
      <div class="eb-rhythm-step"><span>05 / STUDY PLANNER</span><strong>Make a realistic weekly plan</strong><p>Turn priorities into manageable sessions, leave room for breaks and revise the plan when life changes.</p></div>
      <div class="eb-rhythm-step"><span>06 / RESEARCH INSIGHTS</span><strong>Learn from public data</strong><p>Explore indicators and experiments with transparent sources, definitions and limitations.</p></div>
      <div class="eb-rhythm-step"><span>07 / KNOWLEDGE HUB</span><strong>Discover global education</strong><p>Browse education systems and reference material to widen your understanding of study opportunities.</p></div>
      <div class="eb-rhythm-step"><span>08 / ACADEMIC TOOLS</span><strong>Explore subjects and your profile</strong><p>Use the Analyzer and Subject Catalogue to organise what you know and discover what to learn next.</p></div>
    </div>

    <div class="eb-section-heading"><div><h2>Meet your AI Teacher</h2><p>A focused learning space for understanding difficult ideas, practising questions and building stronger explanations.</p></div></div>
    <article class="eb-ai-story">
      <div class="eb-ai-story-photo" role="img" aria-label="A student learning with a laptop"></div>
      <div class="eb-ai-story-copy">
        <span>GUIDED LEARNING · STEP BY STEP</span>
        <h3>Make difficult topics feel approachable.</h3>
        <p>Use AI Teacher to explore a concept, request a worked example, practise a question and reflect on your method. When a live model is not connected, EduBridge keeps its available source-search and guided-learning tools clearly labelled rather than pretending a generated answer is available.</p>
        <ul><li>Ask focused questions with your subject and topic</li><li>Request examples and explanations at your learning level</li><li>Check important facts against textbooks and official sources</li></ul>
      </div>
    </article>

    <div class="eb-section-heading"><div><h2>A simple rhythm. Meaningful progress.</h2><p>Move between the workspaces as your learning needs change.</p></div></div>
    <div class="eb-rhythm">
      <div class="eb-rhythm-step"><span>01 / UNDERSTAND</span><strong>Make the idea click</strong><p>Break a difficult concept into clear explanations, examples and smaller questions.</p></div>
      <div class="eb-rhythm-step"><span>02 / PRACTISE</span><strong>Build understanding</strong><p>Try a question, explain your method and reflect on what you would improve.</p></div>
      <div class="eb-rhythm-step"><span>03 / GROW</span><strong>Choose what comes next</strong><p>Use your own learning reflections to choose a useful next action and plan your time.</p></div>
    </div>
    <div class="eb-welcome-footer"><strong>Built around your learning — not made-up numbers.</strong>
    <p>EduBridge keeps your learning reflections distinct from formal grades, and its research spaces explain where their data comes from. You stay in control of what you choose to share. Explore freely, check important information against official sources, and ask a trusted teacher when you need help.</p></div>
    """, unsafe_allow_html=True)
    st.caption("Start anywhere. Explore every workspace. Your learning stays in your control.")

elif page == "AI Teacher":
    render_ai_teacher(profile, supabase=supabase, user_id=str(user.id) if user else None)

elif page == "Student Navigator":
    render_student_navigator(profile, supabase=supabase, user_id=str(user.id) if user else None)

elif page == "Dashboard":
    if user and profile_ready():
        snapshot = build_learning_snapshot(profile)
        hero("Your next move starts here.", "A clear, practical home for your learning — see what you've explored and choose one useful next step.", "YOUR LEARNING HQ")
        st.markdown(
            """
            <section class="eb-dashboard-photo-strip">
              <div class="eb-dashboard-photo-main"><span>YOUR LEARNING SPACE</span><strong>Progress is built one thoughtful step at a time.</strong></div>
              <div class="eb-dashboard-photo-side"><span>PLAN · PRACTISE · EXPLORE</span></div>
            </section>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <section class="eb-dashboard-stage">
              <div class="eb-dashboard-stage-copy">
                <span class="eb-dashboard-kicker">YOUR SPACE · YOUR PACE</span>
                <h2>Good learning starts with a clear next step.</h2>
                <p>Your dashboard brings your own learning reflections, study priorities and discovery tools together. Nothing here is an admission prediction or a judgement of your ability.</p>
              </div>
            </section>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("### Pick up where you want to go")
        quick_cols = st.columns(3, gap="medium")
        quick_actions = [
            ("AI Teacher", "🤖", "Understand a topic with guided explanations."),
            ("Student Navigator", "🧭", "Turn a learning priority into a practical action."),
            ("Study planner", "📅", "Shape your week around your available time."),
        ]
        for col, (destination, icon, description) in zip(quick_cols, quick_actions):
            with col:
                st.markdown(
                    f'<div class="eb-dash-action"><span>{icon}</span><strong>{destination}</strong><p>{description}</p></div>',
                    unsafe_allow_html=True,
                )
                if st.button(f"Open {destination}", key=f"dash_primary_{destination}", use_container_width=True, type="primary" if destination == "Study planner" else "secondary"):
                    st.session_state["navigate_to_workspace"] = destination
                    st.rerun()

        st.markdown("### Explore by subject")
        st.caption("Choose a subject to open the catalogue with that subject already searched.")
        subject_launchpad = [
            ("📐", "Mathematics", "Algebra, calculus, statistics and problem-solving."),
            ("⚛️", "Physics", "Explore forces, fields, waves and energy."),
            ("🧪", "Chemistry", "Discover matter, reactions and chemical principles."),
            ("🧬", "Biology", "Explore cells, organisms and living systems."),
            ("💻", "Computer Science", "Browse programming, algorithms and computing."),
            ("🌐", "English", "Find language, literature and communication subjects."),
        ]
        for start_index in range(0, len(subject_launchpad), 3):
            subject_cols = st.columns(3, gap="medium")
            for subject_col, (subject_icon, subject_name, subject_description) in zip(
                subject_cols, subject_launchpad[start_index:start_index + 3]
            ):
                with subject_col:
                    st.markdown(
                        f'<div class="eb-dash-tool"><span>{subject_icon}</span>'
                        f'<strong>{subject_name}</strong><p>{subject_description}</p></div>',
                        unsafe_allow_html=True,
                    )
                    if st.button(
                        f"Browse {subject_name}",
                        key=f"dash_subject_{subject_name.casefold().replace(' ', '_')}",
                        use_container_width=True,
                    ):
                        st.session_state.pop("subject_catalogue_search", None)
                        st.session_state["subject_catalogue_query"] = subject_name
                        st.switch_page("pages/3_Subject_Catalogue.py")

        st.markdown("### Jump to a workspace")
        workspace_destinations = [
            "AI Teacher", "Student Navigator", "Study planner",
            "Career pathways", "Research insights", "My learning profile",
        ]
        jump_col, jump_button_col = st.columns([3, 1], gap="small")
        selected_workspace = jump_col.selectbox(
            "Choose a workspace",
            workspace_destinations,
            key="dashboard_workspace_picker",
            label_visibility="collapsed",
        )
        if jump_button_col.button(
            "Open workspace",
            key="dashboard_workspace_open",
            type="primary",
            use_container_width=True,
        ):
            st.session_state["navigate_to_workspace"] = selected_workspace
            st.rerun()

        st.markdown("### Your learning snapshot")
        st.caption("These indicators come from information you entered or reflections you recorded. They are not formal grades.")
        intelligence = build_student_intelligence(profile.get("topic_progress", []))
        metrics = st.columns(4)
        metrics[0].metric("Subjects reviewed", snapshot["subjects_rated"])
        metrics[1].metric("Topics reflected on", intelligence["topic_count"])
        metrics[2].metric("Practice attempts", intelligence["practice_attempts"])
        metrics[3].metric("Weekly time budget", f'{int(profile.get("weekly_hours", 0))} hrs')
        st.caption(f"Current self-reflection: {snapshot['confidence_label']}. You can update your profile whenever your goals or confidence change.")

        left, right = st.columns([1.15, 1], gap="large")
        with left:
            st.markdown("### Your subject pulse")
            st.caption("A view of your own confidence ratings — not exam grades or a comparison with other students.")
            ratings_frame = pd.DataFrame(
                [{"Subject": name, "Confidence": int(score)} for name, score in profile["confidence"].items()]
            ).sort_values(["Confidence", "Subject"])
            chart = px.bar(
                ratings_frame, x="Confidence", y="Subject", orientation="h",
                range_x=[0, 5], text="Confidence",
                color="Confidence", color_continuous_scale=["#ff9b83", "#9a8cf8", "#27c9d2"],
            )
            chart.update_traces(textposition="outside", cliponaxis=False, marker_line_width=0)
            chart.update_layout(
                height=max(260, 46 * len(ratings_frame)), margin=dict(l=8, r=28, t=12, b=12),
                coloraxis_showscale=False, xaxis_title="Your confidence (1–5)",
                yaxis_title="", plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                font=dict(family="DM Sans", color="#525a78"),
                xaxis=dict(range=[0, 5.6], dtick=1, gridcolor="#eef0f8", zeroline=False),
                yaxis=dict(automargin=True),
            )
            st.plotly_chart(chart, use_container_width=True, config={"displayModeBar": False})
        with right:
            st.markdown("### What could help next?")
            recommendations = build_personalised_recommendations(profile)
            with st.container(border=True):
                st.markdown("**Your current direction**")
                st.write(snapshot["pathway"])
                st.caption(f"{profile.get('level', 'Learning stage not set')} · {profile.get('programme') or 'Programme not specified'}")
                for item in recommendations["recommendations"]:
                    st.markdown(f"**{item['subject']} · {item['priority']}**")
                    st.caption(f"Why this may help: {item['reason']}")
                    st.write(item["action"])
                if recommendations["pathway_gaps"]:
                    st.markdown("**Other themes you could explore**")
                    st.caption(", ".join(recommendations["pathway_gaps"]))
                st.caption(recommendations["note"])
                if st.button("Update my learning profile", key="dash_update_profile", use_container_width=True):
                    st.session_state["navigate_to_workspace"] = "My learning profile"
                    st.rerun()

        if intelligence["topics"]:
            with st.expander("Explore your recorded topic reflections"):
                st.caption("These are descriptive learning signals based on recorded activity, not objective measures of ability.")
                topic_frame = pd.DataFrame([
                    {"Topic": f'{row["subject"]} · {row["topic"]}', "Signal": row["signal"], "Evidence": row["evidence"]}
                    for row in intelligence["topics"][:12]
                ])
                topic_chart = px.bar(
                    topic_frame, x="Signal", y="Topic", orientation="h", color="Signal",
                    color_continuous_scale=["#F29A78", "#5B4DE8", "#12A6A6"],
                    range_x=[0, 100], text="Signal",
                )
                topic_chart.update_traces(textposition="outside", cliponaxis=False)
                topic_chart.update_layout(
                    height=max(240, 36 * len(topic_frame)), margin=dict(l=8, r=28, t=8, b=8),
                    coloraxis_showscale=False, xaxis_title="Descriptive learning signal (0–100)",
                    yaxis_title="", plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                    font=dict(family="DM Sans", color="#525a78"),
                    xaxis=dict(range=[0, 110], dtick=20, gridcolor="#eef0f8", zeroline=False),
                    yaxis=dict(autorange="reversed", automargin=True),
                )
                st.plotly_chart(topic_chart, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Your topic reflection view will appear after you record a topic reflection in Student Navigator. You can use the other dashboard tools in the meantime.")

        st.markdown("### Your weekly starting points")
        plan = build_weekly_plan(profile)
        plan_cols = st.columns(min(3, len(plan)))
        for index, row in enumerate(plan):
            with plan_cols[index % len(plan_cols)]:
                st.markdown(
                    f'<div class="dash-card"><div class="card-icon">⏱️</div><h3>{row["subject"]}</h3>'
                    f'<p>{row["activity"]}</p><span class="card-meta">{row["hours"]} suggested hour(s)</span></div>',
                    unsafe_allow_html=True,
                )
        st.caption("This is a suggested allocation from your profile, not a target you must complete. Adjust it around rest, school and other responsibilities.")
        if st.button("Open the full weekly planner", key="dash_full_planner", type="primary", use_container_width=True):
            st.session_state["navigate_to_workspace"] = "Study planner"
            st.rerun()

        st.markdown("### Explore more of EduBridge")
        explore_cols = st.columns(3, gap="medium")
        explore_actions = [
            ("Career pathways", "🧩", "Explore degree directions, preparation themes and starter projects."),
            ("Research insights", "🌍", "Explore public education data and transparent research."),
            ("My learning profile", "👤", "Update your subjects, interests and confidence reflections."),
        ]
        for col, (destination, icon, description) in zip(explore_cols, explore_actions):
            with col:
                st.markdown(
                    f'<div class="eb-dash-tool"><span>{icon}</span><strong>{destination}</strong><p>{description}</p></div>',
                    unsafe_allow_html=True,
                )
                if st.button(f"Explore {destination}", key=f"dash_explore_{destination}", use_container_width=True):
                    st.session_state["navigate_to_workspace"] = destination
                    st.rerun()
        st.caption("Your dashboard uses your saved learning profile and recorded reflections. EduBridge does not predict grades, admissions or individual outcomes.")

    elif user:
        hero("Let's build your learning space.", "You are signed in. A few optional learning details will help EduBridge organise your subjects and suggest useful next steps.", "YOUR FIRST VISIT")
        st.markdown(
            """
            <section class="eb-dashboard-stage">
              <div class="eb-dashboard-stage-copy">
                <span class="eb-dashboard-kicker">START SMALL · BUILD AS YOU GO</span>
                <h2>Your first three steps, made simple.</h2>
                <p>You don't need to fill in everything at once. Start with the subjects you study and the areas where you'd like more support. You can edit your choices later.</p>
              </div>
            </section>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("### A simple route through EduBridge")
        setup_cols = st.columns(3, gap="medium")
        setup_cards = [
            ("01", "Build your learning profile", "Choose your education stage, subjects, interests and a realistic weekly time budget.", "My learning profile", "Create my profile"),
            ("02", "Explore possible directions", "Discover broad degree areas, useful preparation themes and beginner project ideas.", "Career pathways", "Explore pathways"),
            ("03", "Make a flexible plan", "Turn your priorities into manageable sessions, with room for breaks and other responsibilities.", "Study planner", "Open the planner"),
        ]
        for col, (number, title, description, destination, label) in zip(setup_cols, setup_cards):
            with col:
                st.markdown(
                    f'<div class="eb-onboard-card"><span class="eb-onboard-number">{number}</span><h3>{title}</h3><p>{description}</p></div>',
                    unsafe_allow_html=True,
                )
                if st.button(label, key=f"dash_onboard_{number}", use_container_width=True, type="primary" if number == "01" else "secondary"):
                    st.session_state["navigate_to_workspace"] = destination
                    st.rerun()
        st.markdown("### What each learning tool does")
        tool_cols = st.columns(2, gap="medium")
        onboarding_tools = [
            ("🤖", "AI Teacher", "Ask learning questions and work through explanations."),
            ("🧭", "Student Navigator", "Organise priorities and reflect on topics you're learning."),
            ("📚", "Subject Catalogue", "Browse subject areas and discover what they cover."),
            ("🧪", "Research insights", "Explore public datasets and reproducible research examples."),
        ]
        for col, (icon, title, description) in zip(tool_cols * 2, onboarding_tools):
            with col:
                st.markdown(
                    f'<div class="eb-dash-tool"><span>{icon}</span><strong>{title}</strong><p>{description}</p></div>',
                    unsafe_allow_html=True,
                )
        st.info("Your dashboard will show personal learning summaries after you save a profile. We don't fill empty spaces with invented scores or activity.")
        st.caption("Only enter education details you need for guidance. Avoid passwords, identity numbers, private documents and other sensitive information.")

    else:
        hero("Welcome to your learning starting point.", "Explore learning tools, discover possible directions and see how EduBridge works — you can look around before deciding whether to create an account.", "EXPLORE EDUBRIDGE")
        st.markdown(
            """
            <section class="eb-dashboard-stage">
              <div class="eb-dashboard-stage-copy">
                <span class="eb-dashboard-kicker">OPEN LEARNING · CLEAR NEXT STEPS</span>
                <h2>Not sure where to begin? Start with curiosity.</h2>
                <p>Explore broad career directions, learn how education data is used, or see the tools available to help organise your learning. You can explore public workspaces without signing in.</p>
              </div>
            </section>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("### Choose a first step")
        guest_cols = st.columns(3, gap="medium")
        guest_actions = [
            ("🧩", "Explore career pathways", "Browse degree directions, subject connections and small project ideas.", "Career pathways"),
            ("🌍", "Explore education research", "See public education data and understand what research results can and cannot tell us.", "Research insights"),
            ("🤖", "Meet the AI Teacher", "Explore the learning assistant and its guided explanation workspace.", "AI Teacher"),
        ]
        for col, (icon, title, description, destination) in zip(guest_cols, guest_actions):
            with col:
                st.markdown(
                    f'<div class="eb-onboard-card"><span class="eb-onboard-icon">{icon}</span><h3>{title}</h3><p>{description}</p></div>',
                    unsafe_allow_html=True,
                )
                if st.button(f"Open {destination}", key=f"dash_guest_{destination}", use_container_width=True):
                    st.session_state["navigate_to_workspace"] = destination
                    st.rerun()
        st.markdown("### How a personalised learning journey works")
        journey_cols = st.columns(3, gap="medium")
        journey = [
            ("01", "Reflect", "Choose subjects and describe where you'd like more support."),
            ("02", "Explore", "Compare learning resources, subject areas and broad career directions."),
            ("03", "Plan", "Build a flexible study plan from your own priorities and available time."),
        ]
        for col, (number, title, description) in zip(journey_cols, journey):
            with col:
                st.markdown(
                    f'<div class="eb-onboard-card"><span class="eb-onboard-number">{number}</span><h3>{title}</h3><p>{description}</p></div>',
                    unsafe_allow_html=True,
                )
        st.markdown('<div class="eb-onboard-note"><strong>When you are ready for a personalised workspace</strong><p>Sign in, review the account requirements, then create a learning profile. Your profile is used for your own guidance; it is not used to rank you against other students.</p></div>', unsafe_allow_html=True)
        if st.button("Go to account & privacy", key="dash_guest_account", type="primary", use_container_width=True):
            st.session_state["navigate_to_workspace"] = "Account & privacy"
            st.rerun()
        st.caption("Account and external service eligibility requirements may apply. If you are under 18, involve a parent or guardian before creating an online account.")

elif page == "My learning profile":
    if not user:
        st.warning("You can explore the app, but sign in or create an account before saving a permanent learning profile. Open Account & privacy in the sidebar.")
    hero("Tell us about your learning.", "A few details help organise your subjects and suggest practical next steps.", "YOUR PROFILE")
    st.markdown("### Education and interests")
    with st.form("learner_profile_form"):
        col1, col2 = st.columns(2)
        countries = get_countries()
        with col1:
            country_default = "Pakistan" if "Pakistan" in countries else countries[0]
            country = st.selectbox("Country or territory", countries, index=countries.index(country_default), help="Country list uses ISO country names. Choose the country where you currently study.")
            level = st.selectbox("Current education level", LEVELS + ["Primary school", "Upper secondary / college", "Postgraduate", "Doctoral", "Technical / vocational"], index=2)
            institution = st.text_input("School, college or university (optional)", max_chars=100)
            qualification_options = get_qualification_options(country)
            qualification = st.selectbox("Education system / qualification", qualification_options)
            custom_qualification = st.text_input("If not listed, enter your curriculum or awarding body (optional)", max_chars=100)
        with col2:
            pathway = st.selectbox("Field you're exploring", FIELDS_OF_INTEREST + list(PATHWAYS.keys()))
            programme = st.text_input("Programme / group (optional)", placeholder="e.g. Pre-Medical, A Levels, IB Diploma, BS Computer Science")
            current_year = st.text_input("Current class, year or semester", placeholder="e.g. Grade 11, A2, Year 2 / Semester 3")
            weekly_hours = st.slider("Available study hours per week", 1, 60, 8, help="Choose a realistic total. The planner will distribute this time; it is not a target.")
        available = get_subject_options()
        suggested = [subject for subject in PATHWAYS.get(pathway, PATHWAYS["Computer Science & AI"])["focus"] if subject in available]
        subjects = st.multiselect("Subjects you're currently studying", available, default=suggested[:min(3, len(suggested))], help="Search the catalogue or add a custom subject below.")
        custom_subject_text = st.text_input("Add another subject (optional)", max_chars=80, placeholder="Type a subject not shown above")
        if custom_subject_text.strip() and custom_subject_text.strip() not in subjects:
            subjects = subjects + [custom_subject_text.strip()]
        study_days = st.multiselect("Days you usually have time to study", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], default=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"])
        session_minutes = st.select_slider("Preferred study-session length", options=[15, 20, 25, 30, 40, 45, 50, 60, 75, 90, 120], value=45, format_func=lambda value: f"{value} min")
        st.markdown("#### How confident do you currently feel?")
        st.caption("Rate your own confidence from 1 (need more support) to 5 (comfortable). This is for planning, not grading.")
        ratings = {}
        latest_results = {}
        rating_cols = st.columns(2)
        for index, subject in enumerate(subjects):
            with rating_cols[index % 2]:
                ratings[subject] = st.slider(subject + " · confidence", 1, 5, 3, key=f"profile_rating_{subject}")
                latest_results[subject] = st.text_input(subject + " · latest result (optional)", max_chars=30, key=f"profile_result_{subject}", placeholder="e.g. A, B, 82%, 3.4 GPA")
        submitted = st.form_submit_button("Save my learning profile", type="primary", use_container_width=True)
    if submitted:
        if not subjects:
            st.error("Please choose at least one subject.")
        else:
            new_profile = {
                "country": country, "level": level, "institution": institution.strip(),
                "qualification": qualification, "custom_qualification": custom_qualification.strip(),
                "board": custom_qualification.strip() or qualification,
                "pathway": pathway, "programme": programme.strip(), "current_year": current_year.strip(),
                "weekly_hours": weekly_hours, "study_days": study_days,
                "session_minutes": session_minutes, "subjects": subjects,
                "confidence": ratings, "latest_results": latest_results, "updated": date.today().isoformat(),
            }
            if not user:
                st.error("Sign in first so this profile can be saved to your private account.")
            else:
                try:
                    save_learner_profile(supabase, str(user.id), new_profile)
                    st.session_state.learner_profile = new_profile
                    st.success("Your learning profile has been saved to your account.")
                    st.rerun()
                except Exception:
                    st.error("Profile storage is not ready. Run supabase/schema.sql in your Supabase project and check Streamlit secrets.")
    if profile_ready():
        st.divider()
        snapshot = build_learning_snapshot(st.session_state.learner_profile)
        a, b, c = st.columns(3)
        a.metric("Subjects reviewed", snapshot["subjects_rated"])
        b.metric("Average self-rating", f'{snapshot["average_confidence"]:.1f} / 5')
        c.metric("Learning stage", snapshot["confidence_label"])
        if any(value.strip() for value in st.session_state.learner_profile.get("latest_results", {}).values()):
            st.markdown("#### Your latest self-reported results")
            result_rows = [{"Subject": subject, "Result": value or "Not entered", "Confidence": f"{st.session_state.learner_profile['confidence'][subject]}/5"} for subject, value in st.session_state.learner_profile["latest_results"].items()]
            st.dataframe(pd.DataFrame(result_rows), use_container_width=True, hide_index=True)
        st.caption("Your profile is saved in your private Supabase account when signed in.")
        pdf_bytes = build_profile_pdf(st.session_state.learner_profile)
        st.download_button(
            "Download my learning profile (PDF)",
            data=pdf_bytes,
            file_name="edubridge_learning_profile.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True,
            help="A printable summary of the learning information you entered.",
        )
        with st.expander("Need a machine-readable backup?"):
            st.download_button(
                "Download profile data (JSON)",
                data=json.dumps(st.session_state.learner_profile, indent=2),
                file_name="edubridge_learning_profile.json",
                mime="application/json",
                help="JSON is intended for data portability and technical use.",
            )

elif page == "Career pathways":
    hero("Explore your next chapter.", "Search career sectors, connect them to the subjects you enjoy, and discover degree directions and starter projects.", "CAREER DISCOVERY STUDIO")
    search_col, subject_col = st.columns([1.2, 1], gap="medium")
    with search_col:
        career_query = st.text_input("Search careers, degrees or sectors", placeholder="Try: data science, health, design, finance…", key="career_search_query")
    with subject_col:
        career_subjects = st.multiselect("Explore through subjects", get_subject_options(), key="career_subject_filter", placeholder="Choose Mathematics, Physics, Biology…")
    pathway_names = search_pathways(career_query, career_subjects)
    if not pathway_names:
        st.info("No exact matches yet. Clear one filter or try a broader subject or career term.")
        pathway_names = search_pathways()
    if st.session_state.get("career_pathway_select") not in pathway_names:
        st.session_state.pop("career_pathway_select", None)
    selected = st.selectbox("Choose a field to explore", pathway_names, key="career_pathway_select")
    item = PATHWAYS[selected]
    pathway_art = {
        "Engineering": ("⚙️", "Design, test and improve the systems people rely on."),
        "Computer Science & AI": ("💻", "Turn logic, code and data into useful tools."),
        "Medicine & Health Sciences": ("🧬", "Explore life sciences, evidence and human wellbeing."),
        "Economics & Business": ("📈", "Understand choices, markets and how organisations work."),
        "Natural Sciences & Biotechnology": ("🔬", "Ask scientific questions and investigate the natural world."),
        "Social Sciences & Education": ("🌍", "Understand people, communities and how learning happens."),
        "Architecture & Design": ("🎨", "Shape spaces, products and digital experiences around people."),
    }
    icon, tagline = pathway_art.get(selected, ("✨", "Explore a field through curiosity and practical learning."))
    career_visuals = {
        "Engineering": "photo-1581091226825-a6a2a5aee158",
        "Computer Science & AI": "photo-1518770660439-4636190af475",
        "Medicine & Health Sciences": "photo-1576091160399-112ba8d25d1d",
        "Economics & Business": "photo-1460925895917-afdab827c52f",
        "Natural Sciences & Biotechnology": "photo-1532094349884-543bc11b234d",
        "Social Sciences & Education": "photo-1524178232363-1b5f8f0a0d5f",
        "Architecture & Design": "photo-1511818966892-d7d671e672a2",
    }
    visual_id = career_visuals.get(selected, "photo-1451187580459-43490279c0fa")
    st.markdown(
        """
        <style>
        .eb-career-hero {
          position:relative;isolation:isolate;overflow:hidden;min-height:285px;
          display:flex;align-items:center;padding:clamp(25px,4vw,43px);
          margin:12px 0 25px;border-radius:26px;color:#fff;
          background-position:center,center;background-size:cover;
          border:1px solid rgba(255,255,255,.22);
          box-shadow:0 24px 58px rgba(23,39,82,.17);
          transition:background-position .45s ease,box-shadow .3s ease;
        }
        .eb-career-hero:hover {background-position:center,54% center;box-shadow:0 29px 68px rgba(23,39,82,.23)}
        .eb-career-hero:before {
          content:"";position:absolute;inset:0;z-index:-1;pointer-events:none;
          background:radial-gradient(circle at 82% 20%,rgba(119,239,222,.27),transparent 28%);
          animation:ebCareerGlow 7s ease-in-out infinite alternate;
        }
        .eb-career-hero:after {
          content:"";position:absolute;z-index:-1;right:8%;top:17%;width:160px;height:160px;
          border:1px solid rgba(255,255,255,.34);border-radius:50%;
          box-shadow:0 0 0 22px rgba(255,255,255,.06),0 0 0 46px rgba(255,255,255,.035);
          animation:ebCareerOrbit 34s linear infinite;
        }
        .eb-career-copy{position:relative;z-index:1;max-width:720px}
        .eb-career-kicker{display:inline-flex;align-items:center;gap:8px;padding:7px 11px;
          border-radius:999px;border:1px solid rgba(219,255,180,.34);
          background:rgba(219,255,180,.11);color:#e5ffb4;font-size:10px;
          font-weight:850;letter-spacing:1.55px}
        .eb-career-hero h2{color:#fff!important;font-size:clamp(32px,4.2vw,48px)!important;
          line-height:1.05!important;letter-spacing:-.055em!important;margin:16px 0 10px!important}
        .eb-career-hero p{color:#e9efff!important;font-size:14px;line-height:1.75;
          max-width:620px;margin:0}
        .eb-career-tags{display:flex;flex-wrap:wrap;gap:8px;margin-top:17px}
        .eb-career-tags span{padding:7px 11px;border-radius:999px;
          border:1px solid rgba(255,255,255,.25);background:rgba(255,255,255,.12);
          color:#fff;font-size:10px;font-weight:750;backdrop-filter:blur(10px)}
        .eb-career-note{padding:15px 18px;margin:0 0 20px;border-radius:16px;
          border:1px solid #dfe7f3;background:linear-gradient(110deg,#f0f2ff,#eaf9f7);
          color:#52617d;font-size:13px;line-height:1.7}
        .eb-career-note strong{color:#283c77}
        @keyframes ebCareerGlow{from{opacity:.5;transform:translateX(-.5%)}to{opacity:1;transform:translateX(.5%)}}
        @keyframes ebCareerOrbit{to{transform:rotate(360deg)}}
        @media(max-width:700px){
          .eb-career-hero{min-height:235px;padding:23px 19px;border-radius:20px;background-position:center,62% center}
          .eb-career-hero:after{right:-80px;opacity:.55}
          .eb-career-hero h2{font-size:clamp(29px,8vw,38px)!important}
        }
        @media(prefers-reduced-motion:reduce){
          .eb-career-hero:before,.eb-career-hero:after{animation:none!important}
          .eb-career-hero{transition:none!important}
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<section class="eb-career-hero" style="background-image:linear-gradient(105deg,rgba(13,22,52,.96),rgba(37,53,113,.84) 58%,rgba(13,126,132,.56)),url(https://images.unsplash.com/{visual_id}?auto=format&fit=crop&w=2000&q=88)">'
        f'<div class="eb-career-copy"><span class="eb-career-kicker">✦ CAREER DISCOVERY · EXPLORE WITHOUT PRESSURE</span>'
        f'<h2>{icon} {selected}</h2><p>{tagline} Explore the possibilities, build useful foundations and choose a small next step at your own pace.</p>'
        f'<div class="eb-career-tags"><span>◎ Subject connections</span><span>↗ Degree directions</span><span>✦ Starter projects</span></div>'
        f'</div></section>'
        '<div class="eb-career-note"><strong>There is no single “right” path.</strong> Use these ideas to explore and ask better questions—not as a suitability score, a promise of admission or a fixed career recommendation. Requirements vary, so verify details with official institutions.</div>',
        unsafe_allow_html=True,
    )
    st.markdown("### Your field at a glance")
    st.write(item["description"])
    overview_cols = st.columns(3, gap="medium")
    overview = [
        ("🧭", "Preparation themes", f"{len(item['focus'])} broad subject areas"),
        ("🎓", "Degree directions", f"{len(item['degrees'])} degree areas to research"),
        ("🛠️", "Starter projects", f"{len(item['projects'])} practical ideas"),
    ]
    for col, (tile_icon, title, detail) in zip(overview_cols, overview):
        with col:
            st.markdown(
                f'<div class="pathway-tile"><div class="tile-icon">{tile_icon}</div>'
                f'<h4>{title}</h4><p>{detail}</p></div>',
                unsafe_allow_html=True,
            )
    st.markdown("### Turn curiosity into a next step")
    next_a, next_b, next_c = st.columns(3, gap="medium")
    with next_a:
        if st.button("Explore this field with AI Teacher", key="career_open_ai_teacher", use_container_width=True):
            st.session_state["navigate_to_workspace"] = "AI Teacher"
            st.rerun()
    with next_b:
        if st.button("Build a study plan", key="career_open_study_planner", use_container_width=True):
            st.session_state["navigate_to_workspace"] = "Study planner"
            st.rerun()
    with next_c:
        if st.button("Compare another pathway", key="career_compare_pathways", use_container_width=True):
            st.session_state["career_pathway_select"] = pathway_names[(pathway_names.index(selected) + 1) % len(pathway_names)] if len(pathway_names) > 1 else selected
            st.rerun()

    left, right = st.columns([1, 1], gap="large")
    with left:
        st.markdown("### Skills & preparation")
        st.caption("These are broad exploration themes, not a universal admissions checklist.")
        chips = "".join(f'<span class="pathway-chip">{subject}</span>' for subject in item["focus"])
        st.markdown(chips, unsafe_allow_html=True)
        st.markdown("### Degree areas to investigate")
        for index, degree in enumerate(item["degrees"], start=1):
            st.markdown(f"**{index:02d} · {degree}**")
    with right:
        st.markdown("### Try a starter project")
        for index, project in enumerate(item["projects"], start=1):
            with st.container(border=True):
                st.markdown(f"**{index:02d} · {project}**")
                st.caption("Keep the scope small: define one question, build a first version and document what you learn.")
        st.markdown("### Free learning resources")
        for resource_title, resource_url in item.get("resources", []):
            st.markdown(f"- [{resource_title}]({resource_url})")
    if profile_ready():
        st.markdown("### How this connects with your learning profile")
        matches = [subject for subject in item["focus"] if subject in profile.get("subjects", [])]
        missing = [subject for subject in item["focus"] if subject not in profile.get("subjects", [])]
        match_cols = st.columns(2)
        match_cols[0].metric("Themes already in your profile", len(matches))
        match_cols[1].metric("Other themes to explore", len(missing))
        if matches:
            st.success("Already in your profile: " + ", ".join(matches))
        if missing:
            st.info("Not currently listed in your profile: " + ", ".join(missing))
        st.caption("This compares names in your self-reported subject list; it is not a suitability score or admissions assessment.")
        if st.button("Build a study plan around my profile", type="primary", use_container_width=True):
            st.session_state["navigate_to_workspace"] = "Study planner"
            st.rerun()
    else:
        st.info("You can explore every pathway without an account. Add a learning profile later if you want to compare these themes with your own subjects.")
    st.caption("University entry requirements vary by country, institution and programme. Always verify them on the official university website.")

elif page == "Study planner":
    hero("Make your week work for you.", "A flexible study studio that turns your goals into manageable focus sessions — with room for rest, responsibilities and real life.", "YOUR WEEKLY RESET")
    st.markdown(
        """
        <section class="planner-visual-hero">
          <div class="planner-visual-copy">
            <span class="planner-kicker">PLAN · LEARN · REFLECT</span>
            <h2>A calmer way to make progress.</h2>
            <p>Build a week that fits your life. Start small, adjust as you go, and treat this plan as a helpful guide — never a rulebook.</p>
            <div class="planner-visual-tags"><span>Flexible sessions</span><span>Clear priorities</span><span>Room to recharge</span></div>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )
    if not profile_ready():
        st.markdown('<div class="dash-band"><strong>Your planner starts with your learning profile.</strong><br><span class="small-muted">Add subjects, reflect on confidence and choose a realistic weekly study budget. EduBridge will then build a suggested allocation.</span></div>', unsafe_allow_html=True)
        if st.button("Create my learning profile", type="primary", use_container_width=True):
            st.session_state["navigate_to_workspace"] = "My learning profile"
            st.rerun()
    else:
        plan = build_weekly_plan(profile)
        total = sum(int(row["hours"]) for row in plan)
        weekly_budget = int(profile.get("weekly_hours", 0))
        st.markdown("### Your week, at a glance")
        k1, k2, k3 = st.columns(3)
        k1.metric("Suggested focus time", f"{total} hrs", help="A suggested allocation based on your own weekly budget.")
        k2.metric("Subjects in focus", len(plan))
        k3.metric("Your weekly budget", f"{weekly_budget} hrs")
        st.caption("Your schedule is a starting point. You can change it whenever your timetable, energy or responsibilities change.")

        overview_left, overview_right = st.columns([1.2, 1], gap="large")
        with overview_left:
            st.markdown("#### Where your time could go")
            plan_frame = pd.DataFrame(plan).rename(columns={"subject": "Subject", "hours": "Hours", "activity": "Suggested activity"})
            plan_chart = px.bar(
                plan_frame, x="Hours", y="Subject", orientation="h", text="Hours",
                color="Subject", color_discrete_sequence=["#6757f5", "#27c9d2", "#ff8d75"],
            )
            plan_chart.update_traces(textposition="outside", cliponaxis=False, marker_line_width=0)
            plan_chart.update_layout(
                height=max(240, 68 * len(plan)), margin=dict(l=8, r=28, t=12, b=8),
                showlegend=False, xaxis_title="Suggested hours this week", yaxis_title="",
                xaxis=dict(dtick=1, gridcolor="#eef0f8", zeroline=False),
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                font=dict(family="DM Sans", color="#525a78"),
            )
            st.plotly_chart(plan_chart, use_container_width=True, config={"displayModeBar": False})
        with overview_right:
            st.markdown("#### Your planning principles")
            st.markdown(
                '<div class="planner-principle"><span>01</span><div><strong>Start with the important</strong><p>Give extra attention to topics you want to strengthen.</p></div></div>'
                '<div class="planner-principle"><span>02</span><div><strong>Keep sessions manageable</strong><p>Short, focused blocks can be easier to begin and repeat.</p></div></div>'
                '<div class="planner-principle"><span>03</span><div><strong>Leave breathing room</strong><p>Breaks and open time are part of a sustainable plan.</p></div></div>',
                unsafe_allow_html=True,
            )

        st.markdown("### Your seven-day focus board")
        st.caption("Choose a date in the week you want to plan. The board uses your selected study days from your learning profile.")
        week_start = st.date_input("Choose a date in your planning week", value=date.today(), key="planner_week_start")
        day_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        monday = week_start - timedelta(days=week_start.weekday())
        selected_days = profile.get("study_days", day_names)
        available_days = [day for day in day_names if day in selected_days] or day_names
        session_minutes = max(15, min(120, int(profile.get("session_minutes", 60))))
        blocks = []
        for row in plan:
            remaining_minutes = int(row["hours"]) * 60
            while remaining_minutes > 0:
                duration = min(session_minutes, remaining_minutes)
                blocks.append({"subject": row["subject"], "activity": row["activity"], "minutes": duration})
                remaining_minutes -= duration
        calendar = {day: [] for day in day_names}
        for index, block in enumerate(blocks):
            calendar[available_days[index % len(available_days)]].append(block)

        completed = 0
        for row_index in range(0, 7, 2):
            day_cols = st.columns(2, gap="medium")
            for offset, day in enumerate(day_names[row_index:row_index + 2]):
                with day_cols[offset]:
                    day_date = monday + timedelta(days=day_names.index(day))
                    entries = calendar[day]
                    is_selected = day in available_days
                    day_status = "Planned focus" if entries else ("Available for rest or catch-up" if is_selected else "Your selected day off")
                    st.markdown(
                        f'<div class="week-day"><div class="day-label">{day} · {day_date.strftime("%d %b")}</div>'
                        f'<div class="day-count">{len(entries)} <span style="font-size:12px;font-weight:600">focus block(s)</span></div>'
                        f'<div class="day-empty">{day_status}</div></div>',
                        unsafe_allow_html=True,
                    )
                    if entries:
                        for block_index, block in enumerate(entries):
                            key = f"planner_done_{monday.isoformat()}_{day}_{block_index}"
                            st.checkbox(
                                f"{block['subject']} · {block['minutes']} min",
                                key=key,
                                help=block["activity"],
                            )
                            completed += int(bool(st.session_state.get(key, False)))
        st.markdown('<div class="planner-progress"><strong>Progress, without pressure</strong><br><span class="small-muted">Ticks are a temporary checklist for this browser session, not a grade or a measure of your ability.</span></div>', unsafe_allow_html=True)
        progress_cols = st.columns(2)
        progress_cols[0].metric("Sessions checked", f"{completed} / {len(blocks)}")
        progress_cols[1].metric("Checklist progress", f"{(completed / len(blocks) * 100):.0f}%" if blocks else "0%")
        st.progress(completed / len(blocks) if blocks else 0.0)

        st.markdown("### Ideas for each subject")
        for row in plan:
            with st.expander(f"{row['subject']} · {row['hours']} suggested hour(s)"):
                st.write(row["activity"])
                st.caption("A useful session can include a quick recall exercise, a few practice questions and a short note about what to revisit. Take breaks whenever you need them.")
        st.info("Missed a session? No problem. Move it, shorten it or leave it out. Your plan should support your learning — not compete with your wellbeing.")
        st.caption("The allocation is generated from your saved learning profile. Checklist ticks are temporary and clear when the browser session ends.")

elif page == "Research insights":
    render_research_lab(hero, profile=profile)

elif page == "Account & privacy":
    hero("Your account, your learning space.", "Understand how sign-in works, what is saved and how to troubleshoot verification safely.", "ACCOUNT & PRIVACY")
    if not supabase:
        st.error("Supabase is not connected. Check the [deployment guide](https://github.com/MuhammadRafiq215/EduBridge-AI/blob/main/docs/DEPLOYMENT.md) and Streamlit Secrets.")
        st.code('[supabase]\nurl = "https://YOUR-PROJECT.supabase.co"\nanon_key = "YOUR_SUPABASE_PUBLISHABLE_OR_ANON_KEY"', language="toml")
        st.warning("Never use a service-role key in this app. Keep row-level security enabled.")
    elif user:
        st.success(f"Signed in as {user.email}")
        st.write("Your profile is stored in the private student_profiles table and protected by row-level security.")
        if st.button("Delete my saved learning profile"):
            try:
                delete_learner_profile(supabase, str(user.id))
                st.session_state.learner_profile = None
                st.success("Your saved profile has been deleted.")
                st.rerun()
            except Exception as exc:
                st.error(auth_error_message(exc, "storage"))
        st.caption("Deleting the profile does not delete the login account; full account deletion needs a separately secured server-side process.")
    else:
        sign_in_tab, create_tab = st.tabs(["Sign in", "Create account"])
        with sign_in_tab:
            with st.form("sign_in_form"):
                email = st.text_input("Email address")
                password = st.text_input("Password", type="password")
                login = st.form_submit_button("Sign in", type="primary", use_container_width=True)
            if login:
                if not email.strip() or not password:
                    st.error("Enter both your email address and password.")
                else:
                    try:
                        response = supabase.auth.sign_in_with_password({"email": email.strip(), "password": password})
                        if response.session:
                            save_auth_session(response.session)
                            st.rerun()
                        st.error("No active session was returned. Your email may still need confirmation.")
                    except Exception as exc:
                        st.error(auth_error_message(exc, "signin"))
        with create_tab:
            st.write("Use an email address you can access. Do not enter identity numbers, home addresses or private documents.")
            with st.form("create_account_form"):
                new_email = st.text_input("Email address", key="signup_email")
                new_password = st.text_input("Password (at least 10 characters)", type="password", key="signup_password")
                confirm = st.text_input("Confirm password", type="password", key="signup_confirm")
                accepted = st.checkbox("I understand my learning profile will be stored in my account.")
                adult_review = st.checkbox("I am 18 or older, or my parent/guardian has reviewed and approved my use of this account.")
                signup = st.form_submit_button("Create account", type="primary", use_container_width=True)
            if signup:
                if not accepted:
                    st.error("Please confirm the profile-storage notice.")
                elif not adult_review:
                    st.error("Please ask a parent or guardian to review and approve account use if you are under 18.")
                elif "@" not in new_email or "." not in new_email.rsplit("@", 1)[-1]:
                    st.error("Enter a valid email address.")
                elif len(new_password) < 10:
                    st.error("Use a password with at least 10 characters.")
                elif new_password != confirm:
                    st.error("The passwords do not match.")
                else:
                    try:
                        response = supabase.auth.sign_up({"email": new_email.strip(), "password": new_password})
                        if response.session:
                            save_auth_session(response.session)
                            st.success("Your account is ready.")
                            st.rerun()
                        st.success("If this address is eligible for registration, Supabase will send a confirmation email. Check Inbox, Spam and Promotions before requesting another message.")
                        st.info("Important: Supabase's built-in email service is limited to authorised project-team addresses and currently allows only two emails per hour across the project. For other recipients, the project owner must configure a supported custom SMTP provider.")
                    except Exception as exc:
                        st.error(auth_error_message(exc, "signup"))
            st.markdown("#### Didn't receive a confirmation email?")
            with st.form("resend_confirmation_form"):
                resend_email = st.text_input("Email address used for registration", key="resend_signup_email")
                resend = st.form_submit_button("Request another confirmation email", use_container_width=True)
            if resend:
                if "@" not in resend_email or "." not in resend_email.rsplit("@", 1)[-1]:
                    st.error("Enter the email address used during registration.")
                else:
                    try:
                        supabase.auth.resend({"type": "signup", "email": resend_email.strip()})
                        st.success("If a confirmation message can be sent for this address, Supabase will send a fresh one. Check Inbox, Spam and Promotions.")
                    except Exception as exc:
                        st.error(auth_error_message(exc, "resend"))
            st.caption("If the message still does not arrive, the project owner should check Supabase → Authentication → Logs and configure custom SMTP. Do not disable email confirmation as a workaround.")
    st.markdown("### Privacy")
    st.markdown("- Passwords are managed by Supabase Auth, not stored in learner profiles.")
    st.markdown("- Only enter education information needed for guidance; avoid sensitive personal details.")
    st.markdown("- Row-level security limits each account to its own profile.")
    st.markdown("- If you are under 18, involve a parent or guardian before creating an online account.")

elif page == "Student feedback":
    hero(
        "Help us make learning feel better.",
        "Tell us what worked, what felt confusing and what you would improve. Your feedback helps shape the next version.",
        "STUDENT VOICE",
    )
    st.markdown(
        '<div class="pathway-banner"><div class="pathway-icon">💬</div>'
        '<h2>Your experience matters.</h2>'
        '<p>Short, honest feedback is more useful than perfect feedback. You can submit without creating an account.</p></div>',
        unsafe_allow_html=True,
    )
    st.info(
        "Privacy first: this form does not ask for your name, email, phone number or school. "
        "Do not include personal details, passwords, identity numbers, private documents or information about another student. "
        "Submissions are stored for the project owner to review; other visitors cannot read them."
    )
    if not supabase:
        st.warning(
            "The feedback inbox needs the Supabase connection already used by EduBridge AI. "
            "Check the Streamlit Secrets setup in the deployment guide."
        )
    else:
        with st.form("student_feedback_form", clear_on_submit=True):
            category = st.selectbox(
                "What would you like to tell us?",
                sorted(ALLOWED_CATEGORIES),
            )
            workspace = st.selectbox(
                "Which part are you reviewing?",
                sorted(ALLOWED_WORKSPACES),
            )
            rating = st.radio(
                "How was your overall experience?",
                [1, 2, 3, 4, 5],
                horizontal=True,
                format_func=lambda value: f"{value} / 5",
            )
            message = st.text_area(
                "Your suggestion or issue",
                placeholder="For example: I liked the pathway ideas, but I could not find the next step…",
                max_chars=1000,
                help="Please write 10–1,000 characters. Do not include personal or sensitive information.",
            )
            confirmed = st.checkbox(
                "I have not included personal, identifying or sensitive information."
            )
            submitted = st.form_submit_button(
                "Send feedback",
                type="primary",
                use_container_width=True,
            )
        if submitted:
            if not confirmed:
                st.error("Please confirm that your feedback contains no personal or sensitive information.")
            else:
                payload, error = validate_feedback(category, workspace, rating, message)
                if error:
                    st.error(error)
                else:
                    try:
                        supabase.table("student_feedback").insert(payload).execute()
                        st.success("Thank you — your feedback has been submitted.")
                        st.caption("No contact details were requested. The form stores only the page, category, rating and comment you submitted.")
                    except Exception:
                        st.error(
                            "The feedback inbox is not ready yet. The project owner needs to run "
                            "supabase/feedback_schema.sql once in the Supabase SQL Editor."
                        )
                        with st.expander("Setup instructions"):
                            st.markdown(
                                "[Open the feedback database setup file on GitHub](https://github.com/MuhammadRafiq215/EduBridge-AI/blob/main/supabase/feedback_schema.sql)"
                            )
    st.caption(
        "Feedback is for improving the website's usability. It is not used to assess students or predict academic outcomes."
    )

elif page == "About EduBridge":
    hero(
        "A learning studio built around your next step.",
        "Explore how EduBridge brings guided learning, student reflection, academic discovery and transparent data science together in one connected space.",
        "MEET EDUBRIDGE",
    )
    st.markdown(
        '<div class="eb-about-quote"><strong>THE IDEA</strong>'
        '<p>Learning is more than a result. It is the questions you ask, the ideas you practise, the choices you explore and the progress you make one step at a time.</p></div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="eb-about-section"><span class="eb-about-kicker">01 · THE BIG PICTURE</span></div>', unsafe_allow_html=True)
    st.subheader("One place for the whole learning journey")
    st.write(
        "EduBridge AI is a student-centred learning and educational data-science prototype. "
        "It is designed to help learners understand difficult topics, organise their learning, "
        "explore academic directions and inspect education information with clear source notes."
    )
    intro_cols = st.columns(3, gap="medium")
    intro_cards = [
        ("https://images.unsplash.com/photo-1509062522246-3755977927d7?auto=format&fit=crop&w=900&q=85",
         "Learn with curiosity", "Ask questions, unpack concepts and use guided practice to strengthen understanding."),
        ("https://images.unsplash.com/photo-1523240795612-9a054b0db644?auto=format&fit=crop&w=900&q=85",
         "Plan with purpose", "Bring subjects, priorities and available time into a flexible learning plan."),
        ("https://images.unsplash.com/photo-1498050108023-c5249f4df085?auto=format&fit=crop&w=900&q=85",
         "Explore what is next", "Discover possible academic and career directions while keeping decisions in your hands."),
    ]
    for col, (photo, title, description) in zip(intro_cols, intro_cards):
        with col:
            st.image(photo, use_container_width=True)
            st.markdown(f"#### {title}")
            st.write(description)

    st.markdown('<div class="eb-about-section"><span class="eb-about-kicker">02 · YOUR LEARNING WORKSPACES</span></div>', unsafe_allow_html=True)
    st.subheader("Explore the tools that work together")
    workspace_rows = [
        (
            "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?auto=format&fit=crop&w=1100&q=85",
            "AI Teacher",
            "Explore concepts with guided explanations and question-led learning. Treat generated explanations as study support and check important facts against trusted learning materials.",
            "Student Navigator",
            "Turn a learning priority into a manageable next action. Reflect on topics and use your own choices to shape the next step.",
        ),
        (
            "https://images.unsplash.com/photo-1434030216411-0b793f4b4173?auto=format&fit=crop&w=1100&q=85",
            "My learning profile",
            "Organise your subjects, interests and self-reported confidence. Your profile is a planning aid, not a formal academic record.",
            "Study planner",
            "Build a flexible week around the time you actually have. Adjust sessions, leave room for breaks and use the checklist without turning it into a grade.",
        ),
        (
            "https://images.unsplash.com/photo-1521737711867-e3b97375f902?auto=format&fit=crop&w=1100&q=85",
            "Career pathways",
            "Browse broad fields, degree directions and starter projects. Pathway information is exploratory, not a promise of admission or employment.",
            "Research insights",
            "Explore public education indicators and reproducible data-science experiments with explanations of their sources and limitations.",
        ),
    ]
    for photo, left_title, left_copy, right_title, right_copy in workspace_rows:
        left, right = st.columns([1, 1], gap="large")
        with left:
            st.image(photo, use_container_width=True)
        with right:
            st.markdown(f"### {left_title}")
            st.write(left_copy)
            st.markdown(f"### {right_title}")
            st.write(right_copy)
        st.divider()

    st.markdown('<div class="eb-about-section"><span class="eb-about-kicker">03 · ACADEMIC DISCOVERY</span></div>', unsafe_allow_html=True)
    st.subheader("Three specialist tools for informed exploration")
    tool_cols = st.columns(3, gap="medium")
    tool_cards = [
        ("https://images.unsplash.com/photo-1524995997946-a1c2e315a42f?auto=format&fit=crop&w=900&q=85",
         "Global Knowledge Hub", "Search reviewed education-source notes, explore qualification coverage and inspect retrieval evaluation. Always open the official source for current rules.",
         "pages/1_Global_Knowledge_Hub.py", "Open knowledge hub"),
        ("https://images.unsplash.com/photo-1456513080510-7bf3a84b82f8?auto=format&fit=crop&w=900&q=85",
         "Academic Profile Analyzer", "Calculate transparent subject averages and marks summaries. The tool explains its formulas and does not predict admissions or assign equivalencies.",
         "pages/2_Academic_Profile_Analyzer.py", "Open profile analyzer"),
        ("https://images.unsplash.com/photo-1507842217343-583bb7270b66?auto=format&fit=crop&w=900&q=85",
         "Global Subject Catalogue", "Browse subject offerings by education system, awarding body and subject family. A catalogue is a discovery aid, not a complete syllabus database.",
         "pages/3_Subject_Catalogue.py", "Open subject catalogue"),
    ]
    for col, (photo, title, description, path, label) in zip(tool_cols, tool_cards):
        with col:
            st.image(photo, use_container_width=True)
            st.markdown(f"#### {title}")
            st.write(description)
            st.page_link(path, label=label, icon="📖")

    st.markdown('<div class="eb-about-section"><span class="eb-about-kicker">04 · HOW TO USE EDUBRIDGE</span></div>', unsafe_allow_html=True)
    st.subheader("A simple five-step learning rhythm")
    rhythm_cols = st.columns(5, gap="small")
    rhythm = [
        ("01", "Discover", "Choose a workspace or question."),
        ("02", "Understand", "Explore an idea and its sources."),
        ("03", "Practise", "Try a question or reflect on a topic."),
        ("04", "Organise", "Choose a realistic next action."),
        ("05", "Review", "Return and adjust your plan."),
    ]
    for col, (number, title, copy) in zip(rhythm_cols, rhythm):
        with col:
            st.markdown(
                f'<div class="eb-about-panel"><span class="eb-about-kicker">{number}</span>'
                f'<h3>{title}</h3><p>{copy}</p></div>',
                unsafe_allow_html=True,
            )

    st.markdown('<div class="eb-about-section"><span class="eb-about-kicker">05 · DATA & RESEARCH</span></div>', unsafe_allow_html=True)
    research_left, research_right = st.columns([1.05, 1], gap="large")
    with research_left:
        st.image(
            "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?auto=format&fit=crop&w=1200&q=85",
            use_container_width=True,
        )
    with research_right:
        st.subheader("Show the evidence. Explain the limits.")
        st.write(
            "EduBridge includes research spaces that demonstrate how public datasets and education indicators can be explored. "
            "Where a page presents a chart, retrieval result or model experiment, learners should be able to inspect what data was used "
            "and understand what the result does—and does not—say."
        )
        st.markdown("- Public education indicators are not a complete picture of an individual learner.")
        st.markdown("- A model result is an experiment, not a judgement about a student.")
        st.markdown("- Retrieval similarity is not proof that an answer is correct.")
        st.markdown("- Qualification and subject information must be checked against current official sources.")

    st.markdown('<div class="eb-about-section"><span class="eb-about-kicker">06 · TRANSPARENCY</span></div>', unsafe_allow_html=True)
    st.subheader("What EduBridge does—and what it does not do")
    positive, limits = st.columns(2, gap="large")
    with positive:
        st.markdown('<div class="eb-about-panel"><h3>What it is designed to support</h3>'
                    '<p>Guided learning, student-led reflection, flexible planning, broad pathway exploration, academic calculations with visible formulas, and source-aware education research.</p></div>',
                    unsafe_allow_html=True)
    with limits:
        st.markdown('<div class="eb-about-panel"><h3>What it does not claim</h3>'
                    '<p>It does not calculate admission chances, rank students, issue diagnoses, guarantee outcomes, replace teachers or official awarding bodies, or treat a research dataset as representative of every learner.</p></div>',
                    unsafe_allow_html=True)

    st.markdown('<div class="eb-about-section"><span class="eb-about-kicker">07 · PRIVACY & STUDENT CONTROL</span></div>', unsafe_allow_html=True)
    privacy_left, privacy_right = st.columns([1, 1.1], gap="large")
    with privacy_left:
        st.image(
            "https://images.unsplash.com/photo-1498050108023-c5249f4df085?auto=format&fit=crop&w=1000&q=85",
            use_container_width=True,
        )
    with privacy_right:
        st.subheader("Your information deserves care")
        st.write(
            "Only enter education information needed for the feature you are using. Never enter passwords, identity numbers, private records "
            "or sensitive personal details into learning tools. Saved profiles use the configured Supabase account and database protections; "
            "the project owner must complete the documented deployment setup."
        )
        st.markdown("- Passwords are managed by Supabase Auth, not stored in learner profiles.")
        st.markdown("- Row-level security is intended to restrict each account to its own profile.")
        st.markdown("- Your profile is not used to train a model.")
        st.markdown("- If you are under 18, involve a parent or guardian before creating an online account.")
        st.caption("External AI, hosting and account services may have their own terms. EduBridge does not bypass service eligibility or age requirements.")

    st.markdown('<div class="eb-about-section"><span class="eb-about-kicker">08 · KEEP EXPLORING</span></div>', unsafe_allow_html=True)
    st.subheader("Choose where you want to begin")
    start_cols = st.columns(3, gap="medium")
    start_actions = [
        ("Welcome", "✨", "Return to the welcome page"),
        ("AI Teacher", "🤖", "Open guided learning"),
        ("Student Navigator", "🧭", "Plan a next step"),
    ]
    for col, (destination, icon, label) in zip(start_cols, start_actions):
        with col:
            if st.button(f"{icon}  {label}", key=f"about_open_{destination}", use_container_width=True):
                st.session_state["navigate_to_workspace"] = destination
                st.rerun()
    st.caption("EduBridge AI · A student-centred learning and educational data-science prototype.")

st.divider()
st.caption("EduBridge AI · A student learning companion and educational data-science research prototype.")
