"""Prices and money."""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pandas as pd

from pymacro102._facts import find, listed, world
from pymacro102._groups import groups
from pymacro102._live import Graph
from pymacro102._look import axis
from pymacro102._regression import Fit, least_squares
from pymacro102._table import Table
from pymacro102._words import capital, the
from pymacro102.facts._ask import What, by_of, time_of, without
from pymacro102.facts._careful import Careful, form_typed, large, largest_two
from pymacro102.facts._core import digits, once
from pymacro102.facts._files import File, bolivia
from pymacro102.facts._lines import COLORS, COVER, FEWEST, Lines
from pymacro102.facts._points import Points
from pymacro102.facts._sources import BEA, BIS, BLS, FED, GID, OECD, WDI
from pymacro102.models.truedata import numbers
from pymacro102.models.yearlines import paper

# Inflation --------------------------------------------------------------------------------------------------

SHORT = (  # the World Bank has no numbers here for 30 years or more, and its second database does
    "Argentina", "Venezuela", "Zimbabwe", "Lebanon", "United Arab Emirates", "Sierra Leone", "Guinea", "Afghanistan", "Mozambique", "Namibia", "Turkmenistan", "Liberia", "Comoros", "Eritrea", "Oman", "Yemen", "Nicaragua",
)  # fmt: skip


def _believable(t: pd.DataFrame) -> pd.DataFrame:
    """Without Zimbabwe before 2009: the database has falling prices in years of very high inflation, such as −28 percent in 1998 and −73 percent in 2007."""
    return t[~((t.iso3 == "ZWE") & (t.year < 2009))]


def _in_percent(t: pd.DataFrame) -> pd.DataFrame:
    """The file has 100 × the change of the logarithm. The library shows percent everywhere."""
    return t.assign(**{c: 100 * np.expm1(t[c] / 100) for c in ("inflation", "core_inflation") if c in t})


INFLATION_US = File("ch08/fig8-1.csv", {"inflation_cpi": "inflation"}, BLS, country="United States")
INFLATION_WORLD = File("ch12/inflation_annual.csv", {"inflation": "inflation"}, f"{WDI}; for the United States, {BLS}", few=SHORT)
INFLATION_LONGER = File("ch08/inflation_panel.csv", {"inflation": "inflation"}, f"{WDI}; earlier years: {GID}", kept=False, shape=_believable)
MONTHS = "Eurostat; OECD Data Explorer; International Monetary Fund, Consumer Price Index; and U.S. Bureau of Labor Statistics, through FRED"
INFLATION_MONTHS = File("ch10/inflation_panel.csv", {"inflation": "inflation", "core_inflation": "core_inflation"}, MONTHS, shape=_in_percent)
INFLATION_MONTHS_MORE = File("ch12/cpi_monthly.csv", {"inflation_all": "inflation", "inflation_core": "core_inflation"}, f"{BIS}, consumer prices; {OECD}; Eurostat; International Monetary Fund, Consumer Price Index; and {BLS}")
_BOLIVIA = bolivia("ch10", {"inflation_log": "inflation"}, "National Statistics Institute of Bolivia, through the International Monetary Fund, Consumer Price Index")
INFLATION_BOLIVIA = replace(_BOLIVIA, shape=lambda t: _BOLIVIA.shape(t).assign(inflation_log=lambda w: 100 * np.expm1(w.inflation_log / 100)))
DEFLATOR_US = File("ch02/fig2-5.csv", {"inflation_gdpdef": "deflator_inflation"}, BEA, country="United States")
DEFLATOR_WORLD = File("ch02/deflator_world.csv", {"inflation": "deflator_inflation"}, WDI)

INFLATION = What("inflation", "inflation", "percent a year", (INFLATION_US, INFLATION_WORLD, INFLATION_LONGER))
YEAR_AGO = "Each month is compared with the same month one year before."
INFLATION_BY_MONTH = What("inflation", "inflation", "percent a year", (INFLATION_MONTHS, INFLATION_MONTHS_MORE, INFLATION_BOLIVIA), note=YEAR_AGO)
CORE = What("core_inflation", "core inflation", "percent a year", (INFLATION_MONTHS, INFLATION_MONTHS_MORE), note=f"Core inflation leaves out energy and food. {YEAR_AGO}")
DEFLATOR = What("deflator_inflation", "inflation of the GDP deflator", "percent a year", (DEFLATOR_US, DEFLATOR_WORLD), note="The GDP deflator has the prices of everything that a country produces, and not the ones of what households buy.")


def _is_month(v: object) -> bool:
    return isinstance(v, str) and len(v.strip()) > 4


