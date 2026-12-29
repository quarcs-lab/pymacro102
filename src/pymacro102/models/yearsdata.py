"""True data for the laws of the short run and for unemployment: one point for each year, or one line over the years, for one country at a time."""

from __future__ import annotations

from functools import lru_cache

import pandas as pd

from pymacro102._data import BANK, BUDGET, IMF, LABOR, LEFT_OUT, OUTLOOK, PENN
from pymacro102._facts import Fact, Real, same, span, world
from pymacro102._live import THE_NAME, Graph, calc, if_positive, pick, words
from pymacro102._look import BLUE, GRAY
from pymacro102._say import hundredth, several, tenth
from pymacro102._words import clean, show, the
from pymacro102.models.truedata import (
    fitted,
    lines_of_country,
    natural_rate,
    path_beside_data,
    points_of_years,
    short_run_output,
)

FAST = 25  # percent: with more inflation than this, a change of inflation is not a matter of points any more
ENOUGH = 15  # years for a line of least squares, or 10 when the student chooses the years
TREND = "A trend is an estimate, and it is least reliable in the first and in the last years: there, even the sign of short-run output can be wrong."
FAR = 7  # percent: a larger distance from the own trend says more about the trend than about the economy


# The points ----------------------------------------------------------------------------------------------


def _gap(table: pd.DataFrame, country: str) -> tuple[pd.Series, bool]:
    """Short-run output, and True when it is not a trend of this library. The table of a student can have a few years of it."""
    found, known = short_run_output(table, country)
    if found.empty:
        given = table[table.country == country].set_index("year").output_gap.dropna()
        return given, bool(len(given))
    return found, known


def _okun(table: pd.DataFrame, country: str) -> pd.DataFrame:
    """x: short-run output, y: unemployment minus its natural rate, both by year."""
    gap, natural = _gap(table, country)[0], natural_rate(table, country)[0]
    rate = table[table.country == country].set_index("year").unemployment
    return pd.DataFrame({"x": gap, "y": rate - natural, "natural": natural}).dropna()


def _phillips(table: pd.DataFrame, country: str) -> pd.DataFrame:
    """x: short-run output, y: the change of inflation. `calm` is False in the years of very high inflation, or just after them."""
    prices = table[table.country == country].set_index("year").inflation.dropna()
    if prices.empty:
        return pd.DataFrame(columns=["x", "y", "prices", "calm"])
    prices = prices.reindex(range(int(prices.index[0]), int(prices.index[-1]) + 1))
    calm = (prices <= FAST) & (prices.shift() <= FAST)
    return pd.DataFrame({"x": _gap(table, country)[0], "y": prices.diff(), "prices": prices}).assign(calm=calm).dropna(subset=["x", "y"])


KINDS = {"okun": _okun, "phillips": _phillips}


def _collect(kind: str, table: pd.DataFrame, start: int | None, end: int | None, keep: tuple[str, ...] = ()) -> tuple[dict[str, pd.DataFrame], dict[str, int]]:
    """The points of every country with enough years, and how many years of high inflation are left out."""
    least = ENOUGH if start is None and end is None else 10
    needs = ["unemployment"] if kind == "okun" else ["inflation"]
    found, left = {}, {}
    for name in table.dropna(subset=needs).country.unique():
        t = KINDS[kind](table, name)
        t = t[(t.index >= (start or 0)) & (t.index <= (end or 9999))]
        calm = t[t.calm.astype(bool)] if kind == "phillips" else t
        if len(calm) >= (5 if name in keep else least):  # the table of a student can be short
            found[name], left[name] = calm, len(t) - len(calm)
    return found, left


@lru_cache
def _usual(kind: str, start: int | None, end: int | None) -> tuple[dict[str, pd.DataFrame], dict[str, int]]:
    return _collect(kind, world(), start, end)


def points(kind: str, real: Real | None) -> tuple[pd.DataFrame, dict[str, pd.DataFrame], dict[str, int]]:
    if real is None:
        return world(), *_usual(kind, None, None)
    if real.table is world():
        return real.table, *_usual(kind, real.start, real.end)
    return real.table, *_collect(kind, real.table, real.start, real.end, tuple(real.mine))


# The numbers of the models ---------------------------------------------------------------------------------


def _own_columns(real: Real, first: str) -> None:
    if real.has(first) and (real.has("output_gap") or real.has("growth")):
        return
    raise ValueError(f"This model needs the column {first} of your table, and output_gap or growth for short-run output. Your table has: {', '.join(real.own)}.")


def _window(t: pd.DataFrame, real: Real) -> pd.DataFrame:
    return t[(t.index >= (real.start or 0)) & (t.index <= (real.end or 9999))]


