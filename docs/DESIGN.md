# Design System — AI Interview Coach & Career Mentor

![Paper White and Tangerine Borderless Design Tokens SVG Card](./assets/design-tokens-card.svg)

---

## 1. Design Principles

1. **Paper White + Tangerine Borderless Contrast:** Deep Slate (`#0f172a`) canvases let crisp Paper White (`#fafaf9`) typography and vibrant Tangerine (`#f97316` / `#fb923c`) actions pop without jarring `1px` rectangular outlines.
2. **Focus Above the Fold, Depth on Scroll:** Keep the initial landing viewport dedicated cleanly to value proposition, live preview, and primary CTA; unveil scroll choreography, capabilities, and workflow below the fold.
3. **Calm Editorial Precision:** Combine tactile career visuals (pinstripe suit + tie adjustment) with clean scannable cards (`01 / ...`, `02 / ...`) that guide candidates step by step.
4. **Mobile-First Touch Ergonomics:** No text input below `16px` (preventing iOS Safari auto-zoom), full-width >= `46px` mobile buttons, non-overlapping HUD bars on compact viewports, and zero horizontal overflow.
5. **Accessible & Motion-Respectful:** Honor `@media (prefers-reduced-motion: reduce)`, maintain >= `4.5:1` contrast for primary copy, and pair numeric metrics with clear labels.

---

## 2. Color Palette

| Token Role | Hex / RGBA Value | Usage Rules |
| :--- | :--- | :--- |
| **Primary** | `#f97316` (Vibrant Tangerine) | Primary buttons (`#f97316` -> `#fb923c` -> `#ea580c`), active tab pills, pulsing HUD dot, capability badge pills, progress bar fill |
| **Primary Light Accent** | `#fb923c` / `#fdba74` | Hero headline gradient accents, numeric metric values (`[data-testid="stMetricValue"]`), timer digits (`02:00`), percentages |
| **Primary Hover** | `#ea580c` | Deep warm gradient endpoint and active press contrast |
| **Secondary** | `#6366f1` / `#1e1b4b` | Ambient indigo card gradients, particle constellation accents, active depth backdrop |
| **Background** | `#0f172a` (Deep Slate) | Root `.stApp` background, sprite vignette blend target, canvas containers |
| **Sidebar / Deep Canvas** | `#0b1120` | Sidebar background (`section[data-testid="stSidebar"]`) and shadow depth |
| **Surface** | `rgba(15, 23, 42, 0.82)` – `rgba(30, 27, 75, 0.88)` | Borderless glassmorphic cards, tab containers, expanders, dropzones, chat/beat cards |
| **Input Surface** | `rgba(30, 41, 59, 0.72)` | Text inputs, textareas, selectboxes (`border: none`) |
| **Text Primary** | `#fafaf9` (Paper White) | Headings (`h1`-`h6`), body labels, primary button text, metric labels, active card titles |
| **Text Secondary** | `#cbd5e1` / `#94a3b8` | Supporting descriptions, workflow subtitles, inactive tab labels, axis ticks |
| **Success** | `#34d399` | Completion banners, transcription confirmation, healthy check metrics |
| **Warning** | `#f59e0b` | Missing-input warnings (missing resume/role/answer prompts) |
| **Error** | `#f87171` | API/parser error alerts and final 30-second countdown urgency in Pace Timer |

---

## 3. Typography

- **Display / Headings Font:** `Outfit` (Weights `400`, `500`, `600`, `700`, `800`)
- **UI Body / Descriptions Font:** `Inter`, `-apple-system`, `sans-serif` (Weights `400`, `500`, `600`)

| Element | Size | Weight | Line Height | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **H1 (Landing Hero)** | `clamp(32px, 4vw, 50px)` (`28px` `<= 900px`) | `800` | `1.10` | Paper White lead + Tangerine gradient `.title-accent` |
| **H1 (Workspace Hero)** | `clamp(20px, 3vw, 28px)` (`24px` `<= 768px`) | `800` | `1.20` | Compact workspace header |
| **H2 (Section Stage Headline)** | `clamp(24px, 3vw, 34px)` | `800` | `1.15` | `"Suit up before the clock starts."` |
| **H3 (Capability Cards / Subheads)** | `18px` | `700` | `1.25` | Feature card titles & workflow headings |
| **Body (Default)** | `14.5px` – `16px` (`16px` inputs on mobile) | `400` – `500` | `1.55` | `16px` hero lead & form inputs to block iOS auto-zoom |
| **Small (Step Detail / Beat Desc)** | `13px` – `13.5px` | `400` – `600` | `1.40` | Secondary descriptions & timer helper captions |
| **Caption / Micro Badges** | `10px` – `11.5px` | `600` – `700` | `1.20` | Uppercase pill tags (`letter-spacing: 0.6px–0.8px`) |

