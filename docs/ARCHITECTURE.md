# System Architecture — AI Interview Coach & Career Mentor

![System Architecture SVG Card](./assets/architecture-card.svg)

---

## 1. High-Level Architecture

The application follows a **single-process Python/Streamlit multipage architecture** (`app.py` router dispatching to `views/home.py` and `views/workspace.py`), backed by modular service helpers (`utils/`) and prompt templates (`prompts/`) communicating over HTTPS with external inference and speech APIs.

```mermaid
flowchart LR
    U[User Browser Desktop or Mobile] -->|HTTPS / WebSocket| ST[Streamlit App Entrypoint: app.py]
    ST -->|Default route /| HOME[views/home.py Landing Page]
    ST -->|Route /workspace| WORK[views/workspace.py 5-Tab Workspace]

    HOME --> UI[utils/ui_components.py HTML5 Canvas + SVG + Scroll JS]
    UI --> SPRITE[assets/tie_adjust/sprite.webp + meta.json]

    WORK --> RP[utils/resume_parser.py PyPDF2 / python-docx]
    WORK --> STT[utils/speech_to_text.py SpeechRecognition]
    WORK --> QG[utils/question_generator.py + prompts/question_prompts.py]
    WORK --> AC[utils/answer_coach.py + prompts/coach_prompts.py]
    WORK --> EV[utils/answer_evaluator.py + prompts/evaluation_prompts.py]

    QG & AC & EV -->|LangChain ChatOpenAI| GROQ[Groq Cloud API: llama-3.3-70b-versatile]
    STT -->|Audio WAV| GWS[Google Web Speech API]
    WORK & HOME <-->|In-Memory State| SS[(st.session_state)]
```

---

## 2. Technology Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **App Framework & Routing** | Streamlit (`1.58.0`) | Multipage routing (`st.Page`, `st.navigation`), state, interactive widgets |
| **Runtime Language** | Python 3.x | Application entry, parsing, prompt chaining, asset tooling |
| **Embedded Frontend / Motion** | HTML5 Canvas, CSS3, Vanilla JS, Chart.js | Particle hero, scroll-scrubbed tie stage, pace timer, score chart |
| **AI Orchestration** | `langchain`, `langchain-openai` | Prompt composition (`prompt \| llm`) and message history orchestration |
| **LLM Inference Engine** | Groq API (`llama-3.3-70b-versatile`) | Low-latency question generation, STAR guidance, Coach Alex, answer evaluation |
| **Document Parsing** | `PyPDF2`, `python-docx` | Extract plain text from candidate PDF and DOCX resume uploads |
| **Voice Transcription** | `SpeechRecognition` (`recognize_google`) | Convert `st.audio_input` microphone audio into editable transcript text |
| **Static Asset Pipeline (Offline)** | Windows Media Foundation (`mfplat`/`mfreadwrite`), `Pillow`, `NumPy` | Extract, watermark-patch, vignette, and pack static WebP sprite (`scripts/`) |
| **Config & Secrets** | `python-dotenv`, Streamlit Secrets | Load `GROQ_API_KEY` across local dev and Streamlit Community Cloud |
| **Testing** | `unittest`, `streamlit.testing.v1.AppTest` | Navigation, stale-module recovery, zero-emoticon, sprite asset, and UI checks |

---

## 3. Folder Structure

```text
ai-interview-coach/
├── .devcontainer/
│   └── devcontainer.json          # Cloud / container dev environment
├── .streamlit/
│   └── config.toml                # Base dark theme configuration
├── assets/
│   └── tie_adjust/
│       ├── meta.json              # Sprite grid metadata (20 frames, 5x4, 560x315)
│       └── sprite.webp            # Watermark-free #0f172a vignetted WebP sprite
├── docs/
│   ├── assets/                    # Visual SVG cards embedded across documentation
│   ├── superpowers/               # Design specs and phased execution plans
│   ├── ARCHITECTURE.md            # System architecture (this file)
│   ├── DESIGN.md                  # Paper White + Tangerine Design System
│   ├── MEMORY.md                  # Living session handoff & decisions ledger
│   ├── PRD.md                     # Product Requirements Document
│   ├── RULES.md                   # Engineering & AI collaboration rules
│   └── TASKS.md                   # Phased delivery task breakdown
├── prompts/
│   ├── coach_prompts.py           # STAR coach & Coach Alex system prompts
│   ├── evaluation_prompts.py      # 5-metric grading rubric prompt
│   └── question_prompts.py        # Anti-repetition question generation prompt
├── scripts/
│   ├── __init__.py
│   └── extract_tie_frames.py      # Build-time MP4 -> WebP sprite pipeline (Windows MF)
├── tests/
│   ├── test_navigation.py         # Multipage routing, session persistence, zero-emoji check
│   ├── test_tie_assets.py         # Sprite asset size, vignette, and hand-presence tests
│   └── test_ui_components.py      # Hero, tie stage, timer, chart, and landing card tests
├── utils/
│   ├── answer_coach.py            # generate_star_guidance, get_coach_chat_response
│   ├── answer_evaluator.py        # evaluate_answer (regex score parser + average fallback)
│   ├── question_generator.py      # generate_questions + 12 randomized SESSION_THEMES
│   ├── resume_parser.py           # parse_pdf, parse_docx, parse_resume
│   ├── speech_to_text.py          # transcribe_audio_bytes
│   └── ui_components.py           # Particle hero, scroll-tie stage, timer, Chart.js chart
├── views/
│   ├── home.py                    # Landing page (/) with CTA & scroll-tie stage
│   └── workspace.py               # 5-tab interview coach workspace (/workspace)
├── app.py                         # Sole entrypoint: page config, shared CSS, state, router
├── config.py                      # APP_TITLE, DEFAULT_ROLES, get_llm() Groq client
├── requirements.txt               # Production runtime Python dependencies
└── README.md                      # Repository overview & quickstart
```

