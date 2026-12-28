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
