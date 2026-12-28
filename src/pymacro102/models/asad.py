"""The AS/AD framework of Chapter 13, with the financial friction of Chapter 14, and the deflationary spiral of a stuck interest rate."""

from __future__ import annotations

import re

from pymacro102 import _equations as eq
from pymacro102._draw import Drawing
from pymacro102._equations import ALWAYS
from pymacro102._live import CLOCK, Graph, calc, if_positive, level, when, words
from pymacro102._look import BLUE, GAP, INK, axis
from pymacro102._say import tenth
from pymacro102._steps import Steps, change, instead, moves
from pymacro102.models._make import Book, bar, dated
from pymacro102.models.asadsteps import shock_steps
from pymacro102.models.shortrun import GAP_NAME, ZERO, standing

DOTS = {"mode": "lines+markers", "marker": {"size": 7}}
LONG = 60  # after so many years, what is left of a shock is too small to see


class ASAD(Book):
    """Aggregate demand and aggregate supply: a shock, and the way back to the steady state."""

    keywords = ("o", "a", "f", "years of a", "π_bar", "m", "ν", "b", "r_bar", "past π")
    arguments = {"π_bar": "pi_bar", "ν": "nu", "past π": "pi_start", "years of a": "years"}
    also = {"nu": "ν", "pi_bar": "π_bar", "past pi": "past π"}
    optional = {"f": 0.0}
    example = "Y_tilde = a − b m (π − π_bar)"
    positive = ("b", "ν")
    waits = {"years of a": "a"}
    whole = ("years of a",)
    limits = {
        "years of a": (1, 20, "It is a number of years from 1 to 20."),
        "f": (0, 20, "It is the premium for risk that banks add to the rate of the central bank, so it is zero or more."),
    }
    meaning = {
        "o": "inflation shock in year 1 (points)",
        "a": "aggregate demand shock from year 1 (percent)",
        "f": "risk premium from year 1, the financial friction (percent)",
        "years of a": "years that the demand shock and the risk premium last",
        "π_bar": "inflation target (percent)",
        "m": "response of the central bank to inflation",
        "ν": "sensitivity of inflation to short-run output",
        "b": "sensitivity of output to the interest rate",
        "r_bar": "marginal product of capital (percent)",
        "past π": "inflation of last year (percent)",
        "Y_tilde": "short-run output (percent)",
        "π": "inflation (percent)",
        "R": "real interest rate of the central bank (percent)",
        "i": "nominal interest rate of the central bank (percent)",
        "share": "share of the inflation gap that is left after a year",
        "sacrifice": "sacrifice ratio, output lost for each point of inflation (percent)",
    }
    shown = {
        "o": bar("o"), "a": bar("a"), "f": bar("f"), "years of a": ("T", "T"), "π_bar": bar("π"), "m": bar("m"), "ν": bar("ν"), "b": bar("b"), "r_bar": bar("r"),
        "past π": (r"\pi_{t-1}", "π<sub>t−1</sub>"), "π": (r"\pi_t", "π<sub>t</sub>"), "Y_tilde": GAP_NAME, "R": dated("R"), "i": dated("i"), "share": (r"\lambda", "λ"),
        "sacrifice": (r"\text{sacrifice ratio}", "sacrifice ratio"),
    }  # fmt: skip
    axes = (("o", "π"), ("a", "Y_tilde"), ("f", "Y_tilde"), ("m", "Y_tilde"), ("m", "share"))
    reach = {"o": (-4.0, 4.0), "a": (-6.0, 6.0), "f": (0.0, 8.0), "years of a": (1.0, 12.0), "π_bar": (0.0, 8.0), "m": (0.0, 2.5), "ν": (0.1, 1.5), "b": (0.5, 4.0), "r_bar": (0.0, 6.0), "past π": (0.0, 10.0)}
    graphs = {"diagram": "_draw_diagram", "path": "_draw_path", "loop": "_draw_loop", "interest rate": "_draw_rate"}
    path_graph = "path"
    speak = "level"
    shape = "line"
    main = "π"
    years = 20
    when = 1
    demand = ""  # what shifts the AD curve, when it is not a or a − b f
    turning: dict[str, tuple[str, str]] = {}  # more letters that turn the AD curve, with the words for a rise and a fall
    shifting: dict[str, tuple[str, str]] = {}  # more letters that shift it

    def over(self, d: Drawing, at: dict, was: dict) -> object:
        """The words for the year in which a shock from abroad ends."""
        return ""

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        demand = "Y_tilde = a − b f − b m (π − π_bar)" if "f" in letters else "Y_tilde = a − b m (π − π_bar)"
        return [demand, "π = past π + ν Y_tilde + o", "R = r_bar + m (π − π_bar)", "i = R + π", "share = 1 / (1 + b m ν)", "sacrifice = 1 / ν"]  # fmt: skip

    def _plan(self) -> dict:
        """Year 0 is the calm year before anything changes: inflation is on the target that the central bank had then."""
        last = "years of a" if "years of a" in self._numbers else 1
        old = "past π" if "past π" in self._numbers else (self._before or self)._numbers.get("π_bar", 0.0)
        some = {"first": 1, "last": last, "rest": 0.0}
        plan = {"π_bar": {"first": 1, "last": ALWAYS, "rest": old}, "a": some, "f": some, "o": {"first": 1, "last": 1, "rest": 0.0}}
        return {i: p for i, p in plan.items() if i in self._numbers}

    # Graphs --------------------------------------------------------------------------------------

    def _drawn(self, year: int | None = None) -> tuple[Drawing, list[str]]:
        d = Drawing(self, plan=self._plan(), year=year)
        letters = [i for i in self.keywords if i in self._numbers and i not in ("r_bar", "past π")]
        d.shift = letters
        return d, letters

    def _total(self, d: Drawing) -> object:
        """Short-run output of all years together: the cost of a disinflation, or of a shock."""
        total = calc("sum", d.years(LONG, "Y_tilde", first=1))
        size = calc("size", total)
        return if_positive(
            calc("least", calc("-", size, 0.02), calc("+", d.now("m"), 1e-9)), words("All years together, the economy ", if_positive(total, "gains ", "loses "), tenth(size), " percent of the potential output of one year."),
            if_positive(calc("least", calc("-", calc("max", calc("size", d.years(self.years, "Y_tilde"))), 0.01), calc("+", d.now("m"), 1e-9)), "All years together, output is as high as without the change: the boom and the recession cancel out.", ""),
        )  # fmt: skip

    def _never(self, d: Drawing) -> object:
        """A central bank that does not react leaves inflation where the shock has put it."""
        away = calc("-", -1e-9, d.now("m"))
        last = d.now("π", year=self.years)
        far = calc("size", calc("-", last, d.now("π_bar")))
        return if_positive(
            away, "The central bank breaks the Taylor principle: with m below zero, the real interest rate falls when inflation rises, so inflation moves away from its target, faster and faster.",
            if_positive(calc("-", far, 0.05), words(f"After {self.years} years, inflation is still ", tenth(last), " percent, and the target is ", d.now("π_bar"), " percent."), ""),
        )  # fmt: skip

    def _below(self, d: Drawing) -> object:
        """The rule can ask for a nominal rate below zero, and no central bank can do that."""
        rates = d.years(self.years, "i")
        many = calc("sum", calc("above", -0.005, rates))
        told = words("The rule asks for a nominal interest rate below zero in ", many, if_positive(calc("-", many, 1), " years", " year"), ", down to ", tenth(calc("min", rates)), ' percent. At the zero lower bound, the central bank cannot follow its rule. See .plot("interest rate").')
        return if_positive(calc("-", -0.005, calc("min", rates)), told, "")

    def _story(self, d: Drawing, letters: list[str], year: object, name: tuple) -> dict:
        first = words(*name, "inflation is ", d.now("π", year=year), " percent, and ", _small(standing(d.now("Y_tilde", year=year))), ".")
        fall = d.now("past π − π_bar")
        new = words("Inflation was ", d.now("past π"), " percent, and the new target is ", d.now("π_bar"), " percent. What does the disinflation cost, and in which years?")
        still = if_positive(calc("-", calc("size", fall), 5e-4), new, "Oil becomes expensive: move o to 2. How does the economy return to its steady state?")
        notes = [{"moved": letters, "text": f(d)} for f in (self._total, self._never, self._below)]
        return d.story([], letters, still, notes, first)

    def _draw_diagram(self) -> Graph:
        """The AS and AD curves of one year, beside the paths of inflation and of short-run output: Figures 13.5 to 13.15."""
        d, letters = self._drawn(year=1)
        at = {"year": CLOCK}
        far = level(4, calc("*", calc("max", calc("size", d.years(self.years, "Y_tilde"))), 1.25))
        near = calc("*", far, -1)
        tops = [calc("max", d.years(self.years, "π")), calc("min", d.years(self.years, "π"))]
        high = calc("+", d.start("π_bar"), level(4, calc("*", calc("-", tops[0], d.start("π_bar")), 1.3)))
        low = calc("-", d.start("π_bar"), level(4, calc("*", calc("-", d.start("π_bar"), tops[1]), 1.3)))
        d.timed = d.brief = True
        demand, supply = self._right("Y_tilde", "π", "height"), self._right("π", "Y_tilde", "width")
        hover = "<br>Ỹ = %{x:.3~g}<br>π = %{y:.3~g}"
        spans = calc("-", far, near), calc("-", high, low)
        tilts = {"steep": "becomes steeper", "flat": "becomes flatter"}
        buys = d.pair("", demand, demand, "height", (low, high), spans[0], BLUE, "AD", "AD curve" + hover, turned=True, pivot=d.now("π_bar"), tilts=tilts, at=at)
        sells = d.pair("", supply, supply, "width", (near, far), spans[1], INK, "AS", "AS curve" + hover, at=at)
        with d.part("tags"):
            for one, inside in ((buys, (near, far)), (sells, (low, high))):
                d.tags(one, inside, 1 if one is buys else -1)
        now, old = ((of("Y_tilde", **at), of("π", **at)) for of in (d.now, d.start))
        with d.part("was"):
            d.was("", old, now, spans, color=INK)
        with d.part("point"):
            d.dot(*now, hover=words("year ", CLOCK, "<br>Ỹ = ", now[0], "<br>π = ", now[1]))
        with d.part("name"):
            d.note(*now, words("year ", CLOCK), INK, xanchor="left", yanchor="middle", xshift=11, yshift=1)
        d.layout["xaxis"] = axis("Short-run output, Ỹ (percent)", range=[near, far])
        d.layout["yaxis"] = axis("Inflation, π (percent)", range=[low, high])
        self._paths(d, "2")
        for y, color in (("π", INK), ("Y_tilde", GAP)):
            d.dot(CLOCK, d.now(y, year=CLOCK), color=color, panel="2", hover=words("year ", CLOCK, "<br>", d.now(y, year=CLOCK), " percent"))
        d.two_panels()
        d.layout["margin"] = d.layout["margin"] | {"r": 34, "t": 28}
        if self._as_taught():
            shock_steps(d, buys, sells, spans, self.years)
        return d.finish(
            words("Aggregate supply and aggregate demand in ", d.place()), self._story(d, letters, CLOCK, ("Year ", CLOCK, ": ")), d.sliders(letters),
            [*d.equation("Y_tilde"), *d.equation("π")], self._line(),
            clock={"last": self.years, "unit": "year", "pace": 600},
        )  # fmt: skip

    def _line(self) -> str:
        friction = " − b̄ f̄" if "f" in self._numbers else ""
        return f"AD curve: Ỹ<sub>t</sub> = ā{friction} − b̄ m̄ (π<sub>t</sub> − π̄) &nbsp; AS curve: π<sub>t</sub> = π<sub>t−1</sub> + ν̄ Ỹ<sub>t</sub> + ō"

    def _right(self, name: str, old: str, new: str) -> str:
        """The right side of an equation, with one letter as a free number."""
        source = eq.text(next(x for x in self._lines if x.name == name).right)
        return re.sub(rf"(?<!past )(?<!\w){old}(?!\w)", new, source)

    def _paths(self, d: Drawing, panel: str = "") -> None:
        """Inflation and short-run output over the years, with the target."""
        n = self.years
        years, d.timed = list(range(n + 1)), True
        found = []
        for y, color, name in (("π", INK, "inflation"), ("Y_tilde", GAP, "short-run output")):
            new, old = d.years(n, y), d.years(n, y, start=True)
            d.old(years, old, new, color, f"year %{{x}}<br>{name}: %{{y:.3~g}} percent", panel)
            d.line(years, new, color, f"year %{{x}}<br>{name}: %{{y:.3~g}} percent", panel, **DOTS)
            d.note(n, calc("last", new), "π" if y == "π" else "Ỹ", color, panel, xanchor="left", xshift=7)
            found += [new, old]
        d.line([0, n], [d.now("π_bar")] * 2, INK, "", panel, width=1.2, dash="dot")
        high = calc("most", *(calc("most", calc("max", found[k]), calc("max", found[k + 1])) for k in (0, 2)))
        least = calc("least", *(calc("least", calc("min", found[k]), calc("min", found[k + 1])) for k in (0, 2)))
        low = if_positive(calc("*", least, -1), calc("*", level(1, calc("*", calc("size", least), 1.2)), -1), 0)
        d.layout["xaxis" + panel] = axis("Year", range=[-0.3, n + 0.3], zeroline=False, **({"anchor": "y" + panel} if panel else {}))
        d.layout["yaxis" + panel] = axis("Inflation π and output Ỹ (percent)", range=[low, level(4, calc("*", high, 1.25))], **ZERO, **({"anchor": "x" + panel} if panel else {}))

    def _draw_path(self) -> Graph:
        """Inflation and short-run output over the years."""
        d, letters = self._drawn()
        self._paths(d)
        d.layout["margin"] |= {"r": 34}
        return d.finish(words("Inflation and short-run output in ", d.place()), self._story(d, letters, 1, ("In year 1, ",)), d.sliders(letters), [*d.equation("Y_tilde"), *d.equation("π")])  # fmt: skip

    def _draw_loop(self) -> Graph:
        """One point for each year: the inflation-output loop, Figure 13.17."""
        d, letters = self._drawn()
        n = self.years
        path, was = ([of(n, i) for i in ("Y_tilde", "π")] for of in (d.years, lambda k, i: d.years(k, i, start=True)))
        d.timed = True
        d.old(was[0], was[1], path[1], INK, "short-run output: %{x:.3~g}<br>inflation: %{y:.3~g}")
        d.line([0, 0], [-50, 50], INK, "", width=1.2, dash="dot")
        d.line([-50, 50], [d.now("π_bar")] * 2, INK, "", width=1.2, dash="dot")
        d.line(*path, BLUE, "year %{customdata}<br>short-run output: %{x:.3~g} percent<br>inflation: %{y:.3~g} percent", customdata=list(range(n + 1)), **DOTS)
        wide = level(2, calc("*", calc("max", calc("size", path[0])), 1.3))
        up = level(2, calc("*", calc("max", calc("size", calc("-", path[1], d.now("π_bar")))), 1.3))
        d.layout["xaxis"] = axis("Short-run output, Ỹ (percent)", range=[calc("*", wide, -1), wide])
        d.layout["yaxis"] = axis("Inflation, π (percent)", range=[calc("-", d.now("π_bar"), up), calc("+", d.now("π_bar"), up)])
        for t in (0, 1, 2, 3):
            seen = 1 if not t else calc("-", calc("+", calc("/", calc("size", calc("-", d.now("Y_tilde", year=t), d.now("Y_tilde", year=t - 1))), wide), calc("/", calc("size", calc("-", d.now("π", year=t), d.now("π", year=t - 1))), up)), 0.12)  # fmt: skip
            d.note(d.now("Y_tilde", year=t), d.now("π", year=t), if_positive(seen, f"year {t}", ""), INK, xanchor="left", yanchor="bottom", xshift=7, yshift=2)
        d.note(calc("*", wide, 0.98), d.now("π_bar"), "inflation target", INK, xanchor="right", yanchor="top", yshift=-2)
        story = self._story(d, letters, 1, ("In year 1, ",))
        return d.finish(words("The inflation-output loop of ", d.place()), story, d.sliders(letters), [*d.equation("Y_tilde"), *d.equation("π")])

    def _draw_rate(self) -> Graph:
        """The interest rate that the rule asks for in each year, and the zero lower bound."""
        self._need("interest rate", "i", "R")
        d, letters = self._drawn()
        letters = [*letters, *(["r_bar"] if "r_bar" in d.now_numbers else [])]
        n = self.years
        years, d.timed = list(range(n + 1)), True
        ends = [-0.3, n + 0.3]
        found = []
        for y, color, name in (("i", INK, "nominal rate, i"), ("R", BLUE, "real rate, R")):
            new, old = d.years(n, y), d.years(n, y, start=True)
            d.old(years, old, new, color, f"year %{{x}}<br>{name}: %{{y:.3~g}} percent")
            d.line(years, new, color, f"year %{{x}}<br>{name}: %{{y:.3~g}} percent", **DOTS)
            found += [new, old]
        high, least = calc("max", found[0]), calc("most", 0, calc("max", found[1]))
        top = level(6, calc("*", calc("most", high, least), 1.35))
        lowest = calc("least", calc("least", calc("min", found[0]), calc("min", found[2])), 0)
        low = calc("*", level(1, calc("*", calc("size", lowest), 1.2)), -1)
        d.data.append({"type": "scatter", "mode": "lines", "hoverinfo": "skip", "x": [ends[0], ends[1], ends[1], ends[0]], "y": [0, 0, low, low], "fill": "toself", "fillcolor": "rgba(120,120,120,0.16)", "line": {"width": 0}})
        d.note(ends[1], low, "below the zero lower bound", GAP, xanchor="right", yanchor="bottom", xshift=-5, yshift=3)
        for k, (text, color) in enumerate((("nominal rate, i", INK), ("real rate, R", BLUE))):
            d.note(ends[1], top, text, color, xanchor="right", yanchor="top", yshift=-3 - 18 * k)
        d.layout["xaxis"] = axis("Year", range=ends, zeroline=False)
        d.layout["yaxis"] = axis("Interest rate of the central bank (percent)", range=[low, top], **ZERO)
        d.layout["margin"] |= {"r": 20}
        one, react = calc("+", 1, d.now("m")), d.now("m")
        first = words("In year 1, the rule asks for a real rate of ", d.now("R", year=1), " percent. With inflation at ", d.now("π", year=1), " percent, this is a nominal rate of ", d.now("i", year=1), " percent.",
                      when(["m"], if_positive(calc("-", react, 1e-9), words(" For each point of inflation, the central bank moves the nominal rate by ", one, " points. This is more than one for one, so the real rate rises too: the Taylor principle."), " The central bank moves the nominal rate by no more than inflation, so the real rate does not rise: it breaks the Taylor principle."), ""))  # fmt: skip
        still = "Give the central bank a large fall in demand: move a to −4. Can it still follow its rule?"
        notes = [{"moved": letters, "text": self._below(d)}]
        return d.finish(words("The interest rate of the central bank of ", d.place()), d.story([], letters, still, notes, first), d.sliders(letters), [*d.equation("R"), *d.equation("i")])  # fmt: skip


