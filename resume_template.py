"""
Single fixed HTML layout for the Rishika-style resume JSON (no external theme libraries).
All dynamic text is HTML-escaped.
"""

from __future__ import annotations

import html
import json
from typing import Any


def _e(s: Any) -> str:
    return html.escape("" if s is None else str(s), quote=True)


def generate_resume_html(data: dict[str, Any]) -> str:
    """Build a complete HTML document from the resume dict."""
    name = _e(data.get("name"))
    title = _e(data.get("title"))
    c = data.get("contact") or {}
    email = _e(c.get("email"))
    phone = _e(c.get("phone"))
    loc = _e(c.get("location"))
    summary = _e(data.get("summary"))

    links = data.get("links") or {}
    beh = links.get("behance") or ""
    li = links.get("linkedin") or ""

    exp_blocks: list[str] = []
    for job in data.get("experience") or []:
        if not isinstance(job, dict):
            continue
        role = _e(job.get("role"))
        company = _e(job.get("company"))
        duration = _e(job.get("duration"))
        jloc = _e(job.get("location"))
        desc = job.get("description") or []
        bullets = ""
        if isinstance(desc, list):
            for item in desc:
                bullets += f"<li>{_e(item)}</li>"
        elif isinstance(desc, str):
            bullets = f"<li>{_e(desc)}</li>"
        exp_blocks.append(
            f"""
 <article class="job">
              <div class="job-head">
                <div>
                  <h3 class="job-title">{role}</h3>
                  <p class="job-company">{company}</p>
                </div>
                <div class="job-meta">
                  <span class="pill">{duration}</span>
                  <span class="pill muted">{jloc}</span>
                </div>
              </div>
              <ul class="bullets">{bullets}</ul>
            </article>
            """
        )

    edu_blocks: list[str] = []
    for edu in data.get("education") or []:
        if not isinstance(edu, dict):
            continue
        edu_blocks.append(
            f"""
            <div class="edu-row">
              <div>
                <strong>{_e(edu.get("degree"))}</strong>
                <div class="muted">{_e(edu.get("institution"))}</div>
              </div>
              <div class="edu-meta">
                <span>{_e(edu.get("duration"))}</span>
                <span class="muted">{_e(edu.get("location"))}</span>
              </div>
            </div>
            """
        )

    ach_items = ""
    for a in data.get("achievements") or []:
        ach_items += f"<li>{_e(a)}</li>"

    skills = data.get("skills") or {}
    tool_pills = _skill_pills(skills.get("tools"))
    design_pills = _skill_pills(skills.get("design"))
    soft_pills = _skill_pills(skills.get("soft"))

    link_row = ""
    if beh:
        link_row += f'<a class="link-btn" href="{html.escape(beh, quote=True)}" target="_blank" rel="noopener">Behance</a>'
    if li:
        link_row += f'<a class="link-btn" href="{html.escape(li, quote=True)}" target="_blank" rel="noopener">LinkedIn</a>'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{name} — Resume</title>
  <style>
    :root {{
      --ink: #0f172a;
      --muted: #64748b;
      --accent: #0d9488;
      --accent-2: #115e59;
      --surface: #f8fafc;
      --card: #ffffff;
      --border: #e2e8f0;
      --shadow: 0 12px 40px rgba(15, 23, 42, 0.08);
      --radius: 14px;
      --font: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: var(--font);
      color: var(--ink);
      background: linear-gradient(165deg, #ecfeff 0%, #f1f5f9 42%, #f8fafc 100%);
      line-height: 1.55;
      -webkit-font-smoothing: antialiased;
    }}
    .page {{
      max-width: 900px;
      margin: 0 auto;
      padding: 2.5rem 1.5rem 3rem;
    }}
    header.hero {{
      background: linear-gradient(135deg, var(--accent-2) 0%, var(--accent) 55%, #14b8a6 100%);
      color: #ecfeff;
      border-radius: var(--radius);
      padding: 2rem 2.25rem;
      box-shadow: var(--shadow);
      position: relative;
      overflow: hidden;
    }}
    header.hero::after {{
      content: "";
      position: absolute;
      inset: -40% 55% auto -20%;
      height: 180%;
      background: radial-gradient(circle, rgba(255,255,255,0.18) 0%, transparent 65%);
      pointer-events: none;
    }}
    .hero-inner {{ position: relative; z-index: 1; }}
    h1 {{
      margin: 0 0 0.35rem;
      font-size: clamp(1.85rem, 4vw, 2.35rem);
      font-weight: 750;
      letter-spacing: -0.03em;
    }}
    .hero .tagline {{
      margin: 0 0 1.1rem;
      font-size: 1.1rem;
      font-weight: 500;
      opacity: 0.95;
    }}
    .contact-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 0.65rem 1.25rem;
      font-size: 0.95rem;
      opacity: 0.92;
    }}
    .contact-row span::before {{
      content: "·";
      margin: 0 0.5rem 0 0;
      opacity: 0.5;
    }}
    .contact-row span:first-child::before {{ content: ""; margin: 0; }}

    main {{
      margin-top: 1.75rem;
      display: grid;
      gap: 1.5rem;
    }}
    section.card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 1.35rem 1.5rem;
      box-shadow: 0 4px 24px rgba(15, 23, 42, 0.04);
    }}
    .section-label {{
      margin: 0 0 1rem;
      font-size: 0.72rem;
      font-weight: 700;
      letter-spacing: 0.14em;
      text-transform: uppercase;
      color: var(--accent-2);
      display: flex;
      align-items: center;
      gap: 0.6rem;
    }}
    .section-label::after {{
      content: "";
      flex: 1;
      height: 1px;
      background: linear-gradient(90deg, var(--border), transparent);
    }}
    .summary {{
      font-size: 1.02rem;
      color: #334155;
      margin: 0;
    }}

    .job {{
      padding: 1.1rem 0;
      border-bottom: 1px solid var(--border);
    }}
    .job:last-child {{ border-bottom: none; padding-bottom: 0; }}
    .job:first-child {{ padding-top: 0; }}
    .job-head {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 0.75rem;
      align-items: flex-start;
    }}
    .job-title {{
      margin: 0;
      font-size: 1.08rem;
      font-weight: 700;
      color: var(--ink);
    }}
    .job-company {{
      margin: 0.2rem 0 0;
      color: var(--accent-2);
      font-weight: 600;
      font-size: 0.98rem;
    }}
    .job-meta {{
      display: flex;
      flex-wrap: wrap;
      gap: 0.4rem;
      justify-content: flex-end;
    }}
    .pill {{
      display: inline-block;
      font-size: 0.78rem;
      font-weight: 600;
      padding: 0.28rem 0.65rem;
      border-radius: 999px;
      background: #ecfeff;
      color: var(--accent-2);
      border: 1px solid #99f6e4;
    }}
    .pill.muted {{
      background: var(--surface);
      color: var(--muted);
      border-color: var(--border);
    }}
    ul.bullets {{
      margin: 0.75rem 0 0;
      padding-left: 1.15rem;
      color: #475569;
    }}
    ul.bullets li {{ margin: 0.35rem 0; }}

    .edu-row {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 0.5rem 1rem;
      padding: 0.75rem 0;
      border-bottom: 1px solid var(--border);
    }}
    .edu-row:last-child {{ border-bottom: none; }}
    .edu-meta {{
      text-align: right;
      font-size: 0.9rem;
      color: var(--muted);
      display: flex;
      flex-direction: column;
      gap: 0.15rem;
    }}

    .skill-grid {{
      display: grid;
      gap: 1rem;
    }}
    .skill-group h4 {{
      margin: 0 0 0.5rem;
      font-size: 0.82rem;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--muted);
    }}
    .pills {{
      display: flex;
      flex-wrap: wrap;
      gap: 0.45rem;
    }}
    .skill-pill {{
      font-size: 0.8rem;
      padding: 0.35rem 0.65rem;
      border-radius: 8px;
      background: var(--surface);
      border: 1px solid var(--border);
      color: #334155;
    }}

    .achievements ul {{
      margin: 0;
      padding-left: 1.15rem;
      color: #475569;
    }}
    .muted {{ color: var(--muted); }}

    .links-bar {{
      display: flex;
      flex-wrap: wrap;
      gap: 0.6rem;
    }}
    .link-btn {{
      display: inline-flex;
      align-items: center;
      padding: 0.5rem 1rem;
      border-radius: 10px;
      font-size: 0.88rem;
      font-weight: 600;
      text-decoration: none;
      background: var(--ink);
      color: #f8fafc;
      border: none;
    }}
    .link-btn:hover {{ opacity: 0.9; }}

    @media print {{
      body {{ background: #fff; }}
      .page {{ padding: 0; max-width: 100%; }}
      /* Block layout fragments across pages more predictably than grid for Chromium PDF. */
      main {{ display: block; }}
      header.hero {{
        box-shadow: none;
        -webkit-print-color-adjust: exact;
        print-color-adjust: exact;
        break-inside: avoid;
      }}
      section.card {{
        box-shadow: none;
        break-inside: auto;
        page-break-inside: auto;
      }}
      .section-label {{
        break-after: avoid;
        page-break-after: avoid;
      }}
      .job {{
        break-inside: auto;
        page-break-inside: auto;
      }}
      .job-head {{
        break-inside: avoid;
        page-break-after: avoid;
      }}
      ul.bullets {{
        orphans: 2;
        widows: 2;
      }}
      ul.bullets li {{
        break-inside: avoid;
        page-break-inside: avoid;
      }}
      .skill-group {{
        break-inside: auto;
        page-break-inside: auto;
      }}
    }}
  </style>
</head>
<body>
  <div class="page">
    <header class="hero">
      <div class="hero-inner">
        <h1>{name}</h1>
        <p class="tagline">{title}</p>
        <div class="contact-row">
          <span>{email}</span>
          <span>{phone}</span>
          <span>{loc}</span>
        </div>
      </div>
    </header>

    <main>
      <section class="card">
        <h2 class="section-label">Profile</h2>
        <p class="summary">{summary}</p>
      </section>

      <section class="card">
        <h2 class="section-label">Experience</h2>
        {''.join(exp_blocks)}
      </section>

      <section class="card">
        <h2 class="section-label">Education</h2>
        {''.join(edu_blocks)}
      </section>

      <section class="card">
        <h2 class="section-label">Skills</h2>
        <div class="skill-grid">
          <div class="skill-group">
            <h4>Tools</h4>
            <div class="pills">{tool_pills}</div>
          </div>
          <div class="skill-group">
            <h4>Design &amp; delivery</h4>
            <div class="pills">{design_pills}</div>
          </div>
          <div class="skill-group">
            <h4>Professional</h4>
            <div class="pills">{soft_pills}</div>
          </div>
        </div>
      </section>

      <section class="card achievements">
        <h2 class="section-label">Achievements</h2>
        <ul>{ach_items}</ul>
      </section>

      <section class="card">
        <h2 class="section-label">Links</h2>
        <div class="links-bar">{link_row}</div>
      </section>
    </main>
  </div>
</body>
</html>
"""


def _skill_pills(items: Any) -> str:
    if not items:
        return '<span class="skill-pill muted">—</span>'
    if not isinstance(items, list):
        return f'<span class="skill-pill">{_e(items)}</span>'
    return "".join(f'<span class="skill-pill">{_e(x)}</span>' for x in items)


def load_resume_json(path: str) -> dict[str, Any]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)
