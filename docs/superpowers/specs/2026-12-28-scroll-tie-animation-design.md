# AI Interview Coach — Scroll-Scrubbed Tie-Adjust Landing Feature Design

**Date:** 2026-12-28  
**Size:** Project (one-time video frame extraction & watermark cleanup asset pipeline + cross-iframe Streamlit scroll-scrubbing component + responsive borderless Paper White/Tangerine showcase integration + live browser scroll tests)

## 1. Intent & Why

Visitors currently land on a `100dvh` Paper White (`#fafaf9`) + Tangerine (`#f97316`) hero fold (`AI Interview Coach & Career Mentor`, `5-Metric Rubric` preview, **Enter Workspace** CTA) and scroll directly into **Key Capabilities**. Adding a tactile visual transition sourced from `gemini_generated_video.mp4`—where a candidate in a dark pinstripe dress shirt and crisp Paper White tie raises both hands (left wrist wearing a steel chronograph watch) to straighten the tie knot as the visitor scrolls—brings a "suit up for your interview" narrative moment right between the hero promise and feature breakdown while preserving a 100% Python/Streamlit app without runtime video overhead.

## 2. Goals, Non-Goals & Anti-Goals

- **Goals:**
  - Extract clean, watermark-free keyframes (`00:00` resting shirt/tie through peak hand-on-tie adjustment) from `C:\Users\mahaj\Downloads\gemini_generated_video.mp4` into lightweight static WebP assets committed under `assets/`.
  - Blend the extracted visual borderlessly into `#0f172a` Deep Slate using edge vignetting and Paper White (`#fafaf9`) + Tangerine (`#f97316` / `#fb923c`) accents—matching both `/` and `/workspace`.
  - Render a responsive `"Suit Up for Your Interview"` stage directly below `hero_fold` and above `Key Capabilities` in `views/home.py`, backed by `render_scroll_tie_stage()` in `utils/ui_components.py`.
  - Synchronize frame progression smoothly (`0% -> 100%` forward on scroll down, reversing smoothly on scroll up) with Streamlit's parent scroll container, verified in a live headless browser.
  - Maintain zero new runtime dependencies in `requirements.txt`, zero emoticons across the codebase, and 100% passing existing `AppTest` navigation/CTA tests.
- **Non-Goals:**
  - Modifying `hero_fold` (`render_landing_hero_header`, `"Enter Workspace"`, or `"Scroll down to explore capabilities"` pill).
  - Embedding an auto-playing `<video>` player with browser playback controls or audio.
  - Changing `views/workspace.py`, backend chains, Groq prompts, or session state keys.
- **Anti-Goals:**
  - Placing a hard rectangular CSS border or box edge around the shirt/tie canvas (must remain strictly borderless).
  - Showing frame-swap flicker, layout shift on scroll, or oversized inline payloads that slow initial page load on Streamlit Cloud.
  - Hardcoding a single fragile Streamlit internal scroll-container class without a parent capture listener fallback.

## 3. Constraints

- **Video Source Staging (Approved Approach):** `C:\Users\mahaj\Downloads\gemini_generated_video.mp4` lives outside the sandboxed workspace. At the start of implementation, stage it once via a single permission-prompted copy command (`BypassSandbox: true`) into the session scratch directory (`<appDataDir>\brain\11eec8b5-44ed-4116-8155-18caed677c83\scratch\gemini_generated_video.mp4`), then run all extraction and image processing inside the sandbox without committing the raw `.mp4` to git.
- **Streamlit Runtime (`1.58.0`):** `st.iframe` / `components.html` renders iframes with `allow-same-origin` and `allow-scripts` (verified in `IFrameUtil.0n70gnmO.js`). JS inside the stage iframe can measure `window.frameElement.getBoundingClientRect()` against `window.parent.innerHeight` and listen for scroll events on `window.parent.document`.
- **Streamlit Cloud Deployment:** `requirements.txt` contains only lightweight app dependencies (`streamlit`, `langchain`, `PyPDF2`, `python-docx`, `SpeechRecognition`, etc.) with no `ffmpeg` or `opencv-python`. All video frame extraction and image processing must happen ahead of time during development, shipping only static WebP assets (and `Pillow`/`numpy`-free runtime rendering—or pure standard-library base64 reading cached via `@st.cache_data`—in production).
- **Theme & Repo Rules:** Strict zero-emoticon policy enforced by `test_no_emoticons_in_project_files`; strict borderless styling (`border: none`); `hero_fold` must remain ordered before `Key Capabilities`.

## 4. Approaches Considered

1. **Scroll-Scrubbed Tie-Adjust Stage Below the Hero Fold — *Selected***
   - **Design:** Keep the initial `100dvh` hero viewport untouched. Insert a borderless showcase section between `hero_fold` and `Key Capabilities` featuring the dark pinstripe shirt and crisp white tie fading into `#0f172a` alongside Paper White + Tangerine copy. Scrolling down scrubs preloaded extracted keyframes on an HTML5 `<canvas>` so the hands rise, grip, and tighten the tie knot, reversing cleanly when scrolling back up.
   - **Trade-offs:** Preserves genuine finger occlusion, watch glint, and tie fabric movement from the video while keeping the initial fold intact; bundles ~18–24 optimized WebP frames (target total <= 1.2 MB) and requires cross-iframe parent-scroll JS verified in a real browser.
2. **Transparent Cutout Hands + Layered Vector/PNG Tie Motion**
   - **Design:** Separate static pinstripe backdrop, tie graphic, and two transparent-background hands, animating upward CSS transforms on scroll.
   - **Trade-offs:** Very small asset count (3–4 layers), but flat cutout translation cannot authentically wrap fingers around and tighten a tie knot mid-scroll.