def _small(text: dict) -> dict:
    from pymacro102.models.shortrun import _lower

    return _lower(text)


def as_ad(
    o: float = 0, a: float = 0, years: int = 1, f: float | None = None, pi_bar: float = 2, m: float = 0.5, nu: float = 1, b: float = 2, r_bar: float = 2,
    pi_start: float | None = None, name: str = "Islandia",
) -> ASAD:  # fmt: skip
    """The AS/AD framework of Chapter 13: short-run output and inflation, year by year.

    pm.as_ad().change(o=2).plot()                            an inflation shock: the AS curve shifts
    pm.as_ad().change(o=2).plot(steps=True)                  the same shock in small steps, and then year by year
    pm.as_ad(pi_bar=4).change(pi_bar=2).plot()               a disinflation: a lower target
    pm.as_ad(years=9).change(a=2).plot()                     a demand shock that lasts nine years
    pm.as_ad(b=1, m=1, nu=0.5, years=8).change(a=-2, f=4).plot()    a financial crisis (Chapter 14)
    pm.as_ad().change(o=2).plot("loop")                      one point for each year
    pm.as_ad().change(a=-4).plot("interest rate")            the policy rule and the zero lower bound

    All rates and short-run output are in percent: 2 is 2 percent.

    o: inflation shock in year 1, in points
    a: aggregate demand shock from year 1 on, in percent of potential output
    years: how many years the demand shock and the risk premium last
    f: risk premium of a financial crisis, the financial friction, from year 1 on. Without it, firms borrow at the rate of the central bank.
    pi_bar: inflation target
    m: response of the central bank to inflation, in the policy rule R = r_bar + m (π − pi_bar)
    nu: sensitivity of inflation to short-run output, the slope of the AS curve
    b: sensitivity of output to the interest rate
    r_bar: marginal product of capital, which is also the real interest rate in the steady state
    pi_start: inflation in year 0. Without it, inflation starts at the target.
    name: the name of the economy

    The graphs are "diagram", "path", "loop", and "interest rate".
    """
    numbers = {"o": 0.0, "a": 0.0, "f": f and 0.0, "years of a": years, "π_bar": pi_bar, "m": m, "ν": nu, "b": b, "r_bar": r_bar, "past π": pi_bar if pi_start is None else pi_start}
    made = ASAD.make(name, **numbers)
    # the graph starts with the calm economy, so that a student sees what a shock changes
    shocks = {i: v for i, v in {"o": o, "a": a, "f": f or 0}.items() if v}
    if shocks:
        made = made.change(**shocks)
        made.name = name
    return made


