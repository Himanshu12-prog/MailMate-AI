import streamlit as st
from config.settings import settings


def render_sidebar() -> str:
    """Renders the navigation sidebar and returns the selected page name."""
    with st.sidebar:
        st.markdown(f'<div class="mm-brand">{settings.APP_NAME}</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="mm-subtitle">Hinglish & Voice → Professional English</div>',
            unsafe_allow_html=True,
        )

        st.markdown("---")

        page = st.radio(
            "Navigation",
            options=[
                "Compose Email",
                "Reply Assistant",
                "Email History",
                "Settings",
            ],
            index=0,
            label_visibility="collapsed",
        )

        st.markdown("---")

        # Connection status indicators (wired up live in Phases 4 & 6)
        st.caption("SYSTEM STATUS")
        openai_ready = bool(settings.OPENAI_API_KEY and "your_openai" not in settings.OPENAI_API_KEY)
        gmail_ready = settings.GOOGLE_TOKEN_FILE.exists()

        if openai_ready:
            st.markdown('<span class="mm-badge-ok">● OpenAI Ready</span>', unsafe_allow_html=True)
        else:
            st.markdown('<span class="mm-badge-warn">● OpenAI Key Pending</span>', unsafe_allow_html=True)

        st.write("")

        if gmail_ready:
            st.markdown('<span class="mm-badge-ok">● Gmail Connected</span>', unsafe_allow_html=True)
        else:
            st.markdown('<span class="mm-badge-warn">● Gmail Not Linked</span>', unsafe_allow_html=True)

        st.markdown("---")
        st.caption("Safety Mode: Drafts Only (No Auto-Send)")

    return page
