"""The short run: Okun's law of Chapter 9, the IS curve of Chapter 11, and the IS/MP diagram and the Phillips curve of Chapter 12.

Interest rates, inflation, unemployment, and short-run output are in percent.
"""

from __future__ import annotations

import math

from pymacro102._draw import Drawing
from pymacro102._equations import ALWAYS
from pymacro102._live import Graph, calc, if_positive, level, words
from pymacro102._look import BLUE, GAP, INK, SHIFT, axis
from pymacro102._say import tenth
from pymacro102._steps import Steps, change, differ, instead, moves, points
from pymacro102.models._make import Book, bar, dated
from pymacro102.models.cycledata import okun_graph, output_graph, phillips_graph
from pymacro102.models.diagram import AGAIN, Line, before_and_after, cross

GAP_NAME = (r"\tilde{Y}_t", "Ỹ<sub>t</sub>")
ZERO = {"zerolinewidth": 1.6}
SPENDING = {
    "a": ("Households, firms, or foreigners want to buy more at every interest rate", "Households, firms, or foreigners want to buy less at every interest rate"),
    "b": ("Investment reacts more strongly to the interest rate", "Investment reacts less strongly to the interest rate"),
    "r_bar": ("The marginal product of capital is higher, so firms invest more at every interest rate", "The marginal product of capital is lower, so firms invest less at every interest rate"),
    "x": ("Households spend a larger share of each additional unit of income", "Households spend a smaller share of each additional unit of income"),
}  # fmt: skip
LESS = "Borrowing is more expensive, so firms invest less and households buy fewer houses. Output falls relative to potential."
MORE = "Borrowing is cheaper, so firms invest more and households buy more houses. Output rises relative to potential."


def standing(gap: object, where: object = "Output") -> dict:
    """Output is 2 percent below potential."""
    return if_positive(
        calc("-", calc("size", gap), 5e-4),
        words(where, " is ", calc("size", gap), if_positive(gap, " percent above potential", " percent below potential")),
        words(where, " is at potential"),
    )  # fmt: skip


# The IS curve --------------------------------------------------------------------------------------


