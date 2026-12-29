"""True data for the models of Chapter 8: money growth and inflation, deficits and inflation, and interest rates."""

from __future__ import annotations

import numpy as np
import pandas as pd

from pymacro102._data import BANK, IMF, OUTLOOK, WORLD_BANK, data, find_country, look_up, source_of
from pymacro102._facts import OWN, Real, across, find, listed, world
from pymacro102._live import NAME, THE_NAME, Graph, calc, if_positive, pick, words
from pymacro102._look import BLUE, GRAY, INK, SHIFT, axis
from pymacro102._say import tenth
from pymacro102._words import capital, clean, show, the
from pymacro102.models.realdata import cloud, named_points
from pymacro102.models.truedata import lines_of_country, path_beside_data

# Countries that cannot make their own money: the year in which each one took the money of others.
EURO = {
    **dict.fromkeys(("Austria", "Belgium", "Finland", "France", "Germany", "Ireland", "Italy", "Luxembourg", "Netherlands", "Portugal", "Spain"), 1999),
    "Greece": 2001, "Slovenia": 2007, "Cyprus": 2008, "Malta": 2008, "Slovakia": 2009, "Estonia": 2011, "Latvia": 2014, "Lithuania": 2015, "Croatia": 2023, "Bulgaria": 2026,
    "Montenegro": 2002, "Kosovo": 2002, "San Marino": 1999, "Monaco": 1999, "Andorra": 2002,
}  # fmt: skip
DOLLAR = {"Panama": 1904, "Ecuador": 2000, "El Salvador": 2001, "Timor-Leste": 2000, "Micronesia": 1944, "Marshall Islands": 1944, "Palau": 1944, "Puerto Rico": 1899}
SHARED = (  # one central bank for several countries
    "Benin", "Burkina Faso", "Côte d'Ivoire", "Guinea-Bissau", "Mali", "Niger", "Senegal", "Togo", "Cameroon", "Central African Republic", "Chad", "Congo", "Equatorial Guinea", "Gabon",
    "Antigua and Barbuda", "Dominica", "Grenada", "Saint Kitts and Nevis", "Saint Lucia", "Saint Vincent and the Grenadines", "Anguilla", "Montserrat",
)  # fmt: skip


def money_of_others(country: str, last: int) -> str:
    """A sentence for a country without its own money in the last year of the data."""
    where = capital(the(country))
    for years, name in ((EURO, "the euro"), (DOLLAR, "the US dollar")):
        if years.get(country, 9999) <= last:
            since = f"since {years[country]}" if years[country] > 1990 else "for a long time"
            return f"{where} has used {name} {since}, so it cannot decide alone how much new money there is. Read the model as a what-if."
    return f"{where} shares its money and its central bank with other countries, so it cannot decide alone how much new money there is. Read the model as a what-if." if country in SHARED else ""


ENOUGH = 20  # years with money growth and inflation, as tools/build_data.py counts them


