"""Real countries beside the Solow model: Figures 5.3, 5.8, 5.9, and 5.10 of the book."""

from __future__ import annotations

import numpy as np
import pandas as pd

from pymacro102._data import LEFT_OUT, OECD, PENN, data, find_country
from pymacro102._live import CLOCK, NAME, THE_NAME, Graph, calc, if_positive, level, pick, when, words
from pymacro102._look import ALONG, BLUE, GRAY, INK, SHIFT, axis
from pymacro102._say import tenth
from pymacro102._words import the
from pymacro102.models.realdata import cloud, named_points

FIRST, LAST_START, END = 1960, 2003, 2023  # the first and the last starting year, and the last year of the data
RECENT = 1990
CAPITAL = "Capital is an estimate of the book, by perpetual inventory with 5 percent depreciation"


def capital_output_graph(country: str) -> Graph:
    """Do countries that invest more have more capital relative to output, as K*/Y* = s/d says?"""
    t = data("capital output")
    names = list(t.country)
    me = find_country(country, names, "capital output")
    d, places = cloud(me, names, {"d": 0.07}, None)
    d.model.shown = {"d": (r"\bar{d}", "d̄")}
    d.meaning = d.meaning | {"d": "depreciation rate, plus the growth rate of GDP"}
    xs, ys = d.table("invest", [round(float(v), 4) for v in t.investment_rate]), d.table("ratio", [round(float(v), 4) for v in t.capital_output])
    d.shift = ["d"]
    ends = [0, 42]
    now, was = ([calc("/", x / 100, one("d")) for x in ends] for one in (d.now, d.start))
    d.old(ends, was, now, INK, "", visible=True)
    d.line(ends, now, INK, "")
    d.note(41.5, calc("least", calc("/", 0.415, d.now("d")), 6.4), "the model: s/d", INK, xanchor="right", yanchor="bottom", yshift=2)
    x, y = pick(d.now("me"), xs), pick(d.now("me"), ys)
    hover = "investment: %{x:.1f} percent of GDP<br>capital-output ratio: %{y:.2f}"
    named_points(d, xs, ys, names, None, hover, words("<b>", NAME, "</b><br>investment: ", tenth(x), " percent of GDP<br>capital-output ratio: ", y))
    d.layout["xaxis"] = axis("Average investment rate since 1990 (percent of GDP)", range=ends)
    d.layout["yaxis"] = axis("Capital-output ratio in 2023", range=[0, 7])
    d.layout["margin"] |= {"r": 24}
    said = calc("/", calc("*", x, 0.01), d.now("d"))
    above = calc("sum", calc("above", ys, calc("/", calc("*", xs, 0.01), d.now("d"))))
    first = words(
        "Since 1990, ", THE_NAME, " invested ", tenth(x), " percent of its GDP, and in 2023 its capital was worth ", tenth(y), " years of GDP. With d = ", d.now("d"),
        ", the model predicts ", tenth(said), ". ", above, f" of the {len(names)} countries lie above the line.",
    )  # fmt: skip
    task = "Move d until the line runs through the middle of the points. Is this d equal to 0.05, the depreciation rate with which this capital was calculated?"
    lesson = (
        "The line runs through the middle of the points at about d = 0.08, although this capital was calculated with a depreciation rate of 0.05 for every country. "
        "The reason is growth: when GDP grows at the rate g, capital has to grow with it, and the ratio settles at s/(d + g). Which countries lie far from the line?"
    )
    d.source = f"Data: {PENN}. {CAPITAL}. Venezuela is left out, because {LEFT_OUT['Venezuela']}"
    return d.finish(
        f"Capital and investment in {len(names)} countries",
        d.story([], [], when(["d"], lesson, task), [], first),
        d.sliders(["d"]),
        [],
        "the model without growth of GDP, equation (5): K*/Y* = s̄ / d̄",
        places=places,
        height=480,
    )