# A stuck interest rate -----------------------------------------------------------------------------


class Spiral(Book):
    """The nominal interest rate does not move, so falling inflation raises the real interest rate."""

    keywords = ("i_bar", "a", "f", "b", "ν", "r_bar", "past π")
    arguments = {"ν": "nu", "past π": "pi_start"}
    also = {"nu": "ν", "past pi": "past π"}
    optional = {"f": 0.0}
    example = "Y_tilde = a − b (R − r_bar)"
    positive = ("b", "ν")
    limits = {"i_bar": (0, None, "The nominal interest rate cannot fall below zero. This is the zero lower bound."), "f": (0, 20, "It is the premium for risk that banks add, so it is zero or more.")}
    meaning = {
        "i_bar": "stuck nominal interest rate (percent)",
        "a": "aggregate demand shock (percent)",
        "f": "risk premium, the financial friction (percent)",
        "b": "sensitivity of output to the interest rate",
        "ν": "sensitivity of inflation to short-run output",
        "r_bar": "marginal product of capital (percent)",
        "past π": "inflation of last year (percent)",
        "R": "real interest rate (percent)",
        "Y_tilde": "short-run output (percent)",
        "π": "inflation (percent)",
        "factor": "growth of the output gap, for each year",
    }
    shown = {
        "i_bar": bar("i"), "a": bar("a"), "f": bar("f"), "b": bar("b"), "ν": bar("ν"), "r_bar": bar("r"), "past π": (r"\pi_{t-1}", "π<sub>t−1</sub>"), "R": dated("R"), "Y_tilde": GAP_NAME, "π": (r"\pi_t", "π<sub>t</sub>"),
        "factor": (r"\text{factor}", "factor"),
    }  # fmt: skip
    axes = (("i_bar", "Y_tilde"), ("a", "Y_tilde"))
    reach = {"i_bar": (0.0, 8.0), "a": (-6.0, 4.0), "f": (0.0, 6.0), "b": (0.5, 2.0), "ν": (0.1, 1.0), "r_bar": (0.0, 6.0), "past π": (-2.0, 6.0)}
    graphs = {"path": "_draw_path"}
    path_graph = "path"
    shape = "line"
    speak = "level"
    main = "Y_tilde"
    years = 3
    first_year = 1
    when = 1

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        return ["R = i_bar − past π + f" if "f" in letters else "R = i_bar − past π", "Y_tilde = a − b (R − r_bar)", "π = past π + ν Y_tilde", "factor = 1 + b ν"]

    def _draw_path(self) -> Graph:
        """The real interest rate, inflation, and short-run output when the nominal rate is stuck: Figures 14.12 and 14.13."""
        d = Drawing(self)
        n = self.years
        letters = d.shift = [i for i in self.keywords if i in d.now_numbers]
        years, d.timed = list(range(1, n + 2)), True

        def of(y: str, start: bool = False) -> dict:
            return d.years(n, y, **({"start": True} if start else {}))

        for panel, rows in (("", (("R", BLUE, "real rate, R"), ("π", INK, "inflation, π"))), ("2", (("Y_tilde", GAP, "short-run output, Ỹ"),))):
            found = []
            for y, color, text in rows:
                new, old = of(y), of(y, True)
                d.old(years, old, new, color, f"year %{{x}}<br>{text}: %{{y:.3~g}} percent", panel)
                d.line(years, new, color, f"year %{{x}}<br>{text}: %{{y:.3~g}} percent", panel, **DOTS)
                found += [new, old]
            size = calc("most", *(calc("max", calc("size", i)) for i in (found if len(found) == 2 else (found[0], found[2]))))
            top = level(4, calc("*", size, 1.3))
            d.layout["xaxis" + panel] = axis("Year", range=[0.7, n + 1.3], dtick=1, zeroline=False, **({"anchor": "y2"} if panel else {}))
            d.layout["yaxis" + panel] = axis("Interest rate and inflation (percent)" if not panel else "Short-run output, Ỹ (percent)", range=[calc("*", top, -1), top], **ZERO, **({"anchor": "x2"} if panel else {}))
            if not panel:
                for k, (_, color, text) in enumerate(rows):
                    d.note(0.8, top, text, color, panel, xanchor="left", yanchor="top", yshift=-3 - 18 * k)
        d.two_panels()
        d.layout["margin"] |= {"r": 20}
        gap = d.now("Y_tilde")
        calm = calc("-", 1e-6, calc("size", gap))
        grow = d.now("factor")
        told = words("In year 1, the real interest rate is ", d.now("R"), " percent, and ", _small(standing(gap)), ".", if_positive(
            calm, " Inflation does not change, so the economy stays here. But any small shock would move it away.",
            words(if_positive(gap, " Inflation rises, and the nominal rate does not move, so the real rate falls and the boom becomes larger", " Inflation falls, and the nominal rate does not move, so the real rate rises and the recession becomes deeper"), ": each year, the output gap is ", grow, " times as large. In year 2, it is ", d.now("Y_tilde", year=1), " percent, and in year 3, ", d.now("Y_tilde", year=2), " percent."),
        ))  # fmt: skip
        reasons = {
            "i_bar": ("The nominal interest rate is stuck at a higher level", "The nominal interest rate is stuck at a lower level"), "a": ("Spending is higher at every interest rate", "Spending is lower at every interest rate"),
            "f": ("Banks add a larger risk premium to every loan", "Banks add a smaller risk premium"), "b": ("Investment reacts more strongly to the interest rate", "Investment reacts less strongly to the interest rate"),
            "ν": ("Prices react more strongly to short-run output", "Prices react less strongly to short-run output"), "r_bar": ("The marginal product of capital is higher", "The marginal product of capital is lower"), "past π": ("Inflation was higher last year", "Inflation was lower last year"),
        }  # fmt: skip
        s = Steps(d, ())
        s.start("Start", words("In year 1, the real interest rate is ", d.start("R"), " percent, short-run output is ", d.start("Y_tilde"), " percent, and inflation is ", d.start("π"), " percent."))
        for i in letters:
            s.round([i])
            why = words(moves(d, i, words(reasons[i][0], ": ", change(d, i), ". "), words(reasons[i][1], ": ", change(d, i), ". ")))
            for t in (0, 1, 2):
                was, now = (tuple(f(y, year=t) for y in ("R", "Y_tilde", "π")) for f in (d.start, d.now))
                with s.drawn():
                    d.arrow([t + 1] * 2, [was[1], now[1]], GAP, 1, "2")
                numbers = words(instead(f"In year {t + 1}, the real interest rate", was[0], now[0], " percent"), ". ", instead("Short-run output", was[1], now[1], " percent"), ". ", instead("Inflation", was[2], now[2], " percent"), ".")
                before = why if not t else words("The nominal rate stays, but people expect the inflation of last year, ", d.now("past π", year=t), " percent. ")
                s.step("plain", f"Year {t + 1}", words(before, numbers), again="Now the next change." if not t else None)
        s.finish()
        still = "Raise i_bar to 5, and then lower a to −3. Why does the recession become deeper every year?"
        return d.finish(words("A stuck interest rate in ", d.place()), d.story([], letters, still, [], told), d.sliders(letters), [*d.equation("R"), *d.equation("Y_tilde"), *d.equation("π"), *d.equation("factor")])  # fmt: skip