def _zimbabwe(f: Lines) -> str:
    """The years of hyperinflation are not in the graph, so a reader has to know it."""
    if "Zimbabwe" not in f.levels_of or f.what.column != "inflation":
        return ""
    return "The numbers of Zimbabwe begin in 2009 here, so its years of hyperinflation are missing. The source has falling prices in many of the years before, such as −73 percent in 2007, and nobody can believe that."


GONE = "Venezuela"  # its inflation is far above the one of its neighbors, and the World Bank has no numbers after 2016


def _venezuela(f: Lines) -> str:
    """A group without the country with the highest inflation of the world: a reader has to know it."""
    if f.own or f.what.column != "inflation" and not isinstance(f, HighInflation) or f.dated or GONE not in f.people.names or f._last_year <= 2016 or GONE in f.people.asked and f.typed.get("countries") is not None:
        return ""
    if f.by in ("region", "income") and not isinstance(f, HighInflation):  # one country does not move a median
        return ""
    if isinstance(f, HighInflation):
        return f"{GONE} has no numbers after 2016 in these data, although its inflation stayed far above 25 percent, so it does not count in the later years."
    return f"{GONE} has no numbers after 2016 in these data. Its inflation was very high: pm.facts.inflation(\"{GONE}\") has it from a second database."


def _missing_years(f: Lines) -> str:
    return " ".join(i for i in (_zimbabwe(f), _venezuela(f)) if i)


