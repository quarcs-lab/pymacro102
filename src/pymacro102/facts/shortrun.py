"""Output in the short run."""

from __future__ import annotations

from pymacro102.facts._ask import What
from pymacro102.facts._files import File
from pymacro102.facts._points import Points

OKUN_US = File("ch09/fig9-8.csv", {"short_run_output": "short_run_output", "cyclical_unemployment": "cyclical_unemployment", "unrate": "unemployment"}, "U.S. Bureau of Labor Statistics and Congressional Budget Office, via FRED", country="United States")
PANEL = File("ch09/short_run_panel.csv", {"output_gap": "short_run_output", "unemployment": "unemployment", "inflation": "inflation"}, "OECD, Economic Outlook")
SHORT_RUN_OUTPUT = What("short_run_output", "short-run output", "percent of potential GDP", (OKUN_US, PANEL))
UNEMPLOYMENT = What("unemployment", "unemployment", "percent of the labor force", (OKUN_US, PANEL))


def short_run_output_and_unemployment(countries=None, *, country=None, start=None, end=None, year=None, form="level", data=None) -> Points:
    """Short-run output and unemployment, one point for each year."""
    return Points("short_run_output_and_unemployment", locals(), SHORT_RUN_OUTPUT, UNEMPLOYMENT, usual_country="United States", start=1960, model='okun_law(country="Bolivia")', story="In which years is unemployment high, and is output low in the same years?")

__all__ = ["short_run_output_and_unemployment"]
