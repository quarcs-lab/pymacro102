"""Pictures of their own: the parts of growth, the terms of income gaps, and the coverage of the data."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd

from pymacro102._data import LEFT_OUT, VARIABLES
from pymacro102._facts import OWN, listed, world
from pymacro102._groups import groups, members
from pymacro102._live import NAME, THE_NAME, Graph, pick, words
from pymacro102._look import ALONG, BLUE, GAP, GRAY, GUESS, INK, SHIFT, axis
from pymacro102._study import said
from pymacro102._table import Table
from pymacro102._words import capital, clean, suggest, the
from pymacro102.facts._ask import What, by_of, time_of, when, who, without
from pymacro102.facts._core import Facts, digits
from pymacro102.facts._files import File
from pymacro102.facts._lines import slope
from pymacro102.facts._own import own_table
from pymacro102.facts._sources import PENN, WDI
from pymacro102.facts._told import FROM, IRELAND, named_in
from pymacro102.models.realdata import named_points
from pymacro102.models.truedata import numbers
from pymacro102.models.yearlines import paper, ratio_ticks

SIX = ["United States", "Mexico", "China", "India", "South Korea", "Nigeria"]
COVER = 0.9
MANY_BARS = 30
FEW = 12  # more countries do not fit beside each other
ACCOUNTS = File("appD/pwt_accounting.csv", {"rgdpna": "real_gdp", "rnna": "real_capital", "emp": "workers", "avh": "hours", "hc": "human_capital", "rgdpo": "output", "cgdpo": "output_now", "cn": "capital_now", "labsh": "labor_share"}, PENN)
RENTS = File("appD/nat_res_rents.csv", {"rents_pct": "rents"}, WDI, shape=lambda t: t.assign(country=t.iso3.map(groups().set_index("code").country).fillna(t.iso3)))


def share(alpha: object) -> float:
    if isinstance(alpha, bool) or not isinstance(alpha, (int, float, np.number)) or not 0 < alpha < 1:
        raise ValueError(f"alpha is the share of capital in GDP, between 0 and 1, such as alpha=0.33, and not {alpha!r}.")
    return float(alpha)


def one_of(typed: object, known: dict | tuple) -> str:
    word = " ".join(str(typed).lower().replace("_", " ").split())
    if word not in known:
        raise ValueError(f"There is no measure {typed!r} here.{suggest(word, known)} You can choose: {', '.join(repr(k) for k in known)}.")
    return word


def whole_year(name: str, v: object, usual: int) -> int:
    """1990, and also "1990"."""
    return usual if v is None else int(v) if isinstance(v, (int, np.integer)) and not isinstance(v, bool) else time_of(name, v).year


def about_ireland(text: str, names: object, asked: list[str], last: int, own: bool) -> str:
    """A warning, when the student or the text names Ireland."""
    return IRELAND if not own and last >= FROM and "Ireland" in names and ("Ireland" in asked or named_in(text, "Ireland")) else ""


def ratio(v: float) -> str:
    """0.12, but 0.0013 when two digits after the point would be zero."""
    return said(v, 2) if v >= 0.1 else f"{float(f'{v:.2g}'):.6g}"


# The parts of growth ----------------------------------------------------------------------------------------

LABOR = {"workers": "the number of workers", "hours": "all hours of work", "hours and schooling": "all hours of work, weighted with schooling"}
PARTS = {"capital": BLUE, "labor": SHIFT, "productivity": ALONG}


class Contributions(Facts):
    """Bars that add up to the growth of GDP."""

    def __init__(self, function: str, typed: dict, model: str = ""):
        self.function, self.typed, self.model = function, typed, model
        self.by = by_of(typed["by"])
        if self.by in ("region", "income"):
            raise ValueError(f'by="decade" is possible here, and not by="{self.by}". For a group, write its name, such as "South Asia".')
        self.alpha, self.measure = share(typed["alpha"]), one_of(typed["measure"], LABOR)
        when(typed["start"], typed["end"])
        own = typed["data"]
        self.own = own is not None
        if self.own:
            if self.measure != "workers":
                raise ValueError(f'With your own table, labor is the column workers, so measure={typed["measure"]!r} is not possible. Put hours into this column when you have them.')
            t = own_table(own, typed["country"], [What("real_gdp", "real GDP", "constant prices", (), kind="amount"), What("real_capital", "real capital", "constant prices", (), kind="amount"), What("workers", "workers", "people", (), kind="amount")])
            t = t.rename(columns={"year": "time"})
        else:
            t = ACCOUNTS.table()
        first = whole_year("start", typed["start"], int(t.time.min()) if self.own or typed["end"] is not None else 1990)
        last = whole_year("end", typed["end"], int(t.time.max()))
        w = who(typed["country"], typed["countries"], list(dict.fromkeys(t.country)) if self.own else ["United States"], t)
        self.people = w
        self.each: dict[str, pd.DataFrame] = {}
        for i in w.names:
            made = self._parts(t[t.country == i].set_index("time").sort_index())
            made = made.loc[first:last].dropna()
            need = min(last, int(t.time.max())) - max(first, int(t.time.min()) + 1) + 1
            if len(made) >= max(1, COVER * need):
                self.each[i] = made
        self.missing = [i for i in w.asked if i not in self.each]
        if not self.each:
            raise ValueError(f"The data have no GDP, capital, and {LABOR[self.measure].removeprefix('the ')} for {listed([the(i) for i in w.names[:3]])} in almost all of these years. They begin in {int(t.time.min())} and end in {int(t.time.max())}.")
        names = list(self.each)
        self.start, self.end = min(int(i.index[0]) for i in self.each.values()), max(int(i.index[-1]) for i in self.each.values())
        self.means = pd.DataFrame({i: v.mean() for i, v in self.each.items()}).T.sort_values("GDP", ascending=False)
        self.means.index.name = "country"
        self.shown = {i: self._decades(v) for i, v in self.each.items()} if self.by else self.each
        self.one = names[0] if len(names) == 1 else None
        self.me = w.marked if w.marked in self.each else "Bolivia" if "Bolivia" in self.each else names[0]
        self.graphs = {"years": "_draw_years"} if self.one else {"averages": "_draw_averages", "years": "_draw_years"}
        self.tables = {"years": "_years_table", "averages": "_averages_table"} if self.one else {"averages": "_averages_table", "years": "_years_table"}
        self.crowd = len(self.means) > MANY_BARS  # too many names below the bars, so a list finds a country
        self.worlds = () if self.one else ("averages", "years") if self.crowd else ("years",)
        self.data = self.shown[self.one].copy() if self.one else self.means.copy()
        self.text = self._said()

    def _parts(self, t: pd.DataFrame) -> pd.DataFrame:
        """Growth from one year to the next, in percent, and what is left after capital and labor is productivity."""
        t = t.reindex(range(int(t.index.min()), int(t.index.max()) + 1)) if len(t) else t
        labor = t.workers * (t.hours if self.measure != "workers" else 1) * (t.human_capital if self.measure == "hours and schooling" else 1)
        g = pd.DataFrame({"GDP": t.real_gdp, "capital": t.real_capital, "labor": labor}).pct_change(fill_method=None) * 100
        g["capital"], g["labor"] = self.alpha * g.capital, (1 - self.alpha) * g.labor
        g["productivity"] = g.GDP - g.capital - g.labor
        g.index.name = "year"
        return g

    def _decades(self, t: pd.DataFrame) -> pd.DataFrame:
        g = t.groupby(t.index // 10 * 10)
        made = g.mean()[g.size() >= 5]
        if made.empty:
            raise ValueError('by="decade" needs at least five years of a decade. Choose a longer period.')
        made.index.name = "decade"
        return made

    # Words ---------------------------------------------------------------------------------------------

    @property
    def title(self) -> str:
        where = f"in {the(self.one)}" if self.one else f"in {len(self.each)} {self.people.words or 'countries'}"
        return f"Sources of growth {where}{' by decade' if self.by else ''}{self._years_asked}"

    @property
    def source(self) -> str:
        return OWN if self.own else ACCOUNTS.said

    def _line_said(self, i: str) -> str:
        v, t = self.means.loc[i], self.each[i]
        gone = [k for k in dict.fromkeys(t.index // 10 * 10) if k not in self.shown[i].index] if self.by else []
        few = [int(k) for k in t.index if k // 10 * 10 in gone]
        more = f" These averages also count {few[0]} to {few[-1]}, and there is no bar for {listed([f'the {k}s' for k in gone])}, because fewer than five years have data." if len(few) > 1 else ""
        return f"{capital(the(i))}, {t.index[0]} to {t.index[-1]}: GDP grew by {said(v.GDP)} percent a year on average. Of this, {said(v.capital)} points belong to capital, {said(v.labor)} to labor, and {said(v.productivity)} to productivity.{more}"

    def _said(self) -> str:
        parts = [self._line_said(i) for i in ([self.one] if self.one else [self.people.marked] if self.people.marked in self.each else [])]
        if not self.one:
            parts.insert(0, f"{len(self.each)} {self.people.words or 'countries'}, {self.start} to {self.end}.")
            top, low = self.means.productivity.idxmax(), self.means.productivity.idxmin()
            parts.append(f"The part of productivity is largest in {the(top)}, with {said(self.means.productivity[top])} points a year, and smallest in {the(low)}, with {said(self.means.productivity[low])} points.")
            if self.people.words not in ("", "countries"):
                parts.append("The group has its members of today.")
        parts.append(f"Labor is {LABOR[self.measure]}. The share of capital is {clean(self.alpha)} in all countries, and productivity is what capital and labor leave over, so it also holds every error of the data.")
        parts.append(without(self.missing))
        text = " ".join(i for i in parts if i)
        return " ".join(i for i in (text, about_ireland(text, self.each, self.people.asked, self.end, self.own)) if i)

    def _sources(self) -> list[dict]:
        rows = [("GDP", "real GDP, for growth over the years", "constant national prices"), ("capital", "capital stock", "constant national prices"), ("labor", LABOR[self.measure], "index" if self.measure != "workers" else "people")]
        return [{"variable": a, "what it is": capital(b), "unit": c, "years": f"{self.start - 1} to {self.end}", "source": self.source} for a, b, c in rows]

    # Tables --------------------------------------------------------------------------------------------

    def _note(self) -> str:
        return f"GDP: percent a year. The parts: percentage points, and they add up to the growth of GDP. Share of capital: {clean(self.alpha)}. Data: {self.source}"

    def _years_table(self, every: int | None = None) -> Table:
        i = self.one or self.me
        return Table(f"Sources of growth in {the(i)}", self.shown[i].map(digits), self._line_said(i), every=every, note=self._note())

    def _averages_table(self) -> Table:
        return Table(f"{self.title}: averages of {self.start} to {self.end}", self.means.map(digits), self.text, note=self._note())

    def _beside(self, other: Facts) -> Table:
        a, b = self._names_of_two(other)
        t = pd.concat([f.means.map(digits).add_suffix(f" ({n})") for n, f in ((a, self), (b, other))], axis=1)
        return Table(f"Sources of growth: {a}, and {b}", t, note=f"Averages. {a}: {self.start} to {self.end}. {b}: {other.start} to {other.end}. GDP in percent a year, and the parts in percentage points. Data: {'; '.join(dict.fromkeys([self.source, other.source]))}")

    # Graphs --------------------------------------------------------------------------------------------

    def _axis(self, d, frames: list[pd.DataFrame]) -> None:
        up = max(float(f[list(PARTS)].clip(lower=0).sum(axis=1).max()) for f in frames)
        down = min(float(f[list(PARTS)].clip(upper=0).sum(axis=1).min()) for f in frames)
        up, down = max(up, *(float(f.GDP.max()) for f in frames)), min(down, *(float(f.GDP.min()) for f in frames))
        d.layout["yaxis"] = axis("Percentage points a year", range=[digits(1.08 * min(0, down)), digits(1.08 * up)], zerolinewidth=1.6)
        d.layout["barmode"] = "relative"
        d.layout["margin"] |= {"r": 24}
        d.legend = [{"mark": "bar", "text": i, "color": c, "traces": [n]} for n, (i, c) in enumerate(PARTS.items())] + [{"mark": "line" if self.one or d.lines_ else "point", "text": "growth of GDP", "color": INK, "traces": [3]}]

    def _draw_years(self, country: str | None = None) -> Graph:
        from pymacro102._facts import find

        names = list(self.shown)
        me_name = self.me if country is None else country if country in names else find(country, world(), names)
        d, places = paper(me_name, names) if len(names) > 1 else paper("one", ["one"])
        d.lines_ = True
        me = d.now("me")
        x = sorted({int(k) for t in self.shown.values() for k in t.index})
        s = "s" if self.by else ""

        def row(column: str) -> object:
            rows = [numbers(self.shown[i][column].reindex(x)) for i in names]
            return pick(me, d.table(column, rows)) if len(names) > 1 else rows[0]

        for i, color in PARTS.items():
            d.data.append({"type": "bar", "x": x, "y": row(i), "marker": {"color": color}, "hovertemplate": f"<b>%{{x}}{s}</b><br>{i}: %{{y:.2f}} points<extra></extra>"})
        d.data.append({"type": "scatter", "mode": "lines+markers", "x": x, "y": row("GDP"), "line": {"color": INK, "width": 2}, "marker": {"size": 5, "color": INK}, "hovertemplate": f"<b>%{{x}}{s}</b><br>growth of GDP: %{{y:.2f}} percent<extra></extra>"})
        self._axis(d, list(self.shown.values()))
        d.layout["xaxis"] = axis("Decade" if self.by else "Year", range=[x[0] - (6 if self.by else 1), x[-1] + (6 if self.by else 1)], zeroline=False, **({"tickvals": [int(k) for k in x], "ticktext": [f"{int(k)}s" for k in x]} if self.by else {}))
        d.source = f"Data: {self.source}"
        story = "In which years did productivity grow, and in which years did only capital or labor grow?"
        if len(names) == 1:
            return d.finish(self.title, d.story([], [], story, [], self.text), [], [], "the three parts add up to the growth of GDP", height=460)
        told = words(pick(me, d.table("told", [self._line_said(i) for i in names])))
        return d.finish(words("Sources of growth in ", THE_NAME, " by decade" if self.by else ""), d.story([], [], story, [], told), [], [], "the three parts add up to the growth of GDP", places=places, height=460)

    def _draw_averages(self, country: str | None = None) -> Graph:
        from pymacro102._facts import find

        t, names, many = self.means, list(self.means.index), self.crowd
        me_name = self.me if country is None else country if country in names else find(country, world(), names)
        d, places = paper(me_name, names) if many else paper("one", ["one"])
        d.lines_ = False
        for i, color in PARTS.items():
            d.data.append({"type": "bar", "x": names, "y": numbers(t[i]), "marker": {"color": color, "opacity": 0.55 if many else 1}, "hovertemplate": f"<b>%{{x}}</b><br>{i}: %{{y:.2f}} points<extra></extra>"})
        d.data.append({"type": "scatter", "mode": "markers", "x": names, "y": numbers(t.GDP), "marker": {"color": INK, "size": 5 if many else 10, "symbol": "diamond"}, "hovertemplate": "<b>%{x}</b><br>growth of GDP: %{y:.2f} percent<extra></extra>"})
        self._axis(d, [t])
        d.layout["xaxis"] = axis(f"{len(names)} countries, from the fastest growth to the slowest" if many else "Country", zeroline=False, type="category", categoryorder="array", categoryarray=names, showticklabels=not many, tickangle=slope(names))
        d.source = f"Averages of the years {self.start} to {self.end}. Data: {self.source}"
        title, story, end = f"{self.title}, {self.start} to {self.end}", "Do fast growing countries build more capital, or does their productivity grow faster?", "the three parts add up to the growth of GDP"
        if not many:
            return d.finish(title, d.story([], [], story, [], self.text), [], [], end, height=480)
        me = d.now("me")
        x, y = pick(me, d.table("names", names)), pick(me, d.table("GDP", numbers(t.GDP)))
        d.data.append({"type": "scatter", "mode": "markers", "x": [x], "y": [y], "marker": {"color": BLUE, "size": 14, "symbol": "diamond", "line": {"color": "white", "width": 1.5}}, "hovertemplate": words("<b>", NAME, "</b><br>growth of GDP: %{y:.2f} percent<extra></extra>")})
        d.note(x, y, words("<b>", NAME, "</b>"), BLUE, yanchor="bottom", yshift=12)
        rank = {i: k + 1 for k, i in enumerate(names)}
        told = words(pick(me, d.table("told", [f"{self._line_said(i)} Its growth is number {rank[i]} of {len(names)} countries." for i in names])))
        return d.finish(title, d.story([], [], story, [], told), [], [], end, places=places, height=480)


# The terms of income gaps -----------------------------------------------------------------------------------

METHODS = {
    "workers": "output for each worker", "hours": "output for each hour of work", "labor shares": "output for each worker, with the capital share of each country",
    "without natural resources": "output for each worker, without the income from natural resources",
}  # fmt: skip
SHORT = {"workers": "for each worker", "hours": "for each hour of work", "labor shares": "with capital shares of each country", "without natural resources": "without natural resources"}  # a phone has room for these
TERMS = {"output": INK, "capital": BLUE, "schooling": SHIFT, "productivity": ALONG}
SHARES = {"productivity": ALONG, "capital": BLUE, "schooling": SHIFT}
NO_COMPARISON = ("Ireland", "Macao")  # without the income from resources: profits of foreign companies and casinos make their output special


def gap_terms(t: pd.DataFrame, measure: str, alpha: float) -> pd.DataFrame:
    """Output of each worker, and its three terms, as a ratio to the United States: output = capital × schooling × productivity. Then the part of each term in the gap."""
    y, ky, h = t.output / t.workers, t.capital_now / t.output_now, t.human_capital
    power: object = alpha / (1 - alpha)
    if measure == "hours":
        y = y / t.hours
    elif measure == "labor shares":
        power = (1 - t.labor_share) / t.labor_share
    elif measure == "without natural resources":
        left = 1 - t.rents / 100
        y, ky = y * left, ky / left
    level = pd.DataFrame({"output": y, "capital": ky**power, "schooling": h})
    level["productivity"] = level.output / (level.capital * level.schooling)
    level = level.replace([np.inf, -np.inf], np.nan).dropna()
    if measure == "without natural resources":
        level = level.drop(index=[i for i in NO_COMPARISON if i in level.index])
    if "United States" not in level.index:
        return level.iloc[:0]
    made = level / level.loc["United States"]
    k, s, a = (1 / made[i] for i in ("capital", "schooling", "productivity"))
    made["share of productivity"] = a / (a + k * s)
    made["share of capital"] = k / (k + s) * (1 - made["share of productivity"])
    made["share of schooling"] = s / (k + s) * (1 - made["share of productivity"])
    made.loc[made.output >= 1, ["share of productivity", "share of capital", "share of schooling"]] = np.nan  # no gap: the United States, and the countries ahead of it
    return made


class Gaps(Facts):
    """The distance to the United States, and what it is made of."""

    graphs = {"terms": "_draw_terms", "shares": "_draw_shares", "over time": "_draw_time", "measures": "_draw_measures"}
    tables = {"terms": "_terms_table", "medians": "_medians_table", "measures": "_measures_table"}

    def __init__(self, function: str, typed: dict, model: str = ""):
        self.function, self.typed, self.model = function, typed, model
        self.alpha, self.measure = share(typed["alpha"]), one_of(typed["measure"], METHODS)
        year = typed["year"]
        if isinstance(year, bool) or not isinstance(year, (int, np.integer)):
            raise ValueError(f"year is one year, such as year=2023, and not {year!r}.")
        self.year, own = int(year), typed["data"]
        self.own = own is not None
        self.table_ = self._table(own, typed["country"])
        first, last = int(self.table_.time.min()), int(self.table_.time.max())
        if self.own and self.year not in set(self.table_.time):
            self.year = last
        if not first <= self.year <= last:
            raise ValueError(f"These data go from {first} to {last}, and not to {self.year}.")
        w = who(typed["country"], typed["countries"], [i for i in dict.fromkeys(self.table_.country)] if self.own else SIX, self.table_)
        if bad := [i for i in w.asked if i in LEFT_OUT and not self.own]:
            raise ValueError(f"{bad[0]} is left out here, because {LEFT_OUT[bad[0]]}.")
        self.people = w
        self.all = self._terms(self.year)
        if self.all.empty:
            raise ValueError(f"The data have no complete numbers of the United States in {self.year}, and every country is compared with it.")
        names = [i for i in w.names if i in self.all.index]
        self.missing = [i for i in w.asked if i not in names]
        if typed["country"] is not None and typed["countries"] is None and names:
            names = ["United States", *[i for i in names if i != "United States"]]
        if not names or names == ["United States"] and w.names != ["United States"]:
            raise ValueError(f"The data have no complete numbers for {listed([the(i) for i in w.names[:3]])} in {self.year}. Choose another year, or another measure.")
        self.sample = names if w.words and w.words != "countries" else list(self.all.index)  # the medians are the ones of a group, or of all countries
        behind = int((self.all.loc[[i for i in self.sample if i in self.all.index], "output"] < 1).sum())
        self.group = f"{behind} {w.words}" if w.words and w.words != "countries" else f"{behind} countries"
        self.data = self.all.loc[names].sort_values("output")
        self.data.index.name = "country"
        self.data.columns.name = None
        self.few = [i for i in names if i != "United States"][:8] if len(names) <= FEW else [w.marked] if w.marked in names else []
        self.me = w.marked if w.marked in names else "Bolivia" if "Bolivia" in names else next(i for i in names if i != "United States") if len(names) > 1 else names[0]
        self.worlds = ("terms",) if len(self.data) > FEW else ()
        self.text = self._said()

    def _table(self, own: object, country: str | None) -> pd.DataFrame:
        if not self.own:
            t = ACCOUNTS.table()
            t = t[~t.country.isin(LEFT_OUT)]
            return t.merge(RENTS.table(), how="left", on=["country", "time"]) if self.measure == "without natural resources" else t
        if self.measure != "workers":
            raise ValueError(f"With your own table, output is counted for each worker, so measure={self.typed['measure']!r} is not possible.")
        kinds = {"output": "output at international prices", "real_capital": "capital at international prices", "workers": "workers", "human_capital": "human capital of a worker"}
        t = own_table(own, country, [What(k, v, "any unit", (), kind="amount") for k, v in kinds.items()])
        t = t.rename(columns={"year": "time", "real_capital": "capital_now"}).assign(output_now=lambda d: d.output)
        return t

    def _terms(self, year: int, measure: str | None = None) -> pd.DataFrame:
        return gap_terms(self.table_[self.table_.time == year].set_index("country"), measure or self.measure, self.alpha)

    # Words ---------------------------------------------------------------------------------------------

    @property
    def title(self) -> str:
        return f"Income gaps to the United States in {self.year}"

    @property
    def source(self) -> str:
        return OWN if self.own else PENN + (f"; {WDI}" if self.measure == "without natural resources" else "")

    def _line_said(self, i: str) -> str:
        v = self.all.loc[i]
        if i == "United States":
            return "The United States is the comparison, so all of its numbers are 1."
        terms = f"This is {ratio(v.capital)} for capital for each unit of output, times {ratio(v.schooling)} for schooling, times {ratio(v.productivity)} for productivity."
        if v.output >= 1:
            return f"{capital(the(i))} is ahead of the United States: its output is {ratio(v.output)} times as large. {terms}"
        above = [k for k in ("capital", "schooling", "productivity") if v[k] > 1]
        more = f" {capital(listed(above))} {'are' if len(above) > 1 else 'is'} above the United States, so this makes the gap smaller, and the shares describe it badly." if above else ""
        return f"{capital(the(i))}: output is {ratio(v.output)} of the one in the United States. {terms} Productivity is {said(100 * v['share of productivity'], 0)} percent of the gap.{more}"

    def _said(self) -> str:
        one = self.people.marked if self.people.marked in self.data.index else None
        others = [i for i in self.data.index if i != "United States"]
        parts = [self._line_said(i) for i in ([one] if one else others if len(others) < 4 else others[:1])]
        m = self.all.loc[[i for i in self.sample if i in self.all.index], "share of productivity"].median()
        ahead = [i for i in self.sample if i in self.all.index and i != "United States" and self.all.output[i] >= 1]
        if len(self.sample) > 2 and pd.notna(m):
            parts.append(f"In the median of {self.group}, productivity is {said(100 * m, 0)} percent of the gap.")
        if ahead:
            parts.append(f"{capital(listed([the(i) for i in ahead[:8]]))} {'are' if len(ahead) > 1 else 'is'} ahead of the United States and {'have' if len(ahead) > 1 else 'has'} no gap, so the shares and the median leave {'these countries' if len(ahead) > 1 else 'this country'} out." if len(ahead) <= 8 else f"{len(ahead)} countries are ahead of the United States and have no gap, so the shares and the median leave them out.")
        if any(self.all.capital[i] > 1 for i in ([one] if one else others)):
            parts.append("The term of capital compares capital with output, and not with workers. So it can be above 1 in a country whose workers have few machines.")
        parts.append(f"The comparison counts {METHODS[self.measure]}. Productivity is what capital and schooling do not explain, so it also holds every error of the data.")
        if "rents" in self.table_ and self.year > 2021:
            parts.append("The income from natural resources ends in 2021, and its last number stands for the later years.")
        parts.append(without(self.missing))
        text = " ".join(i for i in parts if i)
        return " ".join(i for i in (text, about_ireland("", self.all.index, [*self.people.asked, *([one] if one else [])], self.year, self.own)) if i)

    def _sources(self) -> list[dict]:
        rows = [("output", "output at international prices", "US dollars of 2021, PPPs"), ("capital", "capital stock and output of the same year", "US dollars of 2021, current PPPs"), ("workers", "people with a job", "millions"), ("schooling", "human capital, from years of schooling and their returns", "index")]
        rows += {"hours": [("hours", "average hours of a worker", "hours a year")], "labor shares": [("labor share", "labor share", "share of GDP")]}.get(self.measure, [])
        made = [{"variable": a, "what it is": capital(b), "unit": c, "years": str(self.year), "source": OWN if self.own else PENN} for a, b, c in rows]
        if self.measure == "without natural resources":
            made.append({"variable": "natural resources", "what it is": "Income from oil, gas, coal, minerals, and forests", "unit": "percent of GDP", "years": str(min(2021, self.year)), "source": WDI})
        return made

    # Tables --------------------------------------------------------------------------------------------

    def _note(self) -> str:
        return f"Output, capital, schooling, and productivity: United States = 1, and output is the product of the other three. The term of capital comes from the capital-output ratio. The shares add up to 1, and a country with more output than the United States has none. Share of capital: {'of each country' if self.measure == 'labor shares' else clean(self.alpha)}. Data: {self.source}"

    def _terms_table(self) -> Table:
        return Table(self.title, self.data.map(digits), self.text, note=self._note())

    def _years(self) -> list[int]:
        return sorted(int(k) for k in self.table_.time.unique())

    def _panel(self) -> dict[int, pd.DataFrame]:
        if not hasattr(self, "panel_"):
            self.panel_ = {k: t for k in self._years() if len(t := self._terms(k))}
        return self.panel_

    def _medians(self) -> pd.DataFrame:
        rows = {}
        for k, t in self._panel().items():
            t = t.loc[[i for i in (self.sample if self.sample_is_group else t.index) if i in t.index]]
            rows[k] = {**{f"median share of {i}": t[f"share of {i}"].median() for i in SHARES}, "countries": int(t["share of productivity"].count())}
        made = pd.DataFrame(rows).T
        made.index.name = "year"
        return made

    @property
    def sample_is_group(self) -> bool:
        return bool(self.people.words) and self.people.words != "countries"

    def _medians_table(self, every: int | None = None) -> Table:
        t = self._medians()
        return Table("Medians of the parts of the income gap", t.map(digits).astype({"countries": int}), every=every, note=f"{capital(self.people.words) if self.sample_is_group else 'All countries'} with complete data and less output than the United States in each year, without Venezuela. More countries have data in later years. Data: {self.source}")

    def _by_measure(self) -> pd.DataFrame:
        base = self.table_ if "rents" in self.table_ or self.own else self.table_.merge(RENTS.table(), how="left", on=["country", "time"])
        out = {}
        for m in ["workers"] if self.own else METHODS:
            row = {}
            for k in self._years():
                if k < 1990 and not self.own:
                    continue
                t = gap_terms(base[base.time == k].set_index("country"), m, self.alpha)
                t = t.loc[[i for i in t.index if not self.sample_is_group or i in self.sample]]
                if len(t):
                    row[k] = t["share of productivity"].median()
            out[m] = row
        made = pd.DataFrame(out)
        made.index.name = "year"
        return made

    def _measures_table(self, every: int | None = None) -> Table:
        return Table("The median part of productivity, with four ways to measure", self._by_measure().map(digits), every=every, note=f"Share of the gap to the United States. Data: {PENN}; {WDI}" if not self.own else f"Data: {OWN}")

    def _beside(self, other: Facts) -> Table:
        a, b = self._names_of_two(other)
        t = pd.concat([f.data[["output", "capital", "schooling", "productivity", "share of productivity"]].map(digits).add_suffix(f" ({n})") for n, f in ((a, self), (b, other))], axis=1)
        return Table(f"Income gaps to the United States: {a}, and {b}", t, note=f"United States = 1. {a}: {self.year}. {b}: {other.year}. Data: {'; '.join(dict.fromkeys([self.source, other.source]))}")

    # Graphs --------------------------------------------------------------------------------------------

    def _draw_terms(self, country: str | None = None) -> Graph:
        t = self.data
        many = len(t) > FEW
        names = list(t.index)
        d, places = paper(self._me(country, names), names) if many else paper("one", ["one"])
        d.legend = []
        top = float(t[list(TERMS)].max().max())
        for n, (i, color) in enumerate(TERMS.items()):
            if many:
                v = pick(d.now("me"), d.table(i, numbers(t[i])))
                d.data.append({"type": "bar", "x": [capital(i)], "y": [v], "marker": {"color": color}, "hovertemplate": f"{i}: %{{y:.3~g}}<extra></extra>"})
            else:
                d.data.append({"type": "bar", "x": names, "y": numbers(t[i]), "marker": {"color": color}, "hovertemplate": f"<b>%{{x}}</b><br>{i}: %{{y:.3~g}}<extra></extra>"})
                d.legend.append({"mark": "bar", "text": i, "color": color, "traces": [n]})
        d.layout["yaxis"] = axis("Ratio to the United States", range=[0, digits(1.08 * max(1, min(top, 4)))], zerolinewidth=1.6)
        d.layout["xaxis"] = axis("Term" if many else "Country", zeroline=False, type="category", tickangle=0 if many else slope(names))
        d.layout["shapes"] = [{"type": "line", "xref": "paper", "yref": "y", "x0": 0, "x1": 1, "y0": 1, "y1": 1, "line": {"color": GRAY, "width": 1.5, "dash": "dash"}}]
        d.layout["barmode"] = "group"
        d.layout["margin"] |= {"r": 24}
        d.source = f"The dashed line is the United States. Data: {self.source}"
        story = "Which of the three terms is farthest from 1?"
        if not many:
            return d.finish(self.title, d.story([], [], story, [], self.text), [], [], "output = capital × schooling × productivity", height=460)
        told = words(pick(d.now("me"), d.table("told", [self._line_said(i) for i in names])))
        return d.finish(words(NAME, f" and the United States in {self.year}"), d.story([], [], story, [], told), [], [], "output = capital × schooling × productivity", places=places, height=460)

    def _me(self, country: str | None, names: list[str]) -> str:
        from pymacro102._facts import find

        return self.me if country is None else country if country in names else find(country, world(), names)

    def _draw_shares(self) -> Graph:
        t = self.all.loc[[i for i in self.sample if i in self.all.index]] if self.sample_is_group else self.all
        t = t.dropna(subset=["share of productivity"])
        names = list(t.index)
        d, places = paper(self._me(self.me if self.me in names else names[0], names), names)
        px = np.log2(t.output.to_numpy())
        xs, ys = d.table("x", numbers(px, 5)), d.table("y", numbers(t["share of productivity"]))
        told = [f"output: {digits(a)} of the United States<br>part of productivity: {digits(b)}" for a, b in zip(t.output, t["share of productivity"], strict=True)]
        colors = [ALONG if i in self.few else GRAY for i in names]
        named_points(d, xs, ys, names, told, "%{customdata}", words("<b>", NAME, "</b><br>", pick(d.now("me"), d.table("told", told))), colors)
        room = 0.05 * float(np.ptp(px)) + 0.1
        low, high = float(px.min()) - room, float(px.max()) + room
        at, texts = ratio_ticks(2**low, 2**high)
        d.layout["xaxis"] = axis("Output (United States = 1, ratio scale)", range=[digits(low), digits(high)], tickvals=at, ticktext=texts, zeroline=False)
        d.layout["yaxis"] = axis("Part of productivity in the gap", range=[0, 1.05], zeroline=False)
        d.layout["margin"] |= {"r": 24}
        out = [i for i in (self.sample if self.sample_is_group else self.all.index) if i in self.all.index and i != "United States" and self.all.output[i] >= 1]
        d.legend = [{"mark": "point", "text": "countries of your call" if self.typed["countries"] is not None else "countries of the first graph", "color": ALONG, "show": True}] if len(self.few) > 1 else []
        d.source = f"{len(names)} countries.{f' {len(out)} more have a larger output than the United States, and no gap.' if out else ''} Data: {self.source}"
        first = words(pick(d.now("me"), d.table("said", [self._line_said(i) for i in names])))
        return d.finish(f"The part of productivity in income gaps, {self.year}", d.story([], [], "Is the part of productivity larger where the gap is larger? Both axes use output, so some of this pattern comes from the way of counting.", [], first), [], [], "1 means that productivity is the whole gap", places=places, height=480)

    def _some_lines(self, title: str, lines: dict[str, tuple[pd.Series, str, str | None]], first: str, story: str, y: str) -> Graph:
        d, _ = paper("one", ["one"])
        d.legend = []
        for n, (name, (s, color, dash)) in enumerate(lines.items()):
            s = s.dropna()
            d.line([int(k) for k in s.index], numbers(s), color, f"<b>{name}</b><br>%{{x}}: %{{y:.2f}}", width=1.8 if dash else 2.8, dash=dash)
            d.legend.append({"mark": "dots" if dash else "line", "text": name, "color": color, "traces": [n]})
        k = [int(i) for s, _, _ in lines.values() for i in s.dropna().index]
        d.layout["xaxis"] = axis("Year", range=[min(k) - 1, max(k) + 1], zeroline=False)
        d.layout["yaxis"] = axis(y, range=[0, 1], zerolinewidth=1.6)
        d.layout["margin"] |= {"r": 24}
        d.source = f"Data: {self.source}"
        return d.finish(title, d.story([], [], story, [], first), [], [], "", height=440)

    def _draw_time(self) -> Graph:
        m, panel = self._medians(), self._panel()
        lines = {f"median, {i}": (m[f"median share of {i}"], c, None) for i, c in SHARES.items()}
        colors = (GUESS, GAP, "#5a7d9a", "#b0413e", "#7a5195", "#3f7f3f", INK, GRAY)
        for i, c in zip([i for i in self.few if i != "United States"], colors, strict=False):
            lines[f"productivity, {i}"] = (pd.Series({k: t["share of productivity"].get(i, float("nan")) for k, t in panel.items()}), c, "dot")
        a, b = m.index[0], m.index[-1]
        v = m["median share of productivity"]
        first = f"The median part of productivity went from {said(100 * v[a], 0)} percent in {a} to {said(100 * v[b], 0)} percent in {b}. The countries with data change: {int(m.countries[a])} in {a}, and {int(m.countries[b])} in {b}."
        return self._some_lines("The parts of income gaps over the years", lines, first, "Does productivity become more important, or do only the countries with data change?", "Share of the gap to the United States")

    def _draw_measures(self) -> Graph:
        t = self._by_measure()
        lines = {SHORT[i]: (t[i], c, None) for i, c in zip(t, (ALONG, BLUE, INK, SHIFT), strict=False)}
        last = t.index[-1]
        first = f"In {last}, the median part of productivity is {listed([f'{said(100 * v, 0)} percent with {METHODS[i]}' for i, v in t.loc[last].dropna().items()])}."
        first += " A country with more output than the United States is left out."
        return self._some_lines("The part of productivity, with four ways to measure" if len(t.columns) > 1 else "The part of productivity", lines, first, "Do all ways to measure tell the same story?", "Median share of the gap")


# How many countries have data -------------------------------------------------------------------------------

USUAL = {"real_gdp": "real GDP", "real_capital": "capital", "workers": "workers", "human_capital": "human capital", "hours": "hours of work", "labor_share": "labor share"}


class Coverage(Facts):
    """One line for each variable: the number of countries with a number."""

    graphs = {"countries": "_draw"}
    tables = {"years": "_years_table", "variables": "_variables_table"}

    def __init__(self, function: str, typed: dict):
        self.function, self.typed = function, typed
        if typed["start"] is not None and typed["start"] == typed["end"]:
            raise ValueError(f"start and end are the same year, {typed['start']}, and this graph needs at least two. .data has the number of each year.")
        when(typed["start"], typed["end"])
        own, chosen = typed["data"], typed["variable"]
        self.own = own is not None
        names = [chosen] if isinstance(chosen, str) else list(USUAL) if chosen is None and not self.own else chosen
        if self.own:
            from pymacro102.models.relationship import _own

            t = _own(own, None)
            if "year" not in t:
                raise ValueError(f"Your table needs a column year. It has: {', '.join(t.columns)}.")
            known = [c for c in t if c not in ("country", "code", "year")]
            t = t.rename(columns={"year": "time"})
        else:
            known = [*VARIABLES, "hours"]
            t = None
        names = known if names is None else names
        if not isinstance(names, (list, tuple)) or not all(isinstance(i, str) for i in names) or not len(names):
            raise ValueError(f'variable is the name of a column, such as variable="inflation", or a list of names, and not {chosen!r}.')
        by_words = {v.what.lower().replace(" ", "_"): k for k, v in VARIABLES.items()} | {v.replace(" ", "_"): k for k, v in USUAL.items()}
        found = []
        for i in names:
            word = i.strip().lower().replace(" ", "_")
            word = word if word in known else by_words.get(word, word)
            if word not in known:
                raise ValueError(f'There is no variable {i!r}.{suggest(word, known)} pm.data("variables") lists all of them{", and there is also hours" if not self.own else ""}.')
            found.append(word)
        found = list(dict.fromkeys(found))
        if len(found) > 8:
            raise ValueError(f"{len(found)} lines are too many for one graph. Choose at most eight with variable=.")
        penn = not self.own and set(found) <= set(USUAL)
        self.source = OWN if self.own else PENN if penn else "; ".join(dict.fromkeys(PENN if i == "hours" else VARIABLES[i].source for i in found))
        if t is None:  # the accounts begin in 1970, when many countries have data
            t = ACCOUNTS.table() if penn else world().rename(columns={"year": "time"}).merge(ACCOUNTS.table()[["country", "time", "hours"]], how="left", on=["country", "time"])
        people = typed["countries"]
        if people is not None:
            w = who(None, people, [], t)
            if len(w.names) < 2:
                raise ValueError(f'This topic counts countries, so it needs a group, such as "OECD", or a list with at least two names. The first and the last year of {the(w.names[0])} are in pm.data("countries").')
            t = t[t.country.isin(w.names)]
            self.words = w.words or "countries of your list"
        else:
            self.words = "countries"
        self.total = t.country.nunique()
        first, last = whole_year("start", typed["start"], int(t.time.min())), whole_year("end", typed["end"], int(t.time.max()))
        self.long = t[t.time.between(first, last)][["country", "time", *found]]
        if self.long[found].notna().sum().sum() == 0:
            raise ValueError(f"There is no data between {first} and {last}. The data go from {int(t.time.min())} to {int(t.time.max())}.")
        self.names = {i: USUAL.get(i) or (VARIABLES[i].what if i in VARIABLES and not self.own else i.replace("_", " ")) for i in found}
        n = self.long.groupby("time")[found].count()
        self.data = n.rename(columns=self.names)
        self.data.index.name = "year"
        self.start, self.end = int(n.index[0]), int(n.index[-1])
        self.text = self._said()

    @property
    def title(self) -> str:
        return "Countries with data in each year" + (f": {self.words}" if self.words != "countries" else "") + self._years_asked

    def _said(self) -> str:
        parts = [f"{self.total} {self.words} are in the data, {self.start} to {self.end}."]
        seen = {i: n[n > 0] for i, n in self.data.items()}

        def one(i: str) -> str:
            n = seen[i]
            if n.empty:
                return f"{capital(i)}: no numbers."
            a, b = int(n.index[0]), int(n.index[-1])
            first = f"{n.iloc[0]} in {a}{', the first year with numbers' if a > self.start else ''}"
            return f"{capital(i)}: {first}{f', and {n.iloc[-1]} in {b}' if a < b else ''}{', the last year with numbers' if b < self.end else ''}."

        if self.data.shape[1] <= 3:
            parts += [one(i) for i in self.data]
        else:
            last = self.data.loc[min(int(n.index[-1]) for n in seen.values() if len(n))]
            when_ = int(last.name)
            parts.append(f"In {when_}, all variables have a number for {'each' if last.max() == self.total else last.max()} of them." if last.max() == last.min() else f"In {when_}, {last.idxmax()} has a number for {last.max()} of them, and {last.idxmin()} for {last.min()}.")
            parts += [one(i) for i, n in seen.items() if n.empty or int(n.index[0]) > self.start or int(n.index[-1]) < self.end]
        return " ".join([*parts, "A comparison over time needs the same countries in every year."])

    def _sources(self) -> list[dict]:
        return [{"variable": k, "what it is": capital(v), "unit": VARIABLES[k].unit if k in VARIABLES and not self.own else "hours a year" if k == "hours" else "", "years": f"{self.start} to {self.end}", "source": self.source if self.own or k == "hours" or k not in VARIABLES else VARIABLES[k].source} for k, v in self.names.items()]

    def _years_table(self, every: int | None = None) -> Table:
        return Table(self.title, self.data, self.text, every=every, note=f"Number of countries. Data: {self.source}")

    def _variables_table(self) -> Table:
        rows = {}
        for k, v in self.names.items():
            t = self.long.dropna(subset=[k])
            n = self.data[v]
            rows[capital(v)] = {"countries": t.country.nunique(), "with every year": int((t.groupby("country").size() == self.end - self.start + 1).sum()), "first year": int(t.time.min()) if len(t) else 0, "last year": int(t.time.max()) if len(t) else 0, "most in one year": int(n.max())}
        return Table(f"{self.title}: each variable", pd.DataFrame(rows).T, note=f"Data: {self.source}")

    def _beside(self, other: Facts) -> Table:
        a, b = self._names_of_two(other)
        t = pd.DataFrame({f"{k} ({n})": getattr(f.data, how)() for n, f in ((a, self), (b, other)) for k, how in (("smallest", "min"), ("largest", "max"))})
        return Table(f"Countries with data: {a}, and {b}", t, note=f"Number of countries in one year. Data: {'; '.join(dict.fromkeys([self.source, other.source]))}")

    @staticmethod
    def _seen(n: pd.Series) -> pd.Series:
        """No line at zero before the first year with numbers and after the last one."""
        some = n.index[n > 0]
        return n.where((n.index >= some[0]) & (n.index <= some[-1])) if len(some) else n

    def _draw(self) -> Graph:
        d, _ = paper("one", ["one"])
        d.legend = []
        x = [int(k) for k in self.data.index]
        for n, (i, color) in enumerate(zip(self.data, (BLUE, SHIFT, INK, ALONG, GUESS, GRAY, GAP, "#b0413e"), strict=False)):
            d.data.append({"type": "scatter", "mode": "lines+markers" if len(x) < 3 else "lines", "x": x, "y": numbers(self._seen(self.data[i])), "line": {"color": color, "width": 2.4}, "hovertemplate": f"<b>{i}</b><br>%{{x}}: %{{y}} countries<extra></extra>"})
            if self.data.shape[1] > 1:
                d.legend.append({"mark": "line", "text": i, "color": color, "traces": [n]})
        d.layout["xaxis"] = axis("Year", range=[x[0] - 1, x[-1] + 1], zeroline=False)
        d.layout["yaxis"] = axis("Number of countries", range=[0, math.ceil(1.06 * int(self.data.max().max()))], zerolinewidth=1.6)
        d.layout["margin"] |= {"r": 24}
        d.source = f"Data: {self.source}"
        return d.finish(self.title, d.story([], [], "Which variable would make your sample small?", [], self.text), [], [], "", height=440)


__all__ = ["ACCOUNTS", "RENTS", "Contributions", "Coverage", "Gaps", "gap_terms", "members"]
