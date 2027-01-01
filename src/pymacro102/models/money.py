"""Growth rates and inflation in the long run: the constant growth rule of Chapter 3, and the quantity theory and the Fisher equation of Chapter 8."""

from __future__ import annotations

from copy import copy

from pymacro102._draw import Drawing
from pymacro102._facts import Real, Usual, refuse, sentence, yours
from pymacro102._live import START_NAME, THE_NAME, Graph, calc, if_positive, level, when, words
from pymacro102._look import BLUE, GAP, INK
from pymacro102._model import Result
from pymacro102._say import first_of, hundredth, is_at, percent, tenth
from pymacro102._say import goes as told_change
from pymacro102._steps import Steps, change, differ, instead, moves, points, size
from pymacro102._steps import goes as from_to
from pymacro102._words import capital, show, the
from pymacro102.models._make import Book, bar, dated
from pymacro102.models.diagram import Line, before_and_after, cross, path_steps
from pymacro102.models.growthdata import growth_beside_data, growth_numbers
from pymacro102.models.moneydata import (
    deficit_graph,
    interest_graph,
    money_and_prices,
    money_growth_graph,
    money_of_others,
)
from pymacro102.models.truedata import not_used, with_note

# Growth -------------------------------------------------------------------------------------------


HALVES = "Below zero: the time until income halves"


def _amount(x: object) -> dict:
    """One decimal place for a large number. A small one keeps its digits, because 0.012 is not 0."""
    return if_positive(calc("-", x, 0.95), tenth(x), x)


def _pace(d) -> tuple[dict, dict]:
    """The words for a growth rate that rose, and for one that fell, also when income shrinks before the change or after it."""
    now, start = d.now("g"), d.start("g")
    none, falls, fell = calc("-", 1e-9, calc("size", now)), calc("*", now, -1), calc("*", start, -1)
    rose = if_positive(none, "Income does not fall any more", if_positive(falls, "Income falls more slowly", if_positive(fell, "Income grows now, and it fell before", "Income grows faster")))
    slower = if_positive(none, "Income does not grow any more", if_positive(falls, if_positive(calc("-", start, -1e-9), "Income falls now", "Income falls faster"), "Income grows more slowly"))
    return rose, slower


