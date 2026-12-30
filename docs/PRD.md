# Product Requirements Document (PRD) — AI Interview Coach & Career Mentor

![AI Interview Coach Product Overview Card](./assets/prd-overview-card.svg)

> **Version:** 1.1.0  
> **Date:** 2026-12-30  
> **Author:** Arpit Website & App Studio (`Arpit-mhjn1`)  
> **Status:** Active MVP Baseline + Documentation-Driven Roadmap  
> **Target Launch:** Continuous Release on Streamlit Community Cloud  

---

## 1. Product Overview

**AI Interview Coach & Career Mentor** (`ai-interview-coach`) is a Python and Streamlit career preparation application powered by **LangChain** and **Groq (`llama-3.3-70b-versatile`)**. It pairs a full-viewport **Paper White (`#fafaf9`) + Tangerine (`#f97316`) borderless Dark Cyber** landing experience (`/`) — featuring an animated particle hero and a scroll-scrubbed tie-adjust showcase — with a five-step interactive coaching workspace (`/workspace`) covering resume setup, timed multi-modal mock interviews, STAR guidance, mentor chat (**Coach Alex**), per-answer scoring, and aggregate report analytics.

---

## 2. Problem Statement

Job candidates preparing for technical, analytical, product, and business interviews face three recurring gaps:

1. **Generic, repetitive question banks:** Static prep lists repeat boilerplate prompts instead of probing the real projects and trade-offs listed on a candidate's resume.
2. **Unstructured delivery under time pressure:** Candidates struggle to organize real experience into concise 2-minute **Situation, Task, Action, and Result (STAR)** narratives.
3. **Delayed or unquantified feedback:** Self-practice rarely provides immediate multi-dimensional scoring across Relevance, Structure, Depth, Communication, and Overall effectiveness.

---

## 3. Goals

- Deliver hyper-personalized mock interview questions directly from uploaded PDF or DOCX resumes, target roles, optional job descriptions, focus categories, and difficulty levels.
- Prevent question repetition across runs via randomized `SESSION_THEMES` injection in prompt orchestration.
- Support both typed responses and voice answers transcribed via microphone input and speech recognition.
- Provide on-demand project-matched STAR coaching and interactive Q&A with **Coach Alex** without leaving the workspace.
- Quantify every answer with structured `1-10` scores across 5 dimensions and visualize session performance in an interactive report chart.
- Maintain a unified, borderless Paper White + Tangerine responsive experience across desktop and mobile phone screens.

---

## 4. Target Users

| Segment | Demographics & Experience | Tech Familiarity | Core Needs |
| :--- | :--- | :--- | :--- |
| **Software & ML Engineers** | Students, new grads, mid-senior devs | High | Architecture deep-dives, line-by-line resume probes, system trade-offs |
| **Data & Product Specialists** | Data Scientists, Product Managers | Medium-High | Behavioral STAR alignment, metric impact framing, stakeholder scenarios |
| **Design, Marketing & Sales** | UX Designers, Marketing/Sales reps | Medium | Structured storytelling, concise 2-minute delivery, custom-role tailoring |
| **Custom-Role Candidates** | Career switchers & niche roles | Varying | Custom role + Job Description input (`Custom...`) and confidence coaching |

---

## 5. Core Features (MVP)

1. **Multipage Landing Page & Scroll-Scrubbed Tie Showcase (`views/home.py`)**
   - Full-viewport (`100dvh`) particle hero fold with a live 5-Metric Rubric preview, clear **Enter Workspace** CTA (`st.switch_page`), and scroll cue.
   - Below-the-fold scroll-scrubbed `"Suit Up for Your Interview"` canvas (`render_scroll_tie_stage`) driven by parent scroll position across 20 watermark-free WebP frames, followed by Key Capabilities (`2x2` cards), 5-Step How It Works strip, and bottom **Start Mock Interview** CTA.
2. **Resume-Tailored Anti-Repetition Setup (`Tab 1: 1. Setup`)**
   - Parses uploaded `.pdf` (`PyPDF2`) and `.docx` (`python-docx`) resumes and previews extracted text.
   - Configures target role (`DEFAULT_ROLES` + `Custom...`), optional job description, focus category (5 modes), difficulty rigor (3 tiers), and question count (`3-10`).
   - Generates tailored questions via `generate_questions()` using 12 randomized `SESSION_THEMES`.
3. **Multi-Modal Mock Interview & STAR Pace Coach (`Tab 2: 2. Interview`)**
   - Embedded JavaScript **STAR Target Pace Timer** (`02:00` countdown with Start/Pause/Reset controls).
   - Expandable on-demand **STAR Talking Points** generator (`generate_star_guidance`) anchored to the strongest resume project.
   - Text input or microphone audio recording (`st.audio_input`) transcribed via Google Web Speech API (`SpeechRecognition`).
