import streamlit as st
from services.db_service import fetch_email_history, delete_email_record


def render_history_page() -> None:
    st.title("Email History")
    st.caption("Search, copy, or manage your previously generated emails and replies.")

    search = st.text_input("🔍 Search history", placeholder="Search by subject, recipient, or keyword...")

    records = fetch_email_history(search_query=search)

    if not records:
        st.info("No saved emails yet. Generate an email or reply to see it appear here.")
        return

    st.caption(f"Showing {len(records)} saved item(s)")

    for rec in records:
        badge = "📨 Compose" if rec["email_type"] == "compose" else "↩️ Reply"
        title = f"{badge} | {rec['subject']} — {rec['created_at']}"
        with st.expander(title, expanded=False):
            meta_cols = st.columns(3)
            meta_cols[0].markdown(f"**To:** {rec['recipient'] or '—'}")
            meta_cols[1].markdown(f"**Tone:** {rec['tone']}")
            meta_cols[2].markdown(f"**Gmail Draft:** {'✅ Saved' if rec['gmail_draft_id'] else 'Local Only'}")

            if rec["raw_input"]:
                st.caption(f"Original Input: {rec['raw_input']}")

            st.code(f"Subject: {rec['subject']}\n\n{rec['body']}", language=None)

            if st.button("🗑️ Delete", key=f"del_{rec['id']}"):
                delete_email_record(rec["id"])
                st.rerun()
