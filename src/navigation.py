"""Shared navigation for the EduBridge main app and standalone tools."""
from __future__ import annotations

import streamlit as st

WORKSPACES = [
    ("Welcome", "✨", "Start here"),
    ("Dashboard", "🏠", "Your learning overview"),
    ("AI Teacher", "🤖", "Ask and understand"),
    ("Student Navigator", "🧭", "Plan your next steps"),
    ("My learning profile", "👤", "Your subjects and goals"),
    ("Career pathways", "🧩", "Explore future options"),
    ("Study planner", "📅", "Organise your week"),
    ("Research insights", "📊", "Explore data science"),
    ("Student feedback", "💬", "Help improve EduBridge"),
    ("Account & privacy", "🔒", "Manage your account"),
    ("About EduBridge", "ℹ️", "How the platform works"),
]


def _open_workspace(name: str) -> None:
    st.session_state["navigate_to_workspace"] = name
    st.switch_page("app.py")


def _switch_to_main_workspace() -> None:
    """Move from a standalone tool into the selected main-app workspace."""
    selected = st.session_state.get("workspace")
    if selected in {name for name, _, _ in WORKSPACES}:
        st.session_state["navigate_to_workspace"] = selected
        st.switch_page("app.py")


def render_page_sidebar(active_page: str) -> None:
    """Render the same workspace selector, tools and account state as app.py."""
    from src.account_store import clear_auth_session, get_supabase_client, restore_auth_session

    with st.sidebar:
        st.markdown("## 🎓 EduBridge AI")
        st.caption("YOUR LEARNING & CAREER COMPANION")

        icons = {name: icon for name, icon, _ in WORKSPACES}
        st.radio(
            "WORKSPACE",
            list(icons),
            format_func=lambda workspace: f"{icons[workspace]}  {workspace}",
            label_visibility="visible",
            key="workspace",
            on_change=_switch_to_main_workspace,
        )

        st.divider()
        st.markdown("**EXPLORE TOOLS**")
        st.page_link("pages/1_Global_Knowledge_Hub.py", label="Global Knowledge Hub", icon="🌍")
        st.page_link("pages/2_Academic_Profile_Analyzer.py", label="Academic Profile Analyzer", icon="📊")
        st.page_link("pages/3_Subject_Catalogue.py", label="Subject Catalogue", icon="📚")
        st.divider()

        client = get_supabase_client()
        user = restore_auth_session(client) if client else None
        if user:
            st.success("Signed in")
            st.caption(user.email or "Student account")
            if st.button("Sign out", key=f"tool_signout_{active_page}", use_container_width=True):
                try:
                    client.auth.sign_out()
                finally:
                    clear_auth_session()
                    st.rerun()
        elif client:
            st.info("Sign in to save your learning profile.")
            if st.button("Open Account & privacy", key=f"tool_account_{active_page}", use_container_width=True):
                _open_workspace("Account & privacy")
        else:
            st.warning("Student accounts need Supabase setup.")

        st.caption("A student-centred learning companion")
        st.caption("Your profile stays in this browser session unless you download it.")
