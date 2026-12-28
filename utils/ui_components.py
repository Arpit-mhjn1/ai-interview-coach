import html
import json
import streamlit as st
import streamlit.components.v1 as components


def _build_particle_hero_html(
    badge_text: str,
    title: str,
    subtitle: str,
    stats: list[tuple[str, str]],
    expanded: bool = False,
) -> str:
    """Build HTML for the animated particle cyber-header with escaped text and stat cards."""
    safe_badge = html.escape(badge_text)
    safe_title = html.escape(title)
    safe_subtitle = html.escape(subtitle)
    if "&amp;" in safe_title:
        lead, accent = safe_title.split("&amp;", 1)
        heading_markup = (
            f'{lead.strip()} <span class="title-accent">&amp;{accent}</span>'
        )
    else:
        heading_markup = f'<span class="title-accent">{safe_title}</span>'
    stat_cards_html = "\n".join(
        f"""          <div class="stat-card" onclick="triggerGlow(this)">
            <div class="stat-num">{html.escape(num)}</div>
            <div class="stat-label">{html.escape(label)}</div>
          </div>"""
        for num, label in stats
    )

    if expanded:
        stack_pills = "".join(
            f'<span class="stack-pill">{html.escape(tag)}</span>'
            for tag in ("Groq Inference", "LangChain Core", "Voice + Text")
        )
        highlights = "".join(
            f'<span class="highlight-chip">{html.escape(item)}</span>'
            for item in (
                "Anti-repetition engine",
                "PDF & DOCX resume-aware",
                "2-min STAR pace timer",
            )
        )
        rubric_rows = "".join(
            f'<div class="rubric-row">'
            f'<div class="rubric-meta"><span>{html.escape(metric)}</span><span>{score}</span></div>'
            f'<div class="rubric-track"><div class="rubric-fill" style="width: {pct}%;"></div></div>'
            f"</div>"
            for metric, score, pct in (
                ("Overall", "9.1 / 10", 91),
                ("Relevance", "9.4 / 10", 94),
                ("Structure", "8.9 / 10", 89),
                ("Depth", "9.0 / 10", 90),
                ("Communication", "9.2 / 10", 92),
            )
        )
        extra_css = """
        .hero-container {
          min-height: 480px;
          padding: 36px 42px;
          flex-direction: column;
          align-items: stretch;
          justify-content: space-between;
          gap: 28px;
          background:
            radial-gradient(circle at 88% 12%, rgba(249, 115, 22, 0.28), transparent 46%),
            radial-gradient(circle at 12% 88%, rgba(249, 115, 22, 0.12), transparent 38%),
            linear-gradient(135deg, rgba(15, 23, 42, 0.9) 0%, rgba(30, 27, 75, 0.88) 55%, rgba(15, 23, 42, 0.94) 100%);
          border: none;
          box-shadow: 0 20px 44px -14px rgba(249, 115, 22, 0.24), 0 12px 30px -12px rgba(2, 6, 23, 0.8);
        }
        .hero-topbar {
          position: relative;
          z-index: 2;
          display: flex;
          flex-wrap: wrap;
          align-items: center;
          justify-content: space-between;
          gap: 12px;
        }
        .badge {
          background: rgba(249, 115, 22, 0.2);
          border: none;
          color: #fafaf9;
        }
        .pulse-dot {
          background: #f97316;
          box-shadow: 0 0 12px #f97316;
        }
        .stack-pills {
          display: flex;
          flex-wrap: wrap;
          gap: 8px;
        }
        .stack-pill {
          background: rgba(250, 250, 249, 0.09);
          border: none;
          color: #fafaf9;
          padding: 5px 12px;
          border-radius: 9999px;
          font-size: 11.5px;
          font-weight: 600;
          letter-spacing: 0.3px;
        }
        .hero-main {
          position: relative;
          z-index: 2;
          display: grid;
          grid-template-columns: 1.35fr 0.95fr;
          gap: 32px;
          align-items: center;
        }
        h1 {
          font-size: clamp(32px, 4vw, 50px);
          line-height: 1.1;
          margin-bottom: 14px;
          color: #fafaf9;
          background: none;
          -webkit-background-clip: border-box;
          -webkit-text-fill-color: #fafaf9;
        }
        h1 .title-accent {
          background: linear-gradient(120deg, #fb923c 0%, #f97316 55%, #fdba74 100%);
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
        }
        p {
          font-size: 16px;
          line-height: 1.6;
          color: #e2e8f0;
          max-width: 600px;
          margin-bottom: 22px;
        }
        .hero-chips {
          display: flex;
          flex-wrap: wrap;
          gap: 10px;
        }
        .highlight-chip {
          display: inline-flex;
          align-items: center;
          gap: 8px;
          background: rgba(249, 115, 22, 0.18);
          border: none;
          color: #fafaf9;
          padding: 8px 14px;
          border-radius: 10px;
          font-size: 13px;
          font-weight: 600;
        }
        .chip-dot {
          width: 7px;
          height: 7px;
          border-radius: 50%;
          background: #f97316;
          box-shadow: 0 0 8px #f97316;
        }
        .hero-preview {
          background: rgba(15, 23, 42, 0.8);
          backdrop-filter: blur(12px);
          border: none;
          border-radius: 16px;
          padding: 20px 22px;
          box-shadow: 0 18px 36px -14px rgba(249, 115, 22, 0.26);
        }
        .preview-head {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 14px;
        }
        .preview-title {
          font-size: 11px;
          font-weight: 700;
          letter-spacing: 0.8px;
          color: #fafaf9;
          text-transform: uppercase;
        }
        .preview-sub {
          font-size: 11.5px;
          font-weight: 700;
          color: #fafaf9;
          background: #f97316;
          border: none;
          border-radius: 9999px;
          padding: 3px 11px;
          box-shadow: 0 4px 12px rgba(249, 115, 22, 0.45);
        }
        .rubric-list {
          display: flex;
          flex-direction: column;
          gap: 10px;
          margin-bottom: 16px;
        }
        .rubric-meta {
          display: flex;
          justify-content: space-between;
          font-size: 12.5px;
          color: #fafaf9;
          font-weight: 600;
          margin-bottom: 4px;
        }
        .rubric-track {
          height: 7px;
          background: rgba(250, 250, 249, 0.12);
          border-radius: 9999px;
          overflow: hidden;
        }
        .rubric-fill {
          height: 100%;
          background: linear-gradient(90deg, #f97316 0%, #fb923c 65%, #fafaf9 100%);
          border-radius: 9999px;
        }
        .hero-stats {
          display: grid;
          grid-template-columns: repeat(3, minmax(0, 1fr));
          gap: 10px;
        }
        .stat-card {
          background: rgba(249, 115, 22, 0.12);
          border: none;
        }
        .stat-num {
          color: #fb923c;
        }
        .stat-label {
          color: #fafaf9;
        }
        .stat-card:hover {
          background: rgba(249, 115, 22, 0.22);
        }
        @media (max-width: 900px) {
          .hero-container { min-height: auto; padding: 24px 20px; gap: 20px; }
          .hero-main { grid-template-columns: 1fr; gap: 22px; }
          h1 { font-size: 28px; }
          p { font-size: 14.5px; margin-bottom: 16px; }
        }
        @media (max-width: 520px) {
          .hero-stats { grid-template-columns: 1fr; }
        }
        """
        highlights = "".join(
            f'<span class="highlight-chip"><span class="chip-dot"></span>{html.escape(item)}</span>'
            for item in (
                "Anti-repetition engine",
                "PDF & DOCX resume-aware",
                "2-min STAR pace timer",
            )
        )
        body_markup = f"""      <div class="hero-container">
        <canvas id="particle-canvas"></canvas>
        <div class="hero-topbar">
          <div class="badge" style="margin-bottom: 0;">
            <span class="pulse-dot"></span>
            {safe_badge}
          </div>
          <div class="stack-pills">{stack_pills}</div>
        </div>
        <div class="hero-main">
          <div class="hero-content">
            <h1>{heading_markup}</h1>
            <p>{safe_subtitle}</p>
            <div class="hero-chips">{highlights}</div>
          </div>
          <div class="hero-preview">
            <div class="preview-head">
              <span class="preview-title">Live Session Preview</span>
              <span class="preview-sub">5-Metric Rubric</span>
            </div>
            <div class="rubric-list">{rubric_rows}</div>
            <div class="hero-stats">
{stat_cards_html}
            </div>
          </div>
        </div>
      </div>"""
        num_particles = 55
    else:
        extra_css = """
        .hero-container {
          background:
            radial-gradient(circle at 88% 14%, rgba(249, 115, 22, 0.24), transparent 44%),
            linear-gradient(135deg, rgba(15, 23, 42, 0.9) 0%, rgba(30, 27, 75, 0.88) 55%, rgba(15, 23, 42, 0.94) 100%);
          border: none;
          box-shadow: 0 14px 32px -12px rgba(249, 115, 22, 0.22), 0 10px 24px -10px rgba(2, 6, 23, 0.8);
        }
        .badge {
          background: rgba(249, 115, 22, 0.2);
          border: none;
          color: #fafaf9;
        }
        .pulse-dot {
          background: #f97316;
          box-shadow: 0 0 12px #f97316;
        }
        h1 {
          color: #fafaf9;
          background: none;
          -webkit-background-clip: border-box;
          -webkit-text-fill-color: #fafaf9;
        }
        h1 .title-accent {
          background: linear-gradient(120deg, #fb923c 0%, #f97316 55%, #fdba74 100%);
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
        }
        .stat-card {
          background: rgba(249, 115, 22, 0.12);
          border: none;
        }
        .stat-num {
          color: #fb923c;
        }
        .stat-label {
          color: #fafaf9;
        }
        .stat-card:hover {
          background: rgba(249, 115, 22, 0.22);
        }
        @media (max-width: 768px) {
          .hero-container { flex-direction: column; align-items: flex-start; padding: 20px; }
          .hero-content { max-width: 100%; }
          .hero-stats { width: 100%; justify-content: space-between; }
          h1 { font-size: 24px; }
        }
        """
        body_markup = f"""      <div class="hero-container">
        <canvas id="particle-canvas"></canvas>
        <div class="hero-content">
          <div class="badge">
            <span class="pulse-dot"></span>
            {safe_badge}
          </div>
          <h1>{heading_markup}</h1>
          <p>{safe_subtitle}</p>
        </div>
        <div class="hero-stats">
{stat_cards_html}
        </div>
      </div>"""
        num_particles = 30

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8">
      <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;700;800&family=Inter:wght@400;500&display=swap" rel="stylesheet">
      <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
          background: transparent;
          font-family: 'Outfit', -apple-system, sans-serif;
          overflow-x: hidden;
        }}
        .hero-container {{
          position: relative;
          background: linear-gradient(135deg, rgba(15, 23, 42, 0.85) 0%, rgba(30, 27, 75, 0.85) 50%, rgba(15, 23, 42, 0.9) 100%);
          border-radius: 18px;
          padding: 18px 24px;
          box-shadow: 0 10px 30px -10px rgba(99, 102, 241, 0.3), inset 0 1px 1px rgba(255, 255, 255, 0.1);
          overflow: hidden;
          display: flex;
          flex-wrap: wrap;
          gap: 16px;
          align-items: center;
          justify-content: space-between;
        }}
        #particle-canvas {{
          position: absolute;
          top: 0;
          left: 0;
          width: 100%;
          height: 100%;
          z-index: 1;
          pointer-events: none;
        }}
        .hero-content {{
          position: relative;
          z-index: 2;
          flex: 1 1 280px;
          max-width: 100%;
        }}
        .badge {{
          display: inline-flex;
          align-items: center;
          gap: 6px;
          background: rgba(99, 102, 241, 0.15);
          padding: 4px 12px;
          border-radius: 9999px;
          font-size: 11px;
          font-weight: 700;
          color: #a5b4fc;
          letter-spacing: 0.5px;
          margin-bottom: 8px;
        }}
        .pulse-dot {{
          width: 7px;
          height: 7px;
          background: #34d399;
          border-radius: 50%;
          box-shadow: 0 0 8px #34d399;
          animation: pulse 1.8s infinite;
        }}
        @keyframes pulse {{
          0% {{ transform: scale(0.95); opacity: 0.8; }}
          50% {{ transform: scale(1.3); opacity: 1; }}
          100% {{ transform: scale(0.95); opacity: 0.8; }}
        }}
        h1 {{
          font-size: clamp(20px, 3vw, 28px);
          font-weight: 800;
          color: #ffffff;
          letter-spacing: -0.5px;
          line-height: 1.2;
          background: linear-gradient(to right, #ffffff, #c7d2fe, #f0abfc);
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
          margin-bottom: 6px;
        }}
        p {{
          font-family: 'Inter', sans-serif;
          font-size: 13.5px;
          color: #94a3b8;
          line-height: 1.4;
          margin: 0;
        }}
        .hero-stats {{
          position: relative;
          z-index: 2;
          display: flex;
          flex-wrap: wrap;
          gap: 12px;
        }}
        .stat-card {{
          background: rgba(255, 255, 255, 0.04);
          backdrop-filter: blur(10px);
          padding: 10px 14px;
          border-radius: 12px;
          text-align: center;
          transition: transform 0.3s ease, background 0.3s ease;
          cursor: pointer;
        }}
        .stat-card:hover {{
          transform: translateY(-2px);
          background: rgba(255, 255, 255, 0.08);
        }}
        .stat-num {{
          font-size: 18px;
          font-weight: 800;
          color: #f8fafc;
          margin-bottom: 1px;
        }}
        .stat-label {{
          font-size: 10px;
          color: #94a3b8;
          text-transform: uppercase;
          letter-spacing: 0.6px;
          font-weight: 600;
        }}
{extra_css}
      </style>
    </head>
    <body>
{body_markup}

      <script>
        const canvas = document.getElementById('particle-canvas');
        const ctx = canvas.getContext('2d');
        let width = canvas.width = canvas.offsetWidth;
        let height = canvas.height = canvas.offsetHeight;

        window.addEventListener('resize', () => {{
          width = canvas.width = canvas.offsetWidth;
          height = canvas.height = canvas.offsetHeight;
        }});

        const particles = [];
        const numParticles = {num_particles};

        for (let i = 0; i < numParticles; i++) {{
          const palette = i % 5 === 0
            ? 'rgba(251, 146, 60,'
            : (i % 4 === 0 ? 'rgba(250, 250, 249,' : 'rgba(165, 180, 252,');
          particles.push({{
            x: Math.random() * width,
            y: Math.random() * height,
            vx: (Math.random() - 0.5) * 0.8,
            vy: (Math.random() - 0.5) * 0.8,
            radius: Math.random() * 2 + 1,
            alpha: Math.random() * 0.5 + 0.2,
            colorPrefix: palette
          }});
        }}

        function animate() {{
          ctx.clearRect(0, 0, width, height);

          for (let i = 0; i < numParticles; i++) {{
            let p = particles[i];
            p.x += p.vx;
            p.y += p.vy;

            if (p.x < 0 || p.x > width) p.vx *= -1;
            if (p.y < 0 || p.y > height) p.vy *= -1;

            ctx.beginPath();
            ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
            ctx.fillStyle = `${{p.colorPrefix}} ${{p.alpha}})`;
            ctx.fill();

            for (let j = i + 1; j < numParticles; j++) {{
              let p2 = particles[j];
              let dist = Math.hypot(p.x - p2.x, p.y - p2.y);
              if (dist < 100) {{
                ctx.beginPath();
                ctx.moveTo(p.x, p.y);
                ctx.lineTo(p2.x, p2.y);
                ctx.strokeStyle = `rgba(139, 92, 246, ${{0.15 * (1 - dist / 100)}})`;
                ctx.lineWidth = 1;
                ctx.stroke();
              }}
            }}
          }}
          requestAnimationFrame(animate);
        }}
        animate();

        function triggerGlow(card) {{
          card.style.transform = 'scale(1.06)';
          card.style.boxShadow = '0 0 18px rgba(249, 115, 22, 0.45)';
          setTimeout(() => {{
            card.style.transform = '';
            card.style.boxShadow = '';
          }}, 300);
        }}
      </script>
    </body>
    </html>
    """


def render_js_hero_header() -> None:
    """Render the interactive cyber-header banner inside the interview workspace."""
    hero_html = _build_particle_hero_html(
        badge_text="META LLAMA 3.3 70B POWERED",
        title="AI Interview Coach & Career Mentor",
        subtitle=(
            "Master technical & behavioral interviews with dynamic STAR guidance, "
            "anti-repetition intelligence, and instant multi-metric feedback."
        ),
        stats=[
            ("50ms", "Groq Latency"),
            ("100%", "Tailored Prep"),
            ("STAR", "AI Mentor"),
        ],
    )
    components.html(hero_html, height=240)


def render_landing_hero_header() -> None:
    """Render the full-window animated hero showcase for the homepage landing view."""
    hero_html = _build_particle_hero_html(
        badge_text="META LLAMA 3.3 70B POWERED",
        title="AI Interview Coach & Career Mentor",
        subtitle=(
            "Practice tailored technical & behavioral interviews with anti-repetition "
            "questions, personalized STAR guidance, Coach Alex, & multi-metric analytics."
        ),
        stats=[
            ("50ms", "Groq Latency"),
            ("STAR", "AI Mentor"),
            ("5-Step", "Guided Flow"),
        ],
        expanded=True,
    )
    if hasattr(st, "iframe"):
        st.iframe(hero_html, height="content")
    else:
        components.html(hero_html, height=540, scrolling=True)


def render_landing_features() -> None:
    """Render the 2x2 glassmorphic capability cards on the homepage."""
    capabilities = [
        (
            "01 / RESUME",
            "Resume-Tailored Questions",
            "Upload PDF or DOCX resumes and pair them with a target role, focus style, and difficulty rigor. Randomized session themes keep every mock run fresh.",
        ),
        (
            "02 / STAR",
            "Personalized STAR Coach",
            "Generate on-demand Situation, Task, Action, and Result talking points mapped directly to the strongest matching project on your resume.",
        ),
        (
            "03 / MENTOR",
            "Mentor Chat ('Coach Alex')",
            "Chat interactively with Coach Alex for tailored advice on behavioral framing, employment gaps, technical deep-dives, and salary negotiation.",
        ),
        (
            "04 / ANALYTICS",
            "Voice & 5-Metric Report",
            "Answer by typing or microphone transcription, get scored 1–10 across Relevance, Structure, Depth, Communication, and Overall, then inspect your chart.",
        ),
    ]
    cards_html = "".join(
        f'<div class="landing-card">'
        f'<div class="landing-card-badge">{html.escape(badge)}</div>'
        f"<h3>{html.escape(heading)}</h3>"
        f"<p>{html.escape(body)}</p>"
        f"</div>"
        for badge, heading, body in capabilities
    )
    markup = (
        "<style>"
        ".landing-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;margin:8px 0 24px 0;}"
        ".landing-card{background:rgba(15,23,42,0.82);border:none;border-radius:16px;"
        "padding:22px 24px;box-shadow:0 12px 28px -10px rgba(2,6,23,0.75);"
        "transition:transform 0.2s ease,box-shadow 0.2s ease;}"
        ".landing-card:hover{transform:translateY(-2px);box-shadow:0 16px 32px -10px rgba(249,115,22,0.3);}"
        ".landing-card-badge{display:inline-block;font-size:11px;font-weight:700;letter-spacing:0.7px;color:#fafaf9;"
        "background:#f97316;border:none;border-radius:9999px;"
        "padding:3px 11px;margin-bottom:12px;box-shadow:0 4px 10px rgba(249,115,22,0.35);}"
        ".landing-card h3{font-size:18px;font-weight:700;color:#fafaf9;margin:0 0 8px 0;}"
        ".landing-card p{font-size:14.5px;line-height:1.55;color:#cbd5e1;margin:0;}"
        "@media (max-width:768px){.landing-grid{grid-template-columns:1fr;gap:14px;}}"
        "</style>"
        f'<div class="landing-grid">{cards_html}</div>'
    )
    st.markdown(markup, unsafe_allow_html=True)


def render_landing_workflow() -> None:
    """Render the 5-step interview workflow strip on the homepage."""
    steps = [
        ("1. Setup", "Upload resume & set target role"),
        ("2. Interview", "Practice timed text or voice answers"),
        ("3. Coach", "Chat with Coach Alex anytime"),
        ("4. Feedback", "Review 1–10 scores per answer"),
        ("5. Report", "Inspect chart & AI summary"),
    ]
    pills = []
    for idx, (label, detail) in enumerate(steps):
        pills.append(
            f'<div class="wf-step">'
            f'<div class="wf-title">{html.escape(label)}</div>'
            f'<div class="wf-detail">{html.escape(detail)}</div>'
            f"</div>"
        )
        if idx < len(steps) - 1:
            pills.append('<div class="wf-arrow" aria-hidden="true">→</div>')
    markup = (
        "<style>"
        ".wf-strip{display:flex;flex-wrap:wrap;align-items:stretch;gap:10px;margin:8px 0 28px 0;}"
        ".wf-step{flex:1 1 150px;background:rgba(30,27,75,0.65);border:none;"
        "border-radius:14px;padding:14px 16px;box-shadow:0 10px 22px -10px rgba(2,6,23,0.7);}"
        ".wf-title{font-size:15px;font-weight:700;color:#fafaf9;margin-bottom:4px;}"
        ".wf-detail{font-size:13px;color:#cbd5e1;line-height:1.4;}"
        ".wf-arrow{display:flex;align-items:center;justify-content:center;color:#f97316;font-size:20px;font-weight:700;padding:0 2px;}"
        "@media (max-width:768px){.wf-strip{flex-direction:column;}.wf-arrow{display:none;}}"
        "</style>"
        f'<div class="wf-strip">{"".join(pills)}</div>'
    )
    st.markdown(markup, unsafe_allow_html=True)


def render_js_interview_timer():
    """
    Renders an aesthetic interactive JavaScript Interview Pace Timer inside Step 2.
    Candidates can time their response against recommended 2-minute STAR target.
    """
    timer_html = """
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8">
      <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@500;700&display=swap" rel="stylesheet">
      <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
          background: transparent;
          font-family: 'Outfit', sans-serif;
        }
        .timer-box {
          background: linear-gradient(135deg, rgba(15, 23, 42, 0.85) 0%, rgba(30, 27, 75, 0.85) 100%);
          border: none;
          border-radius: 14px;
          padding: 12px 20px;
          display: flex;
          align-items: center;
          justify-content: space-between;
          color: #fafaf9;
          box-shadow: 0 10px 24px -10px rgba(2, 6, 23, 0.75);
        }
        .timer-left {
          display: flex;
          align-items: center;
          gap: 12px;
        }
        .timer-display {
          font-size: 24px;
          font-weight: 700;
          color: #fb923c;
          font-variant-numeric: tabular-nums;
        }
        .timer-label {
          font-size: 12px;
          color: #fafaf9;
          line-height: 1.2;
        }
        .timer-controls {
          display: flex;
          gap: 8px;
        }
        .btn {
          background: rgba(250, 250, 249, 0.09);
          border: none;
          color: #fafaf9;
          padding: 6px 14px;
          border-radius: 8px;
          font-size: 13px;
          font-weight: 600;
          cursor: pointer;
          transition: all 0.2s ease;
        }
        .btn:hover {
          background: rgba(249, 115, 22, 0.24);
          color: #fafaf9;
        }
        .btn-primary {
          background: linear-gradient(135deg, #f97316, #ea580c);
          border: none;
          box-shadow: 0 6px 16px -4px rgba(249, 115, 22, 0.55);
        }
        .btn-primary:hover {
          background: linear-gradient(135deg, #fb923c, #f97316);
        }
      </style>
    </head>
    <body>
      <div class="timer-box">
        <div class="timer-left">
          <div class="timer-display" id="display">02:00</div>
          <div class="timer-label">STAR Target Pace<br>Recommended Response Time</div>
        </div>
        <div class="timer-controls">
          <button class="btn btn-primary" id="startBtn" onclick="toggleTimer()">Start Pace Timer</button>
          <button class="btn" onclick="resetTimer()">Reset</button>
        </div>
      </div>

      <script>
        let totalSeconds = 120;
        let currentSeconds = totalSeconds;
        let interval = null;
        let running = false;

        function updateDisplay() {
          const mins = Math.floor(currentSeconds / 60).toString().padStart(2, '0');
          const secs = (currentSeconds % 60).toString().padStart(2, '0');
          const disp = document.getElementById('display');
          disp.innerText = `${mins}:${secs}`;
          if (currentSeconds <= 30) {
            disp.style.color = '#f87171';
          } else {
            disp.style.color = '#fb923c';
          }
        }

        function toggleTimer() {
          const btn = document.getElementById('startBtn');
          if (!running) {
            running = true;
            btn.innerText = 'Pause';
            interval = setInterval(() => {
              if (currentSeconds > 0) {
                currentSeconds--;
                updateDisplay();
              } else {
                clearInterval(interval);
                running = false;
                btn.innerText = 'Start Pace Timer';
              }
            }, 1000);
          } else {
            running = false;
            clearInterval(interval);
            btn.innerText = 'Resume';
          }
        }

        function resetTimer() {
          running = false;
          clearInterval(interval);
          currentSeconds = totalSeconds;
          document.getElementById('startBtn').innerText = 'Start Pace Timer';
          updateDisplay();
        }
      </script>
    </body>
    </html>
    """
    components.html(timer_html, height=75)


def render_js_radar_chart(evaluations):
    """
    Renders an aesthetic interactive JavaScript Chart.js visualizer for Step 5 final report scores.
    """
    if not evaluations:
        return
        
    # Calculate average scores across all answered questions
    avg_scores = {
        "Overall": 0.0,
        "Relevance": 0.0,
        "Structure": 0.0,
        "Depth": 0.0,
        "Communication": 0.0
    }
    
    count = len(evaluations)
    for idx, eval_data in evaluations.items():
        scores = eval_data.get("scores", {})
        for k in avg_scores.keys():
            avg_scores[k] += float(scores.get(k.lower(), 0))
            
    for k in avg_scores.keys():
        avg_scores[k] = round(avg_scores[k] / count, 1) if count > 0 else 0
        
    labels = list(avg_scores.keys())
    values = list(avg_scores.values())
    
    chart_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8">
      <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
      <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@600&display=swap" rel="stylesheet">
      <style>
        body {{
          background: transparent;
          font-family: 'Outfit', sans-serif;
          display: flex;
          justify-content: center;
          align-items: center;
          margin: 0;
          padding: 10px;
        }}
        .chart-card {{
          background: rgba(15, 23, 42, 0.82);
          border: none;
          border-radius: 16px;
          padding: 20px;
          width: 100%;
          max-width: 600px;
          box-shadow: 0 14px 32px -10px rgba(2, 6, 23, 0.75);
        }}
      </style>
    </head>
    <body>
      <div class="chart-card">
        <canvas id="scoreChart" height="230"></canvas>
      </div>

      <script>
        const ctx = document.getElementById('scoreChart').getContext('2d');
        const gradient = ctx.createLinearGradient(0, 0, 0, 230);
        gradient.addColorStop(0, 'rgba(249, 115, 22, 0.92)');
        gradient.addColorStop(1, 'rgba(251, 146, 60, 0.38)');

        new Chart(ctx, {{
          type: 'bar',
          data: {{
            labels: {json.dumps(labels)},
            datasets: [{{
              label: 'Average Score (out of 10)',
              data: {json.dumps(values)},
              backgroundColor: gradient,
              borderWidth: 0,
              borderRadius: 8
            }}]
          }},
          options: {{
            responsive: true,
            maintainAspectRatio: false,
            plugins: {{
              legend: {{
                labels: {{ color: '#fafaf9', font: {{ family: 'Outfit', size: 13 }} }}
              }}
            }},
            scales: {{
              y: {{
                min: 0,
                max: 10,
                grid: {{ color: 'rgba(250, 250, 249, 0.08)' }},
                ticks: {{ color: '#cbd5e1', font: {{ family: 'Outfit' }} }}
              }},
              x: {{
                grid: {{ display: false }},
                ticks: {{ color: '#fafaf9', font: {{ family: 'Outfit', size: 12, weight: '600' }} }}
              }}
            }}
          }}
        }});
      </script>
    </body>
    </html>
    """
    components.html(chart_html, height=290)
