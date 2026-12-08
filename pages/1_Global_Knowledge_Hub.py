from __future__ import annotations
import json
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
from src.knowledge_base import EducationalKnowledgeBase, evaluate_retrieval, load_registry

st.set_page_config(page_title="Global Knowledge Hub | EduBridge AI", page_icon="🌍", layout="wide")
from src.navigation import render_page_sidebar
from src.visual_design import apply_visual_identity

st.markdown("""
<style>
section[data-testid="stSidebar"] {background:linear-gradient(180deg,#171a35 0%,#242653 100%);border-right:0}
section[data-testid="stSidebar"] * {color:#f6f7ff}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {color:#b9bddb}
section[data-testid="stSidebar"] hr {border-color:rgba(255,255,255,.16)}
section[data-testid="stSidebar"] [data-testid="stButton"] button,
section[data-testid="stSidebar"] [data-testid="stPageLink"] a {
  border-radius:12px;min-height:42px;font-weight:650
}
section[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"] {
  background:linear-gradient(100deg,#6556ed,#168d9a);border:0;color:#fff
}
.eb-sidebar-brand {display:flex;align-items:center;gap:12px;margin:8px 0 10px}
.eb-sidebar-mark {display:grid;place-items:center;width:42px;height:42px;border-radius:14px;background:linear-gradient(135deg,#6757f5,#27c9d2);font-size:22px;color:#fff}
.eb-sidebar-brand strong {display:block;color:#fff;font-size:21px;letter-spacing:-.6px}
.eb-sidebar-brand span {display:block;color:#bfc4e7;font-size:9px;letter-spacing:1.2px;margin-top:3px}
.eb-sidebar-section {color:#c7f36b;font-size:10px;font-weight:800;letter-spacing:1.5px;margin:16px 0 8px}
@media(max-width:700px) {
 .main .block-container {padding:1rem .85rem 2rem}
 .kb-hero,.profile-hero,.catalog-hero {padding:22px 20px;border-radius:20px}
 .kb-hero h1,.profile-hero h1,.catalog-hero h1 {font-size:29px}
}
</style>
""", unsafe_allow_html=True)
render_page_sidebar("Global Knowledge Hub")

st.markdown("""
<style>
.stApp{background:linear-gradient(135deg,#f5f7ff 0%,#f9fbff 55%,#eef8f8 100%)}
.kb-hero{padding:30px 34px;border-radius:24px;background:linear-gradient(115deg,#171a35,#343477 62%,#087f8c);color:white;margin:8px 0 24px}
.kb-hero h1{color:white!important;font-size:38px;margin:0 0 8px}
.kb-hero p{color:#e3e9ff;font-size:15px;margin:0;max-width:820px}
.kb-eyebrow{display:inline-flex;align-items:center;gap:8px;padding:7px 11px;border:1px solid rgba(210,241,124,.28);border-radius:999px;background:rgba(210,241,124,.1);color:#d8f58e;font-size:10px;font-weight:850;letter-spacing:1.5px}
.kb-section-intro{padding:15px 17px;border:1px solid #e2e8f4;border-radius:16px;background:linear-gradient(110deg,#f0f2ff,#edfbf8);color:#58627b;font-size:13px;line-height:1.65;margin:8px 0 18px}
.kb-source-card{padding:4px 0}
.kb-source-meta{color:#68748b;font-size:12px}
.kb-status{display:inline-block;padding:4px 8px;border-radius:999px;background:#eaf7ef;color:#226b49;font-size:10px;font-weight:800;letter-spacing:.4px}
.kb-query-hint{color:#6b7590;font-size:12px;margin:4px 0 10px}
@media(max-width:700px){.kb-hero{padding:23px 20px}.kb-hero h1{font-size:29px!important}.kb-section-intro{padding:13px}}

</style>
""",unsafe_allow_html=True)
apply_visual_identity()
registry=load_registry()
kb=EducationalKnowledgeBase(registry)
st.markdown('<div class="kb-hero"><span class="kb-eyebrow">🌍 LEARN BEYOND BORDERS · EVIDENCE FIRST</span><h1>Global Knowledge Hub</h1><p>Find your way through qualification systems, compare education pathways and follow every answer back to its official source.</p></div>',unsafe_allow_html=True)
coverage=registry["coverage"]
verified_pathways=sum(1 for item in coverage if item.get("status") in {"verified_snippet","specification_verified","catalogue_verified"})
pending_pathways=sum(1 for item in coverage if item.get("status")=="discovery_pending")
a,b,c=st.columns(3)
a.metric("Reviewed source records",len(kb.documents),help="Records with reviewed official-source notes that are searchable.")
b.metric("Pathways with reviewed sources",verified_pathways,help="A reviewed source does not mean every subject or rule has been fully indexed.")
c.metric("Pathways awaiting review",pending_pathways,help="Listed for discovery; not yet treated as verified guidance.")
st.markdown('<div class="kb-section-intro"><strong>How to use this hub:</strong> ask a focused question, narrow it by qualification or jurisdiction, then open the official source before making an academic decision. Search results are source notes, not a replacement for the current official handbook.</div>',unsafe_allow_html=True)

