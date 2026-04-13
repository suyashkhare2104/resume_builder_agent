"""
Gradio: job description → Hugging Face LLM tailors hardcoded resume JSON → fixed-layout HTML download.
"""

from __future__ import annotations

import copy
import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any

import gradio as gr

from hf_client import hf_chat_completion
from resume_template import generate_resume_html

PROJECT_ROOT = Path(__file__).resolve().parent
BASE_RESUME_PATH = PROJECT_ROOT / "rishika_resume.json"


def _load_base_resume() -> dict[str, Any]:
    if not BASE_RESUME_PATH.is_file():
        raise FileNotFoundError(f"Missing base resume JSON: {BASE_RESUME_PATH}")
    with open(BASE_RESUME_PATH, encoding="utf-8") as f:
        return json.load(f)


def extract_json_object(text: str) -> dict[str, Any]:
    text = text.strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", text, re.I)
    if fence:
        text = fence.group(1).strip()
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end <= start:
        raise ValueError("Model output did not contain a JSON object.")
    return json.loads(text[start : end + 1])


def merge_tailored(llm: dict[str, Any], base: dict[str, Any]) -> dict[str, Any]:
    """Apply LLM fields onto the base resume; merge shallow dicts for contact/skills/links."""
    out = copy.deepcopy(base)
    if not isinstance(llm, dict):
        return out
    for k, v in llm.items():
        if v is None:
            continue
        if k in ("contact", "skills", "links") and isinstance(v, dict):
            nested = dict(out.get(k) or {})
            nested.update({ik: iv for ik, iv in v.items() if iv not in (None, "")})
            out[k] = nested
        elif k in base:
            out[k] = v
    return out


def tailor_resume_json(base: dict[str, Any], job_description: str) -> dict[str, Any]:
    schema_hint = json.dumps(base, indent=2, ensure_ascii=False)[:12000]

    system = (
        "You are an expert resume and ATS-aware editor. Return ONE JSON object only (no markdown, no commentary). "
        "STRUCTURE AND HEADERS (NON-NEGOTIABLE): Your output MUST be the same JSON shape as the input. "
        "Include every top-level key from the resume (e.g. name, title, contact, summary, experience, "
        "achievements, education, skills, links). Do not remove, rename, or omit any key or nested key "
        "(e.g. contact.phone, contact.email, skills.tools). Keep the same number of experience and education "
        "entries as in the input; each entry must keep the same object keys (role, company, duration, "
        "location, description, etc.). Section labels in data are fixed—only rewrite string values inside "
        "those fields, not the keys themselves. "
        "ATS AND KEYWORDS: Read the job description and naturally weave in the posting's important "
        "keywords—job titles, tools, technologies, methodologies, certifications, and soft skills—where "
        "they honestly reflect the candidate's work. Prefer exact phrases from the posting when truthful. "
        "Distribute keywords across summary, bullet descriptions, achievements, and skills so automated "
        "screening systems can match the resume to the role. Do not stuff keywords or claim skills or "
        "employers the candidate does not have. "
        "CONTENT RULES: Tailor summary and bullets for the role; you may reorder or tighten bullets. "
        "Do not invent employers, dates, degrees, or credentials. Keep factual timelines and organizations; "
        "rephrase wording only when it stays truthful."
    )

    user = (
        "Below is BASE_RESUME_JSON. Output a full JSON object with the IDENTICAL keys and nesting—no "
        "missing headers or sections. Optimize wording for the JOB_DESCRIPTION including ATS-relevant "
        "keywords from the posting.\n\n"
        f"BASE_RESUME_JSON:\n{schema_hint}\n\nJOB_DESCRIPTION:\n{job_description[:16000]}\n"
    )

    content = hf_chat_completion(
        [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=0.25,
    )
    try:
        raw = json.loads(content)
    except json.JSONDecodeError:
        raw = extract_json_object(content)
    if not isinstance(raw, dict):
        raise ValueError("Model returned non-object JSON.")
    return merge_tailored(raw, base)


def run_pipeline(job_description: str):
    jd = (job_description or "").strip()
    if not jd:
        return None, None, "**Paste a job description** (or responsibilities + requirements)."

    try:
        base = _load_base_resume()
        tailored = tailor_resume_json(base, jd)
        html = generate_resume_html(tailored)
    except (ValueError, FileNotFoundError) as e:
        return None, None, f"**Configuration or input error:** {e}"
    except Exception as e:
        return None, None, f"**Failed:** {e!s}"

    fd, path = tempfile.mkstemp(suffix=".html", prefix="resume_", text=True)
    os.close(fd)
    Path(path).write_text(html, encoding="utf-8")

    pdf_path = None
    pdf_note = ""
    try:
        from html_to_pdf import write_pdf_from_html

        fd_pdf, pdf_path = tempfile.mkstemp(suffix=".pdf", prefix="resume_")
        os.close(fd_pdf)
        write_pdf_from_html(html, pdf_path)
        pdf_note = " PDF includes **clickable** Behance/LinkedIn links."
    except ImportError:
        pdf_note = " Install PDF extras for a linked PDF: `uv sync --extra pdf` and `uv run playwright install chromium`."
    except Exception as e:
        pdf_note = f" PDF export skipped ({e!s})."
        if pdf_path:
            try:
                os.unlink(pdf_path)
            except OSError:
                pass
            pdf_path = None

    status = (
        "**Done.** Download HTML (and PDF if shown). "
        "Chromium-based PDF keeps hyperlinks; OS print-to-PDF often does not."
        + pdf_note
    )
    return path, pdf_path, status


def build_ui():
    with gr.Blocks(
        title="Resume tailor (Hugging Face → HTML)",
        theme=gr.themes.Soft(),
    ) as demo:
        gr.Markdown(
            "## Resume tailored to a job — **Hugging Face** + fixed HTML\n\n"
            "The resume source is **hardcoded** from `rishika_resume.json`. "
            "Paste a **job description**; the app calls the **Hugging Face Inference API** "
            "(chat completion) to rewrite the JSON, then renders a **single polished HTML layout** "
            "(no npm themes).\n\n"
            "**On Hugging Face Spaces:** set **Secrets** — `HF_LLM_MODEL` (or `HF_MODEL`), "
            "`HF_TOKEN` (or `HUGGINGFACE_HUB_TOKEN`) with inference access. "
            "Optional: `HF_MAX_TOKENS`, `HF_REQUEST_TIMEOUT`."
        )
        jd = gr.Textbox(
            label="Job description",
            lines=16,
            placeholder="Paste the full posting: role summary, responsibilities, requirements, tools, etc.",
        )
        go = gr.Button("Generate tailored resume (HTML + PDF)", variant="primary")
        status = gr.Markdown()
        out = gr.File(label="Download HTML")
        out_pdf = gr.File(label="Download PDF (clickable links, if Playwright installed)")

        go.click(fn=run_pipeline, inputs=[jd], outputs=[out, out_pdf, status])

    return demo


if __name__ == "__main__":
    build_ui().launch()