def inflation(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines:
    """Inflation over the years, or over the months: how fast prices rise, in percent a year.

    start, end: a year, or a month such as "2020-01". With a month, you get consumer prices for each month, from 2015 or 2020 on.
    measure: "consumer prices", "core" for consumer prices without energy and food, or "GDP deflator". Core inflation has months and begins in 2015 or later. A list such as ["consumer prices", "core"] shows both for one country.
    form: "level", or "change" for the change in percentage points over one year
    data: your own table with the columns country, year, and inflation, in percent a year

    pm.facts.inflation(["Bolivia", "Peru", "Japan"], start=1990)
    pm.facts.inflation("OECD", country="Japan", start=2000)
    pm.facts.inflation(["United States", "Euro area"], start="2020-01", measure="core")
    """
    typed = locals()
    listed_ = [str(i).lower() for i in measure] if isinstance(measure, (list, tuple)) else []
    months = _is_month(start) or _is_month(end) or any("core" in i for i in listed_)
    measures = {"consumer prices": INFLATION_BY_MONTH if months else INFLATION, "core": CORE, "GDP deflator": DEFLATOR}
    first = 1948 if measure is not None and "deflator" in str(measure).lower() else 1960 if not months and "core" not in str(measure).lower() else None
    story = "When was inflation high, and how long did it stay high?" if year is None else "Where was inflation high, and was it high in all countries in the same year?"
    return Careful("inflation", typed, measures, ["United States"], first, topic="inflation", model='as_ad(country="Bolivia")', story=story, tell=_missing_years)


# Periods of many years --------------------------------------------------------------------------------------

LONG = File("ch13/inflation_long_annual.csv", {"inflation": "inflation"}, "Bank of England, A Millennium of Macroeconomic Data; UK Office for National Statistics; Jordà, Schularick, and Taylor, Macrohistory Database; and World Bank, World Development Indicators", kept=False)
INFLATION_LONG = What("inflation", "inflation", "percent a year", (LONG,))


class _Year(int):
    """A year, and not the first year of a period."""


class Periods(Careful):
    """The average of each period of many years: bars for a few countries, and lines for many."""

    graphs = {"periods": "_draw"}
    tables = {"periods": "_years_table", "countries": "_countries_table"}

    def __init__(self, typed: dict, wide: int, **more):
        if isinstance(wide, bool) or not isinstance(wide, (int, np.integer)) or wide < 2:
            raise ValueError(f"average is the number of years of each period, such as average=20, and not {wide!r}.")
        self.long = int(wide)
        super().__init__("inflation_over_centuries", {k: v for k, v in typed.items() if k != "average"}, INFLATION_LONG, ["United Kingdom"], **more)
        self.typed = typed

    def _read(self, table: pd.DataFrame, start: object, end: object, as_book: bool) -> None:
        super()._read(table, start, end, as_book)
        path, rows, self.last = self.path, {}, {}
        for a in range(int(path.index[0]), int(path.index[-1]) + 1, self.long):
            w = path.loc[a : a + self.long - 1]
            if len(w) >= 5:
                rows[a], self.last[a] = w.mean().where(w.notna().sum() >= COVER * len(w)), int(w.index[-1])
        if not rows:
            raise ValueError("A period needs at least five years. Choose an earlier start.")
        self.path = pd.DataFrame(rows).T.dropna(axis=1, how="all")
        self.path.index.name, self.path.columns.name = "first year", None
        self.start, self.end = _Year(self.path.index[0]), _Year(self.last[int(self.path.index[-1])])

    def _time(self, t: object, long: bool = True) -> str:
        if isinstance(t, _Year):
            return str(int(t))
        last = getattr(self, "last", {})
        return f"{int(t)} to {last[int(t)]}" if not isinstance(t, pd.Timestamp) and int(t) in last else super()._time(t, long)

    @property
    def title(self) -> str:
        return super().title + (f", averages of {self.long} years" if len(self.path) > 1 else ", average of the period")

    def _number(self, v: float) -> str:
        return large(v) + self._back if large(v) else super()._number(v)

    def _decided(self) -> str:
        """One year of hyperinflation can make the average of twenty years."""
        found = []
        for i in self.path:
            s = self.levels[i]
            for a, v in self.path[i].dropna().items():
                w = s.loc[a : self.last[int(a)]].dropna()
                if v > 20 and w.max() > 0.5 * w.sum():
                    k = int(w.idxmax())
                    rest = w.drop(k).mean()
                    found.append((v, f"The average of {self._time(a)} in {the(i)} is decided by one year: {k} had {self._number(w[k])}, and without it the average is {self._number(rest)}."))
        return " ".join(text for _, text in sorted(found, reverse=True)[:1])

    def _said(self) -> str:
        n = self.last[int(self.path.index[-1])] - int(self.path.index[-1]) + 1
        if len(self.path) == 1:
            return once(super()._said(), f"Each number is the average of {n} years.", self._decided())
        short = f"The last period has only {n} years." if n < self.long else ""
        return once(super()._said(), f"Each number is the average of {self.long} years.", short, self._decided())

    def _line_said(self, i: str) -> str:
        s = self.path[i].dropna()
        if len(s) == 1:
            return f"{capital(the(i))}: {self._number(s.iloc[0])} from {self._time(s.index[0])}."
        return f"{capital(the(i))}: {self._number(s.iloc[0])} from {self._time(s.index[0])}, and {self._number(s.iloc[-1])} from {self._time(s.index[-1])}."

    def _timed(self, t: pd.DataFrame) -> pd.DataFrame:
        t = t.set_axis([self._time(i) for i in t.index])
        t.index.name = "period"
        return t

    def _x_axis(self, d) -> None:
        super()._x_axis(d)
        d.layout["xaxis"]["title"]["text"] = "First year of each period"

    def _y_axis(self, d, seen: pd.DataFrame, zero: bool = True) -> None:
        """A period of hyperinflation is cut, so that all other periods stay visible."""
        most, next_ = largest_two(self.path)
        self.cut = most > 8 * next_
        super()._y_axis(d, seen.clip(upper=1.3 * next_) if self.cut else seen, zero)

    @property
    def source(self) -> str:
        if not getattr(self, "cut", False):
            return super().source
        i, a = self.path.max().idxmax(), self.path.max(axis=1).idxmax()
        return f"{super().source}. {capital(the(i))} in {self._time(a)} goes far beyond the picture: {self._number(self.path[i][a])}"

    def _few(self) -> Graph:
        if self.path.shape[1] > 3:
            return super()._few()
        d, _ = paper("one", ["one"])
        d.legend = []
        x = [self._time(i) for i in self.path.index]
        for n, i in enumerate(self.path):
            s = self.path[i]
            d.data.append({"type": "bar", "x": x, "y": numbers(s), "customdata": numbers(s), "marker": {"color": COLORS[n]}, "hovertemplate": self._hover(i)})
            if self.path.shape[1] > 1:
                d.legend.append({"mark": "bar", "text": i, "color": COLORS[n], "traces": [n]})
        self._y_axis(d, self.path)
        d.layout["xaxis"] = axis("Period", type="category", zeroline=False, tickangle=-45)
        if self.cut:
            i, a = self.path.max().idxmax(), self.path.max(axis=1).idxmax()
            d.layout["annotations"] = [{"x": self._time(a), "y": 1, "yref": "paper", "yanchor": "top", "text": f"up to {large(self.path[i][a]) or self._number(self.path[i][a])}", "showarrow": False, "bgcolor": "#ffffff", "borderpad": 3, "font": {"size": 13}}]
        d.layout["barmode"] = "group"
        d.layout["margin"] |= {"r": 24}
        d.source = f"{capital(self._countries_said())}. Data: {self.source}"
        return d.finish(self.title, d.story([], [], self.story, [], self.text), [], [], "", height=460)


def inflation_over_centuries(countries=None, *, country=None, start=None, end=None, average=20, data=None) -> Periods:
    """Average inflation in periods of 20 years, in the United Kingdom since 1737 and in 17 other countries since 1871.

    average: the number of years of each period
    data: your own table with the columns country, year, and inflation, in percent a year

    pm.facts.inflation_over_centuries(["United Kingdom", "United States"], start=1877)
    pm.facts.inflation_over_centuries("Japan", average=10)
    """
    typed = locals()
    return Periods(typed, average, model='as_ad(country="Bolivia")', shade=False, story="Was inflation always above zero? In which periods did prices fall?")


# How many countries -----------------------------------------------------------------------------------------


class HighInflation(Careful):
    """The share of countries with more inflation than a limit, in each year."""

    tables = {"years": "_years_table", "countries": "_countries_table"}

    def __init__(self, typed: dict):
        above = typed["above"]
        if isinstance(above, bool) or not isinstance(above, (int, float, np.integer, np.floating)):
            raise ValueError(f"above is a rate of inflation in percent, such as above=25, and not {above!r}.")
        self.above = float(above)
        if by_of(typed["by"]) == "decade":
            raise ValueError('by is "region" or "income" here, and not "decade".')
        what = What("inflation", "inflation", "percent a year", (INFLATION_WORLD,))
        names = sorted(set(INFLATION_WORLD.table().country) - {"Euro area"})
        super().__init__("countries_with_high_inflation", typed, what, names, model='as_ad(country="Bolivia")', shade=False, story="In which years did many countries have high inflation at the same time?")
        self.data = pd.concat([self.path, self.many.add_suffix(", number of countries")], axis=1)

    def _read(self, table: pd.DataFrame, start: object, end: object, as_book: bool) -> None:
        by, self.by = self.by, None
        super()._read(table, start, end, as_book)
        self.by, w = by, self.path
        if w.shape[1] < FEWEST:
            here = f"your table has {'one country' if w.shape[1] == 1 else 'two countries'}" if self.own else f"here is only {the(w.columns[0])}" if w.shape[1] == 1 else "here are only two"
            raise ValueError(f'This is a share of countries, so it needs at least three of them, and {here}. Choose a group, such as "Latin America and Caribbean". The inflation of one country is in pm.facts.inflation({w.columns[0]!r}).')
        self.rates = w
        column = groups().set_index("country")["region" if by == "region" else "income"]
        order = ["high", "upper middle", "lower middle", "low"] if by == "income" else sorted(column.dropna().unique())
        parts = {"share of countries": list(w)} if by is None else {f"{i.capitalize()} income" if by == "income" else i: [k for k in w if column.get(k) == i] for i in order}
        parts = {i: v for i, v in parts.items() if len(v) >= (1 if by is None else FEWEST)}
        if not parts:
            raise ValueError("No group has three countries with data. Choose more countries.")
        self.many = pd.DataFrame({i: w[v].notna().sum(axis=1) for i, v in parts.items()})
        self.path = pd.DataFrame({i: 100 * (w[v] > self.above).sum(axis=1) / self.many[i].where(self.many[i] > 0) for i, v in parts.items()})
        self.path.index.name = self.many.index.name = "year"
        self.what = What("share", f"share of countries with inflation above {digits(self.above):g} percent", "percent of countries", ())
        self.whats = [self.what]

    @property
    def title(self) -> str:
        return capital(self.what.name) + {"region": " by region", "income": " by income group"}.get(self.by or "", "") + self._years_asked

    @property
    def _axis_name(self) -> str:
        return "Share of countries (percent)"

    def _countries_said(self) -> str:
        return f"{len(self.levels_of)} {self.people.words or 'countries'}"

    def _said(self) -> str:
        a, b = self.path.index[0], self.path.index[-1]
        parts = [f"{capital(self._countries_said())}, {a} to {b}."]
        for i in list(self.path)[: 1 if self.by is None else 9]:
            s = self.path[i].dropna()
            k = s.idxmax()
            parts.append(f"{'The share' if self.by is None else i}: {self._number(s.iloc[-1])} in {s.index[-1]}" + (f", and at most {self._number(s[k])} in {k}." if k != s.index[-1] else "."))
        n = self.many.sum(axis=1)
        parts.append(f"Not every country has data in every year: {n.iloc[0]} in {a}, and {n.iloc[-1]} in {b}.")
        return " ".join(i for i in [*parts, *([without(self.missing)] if self.missing and self.typed['countries'] is not None else []), _venezuela(self)] if i)

    def _countries_table(self, every: int | None = None) -> Table:
        """The countries behind the share: how many years each one had high inflation, and when."""
        high = self.rates.where(self.rates > self.above)
        n = high.notna().sum()
        rows = {i: {"years with high inflation": int(n[i]), "years with data": int(self.rates[i].notna().sum()), "first": str(high[i].first_valid_index()), "last": str(high[i].last_valid_index()), "highest inflation": digits(high[i].max()), "in": str(high[i].idxmax())} for i in n[n > 0].index}
        limit = f"{digits(self.above):g} percent"
        a, b = self.path.index[0], self.path.index[-1]
        if not rows:
            raise ValueError(f"No country of this choice had inflation above {limit} from {a} to {b}, so there is nothing to list. Choose a lower border, such as above=10, or more years.")
        t = pd.DataFrame(rows).T.astype({"years with high inflation": int, "years with data": int, "highest inflation": float})
        t = t.sort_values(["years with high inflation", "highest inflation"], ascending=False)
        t.index.name = "country"
        return Table(f"Countries with inflation above {limit}, {a} to {b}", t, every=every, note=f"{len(t)} of {len(self.levels_of)} countries had at least one such year. Inflation is in percent a year. Data: {self.source}")

    def _sources(self) -> list[dict]:
        return [{"variable": "share of countries", "what it is": capital(self.what.name), "unit": self.what.unit, "years": f"{self.start} to {self.end}", "source": self.source}]


def countries_with_high_inflation(countries=None, *, start=None, end=None, by=None, above=25, data=None) -> HighInflation:
    """The share of countries with high inflation, in percent of all countries with data.

    above: what high means, as inflation in percent a year
    data: your own table with the columns country, year, and inflation, in percent a year, for at least three countries
    .table() has the share in each year, and .table("countries") has the countries with high inflation.

    pm.facts.countries_with_high_inflation("Latin America and Caribbean")
    pm.facts.countries_with_high_inflation(above=10, start=1980)
    pm.facts.countries_with_high_inflation(by="income")
    """
    return HighInflation(locals())


# The price level --------------------------------------------------------------------------------------------

PRICE_LEVEL = What("price_level", "price level", "index, 2012 = 100", (
    File("ch02/fig2-4.csv", {"gdp_deflator_2012_100": "price_level"}, BEA, country="United States"),
    File("ch02/deflator_world.csv", {"deflator_2012_100": "price_level"}, WDI),
), kind="index", note="The price level is the GDP deflator, the prices of everything that a country produces.")  # fmt: skip


def price_level(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """The price level over the years, as an index: the GDP deflator, with 2012 = 100. It says how prices change in a country, and not which country is expensive.

    form: "level", "growth" for inflation, "log" for a ratio scale, or "index" with 100 in the first year
    data: your own table with the columns country, year, and price_level, as an index above zero

    pm.facts.price_level(["Bolivia", "Japan"], start=1990, form="index")
    pm.facts.price_level(form="log")
    pm.facts.price_level("OECD", start=2000, form="growth", by="income")
    """
    typed, word = locals(), form_typed({"form": form})
    if data is None and word in ("level", "log") and (year == 2012 or isinstance(year, list) and set(year) == {2012}):
        raise ValueError("The price level is 100 in 2012 in every country, because this is its base. Choose another year, such as year=2020, and the number says how much prices rose since 2012.")
    story = {"log": "On a ratio scale, a steeper line is more inflation. When was the line steep?", "growth": "When did prices rise fast?"}.get(word, "When did prices rise fast? Try form=\"log\": there, a steeper line is more inflation.")
    more = lambda f: "Every country has its own index, so a higher number means that prices rose more since 2012, and not that the country is more expensive." if len(f.levels_of) > 1 and f.form in ("level", "log") else ""  # noqa: E731
    return Careful("price_level", typed, PRICE_LEVEL, ["United States"], model='quantity_theory(country="Bolivia")', story=story if year is None else "Where did prices rise most since 2012?", tell=more)


# Money ------------------------------------------------------------------------------------------------------

NEW_DEFINITION = {("SLE", 2001), ("SLE", 2015), ("GRD", 2024), ("GRD", 2025), ("GNB", 1990), ("BOL", 2020), ("JPN", 2001), ("CAN", 2001), ("CAN", 2007), ("GBR", 1992), ("CHE", 2000)}  # the statistics changed their definition or their unit of money


# The five years of rich countries differ by more than 15 points from the Macrohistory Database: Canada in 2001 has +125 percent here and +6 percent there, and Japan in 2001 has −17 and +3.


def _without_breaks(t: pd.DataFrame) -> pd.DataFrame:
    return t[[k not in NEW_DEFINITION for k in zip(t.iso3, t.year, strict=True)]]


def _money_growth(t: pd.DataFrame) -> pd.DataFrame:
    """Without May 2020 to April 2021 for M1: savings deposits became a part of it in May 2020."""
    d = pd.to_datetime(t.date)
    return t.assign(m1=t.m1.mask((d >= "2020-05-01") & (d <= "2021-04-01")))


MONEY_US = File("ch14/fig14-6.csv", {"currency": "currency", "m1": "m1", "m2": "m2"}, FED, country="United States", shape=_money_growth)
MONEY_WORLD = File("ch14/money_world.csv", {"broad_money_growth": "broad_money"}, WDI, shape=_without_breaks, note="Years in which a country has a new definition of money are left out, such as 2020 in Bolivia and 2001 in Japan.")
MONEY_YEARS = File("ch14/money_world.csv", {"broad_money_growth": "money_growth"}, WDI, shape=_without_breaks)
M1 = "M1 adds the bank deposits that people can pay with at any time. M1 has no numbers from May 2020 to April 2021, because savings deposits became a part of it in May 2020."
BROAD = "Broad money is cash and most bank deposits."
MONEY = {
    "currency": What("currency", "growth of currency", "percent a year", (MONEY_US,), label="currency", note=f"Currency is banknotes and coins. {YEAR_AGO}"),
    "M1": What("m1", "growth of M1", "percent a year", (MONEY_US,), label="M1", note=f"{M1} {YEAR_AGO}"),
    "M2": What("m2", "growth of M2", "percent a year", (MONEY_US,), label="M2", note=f"M2 also has savings deposits and other deposits for a short time. {YEAR_AGO}"),
    "broad money": What("broad_money", "growth of broad money", "percent a year", (MONEY_WORLD,), label="broad money", note=f"{BROAD} The end of each year is compared with the end of the year before."),
}  # fmt: skip
MONEY_GROWTH = What("money_growth", "money growth", "percent a year", (MONEY_YEARS,), kind="ratio")
INFLATION_BESIDE = What("inflation", "inflation", "percent a year", (INFLATION_WORLD, INFLATION_LONGER), kind="ratio")
MONEY_AVERAGE = What("money_growth", "money growth", "percent a year", (MONEY_YEARS,), kind="ratio")
INFLATION_ALL = File("ch08/inflation_panel.csv", {"inflation": "inflation"}, INFLATION_LONGER.source, kept=False)
INFLATION_AVERAGE = What("inflation", "inflation", "percent a year", (INFLATION_ALL,), kind="ratio")


class Money(Careful):
    """A year without a number stays open in the line, because the number was left out on purpose."""

    def _few(self) -> Graph:
        path = self.path
        if not self.dated and self.by is None:
            self.path = path.reindex(range(int(path.index[0]), int(path.index[-1]) + 1)).rename_axis(path.index.name)
        try:
            g = super()._few()
        finally:
            self.path = path
        if not self.own:
            for t in g._picture.data:
                t["connectgaps"] = False
        return g


LEVELS = File("ch08/money_prices_panel.csv", {"money": "money", "cpi": "prices"}, "Jordà, Schularick, and Taylor, Macrohistory Database; MeasuringWorth, U.S. consumer prices; and Federal Reserve, M2, through FRED", kept=False)


class Decades(Points):
    """Points for the decades of one country."""

    def _line(self, t: pd.DataFrame) -> Fit:
        return least_squares(t.x, t.y, t.index // 10)  # neighbors are ten years apart

    @staticmethod
    def _in_decades(x: object) -> object:
        if isinstance(x, str):
            if x == "years":
                return "decades"
            for a, b in ((" years.", " decades."), ("In years in which", "In decades in which"), ("between the years", "between the decades"), ("when one year lies", "when one decade lies"), ("so the years are", "so the decades are"), ("over the years", "over the decades"), ("Each point is one year", "Each point is one decade"), ("neighboring years", "neighboring decades"), ("Which years", "Which decades"), ("the year before", "the decade before")):
                x = x.replace(a, b)
            return x
        if isinstance(x, list):
            return [Decades._in_decades(i) for i in x]
        if isinstance(x, dict):
            return {k: Decades._in_decades(v) for k, v in x.items()}
        return x

    def _warnings(self, t: pd.DataFrame, fit: Fit) -> list[str]:
        return [i.replace('Try form="change".', "").strip() for i in super()._warnings(t, fit)]

    def _said(self) -> str:
        return self._in_decades(super()._said())

    def table(self, *args: object, **more: object) -> Table:
        t = super().table(*args, **more)
        for name in ("data", "_rows"):
            if (one := getattr(t, name)) is not None and "meaning" in one:
                setattr(t, name, one.assign(meaning=[self._in_decades(i) for i in one.meaning]))
        return t

    def _draw_points(self, country: str | None = None) -> Graph:
        g = super()._draw_points(country)
        p = g._picture  # every sentence about years is one about decades here
        for name in ("title", "story", "source", "subtitle"):
            setattr(p, name, self._in_decades(getattr(p, name)))
        g._state.tables = self._in_decades(g._state.tables)
        for name in ("labels", "years"):
            g._state.tables[name] = [[f"{k}s" for k in self.every[i].index] for i in sorted(self.every)]
        return g


def _year(name: str, v: object, last: bool = False) -> int | None:
    return None if v is None else time_of(name, v, last).year


def _by_decade(typed: dict) -> Points:
    """Growth of money and of prices in each decade, as the constant rate that gives the same rise."""
    if typed["countries"] is not None:
        raise ValueError('by="decade" shows the decades of one country, such as country="Japan". Leave out countries.')
    if typed["year"] is not None:
        raise ValueError('by="decade" needs a period with start= and end=, and not year=.')
    if typed["data"] is not None:
        raise ValueError('by="decade" works with the data of the book only. Leave out by= for your own table.')
    t = LEVELS.table()
    first, last = _year("start", typed["start"]) or 1870, _year("end", typed["end"], True) or 2030
    rows, ends = [], {}
    for name, w in t.groupby("country"):
        w = w.set_index("time")[["money", "prices"]]
        for a in range(int(first) // 10 * 10, 2030, 10):
            years = [k for k in w.index if max(a, first) <= k <= min(a + 10, last)]
            if len(years) >= 5 and years[-1] - years[0] >= 5:
                x, y = w.loc[years[0]], w.loc[years[-1]]
                g = 100 * ((y / x) ** (1 / (years[-1] - years[0])) - 1)
                rows.append({"country": name, "time": a, "money_growth": g.money, "inflation": g.prices})
                ends[name] = years[-1]
    whole = pd.DataFrame(rows, columns=["country", "time", "money_growth", "inflation"]).dropna()
    if typed["country"] is not None and find(typed["country"], world()) not in set(t.country):
        raise ValueError(f"The data have no decades of {the(find(typed['country'], world()))}. They have {listed([the(i) for i in sorted(t.country.unique())])}.")
    file = _Ready(LEVELS, whole)
    until = ends.get("United States" if typed["country"] is None else find(typed["country"], world()), 0)
    x = What("money_growth", "money growth", "percent a year", (file,), kind="ratio")
    y = What("inflation", "inflation", "percent a year", (file,), kind="ratio")
    return Decades("money_growth_and_inflation", typed | {"form": typed["form"] or "level", "start": None, "end": None}, x, y, usual_country="United States", model='quantity_theory(country="Bolivia")',
                   story="Do decades with fast money growth have high inflation?", note="Each point is one decade, and its label is its first year." + (f" The last decade has only the years until {until}." if until % 10 else ""))  # fmt: skip


class _Ready:
    """A table that is made already, in the place of a file."""

    note = notes = source = unit = kind = ""
    few = ()
    kept = False

    def __init__(self, file: File, table: pd.DataFrame):
        self.said, self.made = file.said, table
        self.columns = {i: i for i in table}

    def names(self) -> list[str]:
        return list(self.made.country.unique())

    def table(self) -> pd.DataFrame:
        return self.made


def _averages(typed: dict) -> tuple[pd.DataFrame, str]:
    """The average of all years with data in the period, for each country."""
    one = typed["year"]
    if one is not None and (isinstance(one, bool) or not isinstance(one, (int, np.integer))):
        raise ValueError(f"year is one year, such as year=2019, and not {one!r}. For an average, write start= and end=.")
    a, b = (one, one) if one is not None else (_year("start", typed["start"]) or 1990, _year("end", typed["end"], True) or 2025)
    if not 1990 <= a <= b <= 2025:
        raise ValueError(f"The data on money begin in 1990 and end in 2025, so {a} to {b} does not fit." if a != b else f"The data on money begin in 1990 and end in 2025, and not in {a}.")
    parts = []
    for file, column in ((MONEY_YEARS, "money_growth"), (INFLATION_ALL, "inflation")):
        t = file.table()
        g = t[t.time.between(a, b)].groupby("country")[column]
        parts.append(g.mean()[g.count() >= (b - a + 1) / 3])
    t = pd.concat(parts, axis=1).dropna().drop(index="Euro area", errors="ignore")
    return t.rename_axis("country").reset_index(), str(a) if a == b else f"averages of {a} to {b}"


def money_growth_and_inflation(countries=None, *, country=None, start=None, end=None, year=None, form=None, by=None, data=None) -> Points:
    """Money growth and inflation: one point for each country, with averages since 1990.

    country: alone, it gives one point for each year. Together with a group, it marks one country.
    form: "log" for ratio scales, or "level". Without it, many countries have ratio scales, and the years of one country have simple ones. "change" works for the years of one country.
    by: "decade" gives one point for each decade of one country since 1870
    data: your own table with the columns country, year, money_growth, and inflation, both in percent a year

    pm.facts.money_growth_and_inflation("Latin America and Caribbean", country="Bolivia", start=2000)
    pm.facts.money_growth_and_inflation(country="Bolivia")
    pm.facts.money_growth_and_inflation(by="decade")
    """
    typed = locals()
    if by is not None:
        if by_of(by) != "decade":
            raise ValueError(f'by is "decade" here, and not {by!r}.')
        made = _by_decade(typed)
        made.typed = typed
        return made
    more = {"model": 'quantity_theory(country="Bolivia")', "story": "Do countries with fast money growth have high inflation?"}
    if data is not None or country is not None and countries is None:
        years = more | {"story": "Do years with fast money growth have high inflation?"} if data is None else more
        made = Points("money_growth_and_inflation", typed | {"form": form or "level"}, MONEY_GROWTH, INFLATION_BESIDE, **years, note="" if data is not None else once(BROAD, MONEY_WORLD.note))
        if made.over_time and made.country == "Zimbabwe" and data is None:
            made.text = f"{made.text} The numbers of Zimbabwe begin in 2009 here, because the source has falling prices in years of hyperinflation before."
    else:
        average = "Each average takes all years with data, at least a third of them. A few countries had inflation of more than 100 percent a year in some years, and these years decide their averages." if year is None else ""
        broad = f"{BROAD} {MONEY_WORLD.note}"
        ratio = "On these ratio scales, 1 percent higher means from 10 to 10.1 percent, and not from 10 to 11 percent."
        ask = typed | {"form": form or "level"}
        try:
            made = Points("money_growth_and_inflation", ask, MONEY_AVERAGE, INFLATION_AVERAGE, cross=_averages, log="both" if form is None else None, note=once(ratio if form in (None, "log") else "", average, broad), **more)
        except ValueError as wrong:
            if form is not None or "logarithm" not in str(wrong):
                raise
            made = Points("money_growth_and_inflation", ask, MONEY_AVERAGE, INFLATION_AVERAGE, cross=_averages, note=once(average, broad), **more)
        if "Zimbabwe" in made.points.index and (year is None or 2001 <= year <= 2008) and (start is None or _year("start", start) <= 2008):
            made.text = f"{made.text} Be careful with Zimbabwe: for its years of hyperinflation, the source has numbers that nobody can believe, such as falling prices in 2007, so its point is much too low."
    made.typed = typed
    return made


def money_growth(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines:
    """Growth of the quantity of money, in percent a year: currency, M1, and M2 in the United States, and broad money in other countries.

    Currency is banknotes and coins. M1 adds the deposits that people can pay with at any time, and M2 also has savings deposits. Broad money is cash and most bank deposits.

    measure: "currency", "M1", "M2", or "broad money", or a list of the first three. Other countries than the United States have broad money.
    form: "level", or "change" for the change in percentage points over one year
    data: your own table with the columns country, year, and broad_money, as growth in percent a year

    pm.facts.money_growth(["Bolivia", "Peru", "Japan"], start=2000)
    pm.facts.money_growth(measure="M2", start=2015)
    pm.facts.money_growth("all", by="income", start=1995)
    """
    typed = locals()
    others = data is not None or any(i is not None and str(i).lower() not in ("united states", "usa", "['united states']") for i in (countries, country)) or by in ("region", "income")
    ask = typed | ({"measure": "broad money"} if measure is None and others else {})
    story = "When did money grow fast, and did prices follow?" if year is None else "Where did money grow fast, and did prices rise fast there too?"
    made = Money("money_growth", ask, MONEY, ["United States"], 1990, several=["currency", "M1", "M2"], topic="money growth", model='quantity_theory(country="Bolivia")', story=story)
    made.typed = typed
    return made


__all__ = ["inflation", "inflation_over_centuries", "countries_with_high_inflation", "price_level", "money_growth_and_inflation", "money_growth"]
