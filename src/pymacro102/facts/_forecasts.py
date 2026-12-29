"""What people expected at different dates, and what happened."""

from __future__ import annotations

import pandas as pd

from pymacro102._facts import listed
from pymacro102._live import Graph
from pymacro102._look import BLUE
from pymacro102._table import Table
from pymacro102._words import capital
from pymacro102.facts._ask import What
from pymacro102.facts._core import digits
from pymacro102.facts._lines import Lines
from pymacro102.models.truedata import numbers
from pymacro102.models.yearlines import paper

SHADES = ("#f3b27a", "#eda05f", "#e78e45", "#e07b2b", "#d95f02", "#bf5202", "#a54602", "#8a3a01", "#6f2e01", "#552300")


class Forecasts(Lines):
    """One line for what happened, and one for each forecast. The first measure is what happened."""

    tables = {"years": "_years_table", "misses": "_misses_table"}

    def __init__(self, function: str, typed: dict, whats: dict[str, What], usual: list[str], **more: object):
        if str(typed["form"]).lower().startswith("index"):
            raise ValueError('Each forecast begins at another date, so an index would give each one a base of its own. Try form="level".')
        super().__init__(function, typed, whats, usual, several=list(whats), **more)
        self.real = capital(self.whats[0].short)

    @property
    def misses(self) -> pd.DataFrame:
        """The largest miss of each forecast."""
        rows = {}
        real = self.path[capital(self.whats[0].short)]
        for i in self.path.columns[1:]:
            gap = (self.path[i] - real).dropna()
            if len(gap):
                k = gap.abs().idxmax()
                rows[i] = {"for": self._time(k, long=False), "forecast": digits(self.path[i][k]), "what happened": digits(real[k]), "difference": digits(gap[k])}
        return pd.DataFrame(rows).T.astype({"forecast": float, "what happened": float, "difference": float}) if rows else pd.DataFrame(columns=["for", "forecast", "what happened", "difference"])

    def _misses_table(self) -> Table:
        return Table(f"The largest miss of each forecast: {self.title[:1].lower()}{self.title[1:]}", self.misses, note=self._note("A difference above zero says that the forecast was too high. "))

    def _said(self) -> str:
        real = capital(self.whats[0].short)
        if real not in self.path or self.years:
            return super()._said()
        parts = [self._line_said(real), f"The other {self.path.shape[1] - 1} lines are forecasts." if self.path.shape[1] > 2 else ""]
        t = self.misses
        if len(t):
            k = t.difference.abs().idxmax()
            one = t.loc[k]
            high = "higher" if one.difference > 0 else "lower"
            parts.append(f"The largest miss: {k} said {self._number(one.forecast)} for {one['for']}, and it was {self._number(one['what happened'])}. The forecast was {self._number(abs(one.difference)).replace(' percent', ' points')} {high}.")
        if self.shade:
            parts.append("Gray areas are recessions.")
        parts.append(" ".join(dict.fromkeys(i for i in [*(w.note for w in self.whats), "" if self.own else self.file.notes] if i)))
        return " ".join(i for i in parts if i)

    def _draw(self, country: str | None = None) -> Graph:
        names = list(self.path)
        d, _ = paper("one", ["one"])
        x, real = self._x(self.path.index), capital(self.whats[0].short)
        d.legend = []
        others = [i for i in names if i != real]
        few = len(others) <= 4
        colors = {i: SHADES[round(n * (len(SHADES) - 1) / max(1, len(others) - 1))] for n, i in enumerate(others)}
        for n, i in enumerate([*others, *([real] if real in names else [])]):
            s, mine = self.path[i], i == real
            color = BLUE if mine else colors[i]
            d.data.append({"type": "scatter", "mode": "lines" if mine and s.notna().sum() > 25 else "lines+markers", "x": x, "y": self._at(s), "customdata": numbers(s), "line": {"color": color, "width": 3 if mine else 1.8}, "marker": {"size": 5, "color": color}, "connectgaps": not mine, "hovertemplate": self._hover(i)})
            if mine or few:
                d.legend.append({"mark": "line", "text": i, "color": color, "traces": [n]})
        if not few:
            d.legend.insert(0, {"mark": "line", "text": "first forecast", "color": colors[others[0]], "traces": [0]})
            d.legend.insert(1, {"mark": "line", "text": "last forecast", "color": colors[others[-1]], "traces": [len(others) - 1]})
        if self.shade:
            self._recessions(d)
        top, low = float(self.path.max().max()), float(self.path.min().min())
        self._y_axis(d, self.path, zero=low < 0.6 * top)
        self._x_axis(d)
        d.layout["margin"] |= {"r": 24}
        d.source = f"{listed([capital(self.lines_country or '')])}. Data: {self.source}"
        return d.finish(self.title, d.story([], [], self.story, [], self.text), [], [], "", height=440)


__all__ = ["Forecasts"]
