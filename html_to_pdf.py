"""
Render HTML to PDF with **clickable hyperlinks** using headless Chromium (Playwright).

Browser print dialogs and some OS “Save as PDF” paths drop or mishandle links; Chromium’s
``page.pdf()`` keeps ``<a href="...">`` annotations in the PDF.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any


def write_pdf_from_html(
    html: str,
    pdf_path: str | Path,
    *,
    format_: str = "A4",
    print_background: bool = True,
    margin_mm: dict[str, str] | None = None,
) -> None:
    """Write *html* to *pdf_path* using Playwright’s Chromium backend."""
    from playwright.sync_api import sync_playwright

    pdf_path = Path(pdf_path)
    margin = margin_mm or {
        "top": "12mm",
        "right": "12mm",
        "bottom": "12mm",
        "left": "12mm",
    }
    pdf_kwargs: dict[str, Any] = {
        "path": str(pdf_path),
        "format": format_,
        "print_background": print_background,
        "margin": margin,
    }

    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            page = browser.new_page()
            page.set_content(html, wait_until="load", timeout=120_000)
            page.pdf(**pdf_kwargs)
        finally:
            browser.close()


def main() -> None:
    import argparse
    import sys

    parser = argparse.ArgumentParser(
        description="Convert HTML file to PDF with preserved hyperlinks (Playwright/Chromium)."
    )
    parser.add_argument("input_html", type=Path, help="Path to .html file")
    parser.add_argument(
        "output_pdf",
        type=Path,
        nargs="?",
        help="Output .pdf path (default: same basename as input)",
    )
    args = parser.parse_args()
    if not args.input_html.is_file():
        print(f"Not found: {args.input_html}", file=sys.stderr)
        sys.exit(1)
    out = args.output_pdf
    if out is None:
        out = args.input_html.with_suffix(".pdf")
    html = args.input_html.read_text(encoding="utf-8")
    write_pdf_from_html(html, out)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