class ISCurve(Book):
    """Short-run output for every real interest rate."""

    keywords = ("R", "a", "b", "r_bar", "x")
    optional = {"x": 0.0}
    example = "Y_tilde = a − b (R − r_bar)"
    positive = ("b",)
    limits = {"x": (0, 0.95, "It is the share of additional income that households spend, so it is below one.")}
    shape = "line"
    meaning = {
        "R": "real interest rate (percent)",
        "a": "aggregate demand shock (percent)",
        "b": "sensitivity of output to the interest rate",
        "r_bar": "marginal product of capital (percent)",
        "x": "marginal propensity to consume",
        "Y_tilde": "short-run output (percent)",
        "multiplier": "multiplier",
    }
    shown = {"R": dated("R"), "a": bar("a"), "b": bar("b"), "r_bar": bar("r"), "x": bar("x"), "Y_tilde": GAP_NAME, "multiplier": (r"\text{multiplier}", "multiplier")}
    axes = (("R", "Y_tilde"), ("a", "Y_tilde"), ("r_bar", "Y_tilde"), ("x", "multiplier"))
    reach = {"R": (0.0, 10.0), "a": (-6.0, 6.0), "b": (0.5, 4.0), "r_bar": (1.0, 9.0), "x": (0.0, 0.8)}
    graphs = {"diagram": "_draw_diagram", "multiplier": "_draw_multiplier"}
    main = "Y_tilde"

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        if "x" in letters:
            return ["multiplier = 1 / (1 − x)", "Y_tilde = multiplier (a − b (R − r_bar))"]
        return ["Y_tilde = a − b (R − r_bar)"]

    def _draw_diagram(self) -> Graph:
        """The IS curve: Figures 11.2 to 11.6."""
        d = Drawing(self)
        made = d.curve("R", "Y_tilde", flip=True, ends=(0, 10), height=[level(-10, d.now("Y_tilde", at={"R": 10})), level(10, d.now("Y_tilde", at={"R": 0}))], title=words("The IS curve in ", d.place()),
            still="Which slider moves the economy along the IS curve, and which ones shift the whole curve?",
            reasons={
                "R": ("The real interest rate rises", "The real interest rate falls", LESS, MORE),
                "a": (*SPENDING["a"], "At the same interest rate, output is higher.", "At the same interest rate, output is lower."),
                "r_bar": (*SPENDING["r_bar"], ""), "b": (*SPENDING["b"], "The curve turns around the point where the interest rate is equal to the marginal product of capital."),
                "x": (*SPENDING["x"], "Each change of spending creates income, and a part of this income is spent again, so output changes by more.", "Each change of spending creates less new spending, so output changes by less."),
            })  # fmt: skip
        gap = d.now("Y_tilde")
        story = made._picture.story
        story["notes"] = [*story["notes"], {"moved": [i for i in self.keywords if i in d.now_numbers], "text": words(standing(gap), ".")}]
        return made

    def _draw_multiplier(self) -> Graph:
        """The multiplier: the spending of each round, added up."""
        m = self._with({"x"})
        if "x" not in m._numbers:
            self._need("multiplier", "x")
        if m["x"] == 0 and m._before is None:
            m = m.change(x=1 / 3)
            m._before, m.place = None, self.place
        d = Drawing(m)
        letters = [i for i in ("R", "a", "b", "r_bar", "x") if i in d.now_numbers]
        first, n = "a − b (R − r_bar)", 8
        still_calm = calc("-", 1e-6, calc("size", d.now(first)))
        rounds = list(range(1, n + 1))

        def sums(of) -> list:
            return [calc("*", of(first), calc("/", calc("-", 1, of(f"x^{k}")), of("1 − x"))) for k in rounds]

        now, old = sums(d.now), sums(d.start)
        d.frame(rounds, old, now)
        d.data.append({"type": "bar", "x": rounds, "y": now, "width": 0.62, "marker": {"color": BLUE, "opacity": 0.85}, "hovertemplate": "after round %{x}<br>short-run output: %{y:.3~g} percent<extra></extra>"})  # fmt: skip
        end = d.now("Y_tilde")
        d.old([0.4, n + 0.6], [d.start("Y_tilde")] * 2, [end] * 2, INK)
        d.line([0.4, n + 0.6], [end] * 2, INK, "all rounds together: %{y:.3~g} percent", width=1.6)
        size = calc("*", calc("most", calc("size", end), calc("size", d.start("Y_tilde"))), 1.25)
        top = level(4, size)
        d.layout["xaxis"] = axis("Round of spending", range=[0.4, n + 0.6], dtick=1, zeroline=False, showgrid=False)
        d.layout["yaxis"] = axis("Short-run output, Ỹ (percent)", range=[calc("*", top, -1), top], **ZERO)
        d.note(n + 0.6, end, "all rounds together", INK, xanchor="right", yanchor=if_positive(end, "bottom", "top"), yshift=if_positive(end, 3, -3))
        told = if_positive(still_calm, "The first change of spending is zero here, so there is nothing to multiply. Move R or a.", words("The first change of spending is ", d.now(first), " percent of potential output. Households spend ", tenth(calc("*", d.now("x"), 100)), " percent of each additional unit of income, so all rounds together give ", d.now("multiplier"), " times as much: ", end, " percent."))
        reasons = {"R": ("The real interest rate rises", "The real interest rate falls")} | SPENDING
        s = Steps(d, ())
        s.start("Start", words("The first change of spending is ", d.start(first), " percent, and the multiplier is ", d.start("multiplier"), ". All rounds together give ", d.start("Y_tilde"), " percent."))
        for i in letters:
            s.round([i])
            why = words(moves(d, i, words(reasons[i][0], ": ", change(d, i), ". "), words(reasons[i][1], ": ", change(d, i), ". ")))
            s.step("plain", "The first round", words(why, instead("The first change of spending", d.start(first), d.now(first), " percent"), "."), differ(d.now(first), d.start(first)), again=AGAIN)
            s.step("plain", "The multiplier", words(why, instead("The multiplier", d.start("multiplier"), d.now("multiplier")), "."), differ(d.now("multiplier"), d.start("multiplier")), again=AGAIN)
            s.step("end", "All rounds together", words(instead("Short-run output", d.start("Y_tilde"), end, " percent"), ". Each round is smaller than the one before, so the sum has an end."))  # fmt: skip
        s.finish()
        return d.finish(words("The multiplier in ", d.place()), d.story([], letters, "Raise x. Why does the same shock move output by more?", [], told), d.sliders(letters), [*d.equation("multiplier"), *d.equation("Y_tilde")])  # fmt: skip


def is_curve(R: float = 5, a: float = 0, b: float = 2, r_bar: float = 5, x: float | None = None, name: str = "Islandia") -> ISCurve:
    """The IS curve of Chapter 11: short-run output falls when the real interest rate rises, Ỹ = a − b (R − r_bar).

    pm.is_curve().plot()                             the IS curve
    pm.is_curve().change(R=6).plot()                 a higher interest rate: a movement along the curve
    pm.is_curve().change(a=2).plot()                 a demand shock: the curve shifts
    pm.is_curve(x=1/3).change(R=6).plot("multiplier")    the multiplier, round by round

    All rates and short-run output are in percent: 5 is 5 percent.

    R: real interest rate
    a: aggregate demand shock, in percent of potential output
    b: sensitivity of output to the interest rate, the fall of output for each point of R
    r_bar: marginal product of capital, the return on a new investment
    x: marginal propensity to consume, such as 1/3. Without it, there is no multiplier.
    name: the name of the economy

    The graphs are "diagram" and "multiplier".
    """
    return ISCurve.make(name, R=R, a=a, b=b, r_bar=r_bar, x=x)


