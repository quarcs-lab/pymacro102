"""Real countries beside the production model of Chapter 4: Figures 4.4 to 4.7 of the book."""

from __future__ import annotations

import numpy as np
import pandas as pd

from pymacro102._data import LEFT_OUT, PENN, data, find_country
from pymacro102._draw import Drawing
from pymacro102._facts import OWN, Real, find
from pymacro102._live import CLOCK, NAME, THE_NAME, Graph, calc, if_positive, pick, words
from pymacro102._look import BLUE, INK, SHIFT, axis
from pymacro102._say import tenth
from pymacro102._words import the
from pymacro102.models._make import bar
from pymacro102.models.realdata import cloud, named_points

FIRST, LAST = 1980, 2023
US = "United States"
SOURCE = f"Capital is an estimate of the book. Venezuela is left out, because {LEFT_OUT['Venezuela']}. Data: {PENN}, last year {LAST}"
TICKS = [2.0**-7, 2.0**-6, 2.0**-5, 2.0**-4, 2.0**-3, 2.0**-2, 2.0**-1, 1.0, 2.0]
NAMES = ["1/128", "1/64", "1/32", "1/16", "1/8", "1/4", "1/2", "1", "2"]


def _countries(country: str, year: int | None = None) -> tuple[Drawing, dict, dict[str, pd.DataFrame], list[str]]:
    """Income, capital, and productivity, one row for each year and one column for each country."""
    t = data("production")
    t = t[~t.country.isin(LEFT_OUT)]
    wide = {i: t.pivot(index="year", columns="country", values=i) for i in ("income", "capital", "productivity")}
    names = list(wide["income"].columns)
    me = find_country(country, names, "production")
    if me == US:
        raise ValueError("The United States is the country of comparison, so it is always equal to one. Choose another country.")
    d, places = cloud(me, names, {"α": 1 / 3} if year is None else {}, year)
    places["list"] = [one for one in places["list"] if one["name"] != US]
    return d, places, wide, names


def relative_income(real: Real, year: int) -> tuple[float, float]:
    """GDP per person and capital per person of a country in one year, both compared with the United States."""
    mine = real.values("gdp_per_person", "capital_per_person").iloc[0]
    us = real.table[(real.table.country == US) & (real.table.year == year)].dropna(subset=["gdp_per_person", "capital_per_person"])
    if us.empty:
        raise ValueError(f"The data have no GDP and capital of the United States for {year}, and every number here is compared with them.")
    return float(mine.gdp_per_person / us.gdp_per_person.iloc[0]), float(mine.capital_per_person / us.capital_per_person.iloc[0])


def _one_year(country: str | None, year: int, real: Real | None) -> tuple[str, pd.DataFrame]:
    """The countries of Chapter 4 in one year, and the country of the student, when it is not one of them."""
    t = data("production")
    t = t[(t.year == year) & ~t.country.isin(LEFT_OUT)].set_index("country")[["income", "capital"]].dropna().sort_index()
    if real is None or (country is not None and find(country, real.table) != real.country):
        me = find_country(country or "China", list(t.index), "production")
    else:
        me = real.country
        if me not in t.index or real.own:
            income, tools = relative_income(real, year)
            t = pd.concat([t.drop(index=me, errors="ignore"), pd.DataFrame({"income": [income], "capital": [tools]}, index=[me])]).sort_index()
    if me == US and real is None:
        raise ValueError("The United States is the country of comparison, so it is always equal to one. Choose another country.")
    return me, t


def _percent(of: object) -> dict:
    return tenth(calc("*", of, 100))


def _ratio_axis(title: str, ends: list[float]) -> dict:
    return axis(title, range=ends, tickvals=[float(np.log2(t)) for t in TICKS], ticktext=NAMES, zeroline=False)


