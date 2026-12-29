"""Shared graphs for a model beside true data: its path over real years, the years of one country as points, and lines over the years.

Three kinds of a graph "data":
- `path_beside_data`: the path of the model, with all its sliders, beside what happened. One country, fixed by the model.
- `points_of_years`: one point for each year of a country, with a list of countries, and the line of the model with one slider.
- `solowdata.income_graph` and `realdata.named_points`: one point for each country.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import pandas as pd

from pymacro102._data import SMOOTH
from pymacro102._draw import Drawing
from pymacro102._facts import YOURS, find, listed, same
from pymacro102._live import NAME, Graph, calc, if_positive, level, pick, when, words
from pymacro102._look import BLUE, INK, axis
from pymacro102._words import clean, show
from pymacro102.models.realdata import cloud

ZERO = {"zerolinewidth": 1.6}


def not_used(model, *used: str) -> str:
    """A graph of the data does not use every number of the model. This sentence says so for the ones that the student moved or typed."""
    if model.true is None:
        return ""
    at = model.of_data_all | model.of_data
    mine = [i for i, v in model._numbers.items() if i in at and i not in used and i not in model.quiet and (not same(v, at[i]) or model.true.derived.get(i) == YOURS)]
    if not mine:
        return ""
    return f"This graph shows the data. It does not use your number{'s' if len(mine) > 1 else ''} {listed([f'{model._keyword(i)} = {show(model._numbers[i])}' for i in mine])}."


def with_note(graph: Graph, *texts: str) -> Graph:
    """The same graph with these sentences at the start of its last line."""
    graph._picture.source = " ".join(i for i in (*texts, graph._picture.source) if i)
    return graph


# Trends --------------------------------------------------------------------------------------------------


def trend(values: object, smooth: float = SMOOTH) -> np.ndarray:
    """The trend of Hodrick and Prescott: it follows the data, but it does not like to change its growth rate.

    With smooth=100, the usual number for yearly data and the one of the book. The values have no gaps. The trend is least reliable in the
    first and in the last years, because there it knows only one side.
    """
    y = np.asarray(values, dtype=float)
    n = len(y)
    if n < 5:
        raise ValueError("A trend needs at least 5 years.")
    second = np.diff(np.eye(n), 2, axis=0)  # the change of the change
    return np.linalg.solve(np.eye(n) + smooth * second.T @ second, y)


def real_gdp(table: pd.DataFrame, country: str) -> pd.Series:
    """Real GDP over the years, first year = 100, in national prices: the growth rates of the IMF, and before 1980 the ones of the Penn World Table."""
    one = table[table.country == country].set_index("year")
    early = 100 * one.real_gdp.pct_change(fill_method=None)
    rates = one.growth.fillna(early).dropna()
    if rates.empty:
        return pd.Series(dtype=float)
    years = np.asarray(rates.index)
    rates = rates[years >= max([years[0], *(years[1:][np.diff(years) > 1])])]  # the last stretch without a gap
    level_ = 100 * np.cumprod(1 + rates.to_numpy() / 100)
    return pd.Series([100.0, *level_], index=[int(rates.index[0]) - 1, *map(int, rates.index)])


def growth_columns(table: pd.DataFrame, country: str, first: int) -> tuple[str, ...]:
    """The columns behind real_gdp() from this year on, for the line with the sources: the IMF, and the Penn World Table for the years before 1980."""
    one = table[(table.country == country) & (table.year >= first)]
    return ("growth", "real_gdp") if (one.growth.isna() & one.real_gdp.notna()).any() else ("growth",)


def own_gap(table: pd.DataFrame, country: str, smooth: float = SMOOTH) -> pd.Series:
    """Short-run output as this library estimates it: real GDP compared with its own trend, in percent."""
    gdp = real_gdp(table, country)
    if len(gdp) < 15:
        return pd.Series(dtype=float)
    path = np.exp(trend(np.log(gdp), smooth))
    return 100 * (gdp / path - 1)


def short_run_output(table: pd.DataFrame, country: str) -> tuple[pd.Series, bool]:
    """Short-run output in percent, and True when it is an official estimate and not a trend of this library."""
    official = table[table.country == country].set_index("year").output_gap.dropna()
    return (official, True) if len(official) >= 15 else (own_gap(table, country), False)


def natural_rate(table: pd.DataFrame, country: str) -> tuple[pd.Series, bool]:
    """The natural rate of unemployment, and True when it is an official estimate. Elsewhere it is the trend of the unemployment rate."""
    one = table[table.country == country].set_index("year")
    official = one.natural_unemployment.dropna()
    if len(official):
        return official, True
    rate = one.unemployment.dropna()
    years = np.asarray(rate.index)
    if len(rate) < 15:
        return pd.Series(dtype=float), False
    rate = rate[years >= max([years[0], *(years[1:][np.diff(years) > 1])])]
    return (pd.Series(trend(rate), index=rate.index), False) if len(rate) >= 15 else (pd.Series(dtype=float), False)


def fitted(x: object, y: object) -> tuple[float, float, float]:
    """The line of least squares: slope, constant, and R², the share of the variation that the line describes."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    slope, constant = np.polyfit(x, y, 1)
    left = y - constant - slope * x
    whole = float(((y - y.mean()) ** 2).sum())
    return float(slope), float(constant), 1 - float((left**2).sum()) / whole if whole else 0.0


