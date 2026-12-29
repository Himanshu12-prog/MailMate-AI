import streamlit as st
from config.settings import settings
from services.gmail_service import (
    is_gmail_connected,
    get_gmail_service,
    disconnect_gmail,
)


def render_settings_page() -> None:
    st.title("Settings")
    st.caption("Manage defaults, model configuration, and Gmail account connection.")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            f"""
            <div class="mm-card">
                <h3>AI Configuration</h3>
                <p>Chat Model: <b>{settings.OPENAI_CHAT_MODEL}</b><br>
                Whisper Model: <b>{settings.OPENAI_WHISPER_MODEL}</b></p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            """
            <div class="mm-card">
                <h3>Security Policy</h3>
                <p>Mode: <b>Drafts Only</b><br>
                Automatic Sending: <b>Disabled</b></p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")
    st.subheader("Gmail Account Connection")

    if is_gmail_connected():
        st.success("Gmail is connected! You can create drafts directly from Compose Email.")
        if st.button("Disconnect Gmail", type="secondary"):
            disconnect_gmail()
            st.rerun()
    else:
        st.info("Place your `credentials.json` inside `mailmate_ai/` and click Connect below.")
        if st.button("🔗 Connect Gmail Account", type="primary"):
            with st.spinner("Waiting for Google login in your browser..."):
                try:
                    get_gmail_service(interactive=True)
                    st.success("Gmail connected successfully!")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Connection failed: {exc}")
