from __future__ import annotations

import html
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from src.knowledge_base import load_registry
from src.subject_catalogue import matches_subject_family

st.set_page_config(
    page_title="Global Subject Catalogue | EduBridge AI",
    page_icon="🌐",
    layout="wide",
)

from src.navigation import render_page_sidebar
from src.visual_design import apply_visual_identity

render_page_sidebar("Subject Catalogue")
apply_visual_identity()

ROOT = Path(__file__).resolve().parents[1]
catalog = json.loads(
    (ROOT / "data" / "knowledge" / "subject_catalog.json").read_text(encoding="utf-8")
)
registry = load_registry()
source_by_id = {item["source_id"]: item for item in registry.get("sources", [])}
catalogues = catalog.get("catalogues", [])
subject_groups = catalog.get("subject_groups", [])

st.markdown(
    """
    <style>
    .sc-hero {
      position:relative;isolation:isolate;overflow:hidden;min-height:285px;
      display:flex;align-items:center;padding:clamp(25px,4vw,42px);
      margin:8px 0 22px;border-radius:27px;color:#fff;
      background:
        linear-gradient(100deg,rgba(13,22,48,.97) 0%,rgba(27,39,82,.91) 48%,rgba(21,111,119,.48) 100%),
        url("https://images.unsplash.com/photo-1524995997946-a1c2e315a42f?auto=format&fit=crop&w=1900&q=88") center 48%/cover no-repeat;
      box-shadow:0 24px 60px rgba(23,38,82,.17);
    }
    .sc-hero:before {
      content:"";position:absolute;z-index:-1;width:280px;height:280px;
      right:5%;top:-180px;border:1px solid rgba(255,255,255,.22);
      border-radius:50%;box-shadow:0 0 0 26px rgba(255,255,255,.045),0 0 0 56px rgba(255,255,255,.025);
      animation:sc-orbit 20s linear infinite;
    }
    .sc-hero-copy{max-width:800px;position:relative;z-index:1}
    .sc-kicker{display:inline-flex;padding:7px 11px;border:1px solid rgba(215,243,106,.3);
      border-radius:999px;background:rgba(215,243,106,.12);color:#e1f69a;
      font-size:10px;font-weight:850;letter-spacing:1.6px}
    .sc-hero h1{color:#fff!important;font-size:clamp(30px,4.1vw,46px)!important;
      line-height:1.06!important;margin:16px 0 11px!important}
    .sc-hero p{color:#e6edff!important;font-size:14px;line-height:1.75;margin:0;max-width:700px}
    .sc-tags{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}
    .sc-tags span{padding:7px 10px;border:1px solid rgba(255,255,255,.22);
      border-radius:999px;background:rgba(255,255,255,.10);color:#f5f7ff;font-size:11px}
    .sc-note{padding:15px 17px;border:1px solid #dce8ee;border-radius:16px;
      background:linear-gradient(110deg,#f0f2ff,#edfbf8);color:#53647d;
      font-size:12px;line-height:1.7;margin:12px 0 18px}
    .sc-card{padding:19px 20px;border:1px solid #e2e8f2;border-radius:18px;
      background:linear-gradient(145deg,#fff,#f9fbff);box-shadow:0 8px 24px rgba(22,37,73,.045);
      margin:8px 0 13px;transition:transform .2s ease,border-color .2s ease,box-shadow .2s ease}
    .sc-card:hover{transform:translateY(-2px);border-color:#cbd3ff;box-shadow:0 14px 30px rgba(35,51,105,.08)}
    .sc-meta{color:#5261c9;font-size:10px;font-weight:850;letter-spacing:1.2px;text-transform:uppercase}
    .sc-card h3{font-size:20px!important;letter-spacing:-.025em!important;margin:7px 0 9px!important}
    .sc-subjects{display:flex;flex-wrap:wrap;gap:7px;margin:13px 0}
    .sc-chip{display:inline-block;padding:6px 9px;border-radius:999px;
      background:#f0f2ff;color:#414eaa;border:1px solid #e0e4ff;font-size:11px}
    .sc-status{display:inline-block;padding:6px 9px;border-radius:999px;font-size:10px;font-weight:800}
    .sc-status-reviewed{background:#eaf8f2;color:#176b4d;border:1px solid #ccebdc}
    .sc-status-historical{background:#fff5e8;color:#8b5b19;border:1px solid #f1dfbd}
    .sc-foot{color:#68758b;font-size:12px;line-height:1.65;margin-top:10px}
    .sc-source{display:inline-block;margin:4px 8px 0 0;font-size:12px;font-weight:700}
    @keyframes sc-orbit{to{transform:rotate(360deg)}}
    @media(max-width:700px){
      .sc-hero{min-height:245px;padding:23px 20px;border-radius:20px;background-position:58% center}
      .sc-hero p{font-size:13px}.sc-card{padding:16px}
    }
    @media(prefers-reduced-motion:reduce){
      .sc-hero:before{animation:none}.sc-card{transition:none}.sc-card:hover{transform:none}
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <section class="sc-hero">
      <div class="sc-hero-copy">
        <span class="sc-kicker">✦ GLOBAL QUALIFICATION DISCOVERY</span>
        <h1>Find your subjects. Understand your system.</h1>
        <p>Explore a growing, source-linked directory of subjects across selected national and international qualifications. Start with your education system, then narrow the list to the subjects you need.</p>
        <div class="sc-tags">
          <span>Search across systems</span><span>Official-source links</span><span>Clear research status</span>
        </div>
      </div>
    </section>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="sc-note">
      <strong>Important:</strong> this is a discovery catalogue, not a complete syllabus database.
      Subject availability, combinations, syllabus codes and examination routes can change by
      qualification, school, region and session. A reviewed catalogue page does not mean every
      subject specification has been checked. Always confirm your exact current requirements with
      the awarding body before making examination decisions.
    </div>
    """,
    unsafe_allow_html=True,
)