# A break in a series ------------------------------------------------------------------------------------

ALSO = {("Chad", 2005): ", but it may also be the oil that Chad began to export in these years"}  # a second possible reason


def breaks(prices: pd.DataFrame) -> dict[int, str]:
    """The years of one country in which the GDP deflator and consumer prices are far apart, and why: "base" or "unclear".

    A new base of the national accounts adds firms that no old survey counted, so nominal GDP jumps in one year and real growth does not. The
    World Bank keeps such a jump in the deflator, as for Bolivia in 2017, Bangladesh in 2016, or Vietnam in 2010. It looks like this: more than 20
    points above the inflation of consumer prices, while these rise by less than 15 percent, and at least three times as far apart as in each of
    the five years before and after, and 1990 or later, because oil had new prices in 1974 and 1980. In a country that sells oil, the two are often far apart, because the price of its exports moves.
    A difference between 15 and 20 points is only worth a sentence.
    """
    gap = (prices.deflator_inflation - prices.inflation).dropna()
    found = {}
    for year in gap.index[(gap.abs() > 15) & (prices.inflation[gap.index].abs() < 15)]:
        before, after = (gap[(gap.index >= a) & (gap.index <= b)].abs() for a, b in ((year - 5, year - 1), (year + 1, year + 5)))
        near = max([*before, *after], default=np.inf)
        found[int(year)] = "base" if abs(gap[year]) > 20 and year >= 1990 and len(before) >= 3 and len(after) >= 3 and gap[year] >= 3 * near else "unclear"
    return found


def gdp_inflation(real, t: pd.DataFrame) -> tuple[pd.Series, str]:
    """The inflation of the GDP deflator in the years of this table, and a note. In the year of a new base, consumer prices take its place."""
    found, said = t.deflator_inflation, []
    if real.country in real.mine:
        return found, ""
    all_ = real.all.set_index("year")
    odd = {year: why for year, why in breaks(all_).items() if year in t.index}
    for year in (y for y, why in odd.items() if why == "base"):
        prices = float(all_.inflation[year])
        said.append(f"In {year}, the deflator of the World Bank jumps by {found[year]:.0f} percent, and consumer prices rose by {prices:.0f} percent. This looks like a new base of the national accounts{ALSO.get((real.country, year), '')}, so consumer prices take its place in this year.")
        found = found.where(t.index != year, prices)
    if unclear := [y for y, why in odd.items() if why == "unclear"]:
        years = listed([str(y) for y in unclear]) if len(unclear) < 4 else f"{len(unclear)} years between {unclear[0]} and {unclear[-1]}"
        said.append(f"In {years}, the prices of GDP and consumer prices moved very differently. The price of exports, such as oil, or a new base of the accounts can be the reason.")
    return found, " ".join(said)


