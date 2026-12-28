"""Growth rates and inflation in the long run: the constant growth rule of Chapter 3, and the quantity theory and the Fisher equation of Chapter 8."""

from __future__ import annotations

from pymacro102._draw import Drawing
from pymacro102._live import Graph, calc, if_positive, level, words
from pymacro102._look import BLUE, GAP, INK
from pymacro102._say import hundredth, percent, tenth
from pymacro102._steps import instead, points
from pymacro102.models._make import Book, bar, dated
from pymacro102.models.diagram import Line, before_and_after, cross, path_steps
from pymacro102.models.moneydata import money_growth_graph

# Growth -------------------------------------------------------------------------------------------


class Growth(Book):
    """A variable that grows by the same percentage every year."""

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
        double = d.now("t_double")
        grows = calc("-", d.now("g"), 1e-9)
        path_steps(d, "y", n, "income per person", [
            ("g", "Income grows faster", "Income grows more slowly", "This is a growth effect: on a ratio scale, each path is a straight line, a change of g changes its slope, and the distance between the two lines becomes larger every year."),
            ("y", "Income is higher in year 0", "Income is lower in year 0", "This is a level effect: on a ratio scale, the two paths are parallel, because both grow at the same rate."),
        ])  # fmt: skip
        first = if_positive(grows, words("Income grows by ", percent(d.now("g")), " percent a year, so it doubles every ", tenth(double), " years. After ", n, " years, it is ", tenth(d.now("y", year=n)), "."), words("After ", n, " years, income is ", tenth(d.now("y", year=n)), "."))
        made = d.path("y", n, ratio="offer", first=first, title=words("Constant growth in ", d.place()), tell=[instead(f"income after {n} years", tenth(d.start("y", year=n)), tenth(d.now("y", year=n)))],
                      still="Turn on the ratio scale. What shape does constant growth have there?")  # fmt: skip
        made._picture.story["outcomes"] = []
        made._picture.legend = [*made._picture.legend, {"mark": "dots", "text": "without compounding", "color": GAP, "show": True}]
        made._picture.equations = [*d.equation("Δy"), *d.equation("t_double")]
        return made

    def _solve(self) -> None:
        if self._numbers.get("g") == 0 and any(row.name == "t_double" for row in self._lines):
            raise ValueError("With a growth rate of zero, income never doubles. Choose another g, such as 0.001.")
        super()._solve()

    def _draw_doubling(self) -> Graph:
        """The doubling time for every growth rate, and the Rule of 70."""
        d = Drawing(self)
        falls = words("Income falls, so it never doubles: it halves in about ", tenth(calc("size", d.now("t_double"))), " years.")
        d.line(d.sweep("g", 0.005, 0.1, "g"), d.sweep("g", 0.005, 0.1, "t_70"), GAP, "Rule of 70<br>g = %{x:.3~g}<br>%{y:.3~g} years", width=1.6, dash="dot")
        made = d.curve("g", "t_double", ends=(0.005, 0.1), height=[0, 145], title=words("The doubling time in ", d.place()), still="Move g from 0.02 to 0.04. What happens to the doubling time?", notes=[{"moved": ["g"], "text": if_positive(calc("*", d.now("t_double"), -1), falls, "")}],
                       reasons={"g": ("Income grows faster", "Income grows more slowly", "With twice the growth rate, income needs half of the time to double."), "below": words(" ", falls)})  # fmt: skip
        made._picture.legend = [*made._picture.legend, {"mark": "dots", "text": "Rule of 70", "color": GAP, "show": True}]
        return made


def growth(g: float = 0.02, y0: float = 6, name: str = "Islandia") -> Growth:
    """The constant growth rule of Chapter 3: y grows by the same percentage every year.

    pm.growth().plot()                       100 years of growth. Turn on the ratio scale.
    pm.growth().change(g=0.03).plot()        one more point of growth
    pm.growth().plot("doubling time")        the Rule of 70
    pm.growth().table(years=100, every=10)

    g: growth rate, such as 0.02 for 2 percent a year
    y0: income per person in year 0
    name: the name of the economy

    The graphs are "path" and "doubling time".
    """
    return Growth.make(name, g=g, y=y0)


# The quantity theory -------------------------------------------------------------------------------


