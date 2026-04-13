---
title: Resume tailor (Hugging Face)
colorFrom: teal
colorTo: slate
sdk: gradio
sdk_version: 5.50.0
app_file: app.py
pinned: false
license: mit
---

# Resume tailor — Hugging Face LLM + fixed HTML

1. **Source resume** is **`rishika_resume.json`** (hardcoded path in `app.py`).
2. You paste a **job description** in the UI.
3. The app calls the **Hugging Face Inference API** (`InferenceClient.chat_completion`) to produce an updated JSON with the same schema.
4. **`resume_template.py`** renders a **single, styled HTML** file (no npm / JSON Resume themes).

## Deploy on Hugging Face Spaces

1. Create a **Gradio** Space and push this repo (or duplicate files). The README frontmatter above matches the Space config (`app_file: app.py`, `sdk: gradio`).
2. Under **Space settings → Secrets and variables → Secrets**, add:
   - **`HF_LLM_MODEL`** or **`HF_MODEL`** — model id your Space can use for chat completions on the Inference API.
   - **`HF_TOKEN`** or **`HUGGINGFACE_HUB_TOKEN`** — a token with **Inference** permission ([tokens](https://huggingface.co/settings/tokens)).
3. Optional secrets: **`HF_MAX_TOKENS`**, **`HF_REQUEST_TIMEOUT`**.
4. Ensure **`requirements.txt`** is committed (see below). Default export **does not** include Playwright so the Space builds on the standard image; **PDF download** in the UI will only work if you add a custom environment with Chromium (e.g. Docker Space + Playwright) or generate PDFs locally.

## PDF with clickable links (local / custom Space)

macOS/Windows **Print → Save as PDF** often drops link annotations. **Playwright + Chromium** preserves `href` in the PDF:

```bash
uv sync --extra pdf
uv run playwright install chromium
uv run python generate_html.py --pdf
# or: uv run python html_to_pdf.py resume.html out.pdf
```

## Configure Hugging Face (local)

For local runs, a **`.env`** file in the project root is loaded automatically (shell variables still win if already set).

| Variable | Required | Description |
|----------|----------|-------------|
| `HF_LLM_MODEL` or `HF_MODEL` | **Yes** | Model id for chat on the Inference API. |
| `HF_TOKEN` or `HUGGINGFACE_HUB_TOKEN` | **Yes** | Token with inference access. |
| `HF_MAX_TOKENS` | No | Default `8192`. |
| `HF_REQUEST_TIMEOUT` | No | Seconds (default `300`). |

See [Inference API](https://huggingface.co/docs/huggingface_hub/guides/inference).

## Run locally

```bash
uv sync
export HF_LLM_MODEL="your-org/your-instruct-model"
export HF_TOKEN="hf_..."
uv run python app.py
```

```bash
uv run python generate_html.py
```

## Refresh `requirements.txt`

For Spaces, use dependencies **without** the `pdf` extra unless you customize the runtime:

```bash
uv lock
uv export --format requirements-txt --no-hashes -o requirements.txt
```

To include Playwright in the export (custom Docker Space only):

```bash
uv export --extra pdf --format requirements-txt --no-hashes -o requirements.txt
```
