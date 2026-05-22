#!/usr/bin/env python3
"""Render a War Room session report HTML into PDF via WeasyPrint.

Usage:  python3 build.py War_Room_Sesi_009_2026-05-22.html
        python3 build.py            # builds every *.html in this directory
"""
import sys
from pathlib import Path

from weasyprint import HTML

HERE = Path(__file__).resolve().parent


def build(html_path: Path) -> Path:
    pdf_path = html_path.with_suffix(".pdf")
    HTML(filename=str(html_path)).write_pdf(str(pdf_path))
    print(f"built {pdf_path.name}  ({pdf_path.stat().st_size:,} bytes)")
    return pdf_path


def main() -> None:
    targets = (
        [HERE / a for a in sys.argv[1:]]
        if len(sys.argv) > 1
        else sorted(HERE.glob("*.html"))
    )
    if not targets:
        sys.exit("no HTML report found to build")
    for t in targets:
        build(t)


if __name__ == "__main__":
    main()