def _few(real: Real, count: int, what: str) -> ValueError:
    when = "in the years that you chose" if real.start or real.end else "in the data"
    return ValueError(
        f"There are too few years with short-run output and {what} for {the(real.country)}: {count} {when}, and this needs at least {10 if real.start or real.end else ENOUGH}. "
        "A trend needs at least 15 years. Choose other years with start= and end=, or another country."
    )


def _gap_columns(real: Real, official: bool) -> list[str]:
    """The columns behind short-run output. A trend also uses the real GDP of the Penn World Table, for the years before 1980."""
    return ["output_gap"] if official else ["growth"] if real.own else ["growth", "real_gdp"]


def _gap_fact(real: Real, value: float, year: int, official: bool) -> Fact:
    said = "a number of your table" if official and real.own else "official estimate" if official else "real GDP compared with its own trend"
    return real.fact(value, f"the short-run output of {year}, {said}", [year], *_gap_columns(real, official))


def _too_far(gap: float, year: int, official: bool) -> str:
    """A warning for a distance from the own trend that no economy keeps for long."""
    if official or abs(gap) <= FAR:
        return ""
    return f" For {year}, the estimate is {show(round(float(gap), 1)).replace('-', '−')} percent. This is very far from the trend: a deep crisis or a fast recovery in these years bends the trend itself, so do not trust this number."


def okun_numbers(real: Real) -> tuple[dict[str, Fact], str]:
    """Short-run output and the natural rate of the last year, the slope of least squares, and the two growth rates of the last year."""
    _own_columns(real, "unemployment")
    t = _window(_okun(real.table, real.country), real)
    if len(t) < (10 if real.start or real.end else ENOUGH):
        raise _few(real, len(t), "unemployment")
    (gaps, gap_known), known = _gap(real.table, real.country), natural_rate(real.table, real.country)[1]
    year, years = int(t.index[-1]), span((int(t.index[0]), int(t.index[-1])))
    slope, _, share = fitted(t.x, t.y)
    facts = {
        "Y_tilde": _gap_fact(real, t.x.iloc[-1], year, gap_known),
        "u_bar": real.fact(t.natural.iloc[-1], f"the natural rate of unemployment of {year}{'' if real.own else ', official estimate'}" if known else f"the trend of the unemployment rate in {year}", [year], "natural_unemployment" if known else "unemployment"),
    }
    note = ""
    if slope < 0:
        facts["slope"] = real.fact(-slope, f"the slope of least squares over {len(t)} years, {years}, with an R² of {share:.2f}", t.index, "unemployment", *_gap_columns(real, gap_known))
    else:
        note = f"In these data, unemployment was not lower when output was above potential (R² = {share:.2f}), so slope does not come from the data. "
    rates = real.all.set_index("year").growth if real.has("growth") else pd.Series(dtype=float)
    if pd.notna(rates.get(year)) and year - 1 in gaps.index:
        g = float(rates[year])
        facts["g"] = real.fact(g, f"the growth rate of real GDP of {year}", [year], "growth")
        facts["g_bar"] = real.fact(100 * ((1 + g / 100) * (1 + gaps[year - 1] / 100) / (1 + gaps[year] / 100) - 1), f"the growth rate of potential output of {year}, from g and the short-run output of two years", [year], "growth", *_gap_columns(real, gap_known))
    if not (gap_known and known):
        note += TREND + _too_far(t.x.iloc[-1], year, gap_known)
    return facts, note.strip()


def phillips_numbers(real: Real) -> tuple[dict[str, Fact], str]:
    """Inflation and short-run output of the last year with both. The slope of least squares is only in the note: the model keeps the ν of the book."""
    _own_columns(real, "inflation")
    whole = _window(_phillips(real.table, real.country), real)
    if whole.empty:
        raise _few(real, 0, "inflation")
    official, year = _gap(real.table, real.country)[1], int(whole.index[-1])
    facts = {"Y_tilde": _gap_fact(real, whole.x.iloc[-1], year, official), "past π": real.fact(whole.prices.iloc[-1], f"the inflation rate of {year}", [year], "inflation")}
    note, t = "", whole[whole.calm.astype(bool)]
    if len(t) >= 10:
        slope, _, share = fitted(t.x, t.y)
        fast = f", without {len(whole) - len(t)} years of inflation above {FAST} percent or just after it" if len(whole) > len(t) else ""
        note = f"The data do not set nu. The slope of least squares over {len(t)} years, {span((int(t.index[0]), int(t.index[-1])))}, is {show(round(slope, 2))}, with an R² of {share:.2f}{fast}. "
    return facts, (note + ("" if official else TREND + _too_far(whole.x.iloc[-1], year, official))).strip()


