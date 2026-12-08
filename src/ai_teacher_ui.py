"""AI Teacher and Student Navigator interfaces for EduBridge AI."""
from __future__ import annotations

import html
from functools import lru_cache

import streamlit as st

from src.ai_teacher import build_profile_context, build_provider_from_settings, LocalModelProvider
from src.account_store import save_learner_profile
from src.adaptive_learning import normalise_topic_entry, summarise_topic_progress, build_adaptive_plan, build_revision_schedule
from src.chat_history_store import load_chat_history, save_chat_history, delete_chat_history
from src.specification_engine import (
    SpecificationQuery,
    build_specification_context,
    find_subject_catalogue,
    retrieve_specifications,
    specification_coverage_summary,
)
from src.student_navigator import build_navigation_plan, build_student_snapshot
from src.offline_navigator import OfflineNavigator
from src.global_education import get_subject_options
from src.guided_practice import (build_offline_practice_scaffold, build_practice_generation_prompt, normalise_practice_attempt, normalise_practice_request)



@lru_cache(maxsize=1)
def _offline_navigator_engine() -> OfflineNavigator:
    """Load and train the small offline Navigator once per app process."""
    return OfflineNavigator()


def _build_subject_options(profile_subjects=None) -> list[str]:
    """Combine the international subject catalogue with a learner's own subjects."""
    personal = profile_subjects if isinstance(profile_subjects, list) else []
    clean_personal = {value.strip() for value in personal if isinstance(value, str) and value.strip()}
    return sorted(set(get_subject_options()) | clean_personal | {"General study"}, key=str.casefold)


def _configured_provider():
    try:
        settings = st.secrets.get("ai", {})
    except Exception:
        return None
    try:
        return build_provider_from_settings(dict(settings))
    except Exception as exc:
        st.session_state["ai_provider_configuration_error"] = str(exc)
        return None


