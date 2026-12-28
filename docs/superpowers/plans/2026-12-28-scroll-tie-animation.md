# Scroll-Scrubbed Tie-Adjust Landing Feature Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Extract clean, watermark-free tie-adjusting keyframes from `gemini_generated_video.mp4` into a compact static WebP sprite sheet and render a borderless Paper White + Tangerine scroll-scrubbed `"Suit Up for Your Interview"` showcase between the hero fold and Key Capabilities in `views/home.py`.

**Architecture:** Build-time script `scripts/extract_tie_frames.py` stages the video in temporary scratch storage, samples frames via headless Edge/Chrome `<video>` + `<canvas>`, removes the bottom-right Gemini watermark, vignettes borders seamlessly into `#0f172a` Deep Slate, and writes `assets/tie_adjust/sprite.webp` + `assets/tie_adjust/meta.json`. At runtime, `utils/ui_components.py` caches the static sprite payload with `@st.cache_data` and renders an HTML5 `<canvas>` inside `st.iframe` (`allow-same-origin allow-scripts`) driven by capture-phase scroll listeners on `window.parent.document` (with `IntersectionObserver` and pointer-scrub fallbacks), wired between `hero_fold` and `Key Capabilities` in `views/home.py`.

**Tech Stack:** Python 3, Streamlit (`1.58.0`), Pillow + NumPy (offline asset pipeline only), headless Microsoft Edge/Chrome CDP (`websockets`, build-time & live verification), HTML5 Canvas / CSS3 / JS, `unittest` + `streamlit.testing.v1.AppTest`.