# Points of years -------------------------------------------------------------------------------------------


def _named(real: Real | None, country: str | None, kind: str, of: dict) -> None:
    """The country of the model needs its own points. A graph with too few of them says how many there are."""
    if real is None or country not in (None, real.country) or real.country in of or real.country in LEFT_OUT:
        return
    t = _window(KINDS[kind](real.table, real.country), real)
    t = t[t.calm.astype(bool)] if kind == "phillips" else t
    least = 5 if real.country in real.mine else 10 if real.start or real.end else ENOUGH
    calm = f" (without years of inflation above {FAST} percent)" if kind == "phillips" else ""
    raise ValueError(
        f"This graph needs one point for each year, and at least {least} years. For {the(real.country)}, there {'is' if len(t) == 1 else 'are'} {len(t) or 'none'}{calm}"
        f"{' in the years that you chose' if real.start or real.end else ''}. Choose other years with start= and end=, or another country."
    )


def _points(y: object) -> dict:
    """0.62 points"""
    return words(hundredth(calc("size", y)), " points")


def _share(fits: object) -> dict:
    """The R² in percent: 22, or less than 1."""
    return if_positive(fits, fits, "less than 1")


def okun_years(country: str | None, real: Real | None, slope: float) -> Graph:
    """Short-run output and cyclical unemployment of one country, one point for each year, with the line of Okun's law."""
    if real:
        _own_columns(real, "unemployment")
    table, of, _ = points("okun", real)
    _named(real, country, "okun", of)

    def first(d, facts: dict) -> dict:
        fit = facts["fit"]
        return words(
            "Each point is one of ", facts["count"], " years in ", THE_NAME, ", ", facts["begin"], " to ", facts["end"], ". In the line of least squares, unemployment was ", _points(fit),
            if_positive(fit, " higher", " lower"), " for each percent of output above potential. This line describes ", _share(facts["fits"]), " percent of the variation of cyclical unemployment.",
        )  # fmt: skip

    return points_of_years(
        table, of, country or (real.country if real else "Bolivia"), ("slope", slope, -1), title=words("Okun's law in ", THE_NAME), axes=("Short-run output, Ỹ (percent)", "Cyclical unemployment, u − ū (points)"),
        hover="short-run output: %{x:.1f} percent<br>cyclical unemployment: %{y:.1f} points", subtitle="Okun's law, equation (8): u<sub>t</sub> − ū<sub>t</sub> = −slope × Ỹ<sub>t</sub>",
        still="Move slope until the black line fits the points. Is the slope close to one half?", first=first, ends=6,
        source=f"Short-run output is an official estimate for the United States and for most members of the OECD. For other countries, it is real GDP compared with its own trend. The natural rate is an official estimate for the United States, and the trend of the unemployment rate elsewhere. {TREND} {_from(real, 'okun')}",
    )  # fmt: skip


def phillips_years(country: str | None, real: Real | None, nu: float) -> Graph:
    """Short-run output and the change of inflation of one country, one point for each year, with the Phillips curve."""
    if real:
        _own_columns(real, "inflation")
    table, of, left = points("phillips", real)
    _named(real, country, "phillips", of)

    def first(d, facts: dict) -> dict:
        fit, out = facts["fit"], pick(d.now("me"), d.table("left", [left[i] for i in sorted(of)]))
        return words(
            "Each point is one of ", facts["count"], " years in ", THE_NAME, ", ", facts["begin"], " to ", facts["end"], ". In the line of least squares, the change of inflation was ", _points(fit),
            if_positive(fit, " higher", " lower"), " for each percent of output above potential. This line describes ", _share(facts["fits"]), " percent of the variation.",
            if_positive(out, words(" The graph leaves out ", several(out, "year"), f" with inflation above {FAST} percent, then or in the year before."), ""),
        )  # fmt: skip

    return points_of_years(
        table, of, country or (real.country if real else "Bolivia"), ("ν", nu, 1), title=words("The Phillips curve in ", THE_NAME), axes=("Short-run output, Ỹ (percent)", "Change of inflation, Δπ (points)"),
        hover="short-run output: %{x:.1f} percent<br>change of inflation: %{y:.1f} points", subtitle="the Phillips curve without shocks, equation (5): Δπ<sub>t</sub> = ν̄ Ỹ<sub>t</sub>",
        still="Move nu until the black line fits the points. Which years stay far from it?", first=first, ends=6,
        source=f"Inflation is the one of consumer prices. Short-run output is an official estimate for the United States and for most members of the OECD. For other countries, it is real GDP compared with its own trend. {TREND} {_from(real, 'phillips')}",
    )  # fmt: skip


