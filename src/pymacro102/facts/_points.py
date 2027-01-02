"""Points for two variables: one for each country, or one for each year of a country, with the line of least squares."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass, replace

import numpy as np
import pandas as pd

from pymacro102._facts import OWN, find, world
from pymacro102._groups import groups, members
from pymacro102._look import BLUE, GRAY, two_lines
from pymacro102._regression import Fit
from pymacro102._table import Table
from pymacro102._words import capital, named, suggest, the
from pymacro102.facts._ask import (
    FITS,
    FORMS,
    WHY_NOT,
    WORDS_OF_FORM,
    What,
    choose,
    everyone,
    in_file,
    no_numbers,
    of_own,
    when,
    who,
    year_of,
    years_of,
)
from pymacro102.facts._core import Facts, digits, once
from pymacro102.facts._lines import short_unit
from pymacro102.facts._own import own_table, small
from pymacro102.models.relationship import NO_CAUSE, Column, Relationship
from pymacro102.models.truedata import numbers

LONGEST_HERE, LONGEST_BELOW = 52, 84  # letters that fit beside the vertical axis of a graph with points, and below the horizontal one


@dataclass(frozen=True)
class Named(Column):
    """A variable with the words of its topic."""

    spec: What | None = None
    below: bool = False  # on the horizontal axis, where a longer name fits

    @property
    def known(self):
        return _Known(self.spec.name, self.spec.unit, self.spec.files[0].source if self.spec.files else "")

    @property
    def what(self) -> str:
        return f"the {self.form} of {named(self.spec.name)}" if self.form else named(self.spec.name)

    @property
    def axis(self) -> str:
        """Short, because a vertical axis has room for few letters. A horizontal one has more."""
        name = self.spec.short.removeprefix("the ")
        name = capital(f"{f'{self.form} of ' if self.form else ''}{name}")
        unit = short_unit(self.unit).split(" for each")[0]
        scale = "ratio scale" if self.log else ""
        tries = [(unit, scale), (unit.replace("United States", "U.S."), scale), (scale,) if unit in ("", "deaths") else (unit.replace("United States", "U.S."),), ()]
        made = [name + (f" ({', '.join(i for i in t if i)})" if any(t) else "") for t in tries]
        fits = (lambda i: len(i) <= LONGEST_BELOW) if self.below else (lambda i: max(map(len, two_lines(i, LONGEST_HERE).split("<br>"))) <= LONGEST_HERE)
        return next((i for i in made if fits(i)), name)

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
        first, last, one = year_of("start", typed.get("start")), year_of("end", typed.get("end"), True), typed.get("year")
        if one is not None and (first is not None or last is not None):
            raise ValueError("Choose one year with year=, or a period with start= and end=, and not both.")
        if one is not None and not cross:
            years = years_of(one)
            if len(years) > 1:
                raise ValueError(f"Each country is one point here, so the graph has room for one year. Choose year={years[-1][1]}, or an average in round brackets, such as year=({years[0][0]}, {years[-1][1]}). For two years, compare two answers: facts.compare(facts.change(year={years[0][0]})).")
            one, first, last = (years[0][0], None, None) if years[0][0] == years[0][1] else (None, *years[0])
        when(first, last)
        self.mine = own is not None
        as_book = country is None and countries is None and not self.mine
        if country is not None and not self.mine:
            files = () if cross else (*x.files, *y.files)
            country = next((i for i in (everyone(files) if files else []) if isinstance(country, str) and i.lower() == country.lower()), None) or find(country, world())
        self.period = None
        self.files = {}
        if self.mine and not takes_own:
            table = own_table(own, country, [x, y], years=cross is None).rename(columns={"time": "year"})
            x, y = of_own(x), of_own(y)
            if country is None and countries is None and "year" in table and table.country.nunique() == 1 and table.year.nunique() > 1:
                country = table.country.iloc[0]  # one country with many years: each year is a point
        elif cross:
            table, self.period = cross(typed)
            self.files = {i.column: i.files[0] for i in (x, y)}
        else:
            for i in (x, y):
                if country is not None and countries is None and len(i.files) > 0 and country not in everyone(i.files):
                    raise ValueError(no_numbers(i, [country]))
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
        form, dated = typed.get("form") or "level", self.period is None and "year" in table
        both = [i for i in ("growth", "change") if dated and all(i in FITS[k.kind] for k in (x, y))]
        good = tuple(["level", *(["log"] if all("log" in FITS[i.kind] for i, k in ((x, "x"), (y, "y")) if logs in (k, "both")) else []), *both, *forms])
        form = "level" if form in forms else self._form(form, x, y, good)
        self.good = good
        self.can_log = "log" in good
        before = f"{form} of " if form in ("growth", "change") else ""
        Relationship.__init__(self, before + x.column, before + y.column, country, chosen, one, first, last, logs if form == "log" else log, None)
        self.x = replace(self.x, below=True)
        if across:
            self.group = w.words if countries is not None and w.words and w.words != "countries" else "countries"
            self.added = bool(w.words) and w.added and countries is not None
            self.unknown = [i for i in w.asked if i not in self.points.index]
        about_years = usual_country is not None and cross is None
        if about_years and not self.over_time:
            self.story = story_year or "Which countries lie far from the line? The line is no proof of a cause."
        elif self.over_time and not about_years:
            self.story = "Which years lie far from the line? The line is no proof of a cause."
        self.text = self._said()

    def _form(self, typed: object, x: What, y: What, good: tuple[str, ...]) -> str:
        """The form of both variables, with a reason and the forms that work here when it does not fit."""
        word = " ".join(str(typed).lower().replace("_", " ").split())
        word = WORDS_OF_FORM.get(word, word)
        if word in good:
            return word
        here = f"Here you can choose: {', '.join(good)}."
        if word not in FORMS:
            raise ValueError(f"There is no form {typed!r}.{suggest(word, good)} {here}")
        if word in ("index", "relative"):
            raise ValueError(f'form="{word}" does not change how two variables go together. {here}')
        if word in ("growth", "change") and self.period is not None:
            raise ValueError(f'Each country has one number of each variable here, so form="{word}" has nothing to compare with. {here}')
        bad = next((i for i in (x, y) if word not in FITS[i.kind]), None)
        if bad is None:
            raise ValueError(f'form="{word}" does not work here. {here}')
        why = WHY_NOT[bad.kind, word].format(what=bad.name, unit=bad.unit.split(",")[0])
        raise ValueError(f"{capital(why)}. {here}")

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
        return Named(typed, column, form, log, True, spec=self.specs[column])  # own: the warnings about columns of the library do not belong here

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

    _years_asked = Facts._years_asked

    @property
    def title(self) -> str:
        if not self.topic:
            return super().title
        if self.over_time and self.country == "My data":
            return f"{self.topic} in your data{self._years_asked}"
        where = the(self.country) if self.over_time else self._count() if hasattr(self, "fit") else ""
        form = {"growth": ", growth from year to year,", "change": ", changes from year to year,"}.get(self.x.form, "")
        t = f"{self.topic}{form} in {where}"
        return t if re.search(r"\d{4}", self.topic) else t + self._years_asked  # Growth from 1995 to 2023 in 110 countries

    def _positive(self, t: pd.DataFrame, what: str) -> pd.DataFrame:
        try:
            return super()._positive(t, what)
        except ValueError as wrong:
            raise ValueError(re.sub(r"Leave out log= for \w\.", 'Write form="level".', str(wrong))) from None

    def _warnings(self, t: pd.DataFrame, fit: Fit) -> list[str]:
        """The advice of the relationship, in the words of form=, and only with a form that works here."""
        better = next((i for i in ("change", "growth") if i in self.good), None)
        text = f'Try form="{better}".' if better else ""
        return [re.sub(r'(Compare|Try) "(growth|change) of .*?( instead| in the place of its level)\.', text, i).strip() for i in super()._warnings(t, fit)]

    # Words ---------------------------------------------------------------------------------------------

    def _said(self) -> str:
        first = super()._said()
        if self.no_cause:
            first = first.replace(NO_CAUSE.format(x=self.x.what, y=self.y.what), self.no_cause)
        elif self.equal:  # a prediction acts on nothing
            first = first.replace(" " + NO_CAUSE.format(x=self.x.what, y=self.y.what), "")
        first = re.sub(r' Try log="\w+"\.', ' Try form="log".' if self.can_log else "", first)
        more = [t for w in self.specs.values() for i, t in w.about.items() if i in self.unknown and not self.mine] if not self.over_time else []
        parts = [first, once(*(i.note_change if i.note_change and self.x.form == "change" else i.note for i in self.specs.values()), *(f.noted((k,)) if hasattr(f, "noted") else f.notes for k, f in self.files.items()), self.note, *more)]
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

    # Tables --------------------------------------------------------------------------------------------

    def _dressed(self, t: Table) -> Table:
        """The table of the relationship with words in the place of names of columns, and with the units in the note."""
        words = {self.x.typed: self._head(self.x), self.y.typed: self._head(self.y), "standard_errors": "standard errors"}
        t.data = t.data.rename(columns=words)
        t._rows = t._rows.rename(columns=words)
        t._meaning = {"line": "what the line says", "distance": "from the line, percent" if self.y.log else "from the line", "standard errors": "distance in standard errors"}
        units = [f"{capital(words[c.typed])}: {self.x.unit if c is self.x else self.y.unit}." for c in (self.x, self.y) if c.unit]
        t._note = " ".join(i for i in (t._note, *units, f"Data: {self._source()}") if i)
        return t

    @staticmethod
    def _head(c: Named) -> str:
        return (f"{c.form} of " if c.form else "") + c.spec.short.removeprefix("the ")

    def _outliers(self) -> Table:
        return self._dressed(super()._outliers())

    def _points_table(self, every: int | None = None) -> Table:
        return self._dressed(super()._points_table(every))

    def _beside(self, other: Facts) -> Table:
        """Both slopes for the same step of x, in the unit of the text: points for $10,000 more income, and not 0.0000 for one dollar more."""
        a, b = self._names_of_two(other)
        step, by = self.x.step(self.points.x)
        same = (self.x.log, self.y.log) == (other.x.log, other.y.log)
        rows = {}
        for n, f in ((a, self), (b, other)):
            slope, low, high = (digits(f._effect(v, step)) for v in (f.fit.slope, f.fit.low, f.fit.high))
            rows[n] = {"slope": slope, "lower end": low, "upper end": high, "R²": digits(f.fit.r2), "points": f.fit.count}
        by = "1 percent higher" if self.x.log and self.y.log else "twice as large" if self.x.log else f"{by} higher"
        unit = "percent" if self.y.log else "points" if self.y.percent else self.y.unit or "its own unit"
        text = f"Slope: how much higher {self.y.what} is on average where {self.x.what} is {by}, in {unit}, with its 95 percent interval."
        text += "" if same else " The two answers have different scales, so their slopes are not the same kind of number."
        return Table(f"{capital(self.y.what)} and {self.x.what}: {a}, and {b}", pd.DataFrame(rows), note=f"{text} Data: {'; '.join(dict.fromkeys([self._source(), other._source()]))}")


__all__ = ["Points"]