def convergence_graph(country: str) -> Graph:
    """Do poor countries grow faster? GDP per person in the first year, and its growth from then on."""
    gdp = data("growth").pivot(index="year", columns="country", values="gdp_per_person").drop(columns=list(LEFT_OUT))
    gdp = gdp.loc[:, gdp.loc[[FIRST, END]].notna().all()]
    names = list(gdp.columns)
    me = find_country(country, names, "growth", f" from {FIRST} to {END}")
    members = data("oecd")
    club = [i for i in members[members.in_figure].country if i in names]
    d, places = cloud(me, names, {}, 0)
    starts = gdp.loc[FIRST:LAST_START]
    rates = [100 * ((gdp.loc[END] / row) ** (1 / (END - t)) - 1) for t, row in starts.iterrows()]
    table = d.table("gdp", starts.fillna(1).round().astype(int).to_numpy().tolist())
    speeds = d.table("growth", [[round(float(v), 4) for v in r.fillna(0)] for r in rates])
    old, speed = pick(CLOCK, table), pick(CLOCK, speeds)
    slopes = {}
    for who, color, name in ((names, INK, f"all {len(names)} countries"), (club, ALONG, f"{len(club)} early OECD members")):
        logs = [np.log2(row[who].dropna()) for _, row in starts.iterrows()]
        fits = [np.polyfit(a, r[a.index], 1) for a, r in zip(logs, rates, strict=True)]
        ends = [(8.6, 17.4) if who is names else (float(a.min()), float(a.max())) for a in logs]
        lines = [[round(float(np.polyval(f, e)), 3) for e in end] for f, end in zip(fits, ends, strict=True)]
        d.line(pick(CLOCK, [[round(e, 3) for e in end] for end in ends]), pick(CLOCK, lines), color, width=2.4)
        if who is names:
            d.note(17.3, pick(CLOCK, [li[1] for li in lines]), name, color, xanchor="right", yanchor="top", yshift=-2)
        else:
            d.note(pick(CLOCK, [round(e[0], 3) for e in ends]), pick(CLOCK, [li[0] for li in lines]), name, color, xanchor="right", yanchor="bottom", xshift=-4)  # fmt: skip
        slopes[name] = pick(CLOCK, [round(-float(f[0]), 4) for f in fits])
    mine = pick(d.now("me"), old), pick(d.now("me"), speed)
    year = pick(CLOCK, [str(t) for t in starts.index])
    colors = [ALONG if i in club else GRAY for i in names]
    named_points(
        d, calc("log2", old), speed, names, old, "GDP per person in the first year: $%{customdata:,} (US dollars of 2021)<br>growth: %{y:.1f} percent a year",
        words("<b>", NAME, "</b><br>GDP per person in ", year, ": $", mine[0], f" (US dollars of 2021)<br>growth until {END}: ", tenth(mine[1]), " percent a year"), colors,
    )  # fmt: skip
    ticks = [500 * 4**i for i in range(5)]
    d.layout["xaxis"] = axis("GDP per person in the first year (US dollars of 2021, ratio scale)", range=[8.6, 17.4], tickvals=[float(np.log2(t)) for t in ticks], ticktext=[f"${t:,}" for t in ticks], zeroline=False)  # fmt: skip
    d.layout["yaxis"] = axis(f"Growth until {END} (percent a year)", range=[-4, 10])
    d.layout["margin"] |= {"r": 24}
    every, rich = slopes.values()

    def faster(slope: dict) -> dict:
        far = tenth(calc("size", slope))
        return if_positive(calc("-", far, 0.05), words(far, " percentage points a year ", if_positive(slope, "faster", "slower")), "at the same speed")

    grew = words("From ", year, f" to {END}, GDP per person of ", THE_NAME, if_positive(calc("*", tenth(mine[1]), -1), " fell by ", " grew by "), calc("size", tenth(mine[1])), " percent a year. ")
    rule = words("Compare two countries, one with half the GDP per person of the other. On average, the poorer one grew ", faster(rich), " among the early members of the OECD, and ", faster(every), f" among all {len(names)} countries.")  # fmt: skip
    still = "Look at the orange points first, and then at all of them. In which group did the poorer countries grow faster? Then press Play for later starting years."
    d.source = f"Countries with data for {FIRST} and {END}, without Venezuela, because {LEFT_OUT['Venezuela']}. The orange points are the {len(club)} countries that joined the OECD by 1973, as in Figure 5.8. Some gray points are members today. Countries joined because they were rich or grew fast, so this group was not chosen by chance. Data: {PENN}; {OECD}"
    return d.finish(
        f"Do poor countries catch up? {len(names)} countries",
        d.story([], [], "", [], words(grew, if_positive(CLOCK, rule, still))),
        [],
        [],
        "the model: among countries with the same steady state, the poorer ones grow faster",
        places=places,
        clock={"last": LAST_START - FIRST, "zero": FIRST, "unit": "from", "pace": 300},
        height=500,
    )


