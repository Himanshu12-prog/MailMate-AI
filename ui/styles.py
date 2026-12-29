import streamlit as st


def inject_custom_css() -> None:
    """Injects custom CSS for a modern dark SaaS look (black + electric blue/purple)."""
    st.markdown(
        """
        <style>
        /* Import modern Inter font */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        /* Main app background */
        .stApp {
            background: radial-gradient(circle at top right, rgba(139, 92, 246, 0.10), transparent 40%),
                        radial-gradient(circle at bottom left, rgba(59, 130, 246, 0.08), transparent 40%),
                        #000000;
            color: #F3F4F6;
        }

        /* Hide default Streamlit header clutter & footer */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {background: transparent !important;}

        /* Sidebar styling */
        section[data-testid="stSidebar"] {
            background-color: #07070D;
            border-right: 1px solid rgba(59, 130, 246, 0.18);
        }

        /* SaaS Hero / Brand Title */
        .mm-brand {
            font-size: 1.65rem;
            font-weight: 700;
            background: linear-gradient(90deg, #3B82F6 0%, #8B5CF6 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            letter-spacing: -0.02em;
            margin-bottom: 0.2rem;
        }

        .mm-subtitle {
            font-size: 0.85rem;
            color: #9CA3AF;
            margin-bottom: 1.2rem;
        }

        /* SaaS Card Container */
        .mm-card {
            background: rgba(15, 15, 25, 0.85);
            border: 1px solid rgba(59, 130, 246, 0.22);
            border-radius: 14px;
            padding: 1.25rem 1.4rem;
            margin-bottom: 1rem;
            box-shadow: 0 4px 24px rgba(0, 0, 0, 0.45);
        }

        .mm-card h3 {
            margin: 0 0 0.4rem 0;
            font-size: 1.05rem;
            color: #F9FAFB;
        }

        .mm-card p {
            margin: 0;
            font-size: 0.88rem;
            color: #9CA3AF;
            line-height: 1.5;
        }

        /* Status Badges */
        .mm-badge-ok {
            display: inline-block;
            padding: 0.25rem 0.65rem;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 600;
            background: rgba(16, 185, 129, 0.14);
            color: #34D399;
            border: 1px solid rgba(16, 185, 129, 0.35);
        }

        .mm-badge-warn {
            display: inline-block;
            padding: 0.25rem 0.65rem;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 600;
            background: rgba(245, 158, 11, 0.14);
            color: #FBBF24;
            border: 1px solid rgba(245, 158, 11, 0.35);
        }

        /* Primary Gradient Buttons */
        div.stButton > button[kind="primary"] {
            background: linear-gradient(90deg, #3B82F6 0%, #8B5CF6 100%);
            color: #FFFFFF;
            border: none;
            border-radius: 10px;
            font-weight: 600;
            padding: 0.55rem 1.2rem;
            transition: opacity 0.2s ease, transform 0.15s ease;
        }

        div.stButton > button[kind="primary"]:hover {
            opacity: 0.92;
            transform: translateY(-1px);
        }

        /* Inputs & Textareas */
        textarea, input {
            background-color: #0D0D17 !important;
            border: 1px solid rgba(139, 92, 246, 0.28) !important;
            border-radius: 10px !important;
            color: #F9FAFB !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
