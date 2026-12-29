"""Growth accounting and development accounting, Appendix D: which part of growth, or of the distance to the United States, comes from capital, labor, and productivity."""

from __future__ import annotations

from functools import lru_cache

import pandas as pd

from pymacro102._data import LEFT_OUT, PENN, data, find_country
from pymacro102._draw import Drawing
from pymacro102._facts import OWN as MINE
from pymacro102._facts import Real, Usual, refuse
from pymacro102._live import NAME, THE_NAME, Graph, calc, if_positive, level, pick, words
from pymacro102._look import ALONG, BLUE, GAP, INK, SHIFT, axis
from pymacro102._say import first_of, tenth
from pymacro102._steps import Steps, change, goes, moves
from pymacro102._steps import grows as growth_of
from pymacro102._words import show, the
from pymacro102.models._make import Book
from pymacro102.models.ideas import grows
from pymacro102.models.realdata import cloud, named_points
from pymacro102.models.truedata import not_used, with_note

LABOR = ("persons", "hours", "quality")
PARTS = (("capital", BLUE), ("labor", SHIFT), ("total factor productivity", ALONG))
FIRST, LAST = 1970, 2023
SHARE = 0.33  # the share of capital of Appendix D, the same for all real countries
OWN = 1 / 3  # and the one of an economy with own numbers


def _share_of(model: Book) -> float:
    """The share of capital in the graph of all countries: 0.33 as in the book, or the one that the student gave."""
    own = model._values.get("α", SHARE)
    return SHARE if own == getattr(model, "usual", None) else own


def _all_years(years: list[int]) -> str:
    return str(years[0]) if len(years) == 1 else ", ".join(map(str, years[:-1])) + f" and {years[-1]}"


@lru_cache
def _rates(labor: str) -> pd.DataFrame:
    """Growth of output, capital, and labor in percent, one row for each country and year."""
    t = data("accounting").sort_values(["country", "year"])
    work = t.workers * (t.hours if labor != "persons" else 1) * (t.human_capital if labor == "quality" else 1)
    t = t.assign(work=work)
    rates = t.groupby("country")[["gdp", "capital", "work"]].pct_change(fill_method=None) * 100
    return pd.DataFrame({"country": t.country, "year": t.year, "g_Y": rates.gdp, "g_K": rates.capital, "g_L": rates.work}).dropna()


def _check_labor(labor: str) -> None:
    if labor not in LABOR:
        raise ValueError(f"labor is one of {', '.join(repr(i) for i in LABOR)}, and not {labor!r}.")