search_tab,coverage_tab,eval_tab=st.tabs(["🔎 Ask the knowledge base","🌐 Global coverage","🧪 Retrieval evaluation"])
with search_tab:
    st.subheader("Ask an examination or qualification question")
    st.caption("This first release searches reviewed official-source notes. It does not yet ingest every full syllabus or generate unrestricted AI answers.")
    st.markdown("**Start with a question students commonly need answered**")
    examples=[
        "How does Cambridge publish grade thresholds?",
        "Where can I find FBISE HSSC model papers?",
        "What is the structure of the IB Diploma Programme?",
    ]
    example_cols=st.columns(3)
    for col,example,index in zip(example_cols,examples,range(len(examples))):
        with col:
            if st.button(example,key=f"kb_example_{index}",use_container_width=True):
                st.session_state["kb_query"]=example
    query=st.text_input("Your question",placeholder="Ask about an exam board, qualification or assessment rule",key="kb_query")
    f1,f2,f3=st.columns(3)
    jurisdictions=["Any jurisdiction"]+sorted({x["jurisdiction"] for x in kb.documents})
    qualifications=["Any qualification"]+sorted({x["qualification"] for x in kb.documents})
    jurisdiction=f1.selectbox("Jurisdiction",jurisdictions)
    qualification=f2.selectbox("Qualification",qualifications)
    top_k=f3.selectbox("Sources to retrieve",[3,5,8],index=1)
    if st.button("Search reviewed sources",type="primary",use_container_width=True):
        if not query.strip():
            st.warning("Enter a question first, or choose one of the example questions above.")
        else:
            results=kb.search(query,jurisdiction=None if jurisdiction=="Any jurisdiction" else jurisdiction,qualification=None if qualification=="Any qualification" else qualification,top_k=top_k)
            if not results:
                st.warning("No reviewed source matched this wording and filter combination. Try broader terms or explore the coverage tab. EduBridge will not invent an answer.")
            else:
                st.success(f"Found {len(results)} reviewed source record(s). Open the official documents to confirm the exact rule.")
                for i,item in enumerate(results,1):
                    with st.container(border=True):
                        st.markdown(f"**{i}. {item['title']}**")
                        st.markdown('<span class="kb-status">REVIEWED SOURCE NOTES</span>',unsafe_allow_html=True)
                        st.caption(f"{item['publisher']} · {item['jurisdiction']} · {item['qualification']} · retrieval similarity {item['relevance_score']:.3f}")
                        if item.get("summary"):
                            st.write(item["summary"])
                        if item.get("topics"):
                            st.caption("Topics: "+", ".join(item["topics"]))
                        st.markdown("**What the reviewed notes say**")
                        for note in item["matched_notes"]:
                            st.markdown(f"- {note}")
                        st.info(item.get("limits","Use the linked official document to confirm the exact subject, qualification and examination session."))
                        st.link_button("Read the official source ↗",item["source_url"])
    st.caption("Retrieval similarity helps order potentially relevant notes. It is not a confidence score, an answer-accuracy score or proof that a rule applies to your situation.")

with coverage_tab:
    st.subheader("Qualification-system coverage")
    st.caption("Explore the qualification pathways represented in EduBridge. Each link opens the awarding body or official source where available.")
    frame=pd.DataFrame(coverage)
    cf1,cf2=st.columns(2)
    regions=["All regions"]+sorted(frame["jurisdiction"].unique())
    statuses=["All review statuses","Reviewed source available","Awaiting source review"]
    selected_region=cf1.selectbox("Filter by region",regions,key="kb_coverage_region")
    selected_status=cf2.selectbox("Filter by evidence status",statuses,key="kb_coverage_status")
    visible=frame.copy()
    if selected_region!="All regions":
        visible=visible[visible["jurisdiction"]==selected_region]
    if selected_status=="Reviewed source available":
        visible=visible[visible["status"].isin(["verified_snippet","specification_verified","catalogue_verified"])]
    elif selected_status=="Awaiting source review":
        visible=visible[visible["status"]=="discovery_pending"]
    counts=visible.groupby("jurisdiction").size().reset_index(name="pathways")
    if counts.empty:
        st.info("No pathways match these filters.")
    else:
        chart=px.bar(counts,x="jurisdiction",y="pathways",title="Listed qualification pathways in this view")
        chart.update_layout(xaxis_title="",yaxis_title="Listed pathways",showlegend=False)
        st.plotly_chart(chart,use_container_width=True)
    for region in sorted(visible["jurisdiction"].unique()):
        subset=visible[visible["jurisdiction"]==region]
        with st.expander(f"{region} · {len(subset)} listed pathways"):
            for _,row in subset.iterrows():
                status_label="Reviewed official-source notes" if row["status"] in {"verified_snippet","specification_verified","catalogue_verified"} else "Awaiting source review"
                st.markdown(f"**{row['system']}** · {row['qualification']}")
                st.caption(status_label+" · "+row.get("next_task",""))
                if row["source_ids"]:
                    for source_id in row["source_ids"]:
                        source=next((s for s in registry["sources"] if s["source_id"]==source_id),None)
                        if source:
                            st.markdown(f"[{source['title']} ↗]({source['source_url']})")
                else:
                    st.caption("No reviewed official source is linked yet. This pathway is listed for discovery, not verified guidance.")
                st.divider()

with eval_tab:
    st.subheader("Measure retrieval instead of guessing")
    cases_path=Path(__file__).resolve().parents[1]/"data"/"knowledge"/"evaluation_cases.json"
    cases=json.loads(cases_path.read_text(encoding="utf-8"))
    report=evaluate_retrieval(kb,cases,top_k=5)
    x,y,z=st.columns(3)
    x.metric("Evaluation questions",report["total_cases"])
    y.metric("Source Recall@5",f"{report['recall_at_k']:.0%}")
    z.metric("Mean reciprocal rank",f"{report['mrr_at_k']:.3f}")
    st.caption(report["warning"])
    st.dataframe(pd.DataFrame(report["results"]),use_container_width=True,hide_index=True)
    st.download_button("Download evaluation report",json.dumps(report,indent=2),"edubridge_retrieval_evaluation.json","application/json")
st.divider()
st.caption("EduBridge AI · Phase 6 foundation · Verify the exact qualification, subject, level and examination session against the official source.")