class Growth(Book):
    """A variable that grows by the same percentage every year."""

    function = "growth"
    keywords = ("g", "y")
    arguments = {"y": "y0"}
    also = {"y0": "y", "y_0": "y"}
    example = "Δy = g y"
    positive = ("y",)
    limits = {"g": (-0.2, 0.5, "It is a growth rate as a fraction, so 2 percent is g=0.02.")}
    meaning = {
        "g": "growth rate",
        "y": "income per person",
        "Δy": "increase in one year",
        "t_double": "doubling time (years)",
        "t_70": "doubling time by the Rule of 70 (years)",
    }
    shown = {
        "g": bar("g"), "y": dated("y"), "Δy": (r"\Delta y_{t+1}", "Δy<sub>t+1</sub>"), "t_double": (r"t_{\text{double}}", "t<sub>double</sub>"),
        "t_70": (r"t_{70}", "t<sub>70</sub>"),
    }  # fmt: skip
    starts = {"y": ("y_0", "y<sub>0</sub>")}
    rows = ["Δy = g y", "t_double = ln(2) / ln(1 + g)", "t_70 = 70 / (100 g)"]
    axes = (("g", "t_double"), ("g", "t_70"), ("y", "Δy"))
    reach = {"g": (0.0, 0.1), "y": 3.0}
    graphs = {"path": "_draw_path", "doubling time": "_draw_doubling"}
    called = "growth"
    real_letters = ("g", "y")
    path_graph = "path"
    main = "y"
    years = 100
    when = 100

    def _draw_path(self) -> Graph:
        """Constant growth over the years, on a linear or a ratio scale: Figures 3.3 and 3.4."""
        d = Drawing(self)
        n = self.years
        simple = [calc("*", d.now("y", year=0), calc("+", 1, calc("*", d.now("g"), t))) for t in range(n + 1)]
        d.line(list(range(n + 1)), simple, GAP, "year %{x}<br>without compounding: %{y:.3~g}", width=1.6, dash="dot")
        path_steps(d, "y", n, "income per person", [
            ("g", *_pace(d), "This is a growth effect: on a ratio scale, each path is a straight line, a change of g changes its slope, and the distance between the two lines becomes larger every year."),
            ("y", "Income is higher in year 0", "Income is lower in year 0", "This is a level effect: on a ratio scale, the two paths are parallel, because both grow at the same rate."),
        ])  # fmt: skip
        late, before = _amount(d.now("y", year=n)), _amount(d.start("y", year=n))

        def rule(of, who: str | dict) -> dict:
            """Income doubles, halves, or stays. `who` stands behind it when two economies are in the graph."""
            g, years = of("g"), tenth(calc("size", of("t_double")))
            size = percent(calc("size", g))
            return words("Income", who, if_positive(
                calc("-", calc("size", g), 1e-9),
                words(if_positive(g, " grows", " falls"), " by ", size, " percent a year, so it ", if_positive(g, "doubles", "halves"), " every ", years, " years."),
                " does not change.",
            ))  # fmt: skip

        if d.named:
            first = words(rule(d.now, words(" of ", THE_NAME)), " ", rule(d.start, words(" of ", START_NAME)))
            tell = [told_change(d, f"income after {n} years", late, before)]
        else:
            first = words(rule(d.now, ""), " After ", n, " years, it is ", late, ".")
            tell = [instead(f"income after {n} years", before, late)]
        made = d.path("y", n, ratio="offer", first=first, title=words("Constant growth in ", d.place()), tell=tell,
                      still="Turn on the ratio scale. What shape does constant growth have there?")  # fmt: skip
        made._picture.story["outcomes"] = []
        made._picture.legend = [*made._picture.legend, {"mark": "dots", "text": "without compounding", "color": GAP, "show": True}]
        made._picture.equations = [*d.equation("Δy"), *d.equation("t_double")]
        return self._named(made)

    def _named(self, made: Graph) -> Graph:
        """The sentences speak of income. With what="world population (billions)", they speak of world population."""
        if self.meaning["y"] == type(self).meaning["y"]:
            return made
        name = self.meaning["y"].partition(" (")[0]

        def told(x: object) -> object:
            if isinstance(x, str):
                return x.replace("income per person", name).replace("Income per person", capital(name)).replace("Income", capital(name)).replace("income", name)
            return {k: told(v) for k, v in x.items()} if isinstance(x, dict) else [told(v) for v in x] if isinstance(x, (list, tuple)) else x

        made._picture.story, made._picture.steps = told(made._picture.story), told(made._picture.steps)
        return made

    def _draw_data(self) -> Graph:
        """Constant growth beside the income of a real country."""
        return growth_beside_data(self)

    def _solve(self) -> None:
        if self._numbers.get("g") == 0 and any(row.name == "t_double" for row in self._lines):
            raise ValueError("With a growth rate of zero, income never doubles. Choose another g, such as 0.001.")
        super()._solve()

    def solve(self) -> Result:
        return self._halves(super().solve())

    def compare(self, *others) -> Result:
        return self._halves(super().compare(*others))

    compare.__doc__ = Book.compare.__doc__

    @staticmethod
    def _halves(result: Result) -> Result:
        """An income that falls never doubles. The table says what a doubling time below zero means."""
        for letter in ("t_double", "t_70"):
            if letter in result.data.index and (result.data.loc[letter].drop("meaning") < 0).any():
                result.data.loc[letter, "meaning"] = f"{result.data.loc[letter, 'meaning']}. {HALVES}"
        return result

    def _draw_doubling(self) -> Graph:
        """The doubling time for every growth rate, and the Rule of 70."""
        d = Drawing(self)
        low, high, top = 0.005, 0.1, 145
        time, before = d.now("t_double"), d.start("t_double")
        grows, grew = (calc("-", of("g"), 1e-9) for of in (d.now, d.start))
        falls = if_positive(calc("-", calc("size", d.now("g")), 1e-9), words("Income falls, so it never doubles. It halves in about ", tenth(calc("size", time)), " years."), "Income does not change, so it never doubles.")
        inside, begins = (calc("least", calc("-", of("g"), low - 1e-9), calc("-", high + 1e-9, of("g"))) for of in (d.now, d.start))
        along = if_positive(calc("least", inside, begins), "The point moves along the curve.", if_positive(inside, "", f"The picture shows only growth rates from {low} to {high:g}, so the point is not in it."))
        d.line(d.sweep("g", low, high, "g"), d.sweep("g", low, high, "t_70"), GAP, "Rule of 70<br>g = %{x:.3~g}<br>%{y:.3~g} years", width=1.6, dash="dot")
        made = d.curve("g", "t_double", ends=(low, high), height=[0, top], title=words("The doubling time in ", d.place()))
        both = calc("least", grows, grew)
        halves = words("income falls, so it never doubles, and it halves in about ", tenth(calc("size", time)), " years")
        still = "income does not change, so it never doubles"
        first = d.start("g")  # the task stays inside the picture
        task = if_positive(calc("-", low, first), "Move g to 0.02.", words("Move g from ", first, " to ", calc("*", first, if_positive(calc("-", first, 0.05), 0.5, 2)), "."))
        picture = made._picture
        picture.story |= {
            "outcomes": [],
            "tell": [if_positive(both, told_change(d, "the doubling time", tenth(time), tenth(before), " years"), if_positive(grows, words("income doubles every ", tenth(time), " years"), if_positive(calc("*", d.now("g"), -1), halves, still)))],
            "still": if_positive(grows, words(task, " What happens to the doubling time?"), falls),
            "notes": [{"moved": ["g"], "text": along}],
        }  # fmt: skip
        if picture.steps:
            on_axis = "g is on the axis, so a change of g moves the point along the curve."
            picture.steps["first"]["text"] = words(if_positive(grows, words("At g = ", d.now("g"), ", the doubling time t_double is ", tenth(time), " years."), words("g is ", d.now("g"), ". ", falls)), " ", on_axis)
            rose, slower = _pace(d)
            why = words(if_positive(calc("-", d.now("g"), d.start("g")), rose, slower), ": ", change(d, "g"), ". g is on the axis, so the curve stays. ")
            lesson = " With twice the growth rate, income needs about half of the time to double."
            result = if_positive(both, words(from_to("The doubling time t_double", tenth(before), tenth(time), " years"), ".", lesson), if_positive(grows, words("Income doubles every ", tenth(time), " years."), falls))
            for one in (s for turn in picture.steps["rounds"] if turn["letters"] == ["g"] for s in turn["steps"]):
                one["text"] = words(why, along, if_positive(calc("least", inside, calc("*", begins, -1)), "", " "), result)
        for one in picture.sliders:  # the picture begins at 0.005
            own = {self._numbers["g"], (self._before or self)._numbers["g"]}
            one["values"] = [v for v in one["values"] if v >= low or v in own] if one["letter"] == "g" else one["values"]
        made._picture.legend = [*made._picture.legend, {"mark": "dots", "text": "Rule of 70", "color": GAP, "show": True}]
        return self._named(made)