class GrowthAccounting(Book):
    """Growth of output, split into the parts of capital, labor, and productivity."""

    function = "growth_accounting"
    book_for_real = {"α": SHARE}
    keywords = ("g_Y", "g_K", "g_L", "α")
    arguments = {"α": "alpha"}
    example = "g_A = g_Y − α g_K − (1 − α) g_L"
    limits = {"α": (0, 1, "It is the share of capital in income, so it is between zero and one.")}
    meaning = {
        "g_Y": "growth of output (percent)",
        "g_K": "growth of capital (percent)",
        "g_L": "growth of labor (percent)",
        "α": "share of capital in income",
        "from capital": "growth that comes from capital (points)",
        "from labor": "growth that comes from labor (points)",
        "g_A": "growth of total factor productivity (percent)",
        "g_y": "growth of output per worker (percent)",
    }
    shown = {"g_Y": ("g_Y", "g<sub>Y</sub>"), "g_K": ("g_K", "g<sub>K</sub>"), "g_L": ("g_L", "g<sub>L</sub>"), "g_A": ("g_A", "g<sub>A</sub>"), "g_y": ("g_y", "g<sub>y</sub>"), "α": (r"\alpha", "α"), "from capital": (r"\text{from capital}", "from capital"), "from labor": (r"\text{from labor}", "from labor")}
    rows = ["from capital = α g_K", "from labor = (1 − α) g_L", "g_A = g_Y − from capital − from labor", "g_y = g_Y − g_L"]
    axes = (("g_K", "g_A"), ("g_L", "g_A"), ("α", "g_A"), ("g_Y", "g_A"))
    reach = {"g_Y": (-4.0, 12.0), "g_K": (-2.0, 14.0), "g_L": (-3.0, 6.0), "α": (0.2, 0.5)}
    graphs = {"contributions": "_draw_parts", "data": "_draw_data", "countries": "_draw_world"}
    real_letters = ("g_Y", "g_K", "g_L")
    worlds = ("data", "countries")
    main = "g_A"
    shape = "line"

    def _draw_parts(self) -> Graph:
        """The contributions to growth, and the residual of Solow: Figure D.5."""
        d = Drawing(self)
        letters = list(self.keywords)
        now, old = ([f(i) for i in ("from capital", "from labor", "g_A")] for f in (d.now, d.start))
        names = ["Output", "Capital", "Labor", "Productivity"]
        xs, was = list(range(4)), [d.start("g_Y"), *old]
        ys = [d.now("g_Y"), *now]
        d.frame(xs, was, ys, width=0.74)
        d.data.append({"type": "bar", "x": xs, "y": ys, "width": 0.6, "marker": {"color": [INK, BLUE, SHIFT, ALONG], "opacity": 0.88}, "customdata": names, "hovertemplate": "%{customdata}: %{y:.3~g} points<extra></extra>"})
        for k, y in enumerate(ys):
            d.note(k, calc("most", y, 0), words("<b>", y, "</b>"), INK, yanchor="bottom", yshift=3)
        top = level(4, calc("*", calc("most", calc("max", ys), calc("max", was)), 1.25))
        least = calc("least", calc("min", ys), calc("min", was))
        d.layout["xaxis"] = axis("", range=[-0.6, 3.6], tickvals=xs, ticktext=["Growth of<br>output", "from<br>capital", "from<br>labor", "from<br>productivity"], showgrid=False, zeroline=False, tickangle=0)
        d.layout["yaxis"] = axis("Percentage points a year", range=[if_positive(calc("*", least, -1), calc("*", level(1, calc("*", calc("size", least), 1.2)), -1), 0), top], zerolinewidth=1.6)
        d.layout["margin"] |= {"r": 20, "b": 62}
        d.layout["barmode"] = "overlay"
        told = words(grows("Output", d.now("g_Y"), " a year", still="does not grow"), ". The contribution of capital is ", now[0], ", and the one of labor is ", now[1], ". ", _residual(*now, d.now("g_Y")))
        why = {
            "g_Y": ("Output", "Capital and labor give the same as before, so the whole difference goes to productivity."),
            "g_K": ("Capital", "Output grows as before, so productivity, the residual, takes the difference."),
            "g_L": ("Labor", "Output grows as before, so productivity, the residual, takes the difference."),
            "α": ("Capital has a larger share in income", "Capital has a smaller share in income", "Capital has another weight now, and labor has the rest."),
        }  # fmt: skip
        s = Steps(d, ())
        s.start("Start", words(grows("Output", d.start("g_Y"), " a year", still="does not grow"), ". The contribution of capital is ", old[0], ", of labor ", old[1], ", and of productivity ", old[2], "."))
        for i in letters:
            s.round([i])
            cause = growth_of(d, i, why[i][0]) if len(why[i]) == 2 else moves(d, i, words(why[i][0], ": ", change(d, i), ". "), words(why[i][1], ": ", change(d, i), ". "))
            s.step("plain", "The parts", words(cause, goes("The contribution of capital", old[0], now[0]), ", and ", goes("the contribution of labor", old[1], now[1]), "."), again="Now the next change.")
            s.step("end", "Productivity", words(why[i][-1], " ", goes("Growth of productivity", old[2], now[2], " percent"), "."))
        s.finish()
        return d.finish(words("Where does growth come from in ", d.place(), "?"), d.story([], letters, "Raise g_K. Output grows as before. What happens to productivity?", [], told), d.sliders(letters), [*d.equation("from capital"), *d.equation("from labor"), *d.equation("g_A")])  # fmt: skip

    def _draw_world(self, country: str = "China") -> Graph:
        """The contributions in one real country, decade by decade."""
        return accounting_by_decade(country, _share_of(self))

    def _draw_data(self, country: str | None = None) -> Graph:
        """The same graph as "countries", with the country of the model."""
        real = self.true.real if self.true is not None else None
        if country is None and real is not None and real.own:
            raise ValueError('This graph compares the decades since 1970, and your table stands in the graph "contributions". Name a country of the list for this one, such as .plot("data", country="China").')
        return with_note(accounting_by_decade(country or (real.country if real is not None else "China"), _share_of(self)), not_used(self, "α"))


def _residual(capital: object, labor: object, rest: object, output: object) -> dict:
    """The words for productivity. It has a share of growth only when all three parts are positive."""
    share = tenth(calc("*", calc("/", rest, output), 100))
    parts = calc("least", calc("least", capital, labor), rest)
    return words("What is left, ", rest, ", is growth of total factor productivity", first_of(
        (calc("-", -0.0005, rest), ". It is below zero: productivity falls, so growth of output is lower than capital and labor alone would give."),
        (calc("-", 0.0005, rest), ": it does not grow."),
        (calc("least", calc("+", parts, 1e-9), calc("-", output, 0.05)), words(": ", share, " percent of all growth.")),
        otherwise="."))  # fmt: skip


