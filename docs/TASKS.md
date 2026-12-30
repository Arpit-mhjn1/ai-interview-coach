# Task Breakdown & Development Plan — AI Interview Coach & Career Mentor

![Phased Tasks Roadmap Summary SVG Card](./assets/tasks-roadmap-card.svg)

## Progress Summary

| Metric | Count | Percentage |
| :--- | :--- | :--- |
| **Total Tasks** | 36 | 100% |
| **Completed** | 0 | 0% |
| **In Progress** | 0 | 0% |
| **Not Started** | 36 | 100% |

> **Note:** Initialized at **0% completed** to track the upcoming formal engineering, phone-first responsive UI, SVG card upgrade, and hardening sprints against the v1.0 baseline (`5a2b380`).

---

## Phase 1: Project Setup & Environment Hygiene

| # | Task | Priority | Status | Notes |
| :--- | :--- | :--- | :--- | :--- |
| P1-T1 | Sync `.env.example` from legacy Gemini/OpenAI keys to `GROQ_API_KEY` | High | Not Started | Align `.env.example` with `config.py:get_llm()` |
| P1-T2 | Add `.streamlit/secrets.toml.example` and document local key setup | Medium | Not Started | Match `README.md` and `ARCHITECTURE.md` |
| P1-T3 | Sync `.streamlit/config.toml` `primaryColor` from `#8b5cf6` to `#f97316` | Medium | Not Started | Match Paper White + Tangerine design tokens before CSS overrides paint |
| P1-T4 | Add deterministic `scripts/extract_tie_frames.py` CLI guard (`--frames >= 1`, `RuntimeError` over `assert`) | Low | Not Started | Hardens offline asset generation under `python -O` |

---

## Phase 2: Authentication & Persistent Session Readiness

| # | Task | Priority | Status | Notes |
| :--- | :--- | :--- | :--- | :--- |
| P2-T1 | Design lightweight auth gate & bordered/borderless Auth template matching `DESIGN.md` | Medium | Not Started | Single centered `#1e1b4b` card (`max-width: 440px`) |
| P2-T2 | Implement optional candidate sign-in & session ownership isolation | Medium | Not Started | Scopes saved interview runs per authenticated `user_id` |
| P2-T3 | Provision persistent relational storage for `INTERVIEW_SESSIONS` & scores | Low | Not Started | Uses ER schema in `ARCHITECTURE.md` Section 5 |

---

## Phase 3: Landing Page, Scroll-Tie & SVG Visual Cards

| # | Task | Priority | Status | Notes |
| :--- | :--- | :--- | :--- | :--- |
| P3-T1 | Upgrade `render_landing_features()` capability cards with crisp custom inline SVG icons/headers | High | Not Started | Visual consistency with Paper White + Tangerine borderless SVG cards |
| P3-T2 | Add `spriteImg.onerror` graceful fallback & immediate reduced-motion HUD state in `render_scroll_tie_stage()` | Medium | Not Started | Resolves deferred polish items from branch review |
| P3-T3 | Escape `</` inside embedded `stage_config` JSON and refine outer card shadow padding in iframe body | Low | Not Started | Defense-in-depth HTML sanitization & crisp bottom shadow |

---

## Phase 4: Resume Parsing & Anti-Repetition Question Engine (`Tab 1: 1. Setup`)

| # | Task | Priority | Status | Notes |
| :--- | :--- | :--- | :--- | :--- |
| P4-T1 | Unit test `utils/resume_parser.py` across PDF, DOCX, corrupt file, and unsupported extension cases | High | Not Started | Guarantees parser error resilience |
| P4-T2 | Unit test `utils/question_generator.py` parsing numbered, bulleted, and malformed LLM outputs | High | Not Started | Mock `llm` to validate 12 `SESSION_THEMES` and `[:num_questions]` slicing |
| P4-T3 | Add explicit inline resume character count & truncation notice (`8,000` char cap transparency) | Low | Not Started | Helps candidates with multi-page CVs |

---

## Phase 5: Multi-Modal Mock Interview & STAR Coach (`Tab 2: 2. Interview`)

| # | Task | Priority | Status | Notes |
| :--- | :--- | :--- | :--- | :--- |
| P5-T1 | Replace fixed `"temp_audio.wav"` in `utils/speech_to_text.py` with `tempfile.NamedTemporaryFile` | High | Not Started | Prevents concurrent multi-user temp file collisions |
| P5-T2 | Unit test `transcribe_audio_bytes` & `generate_star_guidance` fallback error handling | High | Not Started | Covers empty audio, `UnknownValueError`, and missing resume context |
| P5-T3 | Migrate `render_js_interview_timer()` to `st.iframe(..., height="content")` + compact SVG badge | High | Not Started | Eliminates `height=75` clipping and `2026-06-01` deprecation warning |
| P5-T4 | Pre-fill editable answer box cleanly when voice transcription succeeds | Medium | Not Started | Avoids manual copy-paste from transcription preview on mobile |

---

## Phase 6: Interactive Mentor Chat — Coach Alex (`Tab 3: 3. Coach`)

