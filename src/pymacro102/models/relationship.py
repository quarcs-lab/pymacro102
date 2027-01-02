"""How two variables go together: across countries, or over the years of one country."""

from __future__ import annotations

import difflib
import math
import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from pymacro102._data import LEFT_OUT, VARIABLES, source_of
from pymacro102._facts import LARGE, OWN, find, fits, listed, match, span, world
from pymacro102._groups import group_names, members
from pymacro102._live import NAME, THE_NAME, Graph, calc, if_positive, pick, words
from pymacro102._look import ALONG, BLUE, GRAY, INK, axis, two_lines
from pymacro102._regression import Fit, follows_time, least_squares
from pymacro102._study import Study, rounded, said, small_numbers
from pymacro102._table import Table
from pymacro102._words import capital, clean, many, show, small_start, suggest, the, with_article
from pymacro102.models.realdata import named_points
from pymacro102.models.truedata import numbers
from pymacro102.models.yearlines import Line, lines_over_years, paper, ratio_ticks

LEAST = 5  # points for a line
ENOUGH = 15  # years for a country in the list
FAR = 2.5  # so many standard errors from the line are far
COVER = 0.9  # an average needs numbers for at least this share of its years
NO_COUNTRY = "Euro area"  # its members are points already
LARGE_TOO = ("Afghanistan", "Cuba", "Eritrea", "Kosovo", "Libya", "North Korea", "Papua New Guinea", "Puerto Rico", "Timor-Leste")  # more than 1 million people, without data in the Penn World Table
BETWEEN = {  # columns whose level does not compare countries, and what does
    "productivity": "it is an index with 2021 = 1 in every country. productivity_level compares countries",
    "share_prices": "it is an index with 2015 = 100 in every country",
    "exchange_rate": "it is the price of a dollar in the currency of each country",
    "real_gdp": "it is the size of the whole economy. gdp_per_person compares incomes",
    "real_capital": "it is the size of the whole capital stock. capital_per_person compares countries",
}
OVER_TIME = {  # columns whose level does not tell how a country changes over the years
    "gdp_per_person": "it has the prices that compare countries in one year. real_gdp and growth tell how a country changes",
    "capital_per_person": "it has the prices that compare countries in one year. real_capital tells how a country changes",
    "productivity_level": "it compares a country with the United States of the same year. productivity tells how a country changes",
}
NAMES = {  # inside a sentence, where the usual rule for the article does not work
    "inflation": "inflation", "deflator_inflation": "inflation of the GDP deflator", "core_inflation": "core inflation", "debt": "government debt", "net_debt": "net government debt",
    "spending": "government spending", "revenue": "government revenue", "human_capital": "human capital per worker", "population": "the population", "output_gap": "short-run output",
}  # fmt: skip
NO_CAUSE = "A line shows how two variables go together. It is no proof of a cause: a third variable can be behind both, and {y} can also act on {x}."


@dataclass(frozen=True)
class Column:
    """A variable of the graph: its column, and perhaps its growth or its change."""

    typed: str
    column: str
    form: str = ""  # "growth" or "change"
    log: bool = False
    own: bool = False
    written: str = ""  # a column of a table, with the capital letters of the student: TFP

    @property
    def known(self):
        return None if self.own and self.column not in VARIABLES else VARIABLES.get(self.column)

    @property
    def percent(self) -> bool:
        return self.form == "growth" or bool(self.known) and self.known.unit.startswith("percent")

    @property
    def money(self) -> bool:
        return self.form != "growth" and bool(self.known) and self.known.unit.startswith("US dollars")

    @property
    def what(self) -> str:
        """The name inside a sentence: the investment rate, or growth of GDP per person."""
        name = (NAMES.get(self.column) or with_article(self.known.what)) if self.known else (self.written or self.column).replace("_", " ")
        return f"the {self.form} of {name}" if self.form else name

    @property
    def unit(self) -> str:
        if self.form == "growth":
            return "percent a year"
        text = self.known.unit.split(",")[0].split(", ")[0] if self.known else ""
        return "percentage points" if self.form and self.percent else text

    @property
    def axis(self) -> str:
        name = self.known.what if self.known else (self.written or self.column).replace("_", " ")
        inside = ", ".join(i for i in (self.unit, "ratio scale" if self.log else "") if i)
        return capital(f"{f'{self.form} of ' if self.form else ''}{name}") + (f" ({inside})" if inside else "")

    @property
    def million(self) -> str:
        """The words after a number of a column in millions: 3,130 million dollars."""
        unit = self.known.unit if self.known and self.form != "growth" else ""
        return " million dollars" if unit.startswith("millions of US dollars") else " million" if unit.startswith("millions of people") else ""

    def number(self, v: float) -> str:
        """The number with its unit, for a point."""
        text = (f"${v:,.0f}" if abs(v) >= 100 else f"${show(v)}") if self.money else show(float(f"{v:.4g}"))
        return text.replace("-", "−") + (" percent" if self.percent and self.unit != "percentage points" else (" point" if text in ("1", "-1", "−1") else " points") if self.percent else self.million)

    def step(self, values: object) -> tuple[float, str]:
        """A step of x for a sentence, not larger than the usual difference between two points: 1 point, 0.1, or $10,000."""
        size = 10.0 ** math.floor(math.log10(float(np.std(np.asarray(values, dtype=float)))))
        size = min(1.0, size) if self.percent else size
        if self.money:
            return size, f"${size:,.0f}" if size >= 1 else f"${show(size)}"
        return size, show(size) + ((" point" if size == 1 else " points") if self.percent else self.million)

    def size(self, v: float, unit: bool = True) -> str:
        """A difference in y: 0.3 points, or $620."""
        text = (f"${abs(v):,.0f}" if abs(v) >= 100 else f"${short(abs(v))}") if self.money else short(abs(v))
        back = (" point" if text == "1" else " points") if self.percent else self.million
        return ("−" if v < 0 else "") + text + (back if unit else "")


def short(v: float) -> str:
    """Two digits say enough about a slope: 0.53, 6.9, 23, but 321"""
    return show(float(f"{v:.3g}" if abs(v) >= 100 else f"{v:.2g}")).replace("-", "−")


# The numbers ------------------------------------------------------------------------------------------------


