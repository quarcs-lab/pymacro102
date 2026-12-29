"""The facts of the book: each function draws one topic with true data, and its arguments choose the data.

pm.facts.income_per_person()                                   the figure of the book
pm.facts.income_per_person(["Bolivia", "Japan"], start=1950)   other countries, other years
"""

from __future__ import annotations

import inspect
import math
from dataclasses import dataclass, field
from functools import lru_cache

import numpy as np
import pandas as pd

from pymacro102 import _data
from pymacro102._facts import OWN, find, listed, match, own_table, span, world
from pymacro102._live import NAME, Graph, pick, words
from pymacro102._look import ALONG, BLUE, GAP, GRAY, GUESS, INK, SHIFT, axis
from pymacro102._study import Study, said
from pymacro102._table import Table
from pymacro102._words import capital, clean, show, suggest, the
from pymacro102.models.relationship import Relationship
from pymacro102.models.truedata import numbers
from pymacro102.models.yearlines import paper, ratio_ticks

COLORS = (BLUE, ALONG, SHIFT, INK, GUESS, GAP, "#5a7d9a", "#b0413e")
MANY = len(COLORS)  # more countries are gray lines around their middle
FEWEST = 3  # countries for the middle of a group
COVER = 0.9
FORMS = {  # what the student types, and what it is
    "level": "the numbers themselves", "growth": "growth in percent a year", "log": "a ratio scale: equal distances are equal changes in percent, and the table has natural logarithms",
    "index": "the first year is 100", "relative": "the United States is 100 in each year", "change": "the change from one year to the next, in percentage points",
}  # fmt: skip
FITS = {"amount": ("level", "growth", "log", "index", "relative"), "rate": ("level", "change")}
WHY_NOT = {
    ("rate", "growth"): "{what} is already a percentage, and the growth of a percentage is easy to misread. Its change in percentage points is clear",
    ("rate", "log"): "{what} can be zero or below, and such a number has no logarithm",
    ("rate", "index"): "{what} is a percentage and can be zero, so it is no good base for an index",
    ("rate", "relative"): "{what} can be zero in the United States, so a ratio has no clear meaning",
    ("amount", "change"): "a change in dollars grows with the size of the economy",
}  # fmt: skip
INSTEAD = {("rate", "growth"): "change", ("rate", "log"): "level", ("rate", "index"): "level", ("rate", "relative"): "level", ("amount", "change"): "growth"}
WORDS_OF_FORM = {"levels": "level", "growth rate": "growth", "growth rates": "growth", "logs": "log", "logarithm": "log", "ratio": "log", "ratio scale": "log", "indexes": "index", "changes": "change", "relative to the united states": "relative"}
CLUBS = {"oecd": "members of the OECD", "g7": "members of the G7", "g20": "members of the G20", "euro area": "members of the euro area"}
BY = ("region", "income", "decade")
NO_MODEL = {
    "simulate": "Data have already happened, so there is nothing to simulate", "predict": "A prediction needs a model", "check": "There is no equation of yours to check here",
    "equations": "Data have no equations", "steps": "Data have no equations to solve step by step", "solve": "Data have no equations to solve",
}  # fmt: skip


@lru_cache
def groups() -> pd.DataFrame:
    return _data._file("groups.csv")


@lru_cache
def long_run() -> pd.DataFrame:
    return _data._file("long_run.csv").rename(columns={"income_per_person": "income"})


# Which countries, and which years ---------------------------------------------------------------------------


def group_names() -> list[str]:
    g = groups()
    return ["all", *(k.upper() if k != "euro area" else k for k in CLUBS), *sorted(i for i in g.region.dropna().unique() if "aggregate" not in i), "high income", "upper middle income", "lower middle income", "low income"]


