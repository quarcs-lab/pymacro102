"""Real countries beside the models of growth: Chapter 3, Chapter 6, and Appendix F."""

from __future__ import annotations

import numpy as np
import pandas as pd

from pymacro102._data import LEFT_OUT, PENN, data
from pymacro102._facts import OWN, Fact, Real, across, find, listed, world
from pymacro102._live import NAME, THE_NAME, Graph, calc, if_positive, pick, words
from pymacro102._look import INK, axis
from pymacro102._say import tenth
from pymacro102._words import capital, clean, show, the
from pymacro102.models.realdata import cloud, moves_by, named_points
from pymacro102.models.truedata import fitted, path_beside_data

US = "United States"
RECENT, END = 1990, 2023
SHARES = 1 / 3  # physical and human capital, Appendix F
NATIONAL = "GDP per person is in US dollars of 2021, in national prices. These are right for the growth of one country over the years. To compare countries in one year, use PPPs instead."
SCHOOLING = "World Bank, World Development Indicators (secondary schooling), CC BY 4.0"


# GDP per person over the years -------------------------------------------------------------------------------


def income_columns(real: Real) -> tuple[str, ...]:
    """Real GDP and population in national prices. A student with only one column brings GDP per person."""
    if real.has("real_gdp", "population"):
        return "real_gdp", "population"
    if real.has("gdp_per_person"):
        return ("gdp_per_person",)
    raise ValueError("This needs GDP per person over the years, so your table needs the columns real_gdp (millions) and population (millions of people), or the column gdp_per_person.")


def income_per_person(real: Real) -> pd.Series:
    """GDP per person in thousands, with the year as the index."""
    columns = income_columns(real)
    if not (real.country in real.mine and set(columns) <= set(real.own)):
        real.comparable("gdp_per_person")  # its dollars of 2021 also need the prices of that year
    t = real.values(*columns)
    if len(t) < 2:
        raise ValueError(f"Growth needs two years with data, and there is only one for {the(real.country)}. Choose other years with start= and end=.")
    if (t <= 0).any(axis=None):
        raise ValueError(f"GDP and population have to be above zero in every year, and the data of {the(real.country)} have a zero or a number below it.")
    return t.real_gdp / t.population / 1000 if len(columns) == 2 else t.gdp_per_person / 1000


def rate(first: float, last: float, years: int) -> float:
    """The constant growth rate that leads from the first number to the last one, as a fraction."""
    return (last / first) ** (1 / years) - 1


def growth_numbers(real: Real) -> dict[str, Fact]:
    """The first income of a country, and its average growth rate."""
    t, columns = income_per_person(real), income_columns(real)
    begin, end = int(t.index[0]), int(t.index[-1])
    unit = "in thousands of US dollars of 2021" if real.source(*columns) != OWN else "in thousands"
    return {
        "g": real.fact(rate(t.iloc[0], t.iloc[-1], end - begin), f"the average (compound) growth rate of GDP per person, {begin} to {end}", (begin, end), *columns),
        "y": real.fact(t.iloc[0], f"the GDP per person of {begin}, {unit}", [begin], *columns),
    }


def all_years(t: pd.Series) -> tuple[list[int], list[float | None]]:
    """The years without a gap, and None in the years without data."""
    years = list(range(int(t.index[0]), int(t.index[-1]) + 1))
    return years, [None if pd.isna(v) else float(v) for v in t.reindex(years)]


def farthest(t: pd.Series, line: np.ndarray) -> str:
    """The year in which the data are farthest from a line, in words."""
    gap = 100 * (t.to_numpy() / line - 1)
    k = int(np.abs(gap).argmax())
    if abs(gap[k]) < 0.5:
        return "The data stay on this line in every year."
    return f"The data are farthest from this line in {t.index[k]}, {show(round(abs(gap[k]), 1))} percent {'above' if gap[k] > 0 else 'below'} it."


def growth_beside_data(model) -> Graph:
    """Constant growth beside the income of a real country. Both start and end at the same place, so the difference is in between."""
    real = model.true.real
    t = income_per_person(real)
    years, values = all_years(t)
    begin, end, where = years[0], years[-1], the(real.country)
    g = rate(t.iloc[0], t.iloc[-1], end - begin)
    line = t.iloc[0] * (1 + g) ** (t.index.to_numpy() - begin)
    own = real.source(*income_columns(real)) == OWN
    unit = "" if own else " thousand dollars"
    first = words(
        f"From {begin} to {end}, GDP per person of {where} went from {show(round(t.iloc[0], 2))} to {show(round(t.iloc[-1], 2))}{unit}. "
        f"This is an average {'growth' if g >= 0 else 'fall'} of {show(round(abs(100 * g), 2))} percent a year. With this rate in every year, income is a smooth line between the first year and the last one. {farthest(t, line)}"
    )
    return path_beside_data(
        model, "y", years, values, title=f"GDP per person of {where}, {begin} to {end}", said="income per person", axis_title="GDP per person (thousands)" if own else "GDP per person (thousand US dollars)",
        first=first, still="Add one percentage point to g. Where does the black line end then? Turn on the ratio scale: a straight line is constant growth.", ratio="offer",
        note="" if own else NATIONAL,
    )  # fmt: skip


