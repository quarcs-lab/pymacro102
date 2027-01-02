"""The short run: Okun's law of Chapter 9, the IS curve of Chapter 11, and the IS/MP diagram and the Phillips curve of Chapter 12.

Interest rates, inflation, unemployment, and short-run output are in percent.
"""

from __future__ import annotations

import functools
import math
import re

from pymacro102._draw import Drawing
from pymacro102._equations import ALWAYS
from pymacro102._facts import Real, Usual, refuse, same_story, yours
from pymacro102._live import NAME, START_NAME, Graph, calc, if_positive, level, when, words
from pymacro102._look import BLUE, GAP, INK, SHIFT, axis
from pymacro102._say import first_of, is_at, minus, tenth
from pymacro102._steps import Steps, both, change, differ, instead, moves, points
from pymacro102._words import show, the
from pymacro102.models._make import Book, bar, dated
from pymacro102.models.cycledata import okun_graph, output_graph, phillips_graph
from pymacro102.models.diagram import AGAIN, Line, before_and_after, cross
from pymacro102.models.shortrundata import is_curve_beside_data, is_mp_beside_data, year_numbers
from pymacro102.models.truedata import not_used, with_note
from pymacro102.models.yearsdata import okun_numbers, okun_years, phillips_numbers, phillips_years