def members(name: str) -> tuple[list[str], str] | None:
    """The countries of a group, and how a sentence names them. None when it is no group."""
    g, word = groups(), " ".join(name.lower().replace("&", "and").replace("_", " ").split())
    if word == "all":
        return list(g.country), "countries"
    if word in ("euro", "eurozone"):
        word = "euro area"
    if word in CLUBS:
        return list(g[g["euro" if word == "euro area" else word]].country), CLUBS[word]
    if word.endswith(" income"):
        rows = g[g.income == word.removesuffix(" income")]
        return (list(rows.country), f"{word} countries") if len(rows) else None
    rows = g[g.region.str.lower() == word]
    return (list(rows.country), f"countries in {rows.region.iloc[0]}") if len(rows) else None


@dataclass
class Who:
    """The countries of one call."""

    names: list[str]
    words: str = ""  # of a group: members of the OECD
    marked: str | None = None
    asked: list[str] = field(default_factory=list)  # each one was typed by its name
    added: bool = False  # the marked country is no member of the group


def who(country: str | None, countries: object, usual: list[str], table: pd.DataFrame) -> Who:
    if countries is None:
        names = [find(country, table)] if country is not None else list(usual)
        return Who(names, marked=names[0] if country is not None else None, asked=names)
    marked = None if country is None else find(country, table)
    if isinstance(countries, str):
        if (found := members(countries)) is not None:
            names, text = found
            return Who(list(dict.fromkeys([*names, *([marked] if marked else [])])), text, marked, [marked] if marked else [], marked is not None and marked not in names)
        if match(countries, table) is None:
            raise ValueError(f"There is no country and no group {countries!r}.{suggest(countries, [*group_names(), *table.country.unique()])} The groups are: {', '.join(group_names())}.")
        countries = [countries]
    try:
        typed = list(countries)
    except TypeError:
        raise ValueError(f'countries needs a name, a group, or a list, such as ["Bolivia", "Japan"], and not {countries!r}.') from None
    names: list[str] = []
    for i in typed:
        inside = members(i) if isinstance(i, str) and match(i, table) is None else None
        names += inside[0] if inside else [find(i, table)]
    return Who(list(dict.fromkeys([*names, *([marked] if marked else [])])), "", marked, names)


def when(year: int | None, start: int | None, end: int | None) -> None:
    for name, v in (("year", year), ("start", start), ("end", end)):
        if v is not None and (isinstance(v, bool) or not isinstance(v, (int, np.integer))):
            raise ValueError(f"{name} is a year, such as {name}=1990, and not {v!r}.")
    if year is not None and (start is not None or end is not None):
        raise ValueError("Choose one year with year=, or a period with start= and end=, and not both.")
    if start is not None and end is not None and start >= end:
        raise ValueError(f"start={start} needs to be earlier than end={end}. For one year, write year={end}.")


def form_of(typed: object, kind: str, what: str) -> str:
    word = " ".join(str(typed).lower().replace("_", " ").split())
    word = WORDS_OF_FORM.get(word, word)
    if word not in FORMS:
        raise ValueError(f"There is no form {typed!r}.{suggest(word, FITS[kind])} Here you can choose: {', '.join(FITS[kind])}.")
    if word not in FITS[kind]:
        raise ValueError(f'{capital(WHY_NOT[kind, word].format(what=what))}. Try form="{INSTEAD[kind, word]}".')
    return word


# What all topics share --------------------------------------------------------------------------------------