# Lists for the graphs ------------------------------------------------------------------------------------


def numbers(values: object, digits: int = 4) -> list[float | None]:
    """A short list for the page: four digits, and None where there is no number. Only a drawn line may have a None, never a recipe."""
    return [None if pd.isna(v) else clean(float(f"{float(v):.{digits}g}")) for v in values]


# The path of the model beside what happened ----------------------------------------------------------------


def path_beside_data(
    model, y: str | Callable[[int], str], years: list[int], values: object, *, title: object, said: str, axis_title: str, still: object, first: object = None, tell: tuple = (), note: str = "",
    scale: float = 1, more: tuple[tuple[object, str, str, str], ...] = (), low: float | None = 0, unit: str = "", ratio: str = "", height: int = 420, drawing: type = Drawing,
    names: tuple[str, str] = ("the model", "the data"),
) -> Graph:  # fmt: skip
    """The letter y of the model over real years, with every slider of the model, beside the data.

    y: a letter of the model, or for a model without time a function that writes the expression of each year, 0 for the first one.
    years: the real years, without a gap. The first one is year 0 of the model.
    values: the data in these years, in the unit of the picture. scale: the model times this number is the unit of the picture.
    said: what the line is, such as "debt-GDP ratio". more: other lines with values, color, dash, and name.
    names: what the black and the blue line are, in the key and beside a point. first: the sentence before a slider moves. note: a line below the graph, before the source of the numbers.
    """
    d = drawing(model)
    n, data = len(years) - 1, numbers(values)
    said_model, said_data = names
    if callable(y):
        letters = d.needs(*(y(t) for t in range(n + 1)))
        now, was = ([one(f"{scale!r} × ({y(t)})" if scale != 1 else y(t)) for t in range(n + 1)] for one in (d.now, d.start))
    else:
        letters = [i for i in d.now_numbers if i in d.needs(y)]
        now, was = (d.years(n, f"{scale!r} × {y}" if scale != 1 else y, start=s) if s else d.years(n, f"{scale!r} × {y}" if scale != 1 else y) for s in (False, True))
    d.shift, d.timed = [*letters, "equation"], True
    d.old(years, was, now, INK, f"%{{x}}<br>{said_model} before: %{{y:.3~g}}{unit}", visible=when(d.shift, True, False))
    d.line(years, now, INK, f"%{{x}}<br>{said_model}: %{{y:.3~g}}{unit}")
    keys = [(said_data, BLUE, "line"), (said_model, INK, "line")]
    for line, color, dash, name in more:
        d.line(years, line, color, f"%{{x}}<br>{name}: %{{y:.3~g}}{unit}", width=2, dash=dash)
        keys.append((name, color, "dots" if dash == "dot" else "dash" if dash == "dash" else "line"))
    d.line(years, data, BLUE, f"%{{x}}<br>{said_data}: %{{y:.3~g}}{unit}", width=3, **({"mode": "lines+markers", "marker": {"size": 6}} if n <= 40 else {}))
    d.legend = [{"mark": mark, "text": name, "color": color, "show": True} for name, color, mark in keys]
    flat = [v for v in data if v is not None]
    everything = [now, was, *([v for v in line if v is not None] for line, *_ in more)]  # a line of the data can have a gap
    top, bottom = calc("max", now), calc("min", now)
    for one in everything[1:]:
        top, bottom = calc("most", top, calc("max", one)), calc("least", bottom, calc("min", one))
    high = level(max(1e-9, 1.12 * max(flat)), calc("*", top, 1.08)) if max(flat) > 0 else if_positive(top, calc("*", top, 1.1), 0.02 * abs(min(flat)))
    least = min(flat)
    if low is None or least < 0:
        base = level(1.15 * max(-least, 0.02 * max(map(abs, flat))), calc("*", bottom, -1.1))
        ground = calc("*", base, -1)
    else:
        ground = if_positive(bottom, low, calc("*", bottom, 1.1))
    d.layout["xaxis"] = axis("Year", range=[years[0], years[-1]])
    d.layout["yaxis"] = axis(axis_title, range=[ground, high], **ZERO)
    d.layout["margin"] |= {"r": 24}
    d.source = " ".join(i for i in (note, d.source) if i)
    end = {"now": calc("last", now), "start": calc("last", was), "words": f"{said} of the model in {years[-1]}", "plain": f"the {said} of the model in {years[-1]}"}
    return d.finish(title, d.story([end], letters, still, [], first, list(tell)), d.sliders(letters), [], ratio=ratio, height=height)


