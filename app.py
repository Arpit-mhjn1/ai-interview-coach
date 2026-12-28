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
    """Inject the unified Paper White + Tangerine borderless global and mobile CSS."""
    st.markdown(
        """
<style>
    /* Global App Background (#0f172a Deep Slate) & Paper White Typography */
    .stApp {
        background-color: #0f172a !important;
        color: #fafaf9 !important;
    }
    h1, h2, h3, h4, h5, h6, p, label, span {
        color: #fafaf9;
    }
    /* Shared Primary & Secondary Buttons */
    div.stButton > button[kind="primary"],
    div.stButton > button[data-testid="stBaseButton-primary"] {
        background: linear-gradient(135deg, #f97316 0%, #fb923c 55%, #ea580c 100%) !important;
        border: none !important;
        color: #fafaf9 !important;
        font-weight: 700 !important;
        font-size: 16px !important;
        min-height: 50px !important;
        border-radius: 12px !important;
        box-shadow: 0 12px 28px -6px rgba(249, 115, 22, 0.65) !important;
        transition: transform 0.18s ease, box-shadow 0.18s ease !important;
    }
    div.stButton > button[kind="primary"]:hover,
    div.stButton > button[data-testid="stBaseButton-primary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 16px 34px -6px rgba(249, 115, 22, 0.85) !important;
    }
    div.stButton > button:not([kind="primary"]):not([data-testid="stBaseButton-primary"]) {
        background: rgba(250, 250, 249, 0.08) !important;
        border: none !important;
        color: #fafaf9 !important;
        font-weight: 600 !important;
        border-radius: 10px !important;
        transition: background 0.18s ease, transform 0.18s ease !important;
    }
    div.stButton > button:not([kind="primary"]):not([data-testid="stBaseButton-primary"]):hover {
        background: rgba(249, 115, 22, 0.24) !important;
        transform: translateY(-1px);
    }
    /* Borderless Tab Bar with Tangerine Active Tab */
    div[data-baseweb="tab-list"] {
        background-color: rgba(15, 23, 42, 0.85) !important;
        border-radius: 12px;
        padding: 6px;
        border: none !important;
        box-shadow: 0 10px 24px -10px rgba(2, 6, 23, 0.75);
    }
    div[data-baseweb="tab"] {
        color: #cbd5e1 !important;
        font-weight: 600 !important;
    }
    div[aria-selected="true"] {
        background: linear-gradient(135deg, #f97316 0%, #fb923c 55%, #ea580c 100%) !important;
        color: #fafaf9 !important;
        border-radius: 8px !important;
        box-shadow: 0 6px 16px -4px rgba(249, 115, 22, 0.55) !important;
    }
    /* Borderless Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #0b1120 !important;
        border-right: none !important;
        box-shadow: 6px 0 24px -10px rgba(2, 6, 23, 0.85);
    }
    /* Borderless Workspace Cards, Inputs, Alerts, Expanders, & Metrics */
    [data-testid="stExpander"],
    [data-testid="stFileUploaderDropzone"],
    [data-testid="stAlert"],
    [data-testid="stMetric"] {
        border: none !important;
        border-radius: 14px !important;
        background-color: rgba(30, 27, 75, 0.55) !important;
        box-shadow: 0 10px 24px -12px rgba(2, 6, 23, 0.75);
    }
    [data-testid="stMetric"] {
        padding: 14px 16px !important;
    }
    [data-testid="stMetricLabel"] {
        color: #fafaf9 !important;
    }
    [data-testid="stMetricValue"] {
        color: #fb923c !important;
        font-weight: 800 !important;
    }
    div[data-baseweb="input"] > div,
    div[data-baseweb="textarea"] > div,
    div[data-baseweb="select"] > div {
        border: none !important;
        border-radius: 10px !important;
        background-color: rgba(30, 41, 59, 0.72) !important;
        color: #fafaf9 !important;
    }
    [data-testid="stProgress"] > div > div > div {
        background: linear-gradient(90deg, #f97316, #fb923c) !important;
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
    default=True,
)
workspace_page = st.Page(
    "views/workspace.py",
    title="Workspace | AI Interview Coach",
    url_path="workspace",
)

pg = st.navigation([home_page, workspace_page], position="hidden")
pg.run()