class Facts(Study):
    """The answer of a function of `pm.facts`."""

    function = ""
    model = ""  # the model of the book for this topic
    typed: dict

    def change(self, **new: object):
        """The same topic with other countries, years, or forms. What you do not write stays as it is."""
        known = list(inspect.signature(globals()[self.function]).parameters)
        for i in new:
            if i not in known:
                raise ValueError(f"There is no argument {i!r} here.{suggest(i, known)} You can change: {', '.join(known)}.")
        old = dict(self.typed)
        if new.get("year") is not None:
            old |= {i: None for i in ("start", "end") if i in old}
        elif any(new.get(i) is not None for i in ("start", "end")) and "year" in old:
            old["year"] = None
        return globals()[self.function](**(old | new))

    def python(self):
        """The same call, and the same numbers with pandas."""
        from pymacro102._model import Code

        kept = ", ".join(f"{k}={v!r}" for k, v in self.typed.items() if v is not None and k != "data")
        return Code(f"import pymacro102 as pm\n\nfacts = pm.facts.{self.function}({kept})\nnumbers = facts.data        # a table of pandas\nnumbers.to_csv(\"{self.function}.csv\")\nfacts.plot()")

    def __getattr__(self, word: str):
        if word in NO_MODEL:
            hint = f' The model of this topic can: pm.{self.model}(country="Bolivia").{word}()' if self.model else ""
            raise AttributeError(f"{NO_MODEL[word]}.{hint} Here you have .plot(), .table(), .change(), .compare(), .sources(), and .data.")
        return super().__getattr__(word)


# A path over time -------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class What:
    """A variable of a topic."""

    column: str
    name: str  # inside a sentence: income per person
    unit: str
    kind: str
    money: bool = False
    source: str = ""


