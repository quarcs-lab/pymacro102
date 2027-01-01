"""Lines and points that say what a reader has to know about some countries, years, and indexes. The parts on growth, capital, work, and households use them."""

from __future__ import annotations

import re
from collections.abc import Callable

import numpy as np
import pandas as pd

from pymacro102._facts import listed
from pymacro102._groups import INCOMES, members
from pymacro102._look import two_lines
from pymacro102._words import the
from pymacro102.facts._ask import What, years_of
from pymacro102.facts._core import once
from pymacro102.facts._lines import LONGEST, Lines
from pymacro102.facts._points import Points
from pymacro102.models.relationship import short
from pymacro102.models.truedata import numbers

FROM = 2015  # the year of the jump in the GDP of Ireland
IRELAND = "Be careful with Ireland: the profits of foreign companies count in its GDP, above all since 2015, so its GDP says too much about the income and the work of its people."
CHOSEN = "The group has its members of today, and countries that stayed poor are no members. This alone gives some convergence."


def one_name(countries: object) -> bool:
    """One country as the first argument: "Bolivia", or ["Bolivia"]."""
    if isinstance(countries, (list, tuple)) and len(countries) == 1:
        countries = countries[0]
    return isinstance(countries, str) and members(countries) is None


def chosen_by_success(countries: object) -> bool:
    """A group that a country joins when it becomes rich, and not a region."""
    found = members(countries) if isinstance(countries, str) else None
    return found is not None and (found[1].startswith("members of") or found[1].removesuffix(" countries") in INCOMES)


def two_years(typed: dict, base: int | str, *, many: bool, first: int) -> None:
    """An index is 100 in the same year in every country, so the numbers of one year alone say nothing about which country has more."""
    if not many or typed.get("data") is not None or typed.get("year") is None or typed.get("form") not in ("level", "log"):
        return
    years = years_of(typed["year"])
    if len(years) == 1 and years[0][0] == years[0][1]:
        k = years[0][0]
        raise ValueError(f"These numbers are an index with 100 in {base} in every country, so one year does not say which country has more. Compare two years, such as year=[{first if k > first else first + 10}, {k}] with form=\"index\", or the growth of a period, such as year=({first if k > first else k - 10}, {k}) with form=\"growth\".")


def named_in(text: str, name: str) -> bool:
    return re.search(rf"\b{re.escape(name)}\b", text) is not None


class Told(Lines):
    """Lines with more sentences: about a country that the text names, and about the years of this call."""

    def __init__(self, *args: object, extra: Callable[[Lines], str] | None = None, **more: object):
        self.extra = extra
        try:
            super().__init__(*args, **more)
        except ValueError as wrong:
            raise ValueError(self._more_countries(str(wrong), args[2])) from None

    @staticmethod
    def _more_countries(text: str, what: What | dict[str, What]) -> str:
        """A country without data gets the first file, and this can be the one about the United States alone. The other files have more countries."""
        alone = r"These numbers are about [^.]* alone\. For another country, use your own table with data=\."
        first = what if isinstance(what, What) else next(iter(what.values()))
        if not re.search(alone, text) or len(first.files) < 2:
            return text
        names = sorted({i for f in first.files for i in f.names()})
        some = [i for i in ("Bolivia", "Germany", "Japan", "United States") if i in names][:3]
        return re.sub(alone, f"They have {len(names)} countries, such as {listed([the(i) for i in some])}. For another country, use your own table with data=.", text)

    def _said(self) -> str:
        text = super()._said()
        if self.own:
            return text
        for w in self.whats:
            for i, more in w.about.items():
                if self._last_year < FROM and i == "Ireland":
                    text = text.replace(more, "").replace("  ", " ").strip()
                elif i in self.levels_of and named_in(text, i) and more not in text and self._last_year >= FROM:
                    text += f" {more}"
        return once(text, self.extra(self) if self.extra else "")


class Sparse(Told):
    """Lines of a source with single years far apart, and later one number for each year. A single year is a point, and no line goes through the years between."""

    FAR = 5  # years without a number that no line crosses
    SHORT = 3  # fewer numbers in a row are points

    def _pieces(self, s: pd.Series) -> list[pd.Series]:
        s = s.dropna()
        cuts = [0, *(np.flatnonzero(np.diff(s.index.to_numpy()) >= self.FAR) + 1), len(s)]
        return [s.iloc[a:b] for a, b in zip(cuts, cuts[1:], strict=False) if b > a]

    def _few(self):
        g = super()._few()
        if self.by == "decade":
            return g
        p = g._picture
        for n, i in enumerate(self.path):
            pieces = self._pieces(self.path[i])
            lines = [k for k in pieces if len(k) >= self.SHORT]
            points = [k for k in pieces if len(k) < self.SHORT]
            if len(pieces) < 2:
                continue
            at, first = [n], p.data[n]
            rest = [(k, first["mode"]) for k in lines[1:]] + ([(pd.concat(points), "markers")] if points else [])
            main = lines[0] if lines else self.path[i].iloc[:0]
            for k, mode in rest:
                p.data.append(first | {"mode": mode, "x": self._x(k.index), "y": self._at(k), "customdata": numbers(k)})
                at.append(len(p.data) - 1)
            p.data[n] = first | {"x": self._x(main.index), "y": self._at(main), "customdata": numbers(main)}
            for one in p.legend:
                if one.get("traces") == [n]:
                    one["traces"] = at
        return g

    def _crowded(self, country: str | None):
        path = self.path
        if not self.dated:  # a year without any number is a gap too
            self.path = path.reindex(range(int(path.index[0]), int(path.index[-1]) + 1))
        try:
            g = super()._crowded(country)
        finally:
            self.path = path
        mine = g._picture.data[-1]
        g._picture.data[-1] = mine | {"mode": "lines+markers", "marker": {"size": 5, "color": mine["line"]["color"]}, "connectgaps": False}
        return g