GAP_NAME = (r"\tilde{Y}_t", "Ỹ<sub>t</sub>")
ZERO = {"zerolinewidth": 1.6}
SPENDING = {
    "a": ("Households, firms, the government, or foreigners want to buy more at every interest rate", "Households, firms, the government, or foreigners want to buy less at every interest rate"),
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


FAR = 30  # percent: about the size of the Great Depression in the United States
TOO_FAR = f"Numbers of more than {FAR} percent are no forecast. The straight lines of the model are made for small distances from potential, and long before this, economic policy would change."


def far_away(gap: object) -> dict:
    """A warning, when short-run output of the model is far from potential."""
    return if_positive(calc("-", calc("size", gap), FAR), " " + TOO_FAR, "")


def gap_in_the_data(model, year: int) -> str:
    """Short-run output of a real country in one year, as a sentence. Nothing without true data for this year."""
    from pymacro102.models.shortrundata import record

    if model.true is None:
        return ""
    gap = record(model.true.real).t.gap.get(year)
    if gap is None or gap != gap:
        return ""
    said = "at potential" if abs(gap) < 0.05 else f"{show(abs(round(float(gap), 1)))} percent {'above' if gap > 0 else 'below'} potential"
    return f" In the data, output of {the(model.true.country)} was {said} in {year}."


def ends_of(d: Drawing, x: str, low: float, high: float) -> tuple[object, object]:
    """The ends of the axis of x: from low to high, or further when the economy stands outside, now or before."""
    most, least = calc("most", d.now(x), d.start(x)), calc("least", d.now(x), d.start(x))
    left = if_positive(calc("-", low, least), minus(level(max(1, abs(low)), minus(least))), low)
    return left, level(high, most)


def at_ends(d: Drawing, y: str, x: str, ends: tuple) -> list[object]:
    """The line of y at both ends of the axis of x, now and before, so that the picture has room for both economies."""
    return [f(y, at={x: i}) for f in (d.now, d.start) for i in ends]


def highest(numbers: list[object]) -> object:
    return functools.reduce(lambda a, b: calc("most", a, b), numbers)


def lowest(numbers: list[object]) -> object:
    return functools.reduce(lambda a, b: calc("least", a, b), numbers)


def room(numbers: list[object], low: float, high: float) -> list[object]:
    """The ends of an axis: from low to high, or further when one of the numbers needs it."""
    return [minus(level(-low, minus(lowest(numbers)))), level(high, highest(numbers))]


class Lasting(Book):
    """A model in which something lasts for some years. A student types the short name, years = 9, also in the equations."""

    lasts = ""  # the letter of the model for this number of years

    def _own_years(self, text: object) -> object:
        return re.sub(r"(?m)(^|[,;])(\s*)years(\s*=)", rf"\1\2{self.lasts}\3", text) if isinstance(text, str) else text

    def _read(self, text: str) -> None:
        super()._read(self._own_years(text))

    def change(self, *lines: str, name: str | None = None, **new):
        return super().change(*(self._own_years(row) for row in lines), name=name, **new)

    change.__doc__ = Book.change.__doc__


FIRMS_PAY = {
    "R": "real interest rate that firms pay (percent)",
    "i": "nominal interest rate of the central bank (percent)",
    "R_0": "real interest rate of the central bank that brings output to potential (percent)",
    "i_0": "nominal interest rate of the central bank that brings output to potential (percent)",
}


def two_rates(model) -> None:
    """With a risk premium, there are two real interest rates: R is the one that firms pay, and the central bank has R_ff."""
    if "f" in model._numbers:
        typed = {x.name for x in model._lines if x.meaning}
        model.meaning |= {i: said for i, said in FIRMS_PAY.items() if i in model.meaning and i not in typed}
        model.shown = model.shown | {"R_0": (r"R^{ff,*}", "R<sup>ff,*</sup>"), "i_0": (r"i^{ff,*}", "i<sup>ff,*</sup>")}


# The IS curve --------------------------------------------------------------------------------------


class ISCurve(Book):
    """Short-run output for every real interest rate."""

    keywords = ("R", "a", "b", "r_bar", "x")
    optional = {"x": 0.0}
    example = "Y_tilde = a − b (R − r_bar)"
    positive = ("b",)
    limits = {"x": (0, 0.95, "It has to be from 0 to 0.95. Near one, the rounds of spending hardly become smaller, and at one, their sum has no end.")}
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
    flipped = (("R", "Y_tilde"),)
    reach = {"R": (0.0, 10.0), "a": (-6.0, 6.0), "b": (0.5, 4.0), "r_bar": (1.0, 9.0), "x": (0.0, 0.8)}
    graphs = {"diagram": "_draw_diagram", "multiplier": "_draw_multiplier", "data": "_draw_data"}
    worlds = ("data",)
    main = "Y_tilde"

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        if "x" in letters:
            return ["multiplier = 1 / (1 − x)", "Y_tilde = multiplier (a − b (R − r_bar))"]
        return ["Y_tilde = a − b (R − r_bar)"]

    def _draw_diagram(self) -> Graph:
        """The IS curve: Figures 11.2 to 11.6."""
        d = Drawing(self)
        ends = ends_of(d, "R", 0, 10)
        made = d.curve("R", "Y_tilde", flip=True, ends=ends, height=room(at_ends(d, "Y_tilde", "R", ends), -10, 10), title=words("The IS curve in ", d.place()),
            still="Which slider moves the economy along the IS curve, and which ones shift or turn the whole curve?",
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

    def _draw_data(self, country: str = "United States") -> Graph:
        """Short-run output and the real interest rate of each year. These points are not the IS curve, and the graph says why."""
        return is_curve_beside_data(self, country)

    def _draw_multiplier(self) -> Graph:
        """The multiplier: the spending of each round, added up."""
        m, given = self._with({"x"}), "x" in self._numbers
        if "x" not in m._numbers:
            self._need("multiplier", "x")
        if not given:  # an economy without x gets one third, now and before the change
            before, m = m._before, m.change(x=1 / 3)
            m._before, m.place = before and before.change(x=1 / 3), self.place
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
        lent = "" if given else words("This economy has no x, so the graph adds a marginal propensity to consume of ", d.now("x"), ". ")
        told = words(lent, if_positive(still_calm, "The first change of spending is zero here, so there is nothing to multiply.", words("The first change of spending is ", d.now(first), " percent of potential output. Households spend ", tenth(calc("*", d.now("x"), 100)), " percent of each additional unit of income, so all rounds together give ", d.now("multiplier"), " times as much: ", end, " percent.")))
        reasons = {"R": ("The real interest rate rises", "The real interest rate falls")} | SPENDING
        s = Steps(d, ())
        s.start("Start", words("The first change of spending is ", d.start(first), " percent, and the multiplier is ", d.start("multiplier"), ". All rounds together give ", d.start("Y_tilde"), " percent."))
        for i in letters:
            s.round([i])
            why = words(moves(d, i, words(reasons[i][0], ": ", change(d, i), ". "), words(reasons[i][1], ": ", change(d, i), ". ")))
            s.step("plain", "The first round", words(why, instead("The first change of spending", d.start(first), d.now(first), " percent"), "."), differ(d.now(first), d.start(first)), again=AGAIN)
            s.step("plain", "The multiplier", words(why, instead("The multiplier", d.start("multiplier"), d.now("multiplier")), "."), differ(d.now("multiplier"), d.start("multiplier")), again=AGAIN)
            s.step("end", "All rounds together", words(instead("Short-run output", d.start("Y_tilde"), end, " percent"), if_positive(calc("least", calc("-", d.now("x"), 1e-9), calc("-", calc("size", d.now(first)), 1e-6)), ". Each round is smaller than the one before, so the sum comes closer and closer to this number.", if_positive(still_calm, ". The first round is zero, so all other rounds are zero too.", ". Without spending out of additional income, the first round is the only one."))))  # fmt: skip
        s.finish()
        return d.finish(words("The multiplier in ", d.place()), d.story([], letters, if_positive(still_calm, "Move R or a, and watch the rounds of spending.", "Raise x. Why does the same shock move output by more?"), [], told), d.sliders(letters), [*d.equation("multiplier"), *d.equation("Y_tilde")])  # fmt: skip


def is_curve(R: float = 5, a: float = 0, b: float = 2, r_bar: float = 5, x: float | None = None, name: str = "Islandia") -> ISCurve:
    """The IS curve of Chapter 11: short-run output falls when the real interest rate rises, Ỹ = a − b (R − r_bar).

    pm.is_curve().plot()                             the IS curve
    pm.is_curve().change(R=6).plot()                 a higher interest rate: a movement along the curve
    pm.is_curve().change(a=2).plot()                 a demand shock: the curve shifts
    pm.is_curve(x=1/3).change(R=6).plot("multiplier")    the multiplier, round by round

    With true data:

    pm.is_curve().plot("data", country="Japan")      short-run output and the real interest rate, one point for each year
    pm.is_curve(r_bar=1, b=0.5).plot("data")         your own numbers for the line, and the points of the United States

    The numbers of this model stay the ones of the book. The points of a country are not its IS curve: demand shocks move the
    curve from year to year, and the central bank raises the interest rate when output is high.

    All rates and short-run output are in percent: 5 is 5 percent.

    R: real interest rate
    a: aggregate demand shock, in percent of potential output
    b: sensitivity of output to the interest rate, the fall of output for each point of R
    r_bar: marginal product of capital, the return on a new investment
    x: marginal propensity to consume, such as 1/3. Without it, there is no multiplier, and the graph "multiplier" adds 1/3.
    name: the name of the economy

    The graphs are "diagram", "multiplier", and "data", which has a list of countries.
    """
    return ISCurve.make(name, R=R, a=a, b=b, r_bar=r_bar, x=x)


# IS and MP -----------------------------------------------------------------------------------------


class ISMP(Book):
    """The central bank sets the real interest rate, and the IS curve gives short-run output."""

    function = "is_mp"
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
    called = "is_mp"
    real_letters = ("i", "π")
    main = "Y_tilde"

    def _draw_data(self) -> Graph:
        return is_mp_beside_data(self)

    def _read(self, text: str) -> None:
        super()._read(text)
        two_rates(self)

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        if "f" in letters:
            return ["R_ff = i − π", "R = R_ff + f", "Y_tilde = a − b (R − r_bar)", "R_0 = r_bar + a / b − f", "i_0 = R_0 + π"]
        return ["R = i − π", "Y_tilde = a − b (R − r_bar)", "R_0 = r_bar + a / b", "i_0 = R_0 + π"]

    def _draw_diagram(self) -> Graph:
        """The IS/MP diagram: Figures 12.3 to 12.5, and Figure 14.2 with a financial friction."""
        d = Drawing(self)
        friction = "f" in d.now_numbers
        spend = Line("IS", "r_bar + (a − Y_tilde) / b", BLUE, {i: SPENDING[i] for i in ("a", "b", "r_bar")}, (LESS, MORE), tag=0.97, word="IS curve", pivot="a")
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
        target = words("the central bank needs a real interest rate of ", need, " percent.")
        if friction:
            target = if_positive(d.now("f"), words("firms have to pay a real interest rate of ", d.now("r_bar + a / b"), " percent. With a risk premium of ", points(d.now("f")), ", the real interest rate of the central bank has to be ", need, " percent."), target)
        asks = words(" To bring output back to potential in this model, " if self.true is not None else " To bring output back to potential, ", target, " With inflation at ", d.now("π"), " percent, this is a nominal rate of ", rate, " percent", if_positive(calc("-", -5e-4, rate), ". The nominal rate cannot fall below zero, so a cut of this rate alone is not enough.", "."))  # fmt: skip
        who = "The real interest rate that firms pay is " if friction else "The real interest rate is "
        real = self.true is not None
        beside = gap_in_the_data(self, self.true.real.year) if real else ""
        told = words(before_and_after(("short-run output", d.start("Y_tilde"), gap, " percent")), who, d.now("i"), " − ", if_positive(calc("+", d.now("π"), 1e-9), d.now("π"), words("(", d.now("π"), ")")), *((" + ", d.now("f")) if friction else ()), " = ", d.now("R"), " percent. In the model, " if real else " percent, and ", _lower(standing(gap)), ".", far_away(gap), beside, if_positive(calc("-", calc("size", gap), 5e-4), asks, ""))  # fmt: skip
        enough = calc("-", d.now("i"), calc("/", 2, d.now("b")))  # a fall in demand of 2 points needs a cut of 2 / b
        still = if_positive(calc("+", enough, 1e-9), "Demand falls: move a down by 2 points. Which nominal rate brings output back to where it was?", "Demand falls: move a down by 2 points. Can a cut of the nominal rate alone bring output back to where it was?")
        return d.finish(
            words("The IS/MP diagram of ", d.place()), d.story([], letters, still, [], told), d.sliders(letters),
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


class ISMPBelowZero(ISMP):
    """The same model for a year in which the short-term rate was a little below zero, as in the euro area from 2015 to 2021."""

    limits = ISMP.limits | {"i": (-2, None, "Some central banks have set a rate a little below zero, but not below minus 2 percent, because people would hold cash.")}


def is_mp(
    i: float = Usual(7), pi: float = Usual(2), a: float = 0, b: float = 2, r_bar: float = 5, f: float | None = None, name: str | None = None,
    country: str | None = None, year: int | None = None, data: object = None,
) -> ISMP:  # fmt: skip
    """The IS/MP diagram of Chapter 12: the central bank sets the real interest rate, and the IS curve gives short-run output.

    pm.is_mp().plot()                                the IS curve, the MP curve, and the equilibrium
    pm.is_mp().change(i=8).plot(steps=True)          the central bank raises its rate, step by step
    pm.is_mp().change(a=-2).plot()                   a fall in demand
    pm.is_mp(a=-2).change(i=6).plot()                the answer of the central bank
    pm.is_mp(i=2, pi=2, a=-2, b=1, r_bar=2).change(f=4).plot()    a financial crisis at the zero lower bound (Chapter 14)

    With true data:

    usa = pm.is_mp(country="United States", year=2007)    the interest rate and the inflation of 2007
    usa.plot()                                       the diagram with these two numbers
    usa.plot("data")                                 the prediction for every year beside short-run output in the data
    usa.sources()                                    where each number comes from

    All rates and short-run output are in percent: 7 is 7 percent.

    i: nominal interest rate, which the central bank sets. It cannot be below zero.
    pi: inflation, which is sticky in the short run
    a: aggregate demand shock, in percent of potential output
    b: sensitivity of output to the interest rate
    r_bar: marginal product of capital
    f: risk premium of a financial crisis, the financial friction. Without it, firms borrow at the rate of the central bank.
    name: the name of the economy
    country: a real country, such as "Japan" or "JPN". Then the data set i, the short-term interest rate, and pi, inflation. No
        data measure a, b, and r_bar, so they stay the ones of the book, or yours.
    year: the year of these two numbers. Without it, the last year with data.
    data: your own table, with the columns year, short_rate, and inflation (percent). With output_gap (percent of potential
        output), your economy also has the graph "data".

    The graphs are "diagram", and with a country also "data".
    """
    if country is not None or data is not None or year is not None:
        refuse(country, data, i=i, pi=pi)
        real = Real(country, data=data)
        real.need("short_rate", "inflation")
        found, facts = year_numbers(real, year)
        real.year, real.chosen = found, year
        kind = ISMPBelowZero if facts["i"] < 0 else ISMP
        return real.tell(kind.make(name or real.country, **facts, a=a, b=b, r_bar=r_bar, f=f), facts)
    return ISMP.make(name or "Islandia", i=i, π=pi, a=a, b=b, r_bar=r_bar, f=f)


# The Phillips curve --------------------------------------------------------------------------------


class PhillipsCurve(Lasting):
    """Short-run output changes inflation."""

    function = "phillips_curve"
    lasts = "years of Y_tilde"
    keywords = ("Y_tilde", "ν", "o", "years of Y_tilde", "past π")
    arguments = {"ν": "nu", "past π": "pi_start", "years of Y_tilde": "years"}
    also = {"nu": "ν", "past pi": "past π"}
    example = "π = past π + ν Y_tilde + o"
    positive = ("ν",)
    waits = {"years of Y_tilde": "Y_tilde"}
    whole = ("years of Y_tilde",)
    limits = {"years of Y_tilde": (1, 20, "It is a number of years from 1 to 20.")}
    meaning = {
        "Y_tilde": "short-run output (percent)",
        "ν": "sensitivity of inflation to short-run output",
        "o": "inflation shock in year 1 (points)",
        "years of Y_tilde": "years with this short-run output",
        "past π": "inflation of last year (percent)",
        "π": "inflation (percent)",
        "change of π": "change of inflation (points)",
        "sacrifice": "sacrifice ratio, output lost for each point by which inflation falls (percent)",
    }
    shown = {
        "Y_tilde": GAP_NAME, "ν": bar("ν"), "o": bar("o"), "past π": (r"\pi_{t-1}", "π<sub>t−1</sub>"), "π": (r"\pi_t", "π<sub>t</sub>"), "change of π": (r"\Delta\pi_t", "Δπ<sub>t</sub>"),
        "sacrifice": (r"\text{sacrifice ratio}", "sacrifice ratio"), "years of Y_tilde": (r"T", "T"),
    }  # fmt: skip
    rows = ["π = past π + ν Y_tilde + o", "change of π = ν Y_tilde + o", "sacrifice = 1 / ν"]
    axes = (("Y_tilde", "π"), ("Y_tilde", "change of π"), ("ν", "sacrifice"))
    reach = {"Y_tilde": (-6.0, 6.0), "ν": (0.1, 1.5), "o": (-4.0, 4.0), "years of Y_tilde": (1.0, 10.0), "past π": (0.0, 12.0)}
    graphs = {"diagram": "_draw_diagram", "path": "_draw_path", "data": "_draw_data", "united states": "_draw_us"}
    real_letters = ("Y_tilde", "past π")
    worlds = ("data", "united states")
    path_graph = "path"
    main = "π"
    years = 10
    when = 1

    def _library(self):
        """A typed model without a number of years: output stays where it is in all years, in the graph as in the table."""
        made = super()._library()
        if made is None or "years of Y_tilde" in self._numbers:
            return made
        found = []
        for m in (made, made._before):
            if m is not None:
                other = type(self).make(m.name, **{i: v for i, v in m._numbers.items() if i != "years of Y_tilde"})
                other.place, other.years, other._two = m.place, m.years, m._two
                found.append(same_story(other, m))
        found[0]._before = found[1] if len(found) > 1 else None
        return found[0]

    def _plan(self) -> dict:
        """Year 0 is the year before: output is at potential, and there is no shock."""
        last = "years of Y_tilde" if "years of Y_tilde" in self._numbers else ALWAYS
        plan = {"Y_tilde": {"first": 1, "last": last, "rest": 0.0}, "o": {"first": 1, "last": 1, "rest": 0.0}}
        return {i: p for i, p in plan.items() if i in self._numbers}

    def _draw_diagram(self) -> Graph:
        """The Phillips curve: Figures 12.7 and 12.8."""
        d = Drawing(self)
        ends = ends_of(d, "Y_tilde", -6.5, 6.5)
        (low, *lows), (top, *tops) = ([f("π", at={"Y_tilde": i}) for f in (d.now, d.start)] for i in ends)
        low, top = calc("least", 0, calc("least", low, *lows)), level(8, calc("most", top, *tops))
        made = d.curve("Y_tilde", "π", ends=ends, height=[low, top], title=words("The Phillips curve in ", d.place()), still="Move Y_tilde. Then move o, an oil shock. Which one is a movement along the curve, and which one shifts it?",
            reasons={
                "Y_tilde": ("The economy produces more relative to potential", "The economy produces less relative to potential", "Firms have more buyers than before the change, so they set higher prices than they would have done.", "Firms have fewer buyers than before the change, so they set lower prices than they would have done."),
                "below": " Inflation is below zero now: prices fall. This is deflation.",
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
        end = calc("last", prices)
        lasts = "years of Y_tilde" in d.now_numbers

        def told(of, inflation: object, output_: object, opening: object) -> dict:
            """What one economy does. `of` is d.now, or d.start for the other economy of a comparison."""
            total, last, one = calc("sum", output_), calc("last", inflation), of("π", year=1)
            longer = both(calc("-", calc("size", of("Y_tilde")), 1e-9), calc("-", of("years of Y_tilde") if lasts else n + 1, n))  # output is away from potential for more years than the picture has
            every = if_positive(longer, f" In the {n} years of this graph, the economy ", " All years together, the economy ")
            lost = if_positive(calc("-", calc("size", total), 5e-3), words(every, if_positive(total, "gains ", "loses "), tenth(calc("size", total)), " percent of the potential output of one year."), "")
            flat = calc("-", 1e-9, calc("most", calc("size", calc("-", last, of("past π"))), calc("size", calc("-", one, of("past π")))))
            why = if_positive(calc("-", 1e-9, calc("size", of("Y_tilde"))), " percent in every year, because output is at potential.", " percent in every year, because the inflation shock and the effect of output cancel out.")
            return words(opening, "nflation ", if_positive(flat, words("stays at ", of("past π"), why), words("goes from ", of("past π"), " to ", tenth(one), " percent in year 1 and to ", tenth(last), f" percent in year {n}.")), lost)

        first = told(d.now, prices, gaps, "I")
        if d.named:
            first = words(told(d.now, prices, gaps, words(NAME, ": i")), " ", told(d.start, was, was_gaps, words(START_NAME, ": i")))
        ten = calc("-", 1e-9, calc("size", calc("-", d.now("past π"), 10)))
        still = first_of(
            (minus(ten), f"Suppose that inflation is 10 percent in year 0: move pi_start to 10. Which Y_tilde brings it to 5 percent by year {n}?"),
            (is_at(d.now("Y_tilde"), 0), f"Which Y_tilde brings inflation to 5 percent by year {n}?"),
            otherwise="Which other pair of Y_tilde and years ends at the same inflation?" if lasts else "Move nu. Does inflation react more, or less?",
        )
        reasons = {
            "Y_tilde": ("Output is higher relative to potential", "Output is lower relative to potential"), "years of Y_tilde": tuple(if_positive(calc("-", calc("size", d.now("Y_tilde")), 1e-9), f"Output stays away from potential for {k} years", "Output is at potential, so the number of years changes nothing") for k in ("more", "fewer")), "ν": ("Prices react more strongly to short-run output", "Prices react less strongly to short-run output"),
            "o": ("A shock raises the costs of firms in year 1", "A shock lowers the costs of firms in year 1"), "past π": ("Inflation is higher in year 0", "Inflation is lower in year 0"),
        }  # fmt: skip
        shocked = if_positive(calc("-", calc("size", d.now("o")), 1e-9), "Output is at potential, so inflation stays where the shock left it. ", "Output is at potential, so inflation stays where it is. ") if "o" in d.now_numbers else "Output is at potential, so inflation stays where it is. "
        back = if_positive(calc("-", calc("size", d.now("Y_tilde")), 1e-9), "When output is back at potential, inflation stays where it is. " if lasts else f"Output is still away from potential in year {n}, so inflation is still changing. ", shocked)
        if lasts:  # the change can last as long as the picture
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
        return d.finish(words("Inflation and short-run output in ", d.place()), d.story([], letters, still, [], first), d.sliders(letters), rows)  # fmt: skip

    def _draw_us(self) -> Graph:
        """The Phillips curve and the data of the United States, one point for each year."""
        return with_note(phillips_graph(self._numbers.get("ν", 0.5)), not_used(self, "ν"))

    def _draw_data(self, country: str | None = None) -> Graph:
        """The Phillips curve and the data of a real country, one point for each year."""
        return with_note(phillips_years(country, self.true and self.true.real, self._numbers.get("ν", 0.5)), not_used(self, "ν"))


def phillips_curve(
    Y_tilde: float = Usual(0), nu: float = Usual(0.5), o: float = Usual(0), years: int = Usual(5), pi_start: float = Usual(2), name: str | None = None,
    country: str | None = None, start: int | None = None, end: int | None = None, data: object = None,
) -> PhillipsCurve:  # fmt: skip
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

    With true data:

    japan = pm.phillips_curve(country="Japan")               the last inflation and the last short-run output of Japan
    japan.plot("path")                                       inflation if short-run output stays there for five years
    japan.plot("data")                                       one point for each year, and the line of the model
    pm.phillips_curve().plot("data", country="Bolivia")      the same graph, for another country
    japan.sources()                                          where each number comes from, and the slope of least squares

    country: a country of pm.data("country list"). The data set Y_tilde and pi_start. nu stays, because the data of one country do not measure it well.
    start, end: the years of the data. Y_tilde and pi_start are the ones of the last year. Without them, all years.
    data: your own table, or a CSV file, with the columns year, inflation (percent), and output_gap (percent) or growth (percent).

    The graphs are "diagram", "path", "data", and "united states".
    """
    if country is not None or data is not None or start is not None or end is not None:
        refuse(country, data, Y_tilde=Y_tilde, pi_start=pi_start)
        real = Real(country, start, end, data, since=1950)
        facts, note = phillips_numbers(real)
        return real.tell(PhillipsCurve.make(name or real.country, **{"Y_tilde": facts["Y_tilde"], "ν": nu, "o": o, "years of Y_tilde": years, "past π": facts["past π"]}), facts, note, yours(**{"ν": nu, "o": o, "years of Y_tilde": years}))
    return PhillipsCurve.make(name or "Islandia", **{"Y_tilde": Y_tilde, "ν": nu, "o": o, "years of Y_tilde": years, "past π": pi_start})


# Okun's law ----------------------------------------------------------------------------------------


IMPOSSIBLE = "An unemployment rate below zero is not possible. The law of Okun is a rule for small distances from potential, and here it does not hold any more."


def impossible(jobs: object) -> dict:
    """A sentence for an unemployment rate below zero. The line of the law goes on there, and an economy cannot."""
    return if_positive(calc("-", -1e-9, jobs), IMPOSSIBLE, "")


def growth_words(d: Drawing, letter: str, who: str) -> tuple[dict, dict]:
    """The words for a growth rate that rose, and for one that fell. Output with a growth rate below zero shrinks."""
    now, start = d.now(letter), d.start(letter)
    zero = is_at(now, 0)
    rose = first_of((zero, "does not shrink any more"), (minus(now), "shrinks more slowly"), (minus(start), "grows again"), otherwise="grows faster")
    fell = first_of((zero, "does not grow any more"), (now, "grows more slowly"), (minus(start), "shrinks faster"), otherwise="shrinks")
    return words(who, " ", rose), words(who, " ", fell)


class OkunLaw(Book):
    """Short-run output and unemployment."""

    function = "okun_law"
    keywords = ("Y_tilde", "u_bar", "slope", "g", "g_bar")
    example = "u = u_bar − slope × Y_tilde"
    limits = {"slope": (0, 2, "It is the rise of unemployment when output is one percent below potential. In the book it is 0.5."), "u_bar": (0, 50, "It is a rate in percent.")}
    shape = "line"
    axis_names = {"change of u": "Change of unemployment (points), Δu"}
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
    graphs = {"diagram": "_draw_diagram", "growth": "_draw_growth", "cycle": "_draw_cycle", "data": "_draw_data", "united states": "_draw_us", "actual and potential": "_draw_output"}
    real_letters = ("Y_tilde", "u_bar", "slope", "g", "g_bar")
    worlds = ("data", "united states", "actual and potential")
    main = "u"

    def _draw_diagram(self) -> Graph:
        """Okun's law in levels, equation (8) of Chapter 9."""
        d = Drawing(self)
        ends = ends_of(d, "Y_tilde", -8, 6)
        jobs = at_ends(d, "u", "Y_tilde", ends)
        made = d.curve("Y_tilde", "u", ends=ends, height=[level_low(lowest(jobs)), level(10, highest(jobs))], title=words("Okun's law in ", d.place()), still="A recession: move Y_tilde down by 2 points. By how many points does unemployment change?",
            reasons={
                "Y_tilde": ("The economy produces more relative to potential", "The economy produces less relative to potential", "Firms need more workers, so fewer people are without a job.", "Firms need fewer workers, so more people are without a job."),
                "u_bar": ("The natural rate of unemployment is higher", "The natural rate of unemployment is lower", "Unemployment is higher at every output, also in a boom.", "Unemployment is lower at every output."),
                "slope": ("Unemployment reacts more strongly to output", "Unemployment reacts less strongly to output", "The line turns around the point where output is at potential."),
            })  # fmt: skip
        self._limit(made, impossible(d.now("u")))
        return made

    @staticmethod
    def _limit(graph: Graph, note: object) -> None:
        """One more sentence in the story: at the end after a change, and at the beginning without one."""
        story = graph._picture.story
        letters = [i["letter"] for i in story["inputs"]]
        story["notes"] = [*story["notes"], {"moved": letters, "text": note}]
        story["first"] = when(letters, "", note)

    def _plot(self, graph, x, y) -> Graph:
        rates_only = "change of u" in self._values and not {"u", "Y_tilde"} & set(self._values)  # the student typed the law in growth rates
        if graph is None and x is None and y is None and rates_only and self._library() is not None:
            graph = "growth"
        return super()._plot(graph, x, y)

    def _shown(self, models: list) -> tuple[list, str]:
        low = any(m._values.get("u", 0) < 0 for m in models)
        return models, " ".join(i for i in (super()._shown(models)[1], IMPOSSIBLE if low else "") if i)

    def simulate(self, years: int | None = None, **values):
        found = super().simulate(years, **values)
        if "u" in found.data and found.data["u"].min() < 0:
            found._more["note"] = " ".join(i for i in (found._more["note"], IMPOSSIBLE) if i)
        return found

    simulate.__doc__ = Book.simulate.__doc__

    def _draw_growth(self) -> Graph:
        """Okun's law in growth rates, equation (9) of Chapter 9."""
        d = Drawing(self)
        ends = ends_of(d, "g", -6, 8)
        steps = at_ends(d, "change of u", "g", ends)
        return d.curve("g", "change of u", ends=ends, height=[level_low(calc("-", lowest(steps), 0.4)), level(4.5, highest(steps))], title=words("Growth and unemployment in ", d.place()), still="At which growth rate does unemployment stay the same?",
            reasons={
                "g": (*growth_words(d, "g", "Output"), "Firms need more workers than they would have needed, so unemployment rises by less, or it falls by more.", "Firms need fewer workers than they would have needed, so unemployment rises by more, or it falls by less."),
                "g_bar": (*growth_words(d, "g_bar", "Potential output"), "The economy now needs more growth to keep unemployment where it is.", "The economy now needs less growth to keep unemployment where it is."),
                "slope": ("Unemployment reacts more strongly to output", "Unemployment reacts less strongly to output", "The line turns around the point where output grows as fast as potential output."),
                "unit": if_positive(is_at(calc("size", d.now("change of u")), 1), " point", " points"),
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
        first = if_positive(calc("-", calc("size", d.now("Y_tilde")), 1e-9), words("In year 2, output is ", size_, if_positive(falls, " percent below potential, and in year 6, it is ", " percent above potential, and in year 6, it is "), size_, if_positive(falls, " percent above. ", " percent below. "), "Unemployment is ", tenth(jobs[2]), " percent in year 2 and ", tenth(jobs[6]), " percent in year 6. Its natural rate is ", d.now("u_bar"), " percent.", if_positive(minus(calc("min", jobs)), " " + IMPOSSIBLE, "")),
                            words("Output is at potential in every year, and unemployment is at its natural rate of ", d.now("u_bar"), " percent."))  # fmt: skip
        still = first_of(
            (is_at(d.now("slope"), 0), "With a slope of zero, unemployment does not react to output. Move slope to 0.5. What changes?"),
            (is_at(d.now("Y_tilde"), 0), "Move Y_tilde to −3: a recession in year 2 and a boom in year 6. When is unemployment highest?"),
            otherwise="In which year is unemployment highest, and in which year is it lowest?",
        )
        return d.finish(words("A business cycle in ", d.place()), d.story([], letters, still, [], first), d.sliders(letters), d.equation("u"))  # fmt: skip

    def _draw_us(self) -> Graph:
        """Okun's law and the data of the United States, one point for each year."""
        return with_note(okun_graph(self._numbers.get("slope", 0.5)), not_used(self, "slope"))

    def _draw_output(self) -> Graph:
        """Actual and potential GDP of the United States since 1929."""
        return output_graph()

    def _draw_data(self, country: str | None = None) -> Graph:
        """Okun's law and the data of a real country, one point for each year."""
        return with_note(okun_years(country, self.true and self.true.real, self._numbers.get("slope", 0.5)), not_used(self, "slope"))


def level_low(need: object) -> dict:
    """The lower end of an axis: zero, or less when a number needs it."""
    return if_positive(need, 0, calc("*", level(1, calc("*", calc("size", need), 1.1)), -1))


def okun_law(
    Y_tilde: float = Usual(0), u_bar: float = Usual(5), slope: float = Usual(0.5), g: float = Usual(2), g_bar: float = Usual(2), name: str | None = None,
    country: str | None = None, start: int | None = None, end: int | None = None, data: object = None,
) -> OkunLaw:  # fmt: skip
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

    With true data:

    bolivia = pm.okun_law(country="Bolivia")           all numbers from the data, and the slope of least squares
    bolivia.plot()                                     the law with the numbers of Bolivia
    bolivia.plot("data")                               one point for each year, and the line of the model
    pm.okun_law().plot("data", country="Japan")        the same graph, for another country
    bolivia.sources()                                  where each number comes from, and the R² of the slope

    country: one of about 110 countries with unemployment rates. The data set all five numbers: slope from all years, the others from the last year.
    start, end: the years of the data. Without them, all years.
    data: your own table, or a CSV file, with the columns year, unemployment (percent), and growth (percent), or output_gap (percent) in its place.

    Short-run output and the natural rate are official estimates where the data have them. Elsewhere, this library compares the data with their own trend.

    The graphs are "diagram", "growth", "cycle", "data", "united states", and "actual and potential".
    """
    if country is not None or data is not None or start is not None or end is not None:
        real = Real(country, start, end, data, since=1950)
        facts, note = okun_numbers(real)
        typed = {"Y_tilde": Y_tilde, "u_bar": u_bar, "slope": slope, "g": g, "g_bar": g_bar}
        refuse(country, data, **{i: v for i, v in typed.items() if i in facts})
        return real.tell(OkunLaw.make(name or real.country, **typed | facts), facts, note)
    return OkunLaw.make(name or "Islandia", Y_tilde=Y_tilde, u_bar=u_bar, slope=slope, g=g, g_bar=g_bar)


__all__ = ["ISMP", "ISCurve", "OkunLaw", "PhillipsCurve", "is_curve", "is_mp", "okun_law", "phillips_curve", "standing"]
