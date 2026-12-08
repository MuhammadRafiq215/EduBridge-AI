from __future__ import annotations

import json
import pandas as pd
import plotly.express as px
import streamlit as st

from src.academic_profile import calculate_academic_profile
from src.knowledge_base import load_registry

st.set_page_config(
    page_title="Academic Profile Analyzer | EduBridge AI",
    page_icon="📊",
    layout="wide",
)

from src.navigation import render_page_sidebar
from src.visual_design import apply_visual_identity

render_page_sidebar("Academic Profile Analyzer")
apply_visual_identity()

st.markdown(
    """
    <style>
    .stApp {
      background:
        radial-gradient(ellipse at 88% 4%,rgba(82,94,245,.10),transparent 27%),
        radial-gradient(ellipse at 4% 58%,rgba(22,169,159,.07),transparent 25%),
        linear-gradient(180deg,#f7f8ff 0%,#f4f7fc 58%,#f8fafc 100%) !important;
    }
    .ap-hero {
      position:relative;isolation:isolate;overflow:hidden;min-height:300px;
      display:flex;align-items:center;padding:clamp(25px,4vw,42px);
      margin:8px 0 22px;border-radius:27px;color:#fff;
      background:
        linear-gradient(100deg,rgba(13,22,48,.97) 0%,rgba(27,39,82,.91) 48%,rgba(21,111,119,.42) 100%),
        url("https://images.unsplash.com/photo-1456513080510-7bf3a84b82f8?auto=format&fit=crop&w=1900&q=88") center 48%/cover no-repeat;
      box-shadow:0 24px 60px rgba(23,38,82,.17);
    }
    .ap-hero:before {
      content:"";position:absolute;z-index:-1;width:270px;height:270px;
      right:5%;top:-175px;border:1px solid rgba(255,255,255,.22);
      border-radius:50%;box-shadow:0 0 0 25px rgba(255,255,255,.045),0 0 0 54px rgba(255,255,255,.025);
      animation:ap-orbit 18s linear infinite;
    }
    .ap-hero:after {
      content:"";position:absolute;z-index:-1;width:300px;height:300px;
      right:12%;bottom:-240px;border-radius:50%;
      background:radial-gradient(circle,rgba(42,209,198,.38),transparent 68%);
    }
    .ap-hero-copy{max-width:780px;position:relative;z-index:1}
    .ap-kicker{display:inline-flex;align-items:center;gap:8px;padding:7px 11px;
      border:1px solid rgba(215,243,106,.30);border-radius:999px;
      background:rgba(215,243,106,.12);color:#e1f69a;font-size:10px;
      font-weight:850;letter-spacing:1.6px}
    .ap-hero h1{color:#fff!important;font-size:clamp(30px,4.1vw,46px)!important;
      line-height:1.06!important;margin:16px 0 11px!important;max-width:720px}
    .ap-hero p{color:#e6edff!important;font-size:14px;line-height:1.75;
      max-width:680px;margin:0}
    .ap-hero-tags{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}
    .ap-hero-tags span{padding:7px 10px;border:1px solid rgba(255,255,255,.22);
      border-radius:999px;background:rgba(255,255,255,.10);color:#f5f7ff;font-size:11px}
    .ap-intro{padding:16px 18px;border:1px solid #e1e7f2;border-radius:17px;
      background:linear-gradient(110deg,#f0f2ff,#edfbf8);color:#596780;
      font-size:13px;line-height:1.7;margin:10px 0 20px}
    .ap-step{height:100%;padding:15px 16px;border:1px solid #e3e8f3;border-radius:16px;
      background:rgba(255,255,255,.84);box-shadow:0 7px 22px rgba(22,37,73,.035);
      transition:transform .2s ease,border-color .2s ease,box-shadow .2s ease}
    .ap-step:hover{transform:translateY(-3px);border-color:#cbd3ff;
      box-shadow:0 14px 30px rgba(35,51,105,.08)}
    .ap-step-number{display:grid;place-items:center;width:31px;height:31px;
      border-radius:10px;background:#eef0ff;color:#4b58dc;font-size:11px;font-weight:850;margin-bottom:10px}
    .ap-step strong{display:block;color:#1b2947;font-size:13px;margin-bottom:4px}
    .ap-step p{color:#6a7690;font-size:11px;line-height:1.5;margin:0}
    .ap-insight{height:100%;padding:18px 19px;border:1px solid #e3e8f3;
      border-radius:17px;background:linear-gradient(145deg,#fff,#f9fbff);
      box-shadow:0 8px 24px rgba(22,37,73,.045)}
    .ap-insight-label{font-size:10px;font-weight:850;letter-spacing:1.1px;
      color:#687695;text-transform:uppercase;margin-bottom:8px}
    .ap-insight strong{display:block;color:#1d2b4b;font-size:19px;line-height:1.25}
    .ap-insight p{color:#69758c;font-size:12px;line-height:1.6;margin:7px 0 0}
    .ap-form-note{padding:13px 15px;border-left:3px solid #18a89f;
      background:#effaf8;border-radius:0 12px 12px 0;color:#52657a;
      font-size:12px;line-height:1.6;margin:10px 0 14px}
    .ap-formula{height:100%;padding:18px;border:1px solid #e2e8f2;
      border-radius:17px;background:#fff}
    .ap-formula code{display:inline-block;padding:7px 9px;border-radius:9px;
      background:#f0f2ff;color:#3947b4;font-size:12px;white-space:normal}
    .ap-formula p{color:#69758c;font-size:12px;line-height:1.6;margin:9px 0 0}
    @keyframes ap-orbit{to{transform:rotate(360deg)}}
    @media(max-width:700px){
      .ap-hero{min-height:250px;padding:24px 20px;border-radius:20px;background-position:58% center}
      .ap-hero p{font-size:13px}.ap-hero-tags{gap:6px}
      .ap-step{padding:14px}.ap-insight{padding:16px}
    }
    @media(prefers-reduced-motion:reduce){
      .ap-hero:before{animation:none}
      .ap-step{transition:none}
      .ap-step:hover{transform:none}
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <section class="ap-hero">
      <div class="ap-hero-copy">
        <span class="ap-kicker">✦ YOUR RECORDS · CLEARER PICTURE · BETTER NEXT STEPS</span>
        <h1>Understand your academic story.</h1>
        <p>Bring your subject marks into one clear view. See how totals are calculated, compare subject results fairly and identify what you may want to review next.</p>
        <div class="ap-hero-tags">
          <span>Transparent calculations</span><span>Subject-by-subject insights</span><span>No invented grades</span>
        </div>
      </div>
    </section>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="ap-intro"><strong>What this tool does:</strong> calculates percentages from the marks you enter and explains the difference between a total-marks percentage and an equal-weight subject average. It does <strong>not</strong> assign grades, calculate official equivalencies, or predict admission or scholarship decisions.</div>',
    unsafe_allow_html=True,
)

step_cols = st.columns(3, gap="medium")
for col, number, heading, description in zip(
    step_cols,
    ["01", "02", "03"],
    ["Set your context", "Enter your marks", "Explore your results"],
    [
        "Choose the examination system and session.",
        "Add one row for each subject on your result.",
        "Review the calculations and export your summary.",
    ],
):
    with col:
        st.markdown(
            f'<div class="ap-step"><span class="ap-step-number">{number}</span><strong>{heading}</strong><p>{description}</p></div>',
            unsafe_allow_html=True,
        )

registry = load_registry()
coverage = registry.get("coverage", [])
systems = sorted({item["system"] for item in coverage})
countries = ["Pakistan", "Global", "Nigeria", "Türkiye", "United States", "England", "Russia", "India", "Other"]
qualifications = [
    "SSC", "HSSC", "Matric", "Intermediate", "IGCSE", "O Level", "AS Level",
    "A Level", "International GCSE", "International A Level", "WASSCE",
    "NECO SSCE", "YKS", "AP", "IB Diploma", "GCSE", "Other",
]

with st.form("academic_profile_builder", clear_on_submit=False):
    st.markdown("### 1. Examination context")
    st.caption("These labels help organise your report. Selecting a board here does not verify its grading rules.")
    context_cols = st.columns([1, 1.25, 1])
    country = context_cols[0].selectbox("Country / jurisdiction", countries)
    board_options = sorted({item["system"] for item in coverage if item["jurisdiction"] == country})
    board = context_cols[1].selectbox("Board / awarding body", board_options or systems)
    qualification = context_cols[2].selectbox("Qualification / level", qualifications)
    exam_session = st.text_input(
        "Examination session / year",
        placeholder="For example: May/June 2026 or Annual 2026",
        help="Use the session printed on your result statement. Do not enter your roll number or other personal identifiers.",
    )

    st.markdown("### 2. Your subject marks")
    st.caption("Enter one row per subject. Use the final subject total in this version; do not enter both a subject total and its component marks.")
    st.markdown(
        '<div class="ap-form-note"><strong>Before you begin:</strong> enter the marks earned and the maximum possible marks for each subject. The maximum can differ between subjects. Leave unused rows blank.</div>',
        unsafe_allow_html=True,
    )
    starter = pd.DataFrame(
        [
            {"Subject": "", "Marks obtained": None, "Maximum marks": None},
            {"Subject": "", "Marks obtained": None, "Maximum marks": None},
            {"Subject": "", "Marks obtained": None, "Maximum marks": None},
        ]
    )
    edited = st.data_editor(
        starter,
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        key="academic_marks_editor",
        column_config={
            "Subject": st.column_config.TextColumn("Subject", required=True, help="Use the exact subject name shown on your result."),
            "Marks obtained": st.column_config.NumberColumn("Marks obtained", min_value=0, step=1, format="%.2f", help="Marks you earned."),
            "Maximum marks": st.column_config.NumberColumn("Maximum marks", min_value=0.01, step=1, format="%.2f", help="Maximum possible marks for this subject."),
        },
    )
    submitted = st.form_submit_button("Analyse my academic profile", type="primary", use_container_width=True)

if submitted:
    rows = []
    for _, row in edited.iterrows():
        subject_value = row.get("Subject", "")
        if pd.isna(subject_value) or not str(subject_value).strip():
            continue
        rows.append(
            {
                "subject": str(subject_value).strip(),
                "marks_obtained": row.get("Marks obtained"),
                "maximum_marks": row.get("Maximum marks"),
            }
        )
    try:
        st.session_state["academic_profile_report"] = calculate_academic_profile(rows)
        st.session_state["academic_profile_context"] = {
            "country": country,
            "board": board,
            "qualification": qualification,
            "exam_session": exam_session.strip() or "Not specified",
        }
        st.session_state.pop("academic_profile_error", None)
    except ValueError as exc:
        st.session_state["academic_profile_error"] = str(exc)
        st.session_state.pop("academic_profile_report", None)

if st.session_state.get("academic_profile_error"):
    st.error(st.session_state["academic_profile_error"])

report = st.session_state.get("academic_profile_report")
if report:
    context = st.session_state.get("academic_profile_context", {})
    subjects = pd.DataFrame(report["subjects"]).sort_values("percentage", ascending=True)
    display_subjects = subjects.rename(
        columns={
            "subject": "Subject",
            "marks_obtained": "Marks obtained",
            "maximum_marks": "Maximum marks",
            "percentage": "Percentage",
        }
    )

    st.divider()
    st.markdown("## 3. Your academic snapshot")
    context_line = " · ".join(
        str(context.get(key) or "Not specified")
        for key in ["country", "board", "qualification", "exam_session"]
    )
    st.caption("Report context: " + context_line)

    metric_cols = st.columns(4, gap="medium")
    metric_cols[0].metric("Total-marks percentage", f"{report['overall_percentage']:.2f}%")
    metric_cols[1].metric(
        "Marks combined",
        f"{report['total_marks_obtained']:g} / {report['total_maximum_marks']:g}",
    )
    metric_cols[2].metric("Subjects included", report["subject_count"])
    metric_cols[3].metric(
        "Equal-weight subject average",
        f"{report['simple_average_subject_percentage']:.2f}%",
    )

    st.markdown("### Subject-by-subject view")
    st.caption("Each bar shows the percentage calculated from that subject's own marks and maximum marks.")
    chart = px.bar(
        subjects,
        x="percentage",
        y="subject",
        orientation="h",
        text="percentage",
        range_x=[0, 100],
        color="percentage",
        color_continuous_scale=["#f39b80", "#6971ec", "#16a99f"],
        title="Your entered subject percentages",
    )
    chart.update_traces(texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
    chart.update_layout(
        height=max(300, 52 * len(subjects)),
        margin=dict(l=8, r=35, t=48, b=12),
        xaxis_title="Percentage",
        yaxis_title="",
        coloraxis_showscale=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(range=[0, 112], dtick=20, gridcolor="#e9edf5", zeroline=False),
        yaxis=dict(automargin=True),
        font=dict(family="Inter, DM Sans, sans-serif", color="#53617a"),
    )
    st.plotly_chart(chart, use_container_width=True, config={"displayModeBar": False})

    insight_cols = st.columns(2, gap="medium")
    with insight_cols[0]:
        st.markdown(
            f'<div class="ap-insight"><div class="ap-insight-label">Highest entered percentage</div><strong>{report["strongest_subject"]} · {report["strongest_percentage"]:.2f}%</strong><p>This is the highest percentage among the subjects you entered. It is a description of this record, not a prediction of future results.</p></div>',
            unsafe_allow_html=True,
        )
    with insight_cols[1]:
        st.markdown(
            f'<div class="ap-insight"><div class="ap-insight-label">Lowest entered percentage</div><strong>{report["improvement_subject"]} · {report["improvement_percentage"]:.2f}%</strong><p>You may choose to review this subject&#39;s topics or assessment feedback. One result alone does not define your ability.</p></div>',
            unsafe_allow_html=True,
        )

    with st.expander("View the exact subject calculations"):
        st.dataframe(display_subjects, use_container_width=True, hide_index=True)

    st.markdown("### Why are there two overall averages?")
    formula_cols = st.columns(2, gap="medium")
    with formula_cols[0]:
        st.markdown(
            f'<div class="ap-formula"><strong>Total-marks percentage</strong><p><code>Total marks earned ÷ Total maximum marks × 100</code></p><strong>{report["overall_percentage"]:.2f}%</strong><p>Subjects with larger maximum-mark totals contribute more to this combined calculation.</p></div>',
            unsafe_allow_html=True,
        )
    with formula_cols[1]:
        st.markdown(
            f'<div class="ap-formula"><strong>Equal-weight subject average</strong><p><code>Add each subject percentage ÷ Number of subjects</code></p><strong>{report["simple_average_subject_percentage"]:.2f}%</strong><p>Every subject percentage contributes equally, regardless of its maximum marks.</p></div>',
            unsafe_allow_html=True,
        )

    st.markdown("### What to do with this snapshot")
    next_cols = st.columns(3, gap="medium")
    next_steps = [
        ("Check the source record", "Compare every entered number with your official statement before relying on the calculation."),
        ("Choose a useful review", "Look at the topics and feedback for any subject you want to strengthen."),
        ("Update after new results", "Re-enter your marks after a new assessment to compare records over time."),
    ]
    for col, (heading, description) in zip(next_cols, next_steps):
        with col:
            st.markdown(
                f'<div class="ap-step"><strong>{heading}</strong><p>{description}</p></div>',
                unsafe_allow_html=True,
            )

    st.info(report["grade_note"])
    st.caption(report["interpretation"])
    export_cols = st.columns(2, gap="medium")
    payload = {"context": context, **report}
    export_cols[0].download_button(
        "Download full report (JSON)",
        json.dumps(payload, indent=2),
        "edubridge_academic_profile.json",
        "application/json",
        use_container_width=True,
    )
    export_cols[1].download_button(
        "Download subject table (CSV)",
        display_subjects.to_csv(index=False),
        "edubridge_subject_results.csv",
        "text/csv",
        use_container_width=True,
    )
    if st.button("Clear this session's analysis", use_container_width=True):
        st.session_state.pop("academic_profile_report", None)
        st.session_state.pop("academic_profile_context", None)
        st.session_state.pop("academic_profile_error", None)
        st.rerun()
else:
    st.markdown("### Your results will appear here")
    st.caption("Complete the examination context and subject table above, then select “Analyse my academic profile”. No sample scores or made-up records are displayed.")

st.divider()
st.caption(
    "Privacy by design: calculations run for this session. This page does not request your name, roll number, certificate images or identity documents. Avoid entering personal identifiers in subject names."
)