def _own(table: object, country: str | None) -> pd.DataFrame:
    """The table of a student, with any columns. It needs a column country, or a column year."""
    if isinstance(table, (str, Path)):
        try:
            table = pd.read_csv(table)
        except (OSError, pd.errors.ParserError, UnicodeDecodeError) as wrong:
            raise ValueError(f"The file {str(table)!r} could not be read as a table: {wrong}. data= takes a table of pandas, or the name of a CSV file.") from None
    try:
        t = pd.DataFrame(table).copy()
    except (ValueError, TypeError):
        raise ValueError('data= needs a table, such as data={"country": ["Bolivia", "Peru"], "trust": [12, 10]}.') from None
    if t.index.name:
        t = t.reset_index()
    written = {_plain(c): str(c).replace("_", " ") for c in t.columns}
    t.columns = [_plain(c) for c in t.columns]
    if not {"country", "year"} & set(t.columns):
        raise ValueError(f"Your table needs a column country, or a column year. It has: {', '.join(t.columns)}.")
    if "year" in t:
        year = pd.to_numeric(t.year, errors="coerce")
        if year.isna().any() or (year % 1 != 0).any():
            raise ValueError("The column year of your table needs whole numbers, such as 2023.")
        t["year"] = year.astype(int)
    if "country" in t:
        if (gone := t.country.isna() | (t.country.astype(str).str.strip() == "")).any():
            raise ValueError(f"Row {int(np.argmax(gone)) + 1} of your table has no country. Write its name, or leave out the row.")
        t["country"] = t.country.map(lambda i: match(i, world()) or str(i).strip())
    else:
        t["country"] = country or "My data"
    keys = [i for i in ("country", "year") if i in t]
    if t.duplicated(keys).any():
        one = t[t.duplicated(keys)].iloc[0]
        raise ValueError(f"Your table has more than one row for {the(one.country)}{f' in {one.year}' if 'year' in t else ''}. Keep one of them.")
    for c in [i for i in t if i not in ("country", "code", "year")]:
        if not pd.api.types.is_numeric_dtype(t[c]):
            as_numbers = pd.to_numeric(t[c], errors="coerce")  # "12" is a number too
            if as_numbers.notna().sum() == t[c].notna().sum():
                t[c] = as_numbers
        elif np.isinf(t[c].to_numpy(dtype=float, na_value=np.nan)).any():
            raise ValueError(f"The column {c} of your table has a number without an end. Correct it, or leave it empty.")
        known = VARIABLES.get(c)
        if known and known.never_small and pd.api.types.is_numeric_dtype(t[c]) and len(v := t[c].dropna()) and v.abs().max() <= 1:
            raise ValueError(f"The column {c} is in {known.unit.split(',')[0]}, so write 25 for a quarter, and not 0.25.")
    t.attrs["written"] = written
    return t


def _plain(name: object) -> str:
    return str(name).strip().lower().replace(" ", "_")