3. **Replace the Hero Right Panel (`Live Session Preview`) with the Tie Scene**
   - **Design:** Swap out the `5-Metric Rubric` panel inside `hero_fold` so tie animation starts immediately from scroll pixel zero.
   - **Trade-offs:** Hooks on the first scroll pixel, but removes the metric preview showcase already balanced for the first screen.

## 5. Decided Architecture & Design Details

### Asset Extraction & Cleanup (Build-Time Only)
- **Builder call — extraction toolchain:** After staging `gemini_generated_video.mp4` in scratch, sample frames locally via headless Chrome/Edge HTML5 `<video>` + `<canvas>` capture (avoiding external binary installs or adding video dependencies to `requirements.txt`), then process with existing `PIL` and `numpy` in `venv`.
- Sample evenly across the action arc from rest (`t ≈ 0.0s`, hands out of frame) through full knot adjustment (`t ≈ 3.8s–4.8s`, hands gripping and smoothing the white tie cleanly; exclude the trailing hands-dropping frames so downward scroll reaches a confident posed tie-adjust finish—or reverse cleanly on scroll-up).
- Remove the bottom-right Gemini corner watermark (clean crop + seamless dark-slate radial/edge alpha vignette `#0f172a` so left/right/bottom/top shirt edges melt borderlessly into the dark card background).
- Output optimized static WebP asset(s) committed under `assets/tie_adjust/` (target total payload `<= 1.2 MB`) plus an inspectable contact sheet in scratch during verification. Optional companion UI accents/icons may be refined with SVG tokens (and/or Figma artboard check).

### Section Layout (`views/home.py` + `utils/ui_components.py`)
- **Builder call — stale-module guard:** Add `"render_scroll_tie_stage"` to `_REQUIRED_UI_EXPORTS` in `views/home.py` alongside `render_landing_features`, `render_landing_hero_header`, and `render_landing_workflow` so hot-reload / `sys.modules` recovery covers the new helper identically.
- In `views/home.py`, call `render_scroll_tie_stage()` directly after `with st.container(key="hero_fold"): ...` and immediately before `st.markdown("### Key Capabilities")`.
- Visual stage layout rendered inside an iframe (`st.iframe(..., height="content")` with fallback to `components.html` cleanly, matching `render_landing_hero_header`):
  - **Container:** Borderless dark-slate surface (`rgba(15, 23, 42, 0.88)` with radial Tangerine `rgba(249, 115, 22, 0.2)` ambient glow, `border-radius: 20px`, zero borders).
  - **Desktop (`> 768px`):** Two-column grid (`minmax(0, 1.05fr) minmax(0, 0.95fr)`):
    - **Visual Canvas Column:** Responsive `<canvas>` maintaining the cropped frame aspect ratio, overlaid subtly at the corner with a borderless pill (`0%` -> `100%` `"TIE ADJUST"` indicator + thin Tangerine progress bar tracking exact scroll progress) and a gentle Tangerine ambient halo behind the white tie.
    - **Editorial Column:** Eyebrow badge (`PREPARATION RITUAL`), Paper White headline (`Suit up before the clock starts.`), brief subtitle tying confidence to structured preparation, and 3 progressive Paper White / Tangerine beats (`01 / COMPOSE` — settle nerves & posture, `02 / ALIGN` — frame answers with STAR clarity, `03 / DELIVER` — walk into your room sharp) whose active state highlights smoothly in Tangerine as scroll progress advances (`0–33%`, `34–66%`, `67–100%`).
  - **Mobile (`<= 768px`):** Stacks cleanly into one column with the visual canvas first and compact beats below.

### Scroll Scrubbing & Accessibility Mechanics
- Preload all WebP frame image(s) before/upon first paint, draw frame `0` immediately so there is never an empty box, and draw target frame `Math.round(progress * (frameCount - 1))` inside `requestAnimationFrame` only when the frame index changes.
- Bind `{ passive: true, capture: true }` `scroll` listener on `window.parent.document` plus `resize` on `window.parent` (using `window.frameElement.getBoundingClientRect()` relative to `window.parent.innerHeight`).
- Add graceful fallbacks:
  - If `window.parent` / `window.frameElement` is unreachable (e.g., restricted preview container), fall back to `IntersectionObserver` across thresholds `[0..1]` and interactive pointer/hover scrub + a subtle `"Preview Motion"` button.
  - Respect `@media (prefers-reduced-motion: reduce)` by rendering a clean static mid-action composed frame without rapid scrub transitions.

### Verification Criteria
- Unit tests in `tests/test_ui_components.py` and `tests/test_navigation.py` confirming borderless HTML, no emoticons, existing asset resolution, expected order (`hero_fold` -> `render_scroll_tie_stage` -> `Key Capabilities`), and unbroken `/ -> /workspace -> /` navigation.
- Live headless Chrome/Edge Playwright/CDP verification against `streamlit run app.py`: inspect visually above the fold, mid-scroll (`~50%` hands rising midway), and full stage center (`~100%` hands adjusting tie), asserting canvas pixel/frame index updates as the page scrolls and zero console/runtime errors.

## 6. Left to the Builder

- Inspecting an initial contact sheet of `gemini_generated_video.mp4` (`0.0s–5.5s`) to select the exact end timestamp where the knot-adjusting pose peaks cleanly before hands drop, plus choosing the ideal frame count (`18–24`) and sprite-sheet vs individual WebP framing for size (`<= 1.2 MB`) and sharpness.
- Tuning the viewport trigger window (top/bottom `vh` offsets) during live Chrome/Edge scroll testing so the entire rest-to-tie-knot gesture plays visibly while the stage crosses screen center.
- Tuning visual feathering/vignette alpha curve so the dark pinstripe shirt blends smoothly into the deep slate container on both desktop and mobile viewports.