class Cloud(Points):
    """Points with the same sentences about countries, and with every slope of the text in one unit."""

    def _draw_points(self, country: str | None = None):
        g = super()._draw_points(country)
        self._short_axes(g._picture.layout)
        return g

    @staticmethod
    def _short_axes(layout: dict) -> None:
        """A vertical axis has room for few letters: United States = 100, and not percent of the United States."""
        for one in ("xaxis", "yaxis"):
            title = layout[one]["title"]
            text = title["text"].replace("percent of the United States", "United States = 100")
            title["text"] = two_lines(text.replace("<br>(", " ("), LONGEST) if one == "yaxis" else text

    def _pair(self, a: float, b: float) -> str:
        """Both numbers with their whole unit: 13.2 percent of the United States."""

        def full(c: object, v: float) -> str:
            unit = c.spec.unit.split(",")[0]
            return c.number(v) + ("" if c.form else f" {unit.removeprefix('percent ')}" if unit == "percent of the United States" else f" {unit.replace('1000', '1,000')}" if unit.startswith("deaths") else "")

        return f"{self.x.what} was {full(self.x, a)}, {self.y.what} was {full(self.y, b)}"

    def _said(self) -> str:
        text = super()._said()
        fit = self.fit
        k, _ = self._heaviest(fit)
        step, _ = self.x.step(self.points.x)
        a, b = (self._effect(v, step) for v in (fit.without[k], fit.slope))

        def size(v: float) -> str:
            return f"{short(abs(v))} percent" if self.y.log else self.y.size(abs(v))

        sides = [""] * 2 if a * b > 0 else [" higher" if v >= 0 else " lower" for v in (a, b)]
        text = re.sub(r"the slope would be \S+ and not \S+\.", lambda _: f"this difference would be {size(a)}{sides[0]} and not {size(b)}{sides[1]}.", text)
        if self.x.log and self.y.log and self.x.spec.unit.startswith("percent"):  # one percent of a percentage, and not one point
            text = text.replace(f"{self.x.what} is 1 percent higher,", f"{self.x.what} is 1 percent higher, such as 20.2 and not 20 percent,", 1)
        if self.mine:
            return text
        for w in self.specs.values():
            for i, more in w.about.items():
                here = i == self.country if self.over_time else i in self.points.index and named_in(text, i)
                if here and more not in text:
                    text += f" {more}"
        return text


def cut_repeats(t: pd.DataFrame, column: str, block: int | None = None) -> pd.DataFrame:
    """Without the years at both ends that repeat one number: the first estimate and the last one stay, and the copies before and after them go.

    The first estimate is the last year of its run, because the source fills the years before it. A country with one number for all years has no estimate for a single year, so it goes.
    block: the year in which the yearly numbers of a source begin, after single years far apart."""
    keep = []
    for _, g in t.dropna(subset=[column]).sort_values("year").groupby("country", sort=False):
        v, years = g[column].to_numpy(), g.year.to_numpy()
        new = np.r_[True, (np.diff(v) != 0) | (np.diff(years) > 1)]
        for at in np.split(np.arange(len(v)), np.flatnonzero(new)[1:]):
            first, last = at[0] == 0 or years[at[0]] == block, at[-1] == len(v) - 1
            if len(at) == 1 or not (first or last):
                keep += list(g.index[at])
            elif not (first and last):
                keep.append(g.index[at[-1] if first else at[0]])
            elif at[0] > 0:
                keep.append(g.index[at[0]])
    return t.loc[sorted(keep)]


def by_form(form: object, levels: What, growth: What) -> What:
    """One measure for levels, and another one for changes over the years."""
    word = " ".join(str(form).lower().replace("_", " ").split())
    return growth if word in ("growth", "growth rate", "growth rates", "index", "indexes") else levels


__all__ = ["CHOSEN", "FROM", "IRELAND", "Cloud", "Sparse", "Told", "by_form", "chosen_by_success", "cut_repeats", "named_in", "one_name", "two_years"]
