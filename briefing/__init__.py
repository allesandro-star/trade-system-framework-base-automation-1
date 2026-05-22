"""War Room briefing engine.

Runs the `/briefing` procedure (market snapshot, position PnL update, recent
session recap, active prediction check) and renders the result to a PDF.
"""

from .builder import run_briefing
from .pdf_report import render_pdf

__all__ = ["run_briefing", "render_pdf"]