class Relationship(Study):
    """What `pm.relationship` gives back."""

    graphs = {"points": "_draw_points", "over time": "_draw_time", "misses": "_draw_misses"}
    tables = {"line": "_line_table", "outliers": "_outliers", "points": "_points_table"}
    own_title: str | None = None  # the one that the student typed
    chosen_years = False  # True when the student typed start= or end=

    def __init__(self, x: str, y: str, country, countries, year, start, end, log, data):
        self._world = data if isinstance(data, pd.DataFrame) and fits(data) else world()
        self.own = None if data is None or fits_any(data) else _own(data, country)
        self.written = {} if self.own is None else self.own.attrs["written"]
        self.own_source = (getattr(data, "attrs", {}) or {}).get("source") or OWN
        logs = self._logs(log)
        self.x, self.y = self._column(x, "x" in logs), self._column(y, "y" in logs)
        if (self.x.column, self.x.form) == (self.y.column, self.y.form):
            raise ValueError(f"x and y are the same variable, {x!r}. Choose two different ones.")
        for name, v in (("year", year), ("start", start), ("end", end)):
            if v is not None and (isinstance(v, bool) or not isinstance(v, (int, np.integer))):
                raise ValueError(f"{name} is a year, such as {name}=2019, and not {v!r}.")
        if year is not None and (start is not None or end is not None):
            raise ValueError("Choose one year with year=, or an average of years with start= and end=, and not both.")
        if start is not None and end is not None and start >= end:
            raise ValueError(f"start={start} needs to be earlier than end={end}. For one year, write year={end}.")
        if country is None and countries is None and self.own is not None and self.own.country.nunique() == 1:
            country = self.own.country.iloc[0]  # the years of one country
        self.over_time = country is not None and countries is None
        self.added = self.usual = False  # the marked country is no member of the group, and: the sample is the usual one
        self.marked = None if self.over_time or country is None else self._one(country)  # one point among the countries
        if self.over_time:
            if year is not None:
                raise ValueError("With country=, every year is one point, so choose the years with start= and end=, and not with year=.")
            self._years(country, start, end)
        else:
            self._countries(countries, year, start, end)
        self.fit = self.fits[self.country] if self.over_time else self._line(self.points)
        self.data = self._data_of(self.points, self.fit)
        self.text = self._said()

    # Reading what the student typed -------------------------------------------------------------------------

    @staticmethod
    def _logs(log: object) -> set[str]:
        if log in (None, False):
            return set()
        if log is True or log == "both":
            return {"x", "y"}
        wanted = {log} if isinstance(log, str) else set(log) if isinstance(log, (list, tuple, set)) else {log}
        if not wanted <= {"x", "y"}:
            raise ValueError(f'log is "x", "y", or "both", and not {log!r}.')
        return wanted

    def _column(self, typed: object, log: bool) -> Column:
        if not isinstance(typed, str):
            raise ValueError(f'x and y are names of variables in quotation marks, such as "investment_rate", and not {typed!r}.')
        name, form = _plain(typed), ""
        for start, kind in (("growth_of_", "growth"), ("change_of_", "change")):
            if name.startswith(start):
                name, form = name.removeprefix(start), kind
        mine = [c for c in self.own if c not in ("country", "code", "year")] if self.own is not None else []
        by_words = {_plain(v.what): k for k, v in reversed(VARIABLES.items())}
        own = name in mine
        if not own and name not in VARIABLES:
            if name in by_words:
                name = by_words[name]
            else:
                known = [*mine, *VARIABLES]
                raise ValueError(f'There is no variable {typed!r}.{suggest(name, known)} pm.data("variables") lists the ones of the library{", and your table has " + listed(mine) if mine else ""}.')
        if own and not pd.api.types.is_numeric_dtype(self.own[name]):
            raise ValueError(f"The column {name} of your table has something that is not a number.")
        if log and form:
            raise ValueError(f"{capital(form)} can be below zero, so it has no logarithm. Leave out log= for {typed!r}.")
        if form and own and "year" not in self.own:
            raise ValueError(f"The {form} of {name} needs a column year in your table.")
        mine = [" ".join(i.split()) for i in (str(typed).replace("_", " ").strip()[len(form) + 4 if form else 0 :], self.written.get(name, ""))]  # "growth of TFP" is about TFP
        return Column(typed, name, form, log, own, next((i for i in mine if i.lower() != i), "") if own else "")

    def _wide(self, c: Column) -> pd.DataFrame | pd.Series:
        """The years below each other, and the countries beside each other. A column of a table without years is one row."""
        if c.own:
            return self.own.pivot(index="year", columns="country", values=c.column) if "year" in self.own else self.own.set_index("country")[c.column]
        return self._world.pivot(index="year", columns="country", values=c.column)

    # Many countries -----------------------------------------------------------------------------------------

    def _countries(self, countries: object, year: int | None, start: int | None, end: int | None) -> None:
        self.graphs = {i: v for i, v in type(self).graphs.items() if i != "over time"}
        self.worlds = ("points", "misses")
        wide = {i: self._wide(c) for i, c in (("x", self.x), ("y", self.y))}
        chosen, self.group = self._chosen(countries)
        self.usual = chosen is None
        if self.marked and chosen is not None and self.marked not in chosen:
            chosen = [*chosen, self.marked]
            self.added = self.group != "countries"
        frames = [w for w in wide.values() if isinstance(w, pd.DataFrame)]
        if not frames and (year is not None or start is not None or end is not None):
            raise ValueError("Your table has no column year, so leave out year=, start=, and end=.")
        if frames:
            both = [w.notna() if chosen is None else w.reindex(columns=chosen).notna() for w in frames]
            years = sorted(set.intersection(*(set(w.index) for w in both)))
            count = {k: int((both[0].loc[k] & both[-1].loc[k].reindex(both[0].columns, fill_value=False)).sum()) for k in years}
            if not any(count.values()):
                raise ValueError(f"The data have no year with both {self.x.what} and {self.y.what} for these countries.")
            good = [k for k in years if count[k] >= COVER * max(count.values())]
            if start is None and end is None:
                year = good[-1] if year is None else year
            elif start is None:
                raise ValueError(f"An average needs its first year too, such as start={end - 20}. For one year, write year={end}.")
            elif end is None:
                end = good[-1]
                if end <= start:
                    raise ValueError(f"The last year with data for many countries is {end}, so start needs an earlier year.")
        self.year, self.start, self.end = year, start, end
        if start is not None and not (self.x.form or self.y.form) and len(frames) == 2:  # both averages take the same years of a country
            both = wide["x"].notna() & wide["y"].reindex_like(wide["x"]).notna()
            wide = {i: w.where(both.reindex_like(w).fillna(False).astype(bool)) for i, w in wide.items()}
        values = {i: self._value(c, wide[i]) for i, c in (("x", self.x), ("y", self.y))}
        t = pd.DataFrame(values).replace([np.inf, -np.inf], np.nan)
        mine = set(self.own.country) if self.own is not None and (self.x.own or self.y.own) else set()
        asked = self.named if chosen is not None else sorted(mine)
        self.unknown = [i for i in asked if i not in t.index or t.loc[i].isna().any()]
        t = t.dropna()
        if chosen is None:
            people = self._world[self._world.year <= (year or end or 9999)].dropna(subset=["population"]).sort_values("year").groupby("country").population.last()
            t = t[[i in mine or i == self.marked or not (people.get(i, LARGE if i in LARGE_TOO else 0.0) < LARGE or i in LEFT_OUT or i == NO_COUNTRY) for i in t.index]]
        else:
            t = t.loc[[i for i in t.index if i in chosen]]
        if self.marked and self.marked not in t.index:
            raise ValueError(f"The data have no complete numbers of {the(self.marked)} for {self.x.what} and {self.y.what}{f' ({when})' if (when := self._when()) else ''}. Choose other years, or another country.")
        t.index.name = "country"
        self.points = self._positive(t.sort_index(), "countries")
        self._enough(len(self.points), "countries")

    def _one(self, name: str) -> str:
        """The name of a country, from the table of the student or from the library."""
        return name if self.own is not None and name in set(self.own.country) else find(name, self._world)

    def _chosen(self, countries: object) -> tuple[list[str] | None, str]:
        """The countries, and how a sentence names them. self.named has the ones that the student typed one by one."""
        self.named = [self.marked] if self.marked else []
        if countries is None:
            return None, "countries"
        if isinstance(countries, str):
            if (found := members(countries)) is None:
                why = suggest(countries, group_names()) if match(countries, self._world) is None else f" For the years of one country, write country={countries!r}."
                raise ValueError(f'countries needs a list, such as countries=["Bolivia", "Peru", "Chile"], or a group, and not {countries!r}.{why} The groups are: {", ".join(group_names())}.')
            return [i for i in found[0] if i not in LEFT_OUT or i == self.marked], found[1]
        try:
            typed = list(countries)
        except TypeError:
            raise ValueError(f'countries needs a list, such as countries=["Bolivia", "Peru", "Chile"], and not {countries!r}.') from None
        names: list[str] = []
        for i in typed:
            inside = members(i) if match(i, self._world) is None and (self.own is None or i not in set(self.own.country)) else None
            if inside:
                names += [k for k in inside[0] if k not in LEFT_OUT]
            else:
                names.append(self._one(i))
                self.named.append(names[-1])
        self.named = list(dict.fromkeys(self.named))
        return list(dict.fromkeys(names)), "countries"

    def _value(self, c: Column, w: pd.DataFrame | pd.Series) -> pd.Series:
        """One number for each country: of one year, an average, or a growth rate."""
        if isinstance(w, pd.Series):
            return w
        a, b = (self.year - 1, self.year) if self.year is not None else (self.start, self.end)
        w = w.reindex(range(min(a, b), b + 1))
        if c.form == "growth":
            return 100 * ((w.loc[b] / w.loc[a]) ** (1 / (b - a)) - 1).where((w.loc[a] > 0) & (w.loc[b] > 0))
        if c.form == "change":
            return w.loc[b] - w.loc[a]
        return w.loc[b] if self.year is not None else w.mean().where(w.notna().sum() >= COVER * len(w))

    def _positive(self, t: pd.DataFrame, what: str) -> pd.DataFrame:
        for i, c in (("x", self.x), ("y", self.y)):
            if c.log and (t[i] <= 0).any():
                bad = [str(k) for k in t.index[t[i] <= 0]]
                some = listed([the(i) for i in bad[:3]])
                where = some if len(bad) < 4 else f"{len(bad)} {what}, such as {some}"
                raise ValueError(f"A logarithm needs numbers above zero, and {c.what} is zero or less in {where}. Leave out log= for {i}.")
        return t

    def _enough(self, n: int, what: str) -> None:
        if n < LEAST:
            lost = f" There are no numbers for {listed([the(i) for i in self.unknown[:5]])}." if what == "countries" and self.unknown else ""
            raise ValueError(f"A line needs at least {LEAST} {what} with both variables, and here are {n}.{lost} Choose other years or more countries.")
        for i, c in (("x", self.x), ("y", self.y)):
            if self.points[i].nunique() < 2:
                raise ValueError(f"{capital(c.what)} is the same in every {'year' if self.over_time else 'country'} here, so there is no line.")

    # The years of one country -------------------------------------------------------------------------------

    def _years(self, country: str, start: int | None, end: int | None) -> None:
        self.worlds = tuple(self.graphs)
        self.year = None
        wide = {i: self._wide(c) for i, c in (("x", self.x), ("y", self.y))}
        for i, c in (("x", self.x), ("y", self.y)):
            if isinstance(wide[i], pd.Series):
                raise ValueError(f"{capital(c.what)} has no years in your table, so it cannot be followed over time.")
            if c.form == "growth":
                w = wide[i].reindex(range(wide[i].index.min(), wide[i].index.max() + 1))
                wide[i] = 100 * w.where(w > 0).pct_change(fill_method=None)
            elif c.form == "change":
                wide[i] = wide[i].reindex(range(wide[i].index.min(), wide[i].index.max() + 1)).diff()
        self.country = self._one(country)
        names = sorted(set(wide["x"].columns) & set(wide["y"].columns))
        self.every: dict[str, pd.DataFrame] = {}
        for i in names:
            t = pd.DataFrame({"x": wide["x"][i], "y": wide["y"][i]}).replace([np.inf, -np.inf], np.nan).dropna()
            t = t[(t.index >= (-9999 if start is None else start)) & (t.index <= (9999 if end is None else end))]
            t.index = [int(k) for k in t.index]
            t.index.name = "year"
            self.every[i] = t
        self.points = self._positive(self.every.get(self.country, pd.DataFrame({"x": [], "y": []})), "years")
        self._enough(len(self.points), "years")
        self.start, self.end = int(self.points.index[0]), int(self.points.index[-1])
        need = min(ENOUGH, len(self.points))
        self.every = {i: t for i, t in self.every.items() if len(t) >= need and t.x.nunique() > 1 and t.y.nunique() > 1 and not (self.x.log and (t.x <= 0).any() or self.y.log and (t.y <= 0).any())}
        self.fits = {i: self._line(t) for i, t in self.every.items()}
        weak = [i for i, f in self.fits.items() if f.alone is not None and i != self.country]  # one year alone makes their line
        self.every, self.fits = ({i: v for i, v in one.items() if i not in weak} for one in (self.every, self.fits))

    # The line -----------------------------------------------------------------------------------------------

    def _line(self, t: pd.DataFrame) -> Fit:
        x, y = (np.log(t[i]) if c.log else t[i] for i, c in (("x", self.x), ("y", self.y)))
        return least_squares(x, y, t.index if self.over_time else None)

    def _data_of(self, t: pd.DataFrame, fit: Fit) -> pd.DataFrame:
        line = fit.line(np.log(t.x) if self.x.log else t.x)
        line = np.exp(line) if self.y.log else line
        out = pd.DataFrame({self.x.typed: t.x, self.y.typed: t.y, "line": line, "distance": 100 * (t.y / line - 1) if self.y.log else t.y - line, "standard_errors": fit.far}, index=t.index)
        return out

    def _effect(self, slope: float, step: float) -> float:
        """The difference in y that belongs to one step of x: in its own unit, or in percent when y has a logarithm."""
        if self.x.log and self.y.log:
            return slope
        if self.y.log:
            return 100 * math.expm1(min(700, slope * step))
        return slope * (math.log(2) if self.x.log else step)

    def _slope_said(self, fit: Fit, x: object) -> str:
        """Where the investment rate is 1 point higher, GDP per person is on average 6.9 percent higher (95 percent interval: 4.8 to 9.1)."""
        step, by = self.x.step(x)
        v, low, high = (self._effect(b, step) for b in (fit.slope, fit.low, fit.high))
        where = "In years in which" if self.over_time else "Where"
        by = "1 percent higher" if self.x.log and self.y.log else "twice as large" if self.x.log else f"{by} higher"
        size = f"{short(abs(v))} percent" if self.y.log else self.y.size(abs(v))
        ends = [short(i) if self.y.log else self.y.size(i, unit=False) for i in (low, high)]
        first = f"{where} {self.x.what} is {by}, {self.y.what} is on average {size} {'higher' if v >= 0 else 'lower'}"
        if fit.alone is not None:
            return f"{first}. This rests on one point alone: without it, {self.x.what} is the same everywhere, and there is no line. So these data cannot say how certain the slope is."
        first += f" (95 percent interval: {ends[0]} to {ends[1]})."
        return first + (" The interval includes zero, so these data do not show a clear slope." if fit.low <= 0 <= fit.high else "")

    def _difference(self, v: float) -> str:
        """The size of a difference in y, with its unit and its sign."""
        return f"{short(v)} percent" if self.y.log else self.y.size(v)

    def _warnings(self, t: pd.DataFrame, fit: Fit) -> list[str]:
        """What makes a line over the years less certain than it looks."""
        with_time = [follows_time(np.log(t[i]) if c.log else t[i], t.index) for i, c in (("x", self.x), ("y", self.y))]
        found = []
        if min(with_time) > 0.5:
            hint = [f'"{"change" if c.percent else "growth"} of {c.column}"' for c in (self.x, self.y) if not c.form]
            what = ["Both are growth rates or changes already, so choose other years with start= and end=, and see whether the line stays.", f"Try {hint[0] if hint else ''} in the place of its level.", f"Compare {listed(hint)} instead."][len(hint)]
            found.append(f"Be careful: both variables move in one direction over the years, and two such series fit a line even when they have nothing to do with each other. {what}")
        elif fit.memory > 0.5:
            found.append("Be careful: when one year lies above the line, the next one usually does too, so the years are not independent, and even this interval can be too narrow.")
        return found

    def _said(self) -> str:
        t, fit, n = self.points, self.fit, self.fit.count
        if self.over_time:
            parts = [f"{capital(the(self.country))}, {span((self.start, self.end))}, {n} years."]
        else:
            parts = [f"{self._count()}{f', {self._when()}' if self._when() else ''}."]
        parts.append(self._slope_said(fit, t.x))
        parts.append(f"The line describes {self._share(fit)} percent of the differences between the {'years' if self.over_time else 'countries'}.")
        if far := self._far(t, fit):
            parts.append(f"Far from the line: {listed([the(str(i)) for i in far])}.")
        k, moved = self._heaviest(fit)
        if moved > 0.5 and fit.alone is None and short(fit.without[k]) != short(fit.slope):
            now, other = (self._difference(self._effect(b, self.x.step(t.x)[0])) for b in (fit.slope, fit.without[k]))
            parts.append(f"One point has much weight: without {the(str(t.index[k]))}, this difference would be {other} and not {now}.")
        if self.over_time:
            parts += self._warnings(t, fit)
        parts += [f"{capital(c.what)} is not the best measure of growth: {OVER_TIME[c.column]}." for c in (self.x, self.y) if not c.own and c.form and c.column in OVER_TIME]
        parts += [f"{capital(c.what)} does not compare {'the years of a country' if self.over_time else 'countries'} well: {why[c.column]}." for c in (self.x, self.y) if not c.own and not c.form and c.column in (why := OVER_TIME if self.over_time else BETWEEN)]
        wide = [i for i, c in (("x", self.x), ("y", self.y)) if not c.log and not c.form and (t[i] > 0).all() and t[i].max() / t[i].min() > 30 and (c.money or c.known and not c.percent)]
        if wide:
            names = [getattr(self, i).what for i in wide]
            parts.append(f'{capital(listed(names))} {"are" if len(names) > 1 or many(names[0]) else "is"} very unequal between the {"years" if self.over_time else "countries"}, so a few points can decide the line. Try log="{wide[0] if len(wide) == 1 else "both"}".')
        if not self.over_time and self.marked:
            v = self.data.loc[self.marked, "line"]
            parts.append(f"In {the(self.marked)}, {self._pair(t.x[self.marked], t.y[self.marked])}, and the line says {self.y.number(v)}.")
        if not self.over_time and self.unknown:
            more = f", and {len(self.unknown) - 8} more" if len(self.unknown) > 8 else ""
            parts.append(f"Without data: {', '.join(the(i) for i in self.unknown[:8]) + more if more else listed([the(i) for i in self.unknown])}.")
            lost = [i for i in self.unknown if match(i, self._world) is None] if not (self.x.own and self.y.own) else []
            if lost:
                near = [k[0] for i in lost if (k := difflib.get_close_matches(i, self._world.country.unique(), 1, 0.8))]
                parts.append(f"The library does not know {listed([repr(i) for i in lost[:3]])}.{f' Did you mean {listed([repr(i) for i in near[:3]])}?' if near else ''}")
        broken = [i for i in LEFT_OUT if i in ([self.country] if self.over_time else t.index) and any(not c.own and c.known.source.startswith("Penn") for c in (self.x, self.y))]
        parts += [f"Be careful with {the(i)}: {LEFT_OUT[i]}." for i in broken]
        if self.own is not None:
            parts.append(small_numbers({c.column: self.own[c.column] for c in (self.x, self.y) if c.own}))
        parts.append(NO_CAUSE.format(x=self.x.what, y=self.y.what))
        return " ".join(p for p in parts if p)

    @staticmethod
    def _share(fit: Fit) -> str:
        """The share of the variation that the line describes, in percent. Only a perfect line gets 100."""
        text = said(100 * fit.r2, 0)
        return "less than 1" if fit.r2 < 0.01 else "more than 99" if text == "100" and fit.r2 < 1 - 1e-9 else text

    def _count(self) -> str:
        """79 countries, or 12 countries in South America, and Bolivia"""
        n = len(self.points)
        return f"{n - 1} {self.group}, and {the(self.marked)}" if self.added else f"{n} {self.group}"

    @staticmethod
    def _heaviest(fit: Fit) -> tuple[int, float]:
        """The point that moves the slope most when it is left out, and by how many standard errors."""
        if fit.alone is not None:
            return fit.alone, math.inf
        moves = np.abs(fit.without - fit.slope)
        k = int(np.nanargmax(moves))
        return k, float(moves[k] / fit.error) if fit.error else 0.0

    @staticmethod
    def _far(t: pd.DataFrame, fit: Fit, most: int = 6) -> list:
        """The points far from the line, the farthest first."""
        order = np.argsort(-np.abs(fit.far))
        return [t.index[k] for k in order[:most] if abs(fit.far[k]) > FAR]

    def _when(self) -> str:
        if self.year is not None:
            return str(self.year)
        return "" if self.start is None else f"averages of {self.start} to {self.end}" if not (self.x.form and self.y.form) else f"{self.start} to {self.end}"

    # The tables ---------------------------------------------------------------------------------------------

    @property
    def title(self) -> str:
        if self.own_title:
            return self.own_title
        where = f"in {the(self.country)}" if self.over_time else f"in {self._count()}" if hasattr(self, "fit") else ""
        t = f"{self._both} {where}"
        return t if re.search(r"\d{4}", self._both) else t + self._years_asked

    @property
    def _both(self) -> str:
        return f"{capital(self.y.what.removeprefix('the '))} and {self.x.what.removeprefix('the ')}"

    @property
    def _years_asked(self) -> str:
        """The years at the end of a title, when the reader chose them. So two graphs of the same variables have two titles."""
        return f", {self.start} to {self.end}" if self.chosen_years and self.start is not None else ""

    def _title_of_years(self, front: str) -> object:
        """The list of countries changes the name in this title."""
        return self.own_title or words(f"{front} in ", THE_NAME, self._years_asked)

    def _source(self, country: str | None = None) -> str:
        found = []
        for c in (self.x, self.y):
            found += [self.own_source] if c.own else source_of(c.column, country or "", self._world).split("; ")
        return "; ".join(dict.fromkeys(found))

    def _sources(self) -> list[dict]:
        rows = []
        years = span((self.start, self.end)) if self.start is not None else str(self.year or "")
        for c in (self.x, self.y):
            rows.append({"variable": c.typed, "what it is": capital(c.known.what) if c.known else "a column of your table", "unit": (c.known.unit if c.known else "") if not c.form else c.unit, "years": years,
                         "source": self.own_source if c.own else source_of(c.column, self.country if self.over_time else "", self._world)})  # fmt: skip
        return rows

    def _line_table(self) -> Table:
        fit, x, y = self.fit, f"{'the logarithm of ' if self.x.log else ''}{self.x.what}", f"{'the logarithm of ' if self.y.log else ''}{self.y.what}"
        k, _ = self._heaviest(fit)
        by, more = self.x.step(self.points.x) if not self.x.log and abs(fit.slope) < 0.01 else (1.0, "1")
        if by <= 1:
            by, more = 1.0, "1"
        how = f"Newey and West, neighboring years up to {fit.lags} apart are alike" if self.over_time else "robust (HC3), countries differ in their distance from the line"
        rows = [
            ("slope", f"of {y}, for {more} more of {x}", by * fit.slope), ("standard error", how, by * fit.error), ("lower end", "of the 95 percent interval", by * fit.low), ("upper end", "of the 95 percent interval", by * fit.high),
            ("simple error", "the standard error if all points were independent and equally spread", by * fit.plain), ("constant", "the line at zero", fit.constant), ("R²", "share of the variation that the line describes", fit.r2),
            ("points", "years" if self.over_time else self.group if not self.added else "countries", float(fit.count)), ("without one", f"the slope without {the(str(self.points.index[k]))}, the point with most weight", by * float(fit.without[k])),
        ]  # fmt: skip
        if self.over_time:
            rows.append(("memory", "correlation of the distance from the line with the one of the year before", fit.memory))
        if fit.alone is not None:  # these numbers do not exist when one point makes the line
            rows = [r for r in rows if r[0] not in ("standard error", "lower end", "upper end", "simple error", "without one")]
        made = pd.DataFrame({"meaning": [r[1] for r in rows], "value": [r[2] for r in rows]}, index=[r[0] for r in rows])
        chosen = "" if self.over_time else "Every country counts the same, large or small. "
        if self.usual and not (self.x.own and self.y.own):
            chosen += f"Without a list of countries, the ones with fewer than 1 million people and Venezuela are left out{', but never a country of your table' if self.own is not None else ''}. "
        elif not self.over_time and self.group != "countries":
            chosen += "The group has its members of today. "
        if self.start is not None and not self.over_time and not (self.x.form and self.y.form):
            n = self.end - self.start + 1
            chosen += f"An average needs numbers for at least {math.ceil(COVER * n)} of the {n} years{', and both averages of a country use the same years' if not (self.x.form or self.y.form) else ''}. "
        return Table(self.title, made, self.text, note=f"{chosen}Data: {self._source(self.country if self.over_time else None)}")

    def _heads(self) -> dict[str, str]:
        return {self.x.typed: self.x.unit, self.y.typed: self.y.unit, "line": "what the line says", "distance": "from the line, percent" if self.y.log else "from the line", "standard_errors": "the same, in standard errors"}

    def _rounded(self, t: pd.DataFrame) -> pd.DataFrame:
        return t.apply(lambda col: [clean(float(f"{v:.4g}")) for v in col]).assign(standard_errors=[rounded(v) for v in t.standard_errors])

    def _outliers(self) -> Table:
        far = self._far(self.points, self.fit, 20)
        t = self._rounded(self.data.loc[far] if far else self.data.iloc[np.argsort(-np.abs(self.fit.far))[:5]])
        t.index = [str(i) for i in t.index]
        t.index.name = self.points.index.name
        usual = f"In a sample of this size, about {max(1, round(0.0124 * self.fit.count))} would lie that far by chance."
        note = f"More than {FAR} standard errors from the line, with this point left out of the line. {usual}" if far else f"No point is more than {FAR} standard errors from the line. These five are the farthest."
        return Table(f"Far from the line: {self.title if self.own_title or self.y.written and not self.y.form else small_start(self.title)}", t, meaning=self._heads(), note=note)

    def _points_table(self, every: int | None = None) -> Table:
        t = self._rounded(self.data)
        if not self.over_time and every is None and len(t) > 12:
            return Table(self.title, t.head(12), meaning=self._heads(), note=f"The first 12 of {len(t)} countries. With every=1, the table shows all of them.")
        return Table(self.title, t, meaning=self._heads(), every=every)

    # The graphs ---------------------------------------------------------------------------------------------

    def _draw_points(self, country: str | None = None) -> Graph:
        return self._cloud_of_years(country) if self.over_time else self._cloud_of_countries(country)

    def _draw_misses(self, country: str | None = None) -> Graph:
        return self._misses_of_years(country) if self.over_time else self._misses_of_countries(country)

    @staticmethod
    def _at(c: Column, v: object) -> np.ndarray:
        """The place on the axis: a ratio scale counts in powers of two."""
        return np.log2(np.asarray(v, dtype=float)) if c.log else np.asarray(v, dtype=float)

    def _band(self, t: pd.DataFrame, fit: Fit, n: int = 24) -> tuple[list, list, list, list]:
        """The line from the first point to the last one, and the area of its interval."""
        x = np.log(t.x.to_numpy()) if self.x.log else t.x.to_numpy()
        grid = np.linspace(x.min(), x.max(), n)
        middle, wide = fit.line(grid), fit.band(grid)
        fx, fy = (1 / math.log(2) if c.log else 1 for c in (self.x, self.y))
        return [numbers(v, 5) for v in (fx * grid[[0, -1]], fy * middle[[0, -1]], fx * np.concatenate([grid, grid[::-1]]), fy * np.concatenate([middle + wide, (middle - wide)[::-1]]))]

    def _axis(self, c: Column, at: np.ndarray) -> tuple[list[float], dict]:
        room = 0.06 * float(np.ptp(at)) or 1.0
        low, high = float(at.min()) - room, float(at.max()) + room
        if c.log:
            places, names = ratio_ticks(2**low, 2**high, c.money)
            return [low, high], {"tickvals": places, "ticktext": names, "zeroline": False}
        return [low, high], {"tickprefix": "$" if c.money else "", "tickformat": ","} if abs(at).max() >= 1000 or c.money else {}

    def _here(self, country: str | None) -> str:
        names = [str(i) for i in self.points.index]
        if country is None and self.marked:
            return self.marked
        if country is None:
            return "Bolivia" if "Bolivia" in names else names[0]
        if country in names:
            return country
        return find(country, self._world, names, " for these two variables")

    def _subtitle(self) -> str:
        if self.fit.alone is not None:
            return "the line of least squares, which rests on one point alone"
        return "the line of least squares, and its 95 percent interval" + (" with robust standard errors" if not self.over_time else " with the standard errors of Newey and West")

    def _cloud_of_countries(self, country: str | None) -> Graph:
        t, fit, names = self.points, self.fit, list(self.points.index)
        d, places = paper(self._here(country), names)
        me = d.now("me")
        ends, line, around, area = self._band(t, fit)
        if fit.alone is None:
            d.data.append({"type": "scatter", "mode": "lines", "x": around, "y": area, "fill": "toself", "fillcolor": "rgba(29,95,180,0.13)", "line": {"width": 0}, "hoverinfo": "skip"})
        d.line(ends, line, INK, "", width=2)
        px, py = self._at(self.x, t.x), self._at(self.y, t.y)
        xs, ys = d.table("x", numbers(px, 5)), d.table("y", numbers(py, 5))
        told = [f"{self.x.axis.split(' (')[0]}: {self.x.number(a)}<br>{self.y.axis.split(' (')[0]}: {self.y.number(b)}" for a, b in zip(t.x, t.y, strict=True)]
        far = self._far(t, fit)
        for i, place in _places_of(far, [names.index(i) for i in far], px, py).items():
            k = names.index(i)
            d.note(float(numbers([px[k]], 5)[0]), float(numbers([py[k]], 5)[0]), if_positive(calc("-", calc("size", calc("-", me, k)), 0.5), i, ""), "#6f6f6f", **place, font={"size": 11, "color": "#6f6f6f"})
        named_points(d, xs, ys, names, told, "%{customdata}", words("<b>", NAME, "</b><br>", pick(me, d.table("told", told))))
        for one, c, at in (("xaxis", self.x, px), ("yaxis", self.y, np.concatenate([py, line]))):
            ends_, more = self._axis(c, at)
            d.layout[one] = axis(two_lines(c.axis, 52) if one == "yaxis" else c.axis, range=[clean(float(f"{v:.6g}")) for v in ends_], **more)
        d.layout["margin"] |= {"r": 24}
        line_ = self.data.line
        each = [f"{capital(the(i))}: {self._pair(t.x[i], t.y[i])}, and the line says {self.y.number(line_[i])}." for i in names]
        d.source = f"{self._count()}{', ' + self._when() if self._when() else ''}. Data: {self._source()}"
        first = words(self._slope_said(fit, t.x), f" {_r2(fit)} ", pick(me, d.table("each", each)))
        return d.finish(self.title, d.story([], [], "Which countries lie far from the line? The line is no proof of a cause.", [], first), [], [], self._subtitle(), places=places, height=480)

    def _pair(self, a: float, b: float) -> str:
        return f"{self.x.what} was {self.x.number(a)}, {self.y.what} was {self.y.number(b)}"

    def _misses_of_countries(self, country: str | None) -> Graph:
        """The distance of each country from the line: is it larger for some x than for others?"""
        t, names = self.data, list(self.data.index)
        d, places = paper(self._here(country), names)
        me = d.now("me")
        px, miss = self._at(self.x, t[self.x.typed]), t.distance.to_numpy()
        height = np.log2(1 + miss / 100) if self.y.log else miss  # twice as much and half as much are equally far on a ratio scale
        xs, ys = d.table("x", numbers(px, 5)), d.table("miss", numbers(height))
        told = [f"distance from the line: {self._distance(v)}" for v in miss]
        colors = [ALONG if abs(f) > FAR else GRAY for f in self.fit.far]
        named_points(d, xs, ys, names, told, "%{customdata}", words("<b>", NAME, "</b><br>", pick(me, d.table("told", told))), colors)
        ends, more = self._axis(self.x, px)
        d.layout["xaxis"] = axis(self.x.axis, range=[clean(float(f"{v:.6g}")) for v in ends], **more)
        top = 1.1 * float(np.abs(height).max())
        marks = {"tickvals": list(range(-math.floor(top), math.floor(top) + 1))} if self.y.log and top >= 1 else {}
        if marks:
            marks["ticktext"] = [f"{2**k} ×" if k >= 0 else f"1/{2**-k} ×" for k in marks["tickvals"]]
        name = "Compared with the line (ratio scale)" if self.y.log else f"Distance from the line ({'points' if self.y.percent else self.y.unit or 'units of y'})"
        d.layout["yaxis"] = axis(name, range=[-clean(float(f"{top:.5g}")), clean(float(f"{top:.5g}"))], zerolinewidth=1.6, **marks)
        d.layout["margin"] |= {"r": 24}
        d.legend = [{"mark": "point", "text": f"more than {FAR} standard errors away", "color": ALONG, "show": True}] if ALONG in colors else []
        each = [f"{capital(the(i))} lies {self._distance(abs(v))} {'above' if v >= 0 else 'below'} the line." for i, v in zip(names, miss, strict=True)]
        d.source = f"Data: {self._source()}"
        return d.finish(f"What the line leaves open: {self.title if self.own_title or self.y.written and not self.y.form else small_start(self.title)}",
                        d.story([], [], "Are the distances larger on one side of the picture? Then simple standard errors are wrong, and robust ones are right. What else differs between these countries?", [], words(pick(me, d.table("each", each)))),
                        [], [], "", places=places, height=440)  # fmt: skip

    def _distance(self, v: float) -> str:
        return f"{said(v)} percent" if self.y.log else self.y.size(v)

    def _cloud_of_years(self, country: str | None) -> Graph:
        names = sorted(self.every)
        me_name = self.country if country is None else find(country, self._world, names, " for these two variables")
        d, places = paper(me_name, names)
        me = d.now("me")

        def row(name: str, values: list) -> dict:
            return pick(me, d.table(name, values))

        bands = [self._band(self.every[i], self.fits[i], 12) for i in names]
        at = {c: [self._at(c, self.every[i][k]) for i in names] for c, k in ((self.x, "x"), (self.y, "y"))}
        seen = {self.x: at[self.x], self.y: [np.concatenate([v, b[1]]) for v, b in zip(at[self.y], bands, strict=True)]}
        years = [[str(k) for k in self.every[i].index] for i in names]
        d.data.append({"type": "scatter", "mode": "lines", "x": row("around", [b[2] for b in bands]), "y": row("area", [b[3] for b in bands]), "fill": "toself", "fillcolor": "rgba(29,95,180,0.13)", "line": {"width": 0}, "hoverinfo": "skip"})
        xs, ys = (row(k, [numbers(v, 5) for v in at[c]]) for c, k in ((self.x, "x"), (self.y, "y")))
        d.line(row("ends", [b[0] for b in bands]), row("line", [b[1] for b in bands]), INK, "", width=2)
        shown = [f"%{{{k}:,.4~g}}" if not c.log else f"%{{customdata[{n}]:,.4~g}}" for n, (k, c) in enumerate((("x", self.x), ("y", self.y)))]
        hover = "<br>".join(f"{c.axis.split(' (')[0]}: {'$' if c.money else ''}{v}{' percent' if c.percent and c.unit != 'percentage points' else ' points' if c.percent else ''}" for c, v in zip((self.x, self.y), shown, strict=True))
        real = {"customdata": row("real", [[list(p) for p in zip(numbers(self.every[i].x), numbers(self.every[i].y), strict=True)] for i in names])} if self.x.log or self.y.log else {}
        d.data.append({"type": "scatter", "mode": "markers", "x": xs, "y": ys, "text": row("years", years), "marker": {"color": BLUE, "size": 8, "opacity": 0.75, "line": {"color": "white", "width": 1}}, "hovertemplate": f"<b>%{{text}}</b><br>{hover}<extra></extra>", **real})
        labels = []
        for i in names:
            fit, index = self.fits[i], list(self.every[i].index)
            order = np.argsort(-np.abs(fit.far))[:4]
            keep = {index[0], index[-1], *(index[k] for k in order)}
            labels.append([str(k) if k in keep else "" for k in index])
        d.data.append({"type": "scatter", "mode": "text", "x": xs, "y": ys, "text": row("labels", labels), "textposition": "top center", "textfont": {"size": 11, "color": "#6f6f6f"}, "hoverinfo": "skip"})
        for one, c in (("xaxis", self.x), ("yaxis", self.y)):
            shapes = [self._axis(c, v) for v in seen[c]]
            more = {}
            for key in ("tickvals", "ticktext"):
                if key in shapes[0][1]:
                    more[key] = row(f"{one} {key}", [s[1][key] for s in shapes])
            more |= {k: v for k, v in max((s[1] for s in shapes), key=len).items() if k not in more}
            d.layout[one] = axis(two_lines(c.axis, 52) if one == "yaxis" else c.axis, range=[row(f"{one} {k}", [clean(float(f"{s[0][k]:.6g}")) for s in shapes]) for k in (0, 1)], **more)
        d.layout["margin"] |= {"r": 24}
        each = []
        for i in names:
            t, fit = self.every[i], self.fits[i]
            each.append(" ".join([f"{capital(the(i))}, {span((int(t.index[0]), int(t.index[-1])))}, {len(t)} years.", self._slope_said(fit, t.x), _r2(fit), *self._warnings(t, fit)]))
        d.source = f"Each point is one year. {self._subtitle()[0].upper() + self._subtitle()[1:]}. Data: {self._source(self.country)}"
        return d.finish(self._title_of_years(self._both),
                        d.story([], [], "Which years lie far from the line? The line is no proof of a cause.", [], words(row("each", each))), [], [], "", **({"places": places} if len(names) > 1 else {}), height=480)  # fmt: skip

    def _draw_time(self, country: str | None = None) -> Graph:
        """Both variables over the years, each one measured from its own average in standard deviations."""
        names = sorted(self.every)
        me = self.country if country is None else find(country, self._world, names, " for these two variables")
        lines = []
        for k, c, color in (("x", self.x, INK), ("y", self.y, BLUE)):
            lines.append(Line(c.axis.split(" (")[0], {i: _usual(np.log(t[k]) if c.log else t[k]) for i, t in self.every.items()}, color))
        told = {}
        for i, t in self.every.items():
            v = [follows_time(np.log(t[k]) if c.log else t[k], t.index) for k, c in (("x", self.x), ("y", self.y))]
            told[i] = f"In {the(i)}, a straight line over the years alone describes {said(100 * v[0], 0)} percent of the variation of {self.x.what}, and {said(100 * v[1], 0)} percent of the one of {self.y.what}." + (
                " Both variables follow time, so their relationship can be an accident." if min(v) > 0.5 else "")  # fmt: skip
        return lines_over_years(me, names, lines, told, title=self._title_of_years(f"{self._both} over the years"), axis_title="Distance from the average (standard deviations)", unit="",
                                still="Do the two lines turn in the same years, or do they only drift in one direction?", least=2, narrow=True, source=f"Each variable is measured from its own average, in its own standard deviations, so both fit in one picture. Data: {self._source(self.country)}")  # fmt: skip

    def _misses_of_years(self, country: str | None) -> Graph:
        names = sorted(self.every)
        me = self.country if country is None else find(country, self._world, names, " for these two variables")
        away = {i: self._data_of(self.every[i], self.fits[i]).distance for i in names}
        unit = " percent" if self.y.log else " points" if self.y.percent else ""
        told = {i: f"In {the(i)}, the distance from the line has a correlation of {said(self.fits[i].memory, 2)} with the one of the year before." + (" The years are not independent of each other." if self.fits[i].memory > 0.3 else "") for i in names}
        return lines_over_years(me, names, [Line("distance from the line", away, BLUE, "bar")], told, title=f"What the line leaves open: {self.own_title}" if self.own_title else self._title_of_years("What the line leaves open"), axis_title=f"Distance from the line ({unit.strip() or self.y.unit or 'units of y'})", unit=unit, narrow=True,
                                still="Do years above the line follow each other? Then simple standard errors are too small, and the ones of Newey and West allow for it.", source=f"Data: {self._source(self.country)}")  # fmt: skip