# The years of one country as points ------------------------------------------------------------------------


def _far_years(t: pd.DataFrame, marked: int) -> list[str]:
    """The number of a year beside the points far from the middle, but not beside two points that are close to each other."""
    x, y = t.x / max(t.x.abs().max(), 1e-9), t.y / max(t.y.abs().max(), 1e-9)
    chosen: list[int] = []
    for year in (x**2 + y**2).sort_values(ascending=False).index:
        if len(chosen) < marked and all(abs(x[year] - x[i]) > 0.25 or abs(y[year] - y[i]) > 0.12 for i in chosen):
            chosen.append(year)
    return [f"\u2002{i}" if i in chosen else "" for i in t.index]


def points_of_years(
    table: pd.DataFrame, of: dict[str, pd.DataFrame], country: str, slope: tuple[str, float, int], *, title: object, axes: tuple[str, str], hover: str, subtitle: str, still: object,
    first: object, source: str, marked: int = 6, ends: float = 10, height: int = 480,
) -> Graph:  # fmt: skip
    """One point for each year of one country, the line of the model through zero, and a list with the other countries.

    of: for each country a table with the year as the index and the columns x and y, without gaps.
    slope: the letter with the slider, its value, and +1 or −1 for the sign of the line. first(d, facts) writes the sentence from the facts of the country:
    count, begin, end, fit (the slope of least squares), and fits (its R² in percent).
    """
    names = sorted(of)
    me = find(country, table, names)
    letter, value, sign = slope
    d, places = cloud(me, names, {letter: value}, None)
    here = d.now("me")

    def row(name: str, make) -> dict:
        return pick(here, d.table(name, [make(of[i]) for i in names]))

    xs, ys = row("x", lambda t: numbers(t.x)), row("y", lambda t: numbers(t.y))
    years = row("years", lambda t: [str(i) for i in t.index])
    # the axes of each country: at least `ends`, and wide enough for its own points
    wide = row("wide", lambda t: clean(float(np.ceil(max(ends, 1.1 * t.x.abs().max())))))
    tall = row("tall", lambda t: clean(float(np.ceil(max(ends / 2, 1.15 * t.y.abs().max())))))
    d.shift = [letter]
    line = [calc("*", wide, -1), wide]
    now, was = ([calc("*", calc("*", one(letter), sign), x) for x in line] for one in (d.now, d.start))
    d.old(line, was, now, INK, "", visible=True)
    d.line(line, now, INK, "")
    d.data.append({"type": "scatter", "mode": "markers", "x": xs, "y": ys, "text": years, "marker": {"color": BLUE, "size": 8, "opacity": 0.75, "line": {"color": "white", "width": 1}}, "hovertemplate": f"<b>%{{text}}</b><br>{hover}<extra></extra>"})
    label = pick(here, d.table("label", [_far_years(of[i], marked) for i in names]))
    d.data.append({"type": "scatter", "mode": "text", "x": xs, "y": ys, "text": label, "textposition": "middle right", "textfont": {"size": 11, "color": "#6f6f6f"}, "hoverinfo": "skip"})
    d.layout["xaxis"] = axis(axes[0], range=[calc("*", wide, -1), wide], **ZERO)
    d.layout["yaxis"] = axis(axes[1], range=[calc("*", tall, -1), tall], **ZERO)
    d.layout["margin"] |= {"r": 24}
    fits = {i: fitted(of[i].x, of[i].y) for i in names}
    facts = {
        "count": row("count", len), "begin": row("begin", lambda t: str(t.index[0])), "end": row("end", lambda t: str(t.index[-1])),
        "fit": pick(here, d.table("fit", [clean(float(f"{fits[i][0]:.6g}")) for i in names])), "fits": pick(here, d.table("fits", [round(100 * fits[i][2]) for i in names])),
    }  # fmt: skip
    d.source = source
    return d.finish(title, d.story([], [], still, [], first(d, facts)), d.sliders([letter]), [], subtitle, places=places, height=height)


