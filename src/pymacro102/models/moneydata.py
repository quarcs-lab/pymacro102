"""Money growth and inflation around the world, beside the quantity theory of Chapter 8: Figure 8.4 of the book."""

from __future__ import annotations

import numpy as np

from pymacro102._data import WORLD_BANK, data, find_country
from pymacro102._live import NAME, THE_NAME, Graph, calc, pick, words
from pymacro102._look import INK, axis
from pymacro102._say import tenth
from pymacro102._words import the
from pymacro102.models.realdata import cloud, named_points

ENOUGH = 20  # years behind each average, as tools/build_data.py counts them


def money_growth_graph(country: str) -> Graph:
    """Do prices rise faster where the money supply grows faster? The averages of 1990 to 2025."""
    t = data("money growth")
    names = list(t.country)
    try:
        me = find_country(country, names, "money growth")
    except ValueError:
        every = data("growth").drop_duplicates("country")
        known = every.country[(every.country.str.lower() == str(country).strip().lower()) | (every.code == str(country).strip().upper())]
        if len(known) == 0:
            raise
        raise ValueError(f"The World Bank has fewer than {ENOUGH} years of money growth or of inflation for {the(known.iloc[0])}, or the two are from different years, so this graph leaves it out.") from None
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
    told = [f"money growth: {row.money_growth:.1f} percent, average of {row.years_of_money} years<br>inflation: {row.inflation:.1f} percent, average of {row.years_of_inflation} years" for row in t.itertuples()]
    named_points(d, calc("log2", money), calc("log2", prices), names, told, "%{customdata}", words("<b>", NAME, "</b><br>", pick(d.now("me"), told)))
    ticks = [1, 3, 10, 30, 100, 300, 1000]
    for one, title, low in (("xaxis", "Growth of the money supply (percent a year, ratio scale)", 1.6), ("yaxis", "Inflation (percent a year, ratio scale)", 0.5)):
        d.layout[one] = axis(title, range=[float(np.log2(low)), float(np.log2(1800 if one == "yaxis" else 900))], tickvals=[float(np.log2(v)) for v in ticks], ticktext=[f"{v:,}" for v in ticks], zeroline=False)
    d.layout["margin"] |= {"r": 24}
    above = calc("sum", calc("above", calc("-", prices, calc("-", money, d.now("g_Y"))), 0))
    first = words(
        "Since 1990, the money supply of ", THE_NAME, " grew by ", tenth(g), " percent a year on average, and prices rose by ", tenth(p), " percent. If real GDP grows by ", d.now("g_Y"),
        " percent and velocity is constant, the quantity theory predicts ", tenth(calc("-", g, d.now("g_Y"))), " percent. ", above, f" of the {len(names)} countries lie above the line.",
    )  # fmt: skip
    d.source = f"Each country has at least {ENOUGH} years of both numbers. Data: {WORLD_BANK}"
    return d.finish(
        f"Money growth and inflation in {len(names)} countries",
        d.story([], [], "Which value of g_Y puts about half of the countries above the line?", [], first),
        d.sliders(["g_Y"]), [], "the quantity theory with constant velocity, equation (6): π* = ḡ<sub>M</sub> − ḡ<sub>Y</sub>", places=places, height=500,
    )  # fmt: skip


__all__ = ["money_growth_graph"]
