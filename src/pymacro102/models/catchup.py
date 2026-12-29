"""How fast do countries converge? The speed of convergence, Appendix E, and the Solow model with human capital, Appendix F."""

from __future__ import annotations

import inspect
import math

import numpy as np

from pymacro102._data import PENN10, data, find_country
from pymacro102._draw import Drawing
from pymacro102._facts import Fact, Real, Usual, refuse
from pymacro102._live import CLOCK, NAME, THE_NAME, Graph, calc, digits, if_positive, level, pick, when, words
from pymacro102._look import BLUE, GAP, GRAY, INK, SHIFT, axis
from pymacro102._say import first_of, is_at, percent, tenth
from pymacro102._steps import instead, moves, size
from pymacro102._words import the
from pymacro102.models._make import Book, bar
from pymacro102.models.diagram import path_steps
from pymacro102.models.growthdata import SCHOOLING, human_capital_graph, schooling_of
from pymacro102.models.ideas import grows
from pymacro102.models.realdata import cloud, named_points
from pymacro102.models.truedata import not_used, with_note

PER_WORKER = "output per effective worker"
FASTER = {
    "n": ("The population grows faster, so capital is spread over more workers", "The population grows more slowly, so capital is spread over fewer workers"),
    "g": ("Technology grows faster, so capital is spread over more effective workers", "Technology grows more slowly, so capital is spread over fewer effective workers"),
    "d": ("A larger share of capital wears out each year", "A smaller share of capital wears out each year"),
}  # fmt: skip
NO_STEADY_STATE = "Here n + g + d is not above zero, so there is no steady state."
RATES = {"n": bar("n"), "g": bar("g"), "d": bar("d"), "α": (r"\alpha", "α")}


def years_(x: object) -> dict:
    """1 year, 4.2 years"""
    return words(x, if_positive(is_at(x, 1), " year", " years"))


class Meeting(Book):
    """A model per effective worker. Its capital has to be spread over something, or it never stops growing."""

    def _solve(self) -> None:
        v = self._numbers
        if {"n", "g", "d"} <= v.keys() and not v["n"] + v["g"] + v["d"] > 1e-12:
            raise ValueError("n + g + d has to be larger than zero. Otherwise capital per effective worker never stops growing, and there is no steady state.")
        super()._solve()
        if v.get("n", 0) < 0 and {"g", "d"} <= v.keys():  # with a population that shrinks, the sliders stop before this sum is zero
            least = {i: min(m._numbers.get(i, v[i]) for m in (self, self._before) if m is not None) for i in "ngd"}
            d = min(least["d"], max(type(self).reach["d"][0], 0.005 - least["n"]))
            g = min(least["g"], max(0.0, 0.005 - least["n"] - d))
            self.reach = type(self).reach | {i: (low, type(self).reach[i][1]) for i, low in (("n", least["n"]), ("g", g), ("d", d))}


