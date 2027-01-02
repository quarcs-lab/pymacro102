"""Income, growth, and productivity."""

from __future__ import annotations

import math
from dataclasses import replace
from functools import cached_property, lru_cache

import numpy as np
import pandas as pd

from pymacro102._facts import OWN, listed
from pymacro102._groups import groups
from pymacro102._live import NAME, Graph, pick, words
from pymacro102._look import ALONG, BLUE, GRAY, INK, axis
from pymacro102._study import said
from pymacro102._table import Table
from pymacro102._words import capital, clean, suggest, the
from pymacro102.facts._ask import What, by_of, choose, time_of, when, who, without, years_of
from pymacro102.facts._core import Facts, digits, once
from pymacro102.facts._files import File
from pymacro102.facts._lines import COLORS, Beside, Lines
from pymacro102.facts._own import own_table
from pymacro102.facts._predictions import Predictions
from pymacro102.facts._sources import BEA, BLS, MADDISON, PENN
from pymacro102.facts._told import CHOSEN, FROM, IRELAND, Cloud, Told, by_form, chosen_by_success, one_name, two_years
from pymacro102.models.truedata import numbers
from pymacro102.models.yearlines import paper, ratio_ticks

SIX = ["United States", "United Kingdom", "Japan", "Argentina", "South Africa", "China"]
FIRST_BAD = 2014
VENEZUELA = "Venezuela has no numbers from 2014 on, because hyperinflation broke its price data."
RISE = "Its numbers for 2003 to 2012 rise almost three times here, and in the prices of the country itself only by one half, so read them with care."
ABOUT = {"Venezuela": VENEZUELA, "Ireland": IRELAND}
LEVELS = {"Venezuela": f"{VENEZUELA} {RISE}", "Ireland": IRELAND}  # for levels at international prices
OLD = 1800  # numbers before this year are rough
PENN10 = "Penn World Table 10.0 (Feenstra, Inklaar, and Timmer 2015), CC BY 4.0"
OFFICIAL = f"{BEA}, and before 1929 {MADDISON}"


def _sane(t: pd.DataFrame) -> pd.DataFrame:
    """Hyperinflation broke the prices of Venezuela: its income falls by three quarters from 2012 to 2015, and to a hundredth until 2023."""
    return t[~(t.country.str.startswith("Venezuela") & (t.year >= FIRST_BAD))]


def _maddison(t: pd.DataFrame) -> pd.DataFrame:
    return t.assign(population=t.pop_thousands / 1000, output=t.gdppc * t.pop_thousands / 1e6)


# Income per person over the years ---------------------------------------------------------------------------

MADDISON_YEARS = File("ch03/maddison_world.csv", {"gdppc": "income", "population": "population", "output": "output"}, MADDISON, shape=_maddison)
SINCE_YEAR_1 = File(
    "ch03/fig3-1.csv", {"": "income"}, "Maddison Project Database 2023 (Bolt and van Zanden 2024), and for the first centuries Maddison (2010)", kept=False,
    wide={"gdppc_x500_usa": "United States", "gdppc_x500_jpn": "Japan", "gdppc_x500_gbr": "United Kingdom", "gdppc_x500_arg": "Argentina", "gdppc_x500_chn": "China", "gdppc_x500_gha": "Ghana"},
    shape=lambda t: t.set_index("year").mul(500 * 1.2902).reset_index(),
)  # fmt: skip
LONG_AGO = File("ch03/maddison_longrun.csv", {"income": "income"}, MADDISON, shape=lambda t: t.assign(income=t.gdppc_x500 * 500 * 1.2902))
TWO_SOURCES = "This graph has the official numbers of the United States. A graph with several countries has the ones of the Maddison database, which corrects for prices in another way. In 1900, income per person is $7,756 in the first source and $10,370 in the second one, so compare levels only inside one graph."
US_ALONE = File("ch03/fig3-2.csv", {"gdppc": "income"}, OFFICIAL, country="United States")
US_INCOME = File("ch01/fig1-7.csv", {"gdppc_actual": "income", "gdppc_potential": "potential"}, f"{OFFICIAL}. Potential income: U.S. Congressional Budget Office, and before 1949 a trend", country="United States")
PENN_OUTPUT = File("ch05/pwt_panel.csv", {"gdp_pc": "income"}, PENN, shape=_sane)
NATIONAL = File("ch06/gdp_pc_countries.csv", {"gdp_pc": "income"}, PENN, shape=_sane)
FOR_LEVELS = "Levels have international prices, which compare countries. Growth and indexes take real GDP at national prices, which follow one country over the years, so they can differ from the rise of these levels."
FOR_GROWTH = "Growth comes from real GDP at national prices, which follow one country over the years. Levels have international prices, which compare countries, so their rise can differ from this growth."
INCOME = {
    "income": What("income", "income per person", "US dollars of 2022, international prices", (MADDISON_YEARS, SINCE_YEAR_1, LONG_AGO), "amount", True, "Income is measured as GDP per person.", "income per person", alone={"United States": US_ALONE}),
    "potential": What("potential", "potential income per person", "US dollars of 2022, international prices", (US_INCOME,), "amount", True, "Potential income is an estimate of GDP per person when all resources are in normal use.", "potential income per person"),
    "Penn World Table": What("income", "income per person", "US dollars of 2021, international prices", (PENN_OUTPUT,), "amount", True, f"Income is measured as GDP per person. {FOR_LEVELS}", "income per person", about=LEVELS),
}  # fmt: skip
INCOME_GROWTH = What("income", "income per person", "US dollars of 2021, national prices", (NATIONAL,), "amount", True, f"Income is measured as GDP per person. {FOR_GROWTH}", "income per person", about=ABOUT)


def _two_percent(s: pd.Series) -> pd.Series:
    """The line with growth of 2 percent a year that lies closest to the numbers, measured in logarithms."""
    years = s.index.to_numpy(dtype=float)
    slope = math.log(1.02)
    return pd.Series(np.exp((np.log(s) - slope * years).mean() + slope * years), s.index)


def _long_ago(f: Lines) -> str:
    """What a reader of very old numbers has to know."""
    return f"Numbers before {OLD} are rough estimates, for a few years far apart." if not f.dated and f.start < OLD else ""


def _two_sources(f: Lines) -> str:
    """The levels of the United States alone, before 1950, are not the ones of a graph with several countries. Growth and an index hardly change."""
    old = min(a for a, _ in f.years) if f.years else f.start
    here = f.file in (US_ALONE, US_INCOME, US_TOTAL) and f.form in ("level", "log") and any(w.money for w in f.whats)
    return TWO_SOURCES if here and not f.dated and old < 1950 else ""