def investment_graph(country: str | list[str]) -> Graph:
    """The investment rate of one country over the years, beside a second one and the United States."""
    chosen = [country] if isinstance(country, str) else list(country)
    if not 1 <= len(chosen) <= 2:
        raise ValueError('Name one or two countries, such as country=["South Korea", "Philippines"].')
    t = data("growth")
    t = t[~t.country.isin(LEFT_OUT)]
    rates = t.pivot(index="year", columns="country", values="investment_rate")
    rates = rates.where((rates > 0) & (rates <= 100)).dropna(axis=1, how="all")  # 9,672 percent of GDP is an error of the source
    names = list(rates.columns)
    me = find_country(chosen[0], names, "growth")
    default = next(i for i in ("Philippines", "South Korea") if i != me)
    second = find_country(chosen[1], names, "growth") if len(chosen) == 2 else default
    fixed = [i for i in dict.fromkeys((second, "United States")) if i != me]
    d, places = cloud(me, names, {}, None)
    years = [int(y) for y in rates.index]

    def row(name: str) -> list:
        return [None if pd.isna(v) else round(float(v), 1) for v in rates[name]]

    table = d.table("rates", [row(i) for i in names])
    for name, color in zip(fixed, (INK, SHIFT), strict=False):
        d.line(years, row(name), color, f"<b>{name}</b>, %{{x}}<br>investment: %{{y:.1f}} percent of GDP", width=2)
    d.line(years, pick(d.now("me"), table), hover=words("<b>", NAME, "</b>, %{x}<br>investment: %{y:.1f} percent of GDP"), width=3)
    average = [round(float(v), 1) for v in rates.loc[RECENT:].mean()]
    mine = pick(d.now("me"), d.table("average", average))
    key = [(NAME, BLUE), *zip(fixed, (INK, SHIFT), strict=False)]
    d.legend = [{"mark": "line", "text": words(name), "color": color, "show": True} for name, color in key]
    most = d.table("most", [round(float(v), 1) for v in rates.max()])
    d.layout["xaxis"] = axis("Year", range=[years[0], years[-1]])
    d.layout["yaxis"] = axis("Investment rate (percent of GDP)", range=[0, level(60, pick(d.now("me"), most))])
    d.layout["margin"] |= {"r": 24}
    others = [f"{average[names.index(i)]:g} percent in {the(i)}" for i in fixed]
    named = [the(i) for i in fixed]
    listed, title = (f", {a[0]}, and {a[1]}" if len(a) > 1 else f" and {a[0]}" for a in (others, named))
    first = words(f"Since {RECENT}, the average investment rate was ", mine, " percent of GDP in ", THE_NAME, f"{listed}.")
    d.source = f"Rates below 0 or above 100 percent are left out, because they are not plausible. Data: {PENN}"
    return d.finish(
        words("Investment in ", THE_NAME, title),
        d.story([], [], "When did the investment rate rise, and when did it fall? In the model, a permanent rise moves the steady state up.", [], first),
        [],
        [],
        "the model: a higher investment rate means a higher steady state, and faster growth during the transition",
        places=places,
        height=440,
    )