# The two models with ideas ------------------------------------------------------------------------------------


def ideas_beside_data(model) -> Graph:
    """The Solow and the Romer model from the income of a real country on, beside this income."""
    real = model.true.real
    t = income_per_person(real)
    years, values = all_years(t)
    begin, end, where = years[0], years[-1], the(real.country)
    first_one = model if model._before is None else model._before
    scale = float(t.iloc[0]) / first_one["y"]
    g, said = 100 * rate(t.iloc[0], t.iloc[-1], end - begin), 100 * first_one["g_y*"]
    n = 100 * first_one["n"]
    own = real.source(*income_columns(real)) == OWN
    first = words(
        f"From {begin} to {end}, GDP per person of {where} {'grew' if g >= 0 else 'fell'} by {show(round(abs(g), 2))} percent a year. "
        f"With the numbers of the data, the model grows by {show(round(said, 2))} percent a year on its balanced growth path, because the population {'grew' if n >= 0 else 'fell'} by {show(round(abs(n), 2))} percent a year. "
        "But this model has only its own ideas. Real countries use the ideas of the whole world, so also a line close to the data is no proof of the model."
    )  # fmt: skip
    made = path_beside_data(
        model, "y", years, values, title=f"GDP per person of {where} beside the model with ideas, {begin} to {end}", said="output per person", axis_title="GDP per person (thousands)" if own else "GDP per person (thousand US dollars)",
        first=first, still="Move n, and then s. Which one changes the slope of the black line, and which one only its level in the long run?", ratio="on", scale=scale,
        note=f"With the numbers of the data, the model starts at the income of {begin}." + ("" if own else f" {NATIONAL}"),
    )  # fmt: skip
    changed = made._scene.moved("any")
    made._picture.sliders = [i for i in made._picture.sliders if i["letter"] not in "NAK" or i["letter"] in changed]  # the start of the model is the one of the data
    return made


def constant_growth_graph(country: str) -> Graph:
    """GDP per person of a real country on a ratio scale, beside a line with constant growth, as the Romer model has it in the long run."""
    t = world()
    t = t[~t.country.isin(LEFT_OUT)].dropna(subset=["real_gdp", "population"])
    wide = (t.real_gdp / t.population / 1000).to_frame("y").assign(country=t.country, year=t.year).pivot(index="year", columns="country", values="y")
    wide = wide.dropna(axis=1)
    names, years = list(wide.columns), [int(i) for i in wide.index]
    begin, end, half = years[0], years[-1], (years[0] + years[-1]) // 2 + 1
    me = find(country, world(), names, f" from {begin} to {end}")
    d, places = cloud(me, names, {}, None)
    here, logs = d.now("me"), np.log2(wide)

    def row(name: str, values: list) -> dict:
        return pick(here, d.table(name, values))

    slopes = {i: fitted(years, logs[i]) for i in names}
    lines = pd.DataFrame({i: slopes[i][1] + slopes[i][0] * np.array(years) for i in names}, index=years)
    gaps = 100 * (2 ** (logs - lines) - 1)
    far = gaps.abs().idxmax()
    d.line(years, row("line", [[round(float(v), 4) for v in lines[i]] for i in names]), INK, "%{x}<br>trend with one growth rate", width=2, dash="dash")
    d.data.append({"type": "scatter", "mode": "lines", "x": years, "y": row("logs", [[round(float(v), 4) for v in logs[i]] for i in names]), "customdata": row("levels", [[clean(float(f"{v:.4g}")) for v in wide[i]] for i in names]),
                   "line": {"color": "#1565c0", "width": 3}, "hovertemplate": words("<b>", NAME, "</b>, %{x}<br>GDP per person: %{customdata:,.3~g} thousand dollars<extra></extra>")})  # fmt: skip
    d.legend = [{"mark": "line", "text": words("GDP per person of ", THE_NAME), "color": "#1565c0", "show": True}, {"mark": "dash", "text": "a trend with one growth rate", "color": INK, "show": True}]
    low, high = (row(k, [round(float(v), 3) for v in values]) for k, values in (("low", np.minimum(logs.min(), lines.min()) - 0.4), ("high", np.maximum(logs.max(), lines.max()) + 0.4)))
    ticks = [2.0**i * j for i in range(-3, 9) for j in (1, 1.5)]
    d.layout["xaxis"] = axis("Year", range=[begin, end])
    d.layout["yaxis"] = axis("GDP per person (thousand US dollars)", range=[low, high], tickvals=[round(float(np.log2(i)), 5) for i in ticks], ticktext=[f"{i:g}" for i in ticks], zeroline=False)
    d.layout["margin"] |= {"r": 24}

    def pace(a: int, b: int) -> dict:
        return row(f"pace {a}", [round(100 * rate(wide.loc[a, i], wide.loc[b, i], b - a), 4) for i in names])

    average = row("average", [round(100 * (2 ** slopes[i][0] - 1), 4) for i in names])
    most = row("most", [round(float(gaps.loc[far[i], i]), 4) for i in names])
    when_ = row("when", [str(far[i]) for i in names])
    first = words(
        f"The dashed line describes {begin} to {end} with one growth rate. For ", THE_NAME, ", GDP per person ", moves_by(average, unit=" percent a year"), " on this line. The data are farthest from it in ", when_, ", ", tenth(calc("size", most)), " percent ", if_positive(most, "above", "below"), " the line. ",
        f"From {begin} to {half}, GDP per person ", moves_by(pace(begin, half), unit=" percent a year"), f", and from {half} to {end}, it ", moves_by(pace(half, end), unit=" percent a year"), ".",
    )  # fmt: skip
    d.source = f"The line is the least squares line of the logarithm. A line close to the data shows that growth was steady. It does not show that ideas are the reason. {NATIONAL} Data: {PENN}"
    return d.finish(
        words("Does ", THE_NAME, " grow at a constant rate?"), d.story([], [], "The Romer model has a straight line in the long run. Compare the United States, Japan, and China: which one is closest to a straight line?", [], first), [], [],
        "the Romer model on its balanced growth path: g<sub>y</sub>* = γ n̄, the same in every year", places=places, height=460,
    )  # fmt: skip