def deflationary_spiral(i_bar: float = 2, a: float = 0, b: float = 1, nu: float = 0.5, r_bar: float = 2, pi_start: float = 0, f: float | None = None, name: str = "Islandia") -> Spiral:
    """The deflationary spiral of Chapter 14: the nominal interest rate is stuck, so falling inflation raises the real interest rate.

    pm.deflationary_spiral().change(i_bar=5, a=-3).plot()        the Great Depression of 1929
    pm.deflationary_spiral(i_bar=0, pi_start=2).change(a=-2, f=4).plot()    the zero lower bound with a financial crisis
    pm.deflationary_spiral(i_bar=5, a=-3).table(years=5)

    All rates and short-run output are in percent: 5 is 5 percent.

    i_bar: nominal interest rate, which does not move. It cannot be below zero.
    a: aggregate demand shock, in percent of potential output
    b: sensitivity of output to the interest rate
    nu: sensitivity of inflation to short-run output
    r_bar: marginal product of capital
    pi_start: inflation in the year before year 1. It is the inflation that people expect for year 1.
    f: risk premium of a financial crisis. Without it, firms borrow at the rate of the central bank.
    name: the name of the economy

    The graph is "path".
    """
    return Spiral.make(name, **{"i_bar": i_bar, "a": a, "b": b, "ν": nu, "r_bar": r_bar, "past π": pi_start, "f": f})


__all__ = ["ASAD", "Spiral", "as_ad", "deflationary_spiral"]