class OverTime(Facts):
    """One line for each country, or one line for each group of countries."""

    graphs = {"over time": "_draw"}
    tables = {"years": "_years_table", "countries": "_countries_table"}

    def __init__(self, function: str, what: What, table: pd.DataFrame, usual: list[str], typed: dict, model: str = "", story: str = ""):
        self.function, self.what, self.typed, self.model, self.story = function, what, typed, model, story
        when(None, typed["start"], typed["end"])
        self.form = form_of(typed["form"], what.kind, what.name)
        self.by = self._by(typed["by"])
        own = typed.get("data")
        self.own = own is not None
        self.who = who(typed["country"], typed["countries"], usual, table)
        wide = table.pivot(index="year", columns="country", values=what.column).dropna(how="all")
        wide = wide.reindex(range(int(wide.index.min()), int(wide.index.max()) + 1))
        first, last = typed["start"] or int(wide.index.min()), typed["end"] or int(wide.index.max())
        self.missing = [i for i in self.who.asked if i not in wide or wide[i].loc[first:last].notna().sum() < 2]
        names = [i for i in self.who.names if i in wide and wide[i].loc[first:last].notna().sum() >= 2]
        if not names:
            raise ValueError(f"The data have no {what.name} for {listed([the(i) for i in self.who.names[:3]])} between {first} and {last}. They begin in {int(wide.index.min())} and end in {int(wide.index.max())}.")
        self.levels = wide[names]
        self.path = self._formed(wide, names).loc[first:last].dropna(how="all")
        if self.by == "decade":
            self.path = self._decades(first, last)
        elif self.by:
            self.path = self._middles()
        self.data = self.path.copy()
        self.start, self.end = int(self.path.index.min()), int(self.path.index.max())
        self.worlds = ("over time",) if self._crowd else ()
        self.text = self._said()

    @property
    def _crowd(self) -> bool:
        return self.path.shape[1] > MANY

    @staticmethod
    def _by(typed: object) -> str | None:
        if typed is None:
            return None
        word = str(typed).lower().removesuffix(" group").removesuffix("s")
        if word not in BY:
            raise ValueError(f'by is "region", "income", or "decade", and not {typed!r}.')
        return word

    def _formed(self, w: pd.DataFrame, names: list[str]) -> pd.DataFrame:
        if self.form == "growth":
            return 100 * w[names].pct_change(fill_method=None)
        if self.form == "change":
            return w[names].diff()
        if self.form == "relative":
            return 100 * w[names].div(w["United States"], axis=0)
        if self.form == "index":
            begin = self.typed["start"]
            base = w[names].loc[begin] if begin else w[names].bfill().iloc[0]
            return 100 * w[names] / base
        return w[names]

    def _decades(self, first: int, last: int) -> pd.DataFrame:
        """One number for each ten years: an average, or the constant rate of growth that gives the same rise."""
        rows = {}
        for a in range(first // 10 * 10, last + 1, 10):
            if self.form == "growth":
                w = self.levels.loc[max(a, first) : min(a + 10, last)].dropna(how="all")
                if len(w) >= 5:
                    rows[a] = 100 * ((w.iloc[-1] / w.iloc[0]) ** (1 / (w.index[-1] - w.index[0])) - 1)
            elif len(w := self.path.loc[max(a, first) : min(a + 9, last)]) >= 5:
                rows[a] = w.mean().where(w.notna().sum() >= COVER * len(w))
        return pd.DataFrame(rows).T.rename_axis("decade")

    def _middles(self) -> pd.DataFrame:
        """The median country of each group, always of the same countries, so that a line does not move because a country comes in."""
        g = groups().set_index("country")
        column = g["region" if self.by == "region" else "income"]
        full = self.path.dropna(axis=1, thresh=math.ceil(COVER * len(self.path)))
        self.count = {}
        out = {}
        order = ["high", "upper middle", "lower middle", "low"] if self.by == "income" else sorted(column.dropna().unique())
        for name in order:
            mine = [i for i in full if column.get(i) == name]
            if len(mine) >= FEWEST:
                label = f"{name.capitalize()} income" if self.by == "income" else name
                out[label], self.count[label] = full[mine].median(axis=1), len(mine)
        if not out:
            raise ValueError("No group has three countries with data for these years. Choose a later start, or more countries.")
        return pd.DataFrame(out).rename_axis("year")

    # Words ---------------------------------------------------------------------------------------------

    @property
    def unit(self) -> str:
        return {"growth": "percent a year", "change": "percentage points", "index": "first year = 100", "relative": "United States = 100"}.get(self.form, self.what.unit)

    @property
    def title(self) -> str:
        t = {"growth": f"Growth of {self.what.name}", "change": f"Change of {self.what.name}", "relative": f"{capital(self.what.name)}, compared with the United States"}.get(self.form, capital(self.what.name))
        where = f" in {the(self.levels.columns[0])}" if self.levels.shape[1] == 1 else ""
        return t + where + {"region": " by region", "income": " by income group", "decade": " by decade"}.get(self.by or "", "")

    def _number(self, v: float) -> str:
        if self.form in ("level", "log"):
            return (f"${v:,.0f}" if self.what.money else said(v)) + (" percent" if self.what.unit.startswith("percent") else "")
        return said(v) + {"growth": " percent", "change": " points"}.get(self.form, "")

    def _countries_said(self) -> str:
        if self.by in ("region", "income"):
            return f"{sum(self.count.values())} {self.who.words or 'countries'} with data for almost all of these years"
        n = self.levels.shape[1]
        if n > 1 and self.who.words and self.who.marked and self.who.added:
            return f"{n - 1} {self.who.words}, and {the(self.who.marked)}"
        return f"{n} {self.who.words or 'countries'}" if n > 1 else the(self.levels.columns[0])

    def _line_said(self, i: str) -> str:
        s = self.path[i].dropna()
        a, b = int(s.index[0]), int(s.index[-1])
        label = f"the {a}s to the {b}s" if self.by == "decade" else f"{a} to {b}"
        who_ = i if self.by in ("region", "income") else capital(the(i))
        return f"{who_}: from {self._number(s.iloc[0])} to {self._number(s.iloc[-1])}, {label}."

    def _said(self) -> str:
        parts = [f"{capital(self._countries_said())}, {self.start} to {self.end}."] if self.by != "decade" else []
        names = [self.who.marked] if self.who.marked in self.path else list(self.path)[:3]
        parts += [self._line_said(i) for i in names]
        if self.by in ("region", "income"):
            parts.append("Each line is the median country of its group, and every country counts the same. The groups are the ones of the World Bank of today.")
        elif self.who.words and not self.by:
            parts.append("The group has its members of today in every year.")
        if self.missing:
            parts.append(f"Without data: {listed([the(i) for i in self.missing])}.")
        return " ".join(parts)

    def _sources(self) -> list[dict]:
        return [{"variable": self.what.name, "what it is": capital(self.what.name), "unit": self.what.unit, "years": span((self.start, self.end)), "source": OWN if self.own else self.what.source}]

    # Tables --------------------------------------------------------------------------------------------

    def _years_table(self, every: int | None = None) -> Table:
        t = self.path if self.path.shape[1] <= MANY else self.path[[*([self.who.marked] if self.who.marked else []), *[i for i in self.path if i != self.who.marked]][:6]]
        t = np.log(t) if self.form == "log" else t
        t = t.apply(lambda c: [clean(float(f"{v:.4g}")) for v in c])
        note = f"{self.path.shape[1]} countries. This table shows {t.shape[1]} of them, and .data has all. " if self.path.shape[1] > MANY else ""
        unit = "natural logarithm" if self.form == "log" else self.unit
        return Table(self.title, t, self.text, every=every, note=f"{note}{capital(unit)}. Data: {OWN if self.own else self.what.source}")

    def _countries_table(self) -> Table:
        rows = {}
        for i in self.path:
            s = self.path[i].dropna()
            rows[i] = {"first year": int(s.index[0]), "first": clean(float(f"{s.iloc[0]:.4g}")), "last year": int(s.index[-1]), "last": clean(float(f"{s.iloc[-1]:.4g}")), "average": clean(float(f"{s.mean():.4g}"))}
        t = pd.DataFrame(rows).T
        return Table(self.title, t.astype({"first year": int, "last year": int}), note=f"{capital(self.unit)}. Data: {OWN if self.own else self.what.source}")

    # The graph -----------------------------------------------------------------------------------------

    def _draw(self, country: str | None = None) -> Graph:
        return self._crowded(country) if self._crowd else self._few()

    def _scale(self, d, seen: pd.DataFrame) -> None:
        low, high = float(seen.min().min()), float(seen.max().max())
        if self._crowd and self.form != "log" and self.what.kind == "rate":  # a few years of very high inflation would hide all other countries
            high = min(high, max(3 * float(seen.stack().quantile(0.95)), 1.1 * float(self.path[self.who.marked].max()) if self.who.marked in self.path else 0))
        name = f"{capital(self.what.name) if self.form != 'growth' else 'Growth'} ({self.unit.split(',')[0]}{', ratio scale' if self.form == 'log' else ''})"
        if self.form == "log":
            a, b = math.log2(low), math.log2(high)
            room = 0.05 * (b - a) + 0.02
            places, texts = ratio_ticks(2 ** (a - room), 2 ** (b + room), self.what.money)
            d.layout["yaxis"] = axis(name, range=[clean(round(a - room, 4)), clean(round(b + room, 4))], tickvals=places, ticktext=texts, zeroline=False)
        else:
            low = min(0.0, low)
            d.layout["yaxis"] = axis(name, range=[clean(float(f"{1.08 * low:.4g}")), clean(float(f"{1.06 * high:.4g}"))], tickprefix="$" if self.what.money and self.form == "level" else "", tickformat=",", zerolinewidth=1.6)
        x = seen.index
        room = max(1, round(0.02 * (x[-1] - x[0])))
        d.layout["xaxis"] = axis("Decade" if self.by == "decade" else "Year", range=[int(x[0]) - room, int(x[-1]) + room], zeroline=False)

    def _at(self, s: pd.Series) -> list:
        return numbers(np.log2(s), 5) if self.form == "log" else numbers(s)

    def _hover(self, name: str) -> str:
        front, back = ("$" if self.what.money and self.form in ("level", "log") else ""), {"growth": " percent", "change": " points"}.get(self.form, " percent" if self.what.unit.startswith("percent") else "")
        return f"<b>{name}</b>, %{{x}}{'s' if self.by == 'decade' else ''}<br>{front}%{{customdata:,.4~g}}{back}<extra></extra>"

    def _few(self) -> Graph:
        names = list(self.path)
        d, _ = paper("one", ["one"])
        years = [int(k) for k in self.path.index]
        d.legend = []
        for n, i in enumerate(names):
            s, color = self.path[i], COLORS[n]
            wide = 3.4 if i == self.who.marked and len(names) > 1 else 2.4
            d.data.append({"type": "scatter", "mode": "lines+markers" if self.by == "decade" or s.notna().sum() < 25 else "lines", "x": years, "y": self._at(s), "customdata": numbers(s), "line": {"color": color, "width": wide}, "marker": {"size": 7, "color": color}, "connectgaps": self.by is None, "hovertemplate": self._hover(i)})
            if len(names) > 1:
                d.legend.append({"mark": "line", "text": i, "color": color, "traces": [n]})
        self._scale(d, self.path)
        d.layout["margin"] |= {"r": 24}
        d.source = f"{capital(self._countries_said())}. Data: {OWN if self.own else self.what.source}"
        return d.finish(self.title, d.story([], [], self.story, [], self.text), [], [], self._form_said(), height=440)

    def _form_said(self) -> str:
        return {"log": "on a ratio scale, a straight line is constant growth", "index": "the first year is 100", "relative": "the United States is 100 in each year"}.get(self.form, "")

    def _crowded(self, country: str | None) -> Graph:
        names = list(self.path)
        me_name = self.who.marked or ("Bolivia" if "Bolivia" in names else names[0]) if country is None else find(country, world(), names)
        d, places = paper(me_name, names)
        me = d.now("me")
        years = [int(k) for k in self.path.index]
        x, y = [], []
        for i in names:
            x += [*years, None]
            y += [*self._at(self.path[i]), None]
        d.data.append({"type": "scattergl" if len(x) > 20000 else "scatter", "mode": "lines", "x": x, "y": y, "line": {"color": "#c9c9c9", "width": 1}, "hoverinfo": "skip"})
        full = self.path.dropna(axis=1, thresh=math.ceil(COVER * len(self.path)))
        d.legend = [{"mark": "line", "text": f"each of {len(names)} countries", "color": "#c9c9c9", "traces": [0]}]
        if full.shape[1] >= FEWEST:
            middle = full.median(axis=1)
            d.data.append({"type": "scatter", "mode": "lines", "x": years, "y": self._at(middle), "customdata": numbers(middle), "line": {"color": INK, "width": 2.6, "dash": "dash"}, "hovertemplate": self._hover(f"Median of {full.shape[1]} countries")})
            d.legend.append({"mark": "dash", "text": f"median of the {full.shape[1]} countries with almost all years", "color": INK, "traces": [1]})
        ys = pick(me, d.table("path", [self._at(self.path[i]) for i in names]))
        d.data.append({"type": "scatter", "mode": "lines", "x": years, "y": ys, "customdata": pick(me, d.table("value", [numbers(self.path[i]) for i in names])), "line": {"color": BLUE, "width": 3.2}, "hovertemplate": words("<b>", NAME, "</b>", self._hover("").replace("<b></b>", "")), "connectgaps": True})
        d.legend.append({"mark": "line", "text": words(NAME), "color": BLUE, "traces": [len(d.data) - 1]})
        self._scale(d, self.path.clip(self.path.stack().quantile(0.005), self.path.stack().quantile(0.995)) if self.form in ("growth", "change") or self.what.kind == "rate" else self.path)
        d.layout["margin"] |= {"r": 24}
        d.source = f"{capital(self._countries_said())}, {self.start} to {self.end}. Data: {OWN if self.own else self.what.source}"
        told = pick(me, d.table("said", [self._line_said(i) for i in names]))
        return d.finish(self.title, d.story([], [], self.story, [], words(told)), [], [], self._form_said(), places=places, height=460)

    def compare(self, other):
        """Both calls in one table: the first and the last number of each line, and the average."""
        if not isinstance(other, OverTime) or other.function != self.function:
            raise ValueError(f"Compare two calls of the same function, such as facts.compare(facts.change(start=1990)), and not {type(other).__name__}.")
        parts = {f"{f.start} to {f.end}" if (f.start, f.end) != (o.start, o.end) else f.form if f.form != o.form else n: f for n, f, o in (("first", self, other), ("second", other, self))}
        return Table(f"{self.title}: {' and '.join(parts)}", pd.DataFrame({k: f.path.mean().map(lambda v: clean(float(f"{v:.4g}"))) for k, f in parts.items()}), note=f"Averages over the years. Data: {self.what.source}")


# The functions ----------------------------------------------------------------------------------------------

MADDISON = "Maddison Project Database 2023 (Bolt and van Zanden, 2024), CC BY 4.0"


def income_per_person(countries=None, *, country=None, start=None, end=None, form="level", by=None, data=None) -> OverTime:
    """Income per person over the years, measured as GDP per person."""
    typed = {"countries": countries, "country": country, "start": start, "end": end, "form": form, "by": by, "data": data}
    what = What("income", "income per person", "US dollars of 2022, international prices", "amount", True, MADDISON)
    t = long_run()
    if data is not None:
        t = own_table(data, country).rename(columns={"gdp_per_person": "income"})
    return OverTime("income_per_person", what, t, ["United States", "United Kingdom", "Japan", "Argentina", "South Africa", "China"], typed, "growth", "Which countries came closer to each other, and when? On a ratio scale, a steeper line is faster growth.")


def inflation(countries=None, *, country=None, start=None, end=None, form="level", by=None, data=None) -> OverTime:
    """Inflation of consumer prices over the years."""
    typed = {"countries": countries, "country": country, "start": start, "end": end, "form": form, "by": by, "data": data}
    t = world() if data is None else own_table(data, country)
    return OverTime("inflation", What("inflation", "inflation", "percent a year", "rate", False, _data.VARIABLES["inflation"].source), t, ["United States"], typed, "as_ad", "When was inflation high, and how long did it stay high?")


class Together(Relationship, Facts):
    """Two variables: one point for each country, or one point for each year of a country."""

    def __init__(self, function, x, y, typed, usual_start, model):
        self.function, self.typed, self.model = function, typed, model
        country, countries = typed["country"], typed["countries"]
        when(typed["year"], typed["start"], typed["end"])
        years = country is not None and countries is None
        chosen, self._mark = None, None
        if not years:
            w = who(country, "all" if countries is None else countries, [], world())
            self._mark = w.marked
            if not (countries is None or isinstance(countries, str) and countries.lower() == "all"):
                chosen = w.names
        start = typed["start"] if typed["start"] is not None or typed["year"] is not None else usual_start
        end = typed["end"] if typed["end"] is not None or typed["year"] is not None or years else 2025 if typed["data"] is None else None
        Relationship.__init__(self, x, y, country if years else None, chosen, None if years else typed["year"], start, end, "both" if typed["form"] == "log" else None, typed["data"])
        if chosen is not None and w.words:
            self.group = w.words
            self.unknown = []
            self.text = self._said()

    def _here(self, country):
        return super()._here(country or self._mark)


def money_growth_and_inflation(countries=None, *, country=None, year=None, start=None, end=None, form="level", data=None) -> Together:
    """Money growth and inflation: do countries with fast money growth have high inflation?"""
    typed = {"countries": countries, "country": country, "year": year, "start": start, "end": end, "form": form, "data": data}
    return Together("money_growth_and_inflation", "money_growth", "inflation", typed, 1990, "quantity_theory")
