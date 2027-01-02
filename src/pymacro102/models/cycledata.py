"""The short run in the United States, year by year: Figures 9.2, 9.3, 9.7, and 9.8 of the book."""

from __future__ import annotations

import numpy as np
import pandas as pd

from pymacro102._data import UNITED_STATES, data
from pymacro102._draw import Drawing
from pymacro102._live import NAME, Graph, calc, if_positive, pick, words
from pymacro102._look import BLUE, GAP, INK, axis
from pymacro102._say import tenth
from pymacro102.models.realdata import cloud, named_points

SOURCE = f"Data: {UNITED_STATES}"
KNOWN = 1949  # the first year of potential GDP in the data of the Congressional Budget Office
ZERO = {"zerolinewidth": 1.6}


def _years(columns: list[str], year: int, numbers: dict[str, float]) -> tuple[Drawing, dict, pd.DataFrame, list[str]]:
    """A point for each year. The list under the graph finds a year, as other graphs find a country."""
    t = data("united states").dropna(subset=columns)
    names = [str(i) for i in t.year]
    d, places = cloud(str(year), names, numbers, None)
    return d, places | {"label": "Find a year"}, t, names


def _place(gap: object, above: str = "above", below: str = "below") -> dict:
    """output was 4.7 percent below potential"""
    return if_positive(calc("-", calc("size", tenth(gap)), 0.04), words(tenth(calc("size", gap)), " percent ", if_positive(gap, above, below), " potential"), "at potential")


def _fit(xs: list[float], ys: list[float], letter: str, sign: int, d: Drawing) -> tuple[list, list, dict]:
    """The line of the model now and before, and the sum of the squared distances between the points and the line."""
    ends = [-7.5, 7.5]
    now, was = ([calc("*", one(letter), sign * x) for x in ends] for one in (d.now, d.start))
    miss = calc("-", ys, calc("*", xs, calc("*", d.now(letter), sign)))
    d.shift = [letter]
    d.old(ends, was, now, INK, "", visible=True)
    d.line(ends, now, INK, "")
    return ends, now, calc("sum", calc("*", miss, miss))


def _labels(d: Drawing, t: pd.DataFrame, xs: list[float], ys: list[float], years: tuple[int, ...]) -> None:
    for year, x, y in zip(t.year, xs, ys, strict=True):
        if year in years:
            d.note(x, y, str(year), "#6f6f6f", xanchor="left", yanchor="middle", xshift=7, font={"size": 11, "color": "#6f6f6f"})


def phillips_graph(nu: float = 0.5) -> Graph:
    """Short-run output and the change of inflation, one point for each year since 1961: Figure 9.7."""
    d, places, t, names = _years(["change_of_inflation"], 2009, {"ν": nu})
    out, change = [round(float(v), 3) for v in t.short_run_output], [round(float(v), 3) for v in t.change_of_inflation]
    xs, ys = d.table("output", out), d.table("change", change)
    ends, _, misses = _fit(xs, ys, "ν", 1, d)
    _labels(d, t, out, change, (1974, 1980, 1982, 2020, 2021, 2023))
    x, y = pick(d.now("me"), xs), pick(d.now("me"), ys)
    named_points(d, xs, ys, names, None, "short-run output: %{x:.1f} percent<br>change of inflation: %{y:.1f} points", words("<b>", NAME, "</b><br>short-run output: ", tenth(x), " percent<br>change of inflation: ", tenth(y), " points"))
    d.layout["xaxis"] = axis("Short-run output, Ỹ (percent)", range=ends, **ZERO)
    d.layout["yaxis"] = axis("Change of inflation, Δπ (points)", range=[-5.2, 5.8], **ZERO)
    d.layout["margin"] |= {"r": 24}
    said = calc("*", x, d.now("ν"))
    first = words("In ", NAME, ", output was ", _place(x), ", and inflation ", _moved(y), ". The line says that it ", _moved(said, "rises", "falls", "stays the same"), ". The squared misses of all ", str(len(names)), " years add up to ", tenth(misses), ".")
    d.source = SOURCE
    return d.finish(
        f"The Phillips curve in the United States, {names[0]} to {names[-1]}",
        d.story([], [], "Move nu until the squared misses are as small as possible. Which years stay far from the line?", [], first),
        d.sliders(["ν"]), [], "the Phillips curve without shocks, equation (5): Δπ<sub>t</sub> = ν̄ Ỹ<sub>t</sub>", places=places, height=480,
    )  # fmt: skip


def _moved(by: object, up: str = "rose", down: str = "fell", same: str = "stayed the same") -> dict:
    size = tenth(calc("size", by))
    one = calc("-", 0.04, calc("size", calc("-", size, 1)))
    return if_positive(calc("-", size, 0.04), words(if_positive(by, up, down), " by ", size, if_positive(one, " point", " points")), same)


