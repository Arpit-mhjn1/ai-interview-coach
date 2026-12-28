# AI Interview Coach — Homepage Landing Page Design

**Date:** 2026-12-28  
**Size:** Small change (new homepage view + `st.navigation` routing around the existing 5-tab workspace; no new dependencies or backend/LLM changes)

## 1. Intent & Why

Currently, `app.py` opens directly into the 5-tab Streamlit interview workspace (`1. Setup`, `2. Interview`, `3. 🤖 Coach`, `4. Feedback`, `5. Report`). The goal is to give visitors a dedicated **homepage (`/`)** introducing **AI Interview Coach & Career Mentor** with a prominent button that sends them straight into the **workspace (`/workspace`)**, while keeping the project 100% Python and Streamlit.

## 2. Goals, Non-Goals & Anti-Goals

- **Goals:**
  - Keep `streamlit run app.py` as the sole entrypoint so local dev, `.devcontainer`, and Streamlit Community Cloud (`ainterviewpreperation.streamlit.app`) work unchanged.
  - Serve a full-width Dark Cyber homepage at `/` (`default=True`) matching the existing `#0f172a` slate background, `#8b5cf6` / `#6366f1` indigo-violet accents, and glassmorphic styling.
  - Provide a clear primary CTA button (`Launch Workspace` / `Start Mock Interview`) that transitions the user to `/workspace` via `st.switch_page`, plus a `"← Back to Home"` button in the workspace sidebar.
  - Keep all existing workspace features, prompts, Groq Llama 3.3 integration, and `st.session_state` behavior intact.
- **Non-Goals:**
  - Rewriting the UI in React/Next.js or adding a separate FastAPI/Flask server.
  - Changing LLM models, prompt templates, resume parsing, or speech-to-text behavior.
- **Anti-Goals:**
  - Showing an empty or distracting sidebar on the homepage.
  - Wrapping the entire landing page in a fixed-height `components.html` iframe that clips on mobile or loses session state on click.

## 3. Constraints

- `st.set_page_config(...)` must execute once at the top of `app.py` before `pg.run()`, and `st.session_state` initialization stays shared across pages.
- Must remain responsive on mobile (`<= 768px`) with touch-friendly full-width buttons and `>= 16px` interactive controls.
- Verified compatible with the project's installed Streamlit version (`1.58.0`).

## 4. Approaches Considered

1. **Streamlit Multipage Routing (`st.navigation` + `st.Page`) — *Selected***
   - `app.py` becomes a lightweight router calling `st.navigation([home_page, workspace_page], position="hidden")`, where `views/home.py` renders at `/` (`default=True`) and `views/workspace.py` renders at `/workspace`.
   - **Trade-offs:** Gives real URLs (`/`, `/workspace`), browser Back/Forward support, shared `st.session_state`, and clean code separation, while moving the 5-tab code out of `app.py` into `views/workspace.py`.
2. **Single-File Session-State Switcher inside `app.py`**
   - Gates rendering on `st.session_state.view` (`"home"` vs `"workspace"`).
   - **Trade-offs:** Keeps one file, but both views share `/` with no URL/Back-button separation and `app.py` grows monolithic.
3. **Separate Python Server / Full-Iframe HTML — *Ruled Out***
   - Incompatible with Streamlit Cloud's single `streamlit run app.py` runtime or suffers from iframe clipping and WebSocket session resets.

## 5. Architecture & Homepage Layout

### File Structure (Proposed)
- `app.py` — Calls `st.set_page_config`, injects shared Dark Cyber base CSS, initializes `st.session_state`, defines `home_page` (`views/home.py`, `default=True`) and `workspace_page` (`views/workspace.py`, `url_path="workspace"`), and runs `pg.run()`.
- `views/home.py` — Renders the full-width homepage (hiding `[data-testid="stSidebar"]` and sidebar toggle on `/`) and handles CTA navigation via `st.switch_page("views/workspace.py")`.
- `views/workspace.py` — Contains the existing 5-tab workspace (`Setup`, `Interview`, `Coach`, `Feedback`, `Report`) and adds a `"← Back to Home"` sidebar button (`st.switch_page("views/home.py")`).
- `utils/ui_components.py` — Keeps existing workspace components (`render_js_hero_header`, `render_js_interview_timer`, `render_js_radar_chart`) and adds homepage hero/landing helpers matching the particle-canvas aesthetic.

### Visual Layout Sketch (`/`)

```text
+----------------------------------------------------------------------+
|  [ ● META LLAMA 3.3 70B POWERED ]                                    |
|                                                                      |
|  AI Interview Coach & Career Mentor                                  |
|  Practice tailored technical & behavioral interviews with            |
|  anti-repetition questions, STAR guidance, Coach Alex, & analytics.  |
|                                                                      |
|  [  🚀 Enter Workspace  ]          (50ms Groq) (STAR Coach) (5-Step) |
+----------------------------------------------------------------------+

  KEY CAPABILITIES (2x2 Glassmorphic Cards)
  +-------------------------------+  +-------------------------------+
  | 📄 Resume-Tailored Questions  |  | 💡 Personalized STAR Coach    |
  | PDF/DOCX parsing + session    |  | On-demand STAR outlines tied  |
  | themes prevent clichés.       |  | to your best resume project.  |
  +-------------------------------+  +-------------------------------+
  +-------------------------------+  +-------------------------------+
  | 🤖 Mentor Chat (Coach Alex)   |  | 🎙️ Voice & 5-Metric Report    |
  | Context-aware advice for      |  | Typed or spoken answers scored|
  | tough questions & negotiation.|  | across 5 dimensions + chart.  |
  +-------------------------------+  +-------------------------------+

  HOW IT WORKS
  [ 1. Setup ] -> [ 2. Interview ] -> [ 3. Coach ] -> [ 4. Feedback ] -> [ 5. Report ]

  Ready to practice?   [  Start Mock Interview ->  ]
------------------------------------------------------------------------
                 Built by Arpit Website & App Studio
```

## 6. Left to the Implementation Plan

- Exact CSS selectors for full-bleed homepage layout (hiding sidebar/collapsed control cleanly only on `/`) and prominent gradient styling for the native Streamlit CTA buttons.
- Modular helper design in `utils/ui_components.py` so the particle canvas hero isn't duplicated.
- End-to-end verification (running `streamlit run app.py` and verifying `/`, clicking the CTA to `/workspace`, checking all 5 tabs render, and returning to `/` via Back to Home).
