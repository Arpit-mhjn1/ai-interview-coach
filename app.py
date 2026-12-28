import os
import sys
import streamlit as st

_APP_DIR = os.path.dirname(os.path.abspath(__file__))
if _APP_DIR not in sys.path:
    sys.path.insert(0, _APP_DIR)

from config import APP_TITLE, PAGE_ICON

# --- Page Config (must execute once at entrypoint before st.navigation) ---
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=PAGE_ICON,
    layout="wide",
    initial_sidebar_state="auto",
)


def apply_shared_theme() -> None:
    """Inject the unified Dark Cyber global and mobile-responsive CSS."""
    st.markdown(
        """
<style>
    /* Global App Background matching Hero Banner (#0f172a Deep Slate / Indigo) */
    .stApp {
        background-color: #0f172a !important;
        color: #f8fafc !important;
    }
    /* Ensure clean typography contrast */
    h1, h2, h3, h4, h5, h6, p, label, span {
        color: #f8fafc;
    }
    /* Aesthetic Tab Bar matching Hero Banner */
    div[data-baseweb="tab-list"] {
        background-color: rgba(30, 27, 75, 0.45) !important;
        border-radius: 12px;
        padding: 6px;
        border: 1px solid rgba(139, 92, 246, 0.2);
    }
    div[data-baseweb="tab"] {
        color: #c7d2fe !important;
        font-weight: 600 !important;
    }
    div[aria-selected="true"] {
        background: linear-gradient(135deg, rgba(139, 92, 246, 0.35), rgba(99, 102, 241, 0.35)) !important;
        color: #ffffff !important;
        border-radius: 8px !important;
    }
    /* Sidebar matching deep indigo aesthetic */
    section[data-testid="stSidebar"] {
        background-color: #111827 !important;
        border-right: 1px solid rgba(139, 92, 246, 0.2);
    }

    /* Mobile & Tablet Layout Optimization */
    @media screen and (max-width: 768px) {
        .block-container {
            padding-top: 1.5rem !important;
            padding-left: 0.8rem !important;
            padding-right: 0.8rem !important;
            padding-bottom: 3rem !important;
        }
        /* Make primary buttons full-width and touch-friendly on mobile */
        div.stButton > button {
            width: 100% !important;
            min-height: 46px !important;
            font-size: 16px !important;
            border-radius: 10px !important;
        }
        /* Ensure font size >= 16px on inputs so iOS Safari does not auto-zoom */
        input, textarea, select {
            font-size: 16px !important;
        }
        /* Enable smooth horizontal scrolling for Streamlit tabs on mobile */
        div[data-baseweb="tab-list"] {
            gap: 4px;
            overflow-x: auto !important;
            -webkit-overflow-scrolling: touch !important;
            flex-wrap: nowrap !important;
        }
        div[data-baseweb="tab"] {
            padding: 8px 12px !important;
            font-size: 14px !important;
            white-space: nowrap !important;
        }
    }
</style>
""",
        unsafe_allow_html=True,
    )


def init_session_state() -> None:
    """Initialize shared session state keys so / and /workspace share state safely."""
    defaults = {
        "resume_text": "",
        "questions": [],
        "answers": {},
        "evaluations": {},
        "current_question_idx": 0,
        "coach_guidance": {},
        "coach_chat_history": [],
        "target_role": "Software Engineer",
    }
    for key, default_val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default_val


apply_shared_theme()
init_session_state()

home_page = st.Page(
    "views/home.py",
    title="AI Interview Coach",
    icon="🎯",
    default=True,
)
workspace_page = st.Page(
    "views/workspace.py",
    title="Workspace | AI Interview Coach",
    icon="👔",
    url_path="workspace",
)

pg = st.navigation([home_page, workspace_page], position="hidden")
pg.run()