class Convergence(Meeting):
    """The way of an economy to its steady state: how fast does the gap close?"""

    function = "convergence"
    keywords = ("α", "n", "g", "d", "y")
    arguments = {"α": "alpha", "y": "start"}
    also = {"start": "y"}
    example = "β = (1 − α) (n + g + d)"
    positive = ("y", "d")
    limits = {
        "α": (0.05, 0.95, "It is the share of capital in income, so it is between zero and one."),
        "n": (-0.02, 0.1, "It is the growth rate of the population as a fraction, so 1 percent is n=0.01."),
        "g": (0, 0.1, "It is the growth rate of technology as a fraction, so 2 percent is g=0.02."),
        "d": (0.005, 0.3, "It is the share of capital that wears out in one year, so 5 percent is d=0.05."),
        "y": (0.02, 3, "It compares output with its steady state, so start=0.75 is three quarters of the steady state."),
    }
    meaning = {
        "α": "share of capital in income",
        "n": "population growth rate",
        "g": "growth rate of technology",
        "d": "depreciation rate",
        "y": "output per effective worker (steady state = 1)",
        "Δy": "change in one year",
        "β": "speed of convergence",
        "half_life": "half-life of the log gap near the steady state (years)",
        "exact_half_life": "half-life of the log gap from this start (years)",
    }
    shown = RATES | {"y": (r"\frac{\hat{y}_t}{\hat{y}^*}", "ŷ<sub>t</sub>/ŷ*"), "Δy": (r"\Delta \frac{\hat{y}}{\hat{y}^*}", "Δ(ŷ/ŷ*)"), "β": (r"\beta", "β"), "half_life": (r"t_{1/2}", "t<sub>1/2</sub>"), "exact_half_life": (r"t_{1/2}^{\text{exact}}", "t<sub>1/2</sub><sup>exact</sup>")}  # fmt: skip
    starts = {"y": (r"\frac{\hat{y}_0}{\hat{y}^*}", "ŷ<sub>0</sub>/ŷ*")}
    rows = [
        "β = (1 − α) (n + g + d)",
        "half_life = ln(2) / β",
        "exact_half_life = ln(1 + y^((1 − α) / (2 α))) / β",
        "Δy = (1 − (1 − y^((1 − α) / α)) exp(0 − β))^(α / (1 − α)) − y",
    ]
    axes = (("α", "β"), ("α", "half_life"), ("n", "β"), ("g", "β"), ("d", "β"), ("n", "half_life"), ("d", "half_life"), ("y", "exact_half_life"))
    reach = {"α": (0.2, 0.9), "n": (0.0, 0.04), "g": (0.0, 0.04), "d": (0.01, 0.12), "y": (0.1, 1.5)}
    graphs = {"path": "_draw_path", "speed": "_draw_speed", "data": "_draw_data", "countries": "_draw_world", "dispersion": "_draw_spread"}
    real_letters = ("n",)
    worlds = ("data", "countries", "dispersion")
    path_graph = "path"
    main = "y"
    years = 60
    when = 60

    def _draw_path(self) -> Graph:
        """The gap to the steady state over the years, exact and with the approximation of the book: Figure E.1."""
        d = Drawing(self)
        n = self.years
        near = [d.now(f"y^(exp(0 − {t} β))", year=0) for t in range(n + 1)]
        d.line(list(range(n + 1)), near, GAP, "year %{x}<br>approximation: %{y:.3~g}", width=1.6, dash="dot")
        half = d.now("exact_half_life", year=0)
        speed, life = tenth(percent(d.now("β"))), tenth(d.now("half_life"))
        same = "The steady state itself is another one now, but every number here is compared with it, so the line stays at 1. "
        path_steps(d, "y", n, PER_WORKER, [
            ("y", "The economy starts with more output, compared with its steady state", "The economy starts with less output, compared with its steady state", "The speed near the steady state is the same. An economy far below it grows faster than the approximation says, because its capital is scarce."),
            ("α", "Capital has a larger share, so diminishing returns are weaker", "Capital has a smaller share, so diminishing returns are stronger", same + "With weaker diminishing returns, convergence is slower."),
            *((i, *FASTER[i], same + "The more capital must be replaced each year, the faster the economy converges.") for i in "ngd"),
        ], 1, 1)  # fmt: skip
        gap = calc("size", calc("-", 1, d.now("y", year=0)))
        away = calc("-", gap, 0.0005)
        first = if_positive(d.now("n + g + d"), words("The gap is the difference in logs between output and its steady state. Near the steady state, it closes at a speed of ", speed, " percent a year, so half of it is gone after ", years_(life), ". ",
                      if_positive(away, words("From this start, it takes ", years_(tenth(half)), ", and output is then ", d.now("y^(1 / 2)", year=0), " times its steady state."), "This economy starts in its steady state, so there is no gap.")), NO_STEADY_STATE)  # fmt: skip
        made = d.path("y", n, rest=1, first=first, title=words("The way of ", d.place(), " to its steady state"), label="Output per effective worker, ŷ/ŷ*",
                      still=first_of((is_at(d.start("y", year=0), 1), "Move start to 0.5. How many years does it take until half of the log gap is gone?"), otherwise="Raise alpha, the share of capital. Does the gap close faster, or more slowly?"),
                      tell=[instead("the half-life near the steady state", tenth(d.start("half_life")), life, " years")])  # fmt: skip
        seen = if_positive(calc("least", away, calc("-", n, half)), 1, -1)  # an economy without a gap, or a very slow one, has no such point here
        d.dot(half, d.now("y^(1 / 2)", year=0), color=INK, hover=words("half of the log gap is closed<br>year ", tenth(half)), visible=if_positive(seen, True, False))
        d.note(half, d.now("y^(1 / 2)", year=0), if_positive(seen, words("half of the log gap: year ", tenth(half)), ""), INK, xanchor="left", yanchor=if_positive(calc("-", 1, d.now("y", year=0)), "top", "bottom"), xshift=8, yshift=if_positive(calc("-", 1, d.now("y", year=0)), -4, 4))
        made._picture.story["outcomes"] = []
        made._picture.legend = [*made._picture.legend, {"mark": "dots", "text": "approximation near the steady state", "color": GAP, "show": True}]
        made._picture.equations = [*d.equation("β"), *d.equation("half_life")]
        return made

    def _draw_speed(self) -> Graph:
        """The speed of convergence for every share of capital. Studies of conditional convergence find about 2 percent a year."""
        d = Drawing(self)
        d.line([0.05, 0.95], [0.02, 0.02], INK, "usual estimate of conditional convergence<br>2 percent a year", width=1.4, dash="dot")
        d.note(0.06, 0.02, "usual estimate of conditional convergence: 2 percent a year", INK, xanchor="left", yanchor="top", yshift=-2)
        crosses = calc("least", calc("-", d.start("0.95 (n + g + d)"), 0.02), calc("-", 0.02, d.start("0.05 (n + g + d)")))
        return d.curve("α", "β", ends=(0.05, 0.95), title=words("The speed of convergence in ", d.place()), still=if_positive(crosses, "Which share of capital gives a speed of 2 percent a year?", "Move alpha. Does a larger share of capital make convergence faster, or slower?"),
                       reasons={"α": ("Capital has a larger share, so diminishing returns are weaker", "Capital has a smaller share, so diminishing returns are stronger", "Weak diminishing returns mean slow convergence."), **{i: (*FASTER[i], "The more capital must be replaced each year, the faster the economy converges.") for i in "ngd"}})  # fmt: skip

    def _draw_world(self, country: str = "Bolivia") -> Graph:
        """Do poor countries grow faster? 84 countries, with every starting year."""
        return catching_up(country)

    def _draw_data(self, country: str | None = None) -> Graph:
        """The same graph as "countries", with the country of the model."""
        return with_note(catching_up(country or (self.true.country if self.true is not None else "Bolivia")), not_used(self))

    def _draw_spread(self) -> Graph:
        """Do the average incomes of countries move closer together? The variance of log GDP per person of 84 countries."""
        return spread_of_incomes()


