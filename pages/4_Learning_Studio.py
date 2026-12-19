from __future__ import annotations

import html
import streamlit as st

from src.learning_studio import (
    SUBJECT_FILTERS,
    build_study_deck,
    summarise_study_progress,
    update_study_progress,
)
from src.navigation import render_page_sidebar
from src.offline_navigator import OfflineNavigator
from src.visual_design import apply_visual_identity

st.set_page_config(page_title="Learning Studio | EduBridge AI", page_icon="🧠", layout="wide")
render_page_sidebar("Learning Studio")
apply_visual_identity()

st.markdown("""
<style>
.stApp{background:linear-gradient(135deg,#f5f7ff 0%,#fbfcff 58%,#eefaf8 100%)}
.ls-hero{padding:30px 34px;border-radius:24px;color:#fff;background:linear-gradient(112deg,#171a35,#393b83 62%,#087f83);margin:8px 0 22px;box-shadow:0 18px 48px rgba(34,38,82,.16)}
.ls-hero h1{color:#fff!important;font-size:clamp(29px,4vw,42px);margin:8px 0}
.ls-hero p{color:#e3e9ff;max-width:760px;margin:0;line-height:1.6}
.ls-eyebrow{font-size:10px;letter-spacing:1.6px;font-weight:850;color:#d9f58e}
.ls-card{padding:24px;border:1px solid #e4e8f4;border-radius:19px;background:#fff;box-shadow:0 9px 26px rgba(30,40,90,.05);min-height:180px}
.ls-kicker{font-size:11px;font-weight:800;letter-spacing:1px;text-transform:uppercase;color:#6672a5}
.ls-prompt{font-size:clamp(20px,2.4vw,27px);font-weight:750;line-height:1.35;color:#1b2145;margin:14px 0}
.ls-answer{padding:17px;border-radius:14px;background:#f0f5ff;border:1px solid #dfe7fa;line-height:1.7}
@media(max-width:700px){.ls-hero{padding:23px 20px}.ls-card{padding:18px}}
</style>
""", unsafe_allow_html=True)

st.markdown('<section class="ls-hero"><div class="ls-eyebrow">EDUBRIDGE AI · ACTIVE RECALL WORKSPACE</div><h1>Learning Studio</h1><p>Turn the local learning library into focused revision sessions. Recall first, reveal the explanation, then decide what deserves another review.</p></section>', unsafe_allow_html=True)

@st.cache_resource
def load_library():
    return OfflineNavigator()

try:
    navigator = load_library()
    cards = navigator.cards
except Exception as exc:
    st.error("The local learning library could not be loaded. No sample cards have been substituted.")
    st.caption(f"Technical detail: {type(exc).__name__}")
    st.stop()

if "learning_studio_progress" not in st.session_state:
    st.session_state["learning_studio_progress"] = {}
if "learning_studio_index" not in st.session_state:
    st.session_state["learning_studio_index"] = 0
if "learning_studio_revealed" not in st.session_state:
    st.session_state["learning_studio_revealed"] = False

top = st.columns(3)
summary = summarise_study_progress(st.session_state["learning_studio_progress"])
top[0].metric("Cards in library", f"{len(cards):,}")
top[1].metric("Reviewed this session", summary["reviewed"])
top[2].metric("Marked remembered", summary["remembered"])
st.caption("Session progress is temporary and stays in this browser session. It is not saved to a student account.")

with st.container(border=True):
    st.subheader("Build your revision session")
    c1, c2 = st.columns([1, 1])
    subject = c1.selectbox("Subject", list(SUBJECT_FILTERS), key="learning_studio_subject")
    query = c2.text_input("Find a topic or keyword", placeholder="e.g. algebra, cells, recursion", key="learning_studio_query")
    mode = st.radio("Study mode", ["Flashcards", "Self-check quiz"], horizontal=True, key="learning_studio_mode")
    deck = build_study_deck(cards, subject=subject, query=query, limit=120)

if not deck:
    st.info("No matching learning cards were found. Try another subject or a broader keyword.")
    st.stop()

index = int(st.session_state["learning_studio_index"]) % len(deck)
card = deck[index]
progress = st.session_state["learning_studio_progress"]
st.divider()
left, right = st.columns([1.6, 1])
with left:
    st.markdown(f'<div class="ls-card"><div class="ls-kicker">{html.escape(card["category"].replace("_"," ").title())} · CARD {index + 1} OF {len(deck)}</div><div class="ls-prompt">{html.escape(card["prompt"] if mode == "Self-check quiz" else card["title"])}</div><div style="color:#68708d;font-size:13px">Try to recall the idea before revealing the explanation.</div></div>', unsafe_allow_html=True)
    if st.button("Reveal explanation" if not st.session_state["learning_studio_revealed"] else "Hide explanation", type="primary", use_container_width=True):
        st.session_state["learning_studio_revealed"] = not st.session_state["learning_studio_revealed"]
        st.rerun()
    if st.session_state["learning_studio_revealed"]:
        st.markdown('<div class="ls-answer">', unsafe_allow_html=True)
        st.markdown(card["answer"])
        st.markdown("</div>", unsafe_allow_html=True)
        st.caption("Answer text is taken from the existing local knowledge card; it has not been independently marked by this quiz.")
        r1, r2 = st.columns(2)
        if r1.button("✓ I remembered it", use_container_width=True):
            st.session_state["learning_studio_progress"] = update_study_progress(progress, card["id"], "remembered")
            st.session_state["learning_studio_revealed"] = False
            st.rerun()
        if r2.button("↻ Review again", use_container_width=True):
            st.session_state["learning_studio_progress"] = update_study_progress(progress, card["id"], "review")
            st.session_state["learning_studio_revealed"] = False
            st.rerun()
    n1, n2 = st.columns(2)
    if n1.button("← Previous", use_container_width=True, disabled=len(deck) < 2):
        st.session_state["learning_studio_index"] = (index - 1) % len(deck)
        st.session_state["learning_studio_revealed"] = False
        st.rerun()
    if n2.button("Next card →", use_container_width=True, disabled=len(deck) < 2):
        st.session_state["learning_studio_index"] = (index + 1) % len(deck)
        st.session_state["learning_studio_revealed"] = False
        st.rerun()
with right:
    st.markdown("### Session guide")
    st.write("1. Read the prompt.")
    st.write("2. Recall the answer without looking.")
    st.write("3. Reveal and compare with the library explanation.")
    st.write("4. Mark it remembered or send it to review.")
    st.progress((index + 1) / len(deck), text=f"Deck position · {index + 1}/{len(deck)}")
    st.metric("Needs another review", summary["review"])
    st.metric("Remembered", summary["remembered"])
    st.caption("Self-check results are learner reflections, not formal marks or a measure of ability.")

with st.expander("About the learning content and review status"):
    st.write("This workspace reuses EduBridge's existing local knowledge cards. It does not invent missing answers or create an automatic answer key.")
    st.write("Some library material is still awaiting editorial review. A card appearing here does not mean it has been checked or approved by a subject specialist.")
    st.write("Use your course textbook, teacher's notes and current official specification to verify important subject content.")
    st.caption(f"Dataset: {navigator.dataset_name} · Version: {navigator.dataset_version}")
