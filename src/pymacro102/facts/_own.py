"""A table of the student in a function of `pm.facts`."""

from __future__ import annotations

import pandas as pd

from pymacro102._data import VARIABLES
from pymacro102.facts._ask import What
from pymacro102.models.relationship import _own


def own_table(data: object, country: str | None, whats: list[What], years: bool = True) -> pd.DataFrame:
    """The numbers of the student under the names of the topic. A table with one column of numbers needs no special name.
    years: False for a topic with one number for each country."""
    t = _own(data, country)
    if years and "year" not in t:
        raise ValueError(f"Your table needs a column year. It has: {', '.join(t.columns)}.")
    free = [c for c in t if c not in ("country", "code", "year")]
    if len(t.dropna(how="all", subset=free)) == 0:
        raise ValueError("Your table has no numbers.")
    if len(whats) == 1 and len(free) == 1:
        t = t.rename(columns={free[0]: whats[0].column})
    for w in whats:
        known = [w.column, w.name.replace(" ", "_"), w.short.replace(" ", "_")]
        found = next((c for c in known if c in t), None)
        if found is None:
            raise ValueError(f"Your table needs a column {w.column} for {w.name} ({w.unit}). It has: {', '.join(t.columns)}.")
        t = t.rename(columns={found: w.column})
        if not pd.api.types.is_numeric_dtype(t[w.column]):
            raise ValueError(f"The column {w.column} of your table has something that is not a number.")
        if w.kind in ("amount", "index") and (t[w.column] <= 0).any():
            raise ValueError(f"The column {w.column} has a number that is zero or below, and {w.name} is always above zero.")
    return t[["country", *(["year"] if "year" in t else []), *[w.column for w in whats]]].rename(columns={"year": "time"})


def small(t: pd.DataFrame, whats: list[What]) -> str:
    """A question about the unit: 5 percent is 5, and not 0.05."""
    for w in whats:
        v = t[w.column].dropna().abs()
        if w.unit.startswith("percent") and len(v) >= 3 and v.max() < 1 and (w.column not in VARIABLES or VARIABLES[w.column].never_small or v.max() < 0.3):
            return f"Check the unit: all your numbers of {w.name} are below 1. The library counts in percent, so 5 percent is 5, and not 0.05."
    return ""


__all__ = ["own_table", "small"]