def render_student_navigator(profile: dict | None, supabase=None, user_id: str | None = None) -> None:
    """Render a concise, action-first learning navigator."""
    st.markdown("""
    <style>
    .eb-nav-hero{
      position:relative;isolation:isolate;overflow:hidden;min-height:300px;
      display:flex;align-items:center;padding:clamp(25px,4vw,46px);
      border-radius:27px;margin:4px 0 19px;color:#fff;
      background:
        linear-gradient(105deg,rgba(14,22,54,.96) 0%,rgba(43,47,119,.88) 54%,rgba(19,132,139,.57) 100%),
        url("https://images.unsplash.com/photo-1434030216411-0b793f4b4173?auto=format&fit=crop&w=2100&q=88") center 48%/cover;
      border:1px solid rgba(255,255,255,.25);
      box-shadow:0 25px 64px rgba(35,44,111,.22)
    }
    .eb-nav-hero:before{
      content:"";position:absolute;inset:0;z-index:-1;
      background:radial-gradient(circle at 84% 20%,rgba(135,240,222,.28),transparent 25%),
      linear-gradient(120deg,transparent 35%,rgba(255,255,255,.08));
      animation:ebNavGlow 9s ease-in-out infinite alternate
    }
    .eb-nav-hero:after{
      content:"";position:absolute;z-index:-1;right:8%;top:12%;
      width:190px;height:190px;border:1px solid rgba(255,255,255,.36);
      border-radius:50%;box-shadow:0 0 0 23px rgba(255,255,255,.06),0 0 0 48px rgba(255,255,255,.035);
      animation:ebNavOrbit 32s linear infinite
    }
    .eb-nav-copy{max-width:680px;position:relative;z-index:1}
    .eb-nav-kicker{
      display:inline-flex;padding:8px 12px;border-radius:999px;
      border:1px solid rgba(225,255,155,.34);background:rgba(225,255,155,.11);
      color:#e1ff9b;font-size:10px;font-weight:850;letter-spacing:1.8px
    }
    .eb-nav-hero h2{
      color:#fff!important;margin:17px 0 11px!important;
      font-size:clamp(34px,4.7vw,54px)!important;line-height:1.04!important;
      letter-spacing:-.055em!important;max-width:650px;text-wrap:balance
    }
    .eb-nav-hero h2 em{font-style:normal;color:#8ce9df}
    .eb-nav-hero p{color:#e8edff;margin:0;max-width:570px;font-size:14px;line-height:1.75}
    .eb-nav-chip{
      display:inline-block;padding:7px 11px;margin:17px 6px 0 0;
      border:1px solid rgba(255,255,255,.23);border-radius:999px;
      background:rgba(255,255,255,.12);color:#f8f9ff;font-size:10px;font-weight:750;
      backdrop-filter:blur(10px)
    }
    .eb-nav-step{
      position:relative;overflow:hidden;border:1px solid #e1e6f4;
      border-radius:19px;padding:18px 20px;
      background:linear-gradient(145deg,#fff 0%,#f7f7ff 72%,#effaf9 100%);
      margin:9px 0;box-shadow:0 8px 24px rgba(36,43,93,.045);
      transition:transform .22s ease,box-shadow .22s ease,border-color .22s ease
    }
    .eb-nav-step:hover{transform:translateY(-3px);border-color:#c9d0fa;box-shadow:0 16px 34px rgba(42,49,120,.10)}
    .eb-nav-step.primary{
      border-color:#d8d5ff;
      background:linear-gradient(112deg,#eeedff 0%,#f5f6ff 48%,#e9faf7 100%);
      box-shadow:0 12px 30px rgba(82,77,187,.08)
    }
    .eb-nav-step.primary:after{
      content:"";position:absolute;right:-30px;top:-48px;width:150px;height:150px;
      border-radius:50%;background:radial-gradient(circle,rgba(107,103,232,.14),transparent 70%)
    }
    .eb-nav-label{font-size:10px;letter-spacing:1.2px;text-transform:uppercase;font-weight:850;color:#6254d9}
    .eb-nav-step h3{font-size:19px!important;margin:7px 0 5px}
    .eb-nav-step p{font-size:13px;color:#64708a;margin:0;line-height:1.6}
    @keyframes ebNavGlow{from{opacity:.55;transform:translateX(-.5%)}to{opacity:1;transform:translateX(.5%)}}
    @keyframes ebNavOrbit{to{transform:rotate(360deg)}}
    @media(max-width:760px){.eb-nav-hero{min-height:260px}.eb-nav-hero:after{right:-65px;opacity:.65}}
    @media(max-width:650px){
      .eb-nav-hero{min-height:0;padding:25px 20px;border-radius:21px;background-position:center,62% center}
      .eb-nav-hero h2{font-size:clamp(32px,8.5vw,43px)!important}
      .eb-nav-step{padding:15px}
      .eb-nav-chip{margin-top:12px;font-size:9px}
    }
    @media(prefers-reduced-motion:reduce){
      .eb-nav-hero:before,.eb-nav-hero:after{animation:none!important}
      .eb-nav-step{transition:none!important}
      .eb-nav-step:hover{transform:none}
    }
    </style>
    <section class="eb-nav-hero">
      <div class="eb-nav-copy">
        <div class="eb-nav-kicker">✦ YOUR PERSONAL STUDY COMPASS</div>
        <h2>Turn your goals into<br><em>your next great move.</em></h2>
        <p>A calmer way to choose what to study, build momentum and understand your progress — one practical step at a time.</p>
        <span class="eb-nav-chip">◎ Personalised direction</span>
        <span class="eb-nav-chip">✦ Daily study focus</span>
        <span class="eb-nav-chip">↗ Progress you control</span>
      </div>
    </section>
    """, unsafe_allow_html=True)

    profile_data = dict(profile or {})
    topic_owner = user_id or "anonymous-session"
    if st.session_state.get("topic_progress_owner") != topic_owner:
        st.session_state["topic_progress_session"] = []
        st.session_state["topic_progress_owner"] = topic_owner

    history = st.session_state.get("ai_teacher_messages", [])
    snapshot = build_student_snapshot(profile_data, history)
    coverage = specification_coverage_summary()
    saved_entries = profile_data.get("topic_progress", [])
    if not isinstance(saved_entries, list):
        saved_entries = []
    session_entries = st.session_state.setdefault("topic_progress_session", [])
    combined_entries = (saved_entries + session_entries)[-300:]

    # Keep personal planning controls secondary so the learning conversation is the main event.
    with st.expander("Personalise this learning session", expanded=False):
        focus_options = ["Let EduBridge choose"] + _build_subject_options(snapshot["subjects"])
        focus = st.selectbox(
            "Choose a subject to focus on",
            focus_options,
            key=f"navigator_focus_subject_{topic_owner}",
            help="Search the catalogue or choose a subject you added to your profile.",
        )
        focus_subject = None if focus == "Let EduBridge choose" else focus
        intent = st.radio(
            "What would help you most right now?",
            ["Understand a concept", "Practise questions", "Review a topic", "Explore careers"],
            horizontal=True,
            key=f"navigator_intent_{topic_owner}",
        )
        available_time = st.selectbox(
            "Time available today",
            ["10 minutes", "20 minutes", "30 minutes", "45 minutes", "1 hour"],
            index=2,
            key=f"navigator_time_{topic_owner}",
        )
    if "focus_subject" not in locals():
        focus_subject = None
        intent = "Understand a concept"
        available_time = "30 minutes"

    st.markdown("""
    <style>
    .eb-nav-chat-shell{max-width:980px;margin:18px auto 12px;padding:clamp(15px,2.5vw,25px);
      border:1px solid #e2e7f0;border-radius:22px;background:linear-gradient(145deg,#fff 0%,#fbfcff 70%,#f4fbfa 100%);
      box-shadow:0 14px 38px rgba(27,39,75,.06)}
    .eb-nav-chat-heading{display:flex;align-items:center;gap:12px;margin-bottom:12px}
    .eb-nav-chat-avatar{width:42px;height:42px;display:grid;place-items:center;border-radius:14px;
      background:linear-gradient(145deg,#e9eaff,#ddf7f1);color:#3c479e;font-size:20px;font-weight:900}
    .eb-nav-chat-heading strong{display:block;color:#202b48;font-size:15px}
    .eb-nav-chat-heading small{display:block;color:#718097;font-size:11px;margin-top:2px}
    .eb-nav-source-strip{margin:10px auto 17px;max-width:980px;padding:13px 16px;border:1px solid #dce5ee;
      border-radius:15px;background:#f7fafc;color:#53647b}
    .eb-nav-source-strip strong{display:block;color:#273650;font-size:12px;margin-bottom:4px}
    .eb-nav-source-strip p{margin:0;font-size:11px;line-height:1.6}
    div[data-testid="stChatMessage"]{max-width:980px;margin-inline:auto;border:1px solid #e6eaf2;
      border-radius:18px;padding:15px 18px;background:#fff;box-shadow:0 7px 20px rgba(26,38,70,.035)}
    div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"]{line-height:1.78;color:#33415a}
    div[data-testid="stChatInput"]{max-width:980px;margin:12px auto 20px;border:1px solid #ccd5e5;
      border-radius:18px;background:#fff;box-shadow:0 10px 28px rgba(28,41,78,.065)}
    div[data-testid="stChatInput"] textarea{color:#25334c!important}
    .eb-nav-suggestion{padding:12px 13px;border:1px solid #e4e8f0;border-radius:14px;background:#fff;
      color:#46556c;font-size:11px;line-height:1.5}
    @media(max-width:700px){div[data-testid="stChatMessage"]{padding:11px 12px}.eb-nav-chat-shell{border-radius:17px}}
    </style>
    <section class="eb-nav-chat-shell">
      <div class="eb-nav-chat-heading"><div class="eb-nav-chat-avatar">✦</div>
      <div><strong>EduBridge Learning Assistant</strong><small>Ask a question, explore an idea or continue a lesson</small></div></div>
    </section>
    """, unsafe_allow_html=True)

    navigator_provider = _configured_provider()
    navigator_generation_ready = (
        navigator_provider is not None
        and getattr(navigator_provider, "moderation_enabled", False) is True
    )
    if navigator_generation_ready:
        st.caption("Generative tutor configured · input and output moderation are checked for each response.")
    else:
        st.caption("Curated local explanations are available now. Generative tutoring stays paused until an authorised adult configures an eligible provider with tested safety screening.")

    st.markdown(
        f'<section class="eb-nav-source-strip"><strong>📚 Trusted study sources</strong>'
        f'<p>{html.escape(str(coverage.get("coverage_warning", "Source coverage varies by qualification and subject.")))} '
        f'{coverage.get("specification_verified", 0)} verified specifications · {coverage.get("source_records", 0)} source records. '
        'Official records are used for exam-specific claims; general explanations are clearly distinguished from verified syllabus rules.</p></section>',
        unsafe_allow_html=True,
    )

    nav_messages_key = f"student_navigator_messages_{topic_owner}"
    nav_owner_key = "student_navigator_owner"
    if st.session_state.get(nav_owner_key) != topic_owner:
        st.session_state[nav_messages_key] = []
        st.session_state[nav_owner_key] = topic_owner
    nav_messages = st.session_state.setdefault(nav_messages_key, [])

    prompt_cols = st.columns(3)
    starter_prompts = [
        ("Explain a concept", "Explain quadratic functions in simple words, with a worked example."),
        ("Show me an example", "Teach me one concept step by step and show a worked example."),
        ("Test my understanding", "Give me one short question on a topic I am learning. Wait for my answer before explaining."),
    ]
    for idx, (label, prompt) in enumerate(starter_prompts):
        with prompt_cols[idx]:
            if st.button(label, key=f"navigator_starter_{topic_owner}_{idx}", use_container_width=True):
                st.session_state[f"navigator_pending_{topic_owner}"] = prompt
                st.rerun()

    for message in nav_messages:
        if message.get("role") in {"user", "assistant"}:
            with st.chat_message(message["role"]):
                st.markdown(message.get("content", ""))

    pending_question = st.session_state.pop(f"navigator_pending_{topic_owner}", None)
    question = st.chat_input("Message EduBridge… ask about any subject or topic", key=f"navigator_chat_input_{topic_owner}", max_chars=4000)
    if not question:
        question = pending_question

    if question:
        user_message = {"role": "user", "content": question}
        nav_messages.append(user_message)
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            try:
                spec_query = SpecificationQuery(
                    question=question,
                    jurisdiction=snapshot.get("country"),
                    qualification=snapshot.get("qualification"),
                    awarding_body=snapshot.get("board"),
                    subject=focus_subject or (snapshot.get("subjects") or [None])[0],
                    exam_year=snapshot.get("exam_year"),
                    exam_series=snapshot.get("exam_series"),
                )
                records = retrieve_specifications(spec_query)
                catalogue = find_subject_catalogue(
                    spec_query.subject or "",
                    jurisdiction=spec_query.jurisdiction,
                    qualification=spec_query.qualification,
                ) if spec_query.subject else []
                evidence = build_specification_context(records, spec_query, catalogue)
                # The configured provider is accepted only if EduBridge has its
                # tested input/output moderation path enabled.
                if navigator_generation_ready:
                    learning_reference = _offline_navigator_engine().answer(
                        question,
                        jurisdiction=snapshot.get("country"),
                        qualification=snapshot.get("qualification"),
                        subject=focus_subject or spec_query.subject,
                    )
                    grounded_evidence = evidence
                    if learning_reference.get("status") == "answered":
                        grounded_evidence += (
                            "\n\nCURATED EDUBridge LEARNING NOTE (NOT AN OFFICIAL EXAM-BOARD SOURCE):\n"
                            f"Card ID: {learning_reference.get('card_id', 'not recorded')}\n"
                            f"Subject area: {learning_reference.get('category', 'general')}\n"
                            f"Title: {learning_reference.get('title', 'Learning note')}\n"
                            f"Reviewed explanation: {learning_reference.get('answer', '')}"
                        )
                    with st.spinner("Preparing a step-by-step explanation…"):
                        response = navigator_provider.answer(
                            nav_messages[-13:],
                            profile_context=None,
                            knowledge_context=grounded_evidence,
                        )
                    source_lines = []
                    for record in records:
                        source_url = str(record.get("source_url", ""))
                        if source_url.startswith("https://"):
                            source_lines.append(f"- [{record.get('title', 'Official source')}]({source_url})")
                    if source_lines:
                        response += "\n\n**Trusted sources**\n" + "\n".join(source_lines)
                    st.markdown(response)
                    nav_messages.append({"role": "assistant", "content": response})
                else:
                    with st.spinner("Searching the reviewed learning library…"):
                        local_result = _offline_navigator_engine().answer(
                            question,
                            jurisdiction=snapshot.get("country"),
                            qualification=snapshot.get("qualification"),
                            subject=focus_subject or spec_query.subject,
                        )
                    if local_result.get("status") == "answered":
                        response = (
                            f"### {local_result.get('title', 'Learning explanation')}\n\n"
                            f"{local_result.get('answer', '')}\n\n"
                            "_This explanation comes from EduBridge's reviewed local learning library. "
                            "Live generative tutoring is not connected in this deployment yet._"
                        )
                    elif records and any(term in question.casefold() for term in (
                        "syllabus", "specification", "exam board", "awarding body",
                        "grade threshold", "paper 1", "paper 2", "paper 3", "paper 4",
                        "examination session", "qualification code", "exam year",
                    )):
                        response = "**I found relevant trusted study records, but not a ready-made lesson.**\n\n"
                        for record in records:
                            response += (
                                f"- **{record.get('title', 'Official source')}** — "
                                f"{record.get('publisher', 'Publisher not recorded')} · "
                                f"{record.get('qualification', 'Qualification not recorded')}\n"
                            )
                            url = str(record.get("source_url", ""))
                            if url.startswith("https://"):
                                response += f"  [Open source]({url})\n"
                    else:
                        response = (
                            "I couldn't find a sufficiently close explanation in the local learning library, "
                            "so I won't guess. Try adding the subject or a key term. "
                            "Generative tutoring becomes available when an eligible, adult-supervised provider "
                            "with tested input and output safety screening is configured."
                        )
                    st.markdown(response)
                    nav_messages.append({"role": "assistant", "content": response})
            except (RuntimeError, ValueError, OSError, KeyError, TypeError) as exc:
                st.error(f"EduBridge could not complete that request: {exc}")
                nav_messages.append({"role": "assistant", "content": "I couldn't complete that request. Please try again later or check the trusted study sources above."})
        # Keep the just-rendered question and its answer together without a viewport jump.

    if nav_messages and st.button("Clear this conversation", key=f"clear_navigator_chat_{topic_owner}"):
        st.session_state[nav_messages_key] = []
        st.rerun()

    planning_snapshot = dict(snapshot)
    if focus_subject and focus_subject not in planning_snapshot["subjects"]:
        planning_snapshot["subjects"] = [focus_subject] + planning_snapshot["subjects"]
    if not snapshot["subjects"]:
        st.caption("You can start with any subject now. Add a full learning profile later to personalise your weekly plan.")

    plan = build_navigation_plan(planning_snapshot, focus_subject=focus_subject)
    adaptive = build_adaptive_plan(combined_entries, limit=3)
    intent_actions = {
        "Understand a concept": f"Ask for one clear explanation, then request a worked example. You have {available_time}.",
        "Practise questions": f"Try a short question set on {focus_subject or 'your current priority'}, then review each explanation. You have {available_time}.",
        "Review a topic": f"Choose one topic from your records, revisit the key idea and test yourself. You have {available_time}.",
        "Explore careers": "Open Career pathways, choose the subjects you enjoy and compare degree directions and starter projects.",
    }
    intent_action = intent_actions[intent]
    if focus_subject:
        adaptive = [item for item in adaptive if item["subject"] == focus_subject]
    if adaptive:
        first = adaptive[0]
        next_title = f"{first['subject']} · {first['topic']}"
        next_action = first["action"]
        next_reason = f"{first['priority']} · based on your latest topic record"
        next_label = first["priority"].upper()
    else:
        first = plan[0]
        next_title = first["title"]
        next_action = first["action"]
        next_reason = first["reason"]
        next_label = "RECOMMENDED NEXT STEP"

    st.markdown(
        f'<section class="eb-nav-step primary"><div class="eb-nav-label">{next_label}</div>'
        f'<h3>{html.escape(str(next_title))}</h3><p>{html.escape(str(next_action))}</p></section>',
        unsafe_allow_html=True,
    )
    st.markdown("#### Your action for today")
    st.info(intent_action)
    if intent == "Explore careers":
        if st.button("Explore career pathways", key=f"navigator_career_{topic_owner}", type="primary", use_container_width=True):
            st.session_state["navigate_to_workspace"] = "Career pathways"
            st.rerun()
    elif intent == "Understand a concept" or intent == "Practise questions":
        if st.button("Continue with AI Teacher", key=f"navigator_teacher_{topic_owner}", type="primary", use_container_width=True):
            st.session_state["navigate_to_workspace"] = "AI Teacher"
            st.rerun()
    metric_cols = st.columns(3, gap="small")
    metric_cols[0].metric("Subjects", len(set(snapshot["subjects"]) | ({focus_subject} if focus_subject else set())))
    metric_cols[1].metric("Topics recorded", len(combined_entries))
    metric_cols[2].metric("Study signals", len(summarise_topic_progress(combined_entries)))
    action_cols = st.columns(2, gap="small")
    with action_cols[0]:
        if st.button("Ask AI Teacher", key="navigator_open_teacher", type="primary", use_container_width=True):
            st.session_state["navigate_to_workspace"] = "AI Teacher"
            st.rerun()
    with action_cols[1]:
        if st.button("Open study planner", key=f"navigator_open_planner_{topic_owner}", use_container_width=True):
            st.session_state["navigate_to_workspace"] = "Study planner"
            st.rerun()

    if adaptive and len(adaptive) > 1:
        st.markdown("#### Also worth your attention")
        for item in adaptive[1:3]:
            st.markdown(
                f'<section class="eb-nav-step"><div class="eb-nav-label">{item["priority"]}</div>'
                f'<h3>{html.escape(str(item["subject"]))} · {html.escape(str(item["topic"]))}</h3><p>{html.escape(str(item["action"]))}</p></section>',
                unsafe_allow_html=True,
            )
    elif len(plan) > 1:
        st.caption(f"Another idea: {plan[1]['title']} — {plan[1]['action']}")

    if snapshot["recent_questions"]:
        with st.expander("Continue a recent question"):
            for question in snapshot["recent_questions"][-3:]:
                st.markdown(f"- {question}")

    with st.expander("Specification evidence"):
        st.caption(
            f"{coverage['specification_verified']} verified specifications · "
            f"{coverage['verified_snippets']} reviewed summaries · "
            f"{coverage['discovery_pending_systems']} systems awaiting discovery"
        )
        st.caption("Coverage is not complete for every subject or exam year. Open official sources before relying on exam-specific details.")
    with st.expander("How your guidance works"):
        st.caption("Recommendations use the subjects and progress you choose to share. They are study suggestions, not predicted grades, admissions chances or formal assessments.")
        st.caption("Your recent questions are limited to this browser session. Saved topic records remain in your own learner profile when you choose to save them.")
        st.caption("Keep passwords and private records out of chat. EduBridge is a study aid, not a replacement for a teacher.")

    st.divider()
    st.markdown("### Your topic progress")
    st.caption("Log a topic after studying it. EduBridge will suggest what to revisit.")

    with st.expander("＋ Record a topic", expanded=not bool(combined_entries)):
        save_progress = st.checkbox(
            "Save to my signed-in profile",
            value=False,
            disabled=not bool(supabase and user_id),
            help="Saved only to your own learner profile.",
            key=f"save_topic_progress_{topic_owner}",
        )
        subject_options = _build_subject_options(snapshot["subjects"])
        with st.form(f"topic_progress_form_{topic_owner}", clear_on_submit=True):
            subject_choice = st.selectbox("Subject", subject_options)
            custom_subject = st.text_input("Or add a subject", max_chars=80, placeholder="Enter a subject not listed above")
            topic_name = st.text_input("Topic", placeholder="e.g. Recursion or differentiation")
            confidence = st.slider("Confidence after studying", 1, 5, 3)
            attempted = st.number_input("Questions attempted", min_value=0, max_value=100, value=0, step=1)
            correct = st.number_input("Correct answers", min_value=0, max_value=100, value=0, step=1)
            submitted = st.form_submit_button("Save topic progress", type="primary", use_container_width=True)
        if submitted:
            try:
                entry = normalise_topic_entry(custom_subject.strip() or subject_choice, topic_name, confidence, int(attempted), int(correct))
                if save_progress and supabase and user_id:
                    updated = (saved_entries + [entry])[-300:]
                    profile_data["topic_progress"] = updated
                    save_learner_profile(supabase, user_id, profile_data)
                    st.session_state.learner_profile = profile_data
                    st.success("Saved to your private learner profile.")
                else:
                    session_entries.append(entry)
                    st.success("Saved for this browser session.")
                st.rerun()
            except (ValueError, TypeError) as exc:
                st.error(str(exc))
            except Exception:
                st.error("Could not save progress. Check your account connection and try again.")

    combined_entries = (saved_entries + session_entries)[-300:]
    summaries = summarise_topic_progress(combined_entries)
    if summaries:
        st.markdown("#### Recent signals")
        for row in summaries[:3]:
            accuracy = f"{row['practice_accuracy']:.0f}% practice accuracy" if row["practice_accuracy"] is not None else "No practice score yet"
            st.markdown(
                f'<section class="eb-nav-step"><div class="eb-nav-label">{html.escape(str(row["subject"]))} · {row["confidence"]}/5 confidence</div>'
                f'<h3>{html.escape(str(row["topic"]))}</h3><p>{html.escape(accuracy)} · {html.escape(row["evidence_level"].replace("_", " "))}</p></section>',
                unsafe_allow_html=True,
            )
        if len(summaries) > 3:
            with st.expander(f"See all {len(summaries)} topic records"):
                for row in summaries[3:]:
                    st.write(f"**{row['subject']} · {row['topic']}** — {row['progress_index']}/100 study signal")
        st.caption("Study signals combine your practice and self-reflection; they are not exam grades.")
    else:
        st.caption("Your progress timeline will appear here after your first topic record.")

    render_guided_practice(profile_data, supabase=supabase, user_id=user_id)