def growth(
    g: float = Usual(0.02), y0: float = Usual(6), name: str | None = None,
    country: str | None = None, start: int | None = None, end: int | None = None, data: object = None, what: str | None = None,
) -> Growth:  # fmt: skip
    """The constant growth rule of Chapter 3: y grows by the same percentage every year.

    pm.growth().plot()                       100 years of growth. Turn on the ratio scale.
    pm.growth().change(g=0.03).plot()        one more point of growth
    pm.growth().plot("doubling time")        the Rule of 70
    pm.growth().table(years=100, every=10)
    pm.growth(y0=6, g=0.02, what="world population (billions)").plot()

    With true data:

    japan = pm.growth(country="Japan")       GDP per person of 1990, and its average growth rate until 2023
    japan.plot("data")                       constant growth beside the GDP per person in the data
    japan.sources()                          where each number comes from

    g: growth rate, such as 0.02 for 2 percent a year
    y0: income per person in year 0
    name: the name of the economy
    country: a real country, such as "Japan" or "JPN". Then the data set both numbers. y0 is in thousands of US dollars of 2021,
        in national prices, and g is the constant rate that leads from the first year to the last one.
    start, end: the first and the last year of the data. Without them, all years since 1990. The data begin in 1970.
    data: your own table, with the columns year, real_gdp (millions, without inflation), and population (millions of people), or
        with the columns year and gdp_per_person
    what: the name of the number that grows, such as "world population (billions)", for the axis and the sentences.
        Without it, y is income per person.

    The graphs are "path", "doubling time", and with a country also "data".
    """
    if what is not None and (not isinstance(what, str) or not what.strip()):
        raise ValueError('what= is the name of the number that grows, such as what="world population (billions)".')
    if country is not None or data is not None or start is not None or end is not None:
        refuse(country, data, g=g, y0=y0)
        if what is not None:
            raise ValueError("The data have GDP per person, so what= works only without country= and data=.")
        real = Real(country, start, end, data)
        facts = growth_numbers(real)
        return real.tell(Growth.make(name or real.country, **facts), facts)
    made = Growth.make(name or "Islandia", g=g, y=y0)
    if what is not None:
        made.meaning = made.meaning | {"y": what.strip()}
    return made


# The quantity theory -------------------------------------------------------------------------------


MONEY = {
    "M": ("The money supply is larger from the start", "The money supply is smaller from the start"),
    "V": ("Each unit of money is used more often", "Each unit of money is used less often"),
    "Y": ("The economy produces more goods", "The economy produces fewer goods"),
}  # fmt: skip
SHRINK = "It is a growth rate in percent. Nothing can shrink by 100 percent a year or more."


def of_growth(d: Drawing, letter: str, what: str, constant: str, verbs: tuple[str, str] = ("grows", "falls"), then: tuple[str, str] = ("", "")) -> tuple[object, object]:  # fmt: skip
    """The words for a rise and for a fall of a growth rate. A growth rate below zero that rises is a slower fall."""
    now, start, (grows, falls) = d.now(letter), d.start(letter), verbs
    flat, above, was_above, was_below = is_at(now, 0), calc("-", now, 1e-9), calc("-", start, 1e-9), calc("-", -1e-9, start)
    up = first_of((flat, constant), (above, words(f"{what} {grows}", if_positive(was_above, " faster", ""))), otherwise=f"{what} {falls} more slowly")
    down = first_of((flat, constant), (above, f"{what} {grows} more slowly"), otherwise=words(f"{what} {falls}", if_positive(was_below, " faster", "")))
    return words(up, then[0]), words(down, then[1])


def growth_of_money(d: Drawing) -> dict[str, tuple]:
    """What a change of each growth rate means, and why inflation changes."""
    return {
        "g_M": (*of_growth(d, "g_M", "The central bank lets the money supply", "The central bank keeps the money supply constant", ("grow", "fall")), "One more point of money growth gives one more point of inflation, because real GDP does not depend on money."),
        "g_Y": (*of_growth(d, "g_Y", "Real GDP", "Real GDP is constant"), "Each year, there are more goods for the same money than without the change, so inflation is lower.", "Each year, there are fewer goods for the same money than without the change, so inflation is higher."),
        "g_V": (*of_growth(d, "g_V", "Velocity", "Velocity is constant"), "Each year, the same money pays for more spending than without the change, so inflation is higher.", "Each year, the same money pays for less spending than without the change, so inflation is lower."),
    }  # fmt: skip


def signed(x: object) -> object:
    """A number behind a plus or a minus: 5 + (−2)"""
    return if_positive(calc("*", x, -1), words("(", x, ")"), x)