---

## 4. Data Flow

1. **Page Boot (`app.py`):**
   - Calls `st.set_page_config(...)` once, injects `apply_shared_theme()` (Paper White + Tangerine borderless CSS), initializes all 8 `st.session_state` defaults (`init_session_state`), and routes via `st.navigation([home_page, workspace_page], position="hidden")`.
2. **Landing & Scroll Choreography (`views/home.py`):**
   - Renders `hero_fold` (`render_landing_hero_header()` + primary `Enter Workspace` button).
   - `render_scroll_tie_stage()` loads cached base64 `assets/tie_adjust/sprite.webp` via `@st.cache_data` and mounts `<canvas id="tie-stage-canvas">` inside `st.iframe`. Parent scroll events scrub frame index `0..19` smoothly and highlight beat cards (`01 / COMPOSE`, `02 / ALIGN`, `03 / DELIVER`).
3. **Resume & Question Setup (`views/workspace.py` Tab 1):**
   - Candidate uploads PDF/DOCX -> `parse_resume()` populates `st.session_state.resume_text`.
   - Candidate picks role (`DEFAULT_ROLES` / `Custom...`), optional JD, focus style, difficulty, and count -> `generate_questions()` picks a random theme from `SESSION_THEMES`, invokes Groq Llama 3.3 70B, parses numbered lines, stores `st.session_state.questions`, and resets answers/evaluations.
4. **Mock Interview & Coaching (`views/workspace.py` Tabs 2 & 3):**
   - Optional `generate_star_guidance()` produces tailored STAR points stored in `st.session_state.coach_guidance[q_idx]`.
   - Answer arrives via `st.text_area` or `st.audio_input` -> `transcribe_audio_bytes()`.
   - `evaluate_answer()` returns `{"raw_feedback": str, "scores": {...}}` saved in `st.session_state.evaluations[q_idx]`, advancing `current_question_idx`.
   - Tab 3 appends user/assistant turns into `st.session_state.coach_chat_history` via `get_coach_chat_response()`.
5. **Reporting (`views/workspace.py` Tabs 4 & 5):**
   - Tab 4 expands per-question `st.metric` breakdowns (`st.columns(5)`).
   - Tab 5 computes overall average, renders interactive bar metrics (`render_js_radar_chart`), and optionally calls `llm.invoke()` for an executive summary.

---

## 5. Database Schema Overview

### Current MVP Persistence (`st.session_state`)
No external database is active in MVP (`5a2b380`); all session data lives ephemerally in memory per browser WebSocket session:

| Session Key | Type | Lifecycle |
| :--- | :--- | :--- |
| `resume_text` | `str` | Set in Tab 1 on upload; shared with Tabs 2 and 3 (truncated to 6,000-8,000 chars in prompts) |
| `target_role` | `str` | Initialized `"Software Engineer"`; preserved across `/` <-> `/workspace` round-trips |
| `questions` | `list[str]` | Populated in Tab 1; reset on new generation |
| `answers` | `dict[int, str]` | Maps question index -> candidate submitted answer |
| `evaluations` | `dict[int, dict]` | Maps question index -> `{"raw_feedback": str, "scores": {"overall", "relevance", "structure", "depth", "communication"}}` |
| `current_question_idx` | `int` | Advances after each evaluated submission in Tab 2 |
| `coach_guidance` | `dict[int, str]` | Caches generated STAR talking points per question index |
| `coach_chat_history` | `list[dict]` | Ordered `[{"role": "user" \| "assistant", "content": str}]` |

### Planned Phase 2+ Relational Schema (Optional Auth & History)

```mermaid
erDiagram
    USERS ||--o{ INTERVIEW_SESSIONS : starts
    INTERVIEW_SESSIONS ||--|{ SESSION_QUESTIONS : contains
    SESSION_QUESTIONS ||--o| QUESTION_EVALUATIONS : scores
    USERS {
        uuid id PK
        string email
        string display_name
        timestamp created_at
    }
    INTERVIEW_SESSIONS {
        uuid id PK
        uuid user_id FK
        string target_role
        string focus_style
        string difficulty_level
        float overall_average
        timestamp created_at
    }
    SESSION_QUESTIONS {
        uuid id PK
        uuid session_id FK
        int question_index
        text question_text
        text candidate_answer
    }
    QUESTION_EVALUATIONS {
        uuid id PK
        uuid question_id FK
        float relevance
        float structure
        float depth
        float communication
        float overall
        text raw_feedback
    }
```