def money_growth_graph(country: str) -> Graph:
    """Do prices rise faster where the money supply grows faster? The averages of 1990 to 2025."""
    t = data("money growth")
    names = list(t.country)
    try:
        me = find_country(country, names, "money growth")
    except ValueError:
        known = look_up(country, "growth")
        if known is None:
            raise
        raise ValueError(f"The World Bank has fewer than {ENOUGH} years with both money growth and inflation for {the(known)}, so this graph leaves it out.") from None
    d, places = cloud(me, names, {"g_Y": 3}, None)
    d.shift = ["g_Y"]
    money, prices = d.table("money", [round(float(v), 3) for v in t.money_growth]), d.table("prices", [round(float(v), 3) for v in t.inflation])
    side = np.geomspace(1.4, 900, 120)
    across = [round(float(v), 4) for v in np.log2(side)]
    now, was = ([calc("log2", calc("most", calc("-", round(float(v), 4), one("g_Y")), 0.1)) for v in side] for one in (d.now, d.start))
    d.old(across, was, now, INK, "", visible=True)
    d.line(across, now, INK, "")
    d.note(float(np.log2(620)), calc("log2", calc("-", 620, d.now("g_Y"))), "quantity theory", INK, xanchor="right", yanchor="bottom", xshift=-10)
    g, p = pick(d.now("me"), money), pick(d.now("me"), prices)
    told = [f"money growth: {row.money_growth:.1f} percent<br>inflation: {row.inflation:.1f} percent<br>averages of the same {row.years} years between {row.first_year} and {row.last_year}" for row in t.itertuples()]
    named_points(d, calc("log2", money), calc("log2", prices), names, told, "%{customdata}", words("<b>", NAME, "</b><br>", pick(d.now("me"), told)))
    ticks = [1, 3, 10, 30, 100, 300, 1000]
    for one, title, low in (("xaxis", "Growth of the money supply (percent a year, ratio scale)", 1.6), ("yaxis", "Inflation (percent a year, ratio scale)", 0.4)):
        d.layout[one] = axis(title, range=[float(np.log2(low)), float(np.log2(1800 if one == "yaxis" else 900))], tickvals=[float(np.log2(v)) for v in ticks], ticktext=[f"{v:,}" for v in ticks], zeroline=False)
    d.layout["margin"] |= {"r": 24}
    above = calc("sum", calc("above", calc("-", prices, calc("-", money, d.now("g_Y"))), 0))
    first = words(
        "In the ", pick(d.now("me"), [int(v) for v in t.years]), " years with data since 1990, the yearly growth rate of the money supply of ", THE_NAME, " was ", tenth(g), " percent on average, and yearly inflation was ", tenth(p), " percent. If real GDP grows by ", d.now("g_Y"),
        " percent and velocity is constant, the quantity theory predicts ", tenth(calc("-", g, d.now("g_Y"))), " percent. ", above, f" of the {len(names)} countries lie above the line.",
    )  # fmt: skip
    d.source = f"Simple averages of the yearly rates, so a few years of very high inflation count a lot. Both averages of a country use the same years, at least {ENOUGH} of them. The book uses all years of each series, so some of its averages differ. Data: {WORLD_BANK}"
    return d.finish(
        f"Money growth and inflation in {len(names)} countries",
        d.story([], [], "Which value of g_Y puts about half of the countries above the line?", [], first),
        d.sliders(["g_Y"]), [], "the quantity theory with constant velocity, equation (6): π* = ḡ<sub>M</sub> − ḡ<sub>Y</sub>", places=places, height=500,
    )  # fmt: skip


def one_place(value: float) -> str:
    """12.3, and 12 for a number without a decimal place."""
    return show(round(float(value), 1))


def money_and_prices(model) -> Graph:
    """One country, year by year: the inflation of the quantity theory with constant velocity, beside actual inflation."""
    real: Real = model.true.real
    needs = ("money_growth", "growth", "inflation")
    if not real.has(*needs):
        raise ValueError(f"This graph compares the prediction with inflation, so your table needs the columns {listed([*needs])}.")
    t = real.values(*needs)
    t["said"] = t.money_growth - t.growth
    means = t.mean()
    years = list(range(int(t.index[0]), int(t.index[-1]) + 1))
    if len(years) < 2:
        raise ValueError("A graph over the years needs at least two years. Choose an earlier start= or a later end=.")
    t = t.reindex(years)
    where, holes = the(real.country), len(years) - int(t.said.count())
    first = (
        f"From {years[0]} to {years[-1]}, the money supply of {where} grew by {one_place(means.money_growth)} percent a year on average, and real GDP by {one_place(means.growth)} percent. "
        f"With constant velocity, the quantity theory predicts an inflation of {one_place(means.said)} percent. Actual inflation was {one_place(means.inflation)} percent."
    )  # fmt: skip
    note = "The quantity theory is about the long run, so compare the averages first, and not single years. "
    if t.inflation.max() > 50:
        note += "A few years of very high inflation decide the averages here, and the rule for growth rates is only good for low rates. Another start= shows the other years better. "
    note += "Inflation is the one of consumer prices. A jump of money in one year can also come from a new definition of the series."
    if holes:
        note += f" {holes} of the years have no complete data, and the averages leave them out."
    return path_beside_data(
        model, "π*", years, t.inflation, title=f"Money growth and inflation in {where}, {years[0]} to {years[-1]}", said="inflation", axis_title="Inflation (percent a year)", unit=" percent",
        first=first, still="Move g_V until the black line meets the dashed one. Did the velocity of money rise or fall over these years?", low=None, note=note,
        more=(
            ([None if pd.isna(v) else round(float(v), 2) for v in t.said], GRAY, "dot", "money growth minus real growth, each year"),
            ([round(float(means.inflation), 2)] * len(years), BLUE, "dash", "the average of actual inflation"),
        ),
    )  # fmt: skip