class QuantityTheory(Book):
    """Money, velocity, prices, and real GDP. Growth rates are in percent."""

    function = "quantity_theory"
    keywords = ("g_M", "g_Y", "g_V", "M", "V", "Y")
    called = "quantity_theory"
    real_letters = ("g_M", "g_Y")
    arguments = {"M": "M0", "Y": "Y0", "V": "V0"}
    also = {"M0": "M", "Y0": "Y", "V0": "V"}
    example = "P* = M V / Y"
    shape = "line"
    positive = ("M", "V", "Y")
    limits = {i: (-99, None, SHRINK) for i in ("g_M", "g_Y", "g_V")}
    meaning = {
        "g_M": "growth of the money supply (percent)",
        "g_Y": "growth of real GDP (percent)",
        "g_V": "growth of velocity (percent)",
        "M": "money supply",
        "V": "velocity of money",
        "Y": "real GDP",
        "P*": "price level",
        "π*": "inflation (percent)",
        "ΔM": "new money in one year",
        "ΔV": "change in velocity",
        "ΔY": "change in real GDP",
    }
    hidden = ("ΔM", "ΔV", "ΔY")
    shown = {
        "g_M": bar("g", "M"), "g_Y": bar("g", "Y"), "g_V": bar("g", "V"), "M": (r"\bar{M}_t", "M\u0304<sub>t</sub>"), "V": (r"\bar{V}_t", "V\u0304<sub>t</sub>"),
        "Y": (r"\bar{Y}_t", "Y\u0304<sub>t</sub>"), "P*": ("P_t^*", "P<sub>t</sub>*"), "π*": (r"\pi^*", "π*"),
        "ΔM": (r"\Delta M_{t+1}", "ΔM<sub>t+1</sub>"), "ΔV": (r"\Delta V_{t+1}", "ΔV<sub>t+1</sub>"), "ΔY": (r"\Delta Y_{t+1}", "ΔY<sub>t+1</sub>"),
    }  # fmt: skip
    starts = {i: (rf"\bar{{{i}}}_0", f"{i}\u0304<sub>0</sub>") for i in "MVY"}
    rows = ["P* = M V / Y", "π* = g_M + g_V − g_Y", "ΔM = g_M / 100 × M", "ΔV = g_V / 100 × V", "ΔY = g_Y / 100 × Y"]
    axes = (("g_M", "π*"), ("g_Y", "π*"), ("g_V", "π*"), ("M", "P*"), ("V", "P*"), ("Y", "P*"))
    reach = {"g_M": (0.0, 20.0), "g_Y": (-2.0, 8.0), "g_V": (-4.0, 4.0), "M": 3.0, "V": 3.0, "Y": 3.0}
    graphs = {"inflation": "_draw_inflation", "price level": "_draw_prices", "countries": "_draw_world"}
    worlds = ("countries",)
    path_graph = "price level"
    main = "P*"
    years = 30
    when = 30

    def _draw_inflation(self) -> Graph:
        """Inflation for every rate of money growth, equation (6)."""
        d = Drawing(self)
        high = d.model.reach["g_M"][1]
        exact, close = self._exact(d)
        made = d.curve("g_M", "π*", ends=(0, max(high, d.now_numbers["g_M"] * 1.1)), title=words("Money growth and inflation in ", d.place()),
            still="Move g_M by one point. By how many points does inflation change?",
            reasons=growth_of_money(d),
            notes=[{"moved": ["g_M", "g_Y", "g_V"], "text": if_positive(close, "", words("This rule for growth rates is an approximation. Exactly, inflation is ", exact, " percent."))}],
        )  # fmt: skip
        made._picture.subtitle += " &nbsp; (the rule for growth rates, an approximation)"
        return made

    @staticmethod
    def _exact(d: Drawing) -> tuple[object, object]:
        """Inflation from the quantity equation itself, and a number that is positive when the rule for growth rates gives the same."""
        exact = d.now("100 × ((1 + g_M / 100) × (1 + g_V / 100) / (1 + g_Y / 100) − 1)")
        return hundredth(exact), calc("-", 0.005, size(calc("-", exact, d.now("π*"))))

    def _draw_prices(self) -> Graph:
        """The price level over the years, on a ratio scale."""
        d = Drawing(self)
        n = self.years
        slope = "On the ratio scale, the slope of the path is inflation. It is different from now on, so on this scale the distance between the two paths becomes larger every year."
        shift = "Inflation is the same as before, so the two paths are parallel: only the level of prices is different."
        neutral = " Real GDP does not change, so money is neutral in the long run."
        why, (exact, close) = growth_of_money(d), self._exact(d)
        path_steps(d, "P*", n, "the price level", [(i, *(why[i][:2] if i in why else MONEY[i]), slope if i[0] == "g" else shift + neutral * (i == "M")) for i in self.keywords], begin=words("Inflation is ", if_positive(close, "", "about "), d.now("π*"), " percent a year."))
        first = words("Inflation is ", if_positive(close, "", "about "), d.now("g_M"), " + ", signed(d.now("g_V")), " − ", signed(d.now("g_Y")), " = ", d.now("π*"), " percent a year", if_positive(close, "", words(" (exactly ", exact, " percent, because the rule for growth rates is an approximation)")), ". After ", n, " years, the price level is ", hundredth(d.now("P*", year=n)), ".")
        made = d.path("P*", n, ratio="on", first=first, title=words("The price level of ", d.place()), label="Price level, P*", tell=[instead(f"the price level after {n} years", hundredth(d.start("P*", year=n)), hundredth(d.now("P*", year=n)))],
                      still="Move g_M, and then M0. Which one changes inflation, and which one only the level of prices?")  # fmt: skip
        made._picture.story["outcomes"] = []
        made._picture.equations = [*d.equation("P*"), *d.equation("π*")]
        return made

    def _draw_world(self, country: str = "Bolivia") -> Graph:
        """Money growth and inflation in 147 real countries since 1990."""
        return money_growth_graph(country)

    def _draw_data(self) -> Graph:
        """The inflation that the quantity theory predicts, and actual inflation, year by year."""
        return money_and_prices(self)


def quantity_theory(
    g_M: float = Usual(5), g_Y: float = Usual(3), g_V: float = Usual(0), M0: float = Usual(100), V0: float = Usual(2), Y0: float = Usual(200), name: str | None = None,
    country: str | None = None, start: int | None = None, end: int | None = None, data: object = None,
) -> QuantityTheory:  # fmt: skip
    """The quantity theory of money, Chapter 8: M V = P Y, so inflation is money growth minus the growth of real GDP.

    pm.quantity_theory().plot()                          inflation for every rate of money growth
    pm.quantity_theory().change(g_M=10).plot()           the central bank lets the money supply grow faster
    pm.quantity_theory().change(g_M=10).plot("price level")
    pm.quantity_theory().change(M0=200).plot("price level")    twice the money, twice the price level
    pm.quantity_theory().plot("countries", country="Japan")    real data: 147 countries since 1990

    Growth rates are in percent: 5 is 5 percent a year. π* = g_M + g_V − g_Y is the rule for growth rates, an approximation
    that is good for low rates. The path of the price level compounds exactly.

    g_M: growth of the money supply
    g_Y: growth of real GDP
    g_V: growth of velocity. The quantity theory sets it to zero.
    M0: money supply in year 0
    V0: velocity of money in year 0
    Y0: real GDP in year 0
    name: the name of the economy

    With true data:

    bolivia = pm.quantity_theory(country="Bolivia")     the averages of the data since 1990: g_M and g_Y
    bolivia.plot("data")                                the inflation that the model predicts, and actual inflation
    bolivia.sources()                                   where each number comes from
    pm.quantity_theory(country="Japan", start=2010)     other years

    country: a country of pm.data("country list"). The data set g_M and g_Y, and the other numbers stay as they are.
    start, end: the years for the averages. Without them, 1990 to the last year. Both averages use the same years.
    data: your own table, or a CSV file, with the columns year, money_growth, and growth, all in percent. The graph "data" also needs inflation.

    The graphs are "inflation", "price level", and "countries". With a country, also "data".
    """
    if country is not None or data is not None or start is not None or end is not None:
        refuse(country, data, g_M=g_M, g_Y=g_Y)
        real = Real(country, start, end, data, since=1990, together=("money_growth", "growth", "inflation"))
        facts = {"g_M": real.mean("money_growth"), "g_Y": real.mean("growth")}
        numbers = {i: v if v is not None else usual for (i, v), usual in zip(facts.items(), (g_M, g_Y), strict=True)}
        made = QuantityTheory.make(name or real.country, **numbers, g_V=g_V, M=M0, V=V0, Y=Y0)
        note = "The supply of money is broad money: cash and most bank deposits. Simple averages of the yearly rates, over years with money growth, real growth, and inflation."
        note = " ".join(i for i in (note, money_of_others(real.country, int(real.rows.year.max()))) if i)
        return real.tell(made, facts, note, yours(g_V=g_V, M=M0, V=V0, Y=Y0))
    return QuantityTheory.make(name or "Islandia", g_M=g_M, g_Y=g_Y, g_V=g_V, M=M0, V=V0, Y=Y0)


