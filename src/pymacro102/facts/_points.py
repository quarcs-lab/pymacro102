"""Points for two variables: one for each country, or one for each year of a country, with the line of least squares."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
import pandas as pd

from pymacro102._facts import OWN
from pymacro102._groups import groups, members
from pymacro102._look import BLUE, GRAY
from pymacro102._regression import Fit
from pymacro102._table import Table
from pymacro102._words import capital, the
from pymacro102.facts._ask import FITS, What, choose, form_of, in_file, when, who
from pymacro102.facts._core import Facts, digits, once
from pymacro102.facts._own import own_table, small
from pymacro102.models.relationship import NO_CAUSE, Column, Relationship
from pymacro102.models.truedata import numbers


@dataclass(frozen=True)
class Named(Column):
    """A variable with the words of its topic."""

    spec: What | None = None

    @property
    def known(self):
        return _Known(self.spec.name, self.spec.unit, self.spec.files[0].source if self.spec.files else "")

    @property
    def what(self) -> str:
        return f"the {self.form} of {self.spec.name}" if self.form else self.spec.name

    @property
    def axis(self) -> str:
        """Short, because a vertical axis has room for few letters."""
        name = self.spec.short.removeprefix("the ")
        unit = self.unit.split(",")[0].split(" for each")[0]
        inside = ", ".join(i for i in (unit, "ratio scale" if self.log else "") if i)
        return capital(f"{f'{self.form} of ' if self.form else ''}{name}") + (f" ({inside})" if inside else "")

    @property
    def money(self) -> bool:
        return self.spec.money and self.form != "growth"


@dataclass(frozen=True)
class _Known:
    what: str
    unit: str
    source: str = ""


class Points(Relationship, Facts):
    """The answer of a function with two variables."""

    def __init__(
        self, function: str, typed: dict, x: What, y: What, *, usual: list[str] | str = "all", usual_country: str | None = None, year: int | None = None, start: int | None = None, end: int | None = None,
        log: str | None = None, logs: str = "both", model: str = "", story: str = "", equal: str = "", cross: Callable[[dict], tuple[pd.DataFrame, str]] | None = None, note: str = "", no_cause: str = "",
        forms: tuple[str, ...] = (), topic: str = "", takes_own: bool = False, joined: bool = False, story_year: str = "",
    ):  # fmt: skip
        """usual, usual_country, year, start, end, log: what the figure of the book shows.
        logs: which numbers get a ratio scale with form="log": "x", "y", or "both". The other one can be a rate.
        equal: the name of the line where both variables are the same.
        no_cause: why the line is no proof of a cause, when the usual sentence does not fit: income of today cannot act on a time before.
        story_year: the question for countries in one year, when story is about the years of one country.
        joined: a thin line goes from each year to the next one.
        cross: makes one x and one y for each country from what the student typed, and says for which years. Without it, the years come from the files of x and y.
        takes_own: cross reads the table of the student too. forms: the forms that cross takes care of."""
        self.function, self.typed, self.model, self.story, self.equal, self.note, self.no_cause, self.topic, self.joined = function, typed, model, story, equal, note, no_cause, topic, joined
        country, countries, own = typed.get("country"), typed.get("countries"), typed.get("data")
        if country is None and own is None and (isinstance(countries, str) and members(countries) is None or isinstance(countries, (list, tuple)) and len(countries) == 1 and members(countries[0]) is None):
            country, countries = countries if isinstance(countries, str) else countries[0], None  # one name is one country, as in the other functions
        first, last, one = typed.get("start"), typed.get("end"), typed.get("year")
        if one is not None and (first is not None or last is not None):
            raise ValueError("Choose one year with year=, or a period with start= and end=, and not both.")
        when(first, last)
        self.mine = own is not None
        as_book = country is None and countries is None and not self.mine
        self.period = None
        self.files = {}
        if self.mine and not takes_own:
            table = own_table(own, country, [x, y], years=cross is None).rename(columns={"time": "year"})
        elif cross:
            table, self.period = cross(typed)
            self.files = {i.column: i.files[0] for i in (x, y)}
        else:
            self.files = {i.column: choose(i, country, countries, None, first if one is None else one, last) for i in (x, y)}
            x, y = (in_file(i, self.files[i.column]) for i in (x, y))
            table = self._joined(x, y)
        self.specs = {x.column: x, y.column: y}
        if as_book and usual_country and not cross:
            country = usual_country
        across = cross is not None or countries is not None or country is None
        if across and not cross and one is None and first is None and last is None and self.period is None and not self.mine:
            one, first, last = year, start, end
        elif as_book and not across and first is None and last is None:
            first, last = start, end
        if cross or self.period is not None:  # the function has used the years already
            one = first = last = None
        chosen = None
        if across:
            w = who(country, (usual if countries is None and not self.mine else "all" if countries is None else countries), [], table)
            chosen = [i for i in w.names if i in set(table.country)] if countries is None or isinstance(countries, str) else w.names
            if countries is None and usual == "all" or self.mine and countries is None:
                chosen = list(dict.fromkeys(table.country))
            country = w.marked
        elif one is not None:
            raise ValueError("With country= alone, every year is one point, so choose the years with start= and end=, and not with year=. For many countries in one year, add a group, such as \"OECD\".")
        self.table_ = table.merge(groups()[["country", "code"]], how="left", on="country").fillna({"code": ""})
        self.table_.attrs = {}
        form = typed.get("form", "level")
        form = form_of("level" if form in forms else form, y if logs == "y" and form in ("log", "level") else x)
        if logs == "both" or form != "log":
            form_of(form, y)
        if form in ("index", "relative"):
            raise ValueError(f'form="{form}" does not change how two variables go together. Try form="level"{", or form=" + chr(34) + "log" + chr(34) if x.kind == "amount" else ""}.')
        if form in ("growth", "change") and self.period is not None:
            raise ValueError(f'These are numbers for a whole period already, so form="{form}" makes no sense here. Choose another period with start= and end=.')
        self.can_log = all("log" in FITS[self.specs[i.column].kind] for i, k in ((x, "x"), (y, "y")) if logs in (k, "both"))
        before = f"{form} of " if form in ("growth", "change") else ""
        Relationship.__init__(self, before + x.column, before + y.column, country, chosen, one, first, last, logs if form == "log" else log, None)
        if across:
            self.group = w.words if countries is not None and w.words and w.words != "countries" else "countries"
            self.added = bool(w.words) and w.added and countries is not None
            self.unknown = [i for i in w.asked if i not in self.points.index]
        self.text = self._said()

    _world = property(lambda self: self.table_, lambda self, _: None)

    def _joined(self, x: What, y: What) -> pd.DataFrame:
        parts = []
        for i in (x, y):
            t = self.files[i.column].table()[["country", "time", i.column]].dropna()
            if len(t) and isinstance(t.time.iloc[0], pd.Timestamp):
                g = t.groupby(["country", t.time.dt.year.rename("year")])[i.column]
                full = g.size()
                mean = g.mean()[full >= 0.75 * full.groupby("country").transform("median")]
                t = mean.reset_index()
            else:
                t = t.rename(columns={"time": "year"})
            parts.append(t)
        return parts[0].merge(parts[1], how="outer", on=["country", "year"])

    def _column(self, typed: str, log: bool) -> Column:
        form, _, column = typed.rpartition(" of ")
        return Named(typed, column, form, log, True, self.specs[column])  # own: the warnings about columns of the library do not belong here

    def _enough(self, n: int, what: str) -> None:
        if n == 0 and self.over_time:
            raise ValueError(f"The data have no years with both {self.x.what} and {self.y.what} for {the(self.country)}. The countries with data are in pm.facts.{self.function}(\"all\").data.")
        super()._enough(n, what)

    def _wide(self, c: Column) -> pd.DataFrame | pd.Series:
        if "year" in self.table_ and self.table_.year.notna().any():
            return self.table_.dropna(subset=["year"]).astype({"year": int}).pivot(index="year", columns="country", values=c.column)
        return self.table_.set_index("country")[c.column]

    def _when(self) -> str:
        return self.period if self.period is not None else super()._when()

    def _one(self, name: str) -> str:
        return name if name in set(self.table_.country) else super()._one(name)

    @property
    def title(self) -> str:
        if not self.topic:
            return super().title
        where = the(self.country) if self.over_time else self._count() if hasattr(self, "fit") else ""
        form = {"growth": ", growth from year to year,", "change": ", changes from year to year,"}.get(self.x.form, "")
        return f"{self.topic}{form} in {where}"

    def _warnings(self, t: pd.DataFrame, fit) -> list[str]:
        step = "change" if self.y.spec.kind in ("rate", "ratio") else "growth"
        return [re.sub(r'(Compare|Try) "\w+ of [^.]*?(instead|in the place of its level)\.', f'Try form="{step}".', i) for i in super()._warnings(t, fit)]

    def _positive(self, t: pd.DataFrame, what: str) -> pd.DataFrame:
        try:
            return super()._positive(t, what)
        except ValueError as wrong:
            raise ValueError(re.sub(r"Leave out log= for \w\.", 'Write form="level".', str(wrong))) from None

    def _warnings(self, t: pd.DataFrame, fit: Fit) -> list[str]:
        return [re.sub(r'(Compare|Try) "(growth|change) of .*?( instead| in the place of its level)\.', r'Try form="\2".', i) for i in super()._warnings(t, fit)]

    # Words ---------------------------------------------------------------------------------------------

    def _said(self) -> str:
        first = super()._said()
        if self.no_cause:
            first = first.replace(NO_CAUSE.format(x=self.x.what, y=self.y.what), self.no_cause)
        elif self.equal:  # a prediction acts on nothing
            first = first.replace(" " + NO_CAUSE.format(x=self.x.what, y=self.y.what), "")
        first = re.sub(r' Try log="\w+"\.', ' Try form="log".' if self.can_log else "", first)
        more = [t for w in self.specs.values() for i, t in w.about.items() if i in self.unknown and not self.mine] if not self.over_time else []
        parts = [first, once(*(i.note for i in self.specs.values()), *(f.notes for f in self.files.values()), self.note, *more)]
        if self.mine:
            parts.append(small(self.table_, list(self.specs.values())))
        return " ".join(i for i in parts if i)

    def _source(self, country: str | None = None) -> str:
        return OWN if self.mine else "; ".join(dict.fromkeys(self.files[i].said for i in self.specs))

    def _sources(self) -> list[dict]:
        years = self._when() or (f"{self.start} to {self.end}" if self.start is not None else "")
        return [{"variable": w.short, "what it is": capital(w.name), "unit": w.unit, "years": years, "source": OWN if self.mine else self.files[i].said} for i, w in self.specs.items()]

    # The graph -----------------------------------------------------------------------------------------

    def _draw_points(self, country: str | None = None):
        g = super()._draw_points(country)
        p = g._picture
        if self.story:
            p.story["still"] = self.story
        if self.joined and self.over_time:
            at = next(k for k, i in enumerate(p.data) if i.get("mode") == "markers")
            p.data.insert(at, {"type": "scatter", "mode": "lines", "x": p.data[at]["x"], "y": p.data[at]["y"], "line": {"color": BLUE, "width": 1}, "opacity": 0.45, "hoverinfo": "skip"})
            for one in p.legend:
                one["traces"] = [k + (k >= at) for k in one.get("traces", [])]
        if self.equal and not self.over_time:
            t = self.points
            ends = np.array([max(t.x.min(), t.y.min()), min(t.x.max(), t.y.max())])
            at = numbers(self._at(self.x, ends), 5)
            p.data.insert(0, {"type": "scatter", "mode": "lines", "x": at, "y": at, "line": {"color": GRAY, "width": 1.8, "dash": "dash"}, "hoverinfo": "skip"})
            for one in p.legend:
                one["traces"] = [k + 1 for k in one.get("traces", [])]
            p.legend.append({"mark": "dash", "text": self.equal, "color": GRAY, "traces": [0]})
        return g

    def _beside(self, other: Facts) -> Table:
        a, b = self._names_of_two(other)
        rows = {n: {"slope": digits(f.fit.slope), "lower end": digits(f.fit.low), "upper end": digits(f.fit.high), "R²": digits(f.fit.r2), "points": f.fit.count} for n, f in ((a, self), (b, other))}
        return Table(f"{capital(self.y.what)} and {self.x.what}: {a}, and {b}", pd.DataFrame(rows), note=f"Slope: how much higher {self.y.what} is on average where {self.x.what} is higher by 1{', both in logarithms' if self.x.log and self.y.log else ''}, with its 95 percent interval. Data: {'; '.join(dict.fromkeys([self._source(), other._source()]))}")


__all__ = ["Points"]
