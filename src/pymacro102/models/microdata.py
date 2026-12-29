"""Consumption, investment, and the price of a share beside true data: Chapters 16 and 17."""

from __future__ import annotations

import numpy as np
import pandas as pd

from pymacro102._data import LEFT_OUT, source_of
from pymacro102._draw import Drawing
from pymacro102._facts import LARGE, OWN, Fact, Real, across, find, listed, span, world
from pymacro102._live import NAME, THE_NAME, Graph, calc, if_positive, pick, words
from pymacro102._look import GRAY, INK, axis
from pymacro102._say import tenth
from pymacro102._words import capital, clean, show, the
from pymacro102.models.realdata import cloud, moves_by, named_points
from pymacro102.models.truedata import gdp_inflation, growth_columns, numbers, path_beside_data, real_gdp

PERIOD = 10  # years: how long each of the two periods of the model of consumption is, when true data set its numbers
FIRST, LAST = 2000, 2022  # the graph of many countries: most of the saving rates begin before, and some end after


def signed(x: float, digits: int = 1) -> str:
    return show(round(x, digits)).replace("-", "−")


def unbroken(t: pd.DataFrame, least: int, columns: tuple[str, ...], real: Real) -> pd.DataFrame:
    """The last years without a gap."""
    years = np.asarray(t.index)
    t = t[years >= max([years[0], *(years[1:][np.diff(years) > 1])])]
    if len(t) < least:
        raise real.gaps(columns, len(t), least)
    return t


def real_rate(real: Real, prices: str, years: tuple[int, int] | None = None) -> pd.Series | None:
    """The real short-term interest rate of each year in percent, after the fact: with the inflation that came. None without enough data.

    years: the first and the last year of the other numbers of the model, so that all of them come from the same time.
    """
    if not real.has("short_rate", prices):
        return None
    t = real.rows.dropna(subset=["short_rate", prices]).set_index("year")
    t = t.loc[years[0] : years[1]] if years else t
    if len(t) < (1 if real.own else 5) and not (real.start is not None and real.end is not None and len(t) == real.end - real.start + 1):
        return None
    prices_ = gdp_inflation(real, t)[0] if prices == "deflator_inflation" else t[prices]
    return 100 * ((1 + t.short_rate / 100) / (1 + prices_ / 100) - 1)


def years_of(t: object) -> str:
    """1995 to 2023, and the number of years when some are missing"""
    years = [int(y) for y in t]
    holes = years[-1] - years[0] + 1 - len(years)
    return span((years[0], years[-1])) + (f" ({len(years)} years with data)" if holes else "")


# Consumption ----------------------------------------------------------------------------------------------------


def income_growth(real: Real) -> tuple[float, tuple[int, int]] | None:
    """The growth rate of real GDP per person, as a fraction."""
    if not real.has("real_gdp", "population"):
        return None
    t = real.values("real_gdp", "population", least=2)
    person, years = t.real_gdp / t.population, (int(t.index[0]), int(t.index[-1]))
    if years[0] == years[1]:
        raise ValueError("A growth rate needs two years with data.")
    return float((person.iloc[-1] / person.iloc[0]) ** (1 / (years[1] - years[0])) - 1), years


def household_numbers(real: Real, y_today: float) -> dict[str, Fact | None]:
    """Income in the future, from the growth of the past, and the real interest rate, both over the ten years between the two periods."""
    grown = income_growth(real)
    rate = real_rate(real, "inflation", grown[1] if grown else None)
    facts: dict[str, Fact | None] = {"y_future": None, "R": None}
    if grown is not None:
        g, years = grown
        facts["y_future"] = real.fact(y_today * (1 + g) ** PERIOD, f"the income of today after {PERIOD} years of growth at {signed(100 * g, 2)} percent a year, the average for real GDP per person from {years[0]} to {years[1]}", years, "real_gdp", "population")
    if rate is not None:
        mean = float(rate.mean())
        facts["R"] = real.fact((1 + mean / 100) ** PERIOD - 1, f"the real interest rate over {PERIOD} years, at {signed(mean, 2)} percent a year, the average short-term rate after inflation, {years_of(rate.index)}", rate.index, "short_rate", "inflation")
    return facts