# Lines over the years, one country at a time ----------------------------------------------------------------


def lines_of_country(
    table: pd.DataFrame, columns: dict[str, tuple[pd.DataFrame, str]], country: str, *, title: object, axis_title: str, still: object, first: object, source: str,
    subtitle: str = "", bars: tuple[str, ...] = (), least: float = 5, height: int = 440, start: int | None = None,
) -> Graph:  # fmt: skip
    """Some variables of one country over the years, with a list of countries. columns: the name of a line, with a table (years × countries) and a color."""
    names = sorted(set.intersection(*(set(t.columns[t.notna().any()]) for t, _ in columns.values())))
    me = find(country, table, names)
    d, places = cloud(me, names, {}, None)
    here = d.now("me")
    first_year = min(int(t.index.min()) for t, _ in columns.values()) if start is None else start
    years = list(range(first_year, max(int(t.index.max()) for t, _ in columns.values()) + 1))
    high, low = [least] * len(names), [0.0] * len(names)
    for k, (name, (t, color)) in enumerate(columns.items()):
        wide = t.reindex(years)[names]
        values = pick(here, d.table(f"line {k}", [numbers(wide[i]) for i in names]))
        high = [max(a, float(np.nanmax(wide[i]))) for a, i in zip(high, names, strict=True)]
        low = [min(a, float(np.nanmin(wide[i]))) for a, i in zip(low, names, strict=True)]
        told = words("<b>", NAME, f"</b>, %{{x}}<br>{name}: %{{y:.3~g}}")
        if name in bars:
            d.data.append({"type": "bar", "x": years, "y": values, "marker": {"color": color, "opacity": 0.55}, "hovertemplate": words(told, "<extra></extra>")})
        else:
            d.line(years, values, color, told, width=2.6)
    d.legend = [{"mark": "bar" if name in bars else "line", "text": name, "color": color, "show": True} for name, (_, color) in columns.items()]
    top, bottom = (pick(here, d.table(i, [clean(float(f"{1.08 * v:.3g}")) for v in one])) for i, one in (("top", high), ("bottom", low)))
    d.layout["xaxis"] = axis("Year", range=[years[0] - 0.5, years[-1] + 0.5])
    d.layout["yaxis"] = axis(axis_title, range=[bottom, top], **ZERO)
    d.layout["margin"] |= {"r": 24}
    d.source = source
    return d.finish(title, d.story([], [], still, [], first(d, names) if callable(first) else first), [], [], subtitle, places=places, height=height)


__all__ = ["breaks", "fitted", "gdp_inflation", "growth_columns", "lines_of_country", "natural_rate", "not_used", "numbers", "own_gap", "path_beside_data", "points_of_years", "real_gdp", "short_run_output", "trend", "with_note"]
