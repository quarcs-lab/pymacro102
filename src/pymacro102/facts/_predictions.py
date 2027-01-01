"""The income that a model predicts, beside the true one. The comparison is the line where both are equal, and not a line of least squares."""

from __future__ import annotations

import numpy as np
import pandas as pd

from pymacro102._facts import find, listed
from pymacro102._live import NAME, THE_NAME, Graph, pick, words
from pymacro102._look import BLUE, GRAY, axis, two_lines
from pymacro102._study import said
from pymacro102._table import Table
from pymacro102._words import capital, clean, the
from pymacro102.facts._ask import without
from pymacro102.facts._core import Facts, digits, once
from pymacro102.facts._own import small
from pymacro102.facts._told import Cloud, named_in
from pymacro102.models.realdata import named_points
from pymacro102.models.truedata import numbers
from pymacro102.models.yearlines import paper

PART = "percent_of_prediction"


class Predictions(Cloud):
    """The answer of `pm.facts.predicted_and_actual_income`."""

    graphs = {"points": "_draw_points", "over time": "_draw_time"}
    tables = {"points": "_points_table", "farthest": "_farthest_table"}

    def __init__(self, *args: object, regression: bool = False, **more: object):
        self.regression = regression  # the prediction is a regression on the same countries, so it is right on average
        super().__init__(*args, **more)
        self.data = self._part(self.points).rename(columns={"x": self.x.typed, "y": self.y.typed})
        self.worlds = ("points", "over time") if self.over_time else ("points",)
        if self.over_time:
            self.story = "Each point is one year, and years above the dashed line are poorer than the model predicts. Did the country come closer to the line?"

    @staticmethod
    def _part(t: pd.DataFrame) -> pd.DataFrame:
        return t.assign(**{PART: 100 * t.x / t.y})

    # Words ---------------------------------------------------------------------------------------------

    def _one_said(self, i: str, t: pd.DataFrame) -> str:
        return f"{capital(the(i))}: {self._pair(t.x[i], t.y[i])}. So income was {said(100 * t.x[i] / t.y[i], 0)} percent of the prediction."

    def _years_said(self, i: str) -> str:
        t = self._part(self.every.get(i, self.points))
        a, b = t.index[0], t.index[-1]
        return f"{capital(the(i))}, {a} to {b}, {len(t)} years. Income was {said(t[PART][a], 0)} percent of the prediction in {a}, and {said(t[PART][b], 0)} percent in {b}."

    def _said(self) -> str:
        t = self._part(self.points)
        if self.over_time:
            parts = [self._years_said(self.country)]
        else:
            poorer = int((t[PART] < 100).sum())
            parts = [f"{self._count()}{f', {self._when()}' if self._when() else ''}."]
            if self.regression:
                parts.append(f"The model describes {self._share(self.fit)} percent of the differences between the countries.")
            else:
                parts.append(f"{poorer} of them are poorer than the model predicts. In the median country, income is {said(t[PART].median(), 0)} percent of the prediction.")
            low = list(t[PART].sort_values().index[:3])
            parts.append(f"Income is lowest, compared with the prediction, in {listed([the(i) for i in low])}.")
            if self.marked:
                parts.append(self._one_said(self.marked, t))
            parts.append(without(self.unknown))
        if self.mine:
            parts.append(small(self.table_, list(self.specs.values())))
            return " ".join(i for i in parts if i)
        text = once(*(i for i in parts if i), *(i.note for i in self.specs.values()), *(f.notes for f in self.files.values()), self.note)
        for i, more in dict.fromkeys((i, more) for w in self.specs.values() for i, more in w.about.items()):
            if i in (self.unknown if not self.over_time else []) or (i == self.country if self.over_time else i in t.index and named_in(text, i)):
                text += f" {more}"
        return text

    # Tables --------------------------------------------------------------------------------------------

    def _table_of(self, t: pd.DataFrame, title: str, every: int | None = None, note: str = "") -> Table:
        t = t.map(digits).rename(columns=lambda c: "income, percent of the prediction" if c == PART else c)
        return Table(title, t, self.text if title == self.title else "", every=every, meaning={self.x.typed: self.x.unit, self.y.typed: self.y.unit}, note=f"{note}Data: {self._source()}")

    def _points_table(self, every: int | None = None) -> Table:
        t = self.data
        if not self.over_time and every is None and len(t) > 12:
            return self._table_of(t.head(12), self.title, note=f"The first 12 of {len(t)} countries. With every=1, the table shows all of them. ")
        return self._table_of(t, self.title, every)

    def _farthest_table(self) -> Table:
        order = np.log(self.data[PART] / 100).abs().sort_values(ascending=False).index[:10]
        t = self.data.loc[order]
        t.index = pd.Index([str(i) for i in t.index], name=self.points.index.name)
        return self._table_of(t, f"Farthest from the prediction: {self.title[:1].lower()}{self.title[1:]}", note="Below 100 percent, a country is poorer than the model predicts. ")

    def _beside(self, other: Facts) -> Table:
        a, b = self._names_of_two(other)
        rows = {n: {"poorer than the prediction": int((f.data[PART] < 100).sum()), "income, percent of the prediction, median": digits(f.data[PART].median()), "smallest": digits(f.data[PART].min()), "largest": digits(f.data[PART].max()), "points": len(f.data)} for n, f in ((a, self), (b, other))}
        return Table(f"Predicted and actual income: {a}, and {b}", pd.DataFrame(rows), note=f"Data: {'; '.join(dict.fromkeys([self._source(), other._source()]))}")

    # The graph -----------------------------------------------------------------------------------------

    def _draw_points(self, country: str | None = None) -> Graph:
        if self.over_time:
            names = sorted(self.every)
            here = self.country if country is None else find(country, self._world, names, " for these two variables")
            frames = [self.every[i] for i in names]
        else:
            names = [str(i) for i in self.points.index]
            here, frames = self._here(country), [self.points]
        d, places = paper(here, names)
        me = d.now("me")

        def row(key: str, values: list) -> object:
            return pick(me, d.table(key, values)) if self.over_time else values[0]

        at = [(self._at(self.x, t.x), self._at(self.y, t.y)) for t in frames]
        ends = [[float(min(a.min(), b.min())), float(max(a.max(), b.max()))] for a, b in at]
        corners = row("corners", [numbers(e, 5) for e in ends])
        d.data.append({"type": "scatter", "mode": "lines", "x": corners, "y": corners, "line": {"color": GRAY, "width": 1.8, "dash": "dash"}, "hoverinfo": "skip"})
        short = [c.axis.split(" (")[0] for c in (self.x, self.y)]
        told = [[f"{short[0]}: {self.x.number(a)}<br>{short[1]}: {self.y.number(b)}" for a, b in zip(t.x, t.y, strict=True)] for t in frames]
        if self.over_time:
            xs, ys = (row(k, [numbers(p[n], 5) for p in at]) for n, k in enumerate(("x", "y")))
            d.data.append({"type": "scatter", "mode": "markers", "x": xs, "y": ys, "text": row("years", [[str(k) for k in t.index] for t in frames]), "customdata": row("told", told), "marker": {"color": BLUE, "size": 8, "opacity": 0.75, "line": {"color": "white", "width": 1}}, "hovertemplate": "<b>%{text}</b><br>%{customdata}<extra></extra>"})
            d.data.append({"type": "scatter", "mode": "text", "x": xs, "y": ys, "text": row("labels", [[str(k) if k in (t.index[0], t.index[-1]) else "" for k in t.index] for t in frames]), "textposition": "top center", "textfont": {"size": 11, "color": "#6f6f6f"}, "hoverinfo": "skip"})
            first = words(row("each", [self._years_said(i) for i in names]))
        else:
            xs, ys = d.table("x", numbers(at[0][0], 5)), d.table("y", numbers(at[0][1], 5))
            named_points(d, xs, ys, names, told[0], "%{customdata}", words("<b>", NAME, "</b><br>", pick(me, d.table("told", told[0]))))
            first = pick(me, d.table("each", [self._one_said(i, self.points) for i in names]))
            first = words(f"The model describes {self._share(self.fit)} percent of the differences between the countries. ", first) if self.regression else words(first)
        for one, c, n in (("xaxis", self.x, 0), ("yaxis", self.y, 1)):
            shapes = [self._axis(c, np.array(e) if self.over_time else p[n]) for e, p in zip(ends, at, strict=True)]
            more = {k: row(f"{one} {k}", [s[1][k] for s in shapes]) for k in ("tickvals", "ticktext") if k in shapes[0][1]}
            more |= {k: v for k, v in shapes[0][1].items() if k not in more}
            d.layout[one] = axis(two_lines(c.axis, 52) if one == "yaxis" else c.axis, range=[row(f"{one} {k}", [clean(float(f"{s[0][k]:.6g}")) for s in shapes]) for k in (0, 1)], **more)
        self._short_axes(d.layout)
        d.layout["margin"] |= {"r": 24}
        d.legend = [{"mark": "dash", "text": self.equal, "color": GRAY, "traces": [0]}]
        d.source = f"{'Each point is one year.' if self.over_time else self._count() + (', ' + self._when() if self._when() else '') + '.'} Data: {self._source()}"
        title = words("Predicted and actual income per person in ", THE_NAME) if self.over_time else self.title
        return d.finish(title, d.story([], [], self.story, [], first), [], [], "both axes have a ratio scale" if self.x.log else "", places=places, height=480)


__all__ = ["Predictions"]