---

## 4. UI Components

| Component | Styling & Surface Spec | States |
| :--- | :--- | :--- |
| **Primary Button** | Gradient `#f97316 -> #fb923c -> #ea580c`, `border: none`, `border-radius: 12px`, `min-height: 50px`, Tangerine glow shadow | **Hover:** `translateY(-1px)` + intensified orange shadow (`0.85`); **Mobile:** `width: 100%` |
| **Secondary Button** | `rgba(250, 250, 249, 0.08)`, `border: none`, `border-radius: 10px`, `#fafaf9` text (`font-weight: 600`) | **Hover:** `rgba(249, 115, 22, 0.24)` + `translateY(-1px)` |
| **Input Fields / Select / Textarea** | `rgba(30, 41, 59, 0.72)` background, `border: none`, `border-radius: 10px`, `#fafaf9` text | **Focus / Active:** Preserves clean contrast; `>= 16px` font size on `<= 768px` |
| **Cards & SVG Visual Cards** | Glassmorphic slate `rgba(15, 23, 42, 0.82)`–`0.94`, `border: none`, `border-radius: 14px–20px`, layered drop shadow. New visual showcase cards use inline or file-backed `<svg>` with rounded containers, crisp typography, and zero `1px` borders | **Hover / Active Beat:** `translateY(-2px)` or `translateX(4px)` with Tangerine tint (`rgba(249, 115, 22, 0.18)`) |
| **Badges / Eyebrow Pills** | Solid `#f97316` or translucent `rgba(249, 115, 22, 0.20)` capsule (`border-radius: 9999px`), `11px` uppercase bold `#fafaf9` / `#fb923c` | **Live Pulse:** `7px` `#f97316` dot with `1.8s` keyframe glow |
| **Alerts & Expanders** | `rgba(30, 27, 75, 0.55)`, `border: none`, `border-radius: 14px`, soft bottom shadow | Expanded / collapsed preserves borderless surface |
| **Navigation (Tabs & Sidebar)** | Tab rail `rgba(15, 23, 42, 0.85)`, active tab Tangerine gradient `#f97316 -> #ea580c`, `#0b1120` sidebar | **Mobile (`<= 768px`):** `overflow-x: auto`, `white-space: nowrap`; add top mobile Back CTA cleanly |
| **Avatars / Chat Bubbles** | Native `st.chat_message("user" \| "assistant")` rendered cleanly on borderless Deep Slate | Assistant messages maintain markdown clarity with `Coach Alex` context |

---

## 5. Icons

- **Policy:** Zero Unicode emoticons (`EMOJI_PATTERN` enforced by `tests/test_navigation.py`).
- **Allowed Indicators:** Minimal geometric inline **SVGs** (`<circle>`, `<path>`, `<rect>` with `#fafaf9` or `#f97316`), numbered step tags (`01 / RESUME`, `02 / ALIGN`), subtle glowing dots (`.pulse-dot`, `.hud-dot`), and restrained typographic directional glyphs (`→`, `↓`, `←`).

---

## 6. Layout & Spacing

- **Spacing Scale (4px / 8px base):** `4px`, `8px`, `12px`, `16px`, `20px`, `24px`, `28px`, `32px`, `42px`.
- **Container Widths:**
  - Homepage (`views/home.py`): `max-width: 1360px`, responsive inline padding `clamp(1.25rem, 3.5vw, 3rem)`.
  - Workspace (`views/workspace.py`): Streamlit `layout="wide"` paired with `st.sidebar` (`#0b1120`) on desktop.
- **Grid Systems:**
  - Hero Showcase: `grid-template-columns: 1.35fr 0.95fr`, `gap: 32px`.
  - Scroll-Tie Stage: `grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr)`, `gap: 28px`.
  - Capabilities: `repeat(2, minmax(0, 1fr))`, `gap: 18px`.
  - Workflow Strip: Flex wrap strip (`flex: 1 1 150px`) joined by `#f97316` arrows.

---

## 7. Responsive Design

