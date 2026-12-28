"""Growth accounting and development accounting, Appendix D: which part of growth, or of the distance to the United States, comes from capital, labor, and productivity."""

from __future__ import annotations

from functools import lru_cache

import pandas as pd

from pymacro102._data import LEFT_OUT, PENN, data, find_country
from pymacro102._draw import Drawing
from pymacro102._live import NAME, THE_NAME, Graph, calc, if_positive, level, pick, words
from pymacro102._look import ALONG, BLUE, GAP, INK, SHIFT, axis
from pymacro102._say import tenth
from pymacro102._steps import Steps, change, goes, moves
from pymacro102.models._make import Book
from pymacro102.models.realdata import cloud, named_points

LABOR = ("persons", "hours", "quality")
PARTS = (("capital", BLUE), ("labor", SHIFT), ("total factor productivity", ALONG))
FIRST, LAST = 1970, 2023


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
    shown = {"g_Y": ("g_Y", "g<sub>Y</sub>"), "g_K": ("g_K", "g<sub>K</sub>"), "g_L": ("g_L", "g<sub>L</sub>"), "g_A": ("g_A", "g<sub>A</sub>"), "g_y": ("g_y", "g<sub>y</sub>"), "α": (r"\alpha", "α"), "from capital": (r"\alpha g_K", "capital"), "from labor": (r"(1-\alpha) g_L", "labor")}
    rows = ["from capital = α g_K", "from labor = (1 − α) g_L", "g_A = g_Y − from capital − from labor", "g_y = g_Y − g_L"]
    axes = (("g_K", "g_A"), ("g_L", "g_A"), ("α", "g_A"), ("g_Y", "g_A"))
    reach = {"g_Y": (-4.0, 12.0), "g_K": (-2.0, 14.0), "g_L": (-3.0, 6.0), "α": (0.2, 0.5)}
    graphs = {"contributions": "_draw_parts", "countries": "_draw_world"}
    worlds = ("countries",)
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
        share = calc("*", calc("/", d.now("g_A"), d.now("g_Y")), 100)
        told = words("Output grows by ", d.now("g_Y"), " percent a year. The contribution of capital is ", now[0], ", and the one of labor is ", now[1], ". What is left, ", now[2], if_positive(calc("-", d.now("g_Y"), 0.5), words(", is growth of total factor productivity: ", tenth(share), " percent of all growth."), ", is growth of total factor productivity."))
        why = {
            "g_Y": ("Output grows faster", "Output grows more slowly", "Capital and labor give the same as before, so the whole difference goes to productivity."),
            "g_K": ("Capital grows faster", "Capital grows more slowly", "Output grows as before, so productivity, the residual, takes the difference."),
            "g_L": ("Labor grows faster", "Labor grows more slowly", "Output grows as before, so productivity, the residual, takes the difference."),
            "α": ("Capital has a larger share in income", "Capital has a smaller share in income", "Capital has another weight now, and labor has the rest."),
        }  # fmt: skip
        s = Steps(d, ())
        s.start("Start", words("Output grows by ", d.start("g_Y"), " percent. The contribution of capital is ", old[0], ", of labor ", old[1], ", and of productivity ", old[2], "."))
        for i in letters:
            s.round([i])
            s.step("plain", "The parts", words(moves(d, i, words(why[i][0], ": ", change(d, i), ". "), words(why[i][1], ": ", change(d, i), ". ")), goes("The contribution of capital", old[0], now[0]), ", and ", goes("the contribution of labor", old[1], now[1]), "."), again="Now the next change.")
            s.step("end", "Productivity", words(why[i][2], " ", goes("Growth of productivity", old[2], now[2], " percent"), "."))
        s.finish()
        d.source = getattr(self, "told", "")
        return d.finish(words("Where does growth come from in ", d.place(), "?"), d.story([], letters, "Raise g_K. Output grows as before. What happens to productivity?", [], told), d.sliders(letters), [*d.equation("from capital"), *d.equation("from labor"), *d.equation("g_A")])  # fmt: skip

    def _draw_world(self, country: str = "China") -> Graph:
        """The contributions in one real country, decade by decade."""
        return accounting_by_decade(country)