total_subject_entries = sum(len(item.get("subjects", [])) for item in catalogues)
jurisdictions = sorted({item.get("jurisdiction", "Unspecified") for item in catalogues})
reviewed_count = sum(item.get("status") == "catalogue_verified" for item in catalogues)
metric_cols = st.columns(3, gap="medium")
metric_cols[0].metric("Qualification catalogue records", len(catalogues))
metric_cols[1].metric("Subject entries listed", total_subject_entries)
metric_cols[2].metric("Jurisdictions represented", len(jurisdictions))
st.caption(
    f"Dataset updated {catalog.get('updated_on', 'date not recorded')} · "
    f"{reviewed_count} catalogue records have a reviewed official catalogue or curriculum source."
)

st.markdown("## Explore the directory")
filter_cols = st.columns([1, 1.15, 1.4], gap="medium")
country_options = ["All jurisdictions"] + jurisdictions
country = filter_cols[0].selectbox("Jurisdiction", country_options)
available_systems = sorted(
    {
        item.get("system", "Unspecified")
        for item in catalogues
        if country == "All jurisdictions" or item.get("jurisdiction") == country
    }
)
system_options = ["All education systems"] + available_systems
system = filter_cols[1].selectbox("Awarding body / system", system_options)
query_prefill = st.session_state.pop("subject_catalogue_query", "")
query = filter_cols[2].text_input(
    "Search subjects or qualifications",
    value=query_prefill,
    placeholder="Try Biology, Computer Science, A Level…",
    key="subject_catalogue_search",
)
group = st.selectbox("Subject family", ["All subject families"] + subject_groups)

family_terms = {
    "Languages": ["English", "Urdu", "Sindhi", "Pashto", "Arabic", "Persian", "French", "Punjabi", "Chinese", "German", "Spanish", "Tamil", "Afrikaans", "Bangla", "Hausa", "Igbo", "Yoruba", "Turkish"],
    "Mathematics and Statistics": ["Math", "Statistics", "Calculus", "Precalculus"],
    "Sciences": ["Science", "Physics", "Chemistry", "Biology", "Agriculture", "Marine", "Environmental", "Human Biology"],
    "Computing and Technology": ["Computer", "Information Technology", "digital", "Technical", "Cybersecurity", "Informatics", "Artificial Intelligence"],
    "Business and Economics": ["Economics", "Accounting", "Commerce", "Business", "Entrepreneurship", "Marketing", "Finance"],
    "Humanities and Social Sciences": ["History", "Geography", "Civics", "Psychology", "Sociology", "Philosophy", "Education", "Government", "Politics", "Global Perspectives", "Law"],
    "Arts and Design": ["Art", "Fine Arts", "Design", "Drawing", "Drama", "Music", "Media"],
    "Physical Education and Health": ["Health", "Physical Education", "Sport"],
    "Technical and Vocational": ["Technical", "vocational", "Agriculture", "Home Economics", "Catering", "Fashion", "Solar", "Hardware", "Horticulture"],
    "Religious and Cultural Studies": ["Islamic", "Islamiyat", "Ethics", "Pakistan Studies", "Culture", "Biblical", "Hinduism", "Religious"],
}