| # | Task | Priority | Status | Notes |
| :--- | :--- | :--- | :--- | :--- |
| P6-T1 | Unit test `get_coach_chat_response()` message mapping (`SystemMessage`, `HumanMessage`, `AIMessage`) | Medium | Not Started | Verifies multi-turn context preservation |
| P6-T2 | Add quick prompt starter SVG chips (`Explain Gap`, `Negotiate Offer`, `Tech Deep-Dive`) above chat input | Low | Not Started | Reduces blank-state friction, especially on phone keyboards |

---

## Phase 7: 5-Metric Evaluation & Final Report Analytics (`Tabs 4-5`)

| # | Task | Priority | Status | Notes |
| :--- | :--- | :--- | :--- | :--- |
| P7-T1 | Unit test `utils/answer_evaluator.py` regex score extraction & average fallback | High | Not Started | Verifies partial scores, missing overall score, and `0.0` floor |
| P7-T2 | Upgrade `render_js_radar_chart()` to `st.iframe(..., height="content")` & responsive aspect sizing | Medium | Not Started | Prevents mobile bottom chart clipping & deprecation warning |
| P7-T3 | Add downloadable Markdown/PDF Interview Report Card export on Tab 5 | Medium | Not Started | Allows offline candidate review |

---

## Phase 8: Phone UI & Touch Optimization (`<= 768px`)

| # | Task | Priority | Status | Notes |
| :--- | :--- | :--- | :--- | :--- |
| P8-T1 | Switch `render_js_hero_header()` in `utils/ui_components.py` to `st.iframe(..., height="content")` with responsive wrap | High | Not Started | Fixes fixed `height=240` workspace header clipping on phones |
| P8-T2 | Add phone-only top `"<- Back to Home"` button in `views/workspace.py` while keeping sidebar button | High | Not Started | Surfaces Home navigation when Streamlit collapses sidebar on mobile |
| P8-T3 | Tighten expanded landing hero fold (`views/home.py`, `.hero-stats`) so CTA fits above fold on `390x844` phones | High | Not Started | Keeps 3 stats compact horizontally and removes blank `st.columns` spacer gaps |
| P8-T4 | Style Tab 4 `st.columns(5)` feedback metrics into a 2-column grid on `<= 640px` phones | Medium | Not Started | Replaces 5 tall linear mobile cards with compact 2x2+1 scorecard |
| P8-T5 | Capture & visually inspect live `390x844` phone screenshots across `/` and all 5 `/workspace` tabs | High | Not Started | Confirms 0px horizontal overflow and touch usability |

---

## Phase 9: Comprehensive Testing & Quality Gates

| # | Task | Priority | Status | Notes |
| :--- | :--- | :--- | :--- | :--- |
| P9-T1 | Achieve full unit test coverage across all `utils/` backend modules (`resume_parser`, `question_generator`, `answer_evaluator`, `answer_coach`, `speech_to_text`) | High | Not Started | Mock external LLM/API boundaries only |
| P9-T2 | Automate headless Edge CDP regression smoke check across `/` scroll and `/workspace` mobile viewports | Medium | Not Started | Formalizes `desktop_top/mid/full` + `mobile_full` checks |
| P9-T3 | Add CI workflow (GitHub Actions) running `unittest discover -s tests -v` on PRs to `main` | Medium | Not Started | Automated gate before merge |

---

## Phase 10: Deployment & Production Operations

| # | Task | Priority | Status | Notes |
| :--- | :--- | :--- | :--- | :--- |
| P10-T1 | Verify Streamlit Community Cloud secrets (`GROQ_API_KEY`) & live `/` -> `/workspace` smoke check post-deploy | High | Not Started | Confirms production uptime |
| P10-T2 | Audit `requirements.txt` pinned/compatible versions for Python 3.11-3.13 cloud runners | Medium | Not Started | Replaces deprecated `PyPDF2` warning plan (`pypdf`) when ready |
| P10-T3 | Update `Screenshot.png` and `README.md` with new Paper White + Tangerine & SVG UI previews | Low | Not Started | Keeps repository storefront current |

---

## Phase 11: Future Enhancements

| # | Task | Priority | Status | Notes |
| :--- | :--- | :--- | :--- | :--- |
| P11-T1 | Multi-session score trend chart comparing past mock interviews | Low | Not Started | Depends on Phase 2 persistence |
| P11-T2 | Custom interviewer persona selector (Friendly Mentor, Staff Engineer, Hiring Manager) | Low | Not Started | Extends `prompts/` templates |
| P11-T3 | Optional lightweight SVG mini-badges for completed practice streaks inside workspace hero | Low | Not Started | Reinforces retention cleanly without bloat |

---

## Task Summary

- **Total Planned Roadmap Items:** `36` (`0` Completed / `0` In Progress / `36` Not Started — `0%`)
- **Immediate Focus Recommended:** **Phase 8 (`P8-T1`–`P8-T5`, Phone UI & Touch Polish)** + **Phase 3 (`P3-T1`, SVG Capability Cards)** + **Phase 1 Hygiene (`P1-T1`, `P1-T3`)** + **Phase 5 Voice Collision Fix (`P5-T1`)**.