---

## 6. Key Architectural Decisions

1. **Streamlit Multipage (`st.navigation` with `position="hidden"`):** Keeps `app.py` as the sole deployment entrypoint for Streamlit Community Cloud while giving `/` and `/workspace` clean URL separation and shared `st.session_state`.
2. **Pre-rendered WebP Sprite Sheet (`246,696` bytes) Over Runtime Video:** Avoids shipping `ffmpeg` or `opencv-python` inside `requirements.txt`, prevents iframe video buffering stalls, and guarantees deterministic frame scrubbing on scroll.
3. **Windows Media Foundation Offline Pipeline (`scripts/extract_tie_frames.py`):** Decodes H.264 frames directly from the Windows host system binaries when preparing assets without bloating runtime app dependencies.
4. **Same-Origin Parent Scroll Capture + Defensive Cleanups:** Streamlit `st.iframe` attaches `allow-same-origin allow-scripts`, letting `render_scroll_tie_stage()` observe parent viewport position smoothly while tearing down listeners on `pagehide` / disconnect and falling back cleanly to `IntersectionObserver`.
5. **Lazy LLM Client Creation (`get_llm()`):** Validates `GROQ_API_KEY` only when invoking AI operations so static landing rendering and tests run without live credentials.

---

## 7. Security Considerations

- **API Key Hygiene:** `GROQ_API_KEY` is read strictly from environment / Streamlit Secrets (`os.environ.get("GROQ_API_KEY")`), never hardcoded in source files or committed in `.env`.
- **XSS Prevention in Custom HTML:** All dynamic titles, badges, descriptions, and metric labels in `utils/ui_components.py` pass through `html.escape()` or `json.dumps()` before injection into `st.iframe` / `components.html` `srcdoc`.
- **Input Bounds:** Prompts slice resume context (`[:8000]` in setup, `[:6000]` in coaching) to control token limits and runaway payloads.
- **Voice Temp File Safety:** Ensure temporary audio files created during transcription (`utils/speech_to_text.py`) migrate from fixed `"temp_audio.wav"` to isolated per-request `tempfile` handles in Phase 1/3 hardening to prevent concurrent write collisions.

---

## 8. Scalability & Future Plans

- **Concurrent Multi-User Safety:** Migrate `transcribe_audio_bytes()` away from shared `"temp_audio.wav"` paths and isolate `st.cache_data` payloads strictly to static read-only assets.
- **Phone Responsiveness & Auto-Sized Embeds:** Replace remaining fixed-height `components.html(..., height=240|75|290)` calls in workspace components with `st.iframe(..., height="content")`.
- **Optional Auth & Database Layer:** Introduce Postgres/SQLite storage (schema in Section 5) only when user login and cross-session analytics are prioritized.

---

## 9. External Services & Integrations

| Service | Integration Point | Auth / Config | Fallback Behavior |
| :--- | :--- | :--- | :--- |
| **Groq Cloud API** | `config.py` (`base_url="https://api.groq.com/openai/v1"`) | `GROQ_API_KEY` env / Streamlit Secrets | Raises actionable error caught in UI `st.error` |
| **Google Web Speech API** | `utils/speech_to_text.py` (`recognizer.recognize_google`) | Unauthenticated free tier over HTTPS | Returns clear error string in transcription preview |
| **CDN Fonts & Chart.js** | `utils/ui_components.py` (Google Fonts, `cdn.jsdelivr.net/npm/chart.js`) | Public HTTPS CDN | Falls back to `-apple-system, sans-serif` system font |

---

## 10. Environment Setup

### Required Variables
- Active runtime requires `GROQ_API_KEY` (note: legacy `.env.example` still lists unused Gemini/OpenAI placeholders and should be aligned to `GROQ_API_KEY` in Task `P1-T2`):
  ```toml
  # .streamlit/secrets.toml (recommended) or .env
  GROQ_API_KEY="gsk_your_groq_api_key_here"
  ```

### Local Run Steps
```powershell
cd C:\Users\mahaj\.gemini\antigravity\scratch\ai-interview-coach
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m unittest discover -s tests -v
.\venv\Scripts\streamlit.exe run app.py
```

---

## 11. Summary

The repository pairs a clean Python/Streamlit multipage core (`app.py`, `views/`, `utils/`, `prompts/`) with pre-rendered canvas/SVG visual components and Groq Llama 3.3 70B inference. Keeping static asset generation offline, session state centralized in `app.py`, and external calls lazy-loaded ensures fast local runs, zero-config Streamlit Cloud deployment, and straightforward evolution toward mobile polish and optional user persistence.