filtered = []
for item in catalogues:
    if country != "All jurisdictions" and item.get("jurisdiction") != country:
        continue
    if system != "All education systems" and item.get("system") != system:
        continue

    subjects = item.get("subjects", [])
    if group != "All subject families":
        terms = family_terms.get(group, [])
        subjects = [
            subject for subject in subjects
            if matches_subject_family(subject, terms)
        ]

    if query.strip():
        search_text = " ".join(
            [item.get("system", ""), item.get("qualification", ""), item.get("jurisdiction", "")]
            + subjects
        ).casefold()
        if query.strip().casefold() not in search_text:
            continue
        subjects = [
            subject for subject in subjects
            if query.strip().casefold() in subject.casefold()
        ] or subjects

    if subjects:
        filtered.append((item, subjects))

result_count = sum(len(subjects) for _, subjects in filtered)
result_cols = st.columns(2)
result_cols[0].metric("Matching qualification records", len(filtered))
result_cols[1].metric("Matching subject entries", result_count)

if not filtered:
    st.info("No matching entries found. Try clearing a filter or using a broader search.")
else:
    for item, subjects in filtered:
        system_name = html.escape(str(item.get("system", "Unspecified")))
        jurisdiction = html.escape(str(item.get("jurisdiction", "Unspecified")))
        qualification = html.escape(str(item.get("qualification", "Unspecified")))
        note = html.escape(str(item.get("note", "")))
        is_reviewed = item.get("status") == "catalogue_verified"
        status_text = (
            "Official catalogue page reviewed"
            if is_reviewed
            else "Historical reference — recheck current offering"
        )
        status_class = "sc-status-reviewed" if is_reviewed else "sc-status-historical"
        visible_subjects = "".join(
            f'<span class="sc-chip">{html.escape(str(subject))}</span>'
            for subject in subjects
        )
        st.markdown(
            f"""
            <article class="sc-card">
              <div class="sc-meta">{jurisdiction} · {qualification}</div>
              <h3>{system_name}</h3>
              <span class="sc-status {status_class}">{status_text}</span>
              <div class="sc-subjects">{visible_subjects}</div>
              <div class="sc-foot">{note}</div>
            </article>
            """,
            unsafe_allow_html=True,
        )

        source_links = []
        for source_id in item.get("source_ids", []):
            source = source_by_id.get(source_id)
            if not source or not source.get("source_url"):
                continue
            title = html.escape(str(source.get("title") or source_id))
            url = html.escape(str(source["source_url"]), quote=True)
            source_links.append(f'<a class="sc-source" href="{url}" target="_blank" rel="noopener noreferrer">↗ {title}</a>')
        if source_links:
            st.markdown("**Evidence and source links**", help="Open the awarding body's source material to verify current requirements.")
            st.markdown(" ".join(source_links), unsafe_allow_html=True)

        with st.expander(f"View all {len(subjects)} listed subject entries"):
            st.write(" · ".join(subjects))

    export_rows = [
        {
            "jurisdiction": item.get("jurisdiction"),
            "education_system": item.get("system"),
            "qualification": item.get("qualification"),
            "catalogue_status": item.get("status"),
            "subject": subject,
            "source_ids": "; ".join(item.get("source_ids", [])),
        }
        for item, subjects in filtered
        for subject in subjects
    ]
    st.download_button(
        "Download these filtered results (CSV)",
        pd.DataFrame(export_rows).to_csv(index=False),
        file_name="edubridge_subject_catalogue.csv",
        mime="text/csv",
        use_container_width=True,
    )

st.divider()
st.markdown("### How to use this catalogue responsibly")
guide_cols = st.columns(3, gap="medium")
guide = [
    ("1. Identify your system", "Choose the country, awarding body and exact qualification shown on your school or examination documents."),
    ("2. Verify the current year", "Open the official source and check the current syllabus, subject code, route and examination session."),
    ("3. Check the full specification", "A subject name alone does not confirm components, assessment weighting, entry eligibility or grade boundaries."),
]
for col, (heading, description) in zip(guide_cols, guide):
    with col:
        st.markdown(
            f'<div class="sc-card"><strong>{heading}</strong><div class="sc-foot">{description}</div></div>',
            unsafe_allow_html=True,
        )

st.caption(
    "EduBridge AI uses this directory for subject discovery only. It does not guarantee that a subject is offered at a particular school, centre or examination session."
)
