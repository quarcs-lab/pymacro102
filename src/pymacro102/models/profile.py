"""One country in numbers: income, growth, prices, work, spending, debt, and trade. Chapters 1 to 3 of the book."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from pymacro102._data import LEFT_OUT, OTHER, VARIABLES
from pymacro102._facts import OWN, Real, find, listed
from pymacro102._live import THE_NAME, Graph, words
from pymacro102._look import ALONG, BLUE, GAP, INK, SHIFT
from pymacro102._study import Study, rounded, said, small_numbers, source_row
from pymacro102._table import Table
from pymacro102._words import capital, the
from pymacro102.models.yearlines import Line, lines_over_years

US = "United States"
SINCE = 2000
SHARES = {"consumption": ("consumption", BLUE), "investment": ("investment", SHIFT), "government": ("government", GAP), "net_exports": ("net exports", ALONG)}


@dataclass(frozen=True)
class Row:
    """One key number."""

    name: str
    column: str
    unit: str
    digits: int = 1


ROWS = [
    Row("population", "population", "millions of people"),
    Row("GDP per person", "gdp_per_person", "US dollars of 2021, prices that compare countries (PPP)", 0),
    Row("growth of real GDP", "growth", "percent a year, national prices"),
    Row("inflation", "inflation", "percent a year, consumer prices"),
    Row("unemployment", "unemployment", "percent of the labor force"),
    Row("consumption", "consumption", "percent of GDP"),
    Row("investment", "investment", "percent of GDP"),
    Row("government consumption", "government", "percent of GDP"),
    Row("net exports", "net_exports", "percent of GDP"),
    Row("budget balance", "budget_balance", "percent of GDP, below zero is a deficit"),
    Row("government debt", "debt", "percent of GDP, gross, end of the year"),
    Row("current account", "current_account", "percent of GDP, below zero is a deficit"),
]
LINES = {  # the graphs with one variable: title, axis, unit after a number, the question, and a warning for the last line
    "income": ("gdp_per_person", "GDP per person in ", "GDP per person (US dollars of 2021, ratio scale)", "", "Is the distance between the two lines getting smaller?", "The dollars have the same purchasing power in every country, so these numbers compare levels in the same year. A line can rise faster or slower than real GDP per person in national prices, which .table('average') uses for growth."),
    "growth": ("growth", "Growth of real GDP in ", "Growth of real GDP (percent a year)", " percent", "In which years did output fall?", "Total real GDP, and not GDP per person."),
    "inflation": ("inflation", "Inflation in ", "Inflation (percent a year)", " percent", "When did prices rise fast?", "Consumer prices, average of the year."),
    "unemployment": ("unemployment", "Unemployment in ", "Unemployment (percent of the labor force)", " percent", "Which years stand out?", "Where many people work without a contract, a low unemployment rate does not mean that good jobs are easy to find."),
    "debt": ("debt", "Government debt in ", "Government debt (percent of GDP)", " percent", "When did the debt grow faster than GDP?", "Gross debt of the general government at the end of the year."),
    "current account": ("current_account", "The current account of ", "Current account balance (percent of GDP)", " percent", "Below zero, a country borrows from the rest of the world, or sells assets to it. For how long?", "Net exports, plus net income and transfers from abroad."),
}  # fmt: skip


SUBJECT = {"growth": "growth of real GDP", "inflation": "inflation", "unemployment": "unemployment", "debt": "government debt", "current account": "the current account balance"}


class CountryProfile(Study):
    """What `pm.country_profile` gives back."""

    graphs = dict.fromkeys(("income", "growth", "inflation", "unemployment", "spending", "debt", "current account"), "_draw")  # the ones with data stay
    tables = {"last year": "_last_year", "average": "_average"}

    def __init__(self, country: str, compare_with: str | None, start: int, end: int | None, data: object):
        self.real = real = Real(country, start, end, data)
        self.country = real.country
        other = None if compare_with is None else find(compare_with, real.table)
        self.other = None if other == self.country else other
        if real.start is not None and real.end is not None and real.end - real.start < 1:
            raise ValueError("A profile shows how a country changes, so it needs at least two years between start and end.")
        self.title = capital(f"{the(self.country)}{f' and {the(self.other)}' if self.other else ''}")
        t = real.table
        t = t[(t.year >= start) & (t.year <= (t.year.max() if real.end is None else real.end))]
        self._wide = {c: t.pivot(index="year", columns="country", values=c).dropna(axis=0, how="all") for c in {r.column for r in ROWS} | {"real_gdp"}}
        self.broken = [i for i in (self.country, self.other) if i in LEFT_OUT and not (i in real.mine and "gdp_per_person" in real.own)]
        if self.broken:  # the dollars of this country say nothing
            self._wide["gdp_per_person"] = self._wide["gdp_per_person"].drop(columns=self.broken, errors="ignore")
        self.rows = [r for r in ROWS if self._mine(r.column, self.country).size]
        if not self.rows:
            raise ValueError(f"The data have no key numbers of {the(self.country)} since {start}. Choose other years with start= and end=.")
        self.graphs = {i: "_draw" for i, (c, *_) in LINES.items() if self._mine(c, self.country).size >= 2}
        if all(self._mine(c, self.country).size >= 2 for c in SHARES):
            self.graphs = {k: v for i, v in self.graphs.items() for k, v in ([("spending", v), (i, v)] if i == "debt" else [(i, v)])}
            self.graphs.setdefault("spending", "_draw")
        self.worlds = tuple(self.graphs)
        who = [self.country, *([self.other] if self.other else [])]
        self.data = pd.concat({i: pd.DataFrame({r.column: self._mine(r.column, i) for r in self.rows}) for i in who}, names=["country", "year"]).reset_index()
        self.text = self._said()

    def _mine(self, column: str, country: str) -> pd.Series:
        wide = self._wide[column]
        return wide[country].dropna() if country in wide else pd.Series(dtype=float)

    def _both(self, column: str) -> pd.DataFrame:
        """The years in which both countries have a number, so that the two can be compared. Without such a year, the ones of the country."""
        a = self._mine(column, self.country)
        if self.other is None:
            return pd.DataFrame({self.country: a})
        b = self._mine(column, self.other)
        both = pd.DataFrame({self.country: a, self.other: b}).dropna()
        return both if len(both) else pd.DataFrame({self.country: a, self.other: b.reindex(a.index)})

    def _per_person(self) -> pd.DataFrame | None:
        """Real GDP per person in national prices: the right one for growth over the years."""
        if not {"real_gdp", "population"} <= set(self._wide) or not self._mine("real_gdp", self.country).size:
            return None
        gdp, people = self._both("real_gdp"), self._both("population")
        found = (gdp / people).dropna(subset=[self.country])
        found = both if self.other and len(both := found.dropna()) >= 2 else found
        return found if len(found) >= 2 else None

    def _said(self) -> str:
        me, you, parts = the(self.country), the(self.other) if self.other else "", []
        have = {r.column for r in self.rows}

        def last(column: str) -> tuple[int, float]:
            s = self._mine(column, self.country)
            return int(s.index[-1]), float(s.iloc[-1])

        if "gdp_per_person" in have:
            t = self._both("gdp_per_person")
            y, v = int(t.index[-1]), t.iloc[-1]
            beside = f", {said(100 * v.iloc[0] / v.iloc[1])} percent of the one in {you}" if self.other and v.notna().all() else ""
            parts.append(f"In {y}, GDP per person in {me} was ${v.iloc[0]:,.0f}{beside}.")
        if (t := self._per_person()) is not None:
            r = 100 * ((t.iloc[-1] / t.iloc[0]) ** (1 / (t.index[-1] - t.index[0])) - 1)
            moved = [f"{'grew' if v >= 0 else 'fell'} by {said(abs(v))} percent" for v in r.dropna()]
            again = "it also " if len(moved) == 2 and (r.iloc[0] >= 0) == (r.iloc[1] >= 0) else "it "
            parts.append(f"From {t.index[0]} to {t.index[-1]}, real GDP per person {moved[0]} a year{f', and in {you} {again}{moved[1]}' if len(moved) == 2 else ''}.")
        for column, form in {
            "growth": "In {y}, real GDP {grew} by {size} percent.", "inflation": "Inflation was {v} percent in {y}.", "unemployment": "Unemployment was {v} percent of the labor force in {y}.",
            "debt": "Government debt was {v} percent of GDP at the end of {y}.", "current_account": "The current account had a {kind} of {size} percent of GDP in {y}.",
        }.items():  # fmt: skip
            if column in have:
                y, v = last(column)
                parts.append(form.format(y=y, v=said(v), size=said(abs(v)), grew="grew" if v >= 0 else "fell", kind="surplus" if v >= 0 else "deficit"))
        parts += [f"GDP per person of {the(i)} is left out, because {LEFT_OUT[i]}." for i in self.broken]
        if self.real.own:
            t = self.real.table
            parts.append(small_numbers({c: t[t.country.isin(self.real.mine)][c] for c in self.real.own}))
        return " ".join(p for p in parts if p)

    def _source(self, *columns: str, others: bool = True) -> str:
        """The sources of these columns. A country of the student has its own one, and some countries use other agencies."""
        found = []
        for c in columns:
            special = [f"{s} ({who})" for (who, k), s in OTHER.items() if k == c and (others or who in (self.country, self.other))]
            found += [VARIABLES[c].source, *special]
        text = "; ".join(dict.fromkeys(found))
        mine = [c for c in columns if c in self.real.own]
        return f"{OWN} for {listed([the(i) for i in self.real.mine])}; the other countries: {text}" if mine else text

    def _sources(self) -> list[dict]:
        rows = []
        for who in (self.country, *([self.other] if self.other else [])):
            for r in self.rows:
                years = self._mine(r.column, who).index
                if len(years):
                    rows.append({"country": who} | source_row(r.column, who, self.real.table, r.column in self.real.own and who in self.real.mine, years))
        return rows

    # The tables ---------------------------------------------------------------------------------------------

    def _table(self, rows: list[tuple[str, str, list[float]]], title: str, note: str, columns: tuple[str, ...]) -> Table:
        who = [self.country, *([self.other] if self.other else [])]
        made = pd.DataFrame([[m, *v] for _, m, v in rows], index=[n for n, *_ in rows], columns=["meaning", *who])
        return Table(title, made, note=f"{note} Data: {self._source(*columns, others=False)}")

    def _last_year(self) -> Table:
        rows = []
        for r in self.rows:
            year, values = self._newest(r.column)
            rows.append((r.name, f"{r.unit}, {year}", [rounded(v, r.digits) for v in values]))
        made = self._table(rows, f"{self.title}: the newest numbers", "Each row has the last year with a number, so the years differ between the rows.", tuple(r.column for r in self.rows))
        made.text = self.text
        return made

    def _newest(self, column: str) -> tuple[str, list[float]]:
        """The number of the last year of the country, and the one of the other country in the same year, or in its own last year."""
        mine = self._mine(column, self.country)
        year = int(mine.index[-1])
        if self.other is None:
            return str(year), [float(mine.iloc[-1])]
        theirs = self._mine(column, self.other)
        if theirs.empty or year in theirs.index:
            return str(year), [float(mine.iloc[-1]), float(theirs.get(year, float("nan")))]
        near = min(theirs.index, key=lambda y: (abs(y - year), -y))
        return f"{year} ({the(self.other)}: {near})", [float(mine.iloc[-1]), float(theirs[near])]

    def _average(self) -> Table:
        rows, columns = [], []
        for name, unit, t in (("growth of population", "percent a year", self._both("population")), ("growth of GDP per person", "percent a year, national prices", self._per_person())):
            if t is not None and len(t) >= 2:
                rate = 100 * ((t.iloc[-1] / t.iloc[0]) ** (1 / (t.index[-1] - t.index[0])) - 1)
                rows.append((name, f"{unit}, {t.index[0]} to {t.index[-1]}", [rounded(float(v), 1) for v in rate]))
                columns += ["population"] if name.endswith("population") else ["real_gdp"]
        for r in self.rows:
            if r.column in ("population", "gdp_per_person"):
                continue
            t = self._both(r.column)
            holes = int(t.index[-1] - t.index[0]) + 1 - len(t)
            rows.append((r.name, f"{r.unit}, {t.index[0]} to {t.index[-1]}{f' ({len(t)} years)' if holes else ''}", [rounded(float(v), 1) for v in t.mean()]))
            columns.append(r.column)
        grown = [name for name, *_ in rows if name.startswith("growth of") and name != "growth of real GDP"]
        first = {0: "The rows are", 1: f"The row {(grown or [''])[0]} is a constant yearly rate between the first and the last year, and the other rows are", 2: "The first two rows are constant yearly rates between the first and the last year, and the other rows are"}[len(grown)]
        note = f"{first} simple averages of the years. One extreme year, such as one with very high inflation, can move an average much."
        return self._table(rows, f"{self.title}: averages over the years", note, tuple(columns))

    # The graphs ---------------------------------------------------------------------------------------------

    def plot(self, graph: str | None = None, *, country: str | None = None) -> Graph:
        """An interactive graph with a list of countries.

        graph: the name of a graph. Without a name, you get the first one.
        country: start with another country.
        """
        name = self._name(graph, self.graphs, "graph")
        return self._spending(country) if name == "spending" else self._draw(name, country)

    def _draw(self, name: str, country: str | None) -> Graph:
        column, title, axis_title, unit, still, note = LINES[name]
        wide = self._wide[column]
        names = [i for i in sorted(wide) if wide[i].notna().sum() >= 2 and not (column == "gdp_per_person" and i in LEFT_OUT)]
        me = find(self.country if country is None else country, self.real.table, names, f" for {VARIABLES[column].what}")
        series = {i: wide[i].dropna() for i in names}
        beside = series.get(self.other) if self.other else None
        money = name == "income"
        lines = [Line(THE_NAME, series, BLUE)]
        if beside is not None:
            lines.insert(0, Line(the(self.other), beside, INK, width=2))
        told = {}
        for i in names:
            s = series[i]
            a, b = (int(s.index[0]), float(s.iloc[0])), (int(s.index[-1]), float(s.iloc[-1]))
            if money:
                part = f", {said(100 * b[1] / beside[b[0]])} percent of the one in {the(self.other)}" if beside is not None and i != self.other and b[0] in beside.index else ""
                before = f" In {a[0]}, it was {said(100 * a[1] / beside[a[0]])} percent." if part and a[0] in beside.index else ""
                told[i] = f"In {b[0]}, GDP per person in {the(i)} was ${b[1]:,.0f}{part}.{before}"
            else:
                told[i] = f"In {b[0]}, {SUBJECT[name]} {'of' if name == 'current account' else 'in'} {the(i)} was {said(b[1])} percent{' of GDP' if name in ('debt', 'current account') else ''}. The average of {a[0]} to {b[0]} is {said(float(s.mean()))} percent, the highest number is {said(float(s.max()))} percent, in {s.idxmax()}, and the lowest one is {said(float(s.min()))} percent, in {s.idxmin()}."
        return lines_over_years(
            me, names, lines, told, title=words(title, THE_NAME), axis_title=axis_title, unit=unit, still=still, ratio=money, money=money, least=0 if money else 3,
            source=f"{note} Data: {self._source(column)}",
        )  # fmt: skip

    def _spending(self, country: str | None) -> Graph:
        wide = {c: self._wide[c] for c in SHARES}
        names = sorted(i for i in set.intersection(*(set(w) for w in wide.values())) if min(w[i].notna().sum() for w in wide.values()) >= 2)
        me = find(self.country if country is None else country, self.real.table, names, " for the shares of spending")
        lines = [Line(name, {i: wide[c][i].dropna() for i in names}, color) for c, (name, color) in SHARES.items()]
        told = {}
        for i in names:
            t = pd.DataFrame({c: wide[c][i] for c in SHARES}).dropna()
            if t.empty:
                told[i] = f"The four shares of {the(i)} are from different years."
                continue
            v = t.iloc[-1]
            told[i] = f"In {t.index[-1]}, {the(i)} used {said(v.consumption)} percent of its GDP for consumption, {said(v.investment)} percent for investment, and {said(v.government)} percent for government consumption. Net exports were {said(v.net_exports)} percent."
        return lines_over_years(
            me, names, lines, told, title=words("The uses of GDP in ", THE_NAME), axis_title="Percent of GDP", unit=" percent of GDP", least=10,
            still="Which share moves most in a crisis?", subtitle="Y = C + I + G + NX, each part as a share of GDP",
            source=f"The four shares add up to 100, apart from statistical differences of the source. Government consumption is less than government spending: it has no transfers, no interest, and no public investment. Data: {self._source(*SHARES)}",
        )  # fmt: skip


def country_profile(country: str = "Bolivia", compare_with: str | None = US, start: int = SINCE, end: int | None = None, data: object = None) -> CountryProfile:
    """One country in numbers: income, growth, inflation, unemployment, spending, debt, and the current account. Chapters 1 to 3 of the book.

    pm.country_profile("Bolivia")                                   the newest key numbers, beside the United States
    pm.country_profile("Bolivia").plot()                            GDP per person over the years, with a list of countries
    pm.country_profile("Japan", compare_with="South Korea")         beside another country
    pm.country_profile("Bolivia", start=1980).plot("inflation")     more years
    pm.country_profile("Bolivia").table("average")                  averages over the years, and growth rates

    country: the name of a country, such as "Bolivia", or its code, such as "BOL".
    compare_with: a second country beside it. compare_with=None shows one country alone.
    start, end: the first and the last year. Without them, from 2000 to the newest year of each variable.
    data: your own table with a column year and at least one of these variables, or a newer table of the library.

    Its graphs are .plot("income"), .plot("growth"), .plot("inflation"), .plot("unemployment"), .plot("spending"), .plot("debt"), .plot("current account").
    Its tables are .table("last year"), .table("average").
    """
    return CountryProfile(country, compare_with, start, end, data)


__all__ = ["CountryProfile", "country_profile"]
