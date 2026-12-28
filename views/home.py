import importlib
import os
import sys
import streamlit as st

_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

import utils.ui_components as _ui_components

_REQUIRED_UI_EXPORTS = (
    "render_landing_features",
    "render_landing_hero_header",
    "render_landing_workflow",
)
if not all(hasattr(_ui_components, name) for name in _REQUIRED_UI_EXPORTS):
    importlib.invalidate_caches()
    sys.modules.pop("utils.ui_components", None)
    _ui_components = importlib.import_module("utils.ui_components")
    if not all(hasattr(_ui_components, name) for name in _REQUIRED_UI_EXPORTS):
        sys.modules.pop("utils", None)
        _ui_components = importlib.import_module("utils.ui_components")

render_landing_features = _ui_components.render_landing_features
render_landing_hero_header = _ui_components.render_landing_hero_header
render_landing_workflow = _ui_components.render_landing_workflow

# --- Homepage Chrome (Full-Bleed Without Sidebar) & CTA Polish ---
st.markdown(
    """
<style>
    [data-testid="stSidebar"],
    [data-testid="collapsedControl"],
    [data-testid="stSidebarCollapsedControl"] {
        display: none !important;
    }
    .block-container {
        max-width: 1360px !important;
        padding-top: 1.5rem !important;
        padding-left: clamp(1.25rem, 3.5vw, 3rem) !important;
        padding-right: clamp(1.25rem, 3.5vw, 3rem) !important;
        padding-bottom: 3rem !important;
    }
    .st-key-hero_fold,
    .st-key-hero_fold > [data-testid="stVerticalBlock"] {
        min-height: calc(100dvh - 4rem);
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    .st-key-hero_fold {
        margin-bottom: 2rem;
    }
    @media screen and (max-width: 768px) {
        .st-key-hero_fold,
        .st-key-hero_fold > [data-testid="stVerticalBlock"] {
            min-height: calc(100dvh - 4rem);
        }
    }
    div.stButton > button[kind="primary"],
    div.stButton > button[data-testid="stBaseButton-primary"] {
        background: linear-gradient(135deg, #f97316 0%, #fb923c 55%, #ea580c 100%) !important;
        border: 1px solid rgba(250, 250, 249, 0.38) !important;
        color: #fafaf9 !important;
        font-weight: 700 !important;
        font-size: 16px !important;
        min-height: 52px !important;
        border-radius: 12px !important;
        box-shadow: 0 12px 28px -6px rgba(249, 115, 22, 0.68), inset 0 1px 0 rgba(250, 250, 249, 0.32) !important;
        transition: transform 0.18s ease, box-shadow 0.18s ease !important;
    }
    div.stButton > button[kind="primary"]:hover,
    div.stButton > button[data-testid="stBaseButton-primary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 16px 34px -6px rgba(249, 115, 22, 0.85), inset 0 1px 0 rgba(250, 250, 249, 0.45) !important;
    }
</style>
""",
    unsafe_allow_html=True,
)

# --- Hero Section (First Viewport) ---
with st.container(key="hero_fold"):
    render_landing_hero_header()

    _, hero_cta_col, _ = st.columns([1.5, 2, 1.5])
    with hero_cta_col:
        if st.button(
            "Enter Workspace",
            type="primary",
            key="enter_workspace_hero",
            use_container_width=True,
        ):
            st.switch_page("views/workspace.py")

    st.markdown(
        "<div style='text-align: center; margin-top: 12px;'>"
        "<span style='display: inline-block; padding: 5px 14px; border-radius: 9999px; "
        "background: rgba(250, 250, 249, 0.06); border: 1px solid rgba(249, 115, 22, 0.45); "
        "color: #fafaf9; font-size: 13px; letter-spacing: 0.3px;'>"
        "Scroll down to explore capabilities <span style='color: #fb923c; font-weight: 700;'>↓</span>"
        "</span></div>",
        unsafe_allow_html=True,
    )

# --- Key Capabilities (Below the Fold) ---
st.markdown("### Key Capabilities")
render_landing_features()

# --- How It Works ---
st.markdown("### How It Works")
render_landing_workflow()

# --- Bottom Call to Action ---
st.markdown(
    """
<div style="
    background: linear-gradient(135deg, rgba(30, 27, 75, 0.76), rgba(15, 23, 42, 0.9));
    border: 1px solid rgba(250, 250, 249, 0.18);
    border-top: 3px solid #f97316;
    border-radius: 16px;
    padding: 20px 24px;
    text-align: center;
    margin-bottom: 14px;
">
    <div style="font-size: 20px; font-weight: 700; color: #fafaf9; margin-bottom: 4px;">
        Ready to practice?
    </div>
    <div style="font-size: 14px; color: #cbd5e1;">
        Upload your resume, generate custom questions, and get instant multi-metric feedback.
    </div>
</div>
""",
    unsafe_allow_html=True,
)

_, bottom_cta_col, _ = st.columns([1.5, 2, 1.5])
with bottom_cta_col:
    if st.button(
        "Start Mock Interview →",
        type="primary",
        key="enter_workspace_bottom",
        use_container_width=True,
    ):
        st.switch_page("views/workspace.py")

# --- Footer ---
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: grey;'>Built by <b>Arpit Website & App Studio</b></div>",
    unsafe_allow_html=True,
)