# Seigniorage ---------------------------------------------------------------------------------------


class Seigniorage(Book):
    """The revenue from printing money, and the inflation that a deficit needs. Rates and shares are in percent."""

    function = "seigniorage"
    keywords = ("σ", "V", "g_Y")
    arguments = {"σ": "sigma"}
    example = "g_M = 100 σ V / (100 − σ V)"
    positive = ("σ", "V")
    limits = {"g_Y": (-99, None, SHRINK)}
    meaning = {
        "σ": "deficit that new money pays (percent of GDP)",
        "V": "velocity of currency",
        "g_Y": "growth of real GDP (percent)",
        "g_M": "growth of the money supply (percent)",
        "π": "inflation (percent)",
        "ceiling": "highest possible seigniorage (percent of GDP)",
    }
    shown = {"σ": (r"\sigma", "σ"), "V": bar("V"), "g_Y": bar("g", "Y"), "g_M": ("g_{M}", "g<sub>M</sub>"), "π": (r"\pi", "π"), "ceiling": (r"\text{ceiling}", "ceiling")}
    rows = ["g_M = 100 σ V / (100 − σ V)", "π = 100 ((100 + g_M) / (100 + g_Y) − 1)", "ceiling = 100 / V"]
    axes = (("σ", "g_M"), ("σ", "π"), ("V", "π"), ("V", "g_M"), ("V", "ceiling"))
    reach = {"σ": (0.5, 6.0), "V": (4.0, 16.0), "g_Y": (-3.0, 8.0)}
    graphs = {"diagram": "_draw_diagram", "inflation": "_draw_inflation", "data": "_draw_data"}
    real_letters = ("σ", "V", "g_Y")
    worlds = ("data",)
    main = "g_M"

    WHY = {
        "σ": ("The government has to pay a larger deficit with new money", "The government has to pay a smaller deficit with new money"),
        "V": ("People hold less currency for each unit of GDP, so the inflation tax has a smaller base", "People hold more currency for each unit of GDP, so the inflation tax has a larger base"),
    }  # fmt: skip

    def _solve(self) -> None:
        super()._solve()
        sigma, V = self._numbers.get("σ"), self._numbers.get("V")
        if sigma and V and sigma * V >= 100:
            raise ValueError(f"New money cannot pay for this deficit. With V = {V:g}, seigniorage stays below 100 / V = {100 / V:.3g} percent of GDP, however fast money grows. Choose a smaller sigma or a smaller V.")

    def _below_ceiling(self) -> Drawing:
        """The picture of a copy of this economy, in which both sliders together stay below the ceiling."""
        made = copy(self)
        old = self._before._numbers if self._before is not None else self._numbers
        sigma, V = max(self["σ"], old["σ"]), max(self["V"], old["V"])
        most = max(6.0, sigma)
        fast = max(V, min(16.0, 0.2 * int(5 * 96 / most)))
        large = max(sigma, min(most, 0.1 * int(10 * 96 / fast)))
        why = "With a larger number, new money cannot pay for the deficit: seigniorage stays below 100 / V percent of GDP."
        made.reach = type(self).reach | {"σ": (0.5, large), "V": (4.0, fast)}
        made.limits = type(self).limits | {"σ": (0.1, large, why), "V": (1, fast, why)}
        return Drawing(made)

    @staticmethod
    def _more_goods(d: Drawing) -> tuple[object, object]:
        """Real GDP is on no line of the diagram: it decides how much of the new money becomes inflation."""
        return of_growth(d, "g_Y", "Real GDP", "Real GDP is constant", then=(", so people need more money for their payments than without the change", ", so people need less money for their payments than without the change"))  # fmt: skip

    def _draw_diagram(self) -> Graph:
        """Seigniorage for every rate of money growth, equation (10) of Chapter 8, and the deficit."""
        d = self._below_ceiling()
        less, more = "The deficit is larger than the revenue from new money. The central bank prints faster, until the revenue is as large as the deficit.", "The revenue from new money is larger than the deficit. The central bank can print more slowly."
        curve = Line("seigniorage", "100 g_M / ((100 + g_M) V)", BLUE, {"V": self.WHY["V"]}, (less, more), straight=False, inverse="100 level V / (100 − level V)", way="up", falls=False, tag=0.9, by="x", word="seigniorage curve")  # fmt: skip
        need = Line("deficit", "σ", INK, {"σ": self.WHY["σ"]}, (less, more), way="up", falls=False, by="x", word="deficit line", tag=0.97)
        right = level(200, calc("*", d.now("g_M"), 1.35))
        top = level(12, calc("*", d.now("ceiling"), 1.15))
        d.line([0, right], [d.now("ceiling")] * 2, GAP, "ceiling<br>%{y:.3~g} percent of GDP", width=1.6, dash="dot")
        d.note(right, d.now("ceiling"), words("ceiling 1/V: ", tenth(d.now("ceiling")), " percent"), GAP, xanchor="right", yanchor="bottom", yshift=2)
        cross(d, "g_M", "σ", [curve, need], ((0, right), (0, top)), ("money growth", "the deficit"), (" percent", " percent of GDP"), titles=("Money growth (percent a year)", "Seigniorage and deficit (percent of GDP)"),
              start=words("Seigniorage pays for the deficit when money grows by ", tenth(d.start("g_M")), " percent a year."),
              end=words("New money pays for the deficit again. ", before_and_after(("money growth", tenth(d.start("g_M")), tenth(d.now("g_M")), " percent"), ("inflation", tenth(d.start("π")), tenth(d.now("π")), " percent"))), whole=words("money growth is now ", tenth(d.now("g_M")), " percent, and inflation is ", tenth(d.now("π")), " percent"))  # fmt: skip
        letters = [i for i in ("σ", "V", "g_Y") if i in d.now_numbers]
        told = words(before_and_after(("inflation", tenth(d.start("π")), tenth(d.now("π")), " percent")), "A deficit of ", d.now("σ"), " percent of GDP needs money growth of ", tenth(d.now("g_M")), " percent a year. This gives an inflation of ", tenth(d.now("π")), " percent. However fast money grows, seigniorage stays below ", tenth(d.now("ceiling")), " percent of GDP.")
        less_inflation = ("The same money growth then causes less inflation.", "The same money growth then causes more inflation.")
        notes = [{"moved": ["g_Y"], "text": words("Neither line depends on g_Y, so a change of g_Y does not change money growth. ", moves(d, "g_Y", *(words(i, ". ") for i in self._more_goods(d))), moves(d, "g_Y", *less_inflation))}]  # fmt: skip
        self._growth_step(d, less_inflation)
        doubles = d.now_numbers["σ"] == 3 and d.model.limits["σ"][1] >= 6
        still = "Double the deficit: move sigma to 6. Does inflation double too?" if doubles else "Move sigma step by step. Does each step change inflation by the same number of points?"
        return d.finish(words("Seigniorage in ", d.place()), d.story([], letters, still, notes, told), d.sliders(letters), [*d.equation("g_M"), *d.equation("π")])  # fmt: skip

    def _growth_step(self, d: Drawing, less_inflation: tuple[str, str]) -> None:
        """A change of g_Y moves no line and no point, so it has only one step, before the step with all changes."""
        s = Steps(d, ("g_M", "σ"))
        s.round(["g_Y"])
        s.step("plain", "The lines stay", words(moves(d, "g_Y", *(words(i, ": ", change(d, "g_Y"), ". ") for i in self._more_goods(d))), "Neither line depends on g_Y, so money growth stays the same. ", moves(d, "g_Y", *less_inflation), " ", from_to("Inflation", tenth(d.start("π")), tenth(d.now("π")), " percent"), "."), differ(d.now("g_Y"), d.start("g_Y"), 1e-9), again="Now the next change.")  # fmt: skip
        rounds = d.steps["rounds"]
        rounds.insert(len(rounds) - 1 if rounds[-1].get("whole") else len(rounds), s.rounds[0])

    def _draw_inflation(self) -> Graph:
        """Inflation for every deficit that new money pays: it has no limit near the ceiling."""
        d = self._below_ceiling()
        last = d.model.reach["σ"][1]
        high = level(200, calc("*", d.now("π"), 1.3))
        return d.curve("σ", "π", ends=(0.4, last), height=[0, high], title=words("The deficit and inflation in ", d.place()), still="Move sigma step by step. Is each step of inflation as large as the one before?",
            reasons={"σ": (*self.WHY["σ"], "Each additional percent of GDP needs a larger rise of inflation than the one before, because the revenue depends on the share of new money in all money. This share comes closer and closer to 100 percent, but it never reaches it.", "Each percent of GDP less brings inflation down, and the first one helps most."),
                     "V": (*self.WHY["V"], "The same deficit needs faster money growth.", "The same deficit needs slower money growth."),
                     "g_Y": (*self._more_goods(d), "The same money growth then causes less inflation.", "The same money growth then causes more inflation.")})  # fmt: skip


    def _draw_data(self, country: str | None = None) -> Graph:
        """Average deficits and average inflation of real countries, beside the inflation that would pay for the whole deficit."""
        numbers = {i: self._numbers[i] for i in ("V", "g_Y") if i in self._numbers}
        return with_note(deficit_graph(country, self.true and self.true.real, **numbers), not_used(self, *numbers))


