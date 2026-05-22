"""Run the War Room briefing and produce a PDF report.

Usage:
    python main.py [output.pdf]
"""

from __future__ import annotations

import sys

from briefing import render_pdf, run_briefing
from briefing.data import load_raw_briefing


def main() -> int:
    out_path = sys.argv[1] if len(sys.argv) > 1 else (
        "reports/briefing-2026-05-22.pdf"
    )

    print("Running /briefing procedure...")
    raw = load_raw_briefing()
    briefing = run_briefing(raw)

    print(f"  Briefing date    : {briefing.briefing_date}")
    print(f"  200DMA regime    : {briefing.regime}")
    print(f"  Market bias      : {briefing.bias} "
          f"({briefing.bull_count} bull / {briefing.bear_count} bear / "
          f"{briefing.neutral_count} neutral)")
    print(f"  Open positions   : {briefing.portfolio.open_positions}")
    print(f"  Portfolio value  : ${briefing.portfolio.current_value:,.0f}")
    print(f"  Unrealized PnL   : ${briefing.portfolio.unrealized_usd:,.0f} "
          f"({briefing.portfolio.unrealized_pct:+.1f}%)")
    print(f"  Recent sessions  : {len(briefing.sessions)}")
    print(f"  Predictions      : "
          + ", ".join(f"{p.status}" for p in briefing.predictions))

    path = render_pdf(briefing, out_path)
    print(f"\nPDF report written to: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