# Human capital, Appendix F -------------------------------------------------------------------------------------


def schooling_of(country: str, start: int | None, end: int | None) -> tuple[pd.Series | None, tuple[int, int]]:
    """The row of a country in the table of schooling, from the period that shares most years with the ones of the student."""
    t = data("schooling")
    a, b = RECENT if start is None else start, END if end is None else end
    periods = sorted({(int(i), int(j)) for i, j in zip(t.first_year, t.last_year, strict=True)})
    period = max(periods, key=lambda p: (min(b, p[1]) - max(a, p[0]), p[0]))
    one = t[(t.country == country) & (t.first_year == period[0])].dropna(subset=["schooling"])
    return (None if one.empty else one.iloc[0]), period


def explained(y: pd.Series, *causes: pd.Series) -> float:
    """R²: the share of the variation of y that a linear regression describes."""
    X = np.column_stack([np.ones(len(y)), *causes])
    left = y - X @ np.linalg.lstsq(X, y, rcond=None)[0]
    return 1 - float((left**2).sum() / ((y - y.mean()) ** 2).sum())


def human_capital_graph(country: str | None, real: Real | None = None, alpha: float = SHARES, beta: float = SHARES, more: float = 0.05) -> Graph:
    """The steady state with human capital beside the income of many countries. With beta at zero, it is the Solow model."""
    table = real.table if real else world()
    needs = ("investment_rate", "population", "gdp_per_person")
    if real and not real.has(*needs):
        raise ValueError(f"This graph compares {real.country} with other countries, so your table needs the columns {listed([*needs])}.")
    start, end = (RECENT, END) if real is None else real.window(*needs, first=RECENT, last=END)
    if end - start < 10:
        raise ValueError("A steady state is about the long run, so this graph needs at least 10 years between start and end.")
    me = find(country or (real.country if real else "Bolivia"), table)
    _, period = schooling_of(me, start, end)
    school = data("schooling")
    school = school[(school.first_year == period[0])].dropna(subset=["schooling"]).set_index("country")
    t = across(table, start, end, {"s": ("investment_rate", "mean"), "n": ("population", "growth"), "y": ("gdp_per_person", "last")}, keep=(me,))
    t = t.join(school[["schooling", "oil"]], how="inner")
    if me in t.index and t.oil[me]:
        raise ValueError(f"{capital(the(me))} is left out of this graph, because most of its GDP comes from oil in the ground, and not from capital and work.")
    t = t[~t.oil.astype(bool) & (t.s > 0) & (t.s <= 100) & (t.n / 100 + more > 0.005)]
    if US not in t.index:
        raise ValueError(f"The data of the United States are not complete from {start} to {end}, and this graph compares every country with them.")
    names = list(t.index)
    find(me, table, names, f" from {start} to {end}, with the schooling of {period[0]} to {period[1]}")
    d, places = cloud(me, names, {"α": alpha, "β": beta}, None)
    d.meaning = d.meaning | {"α": "share of physical capital in income", "β": "share of human capital in income"}
    d.model.arguments = {"α": "alpha", "β": "beta"}
    d.model.shown, d.model.reach, d.model.parts = {"α": (r"\alpha", "α"), "β": (r"\beta", "β")}, {"α": (0.2, 0.45), "β": (0.0, 0.39)}, ()
    d.model.positive = ()
    us = t.loc[US]
    logs = {"k": np.log2(t.s / us.s), "h": np.log2(t.schooling / us.schooling), "n": np.log2((t.n / 100 + more) / (us.n / 100 + more)), "y": np.log2(t.y / us.y)}
    k, h, n, y = (d.table(f"log {i}", [clean(round(float(v), 4)) for v in logs[i]]) for i in "khny")
    a, b = d.now("α"), d.now("β")
    said = calc("/", calc("-", calc("+", calc("*", k, a), calc("*", h, b)), calc("*", n, calc("+", a, b))), calc("-", calc("-", 1, a), b))
    d.shift = ["α", "β"]
    ends = [-6.5, 1.6]
    d.line(ends, ends, INK, "", width=1.3, dash="dot")
    d.note(-6.2, -6.2, "the model and the data agree", INK, xanchor="left", yanchor="bottom", xshift=26)
    levels = d.table("income", [clean(float(f"{v:.4g}")) for v in t.y / us.y])
    model_ = d.now("2^side", at={"side": pick(d.now("me"), said)})
    mine = [pick(d.now("me"), i) for i in (levels, d.table("invest", [round(float(v), 2) for v in t.s]), d.table("school", [round(float(v), 2) for v in t.schooling]), d.table("people", [round(float(v), 3) for v in t.n]))]
    named_points(d, said, y, names, levels, "the data: %{customdata:.3~g} times the United States",
                 words("<b>", NAME, "</b><br>the model: ", model_, " times the United States<br>the data: ", mine[0], " times the United States<br>investment: ", tenth(mine[1]), " percent of GDP<br>secondary school: ", tenth(mine[2]), " percent of the people of working age<br>population growth: ", tenth(mine[3]), " percent a year"))  # fmt: skip
    labels = ["1/64", "1/32", "1/16", "1/8", "1/4", "1/2", "1", "2"]
    for one, title in (("xaxis", "Output per person in the model (United States = 1, ratio scale)"), ("yaxis", f"GDP per person in {end} (United States = 1, ratio scale)")):
        d.layout[one] = axis(title, range=ends, tickvals=list(range(-6, 2)), ticktext=labels, zeroline=False)
    d.layout["margin"] |= {"r": 24}
    without, with_ = (round(100 * explained(logs["y"], *(logs[i] for i in causes))) for causes in ("kn", "knh"))
    typical = d.now("2^side", at={"side": calc("middle", calc("size", calc("-", said, y)))})
    first = words(
        if_positive(calc("-", 0.5, calc("size", calc("-", d.now("me"), names.index(US)))), "Every other country is compared with this one. ", words(
            "With these shares, the model predicts ", model_, " times the output per person of the United States for ", THE_NAME, ". In the data, it is ", mine[0], " times. ")),
        "For the typical country, the prediction and the data differ by a factor of ", typical, ". ",
        f"Among these {len(names)} countries, investment and population growth together go with {without} percent of the differences in log income. With schooling, it is {with_} percent. This is a correlation: rich countries can also afford more schooling.",
    )  # fmt: skip
    d.source = (
        f"Investment is the average of {start} to {end}, and population growth the average rate between the two years. Schooling is the average share of the people of working age who were in secondary school, {period[0]} to {period[1]}. n + g + d is population growth plus {show(more)}. "
        f"The two percentages are the R² of regressions in logs without fixed shares. Oil producers, countries with fewer than 1 million people, and Venezuela are left out. Data: {f'{OWN} for {the(me)}; the other countries: ' if real and me in real.mine else ''}{PENN}; {SCHOOLING}"
    )
    return d.finish(
        f"Does human capital help to explain incomes? {len(names)} countries",
        d.story([], [], "Move beta to zero: this is the model without human capital. Do the points come closer to the dotted line, or do they move away from it?", [], first), d.sliders(["α", "β"]), [],
        "the model with the same technology everywhere: ŷ* = [ s̄<sub>K</sub><sup>α</sup> s̄<sub>H</sub><sup>β</sup> / (n̄ + ḡ + d̄)<sup>α + β</sup> ]<sup>1 / (1 − α − β)</sup>", places=places, height=510,
    )  # fmt: skip


__all__ = ["SCHOOLING", "constant_growth_graph", "growth_beside_data", "growth_numbers", "human_capital_graph", "ideas_beside_data", "income_columns", "schooling_of"]