def _from(real: Real | None, kind: str) -> str:
    column = "unemployment" if kind == "okun" else "inflation"
    if real and real.own:
        return f"Data: your table for {the(real.country)}; the other countries: {OUTLOOK}; {IMF}; {BANK}"
    return "Data: " + "; ".join([OUTLOOK, BUDGET, IMF, PENN, *([LABOR] if column == "unemployment" else [BANK])])


# Unemployment and employment over the years ------------------------------------------------------------------


def unemployment_graph(model) -> Graph:
    """The unemployment rate of one country over the years, beside the natural rate of the bathtub model."""
    real: Real = model.true.real
    rates = real.values("unemployment", least=2).unemployment
    if len(rates) < 2:
        raise ValueError("A graph over the years needs at least two years. Choose an earlier start= or a later end=.")
    years = list(range(int(rates.index[0]), int(rates.index[-1]) + 1))
    where, mean = the(real.country), float(rates.mean())
    more = [([round(mean, 2)] * len(years), BLUE, "dash", "the average of the data")]
    natural, known = natural_rate(real.table, real.country)
    if known:
        more.append(([None if pd.isna(v) else round(float(v), 2) for v in natural.reindex(years)], GRAY, "dot", "an official estimate of the natural rate"))
    begin = model._before or model  # the sentence is about the numbers before a change
    book = all(i in model.true.book and same(begin[i], (model.of_data_all or model._numbers)[i]) for i in ("s", "f"))
    with_ = "s and f of the book" if book else f"s = {show(begin['s'])} and f = {show(begin['f'])}"
    first = (
        f"From {years[0]} to {years[-1]}, the unemployment rate of {where} was {show(round(mean, 1))} percent on average. It was lowest in {rates.idxmin()}, with {show(round(float(rates.min()), 1))} percent, and highest in {rates.idxmax()}, with {show(round(float(rates.max()), 1))} percent. "
        f"With {with_}, the natural rate of the model is {show(round(100 * begin['u*'], 1))} percent."
    )  # fmt: skip
    return path_beside_data(
        model, "u*", years, rates.reindex(years), title=f"Unemployment in {where}, {years[0]} to {years[-1]}", said="natural rate", axis_title="Unemployment (percent of the labor force)", unit=" percent", scale=100,
        first=first, still="Move s or f until the black line meets the average of the data. Can another pair of s and f give the same line?", more=tuple(more),
        note="The average of the data is only a rough guide to the natural rate." + (f" The official estimate comes from the {BUDGET}." if known else ""),
    )  # fmt: skip


def employment_graph(country: str) -> Graph:
    """The employment rate of one country over the years: the L of the labor market, as a share of all people of 15 years and older."""
    t = world().dropna(subset=["employment_rate"])
    rates = t.pivot(index="year", columns="country", values="employment_rate")

    def first(d, names: list[str]) -> dict:
        def of(what: str, make) -> dict:
            return pick(d.now("me"), d.table(what, [make(rates[i].dropna()) for i in names]))

        begin, end = (of(i, lambda r, n=n: clean(round(float(r.iloc[n]), 2))) for i, n in (("begin", 0), ("end", -1)))
        change = calc("-", end, begin)
        moved = if_positive(calc("-", calc("size", change), 0.05), words("This is ", tenth(calc("size", change)), if_positive(change, " points more.", " points less.")), "This is almost the same.")
        return words(
            "In ", of("first", lambda r: str(r.index[0])), ", ", tenth(begin), " percent of the people of 15 years and older in ", THE_NAME, " had a job. In ", of("last", lambda r: str(r.index[-1])), ", it was ", tenth(end), " percent. ", moved,
            " The highest share was in ", of("peak", lambda r: str(r.idxmax())), ", and the lowest one in ", of("trough", lambda r: str(r.idxmin())), ".",
        )  # fmt: skip

    return lines_of_country(
        t, {"employment rate": (rates, BLUE)}, country, title=words("Employment in ", THE_NAME), axis_title="People with a job (percent)", first=first,
        still="Which shift of labor demand or labor supply could stand behind a change of this line? The line alone cannot say which one.",
        source=f"The employment rate also changes when a population has more students or more retired people. The numbers are estimates of the International Labour Organization, and for many countries they rest on a few surveys. Data: {BANK}",
    )  # fmt: skip


__all__ = ["employment_graph", "okun_numbers", "okun_years", "phillips_numbers", "phillips_years", "unemployment_graph"]