# IS and MP -----------------------------------------------------------------------------------------


class ISMP(Book):
    """The central bank sets the real interest rate, and the IS curve gives short-run output."""

    keywords = ("i", "π", "a", "b", "r_bar", "f")
    arguments = {"π": "pi"}
    optional = {"f": 0.0}
    example = "R = i − π"
    positive = ("b",)
    limits = {
        "i": (0, None, "The nominal interest rate cannot fall below zero, because people would hold cash. This is the zero lower bound."),
        "f": (0, 20, "It is the premium for risk that banks add to the rate of the central bank, so it is zero or more."),
    }
    shape = "line"
    meaning = {
        "i": "nominal interest rate (percent)",
        "π": "inflation (percent)",
        "a": "aggregate demand shock (percent)",
        "b": "sensitivity of output to the interest rate",
        "r_bar": "marginal product of capital (percent)",
        "f": "risk premium, the financial friction (percent)",
        "R": "real interest rate (percent)",
        "R_ff": "real interest rate of the central bank (percent)",
        "Y_tilde": "short-run output (percent)",
        "R_0": "real interest rate that brings output to potential (percent)",
        "i_0": "nominal interest rate that brings output to potential (percent)",
    }
    shown = {
        "i": dated("i"), "π": (r"\pi_t", "π<sub>t</sub>"), "R": dated("R"), "a": bar("a"), "b": bar("b"), "r_bar": bar("r"), "f": bar("f"), "Y_tilde": GAP_NAME,
        "R_ff": ("R^{ff}_t", "R<sub>t</sub><sup>ff</sup>"),
    }  # fmt: skip
    axes = (("i", "Y_tilde"), ("π", "R"), ("a", "Y_tilde"), ("f", "Y_tilde"))
    reach = {"i": (0.0, 15.0), "π": (-3.0, 12.0), "a": (-8.0, 8.0), "b": (0.5, 4.0), "r_bar": (1.0, 9.0), "f": (0.0, 8.0)}
    graphs = {"diagram": "_draw_diagram"}
    main = "Y_tilde"

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        if "f" in letters:
            return ["R_ff = i − π", "R = R_ff + f", "Y_tilde = a − b (R − r_bar)", "R_0 = r_bar + a / b − f", "i_0 = R_0 + π"]
        return ["R = i − π", "Y_tilde = a − b (R − r_bar)", "R_0 = r_bar + a / b", "i_0 = R_0 + π"]

    def _draw_diagram(self) -> Graph:
        """The IS/MP diagram: Figures 12.3 to 12.5, and Figure 14.2 with a financial friction."""
        d = Drawing(self)
        friction = "f" in d.now_numbers
        spend = Line("IS", "r_bar + (a − Y_tilde) / b", BLUE, {i: SPENDING[i] for i in ("a", "b", "r_bar")}, (LESS, MORE), tag=0.97, word="IS curve")
        policy = Line(
            "MP", "i − π + f" if friction else "i − π", INK, {
                "i": ("The central bank raises the nominal interest rate. Inflation is sticky, so the real interest rate rises too", "The central bank cuts the nominal interest rate. Inflation is sticky, so the real interest rate falls too"),
                "π": ("Inflation is higher, and the nominal interest rate is the same, so the real interest rate is lower", "Inflation is lower, and the nominal interest rate is the same, so the real interest rate is higher"),
                "f": ("Lenders are afraid of losses and add a larger premium, so firms pay more than the rate of the central bank", "Lenders are less afraid and add a smaller premium, so firms pay less"),
            },
            ("The central bank keeps the interest rate where it is, so the whole change of demand becomes a change of output: output rises.", "The central bank keeps the interest rate where it is, so the whole change of demand becomes a change of output: output falls."),
            way="up", falls=False, tag=0.97, word="MP curve", by="x",
        )  # fmt: skip
        wide = level(8, calc("*", calc("most", calc("size", d.now("Y_tilde")), calc("size", d.start("Y_tilde"))), 1.25))
        top = level(10, calc("*", calc("most", d.now("R"), d.now("r_bar + a / b")), 1.2))
        least = calc("least", d.now("R"), d.now("r_bar + a / b"))
        low = if_positive(calc("-", 0.3, least), calc("*", level(2, calc("*", calc("size", least), 1.3)), -1), 0)
        cross(d, "Y_tilde", "R", [spend, policy], ((calc("*", wide, -1), wide), (low, top)), ("short-run output", "the real interest rate"), (" percent", " percent"), titles=("Short-run output, Ỹ (percent)", "Real interest rate, R (percent)"))  # fmt: skip
        letters = [i for i in self.keywords if i in d.now_numbers]
        gap, need, rate = d.now("Y_tilde"), d.now("R_0"), d.now("i_0")
        asks = words(" To bring output back to potential, the central bank needs a real interest rate of ", need, " percent. With inflation at ", d.now("π"), " percent, this is a nominal rate of ", rate, " percent", if_positive(calc("-", -5e-4, rate), ". The nominal rate cannot fall below zero, so monetary policy alone cannot do it.", "."))  # fmt: skip
        told = words(before_and_after(("short-run output", d.start("Y_tilde"), gap, " percent")), "The real interest rate is ", d.now("i"), " − ", if_positive(calc("+", d.now("π"), 1e-9), d.now("π"), words("(", d.now("π"), ")")), *((" + ", d.now("f")) if friction else ()), " = ", d.now("R"), " percent, and ", _lower(standing(gap)), ".", if_positive(calc("-", calc("size", gap), 5e-4), asks, ""))  # fmt: skip
        return d.finish(
            words("The IS/MP diagram of ", d.place()), d.story([], letters, "Demand falls: move a to −2. Which interest rate brings output back to potential?", [], told), d.sliders(letters),
            [*(d.equation("R_ff") if friction else []), *d.equation("R"), *d.equation("Y_tilde"), *d.equation("R_0")],
        )  # fmt: skip


