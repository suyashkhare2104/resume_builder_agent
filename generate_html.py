#!/usr/bin/env python3
"""CLI: load rishika_resume.json and write resume.html using the shared template."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from resume_template import generate_resume_html, load_resume_json

ROOT = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(description="Build resume.html from rishika_resume.json")
    parser.add_argument(
        "--pdf",
        action="store_true",
        help="Also write resume.pdf with clickable links (requires: uv sync --extra pdf; playwright install chromium)",
    )
    args = parser.parse_args()

    data = load_resume_json(str(ROOT / "rishika_resume.json"))
    html = generate_resume_html(data)
    out = ROOT / "resume.html"
    out.write_text(html, encoding="utf-8")
    print(f"Wrote {out}")

    if args.pdf:
        try:
            from html_to_pdf import write_pdf_from_html
        except ImportError:
            print(
                "Install PDF support: uv sync --extra pdf && uv run playwright install chromium",
                file=sys.stderr,
            )
            sys.exit(1)
        pdf_out = ROOT / "resume.pdf"
        write_pdf_from_html(html, pdf_out)
        print(f"Wrote {pdf_out}")


if __name__ == "__main__":
    main()
