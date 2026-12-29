import streamlit as st
from config.settings import settings
from services.ai_service import generate_email
from services.stt_service import transcribe_audio
from services.gmail_service import is_gmail_connected, create_gmail_draft
from services.db_service import save_email_record


def render_compose_page() -> None:
    st.title("Compose Email")
    st.caption("Convert Hindi/Hinglish text or voice notes into polished English emails.")

    # Initialize session state
    if "generated_subject" not in st.session_state:
        st.session_state.generated_subject = ""
    if "generated_body" not in st.session_state:
        st.session_state.generated_body = ""
    if "raw_input_text" not in st.session_state:
        st.session_state.raw_input_text = ""

    col1, col2 = st.columns([2, 1])
    with col1:
        recipient = st.text_input(
            "Recipient Email (Optional)",
            placeholder="manager@company.com",
        )
    with col2:
        tone = st.selectbox("Writing Tone", settings.AVAILABLE_TONES, index=0)

    # Voice-to-Text Section
    with st.expander("🎙️ Record Voice Note (Hindi / Hinglish / English)", expanded=False):
        audio_value = st.audio_input("Speak your message and click Stop when done")
        if audio_value is not None:
            if st.button("Transcribe Voice to Text", use_container_width=True):
                with st.spinner("Transcribing audio with Whisper..."):
                    try:
                        text = transcribe_audio(
                            audio_bytes=audio_value.getvalue(),
                            filename=audio_value.name or "voice.wav",
                        )
                        st.session_state.raw_input_text = text
                        st.success("Voice transcribed! You can review or edit it below.")
                    except Exception as exc:
                        st.error(f"Transcription failed: {exc}")

    raw_text = st.text_area(
        "Your message (Hindi / Hinglish / English)",
        value=st.session_state.raw_input_text,
        placeholder="Example: Kal mujhe urgent kaam hai, isliye leave chahiye 1 din ki. Main parso office join kar lunga.",
        height=140,
    )
    st.session_state.raw_input_text = raw_text

    generate_clicked = st.button(
        "✨ Generate Email",
        type="primary",
        use_container_width=True,
    )

    if generate_clicked:
        if not raw_text.strip():
            st.warning("Please type or record a message first.")
        else:
            with st.spinner("Converting to professional English..."):
                try:
                    result = generate_email(
                        raw_text=raw_text,
                        tone=tone,
                        recipient=recipient,
                    )
                    st.session_state.generated_subject = result["subject"]
                    st.session_state.generated_body = result["body"]
                    save_email_record(
                        email_type="compose",
                        recipient=recipient,
                        tone=tone,
                        raw_input=raw_text,
                        subject=result["subject"],
                        body=result["body"],
                    )
                    st.success("Email generated! You can edit and copy it below.")
                except Exception as exc:
                    st.error(f"Could not generate email: {exc}")

    # Output section (editable & copy-friendly)
    if st.session_state.generated_subject or st.session_state.generated_body:
        st.markdown("---")
        st.subheader("Generated Email")

        subject_val = st.text_input(
            "Subject",
            value=st.session_state.generated_subject,
            key="edit_subject",
        )
        body_val = st.text_area(
            "Email Body",
            value=st.session_state.generated_body,
            height=240,
            key="edit_body",
        )

        st.session_state.generated_subject = subject_val
        st.session_state.generated_body = body_val

        with st.expander("Copy-Ready View"):
            full_email = f"Subject: {subject_val}\n\n{body_val}"
            st.code(full_email, language=None)

        st.write("")
        if is_gmail_connected():
            if st.button("Save to Gmail Drafts", type="primary", use_container_width=True):
                with st.spinner("Saving draft to your Gmail..."):
                    try:
                        draft = create_gmail_draft(
                            subject=subject_val,
                            body=body_val,
                            to_email=recipient,
                        )
                        st.success(f"Draft saved! Open Gmail → Drafts to review and send. (ID: {draft.get('id')})")
                    except Exception as exc:
                        st.error(f"Failed to save draft: {exc}")
        else:
            st.caption("Connect your Gmail in the **Settings** tab to save this directly as a Gmail Draft.")
