"""
Hugging Face Inference API — chat completions for resume JSON tailoring.

Uses ``InferenceClient.chat_completion`` (serverless or your chosen provider).
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from huggingface_hub import InferenceClient


def _load_dotenv() -> None:
    """Load ``PROJECT_ROOT/.env`` into the process env (does not override existing vars)."""
    path = Path(__file__).resolve().parent / ".env"
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].strip()
        if "=" not in line:
            continue
        key, _, val = line.partition("=")
        key = key.strip()
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
            val = val[1:-1]
        if key and key not in os.environ:
            os.environ[key] = val


_load_dotenv()


def hf_chat_completion(
    messages: list[dict[str, str]],
    *,
    temperature: float = 0.25,
    max_tokens: int | None = None,
) -> str:
    """
    Run a chat completion; returns assistant message text.

    Env:
      HF_LLM_MODEL (or HF_MODEL): Hugging Face model id for chat (required).
      HF_TOKEN (or HUGGINGFACE_HUB_TOKEN): API token with inference access (required).
      HF_MAX_TOKENS: default max new tokens (default 8192).
      HF_REQUEST_TIMEOUT: client timeout in seconds (default 300).
    """
    model = (
        (os.environ.get("HF_LLM_MODEL") or os.environ.get("HF_MODEL") or "")
        .strip()
    )
    if not model:
        raise ValueError(
            "Missing HF_LLM_MODEL (or HF_MODEL). "
            "Set a model id your account can run via Inference API chat "
            "(see https://huggingface.co/docs/huggingface_hub/guides/inference)."
        )

    token = (
        (os.environ.get("HF_TOKEN") or "").strip()
        or (os.environ.get("HUGGINGFACE_HUB_TOKEN") or "").strip()
    )
    if not token:
        raise ValueError(
            "Missing HF_TOKEN (or HUGGINGFACE_HUB_TOKEN). "
            "Create a token at https://huggingface.co/settings/tokens "
            "with permission to call the Inference API."
        )

    timeout = float(os.environ.get("HF_REQUEST_TIMEOUT", "300"))
    mt = max_tokens
    if mt is None:
        mt = int(os.environ.get("HF_MAX_TOKENS", "8192"))

    client = InferenceClient(model=model, token=token, timeout=timeout)
    out = client.chat_completion(
        messages=messages,
        temperature=temperature,
        max_tokens=mt,
    )
    return _message_content(out)


def _message_content(out: Any) -> str:
    choices = getattr(out, "choices", None)
    if not choices:
        raise RuntimeError(f"Unexpected HF response (no choices): {out!r}")
    msg = getattr(choices[0], "message", None) or {}
    if isinstance(msg, dict):
        content = msg.get("content")
    else:
        content = getattr(msg, "content", None)
    if not content:
        raise RuntimeError(f"Unexpected HF response (no content): {out!r}")
    if isinstance(content, list):
        parts: list[str] = []
        for c in content:
            if isinstance(c, dict) and c.get("type") == "text":
                parts.append(str(c.get("text", "")))
            elif hasattr(c, "text"):
                parts.append(str(getattr(c, "text", "")))
        content = "".join(parts)
    return str(content).strip()