def _lower(text: dict) -> dict:
    """The same sentence inside another one: "output is at potential"."""

    def low(x: object) -> object:
        if isinstance(x, str) and x == "Output":
            return "output"
        if isinstance(x, dict):
            return {k: low(v) for k, v in x.items()}
        return [low(v) for v in x] if isinstance(x, list) else x

    return low(text)


def is_mp(i: float = 7, pi: float = 2, a: float = 0, b: float = 2, r_bar: float = 5, f: float | None = None, name: str = "Islandia") -> ISMP:
    """The IS/MP diagram of Chapter 12: the central bank sets the real interest rate, and the IS curve gives short-run output.

    pm.is_mp().plot()                                the IS curve, the MP curve, and the equilibrium
    pm.is_mp().change(i=8).plot(steps=True)          the central bank raises its rate, step by step
    pm.is_mp().change(a=-2).plot()                   a fall in demand
    pm.is_mp(a=-2).change(i=6).plot()                the answer of the central bank
    pm.is_mp(i=2, pi=2, a=-2, b=1, r_bar=2).change(f=4).plot()    a financial crisis at the zero lower bound (Chapter 14)

    All rates and short-run output are in percent: 7 is 7 percent.

    i: nominal interest rate, which the central bank sets. It cannot be below zero.
    pi: inflation, which is sticky in the short run
    a: aggregate demand shock, in percent of potential output
    b: sensitivity of output to the interest rate
    r_bar: marginal product of capital
    f: risk premium of a financial crisis, the financial friction. Without it, firms borrow at the rate of the central bank.
    name: the name of the economy

    The graph is "diagram".
    """
    return ISMP.make(name, i=i, π=pi, a=a, b=b, r_bar=r_bar, f=f)


# The Phillips curve --------------------------------------------------------------------------------