CURRENCY = ("Bolivia", "United States")  # the countries whose base money or currency is in the data


def money_numbers(real: Real) -> tuple[dict, str]:
    """The deficit, the velocity of currency, and real growth, as averages over the same years, and what the data could not set."""
    velocity = real.has("base_money") and (real.country in CURRENCY or real.country in real.mine)
    known = [i for i in ("budget_balance", "growth", *(["base_money"] if velocity else [])) if real.has(i)]
    if not known:
        return {}, ""
    t = real.values(*known)
    years = f"{t.index[0]} to {t.index[-1]}" if len(t) > 1 else f"{t.index[0]}"

    def of(what: str) -> str:
        return f"the average {what}, {years}" if len(t) > 1 else f"the {what} of {years}"

    if len(t) > 1 and t.index[-1] - t.index[0] + 1 > len(t):
        years += f" ({len(t)} years with data)"
    facts, note = {}, []
    if "budget_balance" in t:
        lack = -float(t.budget_balance.mean())
        if lack >= 0.1:
            facts["σ"] = real.fact(lack, of("budget deficit"), t.index, "budget_balance")
            note.append("This is a what-if: new money pays the whole deficit. In the data, governments also borrow, so actual inflation can be much lower.")
        else:
            note.append(f"The data have no {'average ' if len(t) > 1 else ''}deficit here: the budget balance is {show(round(-lack, 1))} percent of GDP{'' if len(t) > 1 else f' in {years}'}. So sigma does not come from the data.")
    if velocity and "base_money" in t:
        what = "currency" if real.country == "United States" else "base money, which is currency and the reserves of banks" if real.country == "Bolivia" else "your money"
        facts["V"] = real.fact(100 / float(t.base_money.mean()), f"GDP divided by {what}, {years}", t.index, "base_money")
    elif "σ" in facts:
        note.append("The data have no currency of this country, so V does not come from it, and inflation depends strongly on V.")
    note.append(money_of_others(real.country, int(t.index[-1])))
    if "growth" in t:
        facts["g_Y"] = real.fact(float(t.growth.mean()), of("growth rate of real GDP"), t.index, "growth")
    return facts, " ".join(i for i in note if i)