def saving_graph(model, country: str | None) -> Graph:
    """Do households save less where income grows faster? One point for each country with data, and the line of the model."""
    real = model.true.real if model.true is not None else None
    if real is not None and not (real.start or real.end or real.own):
        real = None  # the usual years of this graph
    table = real.table if real else world()
    needs = ("household_saving", "real_gdp", "population")
    if real and not real.has(*needs):
        raise ValueError(f"This graph compares {real.country} with other countries, so your table needs the columns {listed([*needs])}.")
    start, end = (FIRST, LAST) if real is None else real.window(*needs, first=FIRST, last=LAST + 1)
    if end - start < 5:
        raise ValueError("Averages of a few years say little about growth, so this graph needs at least 5 years between start and end.")
    mine = tuple(real.mine) if real else ()
    t = across(table, start, end, {"s": ("household_saving", "mean"), "y": ("real_gdp", "growth"), "n": ("population", "growth")}, keep=mine)
    t["g"] = 100 * ((1 + t.y / 100) / (1 + t.n / 100) - 1)
    names = list(t.index)
    own = model.true.country if model.true is not None else None
    if len(names) < 10:
        raise ValueError(f"Too few countries have a saving rate of households in every year from {start} to {end}. Choose other years with start= and end=.")
    lost = country is None and own is not None and own not in names
    me = find("Japan" if country is None and (own is None or lost) else country or own, table, names, f" (the saving of households in the years {start} to {end})")
    rates = table[(table.year >= start) & (table.year <= end) & table.country.isin(names)]
    rate = float((100 * ((1 + rates.short_rate / 100) / (1 + rates.inflation / 100) - 1)).groupby(rates.country).mean().mean())
    d, places = cloud(me, names, {"R": round(rate / 100, 3), "β": model._numbers.get("β", 1.0)}, None)
    d.model.shown = {"β": (r"\beta", "β")}
    d.model.arguments = {"β": "beta"}
    d.model.reach = {"R": (-0.02, 0.08), "β": (0.5, 1.5)}
    d.meaning = d.meaning | {"R": "real interest rate a year", "β": "weight of the future"}
    xs, ys = d.table("growth", numbers(t.g)), d.table("saving", numbers(t.s))
    low, high = min(0.0, float(np.floor(t.g.min()))), float(np.ceil(t.g.max() + 0.5))
    ends = [clean(low + (high - low) * k / 20) for k in range(21)]
    line = [f"100 × (1 − (1 + ({1 + x / 100:.5f} / (1 + R))^{PERIOD}) / (1 + β))" for x in ends]
    now, was = ([one(i) for i in line] for one in (d.now, d.start))
    d.shift = ["R", "β"]
    d.old(ends, was, now, INK, "", visible=True)
    d.line(ends, now, INK, "")
    x, y = pick(d.now("me"), xs), pick(d.now("me"), ys)
    named_points(d, xs, ys, names, None, "income growth: %{x:.1f} percent a year<br>saving: %{y:.1f} percent of income",
                 words("<b>", NAME, "</b><br>income growth: ", tenth(x), " percent a year<br>saving: ", tenth(y), " percent of income"))  # fmt: skip
    bottom, top = -25.0, float(np.ceil(1.1 * t.s.max() / 5) * 5)
    d.layout["xaxis"] = axis("Growth of GDP per person (percent a year)", range=[low, high], zeroline=False)
    d.layout["yaxis"] = axis("Saving of households (percent of income)", range=[bottom, top], zerolinewidth=1.6)
    d.layout["margin"] |= {"r": 24}
    d.legend = [{"mark": "line", "text": "the model", "color": INK, "show": True}, {"mark": "point", "text": "the data, one point for each country", "color": GRAY, "show": True}]
    here = calc("*", calc("-", 1, calc("/", calc("+", 1, _grown(d, x)), d.now("1 + β"))), 100)
    with_all = float(t.g.corr(t.s))
    far = str((t.g - t.g.mean()).abs().idxmax())
    without = float(t.drop(index=far).g.corr(t.drop(index=far).s))
    turns = f"The correlation of the {len(names)} points is {signed(with_all, 2)}, but it hangs on one country: without {the(far)}, it is {signed(without, 2)}." if abs(with_all - without) > 0.2 else f"The correlation of the {len(names)} points is {signed(with_all, 2)}."
    shows = "The data do not show this pattern." if min(-with_all, -without) < 0.3 else "The points fall too, but this alone does not show that growth is the reason."
    begin = f"{_why_not(table, own, start, end)} The graph begins with Japan. " if lost else ""
    first = words(
        f"{begin}In the model, households save less when they expect their income to grow faster, so the line falls. {shows} {turns} "
        f"From {start} to {end}, the income of ", THE_NAME, " ", moves_by(x, unit=" percent a year"), ", and its households ", if_positive(y, words("saved ", tenth(y), " percent of their income"), words("spent ", tenth(calc("size", y)), " percent more than their income")),
        ". The model says ", if_positive(here, tenth(here), words("−", tenth(calc("size", here)))), " percent.",
    )  # fmt: skip
    data_ = f"{OWN} for {the(own)}; the other countries: " if real and real.mine else ""
    d.source = (
        f"Two periods of {PERIOD} years, no wealth at the start, and an income that grows as in the past. R begins at the average of these countries, the short-term interest rate after inflation. Saving is net, as a share of disposable income. "
        f"It is an average of {start} to {end}. The people of a country are not one household: age, pensions, and risk count too. Countries with complete data, without Venezuela, because {LEFT_OUT['Venezuela']}. "
        f"Data: {data_}{'; '.join(dict.fromkeys(source_of(c, 'Germany', table) for c in (*needs, 'short_rate', 'inflation')))}"
    )
    return d.finish(
        f"Growth of income and saving of households in {len(names)} countries",
        d.story([], [], "Move beta: the line goes up or down. Can it also become as flat as the points?", [], first),
        d.sliders(["R", "β"]), [], f"the model: saving = 1 − (1 + ((1 + g)/(1 + R))<sup>{PERIOD}</sup>) / (1 + β)", places=places, height=480,
    )  # fmt: skip