def catching_up(country: str) -> Graph:
    """Growth until 2019 against income in the starting year, and the regression of Appendix E."""
    first_year, last_start, end = 1960, 2009, 2019
    gdp = data("catching up").pivot(index="year", columns="country", values="gdp_per_person")
    names = list(gdp.columns)
    me = find_country(country, names, "catching up", f" from {first_year} to {end}")
    d, places = cloud(me, names, {}, 0)
    starts = gdp.loc[first_year:last_start]
    logs = np.log(starts.to_numpy())
    goal = np.log(gdp.loc[end].to_numpy())
    long = (end - starts.index.to_numpy())[:, None]
    growth = 100 * (goal - logs) / long
    fits = []
    for x, y, years in zip(logs, growth / 100, long[:, 0], strict=True):
        X = np.column_stack([np.ones(len(x)), x])
        inverse = np.linalg.inv(X.T @ X)
        a, b = inverse @ X.T @ y
        left = y - X @ [a, b]
        n = len(x)
        error = math.sqrt((inverse @ (X.T * left**2) @ X @ inverse * n / (n - 2))[1, 1])  # robust, HC1
        speed = -math.log(1 + b * years) / years if 1 + b * years > 0 else math.nan
        fits.append((a, b, b / error, speed))
    a, b, t, speed = (np.array(i) for i in zip(*fits, strict=True))
    xs = pick(CLOCK, d.table("start", [[round(float(v), 3) for v in r] for r in logs / math.log(2)]))
    ys = pick(CLOCK, d.table("growth", [[round(float(v), 4) for v in r] for r in growth]))
    levels = pick(CLOCK, d.table("gdp", [[round(float(v)) for v in r] for r in starts.to_numpy()]))
    lines = {}
    ends = [8.5, 16.5]
    for k, place in enumerate(ends):
        lines[k] = pick(CLOCK, d.table(f"line{k}", [round(float(100 * (p + q * place * math.log(2))), 3) for p, q in zip(a, b, strict=True)]))
    d.line(ends, [lines[0], lines[1]], SHIFT, "")
    year = pick(CLOCK, [str(i) for i in starts.index])
    mine = [pick(d.now("me"), i) for i in (levels, ys)]
    named_points(d, xs, ys, names, levels, "GDP per person: %{customdata:,} dollars<br>growth: %{y:.1f} percent a year", words("<b>", NAME, "</b><br>GDP per person: ", mine[0], " dollars<br>growth: ", tenth(mine[1]), " percent a year"))
    d.legend = [{"mark": "line", "text": f"regression line of {len(names)} countries", "color": SHIFT, "show": True}]
    d.layout["xaxis"] = axis("GDP per person in the first year (dollars, ratio scale)", range=ends, tickvals=[math.log2(v) for v in (1000, 3000, 10000, 30000, 90000)], ticktext=["1,000", "3,000", "10,000", "30,000", "90,000"], zeroline=False)
    d.layout["yaxis"] = axis(f"Growth until {end} (percent a year)", range=[-7, 11])
    d.layout["margin"] |= {"r": 24}
    ratio, rate = pick(CLOCK, d.table("t", [round(float(v), 2) for v in t])), pick(CLOCK, d.table("speed", [round(100 * float(v), 2) if math.isfinite(v) else 0 for v in speed]))
    told = words("From ", year, f" to {end}, ", grows(words("GDP per person of ", THE_NAME), tenth(mine[1]), " a year", "grew", "fell", "was almost the same in the first and in the last year"), ". ",
                 if_positive(calc("-", -CRITICAL, ratio), words("The line falls, and the slope is statistically significant: poorer countries grew faster on average. The speed of absolute convergence is ", rate, " percent a year."),
                             if_positive(calc("-", ratio, CRITICAL), "The line rises, and the slope is statistically significant: richer countries grew faster on average.", "The slope is not statistically different from zero: these data do not show that poorer countries grew faster or more slowly.")))  # fmt: skip
    d.source = f"{SAMPLE} Growth is the average change of the logarithm, as in the regression. A slope is significant when its robust t statistic is above {CRITICAL} or below −{CRITICAL}. Data: {PENN10}"
    return d.finish(f"Do poor countries grow faster? {len(names)} countries", d.story([], [], "", [], words(told, if_positive(CLOCK, "", " Press Play for later starting years."))), [], [], "growth = a + λ ln(GDP per person in the first year)",
                    places=places, clock={"last": last_start - first_year, "zero": first_year, "unit": "from", "pace": 300}, height=500)  # fmt: skip


CRITICAL = 1.99  # the 97.5 percent point of the t distribution with 82 degrees of freedom
SAMPLE = "The countries have complete data from 1960. Oil producers and countries with fewer than 1 million people are left out."
CHI2_83 = (59.69175303, 110.09023807)  # the 2.5 and 97.5 percent points of the chi-squared distribution with 83 degrees of freedom


def same_variance(x: np.ndarray, y: np.ndarray) -> float:
    """The p value of the test of Pitman and Morgan: is the variance the same in two years of the same countries?

    The covariance of the sum and the difference is the difference of the two variances, so the test asks if the sum and the difference are correlated.
    """
    total, change = x + y, y - x
    r = float(np.corrcoef(total, change)[0, 1])
    free = len(x) - 2
    return two_sided(r * math.sqrt(free / (1 - r * r)), free)