# Deficits and inflation -----------------------------------------------------------------------------------

RECENT, END = 2000, 2025


def deficit_graph(country: str | None, real: Real | None = None, V: float = 12, g_Y: float = 3) -> Graph:
    """Average deficits and average inflation of many countries, beside the inflation that would pay for the whole deficit."""
    table = real.table if real else world()
    needs = ("budget_balance", "inflation")
    if real and not real.has(*needs):
        raise ValueError(f"This graph compares {the(real.country)} with other countries, so your table needs the columns {listed([*needs])}.")
    start, end = (RECENT, END) if real is None else real.window(*needs, first=RECENT, last=END)
    me = find(country or (real.country if real else "Bolivia"), table)
    t = across(table, start, end, {"balance": ("budget_balance", "mean"), "prices": ("inflation", "mean")}, keep=(me, *(real.mine if real else ())))
    t = t[t.prices > 0.05]  # a ratio scale has no place for zero
    names = list(t.index)
    find(me, table, names, f" from {start} to {end}")
    d, places = cloud(me, names, {"V": V, "g_Y": g_Y}, None)
    m, d.meaning["V"] = d.model, "velocity of currency"
    m.reach, m.shown = m.reach | {"V": (4.0, 20.0)}, m.shown | {"V": (r"\bar{V}", "V̄")}
    lack, prices = d.table("deficits", [clean(round(-float(v), 3)) for v in t.balance]), d.table("prices", [clean(round(float(v), 3)) for v in t.prices])
    d.shift = ["V", "g_Y"]
    across_ = [round(0.1 * i, 1) for i in range(1, 121)]

    def needed(one, sigma: object) -> dict:
        """The inflation of the model, and a very high number at the ceiling, where new money cannot pay any more."""
        taken = calc("*", sigma, one("V"))
        fast = calc("/", calc("*", 100, taken), calc("most", calc("-", 100, taken), 0.01))
        return calc("-", calc("/", calc("*", 100, calc("+", 100, fast)), calc("+", 100, one("g_Y"))), 100)

    now, was = ([calc("log2", calc("most", needed(one, s), 0.05)) for s in across_] for one in (d.now, d.start))
    d.old(across_, was, now, INK, "", visible=True)
    d.line(across_, now, INK, "")
    d.legend = [{"mark": "line", "text": "inflation if new money pays the whole deficit", "color": INK, "show": True}]
    x, y = pick(d.now("me"), lack), pick(d.now("me"), prices)
    told = words("<b>", NAME, "</b><br>average deficit: ", tenth(x), " percent of GDP<br>average inflation: ", tenth(y), " percent")
    named_points(d, lack, calc("log2", prices), names, prices, "average deficit: %{x:.1f} percent of GDP<br>average inflation: %{customdata:.1f} percent", told)
    d.data[-1]["y"] = [calc("log2", y)]
    ticks = [0.5, 1, 2, 5, 10, 20, 50, 100]
    top = max(7.0, float(np.log2(t.prices.max())) + 0.4)
    d.layout["xaxis"] = axis("Average budget deficit (percent of GDP, a surplus is below zero)", range=[-12, 12], zerolinewidth=1.6)
    d.layout["yaxis"] = axis("Average inflation (percent a year, ratio scale)", range=[min(-1.4, float(np.log2(t.prices.min())) - 0.3), top], tickvals=[float(np.log2(v)) for v in ticks], ticktext=[f"{v:g}" for v in ticks], zeroline=False)
    d.layout["margin"] |= {"r": 24}
    mine = needed(d.now, x)
    below = calc("sum", calc("above", needed(d.now, calc("most", lack, 0)), prices))  # a country with a surplus is never below
    short = sum(-v > 0.05 for v in t.balance)
    first = words(
        f"From {start} to {end}, ", THE_NAME, if_positive(calc("-", x, 0.05), words(" had an average deficit of ", tenth(x), " percent of GDP"), if_positive(calc("-", -0.05, x), words(" had an average surplus of ", tenth(calc("*", x, -1)), " percent of GDP"), " had a balanced budget on average")),
        " and an average inflation of ", tenth(y), " percent. ",
        if_positive(calc("-", x, 0.05), if_positive(calc("-", 99, calc("*", x, d.now("V"))), words("If new money paid the whole deficit, inflation would be ", tenth(mine), " percent. "), "New money could not pay a deficit of this size: it is above the ceiling 1/V. "), ""),
        below, f" of the {short} countries with a deficit lie below the line. Governments also borrow, and then new money pays only a part of the deficit, or nothing.",
    )  # fmt: skip
    where = f"{OWN} for {the(me)}; the other countries: " if real and me in real.mine else ""
    d.source = (
        f"Simple averages of {start} to {end}. The deficit is the one of the general government. The line uses the same V and g_Y for every country. Countries with at least 1 million people and data for at least 90 percent of the years, without Venezuela. "
        f"The graph shows two averages of each country, and not what causes inflation. Data: {where}{IMF}; {BANK}"
    )
    outside = int((t.balance.abs() > 12).sum())
    if outside:
        d.source = d.source.replace(" The graph shows", f" {outside} {'country lies' if outside == 1 else 'countries lie'} outside the picture, with a larger surplus or deficit. The graph shows", 1)
    return d.finish(
        f"Deficits and inflation in {len(names)} countries", d.story([], [], "Move V. Does any velocity bring the line close to all points?", [], first),
        d.sliders(["V", "g_Y"]), [], "seigniorage that pays the whole deficit σ: ḡ<sub>M</sub> = 100 σV̄ / (100 − σV̄)", places=places, height=490,
    )  # fmt: skip