def _why_not(table: pd.DataFrame, country: str, start: int, end: int) -> str:
    """Why a country has no point in this graph."""
    where = the(country)
    t = table[(table.country == country) & (table.year >= start) & (table.year <= end)]
    if country in LEFT_OUT:
        return f"{capital(where)} is left out here, because {LEFT_OUT[country]}."
    if table[table.country == country].household_saving.isna().all():
        return f"The data say nothing about the saving of households in {where}."
    if t.household_saving.notna().sum() < 0.9 * (end - start + 1):
        return f"The data on the saving of households in {where} are not complete for {start} to {end}."
    people = t.population.dropna()
    if len(people) and people.iloc[-1] < LARGE:
        return f"{capital(where)} has fewer than 1 million people, and this graph leaves such small countries out."
    return f"The data of {where} are not complete for {start} to {end}."


def _grown(d, x: object) -> dict:
    """((1 + g)/(1 + R))^10 for the country with the name."""
    one = calc("/", calc("+", 1, calc("*", x, 0.01)), d.now("1 + R"))
    square = calc("*", one, one)
    fourth = calc("*", square, square)
    return calc("*", calc("*", fourth, fourth), square)


# Investment -----------------------------------------------------------------------------------------------------


def firm_numbers(real: Real) -> tuple[dict[str, Fact | None], str]:
    """The real interest rate for a firm, its tax rate, and the growth rate of capital. The note says when a rate below zero had to stay out."""
    facts: dict[str, Fact | None] = {"R": None, "τ": None, "g_K": None}
    note = ""
    if real.has("real_capital"):
        found = real.growth("real_capital")
        facts["g_K"] = Fact(found / 100, found.what, found.years, found.count, found.columns, found.source)
    years = facts["g_K"].years if facts["g_K"] is not None else None
    rate = real_rate(real, "deflator_inflation", years)
    if rate is not None:
        mean = float(rate.mean())
        if mean >= 0.01:
            facts["R"] = real.fact(mean / 100, f"the average short-term interest rate after inflation of the GDP deflator, {years_of(rate.index)}", rate.index, "short_rate", "deflator_inflation")
        else:
            note = f"The average short-term interest rate after inflation was {signed(mean, 2)} percent, {years_of(rate.index)}. This model needs a rate above zero, so R is not taken from this rate."
        note = " ".join(i for i in (note, gdp_inflation(real, real.rows.set_index("year"))[1]) if i)
    taxed = real.rows.dropna(subset=["corporate_tax"]) if real.has("corporate_tax") else real.rows.iloc[:0]
    if len(taxed := taxed[taxed.year.between(*years)] if years else taxed):
        facts["τ"] = real.fact(taxed.corporate_tax.mean() / 100, f"the average corporate tax rate of the central government, {years_of(taxed.year)}", taxed.year, "corporate_tax")
    return facts, note


