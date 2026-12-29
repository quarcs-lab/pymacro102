"""Lines and bars over the years for a data analysis: one country from a list, and other lines that stay.

Everything that depends on the country is calculated in Python and written once in the page, also the sentence.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from pymacro102._draw import Drawing
from pymacro102._live import NAME, Graph, if_positive, pick, words
from pymacro102._look import BLUE, axis
from pymacro102._words import clean, show, the
from pymacro102.models.realdata import World
from pymacro102.models.truedata import numbers

ZERO = {"zerolinewidth": 1.6}


class Years(World):
    """The numbers of a data analysis that can have a slider."""

    meaning = {
        "me": "the country with a name",
        "smooth": "how smooth the trend is",
        "left_out": "last years that are left out",
    }  # fmt: skip
    arguments: dict[str, str] = {}
    shown: dict[str, tuple] = {}
    reach: dict[str, tuple[float, float]] = {}
    parts = ()
    positive = ("smooth",)
    whole = ("left_out",)


def paper(me: str, names: list[str], letters: dict[str, float] | None = None, label: str = "Find a country") -> tuple[Drawing, dict]:
    """An empty graph with a list of countries. The letters are the numbers with a slider."""
    here = {i: float(n) for n, i in enumerate(names)}
    rows = [f"{i} = {v}" for i, v in ({"me": here[me]} | (letters or {})).items()]
    model = Years("\n".join([*rows, "zero = 0 × me"]), me)
    places = {"label": label, "stays": True, "list": [{"name": i, "the": the(i), "numbers": {"me": here[i]}} for i in sorted(names)]}
    return Drawing(model), places


@dataclass
class Line:
    """One line. `of` has the values of each country, or it is one series that stays when the country changes."""

    name: object
    of: dict[str, pd.Series] | pd.Series
    color: str = BLUE
    kind: str = "line"  # or "bar"
    dash: str | None = None
    width: float = 2.6
    key: str = field(default="")

    @property
    def stays(self) -> bool:
        return isinstance(self.of, pd.Series)


def ratio_ticks(low: float, high: float, money: bool = False) -> tuple[list[float], list[str]]:
    """Round numbers for a ratio scale, between low and high: 500, 1,000, 2,000, 5,000. Their places are powers of two."""
    wide = math.log10(high / low)
    steps = (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8) if wide < 0.35 else (1, 1.5, 2, 3, 5, 7) if wide < 0.8 else (1, 2, 5) if wide < 2.4 else (1,)
    found = [clean(f * 10.0**p) for p in range(math.floor(math.log10(low)) - 1, math.ceil(math.log10(high)) + 1) for f in steps]
    found = [v for v in found if low * 0.999 <= v <= high * 1.001]
    if len(found) > 8:
        found = found[:: math.ceil(len(found) / 8)]
    return [round(math.log2(v), 4) for v in found], [("$" if money else "") + show(v) for v in found]


def lines_over_years(
    me: str, names: list[str], lines: list[Line], said: dict[str, str], *, title: object, axis_title: str, unit: str, still: str, source: str,
    ratio: bool = False, money: bool = False, least: float = 0, subtitle: str = "", height: int = 440, narrow: bool = False,
) -> Graph:  # fmt: skip
    """said: the sentence of each country. unit: what follows a number, such as " percent". least: the axis reaches at least this number.
    narrow: the years of each country, and not the same years for all."""
    d, places = paper(me, names)
    here = d.now("me")
    every = [s for x in lines for s in ([x.of] if x.stays else x.of.values())]
    years = list(range(min(int(s.index[0]) for s in every if len(s)), max(int(s.index[-1]) for s in every if len(s)) + 1))
    tops, bottoms, firsts = [], [], []
    for i in names:
        mine = [x.of if x.stays else x.of[i] for x in lines]
        flat = pd.concat([s for s in mine if len(s)]).dropna()
        tops.append(float(flat.max()))
        bottoms.append(float(flat.min()))
        firsts.append(min(int(s.index[0]) for s in mine if len(s)) if narrow else years[0])
    begin = min(firsts)
    years = [y for y in years if y >= begin]

    def values(s: pd.Series) -> list:
        return numbers(s.reindex(years))

    def places_of(s: pd.Series) -> list:
        return numbers(np.log2(s.reindex(years)), 5) if ratio else values(s)

    front = "$" if money else ""
    for n, x in enumerate(lines):
        y = places_of(x.of) if x.stays else pick(here, d.table(f"line {n}", [places_of(x.of[i]) for i in names]))
        real = ({"customdata": values(x.of) if x.stays else pick(here, d.table(f"value {n}", [values(x.of[i]) for i in names]))}) if ratio else {}
        number = "%{customdata:,.4~g}" if ratio else "%{y:,.3~g}"
        who = words("<b>", NAME, "</b>, ") if not x.stays else ""
        told = words(who, "%{x}<br>", x.name, f": {front}{number}{unit}")
        seen = True if x.stays or all(len(x.of[i]) for i in names) else if_positive(pick(here, d.table(f"seen {n}", [int(len(x.of[i]) > 0) for i in names])), True, False)
        if x.kind == "bar":
            d.data.append({"type": "bar", "x": years, "y": y, "marker": {"color": x.color, "opacity": 0.75}, "hovertemplate": words(told, "<extra></extra>"), "visible": seen, **real})
        else:
            d.line(years, y, x.color, told, width=x.width, dash=x.dash, visible=seen, **real)
        d.legend.append({"mark": "bar" if x.kind == "bar" else {"dash": "dash", "dot": "dots"}.get(x.dash or "", "line"), "text": words(x.name), "color": x.color, "traces": [n]})
    if ratio:
        room = [0.06 * math.log2(a / b) + 0.03 for a, b in zip(tops, bottoms, strict=True)]
        low = [math.log2(b) - r for b, r in zip(bottoms, room, strict=True)]
        high = [math.log2(a) + r for a, r in zip(tops, room, strict=True)]
        ticks = [ratio_ticks(2**a, 2**b, money) for a, b in zip(low, high, strict=True)]
        more = {"tickvals": pick(here, d.table("places", [t[0] for t in ticks])), "ticktext": pick(here, d.table("names", [t[1] for t in ticks])), "zeroline": False}
    else:
        low, high = [1.1 * min(0.0, b) for b in bottoms], [max(least, 1.08 * a, 0.02 * abs(b)) for a, b in zip(tops, bottoms, strict=True)]
        more = ZERO
    ends = [pick(here, d.table(i, [clean(float(f"{v:.5g}")) for v in one])) for i, one in (("low", low), ("high", high))]
    start = pick(here, d.table("first year", [f - 1 for f in firsts])) if narrow else years[0] - 1
    d.layout["xaxis"] = axis("Year", range=[start, years[-1] + 1], zeroline=False)
    d.layout["yaxis"] = axis(axis_title, range=ends, **more)
    d.layout["barmode"] = "overlay"
    d.layout["margin"] |= {"r": 24}
    d.source = source
    first = pick(here, d.table("said", [said[i] for i in names]))
    return d.finish(title, d.story([], [], still, [], words(first)), [], [], subtitle, places=places, height=height)


__all__ = ["ZERO", "Line", "Years", "lines_over_years", "paper", "ratio_ticks"]
