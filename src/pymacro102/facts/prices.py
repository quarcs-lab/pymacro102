"""Prices and money."""

from __future__ import annotations

from pymacro102.facts._ask import What
from pymacro102.facts._files import File
from pymacro102.facts._lines import Lines

BLS = "U.S. Bureau of Labor Statistics, consumer prices, via FRED"
WDI = "World Bank, World Development Indicators, CC BY 4.0"
GID = "World Bank, World Development Indicators and Global Database of Inflation (Ha, Kose, and Ohnsorge)"
INFLATION = What("inflation", "inflation", "percent a year", (
    File("ch08/fig8-1.csv", {"inflation_cpi": "inflation"}, BLS, country="United States"),
    File("ch13/inflation_annual.csv", {"inflation": "inflation"}, WDI),
))  # fmt: skip


def inflation(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, data=None) -> Lines:
    """Inflation of consumer prices over the years."""
    return Lines("inflation", locals(), INFLATION, ["United States"], 1960, model='as_ad(country="Bolivia")', story="When was inflation high, and how long did it stay high?")

__all__ = ["inflation"]