class PhillipsCurve(Book):
    """Short-run output changes inflation."""

    keywords = ("Y_tilde", "ν", "o", "years of Y_tilde", "past π")
    arguments = {"ν": "nu", "past π": "pi_start", "years of Y_tilde": "years"}
    also = {"nu": "ν", "past pi": "past π"}
    example = "π = past π + ν Y_tilde + o"
    positive = ("ν",)
    waits = {"years of Y_tilde": "Y_tilde"}
    whole = ("years of Y_tilde",)
    limits = {"years of Y_tilde": (1, 20, "It is a number of years from 1 to 20.")}
    shape = "line"
    meaning = {
        "Y_tilde": "short-run output (percent)",
        "ν": "sensitivity of inflation to short-run output",
        "o": "inflation shock in year 1 (points)",
        "years of Y_tilde": "years with this short-run output",
        "past π": "inflation of last year (percent)",
        "π": "inflation (percent)",
        "change of π": "change of inflation (points)",
        "sacrifice": "sacrifice ratio, output lost for each point of inflation (percent)",
    }
    shown = {
        "Y_tilde": GAP_NAME, "ν": bar("ν"), "o": bar("o"), "past π": (r"\pi_{t-1}", "π<sub>t−1</sub>"), "π": (r"\pi_t", "π<sub>t</sub>"), "change of π": (r"\Delta\pi_t", "Δπ<sub>t</sub>"),
        "sacrifice": (r"\text{sacrifice ratio}", "sacrifice ratio"), "years of Y_tilde": (r"T", "T"),
    }  # fmt: skip
    rows = ["π = past π + ν Y_tilde + o", "change of π = ν Y_tilde + o", "sacrifice = 1 / ν"]
    axes = (("Y_tilde", "π"), ("Y_tilde", "change of π"), ("ν", "sacrifice"))
    reach = {"Y_tilde": (-6.0, 6.0), "ν": (0.1, 1.5), "o": (-4.0, 4.0), "years of Y_tilde": (1.0, 10.0), "past π": (0.0, 12.0)}
    graphs = {"diagram": "_draw_diagram", "path": "_draw_path", "united states": "_draw_us"}
    worlds = ("united states",)
    path_graph = "path"
    main = "π"
    years = 10
    when = 1

    def _plan(self) -> dict:
        """Year 0 is the year before: output is at potential, and there is no shock."""
        last = "years of Y_tilde" if "years of Y_tilde" in self._numbers else ALWAYS
        plan = {"Y_tilde": {"first": 1, "last": last, "rest": 0.0}, "o": {"first": 1, "last": 1, "rest": 0.0}}
        return {i: p for i, p in plan.items() if i in self._numbers}

    def _draw_diagram(self) -> Graph:
        """The Phillips curve: Figures 12.7 and 12.8."""
        d = Drawing(self)
        top = level(8, calc("*", calc("most", d.now("π", at={"Y_tilde": 6.5}), 0), 1.0))
        low = calc("least", 0, d.now("π", at={"Y_tilde": -6.5}))
        made = d.curve("Y_tilde", "π", ends=(-6.5, 6.5), height=[low, top], title=words("The Phillips curve in ", d.place()), still="Move Y_tilde to 2, a boom. Then move o, an oil shock. Which one is a movement along the curve?",
            reasons={
                "Y_tilde": ("The economy produces more relative to potential", "The economy produces less relative to potential", "Firms have more buyers than before the change, so they raise prices faster than they would have done.", "Firms have fewer buyers than before the change, so they raise prices more slowly than they would have done."),
                "o": ("A shock raises the costs of firms, for example expensive oil", "A shock lowers the costs of firms, for example cheap oil", "At the same output, inflation is higher.", "At the same output, inflation is lower."),
                "past π": ("Firms expect more inflation, because inflation was higher last year", "Firms expect less inflation, because inflation was lower last year", "Expected inflation moves the whole curve by the same number of points."),
                "ν": ("Prices react more strongly to short-run output", "Prices react less strongly to short-run output", "The curve turns around the point where output is at potential."),
            })  # fmt: skip
        d.layout["xaxis"] |= ZERO
        more = d.now("change of π")
        note = words("Inflation is ", if_positive(calc("-", calc("size", more), 5e-4), words(points(more), if_positive(more, " higher than last year.", " lower than last year.")), "the same as last year."))
        story = made._picture.story
        story["notes"] = [*story["notes"], {"moved": ["Y_tilde", "ν", "o", "past π"], "text": note}]
        return made

    def _draw_path(self) -> Graph:
        """Short-run output and inflation over the years: a disinflation, Figure 12.12."""
        d = Drawing(self, plan=self._plan())
        n = self.years
        letters = ["Y_tilde", *(["years of Y_tilde"] if "years of Y_tilde" in d.now_numbers else []), "ν", "o", "past π"]
        letters = d.shift = [i for i in letters if i in d.now_numbers]
        years = list(range(n + 1))
        prices, was = d.years(n, "π"), d.years(n, "π", start=True)
        gaps, was_gaps = d.years(n, "Y_tilde"), d.years(n, "Y_tilde", start=True)
        d.timed = True
        dots = {"mode": "lines+markers", "marker": {"size": 7}}
        d.old(years, was, prices, INK, "year %{x}<br>inflation: %{y:.3~g} percent")
        d.line(years, prices, INK, "year %{x}<br>inflation: %{y:.3~g} percent", **dots)
        d.frame(years, was_gaps, gaps, panel="2")
        d.data.append({"type": "bar", "x": years, "y": gaps, "xaxis": "x2", "yaxis": "y2", "width": 0.62, "marker": {"color": GAP}, "hovertemplate": "year %{x}<br>short-run output: %{y:.3~g} percent<extra></extra>"})  # fmt: skip
        high = calc("most", calc("max", prices), calc("max", was))
        least = calc("least", calc("min", prices), calc("min", was))
        side = level(4, calc("*", calc("most", calc("max", calc("size", gaps)), calc("max", calc("size", was_gaps))), 1.2))
        d.layout["xaxis"] = axis("Year", range=[-0.3, n + 0.3], dtick=1, zeroline=False)
        d.layout["yaxis"] = axis("Inflation, π (percent)", range=[if_positive(calc("*", least, -1), calc("*", least, 1.2), 0), level(5, calc("*", high, 1.2))], **ZERO)
        d.layout["xaxis2"] = axis("Year", range=[-0.6, n + 0.6], dtick=1, zeroline=False, showgrid=False, anchor="y2")
        d.layout["yaxis2"] = axis("Short-run output, Ỹ (percent)", range=[calc("*", side, -1), side], anchor="x2", **ZERO)
        d.two_panels()
        d.layout["margin"] |= {"r": 20}
        total, end = calc("sum", gaps), calc("last", prices)
        lost = if_positive(calc("-", calc("size", total), 5e-3), words(" All years together, the economy ", if_positive(total, "gains ", "loses "), tenth(calc("size", total)), " percent of the potential output of one year."), "")
        flat = calc("-", 1e-9, calc("most", calc("size", calc("-", end, d.now("past π"))), calc("size", calc("-", d.now("π", year=1), d.now("past π")))))
        first = if_positive(flat, words("Inflation stays at ", d.now("past π"), " percent in every year, because output is at potential."), words("Inflation goes from ", d.now("past π"), " to ", tenth(d.now("π", year=1)), " percent in year 1 and to ", tenth(end), f" percent in year {n}.", lost))
        reasons = {
            "Y_tilde": ("Output is higher relative to potential", "Output is lower relative to potential"), "years of Y_tilde": ("This lasts longer", "This lasts for fewer years"), "ν": ("Prices react more strongly to short-run output", "Prices react less strongly to short-run output"),
            "o": ("A shock raises the costs of firms in year 1", "A shock lowers the costs of firms in year 1"), "past π": ("Inflation is higher in year 0", "Inflation is lower in year 0"),
        }  # fmt: skip
        back = "When output is back at potential, inflation stays where it is. "
        if "years of Y_tilde" in d.now_numbers:  # the change can last as long as the picture
            back = if_positive(calc("least", calc("-", d.now("years of Y_tilde"), n - 0.5), calc("-", calc("size", d.now("Y_tilde")), 1e-9)), f"Output is still away from potential in year {n}, so inflation is still changing. ", back)
        s = Steps(d, ())
        s.start("Start", words("Inflation is ", d.start("past π"), " percent in year 0 and ", tenth(calc("last", was)), f" percent in year {n}."))
        for i in letters:
            s.round([i])
            why = words(moves(d, i, words(reasons[i][0], ": ", change(d, i), ". "), words(reasons[i][1], ": ", change(d, i), ". ")))
            for t in (1, 2):
                with s.drawn():
                    s.arrow([t, t], [d.start("π", year=t), d.now("π", year=t)], "shift")
                told = words(instead(f"In year {t}, inflation", tenth(d.start("π", year=t)), tenth(d.now("π", year=t)), " percent"), ".") if t == 1 else words("People expect the inflation of last year, so year 2 begins where year 1 ended. ", instead("In year 2, inflation", tenth(d.start("π", year=2)), tenth(d.now("π", year=2)), " percent"), ".")
                s.step("plain", f"Year {t}", words(why, told) if t == 1 else told, again=AGAIN if t == 1 else None)
            with s.drawn():
                s.arrow([n, n], [calc("last", was), end], "shift")
            s.step("end", f"Year {n}", words(back, instead(f"In year {n}, inflation", tenth(calc("last", was)), tenth(end), " percent"), "."))  # fmt: skip
        s.finish()
        rows = [*d.equation("π"), *d.equation("sacrifice")]
        return d.finish(words("Inflation and short-run output in ", d.place()), d.story([], letters, "Inflation is 10 percent: move pi_start to 10. Which Y_tilde brings it to 5 percent in five years?", [], first), d.sliders(letters), rows)  # fmt: skip

    def _draw_us(self) -> Graph:
        """The Phillips curve and the data of the United States, one point for each year."""
        return phillips_graph()


