import streamlit as st
from config.settings import settings
from services.ai_service import generate_reply
from services.gmail_service import (
    is_gmail_connected,
    list_recent_threads,
    get_thread_details,
    create_gmail_draft,
)
from services.db_service import save_email_record


def render_reply_page() -> None:
    st.title("Reply Assistant")
    st.caption("Read any Gmail thread and generate a context-aware English draft reply.")

    if not is_gmail_connected():
        st.warning("Gmail is not connected yet. Go to **Settings** to link your account first.")
        return

    if st.button("🔄 Refresh Inbox Threads"):
        st.session_state.pop("inbox_threads", None)

    if "inbox_threads" not in st.session_state:
        with st.spinner("Loading your recent inbox threads..."):
            try:
                st.session_state.inbox_threads = list_recent_threads(max_results=10)
            except Exception as exc:
                st.error(f"Could not load Gmail threads: {exc}")
                return

    threads = st.session_state.get("inbox_threads", [])
    if not threads:
        st.info("No recent inbox threads found.")
        return

    labels = [f"{t['subject']}  —  {t['from']}" for t in threads]
    selected_idx = st.selectbox("Select an email to reply to:", range(len(labels)), format_func=lambda i: labels[i])
    selected_thread = threads[selected_idx]

    with st.spinner("Reading conversation context..."):
        try:
            details = get_thread_details(selected_thread["id"])
        except Exception as exc:
            st.error(f"Failed to read thread details: {exc}")
            return

    with st.expander("📩 View Incoming Email", expanded=True):
        st.markdown(f"**From:** {details['from']}")
        st.markdown(f"**Subject:** {details['subject']}")
        st.markdown(f"**Date:** {details['date']}")
        st.markdown("---")
        st.text(details["body"] or "(No plain text content)")

    col1, col2 = st.columns([2, 1])
    with col2:
        tone = st.selectbox("Reply Tone", settings.AVAILABLE_TONES, index=0, key="reply_tone")

    instruction = st.text_area(
        "What do you want to reply? (Hindi / Hinglish / English)",
        placeholder="Example: Unko polite way mein bata do ki main kal shaam 5 baje tak report bhej dunga.",
        height=120,
    )

    if st.button("✨ Generate Reply", type="primary", use_container_width=True):
        if not instruction.strip():
            st.warning("Please enter your reply instructions first.")
        else:
            with st.spinner("Drafting contextual reply..."):
                try:
                    reply = generate_reply(
                        original_subject=details["subject"],
                        original_sender=details["from"],
                        original_body=details["body"],
                        user_instruction=instruction,
                        tone=tone,
                    )
                    st.session_state.reply_subject = reply["subject"]
                    st.session_state.reply_body = reply["body"]
                    st.session_state.reply_meta = details
                    save_email_record(
                        email_type="reply",
                        recipient=details.get("from", ""),
                        tone=tone,
                        raw_input=instruction,
                        subject=reply["subject"],
                        body=reply["body"],
                    )
                    st.success("Reply generated! Review and save it as a Gmail draft below.")
                except Exception as exc:
                    st.error(f"Could not generate reply: {exc}")

    if st.session_state.get("reply_body"):
        st.markdown("---")
        st.subheader("Generated Reply")

        rep_sub = st.text_input("Subject", value=st.session_state.reply_subject, key="edit_reply_sub")
        rep_body = st.text_area("Reply Body", value=st.session_state.reply_body, height=220, key="edit_reply_body")

        st.session_state.reply_subject = rep_sub
        st.session_state.reply_body = rep_body

        meta = st.session_state.get("reply_meta", details)
        if st.button("Save Reply to Gmail Drafts", type="primary", use_container_width=True):
            with st.spinner("Saving threaded reply draft to Gmail..."):
                try:
                    refs = f"{meta.get('references', '')} {meta.get('message_id', '')}".strip()
                    draft = create_gmail_draft(
                        subject=rep_sub,
                        body=rep_body,
                        to_email=meta.get("from"),
                        thread_id=meta.get("thread_id"),
                        in_reply_to=meta.get("message_id") or None,
                        references=refs or None,
                    )
                    st.success(f"Reply draft saved inside the same Gmail thread! (ID: {draft.get('id')})")
                except Exception as exc:
                    st.error(f"Failed to save reply draft: {exc}")
