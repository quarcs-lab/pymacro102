"""Lines that also say what a reader has to be careful with. The parts on prices, the short run, the government, and the world economy use them."""

from __future__ import annotations

import re
from collections.abc import Callable

import numpy as np
import pandas as pd

from pymacro102._facts import match, world
from pymacro102._groups import members
from pymacro102._live import Graph
from pymacro102._words import the
from pymacro102.facts._ask import WORDS_OF_FORM, year_of
from pymacro102.facts._core import once
from pymacro102.facts._lines import Lines
from pymacro102.facts._points import Points

WEO_LAST = "The numbers of the last years can be estimates."
EURO_AREA = ("euro area", "the euro area", "eurozone", "euro")


def names_of(typed: dict) -> tuple[list[str], bool]:
    """The countries that the student typed by their names, and whether a group is there too."""
    asked = typed.get("countries")
    asked = [] if asked is None else [asked] if isinstance(asked, str) else list(asked) if isinstance(asked, (list, tuple, set)) else []
    asked += [] if typed.get("country") is None else [typed["country"]]
    words = [i for i in asked if isinstance(i, str)]
    alone = typed.get("countries")
    groups = [i for i in words if members(i) is not None and (i is alone or match(i, world()) is None)]  # "euro area" alone is the group, and in a list it is the whole area
    return [k for i in words if i not in groups and (k := match(i, world())) is not None], bool(groups)


def asked_of(story: str, typed: dict) -> str:
    """The question below a graph. A graph of changes does not show who lends, or who has a surplus, so it gets a question about changes."""
    if form_typed(typed) != "change":
        return story
    return "In which years did it move the most, and in which direction?" if typed.get("year") is None else "Where did it move the most, and in which direction?"


def form_typed(typed: dict) -> str:
    word = " ".join(str(typed.get("form") or "level").lower().replace("_", " ").split())
    return WORDS_OF_FORM.get(word, word)


def whole_area(typed: dict) -> dict:
    """The text "euro area" as one economy, for topics that have one number for the whole area, such as the rate of its central bank."""
    text = typed.get("countries")
    return typed | {"countries": ["Euro area"]} if isinstance(text, str) and " ".join(text.lower().split()) in EURO_AREA and typed.get("by") is None and typed.get("data") is None else typed


class Careful(Lines):
    """Lines that leave out numbers which nobody can believe, and say it."""

    def __init__(self, function: str, typed: dict, *args: object, out: dict[str, str] | None = None, tell: Callable[[Lines], str] | None = None, **more: object):
        """out: countries without a place in the graph, and why. tell: what this call has to say, when the numbers are known."""
        self.out, self.tell, self.gone = (out or {}) if typed.get("data") is None else {}, tell, []
        named, group = names_of(typed)
        if named and not group and all(i in self.out for i in named):
            raise ValueError(self.out[named[0]])
        if typed.get("year") is not None:  # the functions have a question of their own for the bars
            more.setdefault("story_year", more.get("story", ""))
        super().__init__(function, typed, *args, **more)

    def _read(self, table: pd.DataFrame, start: object, end: object, as_book: bool) -> None:
        if self.out:
            self.gone = [i for i in self.out if i in self.people.names and i in set(table.country) or i in self.people.asked]
            table = table[~table.country.isin(list(self.out))]
        super()._read(table, start, end, as_book)
        self.missing = [i for i in self.missing if i not in self.gone]

    def _ends(self, wide: pd.DataFrame, start: object, end: object) -> tuple:
        """The start "2008-06" is inside a quarter, and this quarter belongs to the period."""
        a, b = super()._ends(wide, start, end)
        return (a.to_period("Q").start_time if self.dated and self.step == 4 and isinstance(a, pd.Timestamp) else a), b

    def _number(self, v: float) -> str:
        return re.sub(r"^(−?)1 points$", r"\g<1>1 point", super()._number(v))

    @property
    def _back(self) -> str:
        return " points" if self.what.unit == "percentage points" and self.form == "level" else super()._back

    def _said(self) -> str:
        text = super()._said()
        if self.own:
            return text
        if self._last_year < 2022:
            text = " ".join(text.replace(WEO_LAST, "").split())
        if self.by == "decade" and self.projection and self.typed.get("end") and year_of("end", self.typed["end"]) < self.projection[0]:
            text = " ".join(re.sub(r"Numbers for \d{4} and later years are projections \([^)]*\)\.", "", text).split())
        more = [*(self.out[i] for i in self.gone), self.tell(self) if self.tell else ""]
        return once(text, *more)


class Cloud(Points):
    """Points with every slope of the text in the unit of its first sentence."""

    def _said(self) -> str:
        text, fit = super()._said(), self.fit
        k, _ = self._heaviest(fit)
        step, by = self.x.step(self.points.x)
        if self.x.log or self.y.log or step == 1:
            return text
        a, b = (self._effect(v, step) for v in (fit.without[k], fit.slope))
        lost = f"without {the(str(self.points.index[k]))}"
        return re.sub(r"without [^,]+, the slope would be \S+ and not \S+\.", lambda _: f"{lost}, the difference for {by} would be {self.y.size(a)} and not {self.y.size(b)}.", text)

    def _alone(self, g: Graph) -> Graph:
        """A list of countries with one entry is no choice."""
        if self.over_time and len(self.every) == 1:
            g._picture.places = None
        return g

    def _draw_points(self, country: str | None = None) -> Graph:
        return self._alone(super()._draw_points(country))

    def _draw_time(self, country: str | None = None) -> Graph:
        return self._alone(super()._draw_time(country))

    def _draw_misses(self, country: str | None = None) -> Graph:
        return self._alone(super()._draw_misses(country))


def largest_two(t: pd.DataFrame) -> tuple[float, float]:
    v = np.sort(np.abs(t.to_numpy(dtype=float)[t.notna().to_numpy()]))
    return float(v[-1]), float(v[-2]) if len(v) > 1 else float(v[-1])


def large(v: float) -> str:
    """5.3 billion, for numbers with many digits."""
    for size, word in ((1e12, "trillion"), (1e9, "billion"), (1e6, "million")):
        if abs(v) >= size:
            return f"{v / size:,.3g} {word}".replace("-", "−")
    return ""


__all__ = ["WEO_LAST", "Careful", "Cloud", "form_typed", "large", "largest_two", "names_of", "whole_area"]
