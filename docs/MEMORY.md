# Project Memory & Session Context — AI Interview Coach & Career Mentor

![Project Memory and Handoff SVG Card](./assets/memory-status-card.svg)

> **Last Updated:** 2026-12-30  
> **Current Phase:** Baseline Established (`5a2b380`) -> Ready for Phase 1 & Phase 8 (Phone UI + SVG Cards)  
> **Overall Progress:** `0%` (`0 / 36` roadmap tasks completed per `TASKS.md`)  
> **Project Status:** Healthy (`31 / 31` existing tests passing on `main`, git working tree clean)  

---

## 1. Current Status

- [x] Core Streamlit MVP live on `main` (`5a2b380`) and synchronized with `origin/main`.
- [x] Multipage architecture (`app.py` -> `views/home.py` & `views/workspace.py`) with Paper White (`#fafaf9`) + Tangerine (`#f97316`) borderless theme complete.
- [x] Offline tie-adjust WebP sprite pipeline (`scripts/extract_tie_frames.py` -> `assets/tie_adjust/sprite.webp`, `246,696` bytes) & scroll-scrubbed `<canvas>` stage complete.
- [x] Single-source-of-truth `docs/` suite (`PRD.md`, `ARCHITECTURE.md`, `DESIGN.md`, `RULES.md`, `TASKS.md`, `MEMORY.md`) and `docs/assets/*.svg` visual cards initialized cleanly.
- [ ] Phase 1 config/env alignment & Phase 8 phone UI responsiveness sprint not started (`0%` in `TASKS.md`).

---

## 2. Completed Tasks

| # | Task | Completed On | Notes |
| :--- | :--- | :--- | :--- |
| - | No Phase 1-11 `TASKS.md` items started yet | - | `TASKS.md` initialized at `0%` baseline on `2026-12-30` |

---

## 3. In Progress

| # | Task | Started On | Expected Completion | Notes |
| :--- | :--- | :--- | :--- | :--- |
| - | No active tasks in progress | - | - | Waiting to kick off Phase 8 (`Phone UI`) / Phase 1 |

---

## 4. Upcoming Tasks

1. **`P8-T1`–`P8-T5` (Phone UI & Touch Ergonomics):** Convert fixed-height workspace embeds (`render_js_hero_header`, `render_js_interview_timer`, `render_js_radar_chart`) to auto-sized `st.iframe(height="content")`, surface a phone top `"<- Back to Home"` button in `views/workspace.py`, tighten landing hero fold on `390x844`, compact Step 4 feedback metrics into a 2-column mobile grid, and verify live screenshots.
2. **`P3-T1` (SVG Visual Cards):** Upgrade `render_landing_features()` capability cards with custom inline SVG badges matching the borderless Paper White + Tangerine visual language.
3. **`P1-T1` / `P1-T3` / `P5-T1` (Config & Concurrency Hygiene):** Align `.env.example` to `GROQ_API_KEY`, sync `.streamlit/config.toml` `primaryColor` to `#f97316`, and migrate `utils/speech_to_text.py` from `"temp_audio.wav"` to `tempfile`.

---

## 5. Important Context

- **Repository Baseline:** Clean Streamlit-only state on `main` at commit `5a2b380` (`fix: trim sprite to peak tie hold, harden scroll cleanup, polish mobile HUD`), after reverting a temporary experimental FastAPI + React/Vite rewrite back to `origin/main` and cleaning `.worktrees/`.
- **Python Environment:** Always execute tests and scripts using `.\venv\Scripts\python.exe` (uses `unittest` + `streamlit.testing.v1.AppTest`; `pytest` is not installed).
- **Critical Test Guard:** `tests/test_navigation.py:test_no_emoticons_in_project_files` enforces **zero Unicode emoticons** across all `.py`, `.md`, and `.json` files outside `venv/`, `.git/`, `docs/superpowers/`, and `.worktrees/`. Keep all `docs/*.md` and code emoji-free.
- **Live Server Sandbox Note (Windows):** Inside this workspace sandbox, pass `USERPROFILE` / `HOME` pointing to a writable directory with `.streamlit/credentials.toml` when launching `streamlit.exe` (`--browser.gatherUsageStats false`), and note headless Chromium needs outside-sandbox execution.

---

## 6. Known Issues

