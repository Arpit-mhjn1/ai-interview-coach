import pathlib
import re
import sys
import types
import unittest
from streamlit.testing.v1 import AppTest

APP_PATH = str(pathlib.Path(__file__).resolve().parents[1] / "app.py")
EMOJI_PATTERN = re.compile(r"[\U0001F300-\U0001FAFF\u23F0-\u23FF\u2600-\u27BF\u2B50\uFE0F]")


class TestNavigationAndLanding(unittest.TestCase):
    def test_homepage_renders_without_sidebar_and_errors(self):
        at = AppTest.from_file(APP_PATH).run(timeout=10)
        self.assertEqual(len(at.exception), 0, [e.value for e in at.exception])
        self.assertEqual(len(at.sidebar), 0)
        self.assertEqual(len(at.tabs), 0)
        labels = [b.label for b in at.button]
        self.assertIn("Enter Workspace", labels)
        self.assertIn("Start Mock Interview →", labels)

    def test_homepage_hero_cta_navigates_to_workspace(self):
        at = AppTest.from_file(APP_PATH).run(timeout=10)
        at.button(key="enter_workspace_hero").click().run(timeout=10)
        self.assertEqual(len(at.exception), 0, [e.value for e in at.exception])
        self.assertGreaterEqual(len(at.tabs), 5)
        self.assertEqual(
            [t.label for t in at.tabs],
            ["1. Setup", "2. Interview", "3. Coach", "4. Feedback", "5. Report"],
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
        self.assertIn("Enter Workspace", [b.label for b in at.button])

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
        at.selectbox[0].set_value("Data Scientist").run(timeout=10)
        at.sidebar.button(key="back_to_home_btn").click().run(timeout=10)
        at.button(key="enter_workspace_hero").click().run(timeout=10)
        self.assertEqual(at.session_state["resume_text"], "Built distributed Python APIs")
        self.assertEqual(
            at.session_state["coach_chat_history"],
            [{"role": "user", "content": "Help me prep"}],
        )
        self.assertEqual(at.session_state["target_role"], "Data Scientist")
        self.assertEqual(at.selectbox[0].value, "Data Scientist")

    def test_custom_role_persists_across_round_trip(self):
        at = AppTest.from_file(APP_PATH).switch_page("views/workspace.py").run(timeout=10)
        at.selectbox[0].set_value("Custom...").run(timeout=10)
        at.text_input[0].set_value("ML Platform Engineer").run(timeout=10)
        at.sidebar.button(key="back_to_home_btn").click().run(timeout=10)
        at.button(key="enter_workspace_hero").click().run(timeout=10)
        self.assertEqual(at.session_state["target_role"], "ML Platform Engineer")
        self.assertEqual(at.selectbox[0].value, "Custom...")
        self.assertEqual(at.text_input[0].value, "ML Platform Engineer")

    def test_set_page_config_only_called_in_entrypoint(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        self.assertNotIn("set_page_config", (root / "views" / "home.py").read_text(encoding="utf-8"))
        self.assertNotIn("set_page_config", (root / "views" / "workspace.py").read_text(encoding="utf-8"))

    def test_homepage_recovers_from_stale_ui_components_in_sys_modules(self):
        original = sys.modules.get("utils.ui_components")
        stale = types.ModuleType("utils.ui_components")
        stale.render_js_hero_header = lambda: None
        sys.modules["utils.ui_components"] = stale
        try:
            at = AppTest.from_file(APP_PATH).run(timeout=10)
            self.assertEqual(len(at.exception), 0, [e.value for e in at.exception])
            self.assertIn("Enter Workspace", [b.label for b in at.button])
        finally:
            if original is not None:
                sys.modules["utils.ui_components"] = original
            else:
                sys.modules.pop("utils.ui_components", None)

    def test_no_emoticons_in_project_files(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        offenders = []
        for path in root.rglob("*"):
            if not path.is_file() or path.suffix.lower() not in {".py", ".md", ".json"}:
                continue
            rel = path.relative_to(root).as_posix()
            if rel.startswith(("venv/", ".git/", "docs/superpowers/", ".worktrees/")):
                continue
            matches = EMOJI_PATTERN.findall(path.read_text(encoding="utf-8"))
            if matches:
                offenders.append(f"{rel}: {''.join(matches)}")
        self.assertEqual(offenders, [])

    def test_homepage_puts_hero_and_cta_in_full_viewport_fold(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        home_src = (root / "views" / "home.py").read_text(encoding="utf-8")
        app_src = (root / "app.py").read_text(encoding="utf-8")
        self.assertIn('key="hero_fold"', home_src)
        self.assertIn(".st-key-hero_fold", home_src)
        self.assertIn("max-width: 1360px", home_src)
        self.assertIn("100dvh", home_src)
        self.assertIn("justify-content: center", home_src)
        self.assertIn("Scroll down to explore capabilities", home_src)
        self.assertIn("#fafaf9", home_src)
        self.assertIn("#f97316", app_src)
        self.assertIn("#ea580c", app_src)
        self.assertNotIn("border: 1px", home_src)
        self.assertNotIn("border-top:", home_src)
        fold_pos = home_src.index('key="hero_fold"')
        cta_pos = home_src.index('key="enter_workspace_hero"')
        cap_pos = home_src.index("Key Capabilities")
        self.assertLess(fold_pos, cta_pos)
        self.assertLess(cta_pos, cap_pos)

    def test_shared_theme_applies_borderless_tangerine_workspace_styles(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        app_src = (root / "app.py").read_text(encoding="utf-8")
        self.assertIn("#fafaf9", app_src)
        self.assertIn("#f97316", app_src)
        self.assertIn("#fb923c", app_src)
        self.assertIn("border: none !important;", app_src)
        self.assertIn("border-right: none !important;", app_src)
        self.assertNotIn("border: 1px", app_src)
        self.assertNotIn("border-right: 1px", app_src)
        self.assertIn('[data-testid="stMetricValue"]', app_src)
        self.assertIn('[data-testid="stExpander"]', app_src)

    def test_homepage_places_scroll_tie_stage_between_hero_and_capabilities(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        home_src = (root / "views" / "home.py").read_text(encoding="utf-8")
        self.assertIn('"render_scroll_tie_stage"', home_src)
        self.assertIn("render_scroll_tie_stage()", home_src)
        cta_pos = home_src.index('key="enter_workspace_hero"')
        stage_pos = home_src.index("render_scroll_tie_stage()")
        cap_pos = home_src.index("Key Capabilities")
        self.assertLess(cta_pos, stage_pos)
        self.assertLess(stage_pos, cap_pos)

    def test_homepage_recovers_from_stale_ui_components_with_missing_scroll_stage(self):
        original = sys.modules.get("utils.ui_components")
        stale = types.ModuleType("utils.ui_components")
        stale.render_landing_features = lambda: None
        stale.render_landing_hero_header = lambda: None
        stale.render_landing_workflow = lambda: None
        sys.modules["utils.ui_components"] = stale
        try:
            at = AppTest.from_file(APP_PATH).run(timeout=10)
            self.assertEqual(len(at.exception), 0, [e.value for e in at.exception])
            self.assertIn("Enter Workspace", [b.label for b in at.button])
        finally:
            if original is not None:
                sys.modules["utils.ui_components"] = original
            else:
                sys.modules.pop("utils.ui_components", None)


if __name__ == "__main__":
    unittest.main()
