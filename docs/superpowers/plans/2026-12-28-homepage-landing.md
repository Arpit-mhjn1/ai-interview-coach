# Homepage Landing Page Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a full-width Python/Streamlit homepage at `/` with a prominent CTA button that sends users to the existing 5-tab interview workspace at `/workspace`.

**Architecture:** Convert `app.py` into a `st.navigation(..., position="hidden")` router that configures the page once, applies shared Dark Cyber CSS, initializes all `st.session_state` keys, and routes between `views/home.py` (`/`, default) and `views/workspace.py` (`/workspace`). Extract a shared particle-canvas hero builder in `utils/ui_components.py` and add glassmorphic landing feature/workflow renderers while keeping all prompt, LLM, parser, and evaluation modules unchanged.

**Tech Stack:** Python 3, Streamlit (`1.58.0`), HTML5/CSS3/Canvas JS inside `streamlit.components.v1` and `st.markdown`, `unittest` + `streamlit.testing.v1.AppTest`.

**Spec:** [2026-12-28-homepage-landing-design.md](file:///C:/Users/mahaj/.gemini/antigravity/scratch/ai-interview-coach/docs/superpowers/specs/2026-12-28-homepage-landing-design.md)

## Global Constraints

- Keep `streamlit run app.py` as the sole entrypoint so local dev, `.devcontainer`, and Streamlit Community Cloud work unchanged.
- Do not add new dependencies to `requirements.txt` or modify LLM providers, prompts, resume parsing, or speech-to-text logic.
- Match the existing Dark Cyber theme (`#0f172a` background, `#8b5cf6` / `#6366f1` accents, `#f8fafc` text) and mobile responsiveness (`<= 768px`, `>= 16px` interactive controls).
- Do not render a sidebar or sidebar toggle on `/`, and do not wrap the entire landing page in a single fixed-height `components.html` iframe.
- Call `st.set_page_config(...)` once at the top of `app.py` before `st.navigation(...).run()`, and keep shared `st.session_state` initialization in `app.py`.

## Review Focus

- **Direct deep-link to `/workspace` on a fresh session:** Opening `/workspace` directly without visiting `/` first must initialize all 8 `st.session_state` keys (`resume_text`, `questions`, `answers`, `evaluations`, `current_question_idx`, `coach_guidance`, `coach_chat_history`, `target_role`) so `views/workspace.py` renders without errors. -> Pinned in Task 2 (`test_direct_workspace_initializes_session_state`).
- **Session state persistence across Workspace → Home → Workspace:** Navigating back to `/` and re-entering `/workspace` must preserve `resume_text`, `target_role`, and `coach_chat_history`. -> Pinned in Task 2 (`test_session_state_persists_across_round_trip`).
- **Single `st.set_page_config` call in multipage routing:** Calling `st.set_page_config` in `views/home.py` or `views/workspace.py` raises `StreamlitAPIException` under `st.navigation`. -> Pinned in Task 2 (`assert not at.exception` across all navigation tests + source check).
- **Distinct keys and working navigation on both homepage CTAs:** Both `enter_workspace_hero` and `enter_workspace_bottom` buttons must render without `StreamlitDuplicateElementKey` and both must switch to `views/workspace.py`. -> Pinned in Task 2 (`test_homepage_hero_cta_navigates_to_workspace` and `test_homepage_bottom_cta_navigates_to_workspace`).
- **Clean homepage chrome without sidebar widgets:** `/` must have `len(at.sidebar) == 0` and CSS hiding `[data-testid="stSidebar"]` / collapsed toggle, while `/workspace` renders the sidebar info block and `"← Back to Home"` button. -> Pinned in Task 2 (`test_homepage_renders_without_sidebar_and_errors` and `test_workspace_back_to_home_returns_to_landing`).

---

### Task 1: Shared Particle Hero Builder & Landing UI Components

**Files:**
- Modify: `utils/ui_components.py:1-238`
- Create: `tests/__init__.py`
- Create: `tests/test_ui_components.py`

**Interfaces:**
- Consumes: Existing `utils/ui_components.py` (`render_js_interview_timer`, `render_js_radar_chart` left unchanged)
- Produces:
  - `_build_particle_hero_html(badge_text: str, title: str, subtitle: str, stats: list[tuple[str, str]]) -> str`
  - `render_js_hero_header() -> None`
  - `render_landing_hero_header() -> None`
  - `render_landing_features() -> None`
  - `render_landing_workflow() -> None`

- [ ] **Step 1: Create `tests/__init__.py` and write failing unit tests in `tests/test_ui_components.py`**

```python
import unittest
from unittest.mock import patch
from utils import ui_components


class TestUiComponents(unittest.TestCase):
    def test_build_particle_hero_html_renders_badge_title_stats_and_escapes(self):
        html_out = ui_components._build_particle_hero_html(
            badge_text="META LLAMA 3.3 70B POWERED",
            title="AI Interview Coach & Career Mentor",
            subtitle="Tailored <script>alert(1)</script> prep",
            stats=[("50ms", "Groq Latency"), ("5-Step", "Guided Flow")],
        )
        self.assertIn("META LLAMA 3.3 70B POWERED", html_out)
        self.assertIn("AI Interview Coach &amp; Career Mentor", html_out)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html_out)
        self.assertNotIn("<script>alert(1)</script>", html_out)
        self.assertIn("50ms", html_out)
        self.assertIn("Groq Latency", html_out)
        self.assertIn('id="particle-canvas"', html_out)

    def test_render_js_hero_header_calls_components_html_with_height_240(self):
        with patch("utils.ui_components.components.html") as mock_html:
            ui_components.render_js_hero_header()
        mock_html.assert_called_once()
        rendered_html, kwargs = mock_html.call_args.args[0], mock_html.call_args.kwargs
        self.assertEqual(kwargs.get("height"), 240)
        self.assertIn("AI Interview Coach &amp; Career Mentor", rendered_html)

    def test_render_landing_hero_header_calls_components_html(self):
        with patch("utils.ui_components.components.html") as mock_html:
            ui_components.render_landing_hero_header()
        mock_html.assert_called_once()
        rendered_html, kwargs = mock_html.call_args.args[0], mock_html.call_args.kwargs
        self.assertGreaterEqual(kwargs.get("height", 0), 240)
        self.assertIn("META LLAMA 3.3 70B POWERED", rendered_html)

    def test_render_landing_features_outputs_four_capability_cards(self):
        with patch("utils.ui_components.st.markdown") as mock_md:
            ui_components.render_landing_features()
        mock_md.assert_called_once()
        markup = mock_md.call_args.args[0]
        self.assertTrue(mock_md.call_args.kwargs.get("unsafe_allow_html"))
        for expected in [
            "Resume-Tailored Questions",
            "Personalized STAR Coach",
            "Coach Alex",
            "Voice &amp; 5-Metric Report",
        ]:
            self.assertIn(expected, markup)

    def test_render_landing_workflow_outputs_five_steps(self):
        with patch("utils.ui_components.st.markdown") as mock_md:
            ui_components.render_landing_workflow()
        mock_md.assert_called_once()
        markup = mock_md.call_args.args[0]
        self.assertTrue(mock_md.call_args.kwargs.get("unsafe_allow_html"))
        for step in ["1. Setup", "2. Interview", "3. Coach", "4. Feedback", "5. Report"]:
            self.assertIn(step, markup)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run test to verify it fails**

Run (from `C:\Users\mahaj\.gemini\antigravity\scratch\ai-interview-coach`):
`.\venv\Scripts\python.exe -m unittest tests/test_ui_components.py -v`
Expected: FAIL with `AttributeError: module 'utils.ui_components' has no attribute '_build_particle_hero_html'`

- [ ] **Step 3: Refactor hero HTML into `_build_particle_hero_html` and add landing components in `utils/ui_components.py`**

Implement in `utils/ui_components.py`:
- Import `html` from stdlib.
- `_build_particle_hero_html(badge_text: str, title: str, subtitle: str, stats: list[tuple[str, str]]) -> str`: escapes `badge_text`, `title`, `subtitle`, and each `(num, label)` pair with `html.escape`, renders the `.hero-container` with `#particle-canvas`, `.badge`, `<h1>`, `<p>`, and `.stat-card` divs preserving the exact `#0f172a`/`#8b5cf6` gradient, mobile `@media (max-width: 768px)` rules, and canvas particle mesh JS.
- `render_js_hero_header() -> None`: delegates to `_build_particle_hero_html("META LLAMA 3.3 70B POWERED", "AI Interview Coach & Career Mentor", "Master technical & behavioral interviews with dynamic STAR guidance, anti-repetition intelligence, and instant multi-metric feedback.", [("50ms", "Groq Latency"), ("100%", "Tailored Prep"), ("STAR", "AI Mentor")])` and passes `height=240` to `components.html`.
- `render_landing_hero_header() -> None`: delegates to `_build_particle_hero_html` with landing headline `"AI Interview Coach & Career Mentor"`, concise homepage value-prop subtitle (`"Practice tailored technical & behavioral interviews with anti-repetition questions, STAR guidance, Coach Alex, & multi-metric analytics."`), and 3 stat cards `[("50ms", "Groq Latency"), ("STAR", "AI Mentor"), ("5-Step", "Guided Flow")]`, passed to `components.html(..., height=250)`.
- `render_landing_features() -> None`: builds a responsive CSS grid (2x2 on desktop, 1 column on `<= 768px`) of glassmorphic cards (`rgba(15, 23, 42, 0.7)` + `1px solid rgba(139, 92, 246, 0.3)` + `border-radius: 16px`) covering the 4 core capabilities (`Resume-Tailored Questions`, `Personalized STAR Coach`, `Mentor Chat ('Coach Alex')`, `Voice &amp; 5-Metric Report` — HTML-escaped via `html.escape`) and renders with `st.markdown(..., unsafe_allow_html=True)`.
- `render_landing_workflow() -> None`: builds a responsive 5-step horizontal strip (`1. Setup`, `2. Interview`, `3. Coach`, `4. Feedback`, `5. Report`) with arrow connectors on desktop and clean stacking/wrapping on mobile, rendered with `st.markdown(..., unsafe_allow_html=True)`.

- [ ] **Step 4: Run unit tests to verify they pass**

Run: `.\venv\Scripts\python.exe -m unittest tests/test_ui_components.py -v`
Expected: PASS (5 tests ok).

- [ ] **Step 5: Commit**

```powershell
git add tests/__init__.py tests/test_ui_components.py utils/ui_components.py
git commit -m "feat: add landing hero and capability card ui components"
```

---

### Task 2: Homepage View, Workspace Extraction, and `st.navigation` Router

**Files:**
- Create: `views/home.py`
- Create: `views/workspace.py`
- Modify: `app.py:1-393`
- Create: `tests/test_navigation.py`

**Interfaces:**
- Consumes from `utils/ui_components.py`:
  - `render_landing_hero_header() -> None`
  - `render_landing_features() -> None`
  - `render_landing_workflow() -> None`
  - `render_js_hero_header() -> None`
  - `render_js_interview_timer() -> None`
  - `render_js_radar_chart(evaluations: dict) -> None`
- Produces:
  - `app.py` entrypoint defining `init_session_state() -> None`, `apply_shared_theme() -> None`, `st.Page("views/home.py", title="AI Interview Coach", icon="🎯", default=True)`, `st.Page("views/workspace.py", title="Workspace | AI Interview Coach", icon="👔", url_path="workspace")`, and running `st.navigation([home_page, workspace_page], position="hidden").run()`
  - `views/home.py` homepage with `"🚀 Enter Workspace"` (`key="enter_workspace_hero"`) and `"Start Mock Interview →"` (`key="enter_workspace_bottom"`) buttons calling `st.switch_page("views/workspace.py")`
  - `views/workspace.py` 5-tab workspace + sidebar `"← Back to Home"` button (`key="back_to_home_btn"`) calling `st.switch_page("views/home.py")`

- [ ] **Step 1: Write failing navigation & state-persistence tests in `tests/test_navigation.py`**

```python
import pathlib
import unittest
from streamlit.testing.v1 import AppTest

APP_PATH = str(pathlib.Path(__file__).resolve().parents[1] / "app.py")


class TestNavigationAndLanding(unittest.TestCase):
    def test_homepage_renders_without_sidebar_and_errors(self):
        at = AppTest.from_file(APP_PATH).run(timeout=10)
        self.assertEqual(len(at.exception), 0, [e.value for e in at.exception])
        self.assertEqual(len(at.sidebar), 0)
        self.assertEqual(len(at.tabs), 0)
        labels = [b.label for b in at.button]
        self.assertIn("🚀 Enter Workspace", labels)
        self.assertIn("Start Mock Interview →", labels)

    def test_homepage_hero_cta_navigates_to_workspace(self):
        at = AppTest.from_file(APP_PATH).run(timeout=10)
        at.button(key="enter_workspace_hero").click().run(timeout=10)
        self.assertEqual(len(at.exception), 0, [e.value for e in at.exception])
        self.assertGreaterEqual(len(at.tabs), 5)
        self.assertEqual(
            [t.label for t in at.tabs],
            ["1. Setup", "2. Interview", "3. 🤖 Coach", "4. Feedback", "5. Report"],
        )
        self.assertIn("← Back to Home", [b.label for b in at.sidebar.button])

    def test_homepage_bottom_cta_navigates_to_workspace(self):
        at = AppTest.from_file(APP_PATH).run(timeout=10)
        at.button(key="enter_workspace_bottom").click().run(timeout=10)
        self.assertEqual(len(at.exception), 0, [e.value for e in at.exception])
        self.assertEqual(len(at.tabs), 5)

    def test_workspace_back_to_home_returns_to_landing(self):
        at = AppTest.from_file(APP_PATH).run(timeout=10)
        at.button(key="enter_workspace_hero").click().run(timeout=10)
        at.sidebar.button(key="back_to_home_btn").click().run(timeout=10)
        self.assertEqual(len(at.exception), 0, [e.value for e in at.exception])
        self.assertEqual(len(at.tabs), 0)
        self.assertIn("🚀 Enter Workspace", [b.label for b in at.button])

    def test_direct_workspace_initializes_session_state(self):
        at = AppTest.from_file(APP_PATH).switch_page("views/workspace.py").run(timeout=10)
        self.assertEqual(len(at.exception), 0, [e.value for e in at.exception])
        self.assertEqual(len(at.tabs), 5)
        for key in [
            "resume_text",
            "questions",
            "answers",
            "evaluations",
            "current_question_idx",
            "coach_guidance",
            "coach_chat_history",
            "target_role",
        ]:
            self.assertIn(key, at.session_state)

    def test_session_state_persists_across_round_trip(self):
        at = AppTest.from_file(APP_PATH).switch_page("views/workspace.py").run(timeout=10)
        at.session_state["resume_text"] = "Built distributed Python APIs"
        at.session_state["coach_chat_history"] = [{"role": "user", "content": "Help me prep"}]
        at.sidebar.button(key="back_to_home_btn").click().run(timeout=10)
        at.button(key="enter_workspace_hero").click().run(timeout=10)
        self.assertEqual(at.session_state["resume_text"], "Built distributed Python APIs")
        self.assertEqual(
            at.session_state["coach_chat_history"],
            [{"role": "user", "content": "Help me prep"}],
        )

    def test_set_page_config_only_called_in_entrypoint(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        self.assertNotIn("set_page_config", (root / "views" / "home.py").read_text(encoding="utf-8"))
        self.assertNotIn("set_page_config", (root / "views" / "workspace.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.\venv\Scripts\python.exe -m unittest tests/test_navigation.py -v`
Expected: FAIL (homepage buttons not present / `views/workspace.py` missing).

- [ ] **Step 3: Create `views/workspace.py` from the existing 5-tab workspace in `app.py`**

Create `views/workspace.py` containing:
- Existing imports (`streamlit as st`, `config`, `utils.*`) without calling `st.set_page_config`.
- Existing sidebar (`st.title("⚙️ Configuration")`, `"### Info"`, `st.info("Using Groq Llama 3 for ultra-fast, free generation.")`) plus `st.divider()` and `if st.button("← Back to Home", key="back_to_home_btn", use_container_width=True): st.switch_page("views/home.py")`.
- Exact existing `render_js_hero_header()`, 5 tabs (`"1. Setup"`, `"2. Interview"`, `"3. 🤖 Coach"`, `"4. Feedback"`, `"5. Report"`), all widgets/callbacks/session state keys, and the footer (`Built by Arpit Website & App Studio`).

- [ ] **Step 4: Create `views/home.py` homepage**

Create `views/home.py` containing:
- Page-local CSS hiding `[data-testid="stSidebar"]`, `[data-testid="collapsedControl"]`, and `[data-testid="stSidebarCollapsedControl"]`, widening `.block-container` max-width nicely (`1120px`), and polishing `.stButton > button[kind="primary"]` with the indigo-violet gradient (`linear-gradient(135deg, #6366f1, #8b5cf6)`) and glow.
- `render_landing_hero_header()` followed immediately by the primary CTA button (`if st.button("🚀 Enter Workspace", type="primary", key="enter_workspace_hero", use_container_width=True): st.switch_page("views/workspace.py")`) placed in a clean centered/prominent layout row.
- Section header (`"Key Capabilities"`) + `render_landing_features()`.
- Section header (`"How It Works"`) + `render_landing_workflow()`.
- Bottom CTA card/row with `"Ready to practice?"` caption and `if st.button("Start Mock Interview →", type="primary", key="enter_workspace_bottom", use_container_width=True): st.switch_page("views/workspace.py")`.
- Existing footer (`Built by Arpit Website & App Studio`).

- [ ] **Step 5: Update `app.py` to act as the `st.navigation` router**

Update `app.py` to:
- Call `st.set_page_config(page_title=APP_TITLE, page_icon=PAGE_ICON, layout="wide", initial_sidebar_state="auto")` once at the top.
- Define and call `apply_shared_theme()` with the shared global Dark Cyber `<style>` block currently in `app.py:15-81`.
- Define and call `init_session_state()` initializing `resume_text`, `questions`, `answers`, `evaluations`, `current_question_idx`, `coach_guidance`, `coach_chat_history`, and `target_role`.
- Register `home_page = st.Page("views/home.py", title="AI Interview Coach", icon="🎯", default=True)` and `workspace_page = st.Page("views/workspace.py", title="Workspace | AI Interview Coach", icon="👔", url_path="workspace")`.
- Execute `st.navigation([home_page, workspace_page], position="hidden").run()`.

- [ ] **Step 6: Run full test suite (`tests/test_ui_components.py` and `tests/test_navigation.py`)**

Run: `.\venv\Scripts\python.exe -m unittest discover -s tests -v`
Expected: PASS (all 12 tests ok, 0 exceptions).

- [ ] **Step 7: Verify live `streamlit run app.py` server routes (`/` and `/workspace`)**

Run a single shell command that starts `.\venv\Scripts\streamlit.exe run app.py --server.headless true --server.port 8509`, waits until `http://127.0.0.1:8509/` responds HTTP 200 and `http://127.0.0.1:8509/workspace` responds HTTP 200, then stops the process cleanly.
Expected: Both `/` and `/workspace` return HTTP 200 with zero startup tracebacks.

- [ ] **Step 8: Commit**

```powershell
git add app.py views/home.py views/workspace.py tests/test_navigation.py
git commit -m "feat: add homepage landing route and workspace navigation"
```