def phillips_curve(Y_tilde: float = 0, nu: float = 0.5, o: float = 0, years: int = 5, pi_start: float = 2, name: str = "Islandia") -> PhillipsCurve:
    """The Phillips curve of Chapters 9 and 12: a boom raises inflation and a slump lowers it, π = past π + ν Ỹ + o.

    pm.phillips_curve().plot()                                       the Phillips curve of this year
    pm.phillips_curve().change(Y_tilde=2).plot()                     a boom: a movement along the curve
    pm.phillips_curve().change(o=2).plot()                           an oil shock: the curve shifts
    pm.phillips_curve(pi_start=10).change(Y_tilde=-2).plot("path")   a disinflation over five years
    pm.phillips_curve().plot("united states")                        real data: one point for each year since 1961

    Inflation and short-run output are in percent: 2 is 2 percent.

    Y_tilde: short-run output, from year 1 on
    nu: sensitivity of inflation to short-run output
    o: inflation shock in year 1, in points
    years: how many years the short-run output lasts. After that, output is at potential.
    pi_start: inflation in year 0. It is the inflation that people expect for year 1.
    name: the name of the economy

    The graphs are "diagram", "path", and "united states".
    """
    return PhillipsCurve.make(name, **{"Y_tilde": Y_tilde, "ν": nu, "o": o, "years of Y_tilde": years, "past π": pi_start})


# Okun's law ----------------------------------------------------------------------------------------