def income_per_person(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines:
    """Income per person over the years, back to 1870, and for some countries to the year 1.

    form: "level", "growth", "log", "index", or "relative". "log" is a ratio scale, and "relative" gives 100 to the United States.
    by: "region" and "income" show the median country of each group of countries, and "decade" one number for each ten years.
    measure: "income" comes from the Maddison Project Database. "Penn World Table" begins in 1950: its levels have international prices, and its growth and its index have national prices. "potential" exists for the United States.
    average: average=10 with form="growth" gives growth over the last ten years, as a rate for one year.
    data: a table with the columns country, year, and income, in dollars or in another money, for one person.

    pm.facts.income_per_person(["Bolivia", "Peru", "Chile"], start=1950)
    pm.facts.income_per_person("OECD", country="Japan", start=1950, form="relative")
    pm.facts.income_per_person("all", start=1960, form="log", by="region")
    pm.facts.income_per_person("United States", start=1960, form="growth", average=10)
    pm.facts.income_per_person(["Bolivia", "Nigeria"], measure="Penn World Table", form="growth", start=1990, by="decade")
    """
    typed = locals()
    if average not in (None, 1) and isinstance(start, int) and start < OLD and data is None:
        raise ValueError(f"An average needs {average} years in a row, and before {OLD} the data have only single years, far apart. Choose a later start, such as start=1870, or leave out average=.")
    return Told("income_per_person", typed, INCOME | {"Penn World Table": by_form(form, INCOME["Penn World Table"], INCOME_GROWTH)}, ["United States"] if "potential" in str(measure).lower() else SIX, model='growth(country="Bolivia")', story="Which countries came closer to each other, and when? With form=\"log\", a steeper line is faster growth.", story_one="When did income fall, and when did it grow fast? With form=\"log\", a straight line is constant growth.",
                beside=(Beside("growth of 2 percent a year", _two_percent, ("log",)),), extra=lambda f: once(_two_sources(f), _long_ago(f)), story_year="How many times larger is the income of the richest country than the one of the poorest?")  # fmt: skip


# Growth and income across countries --------------------------------------------------------------------------

LIVING = File("ch03/pwt_income.csv", {"gdp_pc": "income", "pop_millions": "population", "in_sample": "in_sample"}, PENN, shape=_sane)
SIDES = {"expenditure": (LIVING, "GDP per person counts what people can buy (the expenditure side)."), "output": (PENN_OUTPUT, "GDP per person counts what people produce (the output side).")}


TOGETHER = "A line shows how two variables go together. It is no proof of a cause: a third variable can be behind both."


@lru_cache
def _since_1960() -> list[str]:
    """The 111 countries of the book, with data since 1960."""
    t = LIVING.table()
    return sorted(t.country[t.in_sample].unique())


def _side(measure: object) -> str:
    word = "expenditure" if measure is None else str(measure).lower().removesuffix(" side")
    if word not in SIDES:
        raise ValueError(f"There is no measure {measure!r} here.{suggest(word, SIDES)} You can choose: 'expenditure', 'output'.")
    return word


def _whole_year(name: str, v: object, usual: int) -> int:
    return usual if v is None else int(v) if isinstance(v, (int, np.integer)) and not isinstance(v, bool) else time_of(name, v).year


def _period_of(start: object, end: object) -> None:
    """The usual checks, for a function that has no year=."""
    if start is not None and start == end:
        raise ValueError(f"start={start!r} and end={end!r} are the same year, and growth needs a period. Choose an earlier start.")
    when(start, end)


def growth_and_income(countries=None, *, country=None, start=None, end=None, form="level", measure=None, income="last year", data=None) -> Cloud:
    """Growth of income per person over a period, and income at the end or at the start of this period, one point for each country.

    form: "level", "log", or "relative". "log" puts income on a ratio scale, and "relative" shows it in percent of the United States.
    measure: "expenditure" counts what people can buy, and "output" what they produce.
    income: "last year" shows who is rich now, and "first year" shows whether poor countries grew faster.
    data: a table with the columns country, year, and income, in dollars, for one person.

    pm.facts.growth_and_income("Latin America and Caribbean", country="Bolivia", start=1990)
    pm.facts.growth_and_income("OECD", start=1960, income="first year")
    pm.facts.growth_and_income(start=2000, income="first year", form="log")
    """
    typed = locals()
    if " ".join(str(form).lower().split()) not in ("level", "levels", "log", "logs", "relative"):
        raise ValueError(f'There is no form {form!r} here. You can choose: level, log, relative. Growth is on the vertical axis already.')
    word = " ".join(str(income).lower().replace("_", " ").split()).removesuffix(" year")
    if word not in ("first", "last"):
        raise ValueError(f'income is "first year" or "last year", and not {income!r}.')
    side = _side(measure)
    file, meaning = SIDES[side]
    _period_of(start, end)
    own = own_table(data, country, [What("income", "income per person", "US dollars", (file,), "amount", True)]) if data is not None else None
    table = file.table() if own is None else own
    a, b = _whole_year("start", start, 1960 if own is None else int(table.time.min())), _whole_year("end", end, int(table.time.max()))
    at = a if word == "first" else b
    relative = " ".join(str(form).lower().split()) == "relative"

    def cross(_: dict) -> tuple[pd.DataFrame, str]:
        w = table.pivot(index="time", columns="country", values="income")
        if a >= b:
            raise ValueError(f"The data end in {b}, so start needs an earlier year than {a}.")
        for name, k in (("start", a), ("end", b)):
            if k not in w.index:
                raise ValueError(f"{name}={k} is outside the data. They have the years {int(w.index.min())} to {int(w.index.max())}.")
        x = 100 * w.loc[at] / w.loc[at].get("United States", float("nan")) if relative else w.loc[at]
        return pd.DataFrame({"income": x, "growth": 100 * ((w.loc[b] / w.loc[a]) ** (1 / (b - a)) - 1)}).dropna().reset_index(), f"{a} to {b}"

    about = {i: v for i, v in ABOUT.items() if own is None and b >= {"Venezuela": FIRST_BAD, "Ireland": FROM}[i]}
    x = What("income", f"income per person in {at}", "percent of the United States" if relative else "US dollars of 2021, international prices", (file,), "amount", not relative, about=about)
    y = What("growth", "growth of income per person", f"percent a year, {a} to {b}", (file,))
    note = f"{meaning} Growth has prices that compare countries, so it can differ from the growth in national accounts."
    if word == "last":
        note += " Part of the slope comes from the way of counting: fast growth is one reason why a country is rich at the end."
    elif chosen_by_success(countries):
        note += f" {CHOSEN}"
    no_cause = f"{TOGETHER} An error in the income of the first year also makes the line fall." if word == "first" else ""
    return Cloud("growth_and_income", typed, x, y, topic=f"Growth from {a} to {b} and income per person in {at}", usual=_since_1960(), cross=cross, takes_own=True, logs="x", forms=("relative",), note=note if own is None else "", no_cause=no_cause, model='convergence(country="Bolivia")',
                  story="Did poor countries grow faster than rich ones?" if word == "first" else "Which countries became rich by fast growth, and which ones fell behind?")  # fmt: skip


# Convergence ------------------------------------------------------------------------------------------------

BALANCED = File("appE/pwt100_convergence.csv", {"gdppc": "income"}, PENN10)
CONVERGING = What("income", "income per person", "US dollars", (BALANCED, LIVING), "amount", True)
BOOK_PERIODS = ((1960, 2019), (1960, 2000), (1980, 2019), (1990, 2019), (1995, 2019), (2000, 2019))
LEAST = 10  # countries for a regression
SHORTEST = 9  # years of the shortest window
TWO = 2.0  # percent a year: the speed of conditional convergence in Barro and Sala-i-Martin (1992)


def _speed(slope: object, years: object) -> np.ndarray:
    """The speed in percent a year that belongs to the slope of growth on the logarithm of income."""
    inside = 1 + np.asarray(slope, dtype=float) * np.asarray(years, dtype=float)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(inside > 0, -100 * np.log(np.where(inside > 0, inside, 1)) / years, np.nan)


def _convergence(w: pd.DataFrame, a: int, b: int) -> dict[str, float]:
    """The regression of average growth on the logarithm of the first income, with robust errors (HC1)."""
    from pymacro102._regression import critical

    logs = np.log(w)
    x, years = logs.loc[a].to_numpy(), b - a
    y = (logs.loc[b].to_numpy() - x) / years
    n = len(x)
    design = np.column_stack([np.ones(n), x])
    inverse = np.linalg.inv(design.T @ design)
    constant, slope = inverse @ design.T @ y
    miss = y - design @ [constant, slope]
    error = math.sqrt((inverse @ (design.T * miss**2) @ design @ inverse * n / (n - 2))[1, 1])
    wide = critical(n - 2) * error
    speed, low, high = (float(_speed(s, years)) for s in (slope, slope + wide, slope - wide))
    return {"first_year": a, "last_year": b, "speed": speed, "lower_end": low, "upper_end": high, "half_life": 100 * math.log(2) / speed if speed > 0 else float("nan"), "slope": float(slope), "standard_error": error, "countries": n}


class _Sample(Facts):
    """What the functions share that use one sample of countries in every year."""

    def _prepare(self, countries: object, data: object, start: object, end: object) -> tuple[pd.DataFrame, int, int]:
        _period_of(start, end) if self.function == "speed_of_convergence" else when(start, end)
        self.own = data is not None
        self.file = None if self.own else choose(CONVERGING, None, countries)
        t = own_table(data, None, [CONVERGING]) if self.own else self.file.table()
        w = t.pivot(index="time", columns="country", values="income").sort_index()
        a, b = _whole_year("start", start, max(1960, int(w.index.min())) if not self.own else int(w.index.min())), _whole_year("end", end, int(w.index.max()))
        if a >= b:
            raise ValueError(f"The data end in {b}, so start needs an earlier year than {a}.")
        for name, k in (("start", a), ("end", b)):
            if k not in w.index:
                raise ValueError(f"{name}={k} is outside the data. They have the years {int(w.index.min())} to {int(w.index.max())}.")
        self.people = who(None, countries, list(w.columns), t)
        inside = w.loc[a:b]
        names = [i for i in self.people.names if i in w and inside[i].notna().all()]
        self.missing = [i for i in self.people.asked if i not in names] if countries is not None else []
        return inside[names], a, b

    @property
    def source(self) -> str:
        return OWN if self.own else self.file.said

    def _group(self, n: int) -> str:
        return f"{n} {self.people.words or 'countries'}"

    def _sample_said(self) -> str:
        text = "The same countries are in every year, and every country counts the same, large or small."
        if self.file is BALANCED:
            text += " The sample leaves out oil producers, countries with fewer than 1 million people, and countries without data since 1960."
        return " ".join(i for i in (text, without(self.missing)) if i)

    def _chosen_said(self) -> str:
        return CHOSEN if not self.own and chosen_by_success(self.typed["countries"]) else ""

    def _sources(self) -> list[dict]:
        return [{"variable": "income per person", "what it is": "GDP per person", "unit": "US dollars, international prices", "years": f"{self.start} to {self.end}", "source": self.source}]


class Speed(_Sample):
    """The answer of `pm.facts.speed_of_convergence`."""

    graphs = {"periods": "_draw_periods", "first years": "_draw_first_years", "all periods": "_draw_all"}
    tables = {"periods": "_periods_table", "first years": "_first_years_table"}
    title = "The speed of convergence"

    def __init__(self, typed: dict):
        self.function, self.typed, self.model = "speed_of_convergence", typed, 'convergence(country="Bolivia")'
        start, end = typed["start"], typed["end"]
        self.wide, self.start, self.end = self._prepare(typed["countries"], typed["data"], start, end)
        if self.wide.shape[1] < LEAST:
            raise ValueError(f"The speed needs at least {LEAST} countries with data in every year from {self.start} to {self.end}, and here are {self.wide.shape[1]}. Choose a larger group or a later start.")
        if self.end - self.start < SHORTEST:
            raise ValueError(f"The speed needs a period of at least {SHORTEST} years, and {self.start} to {self.end} is shorter.")
        a, b = self.start, self.end
        if start is None and end is None and (a, b) == BOOK_PERIODS[0]:
            self.periods = list(BOOK_PERIODS)
        else:
            self.periods = [(k, b) for k in [a, *range(a // 10 * 10 + 10, b - SHORTEST + 1, 10)] if k in self.wide.index]  # an own table can have only some of the years
        t = pd.DataFrame([_convergence(self.wide, *p) for p in self.periods])
        self.data = t.set_index(pd.Index([f"{x} to {y}" for x, y in self.periods], name="period"))
        self.text = self._said()

    @cached_property
    def _by_first_year(self) -> pd.DataFrame:
        return pd.DataFrame([_convergence(self.wide, k, self.end) for k in self.wide.index if k <= self.end - SHORTEST]).set_index("first_year")

    @staticmethod
    def _verdict(r: pd.Series) -> str:
        return "clear convergence" if r.lower_end > 0 else "clear divergence" if r.upper_end < 0 else "no clear direction"

    def _one_said(self, name: str) -> str:
        r = self.data.loc[name]
        interval = f"{said(r.lower_end, 2)} to {said(r.upper_end, 2)}" if pd.notna(r.upper_end) else f"{said(r.lower_end, 2)} or more, with no upper end"
        text = f"{name}: {said(r.speed, 2)} percent a year (95 percent interval: {interval}), {self._verdict(r)}"
        return text + (f", and half of a gap would close in {said(r.half_life, 0)} years." if r.lower_end > 0 else ".")

    def _said(self) -> str:
        names = list(self.data.index)
        shown = list(dict.fromkeys([names[0], *[i for i in names if self._verdict(self.data.loc[i]) != "no clear direction"]]))
        self.front = " ".join(["Above zero, poor countries grew faster on average and came closer to rich ones.", *[self._one_said(i) for i in shown[:4]]])
        return " ".join(i for i in [f"{capital(self._group(self.wide.shape[1]))}.", self.front, self._sample_said(), self._chosen_said()] if i)

    def _note(self) -> str:
        return f"Percent a year. The speed comes from the regression of average growth on the logarithm of income in the first year, with robust standard errors (HC1). Data: {self.source}"

    HEADS = {"last_year": "last year", "speed": "speed", "lower_end": "lower end", "upper_end": "upper end", "half_life": "half-life in years", "slope": "slope", "countries": "countries"}

    def _made(self, t: pd.DataFrame) -> pd.DataFrame:
        t = t.drop(columns=["standard_error", "first_year"], errors="ignore").rename(columns=self.HEADS)
        return t.assign(**{i: t[i].map(digits) for i in ("speed", "lower end", "upper end", "slope")}, **{"half-life in years": [float("nan") if pd.isna(v) else float(round(v)) for v in t["half-life in years"]]})

    def _periods_table(self) -> Table:
        return Table(self.title + self._years_asked, self._made(self.data).drop(columns="last year"), self.text, note=self._note())

    def _first_years_table(self, every: int | None = None) -> Table:
        t = self._made(self._by_first_year)
        t.index.name = "first year"
        return Table(f"{self.title} until {self.end}, for each first year", t.drop(columns="last year"), every=every, note=self._note())

    def _beside(self, other: Facts) -> Table:
        a, b = self._names_of_two(other)
        t = pd.concat([f.data[["speed", "lower_end", "upper_end"]].map(digits).rename(columns=lambda c: f"{c.replace('_', ' ')} ({n})") for n, f in ((a, self), (b, other))], axis=1)  # noqa: B023
        return Table(f"{self.title}: {a}, and {b}", t, note=self._note())

    def _finish(self, d, title: str, first: str, still: str, height: int, legend: list[dict]) -> Graph:
        d.legend = legend
        d.layout["margin"] |= {"r": 24}
        d.source = f"{capital(self._group(self.wide.shape[1]))}. Data: {self.source}"
        return d.finish(title, d.story([], [], still, [], first), [], [], "", height=height)

    def _draw_periods(self) -> Graph:
        d, _ = paper("one", ["one"])
        t, names = self.data, list(self.data.index)
        colors = [BLUE if r.lower_end > 0 else ALONG if r.upper_end < 0 else "#b8b8b8" for r in t.itertuples()]
        low, high = min(-0.2, 1.1 * float(t.lower_end.min())), max(2.2, 1.1 * float(t.upper_end.max()), 1.3 * float(t.speed.max()))
        d.data.append({"type": "bar", "x": names, "y": numbers(t.speed), "marker": {"color": colors}, "error_y": {"type": "data", "symmetric": False, "array": numbers((t.upper_end - t.speed).fillna(0)), "arrayminus": numbers(t.speed - t.lower_end), "color": INK, "thickness": 1.6, "width": 5}, "hovertemplate": "<b>%{x}</b><br>%{y:.2f} percent a year<extra></extra>"})
        d.data.append({"type": "scatter", "mode": "lines", "x": [names[0], names[-1]], "y": [TWO, TWO], "line": {"color": GRAY, "width": 1.8, "dash": "dash"}, "hoverinfo": "skip"})
        for name in t.index[t.upper_end.isna()]:  # an interval without an upper end leaves the picture, with an arrow
            d.data.append({"type": "scatter", "mode": "lines+markers", "x": [name, name], "y": numbers([t.speed[name], 0.97 * high]), "line": {"color": INK, "width": 1.6}, "marker": {"symbol": "triangle-up", "color": INK, "size": [0, 10]}, "hovertemplate": "the interval has no upper end<extra></extra>"})
        d.layout["xaxis"] = axis("Period", type="category", zeroline=False)
        d.layout["yaxis"] = axis("Speed of convergence (percent a year)", range=[digits(low), digits(high)], zerolinewidth=1.6)
        legend = [{"mark": "bar", "text": text, "color": c, "show": True} for text, c in (("clear convergence", BLUE), ("clear divergence", ALONG), ("no clear direction", "#b8b8b8")) if c in colors]
        legend.append({"mark": "dash", "text": "2 percent a year", "color": GRAY, "traces": [1]})
        return self._finish(d, self.title + self._years_asked, self.front + " The dashed line is the usual result for countries that are alike in saving, schooling, and population growth.", "In which periods did poor countries grow faster?", 440, legend)

    def _draw_first_years(self) -> Graph:
        d, _ = paper("one", ["one"])
        t = self._by_first_year
        open_ = t.upper_end.isna()
        most = 1.5 * float(max(t.upper_end.max() if not open_.all() else 0, t.speed.max(), 0.5))
        t = t.assign(upper_end=t.upper_end.fillna(most))
        x = [int(k) for k in t.index]
        d.data.append({"type": "scatter", "mode": "lines", "x": [*x, *x[::-1]], "y": [*numbers(t.upper_end), *numbers(t.lower_end)[::-1]], "fill": "toself", "fillcolor": "rgba(29,95,180,0.13)", "line": {"width": 0}, "hoverinfo": "skip"})
        d.data.append({"type": "scatter", "mode": "lines+markers", "x": x, "y": numbers(t.speed), "line": {"color": BLUE, "width": 2.6}, "marker": {"size": 5, "color": BLUE}, "hovertemplate": f"<b>%{{x}} to {self.end}</b><br>%{{y:.2f}} percent a year<extra></extra>"})
        low, high = float(t.lower_end.min()), float(t.upper_end.max())
        room = 0.06 * (high - low)
        d.layout["xaxis"] = axis("First year of the period", range=[x[0] - 1, x[-1] + 1], zeroline=False)
        d.layout["yaxis"] = axis("Speed of convergence (percent a year)", range=[digits(min(low, 0) - room), digits(max(high, 0) + room)], zerolinewidth=1.6)
        clear = [int(k) for k, r in t.iterrows() if r.lower_end > 0]
        told = f"Each point is the period from this year to {self.end}. " + (f"The whole interval lies above zero for {len(clear)} of {len(t)} first years, the earliest in {clear[0]}." if clear else "The interval never lies above zero, so no period shows clear convergence.")
        if open_.any():
            told += " Where the area reaches the top of the picture, the interval has no upper end."
        legend = [{"mark": "line", "text": "speed of convergence, with its 95 percent interval", "color": BLUE, "show": True}]
        return self._finish(d, f"{self.title} until {self.end}", told, "When does the whole interval rise above zero?", 440, legend)

    @cached_property
    def _every_period(self) -> pd.DataFrame:
        logs = np.log(self.wide)
        years = [int(k) for k in logs.index]
        away = (logs.T - logs.mean(axis=1)).T.to_numpy()
        with_, own = away @ away.T, (away**2).sum(axis=1)
        rows = []
        for i, a in enumerate(years):
            for j in range(i + 1, len(years)):
                rows.append((a, years[j], float(_speed((with_[i, j] / own[i] - 1) / (years[j] - a), years[j] - a))))
        return pd.DataFrame(rows, columns=["first_year", "last_year", "speed"])

    def _draw_all(self) -> Graph:
        d, _ = paper("one", ["one"])
        t = self._every_period.dropna()

        def color(v: float) -> str:
            k = min(1.0, abs(v))
            deep = (29, 95, 180) if v > 0 else (190, 60, 40)
            return "#" + "".join(f"{round(245 + (c - 245) * k):02x}" for c in deep)

        n = self.end - self.start
        d.data.append({"type": "scatter", "mode": "markers", "x": [int(k) for k in t.last_year], "y": [int(k) for k in t.first_year], "customdata": numbers(t.speed, 3), "marker": {"symbol": "square", "size": clean(round(min(11.0, 420 / n), 1)), "color": [color(v) for v in t.speed]}, "hovertemplate": "<b>%{y} to %{x}</b><br>%{customdata} percent a year<extra></extra>"})
        d.layout["xaxis"] = axis("Last year of the period", range=[self.start, self.end + 1], zeroline=False)
        d.layout["yaxis"] = axis("First year of the period", range=[self.start - 1, self.end], zeroline=False)
        up = float((t.speed > 0).mean())
        told = f"Each square is one of {len(t):,} periods. In {said(100 * up, 0)} percent of them, poor countries grew faster on average. Colors are full from 1 percent a year on. Periods near the diagonal have few years, so their color can change by chance."
        legend = [{"mark": "square", "text": "convergence", "color": BLUE, "show": True}, {"mark": "square", "text": "divergence", "color": "#be3c28", "show": True}]
        return self._finish(d, f"{self.title} in every period", told, "Where does blue begin?", 560, legend)


def speed_of_convergence(countries=None, *, start=None, end=None, data=None) -> Speed:
    """The speed at which poor countries come closer to rich ones, in percent of the gap a year, for several periods.

    The graph "periods" compares periods, "first years" moves the first year, and "all periods" shows every first and last year.
    countries: a group, or a list with at least 10 countries.
    data: a table with the columns country, year, and income, in dollars, for one person.

    pm.facts.speed_of_convergence("OECD")
    pm.facts.speed_of_convergence(start=1980).table()
    pm.facts.speed_of_convergence().plot("first years")
    pm.facts.speed_of_convergence().plot("all periods")
    """
    return Speed(locals())


# The spread of incomes ---------------------------------------------------------------------------------------


def _chi(share: float, df: int) -> float:
    """The number that a chi-squared variable stays below with this chance."""

    def below(x: float) -> float:  # the regularized lower gamma function, by its series or its continued fraction
        a, z = df / 2, x / 2
        front = math.exp(a * math.log(z) - z - math.lgamma(a))
        if z < a + 1:
            term = total = 1 / a
            k = a
            while abs(term) > 1e-15 * abs(total):
                k += 1
                term *= z / k
                total += term
            return front * total
        tiny = 1e-300
        b = z + 1 - a
        c, d = 1 / tiny, 1 / b
        h = d
        for i in range(1, 10_000):
            an = -i * (i - a)
            b += 2
            d = 1 / ((an * d + b) or tiny)
            c = (b + an / c) or tiny
            h *= d * c
            if abs(d * c - 1) < 1e-15:
                break
        return 1 - front * h

    low, high = 1e-9, 10.0 * df + 100
    for _ in range(200):
        middle = (low + high) / 2
        low, high = (middle, high) if below(middle) < share else (low, middle)
    return (low + high) / 2


SPREADS = {"variance": "variance of the logarithm of income per person", "standard deviation": "standard deviation of the logarithm of income per person", "ratio": "income of the 90th percentile country, divided by the one of the 10th"}


class Dispersion(_Sample):
    """The answer of `pm.facts.income_dispersion`."""

    def __init__(self, typed: dict):
        self.function, self.typed, self.model = "income_dispersion", typed, 'convergence(country="Bolivia")'
        word = "variance" if typed["measure"] is None else " ".join(str(typed["measure"]).lower().replace("_", " ").split())
        if word not in SPREADS:
            raise ValueError(f"There is no measure {typed['measure']!r} here.{suggest(word, SPREADS)} You can choose: {', '.join(repr(i) for i in SPREADS)}.")
        self.measure = word
        self.by = by_of(typed["by"])
        if self.by == "decade":
            raise ValueError('by="decade" makes no sense here, because the spread changes slowly. Choose years with year=, such as year=[1980, 2000, 2019].')
        self.years = None if typed["year"] is None else [k for k, _ in years_of(typed["year"])]
        if self.years and any(a != b for a, b in years_of(typed["year"])):
            raise ValueError("The spread belongs to one year, so write a list of years, such as year=[1960, 2019], and not a period.")
        if self.years and (typed["start"] is not None or typed["end"] is not None):
            raise ValueError("Choose years with year=, or a period with start= and end=, and not both.")
        start, end = typed["start"], typed["end"]
        self.wide, self.start, self.end = self._prepare(typed["countries"], typed["data"], start, end)
        if self.years and (bad := [k for k in self.years if k not in self.wide.index]):
            raise ValueError(f"year={bad[0]} is outside the data. They have the years {self.start} to {self.end}.")
        if self.wide.shape[1] < LEAST:
            raise ValueError(f"The spread needs at least {LEAST} countries with data in every year from {self.start} to {self.end}, and here are {self.wide.shape[1]}. Choose a larger group or a later start.")
        self.groups = {capital(self._group(self.wide.shape[1])): list(self.wide)} if self.by is None else self._parts()
        self.values = {i: self._spread(self.wide[names]) for i, names in self.groups.items()}
        if self.by is None:
            self.data = next(iter(self.values.values())).loc[self.years or slice(None)]
        else:
            self.data = pd.DataFrame({i: v[self.measure.replace(" ", "_")] for i, v in self.values.items()}).loc[self.years or slice(None)]
        self.data = self.data.rename_axis("year")
        self.graphs, self.tables = ({"years": "_draw_bars"} if self.years else {"over time": "_draw_lines"}), {"years": "_years_table"}
        self.text = self._said()

    def _parts(self) -> dict[str, list[str]]:
        g = groups().set_index("country")["region" if self.by == "region" else "income"]
        order = ["high", "upper middle", "lower middle", "low"] if self.by == "income" else sorted(g.dropna().unique())
        found = {}
        for i in order:
            names = [k for k in self.wide if g.get(k) == i]
            if len(names) >= LEAST:
                found[f"{i.capitalize()} income" if self.by == "income" else i] = names
        if not found:
            raise ValueError(f"No group has {LEAST} countries with data in every year. Choose a later start.")
        return found

    @staticmethod
    def _spread(w: pd.DataFrame) -> pd.DataFrame:
        logs, n = np.log(w), w.shape[1]
        v = logs.var(axis=1)
        low, high = _chi(0.975, n - 1), _chi(0.025, n - 1)
        return pd.DataFrame({"variance": v, "lower_end": (n - 1) * v / low, "upper_end": (n - 1) * v / high, "standard_deviation": np.sqrt(v), "ratio": w.quantile(0.9, axis=1) / w.quantile(0.1, axis=1), "countries": n})

    @property
    def title(self) -> str:
        name = {"variance": "The spread of incomes between countries", "standard deviation": "The spread of incomes between countries", "ratio": "Rich and poor countries"}[self.measure]
        return name + {"region": " in each region", "income": " in each income group"}.get(self.by or "", "") + self._years_asked

    @property
    def _column(self) -> str:
        return self.measure.replace(" ", "_")

    def _said(self) -> str:
        parts = [f"The numbers are the {SPREADS[self.measure]}."]
        for i, v in self.values.items():
            s = v[self._column].loc[self.years or slice(None)]
            a, b = s.iloc[0], s.iloc[-1]
            if len(s) == 1:
                parts.append(f"{i}: {said(a, 2)} in {s.index[0]}.")
                continue
            top = int(s.idxmax())
            parts.append(f"{i}: from {said(a, 2)} in {s.index[0]} to {said(b, 2)} in {s.index[-1]}" + (f", with the highest number of {said(s.max(), 2)} in {top}." if top not in (s.index[0], s.index[-1]) else "."))
        self.front = " ".join(parts)
        parts += [i for i in (self._sample_said(), self._chosen_said()) if i]
        if self.by == "income":
            parts.append("The groups are the ones of today, so countries inside a group are alike at the end by construction.")
        parts.append("The inequality inside a country is not in this number.")
        return " ".join(parts)

    def _limits(self, v: pd.DataFrame) -> tuple[pd.Series, pd.Series] | None:
        if self.measure == "ratio":
            return None
        low, high = v.lower_end, v.upper_end
        return (np.sqrt(low), np.sqrt(high)) if self.measure == "standard deviation" else (low, high)

    def _note(self) -> str:
        return f"{capital(SPREADS[self.measure])}. {'' if self.measure == 'ratio' else 'The 95 percent interval assumes that log incomes have a normal distribution. '}Data: {self.source}"

    def _years_table(self, every: int | None = None) -> Table:
        t = self.data.map(digits)
        if self.by is None:
            t = t.assign(countries=[int(v) for v in t.countries]).rename(columns=lambda c: c.replace("_", " ")).rename(columns={"lower end": "lower end of the variance", "upper end": "upper end of the variance", "ratio": "90th to 10th percentile"})
        t.index = [int(k) for k in t.index]
        t.index.name = "year"
        return Table(self.title, t, self.text, every=every, note=self._note() if self.by else f"The 95 percent interval assumes that log incomes have a normal distribution. Data: {self.source}")

    def _beside(self, other: Facts) -> Table:
        a, b = self._names_of_two(other)
        made = {}
        for n, f in ((a, self), (b, other)):
            for i, v in f.values.items():
                s = v[f._column].loc[f.years or slice(None)]
                made[f"{i} ({n})"] = {"first year": int(s.index[0]), "first": digits(s.iloc[0]), "last year": int(s.index[-1]), "last": digits(s.iloc[-1]), "largest": digits(s.max())}
        t = pd.DataFrame(made).T.astype({"first year": int, "last year": int})
        return Table(f"{self.title}: {a}, and {b}", t, note=self._note())

    def _finish(self, d) -> Graph:
        d.layout["margin"] |= {"r": 24}
        d.source = f"{', '.join(f'{i}: {len(n)} countries' for i, n in self.groups.items()) if self.by else next(iter(self.groups))}. Data: {self.source}"
        return d.finish(self.title, d.story([], [], "Do the average incomes of countries come closer together?", [], self.front), [], [], "", height=440)

    def _draw_lines(self) -> Graph:
        d, _ = paper("one", ["one"])
        d.legend = []
        top = 0.0
        for n, (i, v) in enumerate(self.values.items()):
            x, s, limits = [int(k) for k in v.index], v[self._column], self._limits(v)
            if limits and self.by is None:
                d.data.append({"type": "scatter", "mode": "lines", "x": [*x, *x[::-1]], "y": [*numbers(limits[1]), *numbers(limits[0])[::-1]], "fill": "toself", "fillcolor": "rgba(29,95,180,0.13)", "line": {"width": 0}, "hoverinfo": "skip"})
                top = max(top, float(limits[1].max()))
            d.data.append({"type": "scatter", "mode": "lines", "x": x, "y": numbers(s), "line": {"color": COLORS[n], "width": 2.6}, "hovertemplate": f"<b>{i}</b>, %{{x}}<br>%{{y:.3~g}}<extra></extra>"})
            top = max(top, float(s.max()))
            text = i if self.by else self.measure + (", with its 95 percent interval" if limits else "")
            d.legend.append({"mark": "line", "text": text if self.measure != "ratio" or self.by else SPREADS["ratio"], "color": COLORS[n], "traces": [len(d.data) - 1]})
        d.layout["xaxis"] = axis("Year", range=[self.start - 1, self.end + 1], zeroline=False)
        d.layout["yaxis"] = axis(capital(self.measure) + (" of log income per person" if self.measure != "ratio" else " of incomes, 90th to 10th percentile"), range=[0, digits(1.06 * top)])
        return self._finish(d)

    def _draw_bars(self) -> Graph:
        d, _ = paper("one", ["one"])
        d.legend = []
        top, names = 0.0, [str(k) for k in self.years]
        for n, (i, v) in enumerate(self.values.items()):
            v = v.loc[self.years]
            s, limits = v[self._column], self._limits(v)
            bar = {"type": "bar", "x": names, "y": numbers(s), "marker": {"color": COLORS[n]}, "hovertemplate": f"<b>{i}</b>, %{{x}}<br>%{{y:.3~g}}<extra></extra>"}
            if limits:
                bar["error_y"] = {"type": "data", "symmetric": False, "array": numbers(limits[1] - s), "arrayminus": numbers(s - limits[0]), "color": INK, "thickness": 1.6, "width": 6}
            d.data.append(bar)
            top = max(top, float(limits[1].max()) if limits else float(s.max()))
            if self.by:
                d.legend.append({"mark": "bar", "text": i, "color": COLORS[n], "traces": [n]})
        d.layout["xaxis"] = axis("Year", type="category", zeroline=False)
        d.layout["yaxis"] = axis(capital(self.measure) + (" of log income per person" if self.measure != "ratio" else " of incomes, 90th to 10th percentile"), range=[0, digits(1.06 * top)])
        d.layout["barmode"] = "group"
        return self._finish(d)


def income_dispersion(countries=None, *, start=None, end=None, year=None, by=None, measure=None, data=None) -> Dispersion:
    """How unequal the average incomes of countries are, year by year.

    by: "region" and "income" measure the spread inside each group of countries. The groups of "income" are the ones of today.
    measure: "variance" and "standard deviation" are the ones of the logarithm of income, and "ratio" divides a rich country (90th percentile) by a poor one (10th percentile).
    data: a table with the columns country, year, and income, in dollars, for one person. It needs at least 10 countries.

    pm.facts.income_dispersion("OECD")
    pm.facts.income_dispersion(year=[1960, 2019])
    pm.facts.income_dispersion("all", start=1990, by="region", measure="ratio")
    """
    return Dispersion(locals())


# People at each level of income -------------------------------------------------------------------------------


class PeopleByIncome(Facts):
    """The answer of `pm.facts.population_by_income`: countries from the poorest to the richest, and their people added up."""

    graphs = {"people": "_draw"}
    tables = {"levels": "_levels_table", "countries": "_countries_table"}
    worlds = ("people",)
    LEVELS = (1000, 2000, 5000, 10_000, 20_000, 50_000)

    def __init__(self, typed: dict):
        self.function, self.typed, self.model = "population_by_income", typed, 'growth(country="Bolivia")'
        country, countries, own = typed["country"], typed["countries"], typed["data"]
        if country is None and own is None and one_name(countries):  # one name marks a country among all others, as country= does
            country, countries = countries if isinstance(countries, str) else countries[0], None
        self.own = own is not None
        income, people = What("income", "income per person", "US dollars of 2021, international prices", (LIVING,), "amount", True), What("population", "population", "millions of people", (LIVING,), "amount")
        t = own_table(own, country, [income, people]) if self.own else LIVING.table()
        year = typed["year"]
        if year is None:
            year = [int(t.time.min()), int(t.time.max())] if self.own else [1960, 2019]
        pairs = years_of(year)
        if any(a != b for a, b in pairs):
            raise ValueError("Each curve belongs to one year, so write a list of years, such as year=[1960, 2019], and not a period.")
        self.years = sorted({a for a, _ in pairs})
        if len(self.years) > 6:
            raise ValueError(f"One graph has room for six years, and here are {len(self.years)}.")
        if bad := [k for k in self.years if k not in set(t.time)]:
            raise ValueError(f"year={bad[0]} is outside the data. They have the years {int(t.time.min())} to {int(t.time.max())}.")
        self.people = who(country, countries if countries is not None or self.own else _since_1960(), [], t) if not self.own or countries is not None else who(country, list(dict.fromkeys(t.country)), [], t)
        self.people.words = "" if countries is None else self.people.words
        w = {c: t.pivot(index="country", columns="time", values=c)[self.years] for c in ("income", "population")}
        full = w["income"].notna().all(axis=1) & w["population"].notna().all(axis=1)
        names = [i for i in self.people.names if i in full.index and full[i]]
        self.missing = [i for i in self.people.asked if i not in names]
        if self.people.marked and self.people.marked not in names:
            raise ValueError(f"The data have no complete numbers of {the(self.people.marked)} for {listed([str(k) for k in self.years])}. Choose other years, or another country.")
        if len(names) < 2:
            raise ValueError("This picture needs at least two countries with income and population in all these years.")
        out = {}
        for k in self.years:
            a = pd.DataFrame({"income": w["income"].loc[names, k], "people": w["population"].loc[names, k]}).sort_values("income")
            out |= {f"income {k}": a.income, f"people {k}": a.people, f"share {k}": 100 * a.people.cumsum() / a.people.sum()}
        self.data = pd.DataFrame(out).sort_index().rename_axis("country")
        self.text = self._said()

    @property
    def title(self) -> str:
        return f"How many people live in poor and in rich countries, {listed([str(k) for k in self.years])}"

    @property
    def source(self) -> str:
        return OWN if self.own else LIVING.said

    def _count(self) -> str:
        n = len(self.data)
        return f"{n - 1} {self.people.words}, and {the(self.people.marked)}" if self.people.words and self.people.added else f"{n} {self.people.words or 'countries'}"

    def _curve(self, k: int) -> pd.DataFrame:
        return self.data[[f"income {k}", f"people {k}", f"share {k}"]].set_axis(["income", "people", "share"], axis=1).sort_values("income")

    def _below(self, k: int, level: float) -> float:
        c = self._curve(k)
        return 100 * c.people[c.income <= level].sum() / c.people.sum()

    def _country_said(self, i: str) -> str:
        parts = [f"In {k}, {the(i)} had ${self.data.loc[i, f'income {k}']:,.0f} per person, and {said(self.data.loc[i, f'share {k}'], 0)} percent of the people lived there or in poorer countries." for k in self.years]
        return " ".join(parts)

    def _said(self) -> str:
        parts = [f"{self._count()}."]
        for k in self.years:
            c = self._curve(k)
            parts.append(f"In {k}, half of the people lived in countries with ${c.income[c.share >= 50].iloc[0]:,.0f} per person or less.")
        level = 5000
        parts.append(f"The share of people in countries below ${level:,}: {listed([f'{said(self._below(k, level), 0)} percent in {k}' for k in self.years])}.")
        self.front = " ".join(parts[1:])
        if self.people.marked:
            parts.append(self._country_said(self.people.marked))
        parts.append("All people of a country count at its average income, so rich and poor people inside a country are not told apart.")
        parts += [i for i in (without(self.missing), VENEZUELA if "Venezuela" in self.missing else "") if i]
        return " ".join(parts)

    def _sources(self) -> list[dict]:
        years = ", ".join(str(k) for k in self.years)
        return [{"variable": n, "what it is": w, "unit": u, "years": years, "source": self.source} for n, w, u in (("income", "GDP per person, expenditure side", "US dollars of 2021, international prices"), ("people", "Population", "millions of people"))]

    def _levels_table(self) -> Table:
        t = pd.DataFrame({f"{k}": [digits(self._below(k, v)) for v in self.LEVELS] for k in self.years}, index=[f"${v:,} or less" for v in self.LEVELS])
        t.index.name = "income per person"
        return Table(self.title, t, self.text, note=f"Percent of the people of these countries. Data: {self.source}")

    def _countries_table(self) -> Table:
        k = self.years[-1]
        t = self._curve(k).map(digits).rename(columns={"income": "income per person", "people": "people (millions)", "share": "percent of all people up to here"})
        return Table(f"From the poorest country to the richest, {k}", t, note=f"US dollars of 2021, international prices. Data: {self.source}")

    def _beside(self, other: Facts) -> Table:
        a, b = self._names_of_two(other)
        t = pd.DataFrame({f"{k} ({n})": [digits(f._below(k, v)) for v in self.LEVELS] for n, f in ((a, self), (b, other)) for k in f.years}, index=[f"${v:,} or less" for v in self.LEVELS])
        t.index.name = "income per person"
        return Table(f"People by the income of their country: {a}, and {b}", t, note=f"Percent of the people of these countries. Data: {self.source}")

    def _draw(self, country: str | None = None) -> Graph:
        from pymacro102._facts import find, world

        names = [str(i) for i in self.data.index]
        me_name = (self.people.marked or ("Bolivia" if "Bolivia" in names else names[0])) if country is None else country if country in names else find(country, world(), names)
        d, places = paper(me_name, names)
        me = d.now("me")
        d.legend = []
        shades = ([ALONG, BLUE] if len(self.years) == 2 else [BLUE] if len(self.years) == 1 else [*COLORS])[: len(self.years)]
        lowest, highest = float(self.data.filter(like="income").min().min()), float(self.data.filter(like="income").max().max())
        for k, color in zip(self.years, shades, strict=True):
            c = self._curve(k)
            told = [f"<b>{i}, {k}</b><br>${r.income:,.0f} per person<br>{show_people(r.people)}<br>{said(r.share, 0)} percent of the people live here or in a poorer country" for i, r in c.iterrows()]
            d.data.append({"type": "scatter", "mode": "lines+markers", "x": numbers(np.log2(c.income), 5), "y": numbers(c["share"]), "text": told, "line": {"color": color, "width": 2, "shape": "hv"}, "marker": {"size": 5, "color": color}, "hovertemplate": "%{text}<extra></extra>"})
            d.legend.append({"mark": "line", "text": str(k), "color": color, "traces": [len(d.data) - 1]})
        for k, color in zip(self.years, shades, strict=True):
            xs, ys = numbers(np.log2(self.data[f"income {k}"]), 5), numbers(self.data[f"share {k}"])
            d.data.append({"type": "scatter", "mode": "markers", "x": [pick(me, d.table(f"x{k}", xs))], "y": [pick(me, d.table(f"y{k}", ys))], "marker": {"size": 13, "color": color, "line": {"color": INK, "width": 2}}, "hovertemplate": words("<b>", NAME, f"</b>, {k}<extra></extra>")})
        d.legend.append({"mark": "ring", "text": words(NAME), "color": INK, "traces": [len(d.data) - 1]})
        a, b = math.log2(lowest) - 0.3, math.log2(highest) + 0.3
        ticks, texts = ratio_ticks(2**a, 2**b, True)
        d.layout["xaxis"] = axis("Average income in the country (US dollars, ratio scale)", range=[clean(round(a, 4)), clean(round(b, 4))], tickvals=ticks, ticktext=texts, zeroline=False)
        d.layout["yaxis"] = axis("People up to this income (percent)", range=[0, 103])
        d.layout["margin"] |= {"r": 24}
        d.source = f"{self._count()}. Data: {self.source}"
        front = self.front
        first = words(front, " ", pick(me, d.table("said", [self._country_said(i) for i in names])))
        return d.finish(self.title, d.story([], [], "Large steps are countries with many people, such as China and India.", [], first), [], [], "", places=places, height=460)


def show_people(millions: float) -> str:
    return f"{millions / 1000:.2f} billion people" if millions >= 1000 else f"{millions:,.0f} million people" if millions >= 10 else f"{millions:.1f} million people"


def population_by_income(countries=None, *, country=None, year=None, data=None) -> PeopleByIncome:
    """How many people live in countries up to each level of income per person, in chosen years.

    countries: a group or a list. One name, such as "Bolivia", marks this country among all others.
    year: one year, or a list of up to six years.
    data: a table with the columns country, year, income (dollars for one person), and population (millions of people).

    pm.facts.population_by_income("Bolivia")
    pm.facts.population_by_income(year=[1960, 1990, 2023])
    pm.facts.population_by_income("Sub-Saharan Africa", year=[1990, 2023])
    """
    return PeopleByIncome(locals())


# Output, people, and workers --------------------------------------------------------------------------------

US_TOTAL = File("ch03/fig3-9.csv", {"gdppc": "income", "population": "population", "gdp_billions": "output"}, OFFICIAL, country="United States", shape=lambda t: t.assign(population=t.population_thousands / 1000))
WITH_PEOPLE = replace(MADDISON_YEARS, note="The number of people is the one of the Maddison database. For about 30 countries, such as Peru, Angola, and Oman, it differs by more than 8 percent from other sources.")
TOTAL = {
    "output": What("output", "real GDP", "billions of US dollars of 2022, international prices", (US_TOTAL, WITH_PEOPLE), "amount", True, label="GDP", after=" billion"),
    "income": What("income", "GDP per person", "US dollars of 2022, international prices", (US_TOTAL, WITH_PEOPLE), "amount", True, label="GDP per person"),
    "population": What("population", "population", "millions of people", (US_TOTAL, WITH_PEOPLE), "amount", label="population", after=" million"),
}  # fmt: skip


def output_and_population(countries=None, *, country=None, start=None, end=None, year=None, form="index", by=None, measure=None, average=None, data=None) -> Lines:
    """GDP, population, and GDP per person of one country together: the growth of GDP is the sum of the other two.

    form: "index" or "growth" for all three, and also "level", "log", or "relative" for one measure. "index" gives 100 to the first year. GDP grows much more than the other two, so a later start= shows them better.
    by: "decade", and with one measure also "region" or "income" for groups of countries.
    measure: "output" (GDP), "income" (GDP per person), or "population". With one measure, every form and many countries work.
    average: average=10 with form="growth" gives growth over the last ten years, as a rate for one year.
    data: a table with the columns country, year, output (billions of dollars), income (dollars for one person), and population (millions of people).

    pm.facts.output_and_population("Bolivia", start=1950)
    pm.facts.output_and_population("Japan", form="growth", by="decade")
    pm.facts.output_and_population(["Bolivia", "Peru"], measure="population", form="level", start=1950)
    """
    typed = locals()
    word = " ".join(str(form).lower().split())
    if measure is None and word in ("level", "levels", "log", "logs", "relative"):
        raise ValueError(f'GDP, population, and GDP per person have different units, so form={form!r} needs one of them: measure="output", measure="income", or measure="population". For all three together, try form="index" or form="growth".')
    return Told("output_and_population", typed, TOTAL, ["United States"], several=["output", "income", "population"], topic="GDP, population, and GDP per person", model='growth(country="Bolivia")', extra=_two_sources, story="How much of the growth of GDP is only more people?", story_year="Is a large economy also a rich one?")


WORKERS = What(
    "output_per_worker", "output per worker", "US dollars of 2021, international prices",
    (File("appD/pwt_accounting.csv", {"output_per_worker": "output_per_worker"}, PENN, shape=lambda t: _sane(t).assign(output_per_worker=lambda d: d.rgdpo / d.emp)),),
    "amount", True, FOR_LEVELS, about=LEVELS,
)  # fmt: skip
WORKERS_GROWTH = What(
    "output_per_worker", "output per worker", "US dollars of 2021, national prices",
    (File("appD/pwt_accounting.csv", {"output_per_worker": "output_per_worker"}, PENN, shape=lambda t: _sane(t).assign(output_per_worker=lambda d: d.rgdpna / d.emp)),),
    "amount", True, FOR_GROWTH, about=ABOUT,
)  # fmt: skip


def output_per_worker(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """Output per worker over the years since 1970: GDP divided by the number of people who work.

    form: "level", "growth", "log", "index", or "relative". Levels and "relative" have international prices, which compare countries. "growth" and "index" have national prices, which follow one country over the years.
    by: "region" and "income" show the median country of each group of countries, and "decade" one number for each ten years.
    average: average=10 with form="growth" gives growth over the last ten years, as a rate for one year.
    data: a table with the columns country, year, and output_per_worker, in dollars.

    pm.facts.output_per_worker(["Bolivia", "Peru", "Chile"], form="relative")
    pm.facts.output_per_worker("OECD", country="Japan", start=1990)
    pm.facts.output_per_worker("all", start=1990, by="income", form="log")
    pm.facts.output_per_worker(["Bolivia", "Nigeria", "China"], form="growth", start=1990, by="decade")
    """
    return Told("output_per_worker", locals(), by_form(form, WORKERS, WORKERS_GROWTH), ["United States", "Mexico", "China", "India", "South Korea", "Nigeria"], model='development_accounting(country="Bolivia")', story="Which countries came closer to the output of a worker in the United States?", story_one="When did the output of a worker grow fast, and when did it fall?", story_year="How far are these countries from the output of a worker in the United States?")


# The production model, and other models, against the data ----------------------------------------------------

SHARE_OF_US = "percent of the United States"
SURE = 1980  # the capital stock of earlier years depends on the guess of its first year


def _percent_of_us(t: pd.DataFrame) -> pd.DataFrame:
    return t.assign(**{i: 100 * t[i] for i in ("y_rel", "predicted", "tfp", "k_rel")})


def _from_1980(typed: dict) -> tuple[dict, str]:
    """The years of one country begin in 1980, as in the book, when the student chooses no start. An earlier start gets a warning."""
    alone = typed["data"] is None and (one_name(typed["countries"]) and typed["country"] is None or typed["country"] is not None and typed["countries"] is None)
    if not alone:
        return typed, ""
    first = SURE if typed.get("start") is None else typed["start"]
    return typed | {"start": first}, f"The library adds up investment to find the capital stock, so the numbers before {SURE} depend on a guess of its first year." if isinstance(first, int) and first < SURE else ""


PRODUCTION = File("ch04/pwt_production.csv", {"y_rel": "income", "predicted": "predicted", "tfp": "productivity", "k_rel": "capital"}, f"{PENN}, with the capital stock of the book", shape=lambda t: _percent_of_us(_sane(t).assign(predicted=lambda d: d.k_rel ** (1 / 3))))
MRW = File("appF/mrw1992.csv", {"gdp_85": "gdp", "inv_gdp": "investment", "pop_growth": "people", "school": "school", "non_oil": "sample"}, "Mankiw, Romer, and Weil (1992), data of their appendix", kept=False)
MODELS = ("production", "Solow", "augmented Solow")


def _regression_model(schooling: bool) -> pd.DataFrame:
    """Income in 1985 that the regression of Mankiw, Romer, and Weil gives to each of their 98 countries without oil."""
    t = MRW.table()
    t = t[t["sample"] == 1]
    x = [np.ones(len(t)), np.log(t.investment), np.log(t.people + 5)] + ([np.log(t.school)] if schooling else [])  # 5 percent: growth of technology and depreciation
    y = np.log(t.gdp.to_numpy(dtype=float))
    design = np.column_stack(x)
    beta = np.linalg.lstsq(design, y, rcond=None)[0]
    return pd.DataFrame({"country": t.country.to_numpy(), "income": np.exp(y), "predicted": np.exp(design @ beta)})


def predicted_and_actual_income(countries=None, *, country=None, year=None, form="log", model="production", data=None) -> Cloud:
    """The income that a model predicts for each country, and its true income.

    countries: a group or a list. One name, such as "Bolivia", marks this country among all others, as country="Bolivia" does.
    form: "log" is a ratio scale, and "level" is not.
    model: "production" uses the capital per person of a country, "Solow" its investment rate and population growth, and "augmented Solow" also its schooling. The last two are for 1985.
    data: a table with the columns country, year, income, and predicted, both in one unit. It works with model="production".

    pm.facts.predicted_and_actual_income("Bolivia")
    pm.facts.predicted_and_actual_income("Latin America and Caribbean", country="Bolivia")
    pm.facts.predicted_and_actual_income(year=1980)
    pm.facts.predicted_and_actual_income(model="augmented Solow")
    """
    typed = locals()
    word = " ".join(str(model).lower().replace("_", " ").replace("-", " ").split()).removesuffix(" model")
    names = {i.lower(): i for i in MODELS}
    if word not in names:
        raise ValueError(f"There is no model {model!r} here.{suggest(word, MODELS)} You can choose: {', '.join(repr(i) for i in MODELS)}.")
    _only_scales(form)
    story = "Points above the dashed line are countries that are poorer than the model predicts."
    if word == "production":
        about = {i: v for i, v in ABOUT.items() if (year if isinstance(year, int) else 2023) >= {"Venezuela": FIRST_BAD, "Ireland": FROM}[i]}
        x, y = (What(c, n, SHARE_OF_US, (PRODUCTION,), "ratio", about=about) for c, n in (("income", "actual income per person"), ("predicted", "predicted income per person")))
        note = "The prediction is the cube root of capital per person, with the same productivity in every country."
        call = typed
        if country is None and one_name(countries) and data is None:
            country, countries = countries if isinstance(countries, str) else countries[0], None
        if country is not None and countries is None and data is None:  # one prediction for each country, so it is a marked point
            call = typed | {"country": country, "countries": _since_1960()}
        made = Predictions("predicted_and_actual_income", call, x, y, usual=_since_1960(), year=2023, equal="the prediction is exact", model='production(country="Bolivia")', topic="Predicted and actual income per person", story=story, note=note if data is None else "")
        made.typed = typed
        return made
    if data is not None:
        raise ValueError('data= works with model="production". The other two models need a regression with its own data.')
    if year not in (None, 1985):
        raise ValueError(f"The data of this model are for 1985, and not for {year}.")
    schooling = word != "solow"
    x, y = (What(c, n, "US dollars of 1985, for each person of 15 to 64 years", (MRW,), "amount", True) for c, n in (("income", "actual income"), ("predicted", "predicted income")))
    note = f"The prediction is a regression on {'the investment rate, population growth, and schooling' if schooling else 'the investment rate and population growth'} of 98 countries that do not live from oil, so it is right on average by construction."
    t = _regression_model(schooling)
    return Predictions("predicted_and_actual_income", typed, x, y, usual=sorted(t.country), takes_own=True, cross=lambda _: (t, "1985"), equal="the prediction is exact", model=f'{"augmented_solow" if schooling else "solow"}(country="Bolivia")', topic="Predicted and actual income", story=story, note=note, regression=True)


def _only_scales(form: object) -> None:
    if " ".join(str(form).lower().split()) not in ("level", "levels", "log", "logs"):
        raise ValueError(f"There is no form {form!r} here. Here you can choose: level, log. log is a ratio scale.")


def productivity_and_income(countries=None, *, country=None, start=None, end=None, year=None, form="log", data=None) -> Cloud:
    """Total factor productivity and income per person, both in percent of the United States.

    Productivity is output that more capital does not explain. One country alone has one point for each year since 1980.
    form: "log", "level", or "change". "log" is a ratio scale, and "change" compares each year with the one before.
    data: a table with the columns country, year, income, and productivity, both in percent of one country.

    pm.facts.productivity_and_income("Latin America and Caribbean", country="Bolivia")
    pm.facts.productivity_and_income(year=1980)
    pm.facts.productivity_and_income("China")
    """
    typed = locals()
    call, early = _from_1980(typed)
    about = {i: v for i, v in ABOUT.items() if (year if isinstance(year, int) else end if isinstance(end, int) else 2023) >= {"Venezuela": FIRST_BAD, "Ireland": FROM}[i]}
    x, y = (What(c, n, SHARE_OF_US, (PRODUCTION,), "ratio", about=about) for c, n in (("income", "income per person"), ("productivity", "total factor productivity")))
    note = "Productivity is the part of income that capital per person does not explain, with a capital share of one third. It is income divided by the cube root of capital, so both variables have income in common."
    made = Cloud("productivity_and_income", call, x, y, usual=_since_1960(), year=2023, topic="Productivity and income per person", model='production(country="Bolivia")', story="Which countries are richer or poorer than their productivity suggests?", note=f"{note} {early}".strip() if data is None else "")
    made.typed = typed
    return made


# Productivity over the years --------------------------------------------------------------------------------


def _since_2000(t: pd.DataFrame) -> pd.DataFrame:
    base = t[t.year == 2000].set_index("country").rtfpna
    return t.assign(tfp=100 * t.rtfpna / t.country.map(base)).dropna(subset=["tfp"])


US_PRODUCTIVITY = File("ch14/fig14-11.csv", {"tfp_private_business": "private_business", "tfp_manufacturing": "manufacturing"}, BLS, country="United States")
PENN_PRODUCTIVITY = File("ch20/tfp_pwt.csv", {"tfp": "productivity"}, PENN, shape=_since_2000)
FERNALD = File("ch15/fig15-1.csv", {"tfp_growth": "adjusted"}, "John Fernald, Federal Reserve Bank of San Francisco", kept=False, country="United States")
PRODUCTIVITY = {
    "private business": What("private_business", "total factor productivity of private business", "2009 = 100", (US_PRODUCTIVITY,), "index", label="private business"),
    "manufacturing": What("manufacturing", "total factor productivity of manufacturing", "2009 = 100", (US_PRODUCTIVITY,), "index", label="manufacturing"),
    "whole economy": What("productivity", "total factor productivity", "2000 = 100", (PENN_PRODUCTIVITY,), "index", note="The index has national prices and 100 in 2000 in every country, so it compares growth, and not levels.", about={"Ireland": IRELAND}),
    "adjusted growth": What("adjusted", "growth of productivity, adjusted for the use of machines and workers", "percent a year", (FERNALD,), note="Firms use machines and workers less in a recession. This measure takes that change out."),
}  # fmt: skip


def productivity(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines:
    """Total factor productivity over the years: output that more capital and more work do not explain.

    form: "level", "growth", "log", or "index". The numbers are an index with its own base in each country, so compare two years, and not the levels of one year. "adjusted growth" has only "level" and "change".
    by: "region" and "income" show the median country of each group of countries, and "decade" one number for each ten years.
    measure: "private business", "manufacturing", and "adjusted growth" exist for the United States. "adjusted growth" takes out that firms use machines and workers less in a recession. "whole economy" exists for 120 countries, and it is the usual one for other countries.
    average: average=10 with form="growth" gives growth over the last ten years, as a rate for one year.
    data: a table with the columns country, year, and private_business, an index. With measure="whole economy", the column is productivity.

    pm.facts.productivity(["Bolivia", "Peru", "Chile"], start=1990)
    pm.facts.productivity("OECD", country="Italy", start=1990)
    pm.facts.productivity(measure="manufacturing", form="growth")
    pm.facts.productivity(measure="adjusted growth")
    """
    typed = locals()
    home = countries is None and country is None and data is None
    if not home and measure is None and data is None:
        names = who(country, countries, [], PENN_PRODUCTIVITY.table()).names
        home = names == ["United States"]
    whats = PRODUCTIVITY if home or measure is not None else {"whole economy": PRODUCTIVITY["whole economy"], **PRODUCTIVITY}
    two_years(typed, 2000, many=not home and not (one_name(countries) or countries is None), first=2000)
    return Told("productivity", typed, whats, ["United States"], several=["private business", "manufacturing"] if home else None, topic="total factor productivity", model='growth_accounting(country="Bolivia")', story="When did productivity grow fast, and when did it slow down?", story_year="In which countries did productivity grow, and in which ones did it fall?")


__all__ = ["income_per_person", "growth_and_income", "speed_of_convergence", "income_dispersion", "population_by_income", "output_and_population", "output_per_worker", "predicted_and_actual_income", "productivity_and_income", "productivity"]