def accounting_by_decade(country: str) -> Graph:
    """Growth accounting for one country after the other: the averages of each decade."""
    t = _rates("persons")
    t = t[~t.country.isin(LEFT_OUT)].assign(decade=lambda x: x.year // 10 * 10)
    means = t.groupby(["country", "decade"])[["g_Y", "g_K", "g_L"]].mean()
    decades = [1970, 1980, 1990, 2000, 2010, 2020]
    names = [i for i, one in means.groupby(level=0) if set(decades) <= set(one.index.get_level_values(1))]
    me = find_country(country, names, "accounting", " from 1970 to 2023")
    d, places = cloud(me, names, {"α": 0.33}, None)
    of = {i: pick(d.now("me"), d.table(i, [[round(float(means.loc[(n, t0), i]), 2) for t0 in decades] for n in names])) for i in ("g_Y", "g_K", "g_L")}
    a = d.now("α")
    capital, labor = calc("*", of["g_K"], a), calc("*", of["g_L"], calc("-", 1, a))
    rest = calc("-", calc("-", of["g_Y"], capital), labor)
    for (name, color), ys in zip(PARTS, (capital, labor, rest), strict=True):
        d.data.append({"type": "bar", "x": decades, "y": ys, "width": 6.4, "name": name, "marker": {"color": color, "opacity": 0.88}, "hovertemplate": f"%{{x}}s<br>{name}: %{{y:.3~g}} points<extra></extra>"})
    d.data.append({"type": "scatter", "mode": "markers", "x": decades, "y": of["g_Y"], "marker": {"symbol": "diamond", "size": 11, "color": INK, "line": {"color": "white", "width": 1.4}}, "hovertemplate": "%{x}s<br>growth of output: %{y:.3~g} percent<extra></extra>"})
    d.legend = [{"mark": "line", "text": "growth of output (points)", "color": INK, "show": True}, *({"mark": "line", "text": n, "color": c, "show": True} for n, c in PARTS)]
    d.layout["barmode"] = "relative"
    most = [[round(sum(max(0, v) for v in (0.33 * r.g_K, 0.67 * r.g_L, r.g_Y - 0.33 * r.g_K - 0.67 * r.g_L)), 2) for _, r in means.loc[n].loc[decades].iterrows()] for n in names]
    least = [[round(sum(min(0, v) for v in (0.33 * r.g_K, 0.67 * r.g_L, r.g_Y - 0.33 * r.g_K - 0.67 * r.g_L)), 2) for _, r in means.loc[n].loc[decades].iterrows()] for n in names]
    top = pick(d.now("me"), d.table("top", [round(1.3 * max(m), 2) for m in most]))
    low = pick(d.now("me"), d.table("low", [round(1.5 * min(m), 2) for m in least]))
    d.layout["xaxis"] = axis("Decade", range=[1964, 2026], tickvals=decades, ticktext=[f"{t0}s" for t0 in decades], showgrid=False, zeroline=False)
    d.layout["yaxis"] = axis("Percentage points a year", range=[calc("least", low, -1), calc("most", top, 4)], zerolinewidth=1.6)
    d.layout["margin"] |= {"r": 20}
    share = calc("*", calc("/", calc("sum", rest), calc("sum", of["g_Y"])), 100)
    first = words("In ", THE_NAME, ", output grew by ", tenth(pick(2, of["g_Y"])), " percent a year in the 1990s. The contribution of capital was ", tenth(pick(2, capital)), ", of labor ", tenth(pick(2, labor)), ", and of productivity ", tenth(pick(2, rest)), ". Over all decades, productivity gave ", tenth(share), " percent of growth.")
    d.source = f"Averages of each decade, and the 2020s end in 2023. Labor is the number of workers. Data: {PENN}"
    return d.finish(words("Growth accounting in ", THE_NAME), d.story([], [], "In which decade did productivity give the most? Move the share of capital: do the answers change?", [], first), d.sliders(["α"]), [], "g_A = g_Y − α g_K − (1 − α) g_L", places=places, height=460)


def growth_accounting(g_Y: float = 3, g_K: float = 3, g_L: float = 1.5, alpha: float = 1 / 3, country: str | None = None, start: int = 1990, end: int = 2023, labor: str = "persons", name: str | None = None) -> GrowthAccounting:
    """Growth accounting, Appendix D: the growth of output that capital and labor do not explain is growth of total factor productivity.

    pm.growth_accounting().plot()                                       the contributions of capital, labor, and productivity
    pm.growth_accounting(country="China").plot()                        a real country, from 1990 to 2023
    pm.growth_accounting(country="Japan", start=1970, end=1990).plot()
    pm.growth_accounting().plot("countries", country="South Korea")     decade by decade

    g_Y, g_K, g_L: growth of output, of capital, and of labor, in percent a year
    alpha: share of capital in income
    country: a real country. Then the three growth rates are averages of the Penn World Table.
    start, end: the first and the last year of these averages, from 1970 to 2023. The same year twice gives this one year.
    labor: "persons" for workers, "hours" for hours of work, or "quality" for hours weighted with human capital
    name: the name of the economy

    The graphs are "contributions" and "countries".
    """
    if country is None:
        return GrowthAccounting.make(name or "Islandia", g_Y=g_Y, g_K=g_K, g_L=g_L, α=alpha)
    _check_labor(labor)
    t = _rates(labor)
    if not FIRST <= start <= end <= LAST:
        raise ValueError(f"Choose years between {FIRST} and {LAST}, and start is not later than end.")
    me = find_country(country, sorted(set(t.country)), "accounting")
    one = t[(t.country == me) & (t.year >= start) & (t.year <= end)]
    if one.year.min() > max(start, FIRST + 1) or one.year.max() < end:
        raise ValueError(f'{me} has no complete data for these years with labor="{labor}". It has them from {t[t.country == me].year.min()} to {t[t.country == me].year.max()}.')
    made = GrowthAccounting.make(name or me, **{i: round(float(one[i].mean()), 3) for i in ("g_Y", "g_K", "g_L")}, α=alpha)
    made.told = f"Averages from {start} to {end}. Data: {PENN}"
    return made


# Development accounting ----------------------------------------------------------------------------


class DevelopmentAccounting(Book):
    """Output per worker compared with the United States, split into capital, human capital, and productivity."""

    keywords = ("y", "KY", "h", "α")
    arguments = {"α": "alpha"}
    example = "TFP = y / (capital h)"
    positive = ("y", "KY", "h")
    limits = {"α": (0, 0.9, "It is the share of capital in income, so it is between zero and one.")}
    meaning = {
        "y": "output per worker (United States = 1)",
        "KY": "capital-output ratio (United States = 1)",
        "h": "human capital of a worker (United States = 1)",
        "α": "share of capital in income",
        "capital": "part of capital (United States = 1)",
        "TFP": "part of productivity (United States = 1)",
        "share_TFP": "share of the gap from productivity",
        "share_K": "share of the gap from capital",
        "share_h": "share of the gap from human capital",
    }
    shown = {"KY": (r"\frac{K}{Y}", "(K/Y)"), "α": (r"\alpha", "α"), "capital": (r"\left(\frac{K}{Y}\right)^{\frac{\alpha}{1-\alpha}}", "capital"), "TFP": (r"\text{TFP}", "TFP"), "share_TFP": (r"\text{share}_{TFP}", "share<sub>TFP</sub>"), "share_K": (r"\text{share}_{K}", "share<sub>K</sub>"), "share_h": (r"\text{share}_{h}", "share<sub>h</sub>")}
    rows = [
        "capital = KY^(α / (1 − α))",
        "TFP = y / (capital h)",
        "share_TFP = (1 / TFP) / (1 / TFP + 1 / (capital h))",
        "share_K = (1 / capital) / (1 / capital + 1 / h) × (1 − share_TFP)",
        "share_h = (1 / h) / (1 / capital + 1 / h) × (1 − share_TFP)",
    ]
    axes = (("y", "TFP"), ("KY", "TFP"), ("h", "TFP"), ("α", "TFP"), ("α", "share_TFP"))
    reach = {"y": (0.02, 1.5), "KY": (0.2, 1.8), "h": (0.3, 1.2), "α": (0.2, 0.5)}
    graphs = {"parts": "_draw_parts", "countries": "_draw_world"}
    worlds = ("countries",)
    main = "TFP"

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
        poorer = calc("-", 0.995, d.now("y"))
        told = words(d.now("capital"), " × ", d.now("h"), " × ", d.now("TFP"), " = ", d.now("y"), ". ", if_positive(poorer, if_positive(calc("-", d.now("TFP"), 1.0001), "The part of productivity is above one, so productivity does not explain the gap. The gap comes from the other parts.", words("Productivity explains ", tenth(calc("*", d.now("share_TFP"), 100)), " percent of the gap to the United States.", if_positive(calc("-", d.now("capital"), 1.0001), " The part of capital is above one, so a lack of capital does not explain the gap.", ""))), "Output per worker is not lower than in the United States, so there is no gap to explain."))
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
        d.source = getattr(self, "told", "")
        return d.finish(words("Why is ", d.place(), " not as rich as the United States?"), d.story([], letters, "Raise h to 1. How much of the gap is left?", [], told), d.sliders(letters), [*d.equation("capital"), *d.equation("TFP")])  # fmt: skip

    def _draw_world(self, country: str = "Mexico") -> Graph:
        """Output per worker and productivity in all countries of the table."""
        return development_world(country)


def relative_to_us(year: int, hours: bool = False) -> pd.DataFrame:
    """Output per worker, the capital-output ratio, and human capital in one year, with the United States equal to one."""
    t = data("accounting")
    t = t[(t.year == year) & ~t.country.isin(LEFT_OUT)]
    out = pd.DataFrame({"country": t.country, "y": t.output / t.workers / (t.hours if hours else 1), "KY": t.capital_now / t.output_now, "h": t.human_capital}).dropna().set_index("country")
    if "United States" not in out.index:
        raise ValueError(f"The table has no data of the United States for {year}. Choose a year from {FIRST} to {LAST}.")
    return out / out.loc["United States"]


def development_world(country: str, year: int = LAST) -> Graph:
    """Is a country poor because of its inputs, or because of its productivity?"""
    t = relative_to_us(year)
    names = [i for i in t.index if i != "United States"]
    t = t.loc[names]
    me = find_country(country, names, "accounting", f" in {year}")
    capital = t.KY ** (0.33 / 0.67)
    tfp = t.y / (capital * t.h)
    d, places = cloud(me, names, {}, None)
    xs, ys = d.table("y", [round(float(v), 3) for v in t.y]), d.table("tfp", [round(float(v), 3) for v in tfp])
    inputs = d.table("inputs", [round(float(v), 3) for v in capital * t.h])
    d.line([-6.5, 1], [-6.5, 1], INK, "", width=1.3, dash="dot")
    d.note(-5.2, -5.2, "all of the gap is productivity", INK, xanchor="left", yanchor="top", xshift=8, yshift=-4)
    mine = [pick(d.now("me"), i) for i in (xs, ys, inputs)]
    named_points(d, calc("log2", xs), calc("log2", ys), names, xs, "output per worker: %{customdata:.3~g} times the United States", words("<b>", NAME, "</b><br>output per worker: ", mine[0], "<br>capital and human capital: ", mine[2], "<br>productivity: ", mine[1]))
    labels = ["1/64", "1/32", "1/16", "1/8", "1/4", "1/2", "1", "2"]
    for one, title in (("xaxis", "Output per worker (United States = 1, ratio scale)"), ("yaxis", "Productivity (United States = 1, ratio scale)")):
        d.layout[one] = axis(title, range=[-6.5, 1.4], tickvals=[-6, -5, -4, -3, -2, -1, 0, 1], ticktext=labels, zeroline=False)
    d.layout["margin"] |= {"r": 24}
    first = words("In ", str(year), ", output per worker of ", THE_NAME, " was ", mine[0], " times the one of the United States. Capital and human capital together explain a factor of ", mine[2], ", and productivity a factor of ", mine[1], ".")
    d.source = f"The share of capital is 0.33. Venezuela is left out, because {LEFT_OUT['Venezuela']}. Data: {PENN}"
    return d.finish(f"Why are some countries poor? {len(names)} countries", d.story([], [], "On the dotted line, productivity explains the whole gap. Which countries are far from it?", [], first), [], [], "output per worker = capital part × human capital × productivity", places=places, height=480)


def development_accounting(y: float = 0.25, KY: float = 0.8, h: float = 0.7, alpha: float = 1 / 3, country: str | None = None, year: int = 2023, name: str | None = None) -> DevelopmentAccounting:
    """Development accounting, Appendix D: why output per worker is lower than in the United States.

    pm.development_accounting().plot()                                   the parts of capital, human capital, and productivity
    pm.development_accounting(country="Mexico").plot()                   a real country in 2023
    pm.development_accounting(country="Bolivia", year=1990).plot()
    pm.development_accounting().plot("countries", country="India")       all countries of the table

    Every number compares the economy with the United States: 0.25 is one quarter of the American value.

    y: output per worker
    KY: capital-output ratio
    h: human capital of a worker
    alpha: share of capital in income
    country: a real country. Then the three numbers come from the Penn World Table.
    year: the year of these numbers, from 1970 to 2023
    name: the name of the economy

    The graphs are "parts" and "countries".
    """
    if country is None:
        return DevelopmentAccounting.make(name or "Islandia", y=y, KY=KY, h=h, α=alpha)
    t = relative_to_us(year)
    me = find_country(country, [i for i in t.index], "accounting", f" in {year}")
    if me == "United States":
        raise ValueError("The United States is the country of comparison, so it has no gap to itself. Choose another country.")
    made = DevelopmentAccounting.make(name or me, **{i: round(float(t.loc[me, i]), 4) for i in ("y", "KY", "h")}, α=alpha)
    made.told = f"Numbers of {year}. Data: {PENN}"
    return made


__all__ = ["DevelopmentAccounting", "GrowthAccounting", "development_accounting", "growth_accounting"]