class OkunLaw(Book):
    """Short-run output and unemployment."""

    keywords = ("Y_tilde", "u_bar", "slope", "g", "g_bar")
    example = "u = u_bar − slope × Y_tilde"
    limits = {"slope": (0, 2, "It is the rise of unemployment when output is one percent below potential. In the book it is 0.5."), "u_bar": (0, 50, "It is a rate in percent.")}
    shape = "line"
    meaning = {
        "Y_tilde": "short-run output (percent)",
        "u_bar": "natural rate of unemployment (percent)",
        "slope": "rise of unemployment for each percent of lost output",
        "g": "growth rate of output (percent)",
        "g_bar": "growth rate of potential output (percent)",
        "u": "unemployment rate (percent)",
        "change of u": "change of the unemployment rate (points)",
    }
    shown = {"Y_tilde": GAP_NAME, "u_bar": bar("u"), "g_bar": bar("g"), "u": dated("u"), "g": ("g_{Y,t}", "g<sub>Y,t</sub>"), "change of u": (r"\Delta u_t", "Δu<sub>t</sub>"), "slope": (r"\text{slope}", "slope")}
    rows = ["u = u_bar − slope × Y_tilde", "change of u = −slope × (g − g_bar)"]
    axes = (("Y_tilde", "u"), ("g", "change of u"))
    reach = {"Y_tilde": (-8.0, 6.0), "u_bar": (2.0, 10.0), "slope": (0.0, 1.0), "g": (-6.0, 8.0), "g_bar": (0.0, 5.0)}
    graphs = {"diagram": "_draw_diagram", "growth": "_draw_growth", "cycle": "_draw_cycle", "united states": "_draw_us", "actual and potential": "_draw_output"}
    worlds = ("united states", "actual and potential")
    main = "u"

    def _draw_diagram(self) -> Graph:
        """Okun's law in levels, equation (8) of Chapter 9."""
        d = Drawing(self)
        return d.curve("Y_tilde", "u", ends=(-8, 6), height=[level_low(d.now("u", at={"Y_tilde": 6})), level(10, d.now("u", at={"Y_tilde": -8}))], title=words("Okun's law in ", d.place()), still="Move Y_tilde to −2, a recession. By how many points does unemployment rise?",
            reasons={
                "Y_tilde": ("The economy produces more relative to potential", "The economy produces less relative to potential", "Firms need more workers, so fewer people are without a job.", "Firms need fewer workers, so more people are without a job."),
                "u_bar": ("The natural rate of unemployment is higher", "The natural rate of unemployment is lower", "Unemployment is higher at every output, also in a boom.", "Unemployment is lower at every output."),
                "slope": ("Unemployment reacts more strongly to output", "Unemployment reacts less strongly to output", "The line turns around the point where output is at potential."),
            })  # fmt: skip

    def _draw_growth(self) -> Graph:
        """Okun's law in growth rates, equation (9) of Chapter 9."""
        d = Drawing(self)
        return d.curve("g", "change of u", ends=(-6, 8), height=[level_low(calc("-", d.now("change of u", at={"g": 8}), 0.4)), level(4.5, d.now("change of u", at={"g": -6}))], title=words("Growth and unemployment in ", d.place()), still="At which growth rate does unemployment stay the same?",
            reasons={
                "g": ("Output grows faster", "Output grows more slowly", "Firms hire more people, so unemployment rises by less, or it falls by more.", "Firms hire fewer people, so unemployment rises by more, or it falls by less."),
                "g_bar": ("Potential output grows faster", "Potential output grows more slowly", "The economy now needs more growth to keep unemployment where it is.", "The economy now needs less growth to keep unemployment where it is."),
                "slope": ("Unemployment reacts more strongly to output", "Unemployment reacts less strongly to output", "The line turns around the point where output grows as fast as potential output."),
            })  # fmt: skip

    def _draw_cycle(self) -> Graph:
        """Actual and potential output, and unemployment, over eight years: Figure 9.1, with the size of the recession."""
        d = Drawing(self)
        n = 8
        years = list(range(n + 1))
        parts = [round(math.sin(math.pi * t / 4), 4) + 0.0 for t in years]

        def of(f) -> tuple[list, list, list]:
            potential = [f(f"100 (1 + g_bar / 100)^{t}") for t in years]
            gaps = [calc("*", f("Y_tilde"), p) for p in parts]
            return potential, [calc("*", y, calc("+", 1, calc("/", x, 100))) for y, x in zip(potential, gaps, strict=True)], [calc("-", f("u_bar"), calc("*", f("slope"), x)) for x in gaps]

        (potential, actual, jobs), (_, was, was_jobs) = of(d.now), of(d.start)
        d.timed = True
        dots = {"mode": "lines+markers", "marker": {"size": 7}}
        d.line(years, potential, INK, "year %{x}<br>potential output: %{y:.4~g}", width=1.8, dash="dot")
        d.old(years, was, actual, BLUE, "year %{x}<br>output: %{y:.4~g}")
        d.line(years, actual, BLUE, "year %{x}<br>output: %{y:.4~g}", **dots)
        d.line([-0.3, n + 0.3], [d.now("u_bar")] * 2, INK, "natural rate: %{y:.3~g} percent", "2", width=1.4, dash="dot")
        d.old(years, was_jobs, jobs, SHIFT, "year %{x}<br>unemployment: %{y:.3~g} percent", "2")
        d.line(years, jobs, SHIFT, "year %{x}<br>unemployment: %{y:.3~g} percent", "2", **dots)
        d.legend = [{"mark": "dots", "text": "potential output, and the natural rate", "color": INK, "show": True}, {"mark": "line", "text": "output", "color": BLUE, "show": True}, {"mark": "line", "text": "unemployment", "color": SHIFT, "show": True}]
        least, most = calc("least", calc("min", actual), calc("min", potential)), calc("most", calc("max", actual), calc("max", potential))
        d.layout["xaxis"] = axis("Year", range=[-0.3, n + 0.3], dtick=2, zeroline=False, anchor="y")
        d.layout["yaxis"] = axis("Output (potential output in year 0 = 100)", range=[calc("least", 90, calc("-", least, 2)), calc("most", 125, calc("+", most, 2))], anchor="x")
        d.layout["xaxis2"] = axis("Year", range=[-0.3, n + 0.3], dtick=2, zeroline=False, anchor="y2")
        d.layout["yaxis2"] = axis("Unemployment, u (percent)", range=[level_low(calc("-", calc("min", jobs), 0.2)), level(10, calc("*", calc("max", jobs), 1.15))], anchor="x2")
        d.two_panels()
        d.layout["margin"] |= {"r": 20}
        letters = [i for i in ("Y_tilde", "u_bar", "slope", "g_bar") if i in d.now_numbers]
        size_ = tenth(calc("size", d.now("Y_tilde")))
        falls = calc("-", -1e-9, d.now("Y_tilde"))
        first = if_positive(calc("-", calc("size", d.now("Y_tilde")), 1e-9), words("In year 2, output is ", size_, if_positive(falls, " percent below potential, and in year 6, it is ", " percent above potential, and in year 6, it is "), size_, if_positive(falls, " percent above. ", " percent below. "), "Unemployment is ", tenth(jobs[2]), " percent in year 2 and ", tenth(jobs[6]), " percent in year 6. Its natural rate is ", d.now("u_bar"), " percent."),
                            words("Output grows with potential output, and unemployment is at its natural rate of ", d.now("u_bar"), " percent."))  # fmt: skip
        return d.finish(words("A business cycle in ", d.place()), d.story([], letters, "Move Y_tilde to −3: a recession in year 2 and a boom in year 6. When is unemployment highest?", [], first), d.sliders(letters), d.equation("u"))  # fmt: skip

    def _draw_us(self) -> Graph:
        """Okun's law and the data of the United States, one point for each year."""
        return okun_graph()

    def _draw_output(self) -> Graph:
        """Actual and potential GDP of the United States since 1929."""
        return output_graph()