def two_sided(t: float, free: int) -> float:
    """The two-sided p value of the t distribution, with an even number of degrees of freedom (a finite sum, so no other package is needed)."""
    c2 = free / (free + t * t)
    s = abs(t) / math.sqrt(free + t * t)
    term = total = 1.0
    for k in range(1, free // 2):
        term *= (2 * k - 1) / (2 * k) * c2
        total += term
    return max(0.0, 1 - s * total)


def rounded_p(p: object) -> object:
    """0.21, and 0.035 for a small one. Beside the limit of 0.05, it needs one more digit: 0.0496."""
    small = if_positive(calc("-", 5e-4, size(calc("-", p, 0.05))), p, calc("/", calc("round", calc("*", p, 1000)), 1000))
    return if_positive(calc("-", p, 0.095), digits(p), small)


def spread_of_incomes() -> Graph:
    """The variance of log income in every year, and what catching up alone would do from a starting year: Section E.9 and E.10."""
    first_year, last_start, end = 1960, 2009, 2019
    gdp = data("catching up").pivot(index="year", columns="country", values="gdp_per_person").loc[first_year:end]
    logs = np.log(gdp.to_numpy())
    years, count = [int(i) for i in gdp.index], gdp.shape[1]
    if count != 84:
        raise ValueError("The interval of this graph needs the 84 countries of the book.")
    spread = logs.var(axis=1, ddof=1)
    low, high = (count - 1) * spread / CHI2_83[1], (count - 1) * spread / CHI2_83[0]
    pulled, shocks, chance = [], [], []
    for k in range(last_start - first_year + 1):  # the variance of the last year has two parts, equation (10)
        x, y = logs[k], logs[-1]
        slope = np.cov(x, y)[0, 1] / spread[k]
        pulled.append(float(slope**2 * spread[k]))
        shocks.append(float(spread[-1] - pulled[-1]))
        chance.append(same_variance(x, y))
    d, _ = cloud(gdp.columns[0], list(gdp.columns), {}, 0)
    rounded = [round(float(v), 4) for v in spread]
    d.data.append({"type": "scatter", "mode": "lines", "x": [*years, *years[::-1]], "y": [round(float(v), 4) for v in [*high, *low[::-1]]], "fill": "toself", "fillcolor": "rgba(21,101,192,0.13)", "line": {"width": 0}, "hoverinfo": "skip"})
    d.line(years, rounded, BLUE, "year %{x}<br>variance: %{y:.3~f}")
    year = calc("+", first_year, CLOCK)
    was, alone, new = (pick(CLOCK, d.table(i, [round(v, 6) for v in t])) for i, t in (("was", [float(v) for v in spread[: last_start - first_year + 1]]), ("alone", pulled), ("new", shocks)))
    d.line([year, end], [was, alone], SHIFT, "without new shocks", width=1.8, dash="dot")
    d.dot(year, was, color=BLUE, hover=words("<b>year ", pick(CLOCK, [str(i) for i in years[: last_start - first_year + 1]]), "</b><br>variance: ", was))
    d.dot(end, alone, color=SHIFT, hover=words("without new shocks: ", alone))
    d.legend = [{"mark": "line", "text": "variance, with its 95 percent interval", "color": BLUE, "show": True}, {"mark": "dots", "text": f"the way to {end} without new shocks in each country", "color": SHIFT, "show": True}]
    d.layout["xaxis"] = axis("Year", range=[first_year - 1, end + 2], zeroline=False)
    d.layout["yaxis"] = axis("Variance of log GDP per person", range=[0, 2.8])
    d.layout["margin"] |= {"r": 24}
    start = pick(CLOCK, [str(i) for i in years[: last_start - first_year + 1]])
    rose = calc("-", round(float(spread[-1]), 6), was)
    p = pick(CLOCK, d.table("p", [round(v, 4) for v in chance]))
    clear = calc("-", 0.05, p)
    told = words("From ", start, f" to {end}, the variance ", if_positive(rose, "rises", "falls"), " from ", digits(was), f" to {spread[-1]:.2f}: the average incomes of these countries move ", if_positive(rose, "farther apart", "closer together"), ". ",
                 if_positive(clear, "This change is statistically clear", "This change is not statistically clear"), ": in the paired test, p ", if_positive(calc("-", 0.001, p), "is below 0.001", words("= ", rounded_p(p))), ". ",
                 "Without new shocks, the variance would be ", digits(alone), ", because ", if_positive(calc("-", was, alone), "poorer", "richer"), " countries of this sample grew faster on average. New shocks in each country add ", digits(new), ".", if_positive(CLOCK, "", " Press Play for later starting years."))  # fmt: skip
    d.source = f"The variance measures the spread between countries. Each country counts once, and inequality inside a country is not in it. Both years hold the same countries, so the test of Pitman and Morgan for paired data compares them, and not the two intervals. A start at the highest variance, chosen after a look at the data, finds a fall too easily. The interval and the test assume that log incomes have a normal distribution. {SAMPLE} Data: {PENN10}"
    return d.finish(f"Do the average incomes of countries move closer together? {count} countries", d.story([], [], "", [], told), [], [], "variance in the last year = (1 + λT)² × variance in the first year + T² × variance of the shocks",
                    clock={"last": last_start - first_year, "zero": first_year, "unit": "from", "pace": 300}, height=460)  # fmt: skip


def convergence(
    alpha: float = 1 / 3, n: float = Usual(0.01), g: float = 0.02, d: float = 0.05, start: float = 0.75, name: str | None = None,
    country: str | None = None, period: tuple[int, int] | None = None, data: object = None, **other,
) -> Convergence:  # fmt: skip
    """The speed of convergence, Appendix E: how fast an economy closes the gap to its steady state.

    pm.convergence().plot()                                the gap over the years, and its half-life
    pm.convergence().change(alpha=0.75).plot()             a larger share of capital means slower convergence
    pm.convergence(start=0.25).plot()                      an economy far below its steady state
    pm.convergence().plot("speed")                         which share of capital gives the speed in the data?
    pm.convergence().plot("countries", country="Japan")    do poor countries grow faster? Press Play.
    pm.convergence().plot("dispersion")                    do the average incomes of countries move closer together?

    With true data:

    japan = pm.convergence(country="Japan")                population growth of Japan, 1990 to 2023
    japan.plot()                                           the speed of convergence with this number
    japan.plot("data")                                     Japan among 84 countries: did the poorer ones grow faster?
    japan.sources()                                        where each number comes from

    alpha: share of capital in income
    n: population growth rate
    g: growth rate of technology
    d: depreciation rate
    start: output per effective worker in year 0, compared with its steady state. 0.75 is three quarters of it.
    name: the name of the economy
    country: a real country, such as "Japan" or "JPN". Then the data set n. No data measure the distance to a steady state,
        so start is still your number.
    period: the first and the last year of the data, such as period=(1960, 1990). Without it, all years since 1990.
        In the other models, these are start= and end=. Here, start is the output of year 0.
    data: your own table, with the columns year and population (millions of people)

    The graphs are "path", "speed", "data", "countries", and "dispersion". "data" is the graph "countries" with your country.
    """
    if other:
        wrong = next(iter(other))
        hint = f"For the years of the data, write period=(1990, {other['end']})." if wrong == "end" else "Its arguments are alpha, n, g, d, start, name, country, period, and data."
        raise TypeError(f"convergence() has no argument {wrong}. {hint}")
    if country is not None or data is not None or period is not None:
        refuse(country, data, n=n)
        if period is not None and (not isinstance(period, (tuple, list)) or len(period) != 2):
            raise ValueError(f"period needs two years, such as period=(1960, 1990), and not {period!r}.")
        if isinstance(start, int) and start > 1000:
            raise ValueError(f"In this model, start is the output of year 0, compared with the steady state. For the years of the data, write period=({start}, 2023).")
        if country is None and data is None:
            raise ValueError('period chooses the data of a real country, for example pm.convergence(country="Bolivia", period=(1960, 1990)).')
        real = Real(country, *(period or (None, None)), data)
        facts = {"n": real.growth("population", 0.01)}
        real.fits(Convergence, facts)
        made = Convergence.make(name or real.country, α=alpha, n=facts["n"] if facts["n"] is not None else n, g=g, d=d, y=start)
        return real.tell(made, facts, "No data measure the distance to a steady state.")
    return Convergence.make(name or "Islandia", α=alpha, n=n, g=g, d=d, y=start)


_shown = inspect.signature(convergence)  # help() and the website show only the arguments that exist
convergence.__signature__ = _shown.replace(parameters=[p for p in _shown.parameters.values() if p.name != "other"])


# Human capital --------------------------------------------------------------------------------------


SAVE = {
    "s_K": ("The economy invests a larger share of output in physical capital", "The economy invests a smaller share of output in physical capital"),
    "s_H": ("The economy invests a larger share of output in human capital", "The economy invests a smaller share of output in human capital"),
    "α": ("Physical capital has a larger share in income", "Physical capital has a smaller share in income"),
    "β": ("Human capital has a larger share in income", "Human capital has a smaller share in income"),
    "k": ("The economy starts with more physical capital", "The economy starts with less physical capital"),
    "h": ("The economy starts with more human capital", "The economy starts with less human capital"),
}  # fmt: skip


class AugmentedSolow(Meeting):
    """The Solow model with physical and human capital, of Mankiw, Romer, and Weil."""

    function = "augmented_solow"
    keywords = ("s_K", "s_H", "n", "g", "d", "α", "β", "k", "h")
    arguments = {"α": "alpha", "β": "beta", "k": "k0", "h": "h0"}
    also = {"k0": "k", "h0": "h", "k_0": "k", "h_0": "h"}
    example = "Δk = s_K y − (n + g + d) k"
    positive = ("s_K", "s_H", "d", "k", "h", "α")
    parts = ("s_K", "s_H", "d")
    limits = {
        "α": (0.05, 0.6, "It is the share of physical capital in income. Together with beta it must stay below one."),
        "β": (0.0, 0.39, "It is the share of human capital in income. Together with alpha it must stay below one."),
        "n": (-0.02, 0.1, "It is the growth rate of the population as a fraction, so 1 percent is n=0.01."),
        "g": (0, 0.1, "It is the growth rate of technology as a fraction, so 2 percent is g=0.02."),
    }
    meaning = {
        "s_K": "investment rate in physical capital",
        "s_H": "investment rate in human capital",
        "n": "population growth rate",
        "g": "growth rate of technology",
        "d": "depreciation rate",
        "α": "share of physical capital in income",
        "β": "share of human capital in income",
        "k": "physical capital per effective worker",
        "h": "human capital per effective worker",
        "y": "output per effective worker",
        "Δk": "change in physical capital",
        "Δh": "change in human capital",
        "k*": "steady state of physical capital",
        "h*": "steady state of human capital",
        "y*": "steady state of output per effective worker",
        "λ": "speed of convergence",
        "λ_S": "speed of convergence without human capital",
        "half_life": "half-life of the log gap (years)",
    }
    shown = RATES | {
        "s_K": bar("s", "K"), "s_H": bar("s", "H"), "β": (r"\beta", "β"), "k": (r"\hat{k}_t", "k̂<sub>t</sub>"), "h": (r"\hat{h}_t", "ĥ<sub>t</sub>"), "y": (r"\hat{y}_t", "ŷ<sub>t</sub>"),
        "Δk": (r"\Delta \hat{k}_{t+1}", "Δk̂<sub>t+1</sub>"), "Δh": (r"\Delta \hat{h}_{t+1}", "Δĥ<sub>t+1</sub>"), "k*": (r"\hat{k}^*", "k̂*"), "h*": (r"\hat{h}^*", "ĥ*"), "y*": (r"\hat{y}^*", "ŷ*"),
        "λ": (r"\lambda", "λ"), "λ_S": (r"\lambda_S", "λ<sub>S</sub>"), "half_life": (r"t_{1/2}", "t<sub>1/2</sub>"),
    }  # fmt: skip
    starts = {"k": (r"\hat{k}_0", "k̂<sub>0</sub>"), "h": (r"\hat{h}_0", "ĥ<sub>0</sub>")}
    rows = [
        "y = k^α h^β",
        "Δk = s_K y − (n + g + d) k",
        "Δh = s_H y − (n + g + d) h",
        "k* = (s_K^(1 − β) s_H^β / (n + g + d))^(1 / (1 − α − β))",
        "h* = (s_K^α s_H^(1 − α) / (n + g + d))^(1 / (1 − α − β))",
        "y* = (k*)^α × (h*)^β",
        "λ = (1 − α − β) (n + g + d)",
        "λ_S = (1 − α) (n + g + d)",
        "half_life = ln(2) / λ",
    ]
    axes = (("s_K", "y*"), ("s_H", "y*"), ("n", "y*"), ("s_K", "k*"), ("s_H", "h*"), ("s_K", "h*"), ("β", "λ"), ("α", "λ"), ("n", "λ"), ("d", "λ"), ("k", "y"), ("h", "y"))
    reach = {"s_K": (0.05, 0.4), "s_H": (0.02, 0.25), "n": (0.0, 0.04), "g": (0.0, 0.04), "d": (0.01, 0.08), "α": (0.2, 0.45), "β": (0.0, 0.39), "k": 3.0, "h": 3.0}
    graphs = {"path": "_draw_path", "investment rate": "_draw_rate", "speed": "_draw_speed", "data": "_draw_data"}
    real_letters = ("s_K", "s_H", "n")
    worlds = ("data",)
    path_graph = "path"
    main = "y"
    years = 150
    when = 150

    def _draw_path(self) -> Graph:
        """Output per effective worker over the years, after a change."""
        d = Drawing(self)
        n = self.years
        rest, was = d.now("y*"), d.start("y*")
        both = ("The higher output pays for more investment in both kinds of capital, so in each later year, there is more physical and human capital than without the change.", "The lower output pays for less investment in both kinds of capital, so in each later year, there is less physical and human capital than without the change.")
        both = {i: moves(d, i, *both) for i in ("s_K", "s_H")}
        later = {
            **both, "α": "The steady state is another one now, and capital adjusts year by year.", "β": "The steady state is another one now, and capital adjusts year by year.",
            "k": "The start does not change the steady state, so both paths come together.", "h": "The start does not change the steady state, so both paths come together.",
        }  # fmt: skip
        path_steps(d, "y", n, PER_WORKER, [(i, *(SAVE | FASTER)[i], later.get(i, "The steady state is another one now, and capital adjusts year by year.")) for i in self.keywords], rest, was)
        made = d.path("y", n, rest=rest, title=words("The transition of ", d.place()), first=if_positive(d.now("n + g + d"), words("Output per effective worker is ", d.now("y", year=0), " in year 0, and its steady state is ", rest, ". Near it, the log gap closes at a speed of ", tenth(percent(d.now("λ"))), " percent a year, so half of it is gone after ", years_(tenth(d.now("half_life"))), "."), NO_STEADY_STATE),
                      still="Raise s_K, the investment rate in physical capital. How much of the way is left after 50 years?",
                      tell=[instead(f"{PER_WORKER} after {n} years", d.start("y", year=n), d.now("y", year=n))])  # fmt: skip
        made._picture.story["outcomes"] = []
        made._picture.equations = [row for i in ("Δk", "Δh", "y*") for row in d.equation(i)]
        return made

    def _draw_rate(self) -> Graph:
        """The effect of the investment rate on the steady state, with and without human capital."""
        d = Drawing(self)
        low, high = 0.05, 0.4
        here = d.start("s_K")
        xs = d.sweep("s_K", low, high, "s_K")
        base = d.start("y*")
        old = d.sweep("s_K", low, high, "y*", start=True)
        new = d.sweep("s_K", low, high, "y*")
        power = d.sweep("s_K", low, high, "s_K^(α / (1 − α))")
        scale = calc("/", d.now("y*", at={"s_K": here}), d.now("s_K^(α / (1 − α))", at={"s_K": here}))
        plain = calc("*", power, scale)
        d.line(xs, plain, GRAY, "without human capital<br>s_K = %{x:.3~g}<br>ŷ* = %{y:.3~g}", width=2, dash="dash")
        d.old(xs, old, new, BLUE, "before<br>s_K = %{x:.3~g}<br>ŷ* = %{y:.3~g}")
        d.line(xs, new, BLUE, "with human capital<br>s_K = %{x:.3~g}<br>ŷ* = %{y:.3~g}")
        less = calc("*", d.now("s_K^(α / (1 − α))"), scale)
        d.dot(d.now("s_K"), less, "", color=GRAY, hover=words("without human capital<br>ŷ* = ", less))
        d.old_dot(here, base, (d.now("s_K"), d.now("y*")))
        d.dot(d.now("s_K"), d.now("y*"), "", color=BLUE, hover=words("s_K = ", d.now("s_K"), "<br>ŷ* = ", d.now("y*")))
        e, e0 = d.now("α / (1 − α − β)"), d.now("α / (1 − α)")
        d.legend = [{"mark": "line", "text": "with human capital", "color": BLUE, "show": True}, {"mark": "line", "text": "without human capital", "color": GRAY, "show": True}]
        top = level(1.15 * d.value_of(d.start("y*", at={"s_K": high})), calc("*", calc("max", new), 1.05))
        d.layout["xaxis"] = axis("Investment rate in physical capital, s_K", range=[0, high])
        d.layout["yaxis"] = axis("Steady state of output, ŷ*", range=[0, top])
        d.layout["margin"] |= {"r": 24}
        none = calc("-", 1e-9, d.now("β"))
        first = if_positive(none, words("With beta = 0, human capital does not count in production, so the two models are the same: one percent more investment raises the steady state of output by ", e, " percent."), words("One percent more investment raises the steady state of output by ", e, " percent with human capital, and by only ", e0, " percent without it. More physical capital raises output, and a part of this output becomes human capital.", when(["s_K"], when(["s_H", "n", "g", "d", "α", "β"], "", words(" The two curves go through the same point at the investment rate of the start. Without human capital, the steady state is now ", less, ", and not ", d.now("y*"), ".")), "")))
        letters = ["s_K", "s_H", "n", "g", "d", "α", "β"]
        return d.finish(words("Investment and income in ", d.place()), d.story([d.outcome("y*")], letters, first_of((is_at(d.start("β"), 0), "Raise beta to 0.3. What happens to the two curves?"), otherwise="Lower beta to zero. What happens to the two curves?"), [], first), d.sliders(letters, ("s_K",)), [*d.equation("y*")])

    def _draw_speed(self) -> Graph:
        """How long convergence takes, with and without human capital: an economy at 80 percent of its steady state."""
        d = Drawing(self)
        n = 100
        years = list(range(n + 1))

        def path(of: str, letter: str) -> list:
            return [getattr(d, of)(f"0.8^(exp(0 − {t} {letter}))", year=0) for t in years]

        plain, now = path("now", "λ_S"), path("now", "λ")
        d.line([0, n], [1, 1], INK, "steady state", width=1.3, dash="dot")
        d.note(n, 1, "steady state", INK, xanchor="right", yanchor="bottom", yshift=2)
        d.line(years, plain, GRAY, "without human capital<br>year %{x}: %{y:.3~g}", width=2, dash="dash")
        d.old(years, path("start", "λ"), now, BLUE, "before<br>year %{x}: %{y:.3~g}")
        d.line(years, now, BLUE, "with human capital<br>year %{x}: %{y:.3~g}")
        life = {k: calc("/", math.log(2), d.now(i)) for k, i in (("with", "λ"), ("without", "λ_S"))}
        half = 0.8**0.5
        for k, color in (("without", GRAY), ("with", BLUE)):
            d.dot(life[k], half, color=color, hover=words(f"{k} human capital<br>half of the log gap is closed<br>year ", tenth(life[k])))
            d.note(life[k], half, words("half-life ", tenth(life[k])), color, xanchor="left" if k == "with" else "right", yanchor="top" if k == "with" else "bottom", xshift=8 if k == "with" else -8, yshift=-2 if k == "with" else 2)
        d.legend = [{"mark": "line", "text": "with human capital", "color": BLUE, "show": True}, {"mark": "line", "text": "without human capital", "color": GRAY, "show": True}]
        d.layout["xaxis"] = axis("Year", range=[0, n])
        d.layout["yaxis"] = axis("Output, compared with its steady state", range=[0.78, 1.02])
        d.layout["margin"] |= {"r": 24}
        first = if_positive(d.now("n + g + d"), words("With human capital, the log gap closes at a speed of ", tenth(percent(d.now("λ"))), " percent a year, and half of it is gone after ", years_(tenth(life["with"])), ". Without human capital, the speed is ", tenth(percent(d.now("λ_S"))), " percent, and it takes ", years_(tenth(life["without"])), "."), NO_STEADY_STATE)
        letters = ["α", "β", "n", "g", "d"]
        return d.finish(words("How fast does ", d.place(), " converge?"), d.story([], letters, first_of((is_at(d.start("β"), 0), "With beta = 0, the two models are the same. Raise beta to 0.3. Which of the two converges faster?"), otherwise="The usual estimate of conditional convergence is 2 percent a year. Which of the two models is closer to it?"), [], first), d.sliders(letters), [*d.equation("λ"), *d.equation("λ_S")])

    def _draw_data(self, country: str | None = None) -> Graph:
        """The steady state of the model beside the income of many countries, with and without human capital."""
        real = self.true.real if self.true is not None else None
        v = self._numbers
        return with_note(human_capital_graph(country, real, v.get("α", 1 / 3), v.get("β", 1 / 3), v.get("g", 0.02) + v.get("d", 0.03)), not_used(self, "α", "β", "g", "d"))


def school_fact(row, period: tuple[int, int]) -> Fact:
    """s_H of a country: the average share of the people of working age who were in secondary school."""
    years, all_ = int(row.schooling_years), period[1] - period[0] + 1
    gaps = f" ({years} {'year' if years == 1 else 'years'} with data)" if years < all_ else ""
    return Fact(row.schooling / 100, f"the average share of the people of working age who were in secondary school, {period[0]} to {period[1]}{gaps}", period, years, ("schooling",), SCHOOLING)


def augmented_solow(
    s_K: float = Usual(0.2), s_H: float = Usual(0.1), n: float = Usual(0.01), g: float = 0.02, d: float = 0.03, alpha: float = 1 / 3, beta: float = 1 / 3, k0: float | None = None, h0: float | None = None, name: str | None = None,
    country: str | None = None, start: int | None = None, end: int | None = None, data: object = None,
) -> AugmentedSolow:  # fmt: skip
    """The Solow model with human capital, Appendix F: the economy invests in machines and in people.

    pm.augmented_solow().change(s_K=0.3).plot()         the transition after a rise in the investment rate
    pm.augmented_solow().change(s_H=0.15).plot()        more investment in human capital
    pm.augmented_solow().plot("investment rate")        why the investment rate matters more with human capital
    pm.augmented_solow().plot("speed")                  why convergence is slower with human capital

    With true data:

    bolivia = pm.augmented_solow(country="Bolivia")     investment, schooling, and population growth of Bolivia, 1990 to 2023
    bolivia.plot("investment rate")                     the steady state for every investment rate
    bolivia.plot("data")                                the income that the model predicts, beside the one in the data
    bolivia.sources()                                   where each number comes from

    s_K: investment rate in physical capital
    s_H: investment rate in human capital
    n: population growth rate
    g: growth rate of technology
    d: depreciation rate
    alpha: share of physical capital in income
    beta: share of human capital in income
    k0, h0: physical and human capital per effective worker in year 0. Without them, the economy starts in its steady state.
    name: the name of the economy
    country: a real country, such as "Bolivia" or "BOL". Then the data set s_K, s_H, and n. s_H is the share of the people of
        working age who are in secondary school, the measure of the authors of this model. The data have it for two periods, 1960 to
        1985 and 1990 to 2023, and the function takes the period that shares most years with yours. When a country has no schooling
        data, as Japan before 1990, s_H stays yours.
    start, end: the first and the last year of the data for s_K and n. Without them, all years since 1990.
    data: your own table, with the columns year, investment_rate (percent of GDP), and population (millions of people). Schooling is
        no column of it, so write s_H= yourself. With gdp_per_person, a country of the list also stands in the graph "data".

    The graphs are "path", "investment rate", "speed", and "data".
    """
    if country is not None or data is not None or start is not None or end is not None:
        refuse(country, data, s_K=s_K, n=n)
        real = Real(country, start, end, data)
        row, period = schooling_of(real.country, start, end) if not real.own or real.country not in real.mine else (None, (0, 0))
        facts = {"s_K": real.mean("investment_rate", 0.01), "n": real.growth("population", 0.01)}
        if row is not None:
            refuse(country, data, s_H=s_H)
            facts["s_H"] = school_fact(row, period)
        real.fits(AugmentedSolow, facts)
        numbers = {"s_K": s_K, "s_H": s_H, "n": n} | {i: v for i, v in facts.items() if v is not None}
        made = augmented_solow(**numbers, g=g, d=d, alpha=alpha, beta=beta, k0=k0, h0=h0, name=name or real.country)
        derived = {i: "the steady state with the first numbers of this economy" for i, v in (("k", k0), ("h", h0)) if v is None}
        note = {tuple(f"={i}" for i in made._numbers): "The economy starts in its steady state."} if len(derived) == 2 else {}
        if row is None and not real.own:
            note[()] = f"The data have no schooling of {the(real.country)} for {period[0]} to {period[1]}."
        return real.tell(made, facts, note, derived)
    name = name or "Islandia"
    first = AugmentedSolow.make(name, s_K=s_K, s_H=s_H, n=n, g=g, d=d, α=alpha, β=beta, k=1, h=1)
    return AugmentedSolow.make(name, s_K=s_K, s_H=s_H, n=n, g=g, d=d, α=alpha, β=beta, k=first["k*"] if k0 is None else k0, h=first["h*"] if h0 is None else h0)


__all__ = ["AugmentedSolow", "Convergence", "augmented_solow", "convergence"]
