import streamlit as st
from config.settings import settings
from ui.styles import inject_custom_css
from ui.sidebar import render_sidebar
from ui.page_compose import render_compose_page
from ui.page_reply import render_reply_page
from ui.page_history import render_history_page
from ui.page_settings import render_settings_page

# Must be the very first Streamlit command
st.set_page_config(
    page_title=settings.APP_NAME,
    page_icon="✉️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Apply dark SaaS styling
inject_custom_css()

# Render sidebar & route to selected page
selected_page = render_sidebar()

if selected_page == "Compose Email":
    render_compose_page()
elif selected_page == "Reply Assistant":
    render_reply_page()
elif selected_page == "Email History":
    render_history_page()
elif selected_page == "Settings":
    render_settings_page()