def level_low(need: object) -> dict:
    """The lower end of an axis: zero, or less when a number needs it."""
    return if_positive(need, 0, calc("*", level(1, calc("*", calc("size", need), 1.1)), -1))


def okun_law(Y_tilde: float = 0, u_bar: float = 5, slope: float = 0.5, g: float = 2, g_bar: float = 2, name: str = "Islandia") -> OkunLaw:
    """The law of Okun, Chapter 9: when output is one percent below potential, unemployment is half a point above its natural rate.

    pm.okun_law().plot()                              unemployment for every short-run output
    pm.okun_law().change(Y_tilde=-2).plot()           a recession
    pm.okun_law().change(g=-1).plot("growth")         a year in which output falls
    pm.okun_law().change(Y_tilde=-3).plot("cycle")    output and unemployment over a business cycle
    pm.okun_law().plot("united states")               real data: one point for each year since 1960
    pm.okun_law().plot("actual and potential")        real data: GDP since 1929

    All rates and short-run output are in percent: 5 is 5 percent.

    Y_tilde: short-run output
    u_bar: natural rate of unemployment
    slope: rise of unemployment for each percent of lost output. In the book it is one half.
    g: growth rate of output
    g_bar: growth rate of potential output
    name: the name of the economy

    The graphs are "diagram", "growth", "cycle", "united states", and "actual and potential".
    """
    return OkunLaw.make(name, Y_tilde=Y_tilde, u_bar=u_bar, slope=slope, g=g, g_bar=g_bar)


__all__ = ["ISMP", "ISCurve", "OkunLaw", "PhillipsCurve", "is_curve", "is_mp", "okun_law", "phillips_curve", "standing"]