def okun_graph(slope: float = 0.5) -> Graph:
    """Short-run output and cyclical unemployment, one point for each year since 1960: Figure 9.8."""
    d, places, t, names = _years(["unemployment"], 2009, {"slope": slope})
    out, extra = [round(float(v), 3) for v in t.short_run_output], [round(float(v), 3) for v in t.unemployment - t.natural_unemployment]
    xs, ys = d.table("output", out), d.table("extra", extra)
    ends, _, misses = _fit(xs, ys, "slope", -1, d)
    _labels(d, t, out, extra, (1966, 1982, 2010, 2020, 2021))
    x, y = pick(d.now("me"), xs), pick(d.now("me"), ys)
    rate = pick(d.now("me"), d.table("rate", [round(float(v), 2) for v in t.unemployment]))
    named_points(d, xs, ys, names, None, "short-run output: %{x:.1f} percent<br>cyclical unemployment: %{y:.1f} points", words("<b>", NAME, "</b><br>short-run output: ", tenth(x), " percent<br>unemployment rate: ", tenth(rate), " percent<br>cyclical unemployment: ", tenth(y), " points"))
    d.layout["xaxis"] = axis("Short-run output, Ỹ (percent)", range=ends, **ZERO)
    d.layout["yaxis"] = axis("Cyclical unemployment, u − ū (points)", range=[-3.2, 5.6], **ZERO)
    d.layout["margin"] |= {"r": 24}
    first = words("In ", NAME, ", output was ", _place(x), ", and unemployment was ", _apart(y), ". The line says ", _apart(calc("*", calc("*", x, -1), d.now("slope"))), ". The squared misses of all ", str(len(names)), " years add up to ", tenth(misses), ".")
    d.source = SOURCE
    return d.finish(
        f"Okun's law in the United States, {names[0]} to {names[-1]}",
        d.story([], [], "Move slope until the squared misses are as small as possible. Is it close to one half?", [], first),
        d.sliders(["slope"]), [], "Okun's law, equation (8): u<sub>t</sub> − ū<sub>t</sub> = −slope × Ỹ<sub>t</sub>", places=places, height=480,
    )  # fmt: skip


def _apart(y: object) -> dict:
    size = tenth(calc("size", y))
    one = calc("-", 0.04, calc("size", calc("-", size, 1)))
    return if_positive(calc("-", size, 0.04), words(size, if_positive(one, " point ", " points "), if_positive(y, "above its natural rate", "below its natural rate")), "at its natural rate")


def output_graph() -> Graph:
    """Actual and potential GDP since 1929 on a ratio scale, and the short-run output between them: Figures 9.2 and 9.3."""
    d, places, t, names = _years(["gdp"], 2009, {})
    years = [int(i) for i in t.year]
    actual, potential, gaps = ([round(float(v), k) for v in t[i]] for i, k in (("gdp", 3), ("potential_gdp", 3), ("short_run_output", 1)))
    logs = [[round(float(np.log2(v)), 4) for v in one] for one in (actual, potential)]
    split = years.index(KNOWN) + 1
    hover = "%{x}<br>potential GDP: %{customdata:.3~g} trillion dollars"
    d.line(years[:split], logs[1][:split], INK, hover + "<br>estimate of the book", width=1.6, dash="dot", customdata=potential[:split])
    d.line(years[split - 1 :], logs[1][split - 1 :], INK, hover, width=1.8, customdata=potential[split - 1 :])
    d.line(years, logs[0], BLUE, "%{x}<br>actual GDP: %{customdata:.3~g} trillion dollars", customdata=actual)
    d.data.append({"type": "bar", "x": years, "y": gaps, "xaxis": "x2", "yaxis": "y2", "width": 0.8, "marker": {"color": GAP}, "hovertemplate": "%{x}<br>short-run output: %{y:.1f} percent<extra></extra>"})
    me = d.now("me")
    year = pick(me, d.table("years", years))
    gdp, trend, gap = (pick(me, d.table(i, v)) for i, v in (("gdp", actual), ("potential", potential), ("gap", gaps)))
    d.dot(year, calc("log2", gdp), color=BLUE, hover=words("<b>", NAME, "</b><br>actual GDP: ", gdp, " trillion dollars"))
    d.dot(year, gap, color=BLUE, panel="2", hover=words("<b>", NAME, "</b><br>short-run output: ", tenth(gap), " percent"))
    d.legend = [{"mark": "line", "text": "actual GDP", "color": BLUE, "show": True}, {"mark": "line", "text": "potential GDP", "color": INK, "show": True}, {"mark": "line", "text": "short-run output", "color": GAP, "show": True}]
    ticks = [1, 2, 4, 8, 16, 32]
    d.layout["xaxis"] = axis("Year", range=[1927, 2028], zeroline=False, anchor="y")
    d.layout["yaxis"] = axis("GDP (trillion dollars of 2022, ratio scale)", range=[-0.3, 5.1], tickvals=[float(np.log2(i)) for i in ticks], ticktext=[str(i) for i in ticks], zeroline=False, anchor="x")
    d.layout["xaxis2"] = axis("Year", range=[1927, 2028], zeroline=False, showgrid=False, anchor="y2")
    d.layout["yaxis2"] = axis("Short-run output, Ỹ (percent)", range=[-28, 40], anchor="x2", **ZERO)
    d.two_panels()
    d.layout["margin"] |= {"r": 20}
    first = words("In ", NAME, ", GDP was ", gdp, " trillion dollars, and potential GDP was ", trend, " trillion. So output was ", _place(gap), ".",
                  if_positive(calc("-", KNOWN - 0.5, year), f" Nobody published potential GDP for the years before {KNOWN}, so this number is an estimate of the book.", ""))  # fmt: skip
    d.source = f"Potential GDP before {KNOWN}, the dotted line, is an estimate of the book, and the short-run output of its first years is not reliable. {SOURCE}"
    return d.finish(
        f"Actual and potential GDP in the United States, {names[0]} to {names[-1]}",
        d.story([], [], "On the left, the two lines are hard to tell apart. Where on the right are the Great Depression, the Second World War, and the Great Recession?", [], first),
        [], [], "short-run output, equation (1): Ỹ<sub>t</sub> = (Y<sub>t</sub> − Ȳ<sub>t</sub>) / Ȳ<sub>t</sub>", places=places, height=420,
    )  # fmt: skip


__all__ = ["okun_graph", "output_graph", "phillips_graph"]