MONEY = {
    "g_M": ("The central bank lets the money supply grow faster", "The central bank lets the money supply grow more slowly"),
    "g_Y": ("Real GDP grows faster, so there are more goods to buy", "Real GDP grows more slowly, so there are fewer goods to buy"),
    "g_V": ("Each unit of money is used more and more often", "Each unit of money is used less and less often"),
    "M": ("The money supply is larger from the start", "The money supply is smaller from the start"),
    "V": ("Each unit of money is used more often", "Each unit of money is used less often"),
    "Y": ("The economy produces more goods", "The economy produces fewer goods"),
}  # fmt: skip


class QuantityTheory(Book):
    """Money, velocity, prices, and real GDP. Growth rates are in percent."""

    keywords = ("g_M", "g_Y", "g_V", "M", "V", "Y")
    arguments = {"M": "M0", "Y": "Y0", "V": "V0"}
    also = {"M0": "M", "Y0": "Y", "V0": "V"}
    example = "P* = M V / Y"
    shape = "line"
    positive = ("M", "V", "Y")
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
        return d.curve("g_M", "π*", ends=(0, max(high, d.now_numbers["g_M"] * 1.1)), title=words("Money growth and inflation in ", d.place()),
            still="Move g_M by one point. By how many points does inflation change?",
            reasons={"g_M": (*MONEY["g_M"], "One more point of money growth gives one more point of inflation, because real GDP does not depend on money."),
                     "g_Y": (*MONEY["g_Y"], "Part of the new money is needed to buy the additional goods, and only the rest raises prices.", "Less of the new money is needed to buy goods, so more of it raises prices."), "g_V": (*MONEY["g_V"], "")},
        )  # fmt: skip

    def _draw_prices(self) -> Graph:
        """The price level over the years, on a ratio scale."""
        d = Drawing(self)
        n = self.years
        slope = "On the ratio scale, the slope of the path is inflation. It is different from now on, so the two price levels move further apart every year."
        shift = "Inflation is the same as before, so the two paths are parallel: only the level of prices is different."
        neutral = " Real GDP does not change, so money is neutral in the long run."
        path_steps(d, "P*", n, "the price level", [(i, *MONEY[i], slope if i[0] == "g" else shift + neutral * (i == "M")) for i in self.keywords], begin=words("Inflation is ", d.now("π*"), " percent a year."))
        first = words("Inflation is ", d.now("g_M"), " + ", d.now("g_V"), " − ", d.now("g_Y"), " = ", d.now("π*"), " percent a year. After ", n, " years, the price level is ", hundredth(d.now("P*", year=n)), ".")
        made = d.path("P*", n, ratio="on", first=first, title=words("The price level of ", d.place()), label="Price level, P* (ratio scale)", tell=[instead(f"the price level after {n} years", hundredth(d.start("P*", year=n)), hundredth(d.now("P*", year=n)))],
                      still="Move g_M, and then M0. Which one changes inflation, and which one only the level of prices?")  # fmt: skip
        made._picture.story["outcomes"] = []
        made._picture.equations = [*d.equation("P*"), *d.equation("π*")]
        return made

    def _draw_world(self, country: str = "Bolivia") -> Graph:
        """Money growth and inflation in 128 real countries since 1990."""
        return money_growth_graph(country)


def quantity_theory(g_M: float = 5, g_Y: float = 3, g_V: float = 0, M0: float = 100, V0: float = 2, Y0: float = 200, name: str = "Islandia") -> QuantityTheory:
    """The quantity theory of money, Chapter 8: M V = P Y, so inflation is money growth minus the growth of real GDP.

    pm.quantity_theory().plot()                          inflation for every rate of money growth
    pm.quantity_theory().change(g_M=10).plot()           the central bank lets the money supply grow faster
    pm.quantity_theory().change(g_M=10).plot("price level")
    pm.quantity_theory().change(M0=200).plot("price level")    twice the money, twice the price level
    pm.quantity_theory().plot("countries", country="Japan")    real data: 128 countries since 1990

    Growth rates are in percent: 5 is 5 percent a year.

    g_M: growth of the money supply
    g_Y: growth of real GDP
    g_V: growth of velocity. The quantity theory sets it to zero.
    M0: money supply in year 0
    V0: velocity of money in year 0
    Y0: real GDP in year 0
    name: the name of the economy

    The graphs are "inflation", "price level", and "countries".
    """
    return QuantityTheory.make(name, g_M=g_M, g_Y=g_Y, g_V=g_V, M=M0, V=V0, Y=Y0)