def render_guided_practice(profile: dict, supabase=None, user_id: str | None = None) -> None:
    """Render model-assisted practice with a transparent offline fallback."""
    st.divider()
    st.markdown("### ✦ Guided Practice")
    st.markdown(
        """
        <style>
        .eb-practice-intro {padding:19px 21px;margin:10px 0 17px;border-radius:18px;
          background:linear-gradient(110deg,#171a35,#343579 65%,#168d9a);color:#fff;}
        .eb-practice-intro strong {display:block;color:#fff;font-family:'Space Grotesk',sans-serif;font-size:20px;}
        .eb-practice-intro span {display:block;margin-top:5px;color:#e3e8ff;font-size:12px;line-height:1.55;}
        </style>
        <div class="eb-practice-intro"><strong>Understand · Practise · Reflect</strong>
        <span>A short, supportive practice cycle. Your reflection stays yours; EduBridge does not turn it into a formal grade.</span></div>
        """,
        unsafe_allow_html=True,
    )
    st.caption("Choose a topic, try a short set and get a next step. Model-assisted feedback appears only when an approved model is configured.")
    owner = str(user_id) if user_id else "anonymous-session"
    if st.session_state.get("guided_practice_owner") != owner:
        st.session_state.pop("guided_practice_active", None)
        st.session_state.pop("guided_practice_feedback", None)
        st.session_state["guided_practice_owner"] = owner

    subjects = profile.get("subjects", []) if isinstance(profile.get("subjects", []), list) else []
    subject_options = _build_subject_options(subjects)
    with st.form(f"guided_practice_setup_{owner}"):
        practice_subject = st.selectbox("Practice subject", subject_options)
        custom_practice_subject = st.text_input("Or add a subject", max_chars=80, placeholder="Enter a subject not listed above")
        practice_topic = st.text_input("Topic to practise", placeholder="e.g. Recursion, differentiation, cell structure")
        left, right = st.columns(2)
        difficulty = left.selectbox("Difficulty", ["Foundations", "Developing", "Challenge"])
        practice_format = right.selectbox("Practice style", ["Mixed practice", "Recall and explain", "Apply a method", "Find and fix an error"])
        create_set = st.form_submit_button("Create my practice session", type="primary", use_container_width=True)

    if create_set:
        try:
            request = normalise_practice_request(custom_practice_subject.strip() or practice_subject, practice_topic, difficulty, practice_format)
            provider = _configured_provider()
            if provider is not None:
                question = build_practice_generation_prompt(request)
                qualification = profile.get("qualification") or profile.get("custom_qualification")
                board = profile.get("board")
                country = profile.get("country")
                query = SpecificationQuery(
                    question=question,
                    jurisdiction=country,
                    qualification=qualification,
                    awarding_body=board,
                    subject=request["subject"],
                )
                records = retrieve_specifications(query)
                evidence = build_specification_context(records, query) if records else None
                generated = provider.answer([{"role": "user", "content": question}], knowledge_context=evidence)
                st.session_state["guided_practice_active"] = {
                    "request": request, "mode": "ai_generated", "question_set": generated,
                    "evidence": evidence, "records": records,
                }
            else:
                scaffold = build_offline_practice_scaffold(request)
                st.session_state["guided_practice_active"] = {
                    "request": request, "mode": "offline_scaffold", "scaffold": scaffold,
                    "evidence": None, "records": [],
                }
                st.info("No live model is connected. This is a general study scaffold, not an AI-generated or subject-marked question set.")
        except (ValueError, RuntimeError, OSError, KeyError) as exc:
            st.error(f"Practice session could not be created: {exc}")

    active = st.session_state.get("guided_practice_active")
    if isinstance(active, dict):
        request = active["request"]
        st.markdown(f"#### {request['subject']} · {request['topic']}")
        st.caption(f"{request['difficulty']} · {request['practice_format']}")
        if active["mode"] == "ai_generated":
            st.markdown(active["question_set"])
            if active.get("records"):
                with st.expander("Official source context for this practice set"):
                    for record in active["records"]:
                        st.markdown(
                            f"**[{record.get('source_id', 'Source')}] {record.get('title', 'Official source')}**  \n"
                            f"{record.get('system', '')} · {record.get('status', '')}  \n"
                            f"[Open official source]({record.get('source_url', '')})"
                        )
        else:
            for index, step in enumerate(active["scaffold"], start=1):
                with st.container(border=True):
                    st.markdown(f"**{index}. {step['step']}**")
                    st.write(step["task"])
                    st.caption(step["check"])

        st.markdown("#### Your attempt")
        with st.form(f"guided_practice_attempt_{owner}"):
            learner_answer = st.text_area("Write your answer or learning notes", max_chars=5000, height=140)
            reflection = st.radio(
                "How did this attempt feel?",
                ["I can explain it in my own words", "I understand some of it", "I need to review this topic"],
            )
            confidence = st.slider("Confidence after this attempt", 1, 5, 3)
            save_attempt = st.checkbox(
                "Save this topic reflection to my signed-in profile",
                value=False,
                disabled=not bool(supabase and user_id),
            )
            submit_attempt = st.form_submit_button("Review my attempt", type="primary", use_container_width=True)
        if submit_attempt:
            try:
                attempt = normalise_practice_attempt(request, learner_answer, confidence, reflection)
                feedback = (
                    "Your reflection has been recorded. Revisit your notes, compare your method with a worked example, "
                    "and ask a teacher to check any step you are unsure about. This offline mode does not mark answers."
                )
                if active["mode"] == "ai_generated":
                    provider = _configured_provider()
                    if provider is None:
        if provider_error:
            st.caption(f"Provider configuration needs adult review: {provider_error}")
        st.caption("Offline learning mode · You can still ask questions from the reviewed local learning library.")
        st.markdown("### 📚 Trusted study sources")
        st.caption("Reviewed examination and qualification records are shown when your question explicitly asks about exam requirements. General learning questions use the local lesson library.")
    else:
        is_local = isinstance(provider, LocalModelProvider)
        st.success(f"AI runtime configured: {getattr(provider, 'provider_name', 'Configured AI provider')} · {provider.model}")
        if is_local:
            st.caption("Local mode: prompts are sent to a model server on this same computer.")
        else:
            st.caption("Supervised hosted mode: recent conversation text is sent to the configured provider. Review its privacy and retention terms.")

    prompt_cols = st.columns(3)
    subject_hint = context.get("subject") or "my subject"
    prompts = [
        ("Explain a topic", f"Teach me a difficult topic in {subject_hint} step by step, with a simple example and one practice question."),
        ("Practise a question", f"Give me one appropriately challenging practice question in {subject_hint}. Wait for my attempt before giving feedback."),
        ("Plan my revision", "Help me build a realistic revision plan. Ask only for the details you need."),
    ]
    pending_question = st.session_state.pop("ai_teacher_pending_question", None)
    for index, (label, prompt_text) in enumerate(prompts):
        with prompt_cols[index]:
            if st.button(label, key=f"ai_teacher_prompt_{index}", use_container_width=True):
                st.session_state["ai_teacher_pending_question"] = prompt_text
                st.rerun()

    with st.expander("Privacy and safety"):
        st.caption("Profile details are shared only when you opt in. Chat history is saved only when you enable it. Never share passwords, identity numbers or private records. Check important exam facts against official sources.")
    uploaded = None
    if provider is not None and getattr(provider, "supports_vision", False):
        uploaded = st.file_uploader(
            "Attach a question screenshot (PNG, JPEG or WebP; maximum 5 MB)",
            type=["png", "jpg", "jpeg", "webp"],
            key=f"ai_teacher_image_{chat_owner}",
        )
    question = st.chat_input("Ask your AI Teacher anything about learning...", max_chars=4000)
    if not question:
        question = pending_question

    if question:
        image = (uploaded.getvalue(), uploaded.type or "image/jpeg") if uploaded is not None else None
        user_message = {"role": "user", "content": question}
        st.session_state.ai_teacher_messages.append(user_message)
        with st.chat_message("user"):
            st.markdown(question)
            if uploaded is not None:
                st.image(uploaded, caption="Attached question", use_container_width=True)
        with st.chat_message("assistant"):
            with st.spinner("Preparing your learning response…"):
                try:
                    spec_query = SpecificationQuery(
                        question=question,
                        jurisdiction=context.get("country"),
                        qualification=context.get("qualification"),
                        awarding_body=context.get("board"),
                        subject=context.get("subject"),
                        exam_year=context.get("exam_year"),
                        exam_series=context.get("exam_series"),
                    )
                    records = retrieve_specifications(spec_query)
                    catalogue = find_subject_catalogue(
                        spec_query.subject or "",
                        jurisdiction=spec_query.jurisdiction,
                        qualification=spec_query.qualification,
                    ) if spec_query.subject else []
                    evidence = build_specification_context(records, spec_query, catalogue)

                    if provider is None:
                        exam_terms = (
                            "syllabus", "specification", "exam board", "awarding body",
                            "grade threshold", "paper 1", "paper 2", "paper 3", "paper 4",
                            "examination session", "qualification code", "exam year",
                        )
                        exam_specific = any(term in question.casefold() for term in exam_terms)
                        if records and exam_specific:
                            reply_lines = [
                                "**Reviewed examination sources**",
                                "",
                                "These are source records, not generated teaching. Check that the qualification, subject and examination session match your question.",
                            ]
                            for record in records:
                                reply_lines.extend([
                                    "",
                                    f"**{record.get('title', 'Official source')}**",
                                    f"{record.get('publisher', record.get('system', 'Publisher not recorded'))} · {record.get('jurisdiction', 'Jurisdiction not recorded')} · {record.get('qualification', 'Qualification not recorded')}",
                                    f"Status: `{record.get('status', 'not recorded')}` · Reviewed: {record.get('reviewed_on', 'date not recorded')}",
                                ])
                                notes = record.get("matched_notes", record.get("verified_notes", []))
                                if notes:
                                    reply_lines.extend(["", "Reviewed notes:"] + [f"- {note}" for note in notes])
                                source_url = str(record.get("source_url", ""))
                                if source_url.startswith("https://"):
                                    reply_lines.extend(["", f"[Open official source]({source_url})"])
                            answer = "\n".join(reply_lines)
                        else:
                            local_lesson = _offline_navigator_engine().answer(
                                question,
                                jurisdiction=context.get("country"),
                                qualification=context.get("qualification"),
                                subject=context.get("subject"),
                            )
                            if local_lesson.get("status") == "answered":
                                answer = (
                                    f"### {local_lesson.get('title', 'Learning explanation')}\n\n"
                                    f"{local_lesson.get('answer', '')}\n\n"
                                    "_This is a curated local explanation, not a live generated response._"
                                )
                            elif catalogue:
                                answer = (
                                    "**A subject catalogue reference was found, but no reviewed lesson matched.**\n\n"
                                    + "\n".join(
                                        f"- {item.get('system')} · {item.get('qualification')} · {item.get('status')} — {item.get('note')}"
                                        for item in catalogue
                                    )
                                    + "\n\nA catalogue entry is not a full syllabus or proof of current assessment rules."
                                )
                            else:
                                answer = (
                                    "I couldn't find a sufficiently close explanation in the local learning library, "
                                    "so I won't guess. Try adding the subject or a key term. Live generative tutoring "
                                    "is not connected in this deployment yet."
                                )
                        st.markdown(answer)
                    else:
                        if not records:
                            st.caption("No matching reviewed examination source was found for this exact context. The explanation will distinguish general teaching from verified board-specific rules.")
                        learning_reference = _offline_navigator_engine().answer(
                            question,
                            jurisdiction=context.get("country"),
                            qualification=context.get("qualification"),
                            subject=context.get("subject"),
                        )
                        grounded_evidence = evidence
                        if learning_reference.get("status") == "answered":
                            grounded_evidence += (
                                "\n\nCURATED EDUBridge LEARNING NOTE (NOT AN OFFICIAL EXAM-BOARD SOURCE):\n"
                                f"Card ID: {learning_reference.get('card_id', 'not recorded')}\n"
                                f"Subject area: {learning_reference.get('category', 'general')}\n"
                                f"Title: {learning_reference.get('title', 'Learning note')}\n"
                                f"Reviewed explanation: {learning_reference.get('answer', '')}"
                            )
                        answer = provider.answer(
                            st.session_state.ai_teacher_messages[:-1] + [user_message],
                            profile_context=context if use_profile else None,
                            image=image,
                            knowledge_context=grounded_evidence,
                        )
                        st.markdown(answer)
                        if records:
                            with st.expander("📚 Official sources used"):
                                for record in records:
                                    source_url = str(record.get("source_url", ""))
                                    if source_url.startswith("https://"):
                                        st.markdown(
                                            f"**[{record.get('source_id', 'Source')}] {record.get('title', 'Official source')}**  \n"
                                            f"{record.get('system', '')} · {record.get('status', '')} · "
                                            f"Reviewed {record.get('reviewed_on', 'date not recorded')}  \n"
                                            f"[Open official source]({source_url})"
                                        )
                    st.session_state.ai_teacher_messages.append({"role": "assistant", "content": answer})
                    if persist_history and supabase and user_id:
                        try:
                            save_chat_history(supabase, user_id, st.session_state.ai_teacher_messages)
                        except Exception:
                            st.warning("Your answer was shown, but it could not be saved. Check the account history setup.")
                except (RuntimeError, ValueError, OSError, KeyError, TypeError) as exc:
                    st.error(str(exc))
                    st.session_state.ai_teacher_messages.append({
                        "role": "assistant",
                        "content": "I couldn't complete that response. Please try again later or check the trusted study sources above.",
                    })

    if st.session_state.ai_teacher_messages:
        if st.button("Clear this browser session", key="clear_ai_teacher_session"):
            st.session_state["ai_teacher_messages"] = []
            st.rerun()
        if persist_history:
            st.caption("Private cross-session history is enabled. Use 'Delete all saved chat history' above to remove the stored copy.")
        else:
            st.caption("This conversation is temporary in the current browser session.")