def cost_years(real: Real) -> pd.DataFrame:
    """Investment, the real interest rate, and the tax rate of each year, for the last years without a gap."""
    if not real.has("investment", "short_rate", "deflator_inflation"):
        raise ValueError("This graph needs the columns investment, short_rate, and deflator_inflation in your table.")
    columns = ["investment", "short_rate", "deflator_inflation"]
    if real.has("corporate_tax") and real.rows.corporate_tax.notna().any():
        columns.append("corporate_tax")
    t = unbroken(real.values(*columns, least=6), 6, tuple(columns), real)
    return t.assign(R=100 * ((1 + t.short_rate / 100) / (1 + gdp_inflation(real, t)[0] / 100) - 1))


def cost_beside_data(model) -> Graph:
    """The user cost of the model with the numbers of each year, beside the investment rate."""
    real = model.true.real
    t = cost_years(real)
    first, last, where = int(t.index[0]), int(t.index[-1]), the(real.country)
    taxed = "corporate_tax" in t
    R, tax = [round(v / 100, 6) for v in t.R], [round(v / 100, 6) for v in t.corporate_tax] if taxed else None

    def cost(k: int) -> str:
        if taxed:
            return f"100 × ({R[k]:.6f} + d − g_pk) / (1 − {tax[k]:.6f})"
        return f"100 × ({R[k]:.6f} + d − g_pk)" + (" / (1 − τ)" if "τ" in model._numbers else "")

    keep = 1 - t.corporate_tax / 100 if taxed else 1 - model._numbers.get("τ", 0.0)
    begin = model._before or model
    user = 100 * (t.R / 100 + begin["d"] - begin["g_pk"]) / keep
    r = float(np.corrcoef(user, t.investment)[0, 1]) if user.std() > 1e-9 and t.investment.std() > 1e-9 else 0.0
    said = "This is the sign that the model expects, but it does not show that the cost is the reason." if r < -0.3 else "The model expects a negative number: other reasons to invest, such as the demand for the products of firms, change in the same years." if r > 0.3 else "The link is weak. Other reasons to invest, such as the demand for the products of firms, change in the same years."
    d = Drawing(model)
    costs = [d.now(cost(k)) for k in range(len(t))]  # they move with the sliders
    least, most = calc("min", costs), calc("max", costs)
    told = words(
        f"From {first} to {last}, investment in {where} was {signed(t.investment.mean())} percent of GDP on average. With the interest rate{', the inflation, and the tax rate' if taxed else ' and the inflation'} of each year, "
        "the user cost of the model lies between ", tenth(least), " and ", tenth(most), f" percent of the price of capital. The model says that firms invest less when this cost is high. The correlation of the two lines is {signed(r, 2)}. {said}",
        if_positive(least, "", " A user cost below zero has no meaning in the model: inflation was then much higher than the interest rate."),
    )  # fmt: skip
    return path_beside_data(
        model, cost, [int(y) for y in t.index], t.investment, title=f"Investment and the user cost of capital in {where}, {first} to {last}", said="user cost of capital", axis_title="Percent", unit=" percent",
        low=0 if user.min() > 0 else None, first=told, still="Move d, the depreciation rate. Does it change when the cost rises and falls, or only how high it is?",
        names=("user cost of the model (percent of the price of capital)", "investment (percent of GDP)"),
        more=(([round(v, 2) for v in t.R], GRAY, "dot", "real short-term interest rate"),),
        note=f"The black line takes the interest rate after inflation{' and the tax rate' if taxed else ''} of each year from the data, and d and gpk from the model. Firms pay more than this short-term rate, because their loans have a risk.",
    )  # fmt: skip


# The price of a share ---------------------------------------------------------------------------------------------