# Seigniorage ---------------------------------------------------------------------------------------


class Seigniorage(Book):
    """The revenue from printing money, and the inflation that a deficit needs. Rates and shares are in percent."""

    keywords = ("σ", "V", "g_Y")
    arguments = {"σ": "sigma"}
    example = "g_M = 100 σ V / (100 − σ V)"
    positive = ("σ", "V")
    meaning = {
        "σ": "deficit that new money pays (percent of GDP)",
        "V": "velocity of currency",
        "g_Y": "growth of real GDP (percent)",
        "g_M": "growth of the money supply (percent)",
        "π": "inflation (percent)",
        "ceiling": "highest possible seigniorage (percent of GDP)",
    }
    shown = {"σ": (r"\sigma", "σ"), "V": bar("V"), "g_Y": bar("g", "Y"), "g_M": bar("g", "M"), "π": (r"\pi", "π"), "ceiling": (r"\text{ceiling}", "ceiling")}
    rows = ["g_M = 100 σ V / (100 − σ V)", "π = 100 ((100 + g_M) / (100 + g_Y) − 1)", "ceiling = 100 / V"]
    axes = (("σ", "g_M"), ("σ", "π"), ("V", "π"), ("V", "g_M"), ("V", "ceiling"))
    reach = {"σ": (0.5, 6.0), "V": (4.0, 16.0), "g_Y": (-3.0, 8.0)}
    graphs = {"diagram": "_draw_diagram", "inflation": "_draw_inflation"}
    main = "g_M"

    WHY = {
        "σ": ("The government has to pay a larger deficit with new money", "The government has to pay a smaller deficit with new money"),
        "V": ("People hold less currency for each unit of GDP, so the inflation tax has a smaller base", "People hold more currency for each unit of GDP, so the inflation tax has a larger base"),
        "g_Y": ("Real GDP grows faster, so people want more money for their payments", "Real GDP grows more slowly, so people want less additional money for their payments"),
    }  # fmt: skip

    def _solve(self) -> None:
        super()._solve()
        sigma, V = self._numbers.get("σ"), self._numbers.get("V")
        if sigma and V and sigma * V >= 100:
            raise ValueError(f"New money cannot pay for this deficit. With V = {V:g}, seigniorage stays below 100 / V = {100 / V:.3g} percent of GDP, however fast money grows. Choose a smaller sigma or a smaller V.")

    def _drawing(self) -> Drawing:
        """Both sliders together stay below the ceiling."""
        d = Drawing(self)
        old = self._before._numbers if self._before is not None else self._numbers
        sigma, V = max(self["σ"], old["σ"]), max(self["V"], old["V"])
        most = max(6.0, sigma)
        fast = max(V, min(16.0, 0.2 * int(5 * 96 / most)))
        large = max(sigma, min(most, 0.1 * int(10 * 96 / fast)))
        why = "With a larger number, new money cannot pay for the deficit: seigniorage stays below 100 / V percent of GDP."
        self.reach = type(self).reach | {"σ": (0.5, large), "V": (4.0, fast)}
        self.limits = type(self).limits | {"σ": (0.1, large, why), "V": (1, fast, why)}
        return d

    def _draw_diagram(self) -> Graph:
        """Seigniorage for every rate of money growth, equation (10) of Chapter 8, and the deficit."""
        d = self._drawing()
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
        return d.finish(words("Seigniorage in ", d.place()), d.story([], letters, "Double the deficit: move sigma to 6. Does inflation double too?", [], told), d.sliders(letters), [*d.equation("g_M"), *d.equation("π")])  # fmt: skip

    def _draw_inflation(self) -> Graph:
        """Inflation for every deficit that new money pays: it has no limit near the ceiling."""
        d = self._drawing()
        last = d.model.reach["σ"][1]
        high = level(200, calc("*", d.now("π"), 1.3))
        return d.curve("σ", "π", ends=(0.4, last), height=[0, high], title=words("The deficit and inflation in ", d.place()), still="Raise sigma step by step. Is each step of inflation as large as the one before?",
            reasons={"σ": (*self.WHY["σ"], "Each additional percent of GDP needs a larger rise of inflation than the one before, because high inflation makes the tax base small.", "Each percent of GDP less brings inflation down, and the first one helps most."),
                     "V": (*self.WHY["V"], "The same deficit needs faster money growth.", "The same deficit needs slower money growth."),
                     "g_Y": (*self.WHY["g_Y"], "A part of the new money then causes no inflation.", "A larger part of the new money then raises prices.")})  # fmt: skip