4. **Interactive Mentor Chat — Coach Alex (`Tab 3: 3. Coach`)**
   - Persistent session chat interface (`st.chat_message` + `st.chat_input`) backed by `get_coach_chat_response()`.
   - Grounded in the candidate's target role and uploaded resume for prep strategy, gap explanations, and salary negotiation.
5. **Instant 5-Metric Evaluation (`Tab 4: 4. Feedback`)**
   - Evaluates each answer (`evaluate_answer`) and extracts `Overall`, `Relevance`, `Structure`, `Depth`, and `Communication` scores (`1-10`) using regex parsing with mean-score fallback, paired with markdown critique.
6. **Final Report & Visual Analytics (`Tab 5: 5. Report`)**
   - Computes final average interview score across all answered questions, renders a Chart.js visualizer (`render_js_radar_chart`), displays tiered encouragement, and generates an optional AI executive summary.

---

## 6. Out of Scope (for MVP)

- User accounts, OAuth sign-in, and persistent server-side databases (session data stays in browser-scoped `st.session_state`).
- Live video/webcam facial-expression analysis or real-time WebRTC audio streaming.
- Billing, subscription tiers, and team/recruiter enterprise dashboards.
- Multi-language UI localization (English interface only for MVP).

---

## 7. Success Metrics

| Metric | Target | How Measured |
| :--- | :--- | :--- |
| **Session Completion Rate** | >= 70% of started mock interviews reach Tab 5 | Ratio of sessions completing all `N` answers |
| **LLM Inference Latency** | < 3 seconds per generation/evaluation call | Measured Groq `llama-3.3-70b-versatile` response time |
| **Suite & Route Reliability** | 100% pass across navigation, asset, and UI tests | `unittest discover -s tests -v` + live `/` and `/workspace` `200` checks |
| **Mobile Layout Integrity** | 0 horizontal overflow and unclipped interactive iframes | Viewport inspection at `390x844` and `<= 768px` |
| **Asset Payload Budget** | Scroll animation sprite <= 1.2 MB total | `assets/tie_adjust/` size check in `tests/test_tie_assets.py` |

---

## 8. Future Enhancements

- **Phone UI Ergonomics Overhaul:** Switch remaining fixed-height `components.html` workspace embeds (`render_js_hero_header`, `render_js_interview_timer`, `render_js_radar_chart`) to auto-sized `st.iframe(height="content")`, expose mobile **Back to Home** navigation outside the collapsed sidebar, and compact Step 4 metrics into a 2-column mobile grid.
- **Reusable SVG Card Library:** Replace static HTML capability and status blocks with crisp lightweight inline SVG cards across `/` and `/workspace`.
- **User Authentication & Interview History Persistence:** Add optional sign-in and database persistence so candidates can track progress trends across past sessions.
- **PDF Report Export:** One-click downloadable interview scorecard and STAR prep brief.

---

## 9. Assumptions

- Candidates provide a valid `GROQ_API_KEY` via Streamlit Secrets or environment configuration in deployment/local runs.
- Candidates have microphone permissions and outbound internet access when using Google Web Speech audio transcription.
- Streamlit `1.58.0+` hosts component iframes with `allow-same-origin` and `allow-scripts` flags so parent scroll measurement operates reliably.

---

## 10. Risks & Mitigations

| Risk | Impact | Mitigation |
| :--- | :--- | :--- |
| **Groq API rate limits or invalid keys** | Generation/evaluation throws error | Surface actionable `st.error` feedback; lazy-initialize `get_llm()` on demand |
| **Regex fails on varied LLM score formatting** | Missing single-dimension score | Fallback averages valid parsed numeric scores (`evaluate_answer` lines 39-44) |
| **Cross-origin or missing `window.frameElement`** | Scroll animation stays at frame 0 | Wrap parent checks in `try/catch`, fall back to `IntersectionObserver` + **Replay** button |
| **Hot-reload stale module cache in Streamlit** | `AttributeError` on landing exports | Guard required helpers in `_REQUIRED_UI_EXPORTS` inside `views/home.py` |
| **Large temporary audio cleanup errors** | Leftover WAV files or path race | Always clean up inside `finally:` (`transcribe_audio_bytes`) and move to `tempfile` |

---

## 11. Stakeholders

| Role | Owner | Responsibility |
| :--- | :--- | :--- |
| **Product Owner & Lead Developer** | Arpit Mahajan (`Arpit-mhjn1`) | Vision, prioritization, Streamlit Cloud deployment, approvals |
| **Studio / Brand** | Arpit Website & App Studio | Design direction, branding, attribution |
| **AI Coding Assistants** | Repository Collaborators | Plan-driven feature execution, TDD, documentation maintenance |

---

## 12. Revision History

| Version | Date | Author | Summary |
| :--- | :--- | :--- | :--- |
| 1.0.0 | 2026-12-28 | Arpit Website & App Studio | Initial Streamlit workspace, landing routing, Paper White + Tangerine theme, scroll-tie stage |
| 1.1.0 | 2026-12-30 | Senior PM / Architect / UX Lead | Initialized unified `docs/` source-of-truth PRD with SVG visual cards |