def accounting_by_decade(country: str, alpha: float = SHARE) -> Graph:
    """Growth accounting for one country after the other: the averages of each decade."""
    t = _rates("persons")
    t = t[~t.country.isin(LEFT_OUT)].assign(decade=lambda x: x.year // 10 * 10)
    means = t.groupby(["country", "decade"])[["g_Y", "g_K", "g_L"]].mean()
    decades = [1970, 1980, 1990, 2000, 2010, 2020]
    names = [i for i, one in t.groupby("country") if len(one) == LAST - FIRST]  # every year, so that each bar is a whole decade
    whole = t.groupby("country")[["g_Y", "g_K", "g_L"]].mean()
    me = find_country(country, names, "accounting", " from 1970 to 2023")
    d, places = cloud(me, names, {"α": alpha}, None)
    of = {i: pick(d.now("me"), d.table(i, [[round(float(means.loc[(n, t0), i]), 4) for t0 in decades] for n in names])) for i in ("g_Y", "g_K", "g_L")}
    a = d.now("α")
    capital, labor = calc("*", of["g_K"], a), calc("*", of["g_L"], calc("-", 1, a))
    rest = calc("-", calc("-", of["g_Y"], capital), labor)
    for (name, color), ys in zip(PARTS, (capital, labor, rest), strict=True):
        d.data.append({"type": "bar", "x": decades, "y": ys, "width": 6.4, "name": name, "marker": {"color": color, "opacity": 0.88}, "hovertemplate": f"%{{x}}s<br>{name}: %{{y:.3~g}} points<extra></extra>"})
    d.data.append({"type": "scatter", "mode": "markers", "x": decades, "y": of["g_Y"], "marker": {"symbol": "diamond", "size": 11, "color": INK, "line": {"color": "white", "width": 1.4}}, "hovertemplate": "%{x}s<br>growth of output: %{y:.3~g} percent<extra></extra>"})
    d.legend = [{"mark": "line", "text": "growth of output (points)", "color": INK, "show": True}, *({"mark": "line", "text": n, "color": c, "show": True} for n, c in PARTS)]
    d.layout["barmode"] = "relative"
    slider = d.sliders(["α"])
    ends = [slider[0]["values"][0], slider[0]["values"][-1]]  # the highest and the lowest bar stand at one of these ends

    def stacks(n: str, side: int) -> list[float]:
        return [sum(side * max(0, side * v) for v in (b * r.g_K, (1 - b) * r.g_L, r.g_Y - b * r.g_K - (1 - b) * r.g_L)) for b in ends for _, r in means.loc[n].loc[decades].iterrows()]

    most, least = ([stacks(n, side) for n in names] for side in (1, -1))
    top = pick(d.now("me"), d.table("top", [round(1.3 * max(m), 2) for m in most]))
    low = pick(d.now("me"), d.table("low", [round(1.5 * min(m), 2) for m in least]))
    d.layout["xaxis"] = axis("Decade", range=[1964, 2026], tickvals=decades, ticktext=[f"{t0}s" for t0 in decades], showgrid=False, zeroline=False)
    d.layout["yaxis"] = axis("Percentage points a year", range=[calc("least", low, -1), calc("most", top, 4)], zerolinewidth=1.6)
    d.layout["margin"] |= {"r": 20}
    all_ = {i: pick(d.now("me"), d.table(f"all {i}", [round(float(whole.loc[n, i]), 4) for n in names])) for i in ("g_Y", "g_K", "g_L")}
    parts = [calc("*", all_["g_K"], a), calc("*", all_["g_L"], calc("-", 1, a))]
    left = calc("-", calc("-", all_["g_Y"], parts[0]), parts[1])
    share = tenth(calc("*", calc("/", left, all_["g_Y"]), 100))
    long = first_of(
        (calc("-", -0.05, left), words("fell by ", tenth(calc("size", left)), " percent a year, so growth of output was lower than capital and labor alone would give.")),
        (calc("-", 0.05, left), "hardly changed."),
        (calc("least", calc("least", *parts), calc("-", all_["g_Y"], 0.05)), words("gave ", share, " percent of growth.")),
        otherwise=words("grew by ", tenth(left), " percent a year."))  # fmt: skip
    first = words(grows(words("In ", THE_NAME, ", output"), tenth(pick(2, of["g_Y"])), " a year", "grew", "fell", "did not grow"), " in the 1990s. The contribution of capital was ", tenth(pick(2, capital)), ", of labor ", tenth(pick(2, labor)), ", and of productivity ", tenth(pick(2, rest)), f". From {FIRST + 1} to {LAST}, productivity ", long)
    d.source = f"Averages of the yearly growth rates of each decade. The first one is the growth from 1970 to 1971, and the 2020s end in 2023. Labor is the number of workers. Data: {PENN}"
    return d.finish(words("Growth accounting in ", THE_NAME), d.story([], [], "In which decade did productivity give the most? Move the share of capital: do the answers change?", [], first), slider, [], "g_A = g_Y − α g_K − (1 − α) g_L", places=places, height=460)


def growth_accounting(
    g_Y: float = Usual(3), g_K: float = Usual(3), g_L: float = Usual(1.5), alpha: float | None = None,
    country: str | None = None, start: int | None = None, end: int | None = None, labor: str | None = None, name: str | None = None, data: object = None,
) -> GrowthAccounting:  # fmt: skip
    """Growth accounting, Appendix D: the growth of output that capital and labor do not explain is growth of total factor productivity.

    pm.growth_accounting().plot()                                       the contributions of capital, labor, and productivity
    pm.growth_accounting(country="China").plot()                        a real country, from 1990 to 2023
    pm.growth_accounting(country="Japan", start=1971, end=1990).plot()
    pm.growth_accounting(country="China").plot("data")                  decade by decade, with a list of countries
    pm.growth_accounting(country="China").sources()                     where each number comes from

    g_Y, g_K, g_L: growth of output, of capital, and of labor, in percent a year
    alpha: share of capital in income. Without it: 1/3 for your own numbers, and 0.33 for a real country, as in the book.
    country: a real country. Then the three growth rates are averages of the Penn World Table.
    start, end: the first and the last year of these averages, from 1971 to 2023. Without them: 1990 and 2023, and a later first year for a country whose data begin later. The growth of 1990
        is the growth from 1989 to 1990, so the growth between 1990 and 2023 begins with start=1991. The same year twice gives
        this one year.
    labor: "persons" for workers, "hours" for hours of work, or "quality" for hours weighted with human capital. Without it: "persons".
    name: the name of the economy
    data: your own table, with the columns year, real_gdp, real_capital (both without inflation), and workers. Its first growth rate
        is the one from its first year to the second one.

    The graphs are "contributions", "data", and "countries". The last two show the same: the contributions of each decade.
    """
    if country is None and data is None:
        if (start, end, labor) != (None, None, None):
            raise ValueError('start, end, and labor choose the data of a real country, for example pm.growth_accounting(country="Japan", start=1971, end=1990).')
        made = GrowthAccounting.make(name or "Islandia", g_Y=g_Y, g_K=g_K, g_L=g_L, α=OWN if alpha is None else alpha)
        if alpha is None:
            made.usual = made["α"]
        return made
    refuse(country, data, g_Y=g_Y, g_K=g_K, g_L=g_L)
    labor = "persons" if labor is None else labor
    _check_labor(labor)
    real = Real(country, start, end, data)
    share = SHARE if alpha is None else alpha
    if real.own and real.country in real.mine:
        return _own_accounting(real, share, labor, name)
    t = _rates(labor)
    if start is None:  # 1990, or the first year of a country whose data begin later
        begins = t.year[t.country == real.country]
        start = max(1990, int(begins.min())) if len(begins) else 1990
    end = LAST if end is None else end
    if not FIRST <= start <= end <= LAST:
        raise ValueError(f"Choose years between {FIRST + 1} and {LAST}, and start is not later than end.")
    if end == FIRST:
        raise ValueError(f"The first growth rate is the one from {FIRST} to {FIRST + 1}, so choose {FIRST + 1} or a later year.")
    me, start = find_country(real.country, sorted(set(t.country)), "accounting"), max(start, FIRST + 1)
    mine = t[t.country == me]
    one = mine[(mine.year >= start) & (mine.year <= end)]
    if len(one) < end - start + 1:
        first, last = int(mine.year.min()), int(mine.year.max())
        holes = sorted(set(range(first, last + 1)) - set(mine.year))
        without = f", without {_all_years(holes)}" if holes else ""
        raise ValueError(f'{me} has no complete data for these years with labor="{labor}". It has growth rates from {first} to {last}{without}.')
    numbers = {i: round(float(one[i].mean()), 3) for i in ("g_Y", "g_K", "g_L")}
    return _told_accounting(real, numbers, [int(i) for i in one.year], share, labor, name)


WORK = {"persons": "the number of workers", "hours": "the hours of work", "quality": "the hours of work, weighted with human capital"}


def _told_accounting(real: Real, numbers: dict[str, float], years: list[int], share: float, labor: str, name: str | None) -> GrowthAccounting:
    """The model, with the story of its three growth rates."""
    made = GrowthAccounting.make(name or real.country, **numbers, α=share)
    first = "the growth rate of" if len(years) == 1 else "the average of the yearly growth rates of"
    when = str(years[0]) if len(years) == 1 else f"{years[0]} to {years[-1]}"
    what = {"g_Y": ("real GDP", ("real_gdp",)), "g_K": ("the capital stock", ("real_capital",)), "g_L": (WORK[labor], ("workers", *(("human_capital",) if labor == "quality" else ())))}
    facts = {i: real.fact(v, f"{first} {what[i][0]}, {when}", years, *what[i][1]) for i, v in numbers.items()}
    return real.tell(made, facts)


def _own_accounting(real: Real, share: float, labor: str, name: str | None) -> GrowthAccounting:
    """Growth accounting with the table of a student. Every growth rate needs the year before it."""
    if labor != "persons":
        raise ValueError(f'Your own table has no hours of work, so labor={labor!r} does not work with data=. Leave out labor.')
    needs = ("real_gdp", "real_capital", "workers")
    real.need(*needs)
    t = real.all.dropna(subset=[*needs]).set_index("year")[[*needs]]
    rates = (100 * t.pct_change(fill_method=None))[[False, *(t.index[1:] - t.index[:-1] == 1)]] if len(t) else t
    rates = rates.loc[(rates.index >= (real.start or 0)) & (rates.index <= (real.end or 9999))]
    if rates.empty:
        raise ValueError("A growth rate needs two years in a row, and your table has none in these years.")
    numbers = {i: round(float(rates[c].mean()), 3) for i, c in zip(("g_Y", "g_K", "g_L"), needs, strict=True)}
    return _told_accounting(real, numbers, [int(i) for i in rates.index], share, labor, name)


# Development accounting ----------------------------------------------------------------------------


class DevelopmentAccounting(Book):
    """Output per worker compared with the United States, split into capital, human capital, and productivity."""

    function = "development_accounting"
    book_for_real = {"α": SHARE}
    keywords = ("y", "KY", "h", "α")
    arguments = {"α": "alpha"}
    example = "TFP = y / (capital × h)"
    positive = ("y", "KY", "h")
    limits = {"α": (0, 0.9, "It is the share of capital in income, so it is between zero and one.")}
    meaning = {
        "y": "output per worker (United States = 1)",
        "KY": "capital-output ratio (United States = 1)",
        "h": "human capital of a worker (United States = 1)",
        "α": "share of capital in income",
        "capital": "part of capital (United States = 1)",
        "TFP": "part of productivity, A^(1/(1 − α)) (United States = 1)",
        "share_TFP": "share of the gap from productivity, a measure for parts below one",
        "share_K": "share of the gap from capital, a measure for parts below one",
        "share_h": "share of the gap from human capital, a measure for parts below one",
        "log_TFP": "share of the log gap from productivity",
        "log_K": "share of the log gap from capital",
        "log_h": "share of the log gap from human capital",
    }
    shown = {"KY": (r"\frac{K}{Y}", "(K/Y)"), "α": (r"\alpha", "α"), "capital": (r"\text{part of capital}", "part of capital"), "TFP": (r"\text{part of productivity}", "part of productivity"), "share_TFP": (r"\text{share}_{TFP}", "share<sub>TFP</sub>"), "share_K": (r"\text{share}_{K}", "share<sub>K</sub>"), "share_h": (r"\text{share}_{h}", "share<sub>h</sub>"),
             "log_TFP": (r"\text{log share}_{TFP}", "log share<sub>TFP</sub>"), "log_K": (r"\text{log share}_{K}", "log share<sub>K</sub>"), "log_h": (r"\text{log share}_{h}", "log share<sub>h</sub>")}  # fmt: skip
    rows = [
        "capital = KY^(α / (1 − α))",
        "TFP = y / (capital × h)",
        "share_TFP = (1 / TFP) / (1 / TFP + 1 / (capital × h))",
        "share_K = (1 / capital) / (1 / capital + 1 / h) × (1 − share_TFP)",
        "share_h = (1 / h) / (1 / capital + 1 / h) × (1 − share_TFP)",
        "log_TFP = ln(TFP) / ln(y)",
        "log_K = ln(capital) / ln(y)",
        "log_h = ln(h) / ln(y)",
    ]
    axes = (("y", "TFP"), ("KY", "TFP"), ("h", "TFP"), ("α", "TFP"), ("α", "share_TFP"), ("α", "log_TFP"))
    reach = {"y": (0.02, 1.5), "KY": (0.2, 1.8), "h": (0.3, 1.2), "α": (0.2, 0.5)}
    graphs = {"parts": "_draw_parts", "data": "_draw_data", "countries": "_draw_world"}
    real_letters = ("y", "KY", "h")
    worlds = ("data", "countries")
    main = "TFP"
    TWO_WAYS = "The shares follow the measure of the book, for parts below one, and it jumps when a part reaches one. The log shares are not in the book. The three parts multiply to y, so their logs add up to the log of y. A log share below zero means that this part makes the gap smaller, because it is above one. When y is close to one, there is almost no gap, and the log shares become very large numbers without much meaning."
    shares = ("share_TFP", "share_K", "share_h", "log_TFP", "log_K", "log_h")

    def _solve(self) -> None:
        """An economy that is not poorer than the United States has no gap, so it has no shares of a gap."""
        super()._solve()
        if self._values.get("y", 0) > 1 - 5e-4:
            self._values |= {i: float("nan") for i in self.shares if i in self._values}

    def _shown(self, models: list) -> tuple[list, str]:
        rich = any(m._values.get("y", 0) > 1 - 5e-4 and set(self.shares) & m._values.keys() for m in models)
        return models, "There are no shares when output per worker is not lower than in the United States: then there is no gap to explain." if rich else self.TWO_WAYS

    def _drawing(self, x: str, y: str, **more) -> Drawing:
        if y in self.shares and self._values.get("y", 0) > 1 - 5e-4:
            raise ValueError("Output per worker is not lower than in the United States, so there is no gap to explain, and no share of it.")
        return super()._drawing(x, y, **more)

    def _draw_parts(self) -> Graph:
        """The three parts, compared with the United States: Figure D.6."""
        d = Drawing(self)
        letters = list(self.keywords)
        sources = ("y", "capital", "h", "TFP")
        ys, was, xs = [d.now(i) for i in sources], [d.start(i) for i in sources], list(range(4))
        names = ["Output per worker", "Capital", "Human capital", "Productivity"]
        d.line([-0.6, 3.6], [1, 1], INK, "the United States", width=1.3, dash="dot")
        d.note(3.6, 1, "United States", INK, xanchor="right", yanchor="bottom", yshift=2)
        d.frame(xs, was, ys, width=0.74)
        d.data.append({"type": "bar", "x": xs, "y": ys, "width": 0.6, "marker": {"color": [INK, BLUE, GAP, ALONG], "opacity": 0.88}, "customdata": names, "hovertemplate": "%{customdata}: %{y:.3~g} times the United States<extra></extra>"})
        for k, y in enumerate(ys):
            d.note(k, y, words("<b>", y, "</b>"), INK, yanchor="bottom", yshift=3)
        d.layout["xaxis"] = axis("", range=[-0.6, 3.6], tickvals=xs, ticktext=["Output per<br>worker", "from<br>capital", "from human<br>capital", "from<br>productivity"], showgrid=False, zeroline=False, tickangle=0)
        d.layout["yaxis"] = axis("Compared with the United States", range=[0, level(1.3, calc("*", calc("most", calc("max", ys), calc("max", was)), 1.2))])
        d.layout["margin"] |= {"r": 20, "b": 62}
        d.layout["barmode"] = "overlay"
        below = calc("-", 1 - 5e-4, d.now("TFP"))
        inputs = calc("-", d.now("capital h"), 1)
        above = [if_positive(calc("-", d.now(i), 1 + 5e-4), f" The part of {n} is above one, so a lack of {n} does not explain the gap.", "") for i, n in (("capital", "capital"), ("h", "human capital"))]
        told = words(d.now("capital"), " × ", d.now("h"), " × ", d.now("TFP"), " = ", d.now("y"), ". ", first_of(
            (calc("-", d.now("y"), 1 - 5e-4), "Output per worker is not lower than in the United States, so there is no gap to explain."),
            (calc("*", below, -1), "The part of productivity is not below one, so productivity does not explain the gap. The gap comes from the other parts."),
            (calc("-", inputs, 5e-4), words("Productivity explains more than the whole gap: with the productivity of the United States, output per worker would be ", d.now("capital h"), " times the American one.", *above)),
            (calc("+", inputs, 5e-4), "Productivity explains the whole gap: with the productivity of the United States, output per worker would be the same as there."),
            otherwise=words("Productivity explains ", tenth(calc("*", d.now("share_TFP"), 100)), " percent of the gap to the United States, by the measure of the book.", *above)),
            if_positive(calc("-", 0.8, d.now("y")), words(" In logs, the share of productivity is ", tenth(calc("*", d.now("log_TFP"), 100)), " percent.", if_positive(calc("-", d.now("TFP"), 1), " It is below zero, because productivity makes the gap smaller.", "")), ""))  # fmt: skip
        why = {
            "y": ("Output per worker is higher", "Output per worker is lower", "Capital and human capital are the same, so the whole difference goes to productivity."),
            "KY": ("The economy has more capital for each unit of output", "The economy has less capital for each unit of output", "Output is the same, so productivity, the residual, takes the difference."),
            "h": ("Workers have more human capital", "Workers have less human capital", "Output is the same, so productivity, the residual, takes the difference."),
            "α": ("Capital has a larger share in income", "Capital has a smaller share in income", "The same difference in capital explains another part of the gap."),
        }  # fmt: skip
        s = Steps(d, ())
        s.start("Start", words("The three parts multiply to output per worker: ", was[1], " × ", was[2], " × ", was[3], " = ", was[0], "."))
        for i in letters:
            s.round([i])
            s.step("plain", "The parts", words(moves(d, i, words(why[i][0], ": ", change(d, i), ". "), words(why[i][1], ": ", change(d, i), ". ")), goes("The part of capital", was[1], ys[1]), ", and ", goes("the part of human capital", was[2], ys[2]), "."), again="Now the next change.")
            s.step("end", "Productivity", words(why[i][2], " ", goes("The part of productivity", was[3], ys[3]), "."))
        s.finish()
        logs = "The share in logs is ln(part of productivity) / ln(output per worker). It is not in the book, and it does not jump when a part reaches one."
        d.source = " ".join(i for i in (logs, d.source) if i)
        still = first_of(
            (calc("-", d.start("y"), 1 + 5e-4), "Which parts are above one?"),
            (calc("-", 0.995, d.start("h")), "Raise h to 1. Output per worker stays the same. What happens to the part of productivity?"),
            otherwise="Lower h to 0.7. Output per worker stays the same. What happens to the part of productivity?")  # fmt: skip
        return d.finish(words("Output per worker in ", d.place(), ", compared with the United States"), d.story([], letters, still, [], told), d.sliders(letters), [*d.equation("capital"), *d.equation("TFP")])  # fmt: skip

    def _draw_world(self, country: str = "Mexico") -> Graph:
        """Output per worker and productivity in all countries of the table."""
        return self._draw_data(country)

    def _draw_data(self, country: str | None = None) -> Graph:
        """The same graph as "countries". It has the year of the model, and without a country also the country of the model."""
        real = self.true.real if self.true is not None else None
        if real is None:
            return development_world(country or "Mexico", alpha=_share_of(self))
        mine = {real.country: {i: self.of_data[i] for i in ("y", "KY", "h")}} if real.own and set(self.of_data) >= {"y", "KY", "h"} else None
        return with_note(development_world(country or real.country, real.start, _share_of(self), mine), not_used(self, "α"))


def relative_to_us(year: int, hours: bool = False) -> pd.DataFrame:
    """Output per worker, the capital-output ratio, and human capital in one year, with the United States equal to one."""
    t = data("accounting")
    t = t[(t.year == year) & ~t.country.isin(LEFT_OUT)]
    out = pd.DataFrame({"country": t.country, "y": t.output / t.workers / (t.hours if hours else 1), "KY": t.capital_now / t.output_now, "h": t.human_capital}).dropna().set_index("country")
    if "United States" not in out.index:
        raise ValueError(f"The table has no data of the United States for {year}. Choose a year from {FIRST} to {LAST}.")
    return out / out.loc["United States"]


def development_world(country: str, year: int = LAST, alpha: float = SHARE, mine: dict[str, dict[str, float]] | None = None) -> Graph:
    """Is a country poor because of its inputs, or because of its productivity?"""
    t = relative_to_us(year)
    if mine:  # the table of a student
        t = pd.concat([t.drop(index=[*mine], errors="ignore"), pd.DataFrame(mine).T])
    names = [i for i in t.index if i != "United States"]
    t = t.loc[names]
    me = country if mine and country in mine else find_country(country, names, "accounting", f" in {year}")
    capital = t.KY ** (alpha / (1 - alpha))
    tfp = t.y / (capital * t.h)
    d, places = cloud(me, names, {}, None)
    xs, ys = d.table("y", [round(float(v), 3) for v in t.y]), d.table("tfp", [round(float(v), 3) for v in tfp])
    inputs = d.table("inputs", [round(float(v), 3) for v in capital * t.h])
    d.line([-6.5, 1], [-6.5, 1], INK, "", width=1.3, dash="dot")
    d.note(-5.2, -5.2, "all of the gap is productivity", INK, xanchor="left", yanchor="top", xshift=8, yshift=-4)
    here = [pick(d.now("me"), i) for i in (xs, ys, inputs)]
    named_points(d, calc("log2", xs), calc("log2", ys), names, xs, "output per worker: %{customdata:.3~g} times the United States", words("<b>", NAME, "</b><br>output per worker: ", here[0], "<br>capital and human capital: ", here[2], "<br>productivity: ", here[1]))
    labels = ["1/64", "1/32", "1/16", "1/8", "1/4", "1/2", "1", "2"]
    for one, title in (("xaxis", "Output per worker (United States = 1, ratio scale)"), ("yaxis", "Productivity (United States = 1, ratio scale)")):
        d.layout[one] = axis(title, range=[-6.5, 1.4], tickvals=[-6, -5, -4, -3, -2, -1, 0, 1], ticktext=labels, zeroline=False)
    d.layout["margin"] |= {"r": 24}
    first = words("In ", str(year), ", output per worker of ", THE_NAME, " was ", here[0], " times the one of the United States. Capital and human capital together explain a factor of ", here[2], ", and productivity a factor of ", here[1], ".")
    d.source = f"The share of capital is {show(alpha)}. Venezuela is left out, because {LEFT_OUT['Venezuela']}. Data: {f'{MINE} for {the(next(iter(mine)))}; the other countries: ' if mine else ''}{PENN}"
    return d.finish(f"Why are some countries poor? {len(names)} countries", d.story([], [], "On the dotted line, productivity explains the whole gap. Which countries are far from it?", [], first), [], [], "output per worker = capital part × human capital × productivity", places=places, height=480)


def development_accounting(
    y: float = Usual(0.25), KY: float = Usual(0.8), h: float = Usual(0.7), alpha: float | None = None,
    country: str | None = None, year: int | None = None, name: str | None = None, data: object = None,
) -> DevelopmentAccounting:  # fmt: skip
    """Development accounting, Appendix D: why output per worker is lower than in the United States.

    pm.development_accounting().plot()                                   the parts of capital, human capital, and productivity
    pm.development_accounting(country="Mexico").plot()                   a real country in 2023
    pm.development_accounting(country="Bolivia", year=1990).plot()
    pm.development_accounting(country="Mexico").plot("data")             Mexico among all countries of the table
    pm.development_accounting(country="Mexico").sources()                where each number comes from

    Every number compares the economy with the United States: 0.25 is one quarter of the American value.

    y: output per worker
    KY: capital-output ratio
    h: human capital of a worker
    alpha: share of capital in income. Without it: 1/3 for your own numbers, and 0.33 for a real country, as in the book.
    country: a real country. Then the three numbers come from the Penn World Table.
    year: the year of these numbers, from 1970 to 2023. Without it: 2023.
    name: the name of the economy
    data: your own table, with the columns year, gdp_per_person and capital_per_person (US dollars of 2021, PPPs), population and
        workers (millions of people), and human_capital (the index of the Penn World Table). Without year=, its last year counts.

    The graphs are "parts", "data", and "countries". The last two show the same: every country of the table in one year.
    """
    if country is None and data is None:
        if year is not None:
            raise ValueError('year chooses the data of a real country, for example pm.development_accounting(country="Bolivia", year=1990).')
        made = DevelopmentAccounting.make(name or "Islandia", y=y, KY=KY, h=h, α=OWN if alpha is None else alpha)
        if alpha is None:
            made.usual = made["α"]
        return made
    refuse(country, data, y=y, KY=KY, h=h)
    share = SHARE if alpha is None else alpha
    if (own := _own_development(country, year, data, share, name)) is not None:
        return own
    year = LAST if year is None else year
    t = relative_to_us(year)
    me = find_country(country, [i for i in t.index], "accounting", f" in {year}")
    if me == "United States":
        raise ValueError("The United States is the country of comparison, so it has no gap to itself. Choose another country.")
    numbers = {i: round(float(t.loc[me, i]), 4) for i in ("y", "KY", "h")}
    return _told_development(Real(me, year, year, data), numbers, share, name)


def _told_development(real: Real, numbers: dict[str, float], share: float, name: str | None) -> DevelopmentAccounting:
    """The model, with the story of its three numbers."""
    year, us = real.start, "compared with the United States"
    what = {"y": ("output per worker", ("gdp_per_person", "workers")), "KY": ("capital-output ratio", ("real_capital",)), "h": ("human capital of a worker", ("human_capital",))}
    if real.own:
        what["KY"] = (what["KY"][0], ("capital_per_person",))
    made = DevelopmentAccounting.make(name or real.country, **numbers, α=share)
    return real.tell(made, {i: real.fact(v, f"the {what[i][0]} of {year}, {us}", [year], *what[i][1]) for i, v in numbers.items()})


def _own_development(country: str | None, year: int | None, data: object, share: float, name: str | None) -> DevelopmentAccounting | None:
    """Development accounting with the table of a student. The numbers of the United States come from the library, or from this table too."""
    needs = ["gdp_per_person", "capital_per_person", "population", "workers", "human_capital"]
    real = Real(country, year, year, data)
    if not real.own or real.country not in real.mine:
        return None
    real.need(*needs)
    if year is None:
        have = real.all.dropna(subset=needs).year
        if have.empty:
            raise ValueError("Your table needs one year with all of its columns.")
        real = Real(country, int(have.max()), int(have.max()), data)
    year = real.start
    mine = real.values(*needs).iloc[0]
    us = real.table[(real.table.country == "United States") & (real.table.year == year)].dropna(subset=needs)
    if us.empty:
        raise ValueError(f"The data have no numbers of the United States for {year}, and every number here is compared with them.")
    if real.country == "United States":
        raise ValueError("The United States is the country of comparison, so it has no gap to itself. Choose another country.")

    def made(t) -> list[float]:
        return [float(t.gdp_per_person * t.population / t.workers), float(t.capital_per_person / t.gdp_per_person), float(t.human_capital)]

    numbers = {i: round(a / b, 4) for i, a, b in zip(("y", "KY", "h"), made(mine), made(us.iloc[0]), strict=True)}
    return _told_development(real, numbers, share, name)


__all__ = ["DevelopmentAccounting", "GrowthAccounting", "development_accounting", "growth_accounting"]