def seigniorage(sigma: float = 3, V: float = 12, g_Y: float = 3, name: str = "Islandia") -> Seigniorage:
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

    The graphs are "diagram" and "inflation". Seigniorage stays below 1/V of GDP, so a larger deficit has no answer.
    """
    return Seigniorage.make(name, σ=sigma, V=V, g_Y=g_Y)


# The Fisher equation -------------------------------------------------------------------------------


class Fisher(Book):
    """The nominal and the real interest rate, in percent."""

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
    graphs = {"real rate": "_draw_real", "after tax": "_draw_tax"}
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
        if "π_e" in d.now_numbers:
            gain = d.now("gain")
            told = if_positive(calc("-", calc("size", gain), 1e-6), words("People expected a real rate of ", d.now("R_e"), " percent. Inflation was ", points(gain), if_positive(gain, " higher than expected, so borrowers gain and lenders lose ", " lower than expected, so lenders gain and borrowers lose "), points(gain), "."), "Inflation is as expected, so nobody gains or loses.")
            made._picture.story["notes"] = [*made._picture.story["notes"], {"moved": ["i", "π", "π_e"], "text": told}]
            if self._before is None:
                made._picture.story["first"] = told
        return made

    def _draw_tax(self) -> Graph:
        """A tax on nominal interest: with inflation, it takes more than its rate from the real return."""
        m = self._with({"τ"})
        if m["τ"] == 0 and m._before is None:
            m = m.change(τ=0.25)
            m._before, m.place = None, self.place
        d = Drawing(m)
        made = d.curves("π", ["R", "R_net"], title=words("The tax on interest in ", d.place()))
        real = d.now("R")
        rate = calc("*", calc("-", 1, calc("/", d.now("R_net"), real)), 100)
        told = if_positive(calc("-", real, 1e-6), words("The real return is ", tenth(real), " percent before the tax and ", hundredth(d.now("R_net")), " percent after it. The tax takes ", tenth(rate), " percent of the real return."), "The real return is not positive, and the tax makes it still lower.")
        made._picture.story |= {"first": told, "still": "Raise inflation. The tax rate stays. What happens to the return after the tax?", "outcomes": []}
        made._picture.layout["yaxis"]["title"] = {"text": "Real interest rate (percent)", "standoff": 8}
        made._picture.equations = [*d.equation("R"), *d.equation("R_net")]
        return made


def fisher(i: float = 4, pi: float = 2, pi_e: float | None = None, tau: float | None = None, name: str = "Islandia") -> Fisher:
    """The Fisher equation of Chapter 8: the real interest rate is the nominal interest rate minus inflation, R = i − π.

    pm.fisher().plot()                                the real rate for every rate of inflation
    pm.fisher().change(pi=8).plot()                   inflation rises, and the nominal rate stays
    pm.fisher(pi_e=2).change(pi=8).plot()             a surprise: who gains, and who loses?
    pm.fisher(tau=0.25).plot("after tax")             a tax on nominal interest

    All rates are in percent: 4 is 4 percent. Only tau is a fraction.

    i: nominal interest rate
    pi: inflation
    pi_e: expected inflation, on which the borrower and the lender agreed. Without it, there is no surprise.
    tau: tax rate on interest, such as 0.25 for 25 percent. Without it, there is no tax.
    name: the name of the economy

    The graphs are "real rate" and "after tax".
    """
    return Fisher.make(name, i=i, π=pi, π_e=pi_e, τ=tau)


__all__ = ["Fisher", "Growth", "QuantityTheory", "fisher", "growth", "quantity_theory"]