def seigniorage(
    sigma: float = Usual(3), V: float = Usual(12), g_Y: float = Usual(3), name: str | None = None, country: str | None = None, start: int | None = None, end: int | None = None, data: object = None
) -> Seigniorage:
    """Seigniorage, Chapter 8: how much inflation a government needs to pay for a deficit with new money.

    pm.seigniorage().plot()                   seigniorage, the deficit, and the ceiling
    pm.seigniorage().change(sigma=6).plot()   twice the deficit
    pm.seigniorage().change(V=16).plot()      people hold less currency
    pm.seigniorage().plot("inflation")        inflation for every deficit

    All rates and shares are in percent: 3 is 3 percent.

    sigma: the deficit that the government pays with new money, in percent of GDP
    V: velocity of currency: GDP divided by the currency that people hold. In the United States, it is about 12.
    g_Y: growth of real GDP
    name: the name of the economy

    With true data:

    bolivia = pm.seigniorage(country="Bolivia")          what if new money paid the whole deficit of Bolivia?
    bolivia.plot()                                       the money growth and the inflation that this needs
    bolivia.plot("data")                                 deficits and inflation in more than 100 countries
    pm.seigniorage().plot("data", country="Japan")       the same graph, with another country
    bolivia.sources()                                    where each number comes from

    country: a country of pm.data("country list"). The data set g_Y, sigma when there is an average deficit, and V for Bolivia and the United States.
    start, end: the years for the averages. Without them, 2000 to the last year.
    data: your own table, or a CSV file, with the column year and some of budget_balance (percent of GDP, a deficit is below zero), growth (percent), base_money (percent of GDP), and inflation (percent).

    The graphs are "diagram", "inflation", and "data". Seigniorage stays below 1/V of GDP, so a larger deficit has no answer.
    """
    if country is not None or data is not None or start is not None or end is not None:
        real = Real(country, start, end, data, since=2000)
        facts, note = money_numbers(real)
        if not facts and note:
            raise ValueError(f"{note.split('. So sigma')[0]}. A government without a deficit needs no new money, so this model has no number to take from your table.")
        typed = {"σ": ("sigma", sigma), "V": ("V", V), "g_Y": ("g_Y", g_Y)}
        refuse(country, data, **{word: value for i, (word, value) in typed.items() if i in facts})
        numbers = {i: facts.get(i, value) for i, (_, value) in typed.items()}
        if numbers["σ"] * numbers["V"] >= 100:
            raise ValueError(
                f"New money cannot pay for the average deficit of {the(real.country)}, {show(round(numbers['σ'], 1))} percent of GDP: with V = {show(numbers['V'])}, seigniorage stays below {show(round(100 / numbers['V'], 1))} percent of GDP. "
                "Choose other years with start= and end=."
            )
        return real.tell(Seigniorage.make(name or real.country, **numbers), facts, note, yours(**{i: value for i, (_, value) in typed.items() if i not in facts}))
    return Seigniorage.make(name or "Islandia", σ=sigma, V=V, g_Y=g_Y)


# The Fisher equation -------------------------------------------------------------------------------