| Breakpoint | Viewport Target | Layout Rules |
| :--- | :--- | :--- |
| **Desktop (`> 900px`)** | Laptops & Monitors (`1366x768+`) | Split hero & tie stage (`2 cols`), `2x2` capabilities, 5-column step strip, visible sidebar in workspace |
| **Tablet (`<= 900px`)** | Tablets & Narrow Windows | `.hero-main` collapses to `1fr`; `.hero-container` relaxes `min-height` to `auto` |
| **Mobile (`<= 768px`)** | Phones (`390x844`, `375x667`) | `.block-container` padding tightens (`0.8rem` sides); `100%` touch buttons (`min-height: 46px`); `16px` inputs; horizontal scroll tabs; `.tie-stage-card` stacks to `1fr` with static non-overlapping HUD strips; SVG cards scale `width="100%"` cleanly |
| **Small Phone (`<= 520px`)** | Compact Phones | Tighten hero padding; keep 3-stat pills compact (`3-up` bar or stacked cleanly) so primary CTA stays visible early |

---

## 8. Page Templates

1. **Content / Landing Template (`views/home.py` `/`):**
   - Sidebar hidden (`display: none !important`).
   - Vertical narrative flow: First-Viewport Hero Fold (`100dvh`) -> Scroll-Scrubbed Tie Stage -> `2x2` Capabilities -> 5-Step Workflow -> Bottom CTA Card -> Footer.
2. **Dashboard / App Workspace Template (`views/workspace.py` `/workspace`):**
   - Collapsible Configuration Sidebar (`← Back to Home`) + compact workspace particle banner + 5 scrollable horizontal step tabs (`1. Setup` .. `5. Report`).
   - Target phone enhancement: compact phone-visible top `← Back to Home` button + 2-column Tab 4 metric layout.
3. **Auth Pages Template (Planned Phase 2):**
   - Centered single-column borderless Deep Slate card (`max-width: 440px`) styled identically to the bottom CTA card (`#fafaf9` heading, `#f97316` primary sign-in CTA, zero outer box borders).

---

## 9. Imagery & Graphics

- **Interactive Video-Extracted Sprite (`assets/tie_adjust/sprite.webp`):**
  - Cropped and corner-patched along vertical shirt pinstripes to remove watermarks; feathered smoothly into `#0f172a` edges with zero hard rectangular border.
- **Vector / SVG Showcase & Doc Cards (`docs/assets/*.svg` and UI SVG cards):**
  - Crisp `viewBox` vector graphics using Deep Slate gradients, Indigo glass surfaces (`opacity: 0.78-0.88`), Paper White labels, and Tangerine accent pills (`stroke-width: 0` borderless cards).

---

## 10. Interactions & States

- **Scroll Scrubbing:** Canvas renders frame `0` immediately on `onload`, scrubs smoothly on parent scroll capture (`requestAnimationFrame`), cancels active replay animations on user scroll/drag, and supports **Replay** and desktop pointer drag.
- **Hover Transitions:** `0.16s-0.25s ease` subtle vertical lift (`-1px` / `-2px`) and glow elevation.
- **Loading & Empty States:** Native `st.spinner(...)` for resume parsing, question generation, STAR strategy, Coach Alex responses, transcription, and evaluation; explicit `st.info(...)` onboarding calls when prior tab steps are incomplete (e.g., visiting Tab 2/4/5 before generating questions).

---

## 11. Dark Mode

- Dark-mode first and default across the entire app via `.streamlit/config.toml` (`base = "dark"`, `backgroundColor = "#0f172a"`, `secondaryBackgroundColor = "#1e1b4b"`, `textColor = "#f8fafc"`) reinforced by `apply_shared_theme()` in `app.py` (`background-color: #0f172a !important`, `color: #fafaf9 !important`, Tangerine overrides `#f97316`).
- All embedded HTML/SVG components declare `background: transparent` inside dark `#0f172a` containers so there are no bright white flash frames during Streamlit reruns or dark-mode rendering.

---

## 12. References

- **Visual Design Implementation:** [utils/ui_components.py](file:///C:/Users/mahaj/.gemini/antigravity/scratch/ai-interview-coach/utils/ui_components.py), [app.py](file:///C:/Users/mahaj/.gemini/antigravity/scratch/ai-interview-coach/app.py), [views/home.py](file:///C:/Users/mahaj/.gemini/antigravity/scratch/ai-interview-coach/views/home.py)
- **Prior Feature Specs:** `docs/superpowers/specs/2026-12-28-homepage-landing-design.md`, `docs/superpowers/specs/2026-12-28-scroll-tie-animation-design.md`
- **Fonts:** Google Fonts `Outfit` & `Inter`
- **Charting:** Chart.js (`https://cdn.jsdelivr.net/npm/chart.js`)
