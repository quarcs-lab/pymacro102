"""True data beside the models of the short run: interest rates, inflation, short-run output, net exports, and productivity.

The real interest rate is always the one after the fact (ex post): the short-term interest rate of a year minus the inflation of the
same year. Nobody knew this inflation at the start of the year, so it is not the rate that people expected.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
import pandas as pd

from pymacro102._data import VARIABLES, source_of
from pymacro102._data import data as dataset
from pymacro102._draw import Drawing
from pymacro102._facts import OWN, Fact, Real, find, listed, world
from pymacro102._live import THE_NAME, Graph, calc, if_positive, level, pick, words
from pymacro102._look import ALONG, BLUE, GRAY, INK, QUIET, SHIFT, axis
from pymacro102._say import tenth
from pymacro102._words import clean, show, the
from pymacro102.models.realdata import cloud
from pymacro102.models.truedata import ZERO, fitted, growth_columns, numbers, real_gdp, short_run_output, trend

US = "United States"
EARLY = 1960  # before this year, consumer prices of the United States are not in the panel, but the table of the book has the GDP deflator
LONGEST = 30  # more years than this make a loop that nobody can read
OFFICIAL = "Short-run output is an official estimate."
TREND = "Short-run output is real GDP compared with its own trend, an estimate of this library, which is least reliable in the last years."
YOURS = "Short-run output comes from your table."
ROUGH = "Short-run output before 1949 is only a rough estimate of the book, because nobody published potential GDP then. Inflation before 1960 is the one of the GDP deflator."
EX_POST = "The real interest rate is the short-term rate minus the inflation of the same year."


@dataclass
class Record:
    """What the data say about the short run of one country. The columns are i, π, R, gap, and nx, in percent, with the year as the index."""

    t: pd.DataFrame
    note: str  # where short-run output comes from, as a sentence
    source: str  # and the source of its numbers
    early: bool = False  # True when some years come from the older table of the United States

    def between(self, columns: list[str], first: int, last: int) -> pd.DataFrame:
        return self.t.loc[(self.t.index >= first) & (self.t.index <= last), columns].dropna()


def gap_of(table: pd.DataFrame, country: str, real: Real | None = None) -> tuple[pd.Series, str, str]:
    """Short-run output, the sentence about it, and its source."""
    if real is not None and real.own and country in real.mine:
        if real.has("output_gap"):
            return real.all.set_index("year").output_gap.dropna(), YOURS, OWN
        if not (real.has("growth") or real.has("real_gdp")):
            return pd.Series(dtype=float), "", ""
    gap, official = short_run_output(table, country)
    if official:
        return gap, OFFICIAL, source_of("output_gap", country, table)
    if real is not None and real.own and country in real.mine:
        return gap, TREND, OWN
    return gap, TREND, "; ".join(source_of(c, country, table) for c in growth_columns(table, country, 0))


def record(real: Real) -> Record:
    """All years of the country, also the ones before `start`."""
    one = real.all.set_index("year")
    gap, note, source = gap_of(real.table, real.country, real)
    empty = pd.Series(dtype=float)
    t = pd.DataFrame({"i": one.get("short_rate", empty), "π": one.get("inflation", empty), "nx": one.get("net_exports", empty), "gap": gap})
    early = False
    if real.country == US and not (real.own and real.country in real.mine):
        book = dataset("united states").set_index("year")
        old = book[book.index < EARLY]
        t = t.reindex(range(int(old.index[0]), int(t.index.max()) + 1))
        t["π"] = t["π"].fillna(old.deflator_inflation)
        t["gap"] = t["gap"].fillna(old.short_run_output)
        early = True
    t["R"] = t.i - t["π"]
    return Record(t.sort_index(), note, source, early)


def year_one(model) -> str:
    """Inflation and short-run output of the real country in year 1 of the model, as a sentence."""
    if model.true is None or getattr(model.true.real, "first", None) is None:
        return ""
    year, where = model.true.real.first, the(model.true.country)
    t = record(model.true.real).t
    inflation, gap = (t[i].get(year, np.nan) for i in ("π", "gap"))
    output = "" if pd.isna(gap) else "output was at potential" if abs(gap) < 0.05 else f"output was {one(abs(gap))} percent {'above' if gap > 0 else 'below'} potential"
    prices = "" if pd.isna(inflation) else f"inflation of {where} was {one(inflation)} percent"
    told = ", and ".join(i for i in (prices, output) if i)
    return f" Year 1 is {year}. In the data for this year, {told}." if told else f" Year 1 is {year}."


def first_of_years(real: Real, column: str, usual: int) -> int:
    """The first year of the model: the one of the student, the second one of the table of the student, or the usual one."""
    if real.start is not None:
        return int(real.start)
    if real.own and real.country in real.mine and real.has(column):
        return int(real.all.dropna(subset=[column]).year.min()) + 1
    return usual


def years_of(r: Record, real: Real, columns: dict[str, str], first: int, last: int, most: int | None = None) -> pd.DataFrame:
    """The years of a graph beside a path. They have to be complete, because the model has one point for each year."""
    last = min(last, int(r.t.dropna(subset=list(columns)).index.max())) if len(r.t.dropna(subset=list(columns))) else last
    t = r.between(list(columns), first, last)
    if len(t) < 3 or len(t) != last - first + 1:
        have = r.t.dropna(subset=list(columns)).index
        told = f" They have both for {len(have)} years between {have[0]} and {have[-1]}." if len(have) > 1 else ""
        raise ValueError(f"This graph needs {listed(list(columns.values()))} of {the(real.country)} for every year from {first} to {max(last, first + 2)}, and the data do not have all of them.{told} Choose other years with start= and end=.")
    if most and len(t) > most:
        raise ValueError(f"These are {len(t)} years, and the graph is easy to read with up to {most}. Choose fewer years with start= and end=.")
    return t


def inflation_before(real: Real, r: Record, start: int) -> Fact:
    """The inflation of the year before the first year of the model."""
    value = r.t["π"].get(start - 1)
    if value is None or pd.isna(value):
        have = r.t["π"].dropna().index
        told = f"They have it from {have[0]} to {have[-1]}, so start can be from {have[0] + 1} to {have[-1] + 1}." if len(have) else ""
        raise ValueError(f"The model starts from the inflation of the year before start, and the data have no inflation of {the(real.country)} in {start - 1}. {told}".strip())
    if r.early and start - 1 < EARLY:
        return Fact(value, f"the inflation of {start - 1}, measured with the GDP deflator", (start - 1, start - 1), 1, ("deflator_inflation",), "U.S. Bureau of Economic Analysis, via FRED")
    return real.fact(value, f"the inflation of {start - 1}, the year before the model starts", [start - 1], "inflation")


def notes_of(r: Record, first: int) -> str:
    return ROUGH if r.early and first < EARLY else r.note


def sign(value: float, more: str, less: str) -> str:
    return more if value > 0 else less


def one(value: float) -> str:
    """One decimal, with a real minus sign."""
    return show(clean(round(float(value), 1))).replace("-", "\u2212")


def two(value: float) -> str:
    """Two decimals, for a correlation."""
    return show(clean(round(float(value), 2))).replace("-", "\u2212")


def key(d: Drawing, entries: list[tuple[str, str, str]], *old: int) -> None:
    """The key of a graph: a mark, a name, and a color for each line. The dashed lines of the model before a change follow, when there are any."""
    d.legend = [{"mark": mark, "text": text, "color": color, "show": True} for mark, text, color in entries]
    if old:
        d.legend.append({"mark": "dash", "text": words("dashed: ", d.past), "color": QUIET, "traces": list(old)})


# The IS curve ----------------------------------------------------------------------------------------------


def is_curve_beside_data(model, country: str) -> Graph:
    """One point for each year: short-run output and the real interest rate. The line is the IS curve with the numbers of the model."""
    table = world()
    rated = table[table.short_rate.notna() & table.inflation.notna()].groupby("country").size()
    of, official = {}, []
    for name in sorted(rated[rated >= 12].index):
        gap, note, _ = gap_of(table, name)
        rows = table[table.country == name].set_index("year")
        t = pd.DataFrame({"x": gap, "y": rows.short_rate - rows.inflation}).dropna()
        if len(t) >= 12:
            of[name] = t
            official += [name] if note == OFFICIAL else []
    names = list(of)
    me = find(country, table, names, " (a short-term interest rate, inflation, and short-run output)")
    letters = [i for i in ("a", "b", "r_bar", "x") if i in model._numbers]
    d, places = cloud(me, names, {i: float(model._numbers[i]) for i in letters}, None)
    d.model.shown = {i: model.shown[i] for i in letters}
    d.model.reach = {i: model.reach[i] for i in letters}
    d.model.positive, d.model.limits = ("b",), {i: v for i, v in model.limits.items() if i in letters}
    d.meaning = d.meaning | {i: model.meaning[i] for i in letters}
    here = d.now("me")

    def row(name: str, make: Callable) -> dict:
        return pick(here, d.table(name, [make(of[i]) for i in names]))

    xs, ys = row("x", lambda t: numbers(t.x)), row("y", lambda t: numbers(t.y))
    years = row("years", lambda t: [str(i) for i in t.index])
    wide = row("wide", lambda t: clean(float(np.ceil(max(8, 1.15 * t.x.abs().max())))))
    low = row("low", lambda t: clean(float(np.floor(min(-2, t.y.min() - 1)))))
    high = row("high", lambda t: clean(float(np.ceil(max(8, t.y.max() + 1)))))
    multiplier = "/ (1 − x)" if "x" in letters else ""
    now, was = ([one_(f"(a − b ({side} − r_bar)) {multiplier}") for side in ("0", "1")] for one_ in (d.now, d.start))

    def output(ends: list, rate: object) -> dict:  # the IS curve is a straight line, so two points give all of it
        return calc("+", ends[0], calc("*", calc("-", ends[1], ends[0]), rate))

    rates = [low, high]
    line, old = [output(now, i) for i in rates], [output(was, i) for i in rates]
    d.shift = letters
    before = d.old(old, rates, line, INK, "", visible=True)
    d.line(line, rates, INK, "")
    d.data.append({"type": "scatter", "mode": "markers", "x": xs, "y": ys, "text": years, "marker": {"color": BLUE, "size": 8, "opacity": 0.75, "line": {"color": "white", "width": 1}}, "hovertemplate": "<b>%{text}</b><br>short-run output: %{x:.1f} percent<br>real interest rate: %{y:.1f} percent<extra></extra>"})  # fmt: skip
    far = {i: ((t.x / t.x.std()) ** 2 + ((t.y - t.y.mean()) / t.y.std()) ** 2).nlargest(6).index for i, t in of.items()}
    labels = d.table("label", [[f"  {y}" if y in far[i] else "" for y in of[i].index] for i in names])
    d.data.append({"type": "scatter", "mode": "text", "x": xs, "y": ys, "text": pick(here, labels), "textposition": "middle right", "textfont": {"size": 11, "color": "#6f6f6f"}, "hoverinfo": "skip"})
    key(d, [("point", "one year of the data", BLUE), ("line", "the IS curve with the numbers of the model", INK)], before)
    d.layout["xaxis"] = axis("Short-run output, Ỹ (percent)", range=[calc("*", wide, -1), wide], **ZERO)
    d.layout["yaxis"] = axis("Real interest rate, R (percent)", range=rates, **ZERO)
    d.layout["margin"] |= {"r": 24}
    fits = {i: fitted(t.y, t.x) for i, t in of.items()}  # output for each point of the interest rate, as in the equation
    slope, share = (pick(here, d.table(k, v)) for k, v in (("fit", [clean(round(fits[i][0], 2)) for i in names]), ("fits", [clean(float(round(100 * fits[i][2]))) for i in names])))
    count = row("count", lambda t: float(len(t)))
    begin, end = row("begin", lambda t: str(t.index[0])), row("end", lambda t: str(t.index[-1]))
    first = words(
        "Each point is one of ", count, " years of ", THE_NAME, " between ", begin, " and ", end, ". ",
        if_positive(calc("-", 0.005, calc("size", slope)), "Over these years, output was about the same with a high and with a low real interest rate. ", words(
            "In years with a real interest rate that was one point higher, short-run output was on average ", calc("size", slope), " points ", if_positive(slope, "higher", "lower"), ". This describes ", share, " percent of the variation of output. ")),
        "These points are not the IS curve. A demand shock moves the whole curve, and the central bank raises the interest rate when output is high, so the points come from many curves and from the answers of the central bank.",
    )  # fmt: skip
    still = "Move r_bar and b until the line runs through the middle of the points. Why is this line still not the IS curve of the country?"
    d.source = (
        f"{EX_POST} Short-run output is the official estimate for {len(official)} of the {len(names)} countries, and for the others real GDP compared with its own trend. "
        f"The numbers of the line come from the book, or from you. Data: {'; '.join(dict.fromkeys(VARIABLES[c].source for c in ('short_rate', 'output_gap', 'inflation', 'growth', 'real_gdp')))}"
    )
    return d.finish(words("Short-run output and the real interest rate in ", THE_NAME), d.story([], [], still, [], first), d.sliders(letters), [], "the model: Ỹ = ā − b̄ (R − r̄)", places=places, height=490)


# The IS/MP diagram -----------------------------------------------------------------------------------------


def year_numbers(real: Real, year: int | None) -> tuple[int, dict[str, Fact]]:
    """The interest rate and the inflation of one year. Without a year, the last one with both."""
    t = real.all.dropna(subset=["short_rate", "inflation"]) if {"short_rate", "inflation"} <= set(real.all) else real.all.iloc[:0]
    where = the(real.country)
    if t.empty:
        raise ValueError(f"The data have no short-term interest rate with inflation of {where}. {_who_has()}")
    years = [int(y) for y in t.year]
    if year is None:
        year = years[-1]
    if isinstance(year, bool) or not isinstance(year, (int, np.integer)):
        raise ValueError(f"year is a year of the data, such as year=2007, and not {year!r}.")
    if year not in years:
        raise ValueError(f"The data do not have both the short-term interest rate and the inflation of {where} in {year}. They have both for {len(years)} years between {years[0]} and {years[-1]}.")
    row = t.set_index("year").loc[year]
    return int(year), {
        "i": real.fact(row.short_rate, f"the short-term interest rate of {year}", [year], "short_rate"),
        "π": real.fact(row.inflation, f"the inflation of {year}", [year], "inflation"),
    }


def _who_has() -> str:
    names = sorted(world().dropna(subset=["short_rate"]).country.unique())
    return f"{len(names)} countries have an interest rate, such as Bolivia, Japan, and the United States."


def is_mp_beside_data(model) -> Graph:
    """The prediction of the model for each year, from the real interest rate of this year, beside short-run output in the data."""
    real, year = model.true.real, model.true.real.year
    r = record(real)
    t = r.t[["R", "gap"]].dropna()
    where = the(real.country)
    if len(t) < 5:
        raise ValueError(f"This graph needs short-run output and the real interest rate of {where} for at least 5 years. An own table needs the columns short_rate, inflation, and output_gap.")
    first, last = int(t.index[0]), int(t.index[-1])
    years = list(range(first, last + 1))
    d = Drawing(model)
    letters = d.shift = [i for i in ("a", "b", "r_bar", "f") if i in d.now_numbers]
    rates = numbers(t.R)
    there = [int(y) for y in t.index]
    more = " + f" if "f" in letters else ""

    def said(of: Callable) -> dict:
        return calc("-", of(f"a + b (r_bar{' − f' if more else ''})"), calc("*", of("b"), rates))

    now, was = said(d.now), said(d.start)
    gaps = numbers(t.gap)
    before = d.old(there, was, now, INK, "%{x}<br>the model before: %{y:.3~g} percent", visible=True)
    d.line(there, rates, GRAY, "%{x}<br>real interest rate: %{y:.3~g} percent", width=1.8, dash="dot")
    d.line(there, now, INK, "%{x}<br>the model: %{y:.3~g} percent")
    d.line(there, gaps, BLUE, "%{x}<br>the data: %{y:.3~g} percent", width=3)
    key(d, [("line", "short-run output in the data", BLUE), ("line", "short-run output of the model", INK), ("dots", "real interest rate", GRAY)], before)
    size = 1.1 * max(4, *(abs(v) for v in (*gaps, *rates)))
    top, low = level(size, calc("*", calc("max", now), 1.1)), level(size, calc("*", calc("min", now), -1.1))
    if year in there:
        k = there.index(year)
        d.dot(year, pick(k, now), "", color=INK, hover=words(f"{year}<br>the model: ", pick(k, now), " percent"))
        d.dot(year, gaps[k], "", color=BLUE, hover=f"{year}<br>the data: {one(gaps[k])} percent")
    d.layout["xaxis"] = axis("Year", range=[years[0] - 0.5, years[-1] + 0.5], zeroline=False)
    d.layout["yaxis"] = axis("Percent", range=[calc("*", low, -1), top], **ZERO)
    d.layout["margin"] |= {"r": 24}
    together = -float(np.corrcoef(t.R, t.gap)[0, 1])
    here = pick(there.index(year), now) if year in there else d.now("Y_tilde")
    predicted = words(f"With the interest rate and the inflation of {year}, the model says that short-run output is ", tenth(here), " percent", f", and in the data it is {one(t.gap[year])} percent. " if year in there else ". ")
    way = f"The correlation of the two lines is {two(together)}, over {len(t)} years. No slider changes this number, because a, b, and r_bar only move and stretch the black line. "
    rest = "A demand shock of each year, a, would have to explain the distance between the lines."
    first_ = words(predicted, way, rest)
    d.source = f"The black line uses the interest rate and the inflation of each year, and the same {listed([model._keyword(i) for i in letters])} in every year. {notes_of(r, first)} {EX_POST}"
    d.source += f" {d_source(model, r)}"
    still = "Move r_bar and b until the black line comes close to the blue one. In which years is the distance still large?"
    return d.finish(f"The IS/MP model and short-run output of {where}, {first} to {last}", d.story([], letters, still, [{"moved": letters, "text": first_}], first_), d.sliders(letters), [], "the model: Ỹ = ā − b̄ (i − π − r̄)" if not more else "the model: Ỹ = ā − b̄ (i − π + f̄ − r̄)", height=440)


def d_source(model, r: Record, last: int = 9999) -> str:
    """Where the numbers of the model come from, with the source of short-run output."""
    from pymacro102._facts import sentence

    told = sentence([model])
    if r.early and last < 1949:  # potential GDP of these years is an estimate of the book from real GDP, which is in the sources
        return told
    return "; ".join([told, *(i for i in dict.fromkeys(r.source.split("; ")) if i and i not in told)])


# The AS/AD framework ---------------------------------------------------------------------------------------


def as_ad_beside_data(model) -> Graph:
    """The inflation-output loop of the data, year by year, beside the loop of the model. Year 0 of the model is the year before `start`."""
    real, start = model.true.real, model.true.real.first
    r = record(real)
    end = int(real.end) if real.end is not None else int(r.t.index.max()) if real.own and real.country in real.mine else start + 7
    t = years_of(r, real, {"gap": "short-run output", "π": "inflation"}, start - 1, end, LONGEST)
    where, years, n = the(real.country), [int(y) for y in t.index], len(t) - 1
    d, letters = model._drawn()
    x, y = numbers(t.gap), numbers(t["π"])
    path, was = ([of(n, i) for i in ("Y_tilde", "π")] for of in (d.years, lambda k, i: d.years(k, i, start=True)))
    d.timed = True
    before = d.old(was[0], was[1], path[1], INK, "the model before<br>short-run output: %{x:.3~g} percent<br>inflation: %{y:.3~g} percent")
    marks = {"mode": "lines+markers", "marker": {"size": 7}}
    d.line(x, y, BLUE, "<b>%{customdata}</b>, the data<br>short-run output: %{x:.1f} percent<br>inflation: %{y:.1f} percent", customdata=[str(i) for i in years], **marks)
    d.line(*path, INK, "<b>%{customdata}</b>, the model<br>short-run output: %{x:.3~g} percent<br>inflation: %{y:.3~g} percent", customdata=[str(i) for i in years], **marks)
    every = max(1, round(n / 8))
    label = [f"  {i}" if (i - years[0]) % every == 0 or i == years[-1] else "" for i in years]
    d.data.append({"type": "scatter", "mode": "text", "x": x, "y": y, "text": label, "textposition": "middle right", "textfont": {"size": 11, "color": BLUE}, "hoverinfo": "skip"})
    key(d, [("line", "the data", BLUE), ("line", "the model", INK)], before)
    wide = level(max(2, 1.25 * max(map(abs, x))), calc("*", calc("max", calc("size", path[0])), 1.15))
    top = level(max(4, 1.12 * max(y)), calc("*", calc("max", path[1]), 1.1))
    low = level(max(1, 1.15 * -min(y)), calc("*", calc("min", path[1]), -1.1))
    d.layout["xaxis"] = axis("Short-run output, Ỹ (percent)", range=[calc("*", wide, -1), wide], **ZERO)
    d.layout["yaxis"] = axis("Inflation, π (percent)", range=[calc("*", low, -1), top], **ZERO)
    d.layout["margin"] |= {"r": 24}
    lost, lowest = float(t.gap.iloc[1:].sum()), t.gap.iloc[1:].idxmin()
    data_ = (
        f"In the data, inflation of {where} went from {one(y[0])} percent in {years[0]} to {one(y[-1])} percent in {years[-1]}. Short-run output was lowest in {lowest}, at {one(t.gap[lowest])} percent. "
        f"Added up over the {n} years, it was {one(lost)} percent of the potential output of one year. "
    )
    said = words("In the model with these numbers, inflation in ", str(years[-1]), " is ", tenth(calc("last", path[1])), " percent, and short-run output adds up to ", tenth(calc("sum", d.years(n, "Y_tilde", first=1))), " percent.", if_positive(calc("-", calc("max", calc("size", path[0])), FAR), " " + NO_FORECAST, ""))
    rest = " The model knows no shock of these years until you move o or a."
    still = f"Move o, a, m, and nu until the black loop looks like the blue one. Which shocks of {years[1]} to {years[-1]} does the model need?"
    d.source = f"Year 0 of the model is {years[0]}, with output at potential. {notes_of(r, years[0])} {d_source(model, r, years[-1])}"
    return d.finish(
        f"Inflation and short-run output of {where}, {years[0]} to {years[-1]}", d.story([], letters, still, [{"moved": letters, "text": said}], words(data_, said, if_positive(calc("-", 1e-9, calc("+", calc("size", d.now("o")), calc("size", d.now("a")))), rest, ""))),
        d.sliders(letters), [], model._line(), height=480,
    )  # fmt: skip


# The deflationary spiral ------------------------------------------------------------------------------------


NEAR_ZERO = 1.0  # percent
FAR = 30  # percent, as in the graph "path" of this model
NO_FORECAST = "Such numbers are no forecast, because the straight lines of the model are made for small distances from potential."


def stuck_from(real: Real, r: Record) -> int:
    """The first year of a stuck interest rate: the one of the student, or the first one since 1990 with a rate below 1 percent."""
    if real.start is not None:
        return int(real.start)
    if real.own and real.country in real.mine:
        return first_of_years(real, "inflation", 0)
    low = r.t.index[(r.t.i < NEAR_ZERO) & (r.t.index >= 1990)]
    if not len(low):
        raise ValueError(f"The data show no year since 1990 in which the short-term interest rate of {the(real.country)} was below 1 percent, so choose the first year yourself, such as start=2008.")
    return int(low[0])


def spiral_beside_data(model) -> Graph:
    """Inflation and short-run output of the model with a stuck interest rate, beside the data."""
    real, start = model.true.real, model.true.real.first
    r = record(real)
    end = int(real.end) if real.end is not None else start + 5
    t = years_of(r, real, {"π": "inflation", "gap": "short-run output"}, start, end, 12)
    where, years, n = the(real.country), [int(y) for y in t.index], len(t) - 1
    d = Drawing(model)
    letters = d.shift = [i for i in model.keywords if i in d.now_numbers]
    d.timed, before = True, []
    for panel, column, letter, name in (("", "π", "π", "inflation"), ("2", "gap", "Y_tilde", "short-run output")):
        values = numbers(t[column])
        now, was = d.years(n, letter), d.years(n, letter, start=True)
        before.append(d.old(years, was, now, INK, "%{x}<br>the model before: %{y:.3~g} percent", panel))
        d.line(years, now, INK, f"%{{x}}, the model<br>{name}: %{{y:.3~g}} percent", panel, mode="lines+markers", marker={"size": 7})
        d.line(years, values, BLUE, f"%{{x}}, the data<br>{name}: %{{y:.3~g}} percent", panel, width=3, mode="lines+markers", marker={"size": 7})
        size = 1.2 * max(2, *map(abs, values))
        top, low = level(size, calc("*", calc("max", now), 1.1)), level(size, calc("*", calc("min", now), -1.1))
        d.layout["xaxis" + panel] = axis("Year", range=[years[0] - 0.3, years[-1] + 0.3], dtick=1 if n < 7 else 2, zeroline=False, **({"anchor": "y2"} if panel else {}))
        d.layout["yaxis" + panel] = axis("Inflation, π (percent)" if not panel else "Short-run output, Ỹ (percent)", range=[calc("*", low, -1), top], **ZERO, **({"anchor": "x2"} if panel else {}))
    d.two_panels()
    d.layout["margin"] |= {"r": 20}
    key(d, [("line", "the data", BLUE), ("line", "the model", INK)], *before)
    said = words(
        "In the model, inflation goes from ", tenth(d.now("past π")), f" percent in {start - 1} to ", tenth(calc("last", d.years(n, "π"))), f" percent in {years[-1]}, and short-run output is ", tenth(calc("last", d.years(n, "Y_tilde"))), " percent in that year. ",
        if_positive(calc("-", calc("most", *(calc("size", calc("last", d.years(n, i))) for i in ("π", "Y_tilde"))), FAR), NO_FORECAST + " ", ""),
    )  # fmt: skip
    data_ = f"In the data, inflation of {where} is {one(t['π'].iloc[-1])} percent in {years[-1]}, and short-run output is {one(t.gap.iloc[-1])} percent."
    need = calc("+", round(float(t.gap.iloc[0]), 2), d.now("b (R − r_bar)", year=0))
    asks = if_positive(calc("-", calc("size", calc("-", d.now("Y_tilde"), round(float(t.gap.iloc[0]), 2))), 0.5), words("Move a to about ", tenth(need), f": then the model starts at the short-run output of {start} in the data. Does the distance between the lines grow after that?"), "The model starts close to the data. Does the distance between the lines grow after that?")
    moved = f"The interest rate of the data was {one(r.t.i[start])} percent in {start} and {one(r.t.i[years[-1]])} percent in {years[-1]}, and the model keeps the first one. " if pd.notna(r.t.i.get(start)) and pd.notna(r.t.i.get(years[-1])) else ""
    d.source = f"{moved}{notes_of(r, start - 1)} {d_source(model, r, years[-1])}"
    return d.finish(f"A stuck interest rate in {where}, {years[0]} to {years[-1]}: the model and the data", d.story([], letters, asks, [{"moved": letters, "text": words(said, data_)}], words(said, data_)), d.sliders(letters), [*d.equation("R"), *d.equation("Y_tilde"), *d.equation("π")], height=430)  # fmt: skip


# The open economy -------------------------------------------------------------------------------------------


MOST_YEARS = 20  # the shock of the model cannot last longer


def partner_of(real: Real, partner: str | None) -> str:
    """The country abroad: the United States, or Germany for the United States themselves."""
    abroad = find(partner if partner is not None else "Germany" if real.country == US else US, real.table)
    if abroad == real.country:
        raise ValueError(f"partner is the country abroad, so it has to be another one than {the(real.country)}.")
    return abroad


def real_rate(table: pd.DataFrame, country: str) -> pd.Series:
    t = table[table.country == country].set_index("year")
    return (t.short_rate - t.inflation).dropna()


def rate_abroad(real: Real, partner: str, start: int, r_bar: float) -> tuple[Fact, int]:
    """The interest rate abroad of the model, and the last year of the shock.

    In the steady state of the model, the rate abroad is equal to r_bar. So the data give the change: the average real rate
    abroad from `start` on, minus the one of the year before.
    """
    rate, who = real_rate(real.table, partner), the(partner)
    if rate.empty:
        raise ValueError(f"The data have no real interest rate of {who}. {_who_has()}")
    last = min(int(rate.index.max()), start + MOST_YEARS - 1) if real.end is None else int(real.end)
    if last < start or not set(range(start - 1, last + 1)) <= set(rate.index):
        raise ValueError(
            f"The model needs the real interest rate of {who} for every year from {start - 1} to {max(last, start)}, and the data have it "
            f"from {rate.index[0]} to {rate.index[-1]}. Choose other years with start= and end=."
        )
    if last - start + 1 > MOST_YEARS:
        raise ValueError(f"The shock of the model lasts up to {MOST_YEARS} years, and {start} to {last} are {last - start + 1}.")
    before, later = float(rate[start - 1]), float(rate.loc[start:last].mean())
    change = later - before
    then = f"{one(later)} percent in {start}" if last == start else f"on average {one(later)} percent in {start} to {last}"
    what = f"{show(clean(float(r_bar)))}, the r_bar of the function, {'plus' if change >= 0 else 'minus'} {one(abs(change))} points, the change abroad: the real short-term interest rate of {who} was {one(before)} percent in {start - 1} and {then}"
    source = "; ".join(dict.fromkeys(source_of(c, partner, real.table) for c in ("short_rate", "inflation")))
    return Fact(r_bar + change, what, (start - 1, last), last - start + 2, ("short_rate", "inflation"), source), last


def open_economy_beside_data(model) -> Graph:
    """The real interest rates at home and abroad, and the change of net exports in the data and in the model."""
    real = model.true.real
    start, last, partner = real.first, real.last_year, real.partner
    r = record(real)
    nx = r.between(["nx"], start - 1, last).nx
    where, who = the(real.country), the(partner)
    if start - 1 not in nx.index or len(nx) < 3:
        raise ValueError(f"This graph needs the net exports of {where} for {start - 1} and at least two years after it. Choose other years with start= and end=.")
    n = int(nx.index[-1]) - start + 1
    years = list(range(start - 1, start + n))
    d, letters = model._drawn()
    letters = [i for i in letters if i in d.needs("NX")]
    d.shift, d.timed = letters, True
    home, abroad = r.t.R.reindex(years), real_rate(real.table, partner).reindex(years)
    lines = [(abroad, SHIFT, f"real rate of {who}")]
    if home.notna().sum() > 1:
        lines.append((home, ALONG, f"real rate of {where}"))
    for values, color, name in lines:
        d.line(years, numbers(values), color, f"%{{x}}<br>{name}: %{{y:.3~g}} percent", mode="lines+markers", marker={"size": 6})
    every = [v for values, *_ in lines for v in values.dropna()]
    ticks = {"range": [years[0] - 0.3, years[-1] + 0.3], "dtick": max(1, round(n / 4)), "zeroline": False}
    d.layout["xaxis"] = axis("Year", **ticks)
    d.layout["yaxis"] = axis("Real interest rate (percent)", range=[min(-1, 1.15 * min(every)), max(1, 1.15 * max(every))], **ZERO)
    values = numbers(nx.reindex(years) - nx[start - 1])
    now, was = d.years(n, "NX"), d.years(n, "NX", start=True)
    before = d.old(years, was, now, INK, "%{x}<br>the model before: %{y:.3~g} percent", "2")
    d.line(years, now, INK, "%{x}, the model<br>change of net exports: %{y:.3~g} percent", "2", mode="lines+markers", marker={"size": 6})
    d.line(years, values, BLUE, "%{x}, the data<br>change of net exports: %{y:.3~g} points of GDP", "2", width=3, mode="lines+markers", marker={"size": 6})
    side = level(1.15 * max(2, *(abs(v) for v in values if v is not None)), calc("*", calc("max", calc("size", now)), 1.1))
    d.layout["xaxis2"] = axis("Year", anchor="y2", **ticks)
    d.layout["yaxis2"] = axis(f"Net exports, change from {start - 1} (percent)", range=[calc("*", side, -1), side], anchor="x2", **ZERO)
    d.two_panels()
    d.layout["margin"] |= {"r": 20}
    key(d, [*(("line", name, color) for _, color, name in lines), ("line", "net exports in the data", BLUE), ("line", "net exports in the model", INK)], before)
    change = float(nx.iloc[-1] - nx.iloc[0])
    how = "about the same" if abs(change) < 0.05 else f"a {'rise' if change > 0 else 'fall'} of {one(abs(change))} points"
    data_ = f"From {years[0]} to {years[-1]}, net exports of {where} went from {one(nx.iloc[0])} to {one(nx.iloc[-1])} percent of GDP, {how}. "
    made_with = model._made_with(d, " ")
    told = words("In the model, they are ", tenth(calc("size", calc("last", now))), " percent of potential output ", if_positive(calc("last", now), "higher", "lower"), f" in {years[-1]} than in {years[0]}.")
    rest = " Net exports also move with the prices of exports, with growth at home and abroad, and with the exchange rate, and the model leaves these out."
    d.source = (
        f"In the steady state of the model, the interest rate abroad is equal to r_bar, so only its change counts. {EX_POST} "
        f"{d_source(model, Record(r.t, '', real.source('net_exports')))}"
    )
    still = "Move b_nx. How strongly would net exports have to react to the interest rate abroad for the model to come close to the data?"
    story = d.story([], letters, still, [{"moved": letters, "text": words(data_, told, made_with)}], words(data_, told, rest, made_with))
    return d.finish(f"Interest rates and net exports of {where}, {years[0]} to {years[-1]}", story, d.sliders(letters), d.equation("NX"), height=440)


# Productivity, and the shock of a DSGE model --------------------------------------------------------------------


def productivity_and_output(real: Real) -> pd.DataFrame:
    """Productivity (A) and real GDP (Y) compared with their own trends, in percent. Both trends use the same years."""
    if not real.has("productivity"):
        raise ValueError("This model needs the column productivity of your table, and for its graph also real_gdp or growth.")
    level_ = real.all.dropna(subset=["productivity"]).set_index("year").productivity
    mine = real.own and real.country in real.mine
    gdp = real_gdp(real.table, real.country) if not mine or real.has("real_gdp") or real.has("growth") else pd.Series(dtype=float)
    if len(gdp):
        level_ = level_[level_.index.isin(gdp.index)]
    years = np.asarray(level_.index)
    if len(years):
        level_ = level_[years >= max([years[0], *(years[1:][np.diff(years) > 1])])]  # the last years without a gap
    if len(level_) < 15:
        raise ValueError(f"The trend of productivity needs at least 15 years without a gap, and the data have {len(level_)} for {the(real.country)}.")
    found = {"A": level_} | ({"Y": gdp.reindex(level_.index)} if len(gdp) else {})
    return pd.DataFrame({i: 100 * (v / np.exp(trend(np.log(v))) - 1) for i, v in found.items()})


class NearOne(Fact):
    """A number close to one, with five decimals: only its distance from one matters."""

    def __new__(cls, value: float, *more):
        made = float.__new__(cls, round(float(value), 5))
        made.what, made.years, made.count, made.columns, made.source = more
        return made


def productivity_shock(real: Real, year: int | None) -> tuple[int, dict[str, Fact]]:
    """A is the productivity of one year compared with its trend, and ρ comes from how long such a distance lasts in the data."""
    t = productivity_and_output(real)
    years = [int(y) for y in t.index]
    if year is None:
        year = years[-1]
    if isinstance(year, bool) or not isinstance(year, (int, np.integer)):
        raise ValueError(f"year is a year of the data, such as year=2009, and not {year!r}.")
    if year not in years:
        raise ValueError(f"The data have the productivity of {the(real.country)} for {years[0]} to {years[-1]}, and not for {year}.")
    x = t.A.to_numpy()
    yearly = float(x[1:] @ x[:-1] / (x[:-1] @ x[:-1]))  # least squares without a constant, because the distances are about zero on average
    if yearly > 0:
        how = f"the fourth root of {show(round(yearly, 2))}, the share of a distance from the trend that is left after one year"
    else:
        how = "zero, because the distances from the trend do not last from one year to the next"
    away = float(t.A[year])
    place = "very close to its own trend" if abs(away) < 0.05 else f"{one(abs(away))} percent {'above' if away > 0 else 'below'} its own trend"
    return int(year), {
        "A": NearOne(1 + away / 100, f"the productivity of {year}, {1 + away / 100:.4f} times its own trend of {years[0]} to {years[-1]}, so it was {place}", (year, year), 1, ("productivity",), real.source("productivity")),
        "ρ": real.fact(min(max(yearly, 0.0) ** 0.25, 0.999), how, years, "productivity"),
    }


def dsge_beside_data(model) -> Graph:
    """Productivity and real GDP, compared with their own trends, and the output of the model when only productivity moves."""
    real, year = model.true.real, model.true.real.year
    t = productivity_and_output(real)
    if "Y" not in t:
        raise ValueError("This graph needs real GDP too, so your table needs the column real_gdp or growth.")
    where, years = the(real.country), [int(y) for y in t.index]
    d = Drawing(model)
    alone = 100 * ((1 + t.A / 100) ** 1.5 - 1)  # Y* = A K^(1/3) L*^(2/3), and L* is proportional to A^(3/4)
    for values, color, name, more in ((t.A, SHIFT, "productivity", {}), (alone, INK, "output of the model", {"dash": "dot", "width": 2}), (t.Y, BLUE, "real GDP", {"width": 3})):
        d.line(years, numbers(values), color, f"%{{x}}<br>{name}: %{{y:.1f}} percent from the trend", **more)
    here = float(t.A[year])
    d.dot(year, clean(round(here, 4)), "", color=SHIFT, hover=f"{year}<br>productivity: {one(here)} percent from its trend")
    key(d, [("line", "real GDP", BLUE), ("line", "productivity", SHIFT), ("dots", "output of the model, when only productivity moves", INK)])
    size = 1.12 * max(float(t.abs().max().max()), float(alone.abs().max()))
    d.layout["xaxis"] = axis("Year", range=[years[0] - 0.5, years[-1] + 0.5], zeroline=False)
    d.layout["yaxis"] = axis("Distance from the own trend (percent)", range=[-size, size], **ZERO)
    d.layout["margin"] |= {"r": 24}
    together = two(np.corrcoef(t.A, t.Y)[0, 1])
    mine = real.own and real.country in real.mine
    rest = "" if mine else "This productivity is what is left of GDP when capital, hours of work, and years of education are taken into account. "
    first = (
        f"From {years[0]} to {years[-1]}, the standard deviation around the trend was {one(t.A.std())} percent for productivity of {where}, and {one(t.Y.std())} percent for real GDP. "
        f"The correlation of the two is {together}, over {len(t)} years. This does not say that productivity moves output. "
        f"{rest}Such a measure also falls when machines stand still and workers have less to do."
    )
    still = "In which years do both fall? What do you know about these years: was there a change of technology, or a fall in demand?"
    source = "; ".join(dict.fromkeys(real.source(c) for c in ("growth", "real_gdp") if real.has(c)))
    d.source = (
        "The trends are estimates of this library, and they are least reliable in the first and in the last years. In the model with a flexible wage, output is proportional to A^1.5, "
        f"because employment moves with productivity. {d_source(model, Record(t, '', source))}"
    )
    return d.finish(f"Productivity and real GDP of {where}, {years[0]} to {years[-1]}", d.story([], [], still, [], first), [], [], height=440)