| Issue | Severity | Where | Planned Fix |
| :--- | :--- | :--- | :--- |
| Fixed-height `components.html(..., height=240 \| 75 \| 290)` clips on narrow phones & logs `2026-06-01` deprecation warning | High | `utils/ui_components.py` | `P8-T1`, `P5-T3`, `P7-T2` |
| Workspace `"<- Back to Home"` button lives only in collapsed mobile sidebar | High | `views/workspace.py` | `P8-T2` |
| `.env.example` still lists unused Gemini/OpenAI keys instead of `GROQ_API_KEY` | Medium | `.env.example` | `P1-T1` |
| Fixed `"temp_audio.wav"` temp file path risks write collision under concurrent transcription | Medium | `utils/speech_to_text.py` | `P5-T1` |
| Zero automated unit tests yet for `utils/resume_parser.py`, `question_generator.py`, `answer_evaluator.py`, `answer_coach.py`, `speech_to_text.py` | Medium | `tests/` | `P4-T1`, `P4-T2`, `P5-T2`, `P6-T1`, `P7-T1` |
| Legacy `PyPDF2` and `standard-aifc` deprecation warnings in test output | Low | `utils/resume_parser.py`, `SpeechRecognition` | `P10-T2` |

---

## 7. Decisions & Notes

- **2026-12-28:** Adopted multipage `st.navigation(..., position="hidden")` in `app.py` instead of single-file view switching so `/` and `/workspace` remain cleanly separated with shared `st.session_state`.
- **2026-12-28:** Adopted Paper White (`#fafaf9`) + Tangerine (`#f97316`/`#fb923c`) **borderless** styling across both `/` and `/workspace` (`413b084`).
- **2026-12-28:** Used Windows Media Foundation (`mfplat`/`mfreadwrite`) offline extraction + `20` eased WebP frames (`0.56s..3.15s`, `246,696` bytes) in `assets/tie_adjust/sprite.webp` with parent capture-scroll JS + `pagehide` cleanup (`5a2b380`).
- **2026-12-30:** Reverted experimental React/FastAPI split (`4ea64cf`) back to clean Streamlit `origin/main` (`5a2b380`) to keep single-runtime Python/Streamlit simplicity and Streamlit Cloud compatibility.
- **2026-12-30:** Initialized `docs/` (`PRD.md`, `ARCHITECTURE.md`, `DESIGN.md`, `RULES.md`, `TASKS.md`, `MEMORY.md`) with custom `#0f172a` + `#fafaf9` + `#f97316` SVG summary cards in `docs/assets/`.

---

## 8. Useful Links

- **Product Requirements:** [PRD.md](./PRD.md)
- **System Architecture:** [ARCHITECTURE.md](./ARCHITECTURE.md)
- **Design System:** [DESIGN.md](./DESIGN.md)
- **Collaboration & Guardrail Rules:** [RULES.md](./RULES.md)
- **Task Plan (0% Baseline):** [TASKS.md](./TASKS.md)
- **App Entrypoint:** [app.py](../app.py) | **Views:** [home.py](../views/home.py), [workspace.py](../views/workspace.py)
- **UI Components:** [ui_components.py](../utils/ui_components.py)

---

## 9. Next Steps

1. Decide whether to begin directly with **Phase 8 (`P8-T1`–`P8-T5`, Phone UI)** + **`P3-T1` (SVG Feature Cards)** on top of `5a2b380`.
2. When starting Phase 8, spin up a clean `.worktrees/phone-ui` branch per `RULES.md`, write failing `tests/test_ui_components.py` and `tests/test_navigation.py` checks (`RED`), implement changes (`GREEN`), verify full suite + live `390x844` Edge screenshots, and update `TASKS.md` + `MEMORY.md`.

---

## 10. Change Log

| Date | Author | Summary |
| :--- | :--- | :--- |
| 2026-12-28 | Arpit Website & App Studio | Shipped homepage CTA routing, Paper White + Tangerine borderless theme, and scroll-tie stage (`5a2b380`) |
| 2026-12-30 | Senior PM / Architect / UX Lead | Created complete `docs/` single-source-of-truth suite (`PRD.md`, `ARCHITECTURE.md`, `DESIGN.md`, `RULES.md`, `TASKS.md`, `MEMORY.md`) with SVG visual cards |
