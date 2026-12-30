# Development Rules & Collaboration Guardrails — AI Interview Coach

![Engineering Guardrails SVG Card](./assets/rules-guardrails-card.svg)

---

## 1. General Principles

- [ ] **Read before coding:** Always read [PRD.md](./PRD.md), [ARCHITECTURE.md](./ARCHITECTURE.md), and [DESIGN.md](./DESIGN.md) before modifying code or architecture.
- [ ] **Prioritize simplicity:** Prefer clean Python helpers, declarative CSS, and existing patterns over unnecessary abstractions.
- [ ] **DRY (Don't Repeat Yourself):** Consolidate shared styles in `app.py:apply_shared_theme()`, shared HTML builders in `utils/ui_components.py`, and shared prompts in `prompts/`.
- [ ] **Small, focused diffs:** Keep every task and commit tightly scoped to one objective; never combine unrelated cleanups with feature changes.
- [ ] **Preserve unrelated behavior:** Leave existing comments, docstrings, Groq model behavior, and workspace logic intact unless explicitly changing them.

---

## 2. Technology & Coding Standards

| Area | Standard / Enforcement |
| :--- | :--- |
| **Language** | Python 3.x with explicit type hints on new public helpers and docstrings explaining behavior |
| **App Framework** | Streamlit (`1.58.0+`); sole entrypoint `app.py` calling `st.set_page_config(...)` exactly once |
| **Styling** | Global Paper White (`#fafaf9`) + Tangerine (`#f97316`/`#fb923c`) borderless CSS (`border: none`) on `#0f172a` |
| **Frontend Embeds** | Prefer `st.iframe(..., height="content")` over deprecated `st.components.v1.html` (retaining fallback cleanly) |
| **Dependencies** | Keep `requirements.txt` slim for Streamlit Community Cloud; offline asset scripts stay in `scripts/` |
| **File Naming** | Lowercase `snake_case` for Python modules (`views/`, `utils/`, `prompts/`, `scripts/`, `tests/`), kebab-case for `.svg` assets |
| **Copy Discipline** | Strict zero-emoticon policy across all `.py`, `.md`, and `.json` files (excluding `docs/superpowers/`, `venv/`, `.git/`) |

---

## 3. Project Structure Rules

- **Routing & App Chrome (`app.py`):** Owns `st.set_page_config`, `apply_shared_theme()`, `init_session_state()`, and `st.navigation`. Never call `st.set_page_config` inside `views/`.
- **Views (`views/`):** Presentation orchestration only (`home.py`, `workspace.py`). List new landing renderers in `_REQUIRED_UI_EXPORTS` in `views/home.py`.
- **Services (`utils/`):** Pure, testable feature modules (`resume_parser.py`, `question_generator.py`, `answer_evaluator.py`, `speech_to_text.py`, `answer_coach.py`) and reusable HTML/SVG/Canvas builders (`ui_components.py`).
- **Prompts (`prompts/`):** Keep LangChain prompt templates isolated from view rendering logic.
- **Offline Tooling (`scripts/`):** Build-time utilities (`extract_tie_frames.py`) must never be imported at runtime by `app.py` or `views/`.
- **Static Assets (`assets/`, `docs/assets/`):** Store lightweight optimized WebP (`<= 1.2 MB`) and crisp borderless SVGs. Never commit raw `.mp4` sources or temporary files.

---

## 4. UI/UX Guidelines

- Maintain **borderless** surfaces (`border: none` / `borderWidth: 0`) paired with layered dark shadows and subtle Tangerine radial glows.
- Use `html.escape()` for all dynamic strings and JSON-escape script configs (`json.dumps`) inside HTML components.
- Enforce mobile touch friendliness (`<= 768px`: `min-height: 46px` buttons, `16px` input font size, zero horizontal scroll overflow, non-overlapping canvas HUD).
- Honor `@media (prefers-reduced-motion: reduce)` and provide clean non-scroll interactive controls (**Replay**).
- Prefer crisp inline/linked SVG visual cards over heavy external images or emoji glyphs.

---

## 5. Database & Backend Rules

- Centralize all `st.session_state` keys in `app.py:init_session_state()` (`resume_text`, `questions`, `answers`, `evaluations`, `current_question_idx`, `coach_guidance`, `coach_chat_history`, `target_role`) so direct navigation to `/workspace` never fails with `KeyError`.
- Slice user-supplied resume payloads before LLM calls (`[:8000]` setup, `[:6000]` coaching) to prevent context overflows.
- Any temporary disk files created during processing (e.g., WAV audio) must use unique temp paths or guaranteed `finally:` cleanup.

---

## 6. Authentication & Authorization

- MVP runs client-session only with server-side `GROQ_API_KEY` secrets.
- Never trust client-supplied values for secret selection or privileged storage keys once Phase 2 user authentication is added.
- Gate future user-owned session history queries strictly by authenticated `user_id` ownership checks on the server side.

---

## 7. API & External Services

- Obtain the LLM solely through `config.py:get_llm()` (`llama-3.3-70b-versatile` via `https://api.groq.com/openai/v1`).
- Never make unguarded top-level network or LLM calls on module import; initialize lazily when triggered by user interaction.
- Wrap every external Groq or SpeechRecognition API call in `try/except` with clear, user-readable `st.error` messaging (no silent exception swallowing).

---

## 8. Security Guidelines

- Never hardcode `GROQ_API_KEY` or commit `.env` / `.streamlit/secrets.toml` with real credentials.
- Sanitize and escape all user-provided inputs rendered in custom HTML/JS components (`html.escape` / `textContent`).
- Ensure parent-window iframe scripts wrap `window.parent` / `window.frameElement` access in `try/catch` and tear down listeners on `pagehide` / unmount.
- Validate uploaded file extensions strictly (`.pdf`, `.docx`) before invoking parsers.

---

## 9. Testing Requirements

- Follow **RED -> GREEN -> REFACTOR** Test-Driven Development for every new feature or bug fix.
- Always run the full repository suite after edits:
  `.\venv\Scripts\python.exe -m unittest discover -s tests -v`
- Every new UI component, theme rule, and navigation change requires:
  1. Unit tests (`tests/test_ui_components.py`, `tests/test_tie_assets.py`).
  2. Streamlit `AppTest` navigation & state tests (`tests/test_navigation.py`), including `test_no_emoticons_in_project_files`.
  3. Live HTTP probe (`/_stcore/health`, `/`, `/workspace` -> `200`) and desktop/mobile visual verification for layout changes.

---

## 10. Git & Version Control

- Use Conventional Commits (`feat:`, `fix:`, `style:`, `docs:`, `test:`, `refactor:`).
- Keep `main` always green and releasable; develop substantial features in isolated `.worktrees/<topic>` branches (`feat/<topic>`) when branching cleanly.
- Never force-push `main`, and ask for confirmation before pushing to `origin/main` or resetting local commits.

---

## 11. Documentation Rules

- `docs/` files (`PRD.md`, `ARCHITECTURE.md`, `DESIGN.md`, `RULES.md`, `TASKS.md`, `MEMORY.md`) are the single source of truth; update affected docs whenever features, routes, env vars, or tokens change.
- Update `docs/TASKS.md` progress counts and `docs/MEMORY.md` Change Log cleanly at milestone boundaries.
- Keep all documentation free of emoticons to satisfy automated test validation.

---

## 12. AI Collaboration Guidelines

- **Plan before large edits:** Confirm scope or write a focused plan before multi-file changes.
- **Verify, never guess:** Read target files and verify exact symbol names, paths, line numbers, and command exit codes before claiming anything in responses.
- **No silent workarounds:** Never suppress failing tests, weaken assertions, or invent unverified file/runtime behavior; surface blockers explicitly.
- **Respect sandbox & secret boundaries:** Never hardcode credentials or bypass platform restrictions without explicit user confirmation.

---

## 13. Workflow

1. Read relevant `docs/` (`PRD.md`, `ARCHITECTURE.md`, `DESIGN.md`, `MEMORY.md`) and inspect target source files.
2. Write failing test(s) covering desired behavior and edge cases (`RED`).
3. Confirm the test fails for the right reason.
4. Implement the minimal clean change matching Paper White + Tangerine borderless conventions (`GREEN`).
5. Run the complete test suite (`unittest discover -s tests -v`) and live server/UI check (`REFACTOR` if duplicated).
6. Update `TASKS.md` / `MEMORY.md` if milestone completed, commit with clean message, and report verified output.

---

## 14. Definition of Done

- [ ] Code implemented cleanly with modular helpers and borderless `#fafaf9` / `#f97316` visual consistency.
- [ ] All tests pass (`.\venv\Scripts\python.exe -m unittest discover -s tests -v`, zero skipped/relaxed assertions, zero emoticons).
- [ ] Live Streamlit app verified on `/` and `/workspace` (desktop & phone viewports inspected for UI tasks).
- [ ] Working tree clean (`git status -s`) with docs updated if architecture, tasks, or tokens changed.

---

## 15. Revision History

| Version | Date | Author | Summary |
| :--- | :--- | :--- | :--- |
| 1.0.0 | 2026-12-30 | Senior PM / Architect / UX Lead | Established enforceable development & AI collaboration rules |