def share_years(real: Real) -> pd.DataFrame:
    """Real GDP, and real share prices where they exist, both with the first year = 100. The years without a gap."""
    if real.has("growth") and real.own:
        rates = real.values("growth", least=2).growth
        gdp = pd.Series(100 * np.cumprod([1.0, *(1 + rates.iloc[1:] / 100)]), index=rates.index)
    else:
        whole = real_gdp(real.table, real.country)
        gdp = whole[(whole.index >= (real.since if real.start is None else real.start)) & (whole.index <= (9999 if real.end is None else real.end))]
    t = pd.DataFrame({"gdp": gdp})
    prices = real.rows.dropna(subset=["share_prices"]).set_index("year").share_prices if real.has("share_prices") else pd.Series(dtype=float)
    if len(prices) >= 2:
        t = t.join(prices.rename("prices"), how="inner")
    if len(t) < 2:
        raise ValueError(f"The data have too few years for the growth of real GDP of {the(real.country)}. Choose other years with start= and end=.")
    t = unbroken(t, 2, ("growth", *(["share_prices"] if "prices" in t else [])), real)
    return 100 * t / t.iloc[0]


def share_numbers(real: Real) -> tuple[dict[str, Fact | None], str]:
    """The growth rate of the dividend: nobody measures it for a whole country, so real GDP stands in its place."""
    t = share_years(real)
    first, last = int(t.index[0]), int(t.index[-1])
    g = float((t.gdp.iloc[-1] / 100) ** (1 / (last - first)) - 1)
    columns = ("growth",) if real.own and real.has("growth") else growth_columns(real.table, real.country, first)
    facts = {"g": Fact(g, f"the average (compound) growth rate of real GDP, {first} to {last}, in the place of dividends", (first, last), 2, columns, real.source(*columns))}
    rate = real_rate(real, "inflation", (first, last))
    note = ""
    if rate is not None:
        mean = float(rate.mean())
        note = f"The average short-term interest rate after inflation was {signed(mean, 2)} percent, {years_of(rate.index)}. Owners of shares ask for a higher return, because a share has more risk, so R is not taken from this rate."
    return facts, note


def shares_beside_data(model) -> Graph:
    """Real share prices, real GDP, and the price of the model when its dividend grows as fast as GDP."""
    real = model.true.real
    t = share_years(real)
    if "prices" not in t or len(t) < 6:
        real.values("share_prices", least=6)
        raise ValueError(f"The data have too few years with share prices of {the(real.country)}. Choose other years with start= and end=.")
    first, last, where = int(t.index[0]), int(t.index[-1]), the(real.country)
    n = last - first
    rate = 100 * ((t.prices.iloc[-1] / 100) ** (1 / n) - 1)
    grown = 100 * ((t.gdp.iloc[-1] / 100) ** (1 / n) - 1)

    def by(x: float) -> str:
        return f"{'rose' if x >= 0 else 'fell'} by {show(round(abs(x), 1))} percent a year"

    told = (
        f"From {first} to {last}, real share prices in {where} {by(rate)}, and real GDP {by(grown)}. In the model, the price grows as fast as the dividend as long as R and g stay the same. "
        f"So the ups and downs of the blue line are changes in what the model holds constant: the dividends that people expect, and the return that they ask for. These data have no dividends, so they do not show what the owners of shares earned."
    )  # fmt: skip
    return path_beside_data(
        model, lambda k: f"100 × (1 + g)^{k}", [int(y) for y in t.index], t.prices, title=f"Share prices and GDP in {where}, {first} to {last}", said="price of a share", axis_title=f"Index ({first} = 100)",
        first=told, still="Move g until the black line ends where the blue one ends. Is this close to the growth rate of GDP?", names=("the model, with a dividend that grows at the rate g", "real share prices"),
        more=(([round(v, 2) for v in t.gdp], GRAY, "dot", "real GDP"),),
        note=f"Share prices are divided by consumer prices. All lines begin at 100 in {first}, so the graph shows growth and not whether a price is high or low, and the result depends on the first and the last year. Data for the blue line: {real.source('share_prices')}.",
    )  # fmt: skip


__all__ = ["PERIOD", "cost_beside_data", "firm_numbers", "household_numbers", "saving_graph", "share_numbers", "shares_beside_data"]