def predicted_income_graph(country: str | None, year: int = LAST, alpha: float = 1 / 3, real: Real | None = None) -> Graph:
    """If every country had the same productivity, how rich would it be? Figure 4.5, with the exponent of capital as a slider."""
    me, t = _one_year(country, year, real)
    names = list(t.index)
    d, places = cloud(me, names, {"α": alpha}, None)
    places["list"] = [one for one in places["list"] if one["name"] != US or me == US]
    d.meaning = d.meaning | {"α": "exponent of capital"}
    d.model.shown, d.model.reach, d.model.parts = {"α": bar("α")}, {"α": (0.2, 1.0)}, ()
    d.shift = ["α"]
    income, capital = t.income, t.capital
    xs, tools = d.table("income", [round(float(v), 6) for v in np.log2(income)]), d.table("capital", [round(float(v), 6) for v in np.log2(capital)])
    actual = d.table("actual", [round(float(v), 6) for v in income])
    ys = calc("*", tools, d.now("α"))
    ends = [-8.2, 1.6]
    d.line(ends, ends, INK, "", width=1.3, dash="dot")
    d.note(-7.9, -7.9, "prediction = data", INK, xanchor="left", yanchor="bottom", xshift=22, yshift=0)
    x, k = pick(d.now("me"), xs), pick(d.now("me"), tools)
    said, was = d.now("2^side", at={"side": calc("*", k, d.now("α"))}), calc("*", k, d.start("α"))
    mine = pick(d.now("me"), actual)
    named_points(d, xs, ys, names, actual, "GDP per person: %{customdata:.3~g} times the United States", words("<b>", NAME, "</b><br>GDP per person: ", mine, "<br>prediction of the model: ", said))
    d.old_dot(x, was, (x, calc("*", k, d.now("α"))), color=BLUE)
    d.layout["xaxis"] = _ratio_axis("GDP per person in the data (U.S. = 1, ratio scale)", ends)
    d.layout["yaxis"] = _ratio_axis("GDP per person in the model (U.S. = 1, ratio scale)", ends)
    d.layout["margin"] |= {"r": 24}
    above = calc("sum", calc("above", calc("-", ys, xs), 0))
    typical = d.now("2^side", at={"side": calc("middle", calc("-", ys, xs))})
    first = words(
        *((f"In {year}, every other country is compared with this one. ",) if me == US else (
            f"In {year}, GDP per person of ", THE_NAME, " was ", _percent(mine), " percent of the American one. With the same productivity in every country, the model predicts ", _percent(said), " percent. ",
            *(() if real is None else ("The data divided by the prediction give ", calc("/", mine, said), ". This is the total factor productivity of the model. ")),
        )),
        above, f" of the {len(names)} countries lie above the dotted line. For the typical country, the prediction is ", tenth(typical), " times the actual number.",
    )  # fmt: skip
    own = real is not None and me in real.mine
    d.source = f"Capital is an estimate of the book. Venezuela is left out, because {LEFT_OUT['Venezuela']}. Data: {f'{OWN} for {the(me)}; the other countries: ' if own else ''}{PENN}, year {year}" if real is not None or year != LAST else SOURCE
    return d.finish(
        f"Can capital alone explain incomes? {len(names)} countries",
        d.story([], [], "Where do the poor countries lie, and where do the rich ones? Then move alpha to 1.", [], first),
        d.sliders(["α"]), [], "the model with the same productivity everywhere, equation (7): y* = k̄<sup>ᾱ</sup>", places=places, height=500,
    )  # fmt: skip