def _places_of(names: list[str], at: list[int], px: np.ndarray, py: np.ndarray) -> dict[str, dict]:
    """Where the name of a point stands: beside it, above it, or below it, and never on another name. A phone is narrow, so it decides."""
    wide, high = 270 / (float(np.ptp(px)) or 1), 340 / (float(np.ptp(py)) or 1)
    boxes: list[tuple[float, float, float, float]] = []
    found = {}
    for name, k in zip(names, at, strict=True):
        x, y, w = wide * (px[k] - px.min()), high * (py[k] - py.min()), 6.2 * len(name)
        right = px[k] > px.min() + 0.75 * np.ptp(px)
        beside = [(x - 8 - w, y - 7, "right", -8, 0), (x + 8, y - 7, "left", 8, 0)][:: 1 if right else -1]
        for x0, y0, anchor, dx, dy in [*beside, (x - w / 2, y + 7, "center", 0, 14), (x - w / 2, y - 21, "center", 0, -14)]:
            if x0 > -20 and x0 + w < 310 and not any(x0 < b and a < x0 + w and y0 < d and c < y0 + 14 for a, b, c, d in boxes):
                boxes.append((x0, x0 + w, y0, y0 + 14))
                found[name] = {"xanchor": anchor, "yanchor": "middle", "xshift": dx, **({"yshift": dy} if dy else {})}
                break
    return found