class Fisher(Book):
    """The nominal and the real interest rate, in percent. R = i − π is an approximation: exactly, 1 + R = (1 + i) / (1 + π)."""

    function = "fisher"
    keywords = ("i", "π", "π_e", "τ")
    arguments = {"π": "pi", "π_e": "pi_e", "τ": "tau"}
    optional = {"π_e": 2.0, "τ": 0.0}
    example = "R = i − π"
    limits = {"τ": (0, 0.9, "It is a share of the interest, so 25 percent is tau=0.25.")}
    shape = "line"
    meaning = {
        "i": "nominal interest rate (percent)",
        "π": "inflation (percent)",
        "π_e": "expected inflation (percent)",
        "τ": "tax rate on interest",
        "R": "real interest rate (percent)",
        "R_e": "real interest rate that people expected (percent)",
        "gain": "gain of borrowers from a surprise (points)",
        "R_net": "real interest rate after the tax (percent)",
    }
    shown = {"π": (r"\pi", "π"), "π_e": (r"\pi^e", "π<sup>e</sup>"), "τ": bar("τ"), "R_e": ("R^e", "R<sup>e</sup>"), "R_net": (r"R_{\text{net}}", "R<sub>net</sub>"), "gain": (r"\text{gain}", "gain")}
    axes = (("π", "R"), ("i", "R"), ("π", "R_net"), ("τ", "R_net"), ("π", "gain"))
    reach = {"i": (0.0, 15.0), "π": (-2.0, 15.0), "π_e": (-2.0, 15.0), "τ": (0.0, 0.6)}
    graphs = {"real rate": "_draw_real", "after tax": "_draw_tax", "data": "_draw_data"}
    real_letters = ("i", "π")
    worlds = ("data",)
    main = "R"

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        rows = ["R = i − π"]
        if "π_e" in letters:
            rows += ["R_e = i − π_e", "gain = π − π_e"]
        if "τ" in letters:
            rows += ["R_net = (1 − τ) i − π"]
        return rows

    def _draw_real(self) -> Graph:
        """The real interest rate for every rate of inflation, equation (8)."""
        d = Drawing(self)
        ends = (-2, max(12, 1.2 * d.now_numbers["π"]))
        if "π_e" in d.now_numbers:
            here = d.now("π_e")
            d.dot(here, d.now("R_e"), "expected", "bottom left", GAP, words("expected inflation: ", here, "<br>expected real rate: ", d.now("R_e")), symbol="square")
        made = d.curve("π", "R", ends=ends, title=words("The real interest rate in ", d.place()), still="Raise inflation while the nominal rate stays. Who gains, the borrower or the lender?", reasons={
            "π": ("Inflation is higher, and the nominal rate of the loan is fixed", "Inflation is lower, and the nominal rate of the loan is fixed", "The loan is paid back in money that buys less. This is worse for lenders and better for borrowers than before the change.", "The loan is paid back in money that buys more. This is better for lenders and worse for borrowers than before the change."),
            "i": ("The nominal rate is higher", "The nominal rate is lower", ""),
        })  # fmt: skip
        told = ""
        if "π_e" in d.now_numbers:
            gain = d.now("gain")
            told = if_positive(calc("-", calc("size", gain), 1e-6), words("People expected a real rate of ", d.now("R_e"), " percent. Inflation was ", points(gain), if_positive(gain, " higher than expected, so borrowers gain and lenders lose ", " lower than expected, so lenders gain and borrowers lose "), points(gain), "."), "Inflation is as expected, so nobody gains or loses.")
            made._picture.story["notes"] = [*made._picture.story["notes"], {"moved": list(d.now_numbers), "text": told}]
        exact = d.now("100 × ((100 + i) / (100 + π) − 1)")
        far = calc("-", size(calc("-", exact, d.now("R"))), 0.5)
        rough = if_positive(far, words("R = i − π is an approximation that is good for low rates. Exactly, the real rate is ", tenth(exact), " percent."), "")
        made._picture.story["notes"] = [*made._picture.story["notes"], {"moved": list(d.now_numbers), "text": rough}]
        made._picture.story["first"] = when("any", "", words(told, if_positive(far, " ", ""), rough) if told else rough)  # the notes say it after a move
        return made

    def _draw_tax(self) -> Graph:
        """A tax on nominal interest: with inflation, it takes more than its rate from the real return."""
        m = self._with({"τ"})
        if "τ" not in self._numbers:  # this graph needs a tax, so it takes 25 percent, before a change and after it
            before = m._before
            m = m.change(τ=0.25)
            m._before, m.place = None if before is None else before.change(τ=0.25), self.place
            if before is not None:
                m._before._before = None
        d = Drawing(m)
        made = d.curves("π", ["R", "R_net"], title=words("The tax on interest in ", d.place()))
        real, net, tax = d.now("R"), d.now("R_net"), d.now("τ")
        rate = calc("*", calc("-", 1, calc("/", net, real)), 100)
        begin = words("With a tax of ", percent(tax), " percent on interest, the real return is ", tenth(real), " percent before the tax and ", hundredth(net), " percent after it")
        told = first_of(
            (is_at(tax, 0), words("The tax rate is zero, so the real return is ", tenth(real), " percent before and after the tax.")),
            (is_at(d.now("i"), 0), words("The nominal rate is zero, so there is no interest to tax. The real return is ", tenth(real), " percent before and after the tax.")),
            (calc("*", d.now("i"), -1), words(begin, ". The nominal rate is below zero, so this formula gives a negative tax. In practice, there is then no interest to tax.")),
            (calc("-", real, 1e-6), words(begin, ". The tax takes ", tenth(rate), " percent of the real return.")),
            otherwise=words(begin, ", because the tax is a share of the nominal interest."),
        )
        made._picture.story |= {"first": told, "still": "Raise inflation. The tax rate stays. What happens to the return after the tax?", "outcomes": []}
        made._picture.layout["yaxis"]["title"] = {"text": "Real interest rate (percent)", "standoff": 8}
        made._picture.equations = [*d.equation("R"), *d.equation("R_net")]
        if self.true is not None and "τ" not in self._numbers:  # the student typed no tax
            made._picture.source = " ".join(("This graph uses a tax of 25 percent as an example.", sentence([self])))
        return made

    def _draw_data(self, country: str | None = None) -> Graph:
        """The nominal rate, inflation, and the real rate of a real country over the years."""
        return with_note(interest_graph(country, self.true and self.true.real), not_used(self))


def fisher(
    i: float = Usual(4), pi: float = Usual(2), pi_e: float | None = None, tau: float | None = None, name: str | None = None, country: str | None = None, start: int | None = None, end: int | None = None, data: object = None
) -> Fisher:
    """The Fisher equation of Chapter 8: the real interest rate is the nominal interest rate minus inflation, R = i − π.

    This is an approximation that is good for low rates. Exactly, 1 + R = (1 + i) / (1 + π) with rates as fractions.

    pm.fisher().plot()                                the real rate for every rate of inflation
    pm.fisher().change(pi=8).plot()                   inflation rises, and the nominal rate stays
    pm.fisher(pi_e=2).change(pi=8).plot()             a surprise: who gains, and who loses?
    pm.fisher(tau=0.25).plot("after tax")             a tax on nominal interest

    All rates are in percent: 4 is 4 percent. Only tau is a fraction.

    i: nominal interest rate
    pi: inflation
    pi_e: expected inflation, on which the borrower and the lender agreed. Without it, there is no surprise.
    tau: tax rate on interest, such as 0.25 for 25 percent. Without it, there is no tax, and the graph "after tax" uses 25 percent.
    name: the name of the economy

    With true data:

    bolivia = pm.fisher(country="Bolivia")                     the averages of the data since 1990: i and pi
    bolivia.plot("data")                                       the nominal rate, inflation, and the real rate over the years
    pm.fisher(country="United States", start=2021, end=2021)   one year
    pm.fisher().plot("data", country="Japan")                  the graph alone, for another country
    bolivia.sources()                                          where each number comes from

    country: one of about 50 countries with a short-term interest rate. The data set i and pi.
    start, end: the years for the averages. Without them, 1990 to the last year. Both averages use the same years.
    data: your own table, or a CSV file, with the columns year, short_rate, and inflation, both in percent.

    The graphs are "real rate", "after tax", and "data".
    """
    if country is not None or data is not None or start is not None or end is not None:
        refuse(country, data, i=i, pi=pi)
        real = Real(country, start, end, data, since=1990, together=("short_rate", "inflation"))
        facts = {"i": real.mean("short_rate"), "π": real.mean("inflation")}
        made = Fisher.make(name or real.country, i=i if facts["i"] is None else facts["i"], π=pi if facts["π"] is None else facts["π"], π_e=pi_e, τ=tau)
        return real.tell(made, facts, "R is the real rate after the fact, with the inflation that happened.", yours(π_e=pi_e, τ=tau))
    return Fisher.make(name or "Islandia", i=i, π=pi, π_e=pi_e, τ=tau)


__all__ = ["Fisher", "Growth", "QuantityTheory", "Seigniorage", "fisher", "growth", "quantity_theory", "seigniorage"]