def capital_and_income_graph(country: str) -> Graph:
    """The production function with American productivity, and the one of another country: Figures 4.4 and 4.6."""
    d, places, wide, names = _countries(country, LAST - FIRST)
    income, capital, tfp = (d.table(i, [[round(float(v), 3) for v in row] for row in wide[i].to_numpy()]) for i in ("income", "capital", "productivity"))
    alone = d.table("alone", [[round(float(v), 3) for v in row] for row in wide["capital"].to_numpy() ** (1 / 3)])
    xs, ys = pick(CLOCK, capital), pick(CLOCK, income)
    k, y, A, same = (pick(d.now("me"), pick(CLOCK, i)) for i in (capital, income, tfp, alone))
    side = [round(2.0 * (i / 60) ** 2, 4) for i in range(61)]
    curve = [round(v ** (1 / 3), 4) for v in side]
    hover = "capital per person: %{x:.3~g}<br>GDP per person: %{y:.3~g}"
    d.line(side, curve, INK, "<b>with American productivity</b><br>" + hover, width=2.2)
    d.line(side, calc("*", curve, A), BLUE, words("<b>", NAME, "</b><br>", hover))
    named_points(d, xs, ys, names, None, hover, words("<b>", NAME, "</b><br>capital per person: ", k, "<br>GDP per person: ", y, "<br>productivity: ", A))
    d.layout["annotations"][-1] |= {"xanchor": "left", "yanchor": "top", "xshift": 11, "yshift": -4}  # the arrow comes from above
    d.arrow([k, k], [same, y], SHIFT, 1)
    d.mark(k, same, hover=words("<b>", NAME, " with American productivity</b><br>GDP per person: ", same))
    d.legend = [
        {"mark": "line", "text": "production function with American productivity", "color": INK, "show": True},
        {"mark": "line", "text": words("production function of ", THE_NAME), "color": BLUE, "show": True},
    ]  # fmt: skip
    d.layout["xaxis"] = axis("Capital per person, k (United States = 1)", range=[0, 1.95])
    d.layout["yaxis"] = axis("GDP per person, y (United States = 1)", range=[0, 2.15])
    d.layout["margin"] |= {"r": 24}
    year = pick(CLOCK, [str(t) for t in range(FIRST, LAST + 1)])
    told = words(
        "In ", year, ", ", THE_NAME, " had ", _percent(k), " percent of American capital per person. With American productivity, its GDP per person would be ", _percent(same),
        " percent of the American one. It was ", _percent(y), " percent, so its total factor productivity was ", A, ".", if_positive(calc("-", LAST - FIRST - 0.5, CLOCK), "", f" Press Play to see all years since {FIRST}."),
    )  # fmt: skip
    d.source = SOURCE
    return d.finish(
        words("Capital and productivity of ", THE_NAME), d.story([], [], "", [], told), [], [],
        "the model, equation (7): y* = Ā k̄<sup>1/3</sup>", places=places, clock={"last": LAST - FIRST, "zero": FIRST, "unit": "year", "pace": 300}, height=500,
    )  # fmt: skip


def productivity_graph(country: str) -> Graph:
    """Total factor productivity against income, year by year: Figure 4.7."""
    d, places, wide, names = _countries(country, LAST - FIRST)
    logs = {i: d.table(i, [[round(float(v), 2) for v in row] for row in np.log2(wide[i].to_numpy())]) for i in ("income", "productivity")}
    real = {i: d.table(f"level of {i}", [[round(float(v), 3) for v in row] for row in wide[i].to_numpy()]) for i in ("income", "productivity")}
    alone = d.table("alone", [[round(float(v), 3) for v in row] for row in wide["capital"].to_numpy() ** (1 / 3)])
    xs, ys = pick(CLOCK, logs["income"]), pick(CLOCK, logs["productivity"])
    y, A, same = (pick(d.now("me"), pick(CLOCK, i)) for i in (real["income"], real["productivity"], alone))
    ends = [-7.2, 1.5]
    d.line(ends, ends, INK, "", width=1.3, dash="dot")
    d.note(-6.9, -6.9, "productivity alone explains the gap", INK, xanchor="left", yanchor="bottom", xshift=24)
    named_points(d, xs, ys, names, pick(CLOCK, real["productivity"]), "productivity: %{customdata:.3~g}", words("<b>", NAME, "</b><br>GDP per person: ", y, "<br>productivity: ", A))
    d.layout["xaxis"] = _ratio_axis("GDP per person (United States = 1, ratio scale)", ends)
    d.layout["yaxis"] = _ratio_axis("Total factor productivity (United States = 1, ratio scale)", [-6.2, 1.5])
    d.layout["margin"] |= {"r": 24}
    year = pick(CLOCK, [str(t) for t in range(FIRST, LAST + 1)])
    told = words(
        "In ", year, ", GDP per person of ", THE_NAME, " was ", y, " times the American one. This is the product of two factors: ", same, " from capital per person, and ", A, " from productivity.",
        if_positive(calc("-", LAST - FIRST - 0.5, CLOCK), "", f" Press Play to see all years since {FIRST}."),
    )  # fmt: skip
    d.source = SOURCE
    return d.finish(
        f"Productivity and income in {len(names)} countries", d.story([], [], "", [], told), [], [], "measured so that the model fits exactly, equation (8): Ā = y* / k̄<sup>1/3</sup>",
        places=places, clock={"last": LAST - FIRST, "zero": FIRST, "unit": "year", "pace": 300}, height=500,
    )  # fmt: skip


__all__ = ["capital_and_income_graph", "predicted_income_graph", "productivity_graph", "relative_income"]