def _r2(fit: Fit) -> str:
    if fit.r2 < 1 - 1e-9 and said(fit.r2, 2) == "1":
        return "R² is more than 0.99."
    return f"R² = {said(fit.r2, 2)}." if fit.r2 >= 0.01 else "R² is less than 0.01."


def _usual(s: pd.Series) -> pd.Series:
    return (s - s.mean()) / s.std(ddof=0)


def fits_any(table: object) -> bool:
    return isinstance(table, pd.DataFrame) and fits(table)


def relationship(
    x: str, y: str, country: str | None = None, countries: list[str] | str | None = None, year: int | None = None, start: int | None = None, end: int | None = None,
    log: str | bool | None = None, data: object = None, title: str | None = None,
) -> Relationship:  # fmt: skip
    """How two variables go together, across countries or over the years of one country: the points, a line, and how sure we can be about its slope.

    pm.relationship("investment_rate", "gdp_per_person", year=2019, log="y")                     countries in one year
    pm.relationship("human_capital", "gdp_per_person", log="y").plot(country="Japan")            the newest year, and one country with its name
    pm.relationship("money_growth", "inflation", start=2000, end=2023)                            averages over the years
    pm.relationship("growth", "change of unemployment", country="United States")                  the years of one country
    pm.relationship("growth of population", "growth of real_gdp", start=1990, end=2019, countries="OECD")
    pm.relationship("money_growth", "inflation", start=2000, countries="Latin America and Caribbean", country="Bolivia")

    The line is the one of least squares. Its interval fits the sample: robust standard errors (HC3) across countries, and the
    ones of Newey and West over the years of one country. A line is no proof of a cause.

    x, y: the names of two variables of pm.data("variables"), or two columns of your table. "growth of real_gdp" is its
        growth in percent a year, and "change of unemployment" is its change from one year to the next. With start and end,
        the growth is the average rate between the two years, and the change is the one between them.
    country: follow the years of this country. Together with countries=, it is the marked point among them.
    countries: a list of countries, "all", or a group: "OECD", "G7", "G20", "euro area", a region such as "South Asia", or an
        income level such as "low income". A group has its members of today, and a list can hold groups too. Without
        countries=, you get all countries with at least 1 million people. Venezuela stands in the graph only when you name it.
    year: compare the countries in this year. Without it, the newest year with data for most countries.
    start, end: compare the averages of these years, or with country= alone, choose the years. An average needs numbers for 90
        percent of the years, and the averages of x and y take the same years of a country.
    log: "x", "y", or "both" for a logarithm. Good for GDP per person and for population, which differ by large factors.
    data: your own table with a column country, a column year, or both. A variable that it does not have comes from the library.
        No country of your table is left out because it is small.
    title: your own title for the graph and the tables. Two graphs of the same variables need different ones.

    Its graphs are .plot("points"), .plot("misses"), and with country= also .plot("over time").
    Its tables are .table("line"), .table("outliers"), .table("points").
    """
    made = Relationship(x, y, country, countries, year, start, end, log, data)
    if title is not None and (not isinstance(title, str) or not title.strip()):
        raise ValueError('title= is a text, such as title="Without controls".')
    made.own_title, made.chosen_years = title, start is not None or end is not None
    return made


__all__ = ["Relationship", "relationship"]