# Interest rates -------------------------------------------------------------------------------------------


def interest_graph(country: str | None, real: Real | None = None) -> Graph:
    """The nominal interest rate, inflation, and the real interest rate of one country over the years, with a list of countries."""
    table = real.table if real else world()
    if real and not real.has("short_rate", "inflation"):
        raise ValueError("This graph shows the nominal rate and inflation, so your table needs the columns short_rate and inflation.")
    t = table.dropna(subset=["short_rate", "inflation"])
    start, end = (1990, None) if real is None else (real.start or (int(real.rows.year.min()) if real.own else 1990), real.end)
    t = t[(t.year >= start) & (t.year <= (end or t.year.max()))]
    rates, prices = (t.pivot(index="year", columns="country", values=c) for c in ("short_rate", "inflation"))
    keep = [i for i in rates if rates[i].count() >= 5 or (real and i in real.mine)]
    if not keep:
        raise ValueError("A graph over the years needs at least five years. Choose an earlier start= or a later end=.")
    rates, prices = rates[keep], prices[keep]
    returns = rates - prices

    def first(d, names: list[str]) -> dict:
        def of(what: str, make) -> dict:
            return pick(d.now("me"), d.table(what, [make(i) for i in names]))

        nominal, inflation = (of(what, lambda i, t=t: clean(round(float(t[i].mean()), 2))) for what, t in (("nominal", rates), ("prices", prices)))
        return words(
            "From ", of("begin", lambda i: str(returns[i].first_valid_index())), " to ", of("end", lambda i: str(returns[i].last_valid_index())), ", the nominal interest rate of ", THE_NAME, " was ", tenth(nominal), " percent on average, and inflation was ", tenth(inflation),
            " percent. So the real interest rate was ", tenth(calc("-", nominal, inflation)), " percent on average. It was below zero in ", of("below", lambda i: int((returns[i] < 0).sum())), " of the ", of("years", lambda i: int(returns[i].count())), " years.",
        )  # fmt: skip

    data_ = f"{OWN} for {the(real.country)}; the other countries: " if real and real.own else ""
    data_ += "; ".join(dict.fromkeys((OUTLOOK, *(source_of("short_rate", i) for i in ("Bolivia", "United States")), BANK)))
    return lines_of_country(
        table, {"nominal interest rate": (rates, BLUE), "inflation": (prices, SHIFT), "real interest rate": (returns, INK)}, country or (real.country if real else "Bolivia"),
        title=words("Interest rates and inflation in ", THE_NAME), axis_title="Percent a year", still="In which years was the real rate below zero? Who gained then, borrowers or lenders?",
        first=first, subtitle="the real interest rate, equation (8): R<sub>t</sub> = i<sub>t</sub> − π<sub>t</sub>", start=int(rates.index.min()),
        source=f"This real rate uses the inflation that happened, and not the one that people expected. The nominal rate is a short-term rate, for about 3 months, and in Bolivia the rate between banks. For rates above about 10 percent, i − π is only a rough approximation. Data: {data_}",
    )  # fmt: skip


__all__ = ["deficit_graph", "interest_graph", "money_and_prices", "money_growth_graph", "money_of_others"]