**Spec:** [2026-12-28-scroll-tie-animation-design.md](file:///C:/Users/mahaj/.gemini/antigravity/scratch/ai-interview-coach/docs/superpowers/specs/2026-12-28-scroll-tie-animation-design.md)

## Global Constraints

- Keep `streamlit run app.py` as the sole entrypoint and do not add runtime dependencies to `requirements.txt`.
- Stage `C:\Users\mahaj\Downloads\gemini_generated_video.mp4` once via a single permission-prompted copy command (`BypassSandbox: true`) into temporary scratch storage (`C:\Users\mahaj\.gemini\antigravity\brain\11eec8b5-44ed-4116-8155-18caed677c83\scratch\gemini_generated_video.mp4`); never commit the raw `.mp4` to git.
- Store only compact static assets (`assets/tie_adjust/sprite.webp` + `assets/tie_adjust/meta.json`, total size `<= 1,258,291` bytes / `1.2 MB`).
- Match the Paper White (`#fafaf9`) + Tangerine (`#f97316` / `#fb923c`) borderless (`border: none`) `#0f172a` Deep Slate theme, keep zero emoticons across all `.py`/`.md`/`.json` files, and keep `hero_fold` -> CTAs -> Capabilities -> `views/workspace.py` behavior unchanged.

## Review Focus

- **Cross-iframe parent scroll restrictions (`SecurityError` or missing `window.frameElement`):** Reading `window.frameElement` or `window.parent.document` can fail in isolated test harnesses or restricted embeds, silently freezing frame 0 unless wrapped in `try/catch` with `IntersectionObserver`, pointer/hover scrubbing, and reduced-motion static pose handling. -> Pinned in Task 2 (`test_build_scroll_tie_stage_html_has_scroll_capture_and_fallbacks`).
- **Residual corner watermark or hard rectangular edge against `#0f172a`:** Leaving the bottom-right sparkle visible or failing to feather edges to `#0f172a` breaks the borderless design. -> Pinned in Task 1 (`test_remove_corner_watermark_and_vignette_blends_to_slate` + visual `read_file` verification of contact sheet & final sprite frames).
- **Asset payload exceeding the `1.2 MB` budget or low frame diversity:** Bloated frames slow Streamlit Cloud loads, while an overly wide timestamp window or collapsed crops fail to show hands rising. -> Pinned in Task 1 (`test_generated_tie_assets_meet_size_and_frame_budget`).
- **Ending on hands-dropping frames instead of the confident knot-adjust pose:** Sampling past the peak tie-adjust timestamp makes downward scroll lower the hands instead of completing the tie adjust. -> Pinned in Task 1 (`t_end` chosen from contact sheet before hands drop + verified diff between frame `0`, mid-frame, and final frame).
- **Missing `render_scroll_tie_stage` in `_REQUIRED_UI_EXPORTS`:** Stale `sys.modules["utils.ui_components"]` during Streamlit hot-reload would raise `AttributeError` unless checked alongside existing landing helpers. -> Pinned in Task 3 (`test_homepage_recovers_from_stale_ui_components_with_missing_scroll_stage`).

---

### Task 1: Offline Video Frame Extraction, Watermark Cleanup & WebP Sprite Asset

**Files:**
- Create: `scripts/__init__.py`
- Create: `scripts/extract_tie_frames.py`
- Create: `assets/tie_adjust/sprite.webp`
- Create: `assets/tie_adjust/meta.json`
- Test: `tests/test_tie_assets.py`

**Interfaces:**
- Consumes: Staged video at `C:\Users\mahaj\.gemini\antigravity\brain\11eec8b5-44ed-4116-8155-18caed677c83\scratch\gemini_generated_video.mp4`
- Produces:
  - `scripts/extract_tie_frames.py`:
    - `DEFAULT_OUTPUT_DIR: pathlib.Path` (`assets/tie_adjust`)
    - `remove_corner_watermark_and_vignette(image: PIL.Image.Image, border_rgb: tuple[int, int, int] = (15, 23, 42)) -> PIL.Image.Image`
    - `build_tie_sprite_sheet(frames: list[PIL.Image.Image], cols: int = 5, frame_width: int = 560) -> tuple[PIL.Image.Image, dict]`
    - `extract_and_build_assets(video_path: pathlib.Path, output_dir: pathlib.Path = DEFAULT_OUTPUT_DIR, start_sec: float = 0.0, end_sec: float = 4.2, frame_count: int = 20, contact_sheet_path: pathlib.Path | None = None) -> dict`
  - Static runtime artifacts: `assets/tie_adjust/sprite.webp` and `assets/tie_adjust/meta.json` (`{"frame_count": int, "cols": int, "rows": int, "frame_width": int, "frame_height": int, "sprite_width": int, "sprite_height": int}`)

- [ ] **Step 1: Write failing image-processing & asset-budget unit tests in `tests/test_tie_assets.py`**

```python
import json
import pathlib
import unittest
from PIL import Image
from scripts import extract_tie_frames


class TestTieAssets(unittest.TestCase):
    def test_remove_corner_watermark_and_vignette_blends_to_slate(self):
        img = Image.new("RGB", (640, 360), (45, 45, 48))
        # Paint bright simulated watermark pixels in bottom-right corner
        for x in range(590, 635):
            for y in range(320, 355):
                img.putpixel((x, y), (255, 255, 255))
        cleaned = extract_tie_frames.remove_corner_watermark_and_vignette(img)
        self.assertEqual(cleaned.size, (640, 360))
        # Top/left/bottom-right outer edges must blend smoothly into #0f172a
        self.assertEqual(cleaned.getpixel((0, 180)), (15, 23, 42))
        self.assertEqual(cleaned.getpixel((320, 0)), (15, 23, 42))
        corner_px = cleaned.getpixel((612, 338))
        self.assertLess(max(corner_px), 90)

    def test_build_tie_sprite_sheet_arranges_frames_with_valid_metadata(self):
        frames = [Image.new("RGB", (640, 360), (i * 10, 20, 40)) for i in range(20)]
        sprite, meta = extract_tie_frames.build_tie_sprite_sheet(frames, cols=5, frame_width=560)
        self.assertEqual(meta["frame_count"], 20)
        self.assertEqual(meta["cols"], 5)
        self.assertEqual(meta["rows"], 4)
        self.assertEqual(meta["frame_width"], 560)
        self.assertEqual(meta["frame_height"], 315)
        self.assertEqual(sprite.size, (2800, 1260))

    def test_generated_tie_assets_meet_size_and_frame_budget(self):
        asset_dir = pathlib.Path(__file__).resolve().parents[1] / "assets" / "tie_adjust"
        sprite_path = asset_dir / "sprite.webp"
        meta_path = asset_dir / "meta.json"
        self.assertTrue(sprite_path.exists())
        self.assertTrue(meta_path.exists())
        self.assertLessEqual(sprite_path.stat().st_size + meta_path.stat().st_size, 1_258_291)
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        self.assertGreaterEqual(meta["frame_count"], 16)
        with Image.open(sprite_path) as sprite:
            self.assertEqual(sprite.size, (meta["sprite_width"], meta["sprite_height"]))
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.\venv\Scripts\python.exe -m unittest tests.test_tie_assets -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'scripts'` or missing `assets/tie_adjust/sprite.webp`.

- [ ] **Step 3: Stage `gemini_generated_video.mp4` once into temporary scratch storage**

Run a single `BypassSandbox: true` copy command (user-approved per spec):
`Copy-Item 'C:\Users\mahaj\Downloads\gemini_generated_video.mp4' 'C:\Users\mahaj\.gemini\antigravity\brain\11eec8b5-44ed-4116-8155-18caed677c83\scratch\gemini_generated_video.mp4' -Force`
Verify file size and presence inside scratch (`BypassSandbox: false`).

- [ ] **Step 4: Implement `scripts/__init__.py` and `scripts/extract_tie_frames.py`**

Implement:
- `remove_corner_watermark_and_vignette(image, border_rgb=(15, 23, 42))`: patches the bottom-right corner (`x >= 0.90*w`, `y >= 0.85*h`) using sampled adjacent background texture pixels from just left/above the watermark patch (not a flat dark patch), then applies an elliptical smoothstep alpha vignette blending perimeter pixels cleanly into `border_rgb = (15, 23, 42)`.
- `sample_video_frames_via_browser(video_path, timestamps)`: launches a temporary local Python HTTP server serving the staged `.mp4` + an HTML `<video>` / `<canvas>` frame-extractor page, drives headless Edge/Chrome via remote debugging WebSocket (`node` or `python` CDP using stdlib/minimal script, capturing crisp PNG data URLs at each timestamp via `seeked`), then tears down browser and server cleanly.
- `build_tie_sprite_sheet(frames, cols=5, frame_width=560)`: resizes all cleaned frames uniformly preserving aspect ratio, packs into a single RGB WebP grid (`quality=74`, stepping quality/width down automatically if `> 1.2 MB`), and writes `sprite.webp` + `meta.json`.
- First run a diagnostic pass over `0.0s..6.0s` writing a contact sheet (`scratch/tie_contact_sheet.png`), inspect it directly with `read_file` to pick exact `start_sec` and `end_sec` where the knot-adjusting pose peaks cleanly before hands drop, then generate the final committed `assets/tie_adjust/sprite.webp` and `assets/tie_adjust/meta.json` and visually inspect key tiles (`frame 0`, mid, last).

- [ ] **Step 5: Run tests to verify Task 1 passes**

Run: `.\venv\Scripts\python.exe -m unittest tests.test_tie_assets -v`
Expected: `Ran 3 tests ... OK` (and visual check confirms zero watermark, smooth dark-slate vignette, and clear rest -> rise -> knot-adjust progression).

- [ ] **Step 6: Commit Task 1**

```powershell
git add scripts/__init__.py scripts/extract_tie_frames.py assets/tie_adjust/sprite.webp assets/tie_adjust/meta.json tests/test_tie_assets.py; git commit -m "feat: extract watermark-free scroll tie-adjust sprite assets"
```

---

### Task 2: Scroll-Scrubbed Tie-Adjust UI Component (`utils/ui_components.py`)

**Files:**
- Modify: `utils/ui_components.py` (append `_load_tie_sprite_payload`, `_build_scroll_tie_stage_html`, `render_scroll_tie_stage` cleanly after existing components without disturbing workspace components)
- Modify: `tests/test_ui_components.py`

**Interfaces:**
- Consumes: `assets/tie_adjust/sprite.webp` and `assets/tie_adjust/meta.json` produced by Task 1
- Produces in `utils/ui_components.py`:
  - `_load_tie_sprite_payload(asset_dir: pathlib.Path | None = None) -> tuple[str, dict]` (`@st.cache_data` returning `(data_uri, meta_dict)`)
  - `_build_scroll_tie_stage_html(sprite_data_uri: str, meta: dict) -> str`
  - `render_scroll_tie_stage() -> None`

- [ ] **Step 1: Add failing unit tests in `tests/test_ui_components.py`**

```python
    def test_build_scroll_tie_stage_html_has_scroll_capture_and_fallbacks(self):
        meta = {
            "frame_count": 20,
            "cols": 5,
            "rows": 4,
            "frame_width": 560,
            "frame_height": 315,
            "sprite_width": 2800,
            "sprite_height": 1260,
        }
        html_out = ui_components._build_scroll_tie_stage_html("data:image/webp;base64,AAAA", meta)
        self.assertIn('id="tie-stage-canvas"', html_out)
        self.assertIn("Suit up before the clock starts.", html_out)
        self.assertIn("01 / COMPOSE", html_out)
        self.assertIn("02 / ALIGN", html_out)
        self.assertIn("03 / DELIVER", html_out)
        self.assertIn("#fafaf9", html_out)
        self.assertIn("#f97316", html_out)
        self.assertIn("border: none;", html_out)
        self.assertNotIn("border: 1px", html_out)
        self.assertIn("capture: true", html_out)
        self.assertIn("IntersectionObserver", html_out)
        self.assertIn("prefers-reduced-motion", html_out)
        self.assertIn("requestAnimationFrame", html_out)

    def test_render_scroll_tie_stage_uses_iframe_and_loads_real_sprite(self):
        with patch("utils.ui_components.st.iframe") as mock_iframe:
            ui_components.render_scroll_tie_stage()
        mock_iframe.assert_called_once()
        rendered_html, kwargs = mock_iframe.call_args.args[0], mock_iframe.call_args.kwargs
        self.assertEqual(kwargs.get("height"), "content")
        self.assertIn("data:image/webp;base64,", rendered_html)
        self.assertIn("tie-stage-canvas", rendered_html)

    def test_render_scroll_tie_stage_falls_back_when_st_iframe_unavailable(self):
        fake_st = SimpleNamespace(cache_data=lambda fn: fn)
        with patch("utils.ui_components.st", fake_st), patch(
            "utils.ui_components.components.html"
        ) as mock_html:
            ui_components.render_scroll_tie_stage()
        mock_html.assert_called_once()
        rendered_html, kwargs = mock_html.call_args.args[0], mock_html.call_args.kwargs
        self.assertGreaterEqual(kwargs.get("height", 0), 420)
        self.assertIn("tie-stage-canvas", rendered_html)
```

- [ ] **Step 2: Run new tests to verify they fail**

Run: `.\venv\Scripts\python.exe -m unittest tests.test_ui_components.TestUiComponents.test_build_scroll_tie_stage_html_has_scroll_capture_and_fallbacks tests.test_ui_components.TestUiComponents.test_render_scroll_tie_stage_uses_iframe_and_loads_real_sprite tests.test_ui_components.TestUiComponents.test_render_scroll_tie_stage_falls_back_when_st_iframe_unavailable -v`
Expected: FAIL with `AttributeError: module 'utils.ui_components' has no attribute '_build_scroll_tie_stage_html'`.

- [ ] **Step 3: Implement `_load_tie_sprite_payload`, `_build_scroll_tie_stage_html`, and `render_scroll_tie_stage` in `utils/ui_components.py`**

Key requirements:
- Borderless dark-slate container (`rgba(15, 23, 42, 0.88)` + radial Tangerine `rgba(249, 115, 22, 0.2)` ambient glow, `border: none`, `border-radius: 20px`), responsive 2-column desktop layout (`<= 768px` stacked mobile).
- Visual canvas (`width=meta["frame_width"]`, `height=meta["frame_height"]`, fluid CSS sizing) with corner pill (`PREPARATION RITUAL` / `TIE ADJUST` percentage) and Tangerine gradient bar `#f97316 -> #fb923c`, plus zero-latency frame `0` draw on `spriteImg.onload` and single-change redraws inside `requestAnimationFrame`.
- Editorial column (`Suit up before the clock starts.`, concise Paper White copy, 3 beats `01 / COMPOSE`, `02 / ALIGN`, `03 / DELIVER` activating `.is-active` across `[0..0.33]`, `[0.34..0.66]`, `[0.67..1.0]`).
- Parent scroll hook inside `try { ... } catch (err) { ... }`: measures `window.frameElement.getBoundingClientRect().top` vs `window.parent.innerHeight`, attaches `{ passive: true, capture: true }` `scroll` listener on `window.parent.document` and `resize` on `window.parent`, falls back gracefully to `IntersectionObserver` thresholds `[0..1]`, pointer move scrub on the canvas container + click `"Preview Motion"` toggle, and `@media (prefers-reduced-motion: reduce)` showing the composed final tie-adjust pose cleanly.
- Expose `data-progress` and `data-frame` attributes on the stage root/canvas element for deterministic automated browser assertions.

- [ ] **Step 4: Run Task 2 unit tests to verify pass**

Run: `.\venv\Scripts\python.exe -m unittest tests.test_ui_components -v`
Expected: PASS (all `TestUiComponents` tests green).

- [ ] **Step 5: Commit Task 2**

```powershell
git add utils/ui_components.py tests/test_ui_components.py; git commit -m "feat: add borderless scroll-scrubbed tie-adjust component"
```

---

### Task 3: Integrate into `views/home.py`, Wire Stale-Module Guard & Verify Live Scroll in Headless Browser

**Files:**
- Modify: `views/home.py:12-28,80-96`
- Modify: `tests/test_navigation.py`

**Interfaces:**
- Consumes: `render_scroll_tie_stage` from `utils/ui_components.py`
- Produces: Landing scroll transition inside `views/home.py` ordered strictly `hero_fold` -> `enter_workspace_hero` -> `render_scroll_tie_stage()` -> `Key Capabilities`

- [ ] **Step 1: Add failing navigation & layout-order tests in `tests/test_navigation.py`**

```python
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
```

- [ ] **Step 2: Run new navigation tests to verify they fail**

Run: `.\venv\Scripts\python.exe -m unittest tests.test_navigation.TestNavigationAndLanding.test_homepage_places_scroll_tie_stage_between_hero_and_capabilities tests.test_navigation.TestNavigationAndLanding.test_homepage_recovers_from_stale_ui_components_with_missing_scroll_stage -v`
Expected: FAIL because `views/home.py` does not yet list or call `render_scroll_tie_stage`.

- [ ] **Step 3: Update `views/home.py`**

- Add `"render_scroll_tie_stage"` to `_REQUIRED_UI_EXPORTS` and bind `render_scroll_tie_stage = _ui_components.render_scroll_tie_stage`.
- Call `render_scroll_tie_stage()` between the `with st.container(key="hero_fold"):` block and `st.markdown("### Key Capabilities")`.

- [ ] **Step 4: Run full unit/AppTest suite and live headless browser scroll verification**

1. Full suite:
   `.\venv\Scripts\python.exe -m unittest discover -s tests -v`
   Expected: All tests pass (`OK`, zero emoticons, zero exceptions).
2. Live headless Edge/Chrome verification against `streamlit.exe run app.py --server.headless true --server.port 8519 --browser.gatherUsageStats false` (all inside one self-cleaning command, with `USERPROFILE`/`HOME` pointed to `scratch/st_home`):
   - Open `http://127.0.0.1:8519/` at desktop `1366x768` and mobile `390x844`, confirm initial viewport keeps `hero_fold` clean and stage starts at `data-frame="0"`.
   - Programmatically scroll the Streamlit scroll container in steps down to the `"Suit Up"` section center and capture screenshots into `scratch/verify_tie_scroll/` + inspect iframe `data-progress` and `data-frame` values (must advance from `0` through mid-frames up to peak frame `frame_count - 1` on scroll down, and drop back toward `0` when scrolling back up).
   - Inspect captured desktop & mobile screenshots directly via `read_file` to verify visual framing, zero hard borders, Paper White + Tangerine cohesion, and zero console errors.
   - Tune viewport trigger percentages or vignette curve cleanly if live visual inspection reveals any cut-off or mistimed scrub window, then re-run full test suite (`unittest discover -s tests -v`).

- [ ] **Step 5: Final verification & commit**

```powershell
git add views/home.py tests/test_navigation.py; git commit -m "feat: integrate scroll-scrubbed tie-adjust showcase on homepage"
```
(Or stage any tuned assets/UI files alongside and confirm `git status -s` is clean before asking the user about pushing to `origin/main`.)
