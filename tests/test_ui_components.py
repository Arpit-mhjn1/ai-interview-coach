from types import SimpleNamespace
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

    def test_build_particle_hero_html_avoids_mobile_double_gap_and_clipping(self):
        html_out = ui_components._build_particle_hero_html(
            badge_text="META LLAMA 3.3 70B POWERED",
            title="AI Interview Coach & Career Mentor",
            subtitle="Tailored prep",
            stats=[("50ms", "Groq Latency"), ("STAR", "AI Mentor")],
        )
        body_block = html_out.split("body {", 1)[1].split("}", 1)[0]
        self.assertNotIn("overflow: hidden", body_block)
        mobile_block = html_out.split("@media (max-width: 768px)", 1)[1]
        self.assertNotIn("margin-bottom: 16px", mobile_block)

    def test_render_js_hero_header_calls_components_html_with_height_240(self):
        with patch("utils.ui_components.components.html") as mock_html:
            ui_components.render_js_hero_header()
        mock_html.assert_called_once()
        rendered_html, kwargs = mock_html.call_args.args[0], mock_html.call_args.kwargs
        self.assertEqual(kwargs.get("height"), 240)
        self.assertIn("AI Interview Coach &amp; Career Mentor", rendered_html)

    def test_render_landing_hero_header_uses_content_height_iframe(self):
        with patch("utils.ui_components.st.iframe") as mock_iframe:
            ui_components.render_landing_hero_header()
        mock_iframe.assert_called_once()
        rendered_html, kwargs = mock_iframe.call_args.args[0], mock_iframe.call_args.kwargs
        self.assertEqual(kwargs.get("height"), "content")
        self.assertIn("META LLAMA 3.3 70B POWERED", rendered_html)
        self.assertIn("hero-preview", rendered_html)
        self.assertIn("min-height: 480px", rendered_html)
        for metric in ("Relevance", "Structure", "Depth", "Communication"):
            self.assertIn(metric, rendered_html)
        self.assertIn("#fafaf9", rendered_html)
        self.assertIn("title-accent", rendered_html)
        self.assertIn("#f97316", rendered_html)
        self.assertIn("rgba(249, 115, 22, 0.28)", rendered_html)
        self.assertIn("border: none;", rendered_html)
        self.assertNotIn("border-top:", rendered_html)
        self.assertNotIn("border-color:", rendered_html)

    def test_render_landing_hero_header_falls_back_when_st_iframe_unavailable(self):
        with patch("utils.ui_components.st", SimpleNamespace()), patch(
            "utils.ui_components.components.html"
        ) as mock_html:
            ui_components.render_landing_hero_header()
        mock_html.assert_called_once()
        rendered_html, kwargs = mock_html.call_args.args[0], mock_html.call_args.kwargs
        self.assertGreaterEqual(kwargs.get("height", 0), 500)
        self.assertTrue(kwargs.get("scrolling"))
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
        self.assertIn("#fafaf9", markup)
        self.assertIn("background:#f97316", markup)
        self.assertIn("border:none;", markup)
        self.assertNotIn("border-top:", markup)
        self.assertNotIn("border-color:", markup)

    def test_render_landing_workflow_outputs_five_steps(self):
        with patch("utils.ui_components.st.markdown") as mock_md:
            ui_components.render_landing_workflow()
        mock_md.assert_called_once()
        markup = mock_md.call_args.args[0]
        self.assertTrue(mock_md.call_args.kwargs.get("unsafe_allow_html"))
        for step in ["1. Setup", "2. Interview", "3. Coach", "4. Feedback", "5. Report"]:
            self.assertIn(step, markup)
        self.assertIn("#fafaf9", markup)
        self.assertIn("#f97316", markup)
        self.assertIn("border:none;", markup)
        self.assertNotIn("border-left:", markup)


if __name__ == "__main__":
    unittest.main()
