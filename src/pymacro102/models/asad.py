"""The AS/AD framework of Chapter 13, with the financial friction of Chapter 14, and the deflationary spiral of a stuck interest rate."""

from __future__ import annotations

import re

from pymacro102 import _equations as eq
from pymacro102._draw import Drawing
from pymacro102._equations import ALWAYS
from pymacro102._facts import Real, Usual, refuse
from pymacro102._live import CLOCK, NAME, START_NAME, Graph, calc, if_positive, level, when, words
from pymacro102._look import BLUE, GAP, INK, SHIFT, axis
from pymacro102._say import first_of, is_at, minus, tenth
from pymacro102._steps import Steps, both, change, instead, moves, points
from pymacro102._words import show
from pymacro102.models._make import Book, bar, dated
from pymacro102.models.asadsteps import below_zero, shock_steps
from pymacro102.models.shortrun import (
    FAR,
    GAP_NAME,
    TOO_FAR,
    ZERO,
    Lasting,
    at_ends,
    ends_of,
    far_away,
    room,
    standing,
    two_rates,
)
from pymacro102.models.shortrundata import (
    as_ad_beside_data,
    first_of_years,
    inflation_before,
    record,
    spiral_beside_data,
    stuck_from,
    year_one,
)

DOTS = {"mode": "lines+markers", "marker": {"size": 7}}
LONG = 60  # more years than any shock of these models lasts


class Other:
    """The other economy of a comparison, or the one before a change, asked for its numbers like a drawing."""

    def __init__(self, d: Drawing):
        self._d = d

    def now(self, source: str, **more) -> dict:
        return self._d.start(source, **more)

    def years(self, n: object, source: str, **more) -> dict:
        return self._d.years(n, source, start=True, **more)


class ASAD(Lasting):
    """Aggregate demand and aggregate supply: a shock, and the way back to the steady state."""

    function = "as_ad"
    lasts = "years of a"
    keywords = ("o", "a", "f", "years of a", "π_bar", "credibility", "m", "ν", "b", "r_bar", "past π")
    arguments = {"π_bar": "pi_bar", "ν": "nu", "past π": "pi_start", "years of a": "years"}
    also = {"nu": "ν", "pi_bar": "π_bar", "past pi": "past π"}
    optional = {"f": 0.0, "credibility": 0.0}
    example = "Y_tilde = a − b m (π − π_bar)"
    positive = ("b", "ν")
    waits = {"years of a": "a"}
    whole = ("years of a",)
    limits = {
        "years of a": (1, 20, "It is a number of years from 1 to 20."),
        "f": (0, 20, "It is the premium for risk that banks add to the rate of the central bank, so it is zero or more."),
        "credibility": (0, 1, "It is the weight of the inflation target in the inflation that people expect, so it is between zero and one."),
    }
    meaning = {
        "o": "inflation shock in year 1 (points)",
        "a": "aggregate demand shock from year 1 (percent)",
        "f": "risk premium from year 1, the financial friction (percent)",
        "years of a": "years that the demand shock and the risk premium last",
        "π_bar": "inflation target (percent)",
        "credibility": "weight of the inflation target in expected inflation",
        "m": "response of the central bank to inflation",
        "ν": "sensitivity of inflation to short-run output",
        "b": "sensitivity of output to the interest rate",
        "r_bar": "marginal product of capital (percent)",
        "past π": "inflation of last year (percent)",
        "Y_tilde": "short-run output (percent)",
        "π_e": "expected inflation (percent)",
        "π": "inflation (percent)",
        "R": "real interest rate of the central bank (percent)",
        "R_ff": "real interest rate of the central bank (percent)",
        "i": "nominal interest rate of the central bank (percent)",
        "share": "share of the inflation gap that is left after a year",
        "sacrifice": "sacrifice ratio, output lost for each point by which inflation falls (percent)",
    }
    shown = {
        "o": bar("o"), "a": bar("a"), "f": bar("f"), "years of a": ("T", "T"), "π_bar": bar("π"), "m": bar("m"), "ν": bar("ν"), "b": bar("b"), "r_bar": bar("r"),
        "past π": (r"\pi_{t-1}", "π<sub>t−1</sub>"), "π": (r"\pi_t", "π<sub>t</sub>"), "π_e": (r"\pi^e_t", "π<sub>t</sub><sup>e</sup>"), "credibility": (r"\text{credibility}", "credibility"), "Y_tilde": GAP_NAME, "R": dated("R"), "R_ff": ("R^{ff}_t", "R<sub>t</sub><sup>ff</sup>"), "i": dated("i"), "share": (r"\lambda", "λ"),
        "sacrifice": (r"\text{sacrifice ratio}", "sacrifice ratio"),
    }  # fmt: skip
    axes = (("o", "π"), ("a", "Y_tilde"), ("f", "Y_tilde"), ("m", "Y_tilde"), ("m", "share"))
    reach = {"o": (-4.0, 4.0), "a": (-6.0, 6.0), "f": (0.0, 8.0), "years of a": (1.0, 12.0), "π_bar": (0.0, 8.0), "credibility": (0.0, 1.0), "m": (0.0, 2.5), "ν": (0.1, 1.5), "b": (0.5, 4.0), "r_bar": (0.0, 6.0), "past π": (0.0, 10.0)}
    graphs = {"diagram": "_draw_diagram", "path": "_draw_path", "loop": "_draw_loop", "interest rate": "_draw_rate", "aggregate demand": "_draw_demand"}
    called = "as_ad"
    real_letters = ("past π",)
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
        demand, rates = "Y_tilde = a − b m (π − π_bar)", ["R = r_bar + m (π − π_bar)", "i = R + π"]
        if "f" in letters:  # R is the rate that firms pay, as in the IS/MP diagram and in the book
            demand, rates = "Y_tilde = a − b f − b m (π − π_bar)", ["R_ff = r_bar + m (π − π_bar)", "R = R_ff + f", "i = R_ff + π"]
        if "credibility" in letters:  # people also believe the target, and not only the inflation of last year
            return [demand, "π_e = credibility × π_bar + (1 − credibility) × past π", "π = π_e + ν Y_tilde + o", *rates, "share = (1 − credibility) / (1 + b m ν)"]
        return [demand, "π = past π + ν Y_tilde + o", *rates, "share = 1 / (1 + b m ν)", "sacrifice = 1 / ν"]  # fmt: skip

    def _read(self, text: str) -> None:
        super()._read(text)
        two_rates(self)
        if "f" in self._numbers:  # the number of years also counts for the risk premium, so it does not wait for a
            self.waits = {}

    def _solve(self) -> None:
        """The AD curve has to be steeper than the AS curve when a central bank answers inflation with a lower real rate."""
        have = self._numbers
        b = have.get("b", have.get("b_i", 0) + have.get("b_nx", 0))
        if "m" in have and have.get("ν", 0) > 0 and b > 0 and have["m"] < 0 and 1 + b * have["m"] * have["ν"] < 1e-9:
            raise ValueError(
                f"m (response of the central bank to inflation) cannot be {show(have['m'])} here. It has to be larger than -1 / (b nu) = {show(-1 / (b * have['ν']))}. "
                "With so negative a response, higher inflation raises demand so much that the AD curve is not steeper than the AS curve, and the model has no sensible equilibrium."
            )
        super()._solve()

    def _library(self):
        """The equations of a student get the same calm year 0 as the short form, so that the graph shows what a shock changes."""
        made = super()._library()
        if made is not None and self._before is None:
            made._before = self._fast(self._numbers)._before
            if made._before is not None:
                made._before.years, made._before.place = made.years, made.place
        return made

    def _plan(self) -> dict:
        """Year 0 is the calm year before anything changes: inflation is on the target that the central bank had then."""
        last = "years of a" if "years of a" in self._numbers else 1
        old = "past π" if "past π" in self._numbers else (self._before or self)._numbers.get("π_bar", 0.0)
        some = {"first": 1, "last": last, "rest": 0.0}
        plan = {"π_bar": {"first": 1, "last": ALWAYS, "rest": old}, "a": some, "f": some, "o": {"first": 1, "last": 1, "rest": 0.0}}
        return {i: p for i, p in plan.items() if i in self._numbers}

    # Graphs --------------------------------------------------------------------------------------

    def _draw_data(self) -> Graph:
        return as_ad_beside_data(self)

    def _drawn(self, year: int | None = None) -> tuple[Drawing, list[str]]:
        d = Drawing(self, plan=self._plan(), year=year)
        letters = [i for i in self.keywords if i in self._numbers and i not in ("r_bar", "past π")]
        d.shift = letters
        return d, letters

    def _total(self, d: Drawing | Other) -> object:
        """Short-run output of all years together: the cost of a disinflation, or of a shock."""
        # each point of output moves inflation by ν, and in the end inflation is on target. Without an answer, output is away from potential only during the shock.
        added = calc("sum", d.years(LONG, "Y_tilde", first=1))
        total = if_positive(calc("-", d.now("m"), 1e-9), calc("/", calc("-", calc("-", d.now("π_bar"), d.now("past π")), d.now("o")), d.now("ν")), added)
        if "credibility" in self._numbers:  # expectations bring inflation to the target too, without any loss of output
            total = added
        size, under = calc("size", total), below_zero(d, self.years)[0]
        most = calc("max", calc("size", d.years(self.years, "Y_tilde")))
        much = if_positive(calc("-", size, 0.05), tenth(size), size)
        return if_positive(
            calc("least", calc("-", size, 5e-3), calc("+", d.now("m"), 1e-9)),
            if_positive(
                under, words("If the nominal rate could fall below zero, the economy would ", if_positive(total, "gain ", "lose "), much, " percent of the potential output of one year in all years together."),
                words("All years together, the economy ", if_positive(total, "gains ", "loses "), much, " percent of the potential output of one year."),
            ),
            if_positive(calc("least", calc("-", most, 0.01), calc("+", d.now("m"), 1e-9)), if_positive(
                under, "If the nominal rate could fall below zero, the gains and the losses of short-run output in all years together would add up to zero.",
                "All years together, the gains and the losses of short-run output add up to zero: the boom and the recession cancel out.",
            ), ""),
        )  # fmt: skip

    def _never(self, d: Drawing | Other) -> object:
        """A central bank that does not react leaves inflation where the shock has put it."""
        away = calc("-", -1e-9, d.now("m"))
        if "credibility" in self._numbers:  # with enough trust in the target, inflation comes back also then
            away = both(away, calc("-", d.now("share"), 1 + 1e-9))
        last = d.now("π", year=self.years)
        far = calc("size", calc("-", last, d.now("π_bar")))
        ever = calc("max", calc("size", calc("-", d.years(self.years, "π", first=1), d.now("π_bar"))))  # the last years can be too large for a number
        return first_of(
            (minus(d.now("1 + b m ν")), "With so negative an m, higher inflation raises demand so much that the AD curve is not steeper than the AS curve. The model has no sensible equilibrium for these numbers."),
            (is_at(d.now("1 + b m ν"), 0), "With this m, the AD curve and the AS curve have the same slope. The model has no equilibrium for these numbers."),
            (both(away, calc("-", ever, 5e-4)), "The central bank breaks the Taylor principle: with m below zero, the real interest rate falls when inflation rises, so inflation moves away from its target, faster and faster."),
            (away, "The central bank breaks the Taylor principle: with m below zero, the real interest rate falls when inflation rises. Any small shock would now move inflation away from its target, faster and faster."),
            (calc("-", far, 0.05), words(f"After {self.years} years, inflation is still ", tenth(last), " percent, and the target is ", d.now("π_bar"), " percent.")),
        )  # fmt: skip

    def _below(self, d: Drawing | Other, graph: str = ' See .plot("interest rate").') -> object:
        """The rule can ask for a nominal rate below zero, and no central bank can do that."""
        under, many, lowest = below_zero(d, self.years)
        return if_positive(under, words("The rule asks for a nominal interest rate below zero in ", many, ", down to ", tenth(lowest), " percent. At the zero lower bound, the central bank cannot follow its rule.", graph), "")

    def _question(self, d: Drawing) -> object:
        """The first question, for an economy in which nothing moved yet."""
        fall = d.now("past π − π_bar")
        calm = calc("-", 1e-9, calc("+", calc("size", d.now("o")), calc("size", d.now(self.demand or ("a − b f" if "f" in d.now_numbers else "a")))))
        return first_of(
            (both(calm, calc("-", fall, 5e-4)), words("Inflation was ", d.now("past π"), " percent in year 0, and the target is ", d.now("π_bar"), " percent. What does the disinflation cost, and in which years?")),
            (both(calm, calc("-", minus(fall), 5e-4)), words("Inflation was ", d.now("past π"), " percent in year 0, and the target is ", d.now("π_bar"), " percent. Is output above or below potential on the way to the target?")),
            (calm, self.first_shock(d)),
            otherwise="Move m. What changes in year 1, and what changes in the years after?",
        )  # fmt: skip

    def first_shock(self, d: Drawing) -> object:
        return "Oil becomes expensive: move o to 2. How do inflation and output move in the years after?"

    def _noticed(self) -> list[str]:
        """Every number of these paths, also one without a slider."""
        return [i for i in self.keywords if i in self._numbers]

    def _story(self, d: Drawing, letters: list[str], year: object, name: tuple) -> dict:
        def year_1(one: Drawing | Other, *opening: object) -> dict:
            gap = one.now("Y_tilde", year=year)
            return words(*opening, "inflation is ", one.now("π", year=year), " percent, and ", _small(standing(gap)), ".", far_away(gap))

        tests = (self._total, self._never, self._below, *((self._made_with,) if self.true is not None else ()))
        if d.named:  # two economies: each one has a name, and its own sentences
            first, *rest = [text for one, who in ((d, NAME), (Other(d), START_NAME)) for text in (year_1(one, who, ": in year 1, "), *(f(one) for f in tests))]
            return d.story([], letters, self._question(d), [{"moved": "any", "text": text, "own": True} for text in rest], first)
        notes = [{"moved": self._noticed(), "text": f(d)} for f in tests]
        if self.true is None:
            return d.story([], letters, self._question(d), notes, year_1(d, *name))
        return d.story([], letters, self._question(d), notes, words(year_1(d, *name[:-1], name[-1].replace(",", " of the model,").replace(": ", " of the model: ")), year_one(self)))

    def _made_with(self, d: Drawing | Other, before: str = "") -> object:
        """What a student has to know when some numbers of the data depend on others."""
        return ""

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

    def _rates(self) -> list[tuple[str, str, str]]:
        """The lines of the graph of the interest rates: the letter, the color, and the name."""
        rows = [("i", INK, "nominal rate, i"), ("R", BLUE, "real rate, R")]
        if "f" in self._numbers:
            rows = [("i", INK, "nominal rate, i"), ("R_ff", BLUE, "real rate, R<sup>ff</sup>"), ("R", SHIFT, "real rate that firms pay, R")]
        return rows

    def _rates_name(self, d: Drawing) -> tuple[object, str]:
        """The title of this graph, and the name of its axis."""
        if "f" in self._numbers:
            return words("The interest rates of the central bank and of firms in ", d.place()), "Interest rate (percent)"
        return words("The interest rate of the central bank of ", d.place()), "Interest rate of the central bank (percent)"

    def _another_rate(self, d: Drawing) -> object:
        """A sentence about a rate that is not the one of the central bank."""
        if "f" not in self._numbers:
            return ""
        return if_positive(d.now("f"), words(" Banks add a risk premium of ", points(d.now("f")), ", so firms pay a real rate of ", d.now("R", year=1), " percent."), "")

    def _draw_rate(self) -> Graph:
        """The interest rate that the rule asks for in each year, and the zero lower bound."""
        friction = "f" in self._numbers
        self._need("interest rate", "i", "R", *(["R_ff"] if friction else []))
        d, letters = self._drawn()
        letters = [*letters, *(["r_bar"] if "r_bar" in d.now_numbers else [])]
        n = self.years
        years, d.timed = list(range(n + 1)), True
        ends = [-0.3, n + 0.3]
        rates, found = self._rates(), []
        for y, color, name in rates:
            new, old = d.years(n, y), d.years(n, y, start=True)
            d.old(years, old, new, color, f"year %{{x}}<br>{name}: %{{y:.3~g}} percent")
            d.line(years, new, color, f"year %{{x}}<br>{name}: %{{y:.3~g}} percent", **DOTS)
            found += [new, old]
        high = calc("most", calc("max", found[0]), 0)
        for one in found[2::2]:
            high = calc("most", high, calc("max", one))
        lowest = calc("least", calc("least", calc("min", found[0]), calc("min", found[2])), 0)
        share = 0.22 if len(rates) < 3 else 0.32  # the names of the lines need this part of the height above the lines
        top = level(6, calc("most", calc("*", high, 1.35 if len(rates) < 3 else 1.5), calc("+", high, calc("*", calc("+", high, calc("size", lowest)), share))))
        low = calc("*", level(1, calc("*", calc("size", lowest), 1.2)), -1)
        d.data.append({"type": "scatter", "mode": "lines", "hoverinfo": "skip", "x": [ends[0], ends[1], ends[1], ends[0]], "y": [0, 0, low, low], "fill": "toself", "fillcolor": "rgba(120,120,120,0.16)", "line": {"width": 0}})
        d.note(ends[1], low, "below the zero lower bound", GAP, xanchor="right", yanchor="bottom", xshift=-5, yshift=3)
        for k, (_, color, text) in enumerate(rates):
            d.note(ends[1], top, text, color, xanchor="right", yanchor="top", yshift=-3 - 18 * k)
        d.layout["xaxis"] = axis("Year", range=ends, zeroline=False)
        d.layout["yaxis"] = axis(self._rates_name(d)[1], range=[low, top], **ZERO)
        d.layout["margin"] |= {"r": 20}
        one, react = calc("+", 1, d.now("m")), d.now("m")
        first = words("In year 1, the rule asks for a real rate of ", d.now("R_ff" if friction else "R", year=1), " percent. With inflation at ", d.now("π", year=1), " percent, this is a nominal rate of ", d.now("i", year=1), " percent.", self._another_rate(d),
                      when(["m"], if_positive(calc("-", react, 1e-9), words(" For each point of inflation, the central bank moves the nominal rate by ", one, " points. This is more than one for one, so the real rate rises too: the Taylor principle."), " The central bank moves the nominal rate by no more than inflation, so the real rate does not rise: it breaks the Taylor principle."), ""))  # fmt: skip
        still = "Give the central bank a large fall in demand: move a down by 4 points. Can it still follow its rule?"
        d.source = "Here the nominal rate is the real rate plus the inflation of the same year, as in Chapter 13. In the deflationary spiral of Chapter 14, people expect the inflation of last year, so the real rate is the nominal rate minus the inflation of last year."
        notes = [{"moved": self._noticed(), "text": self._below(d, "")}]
        return d.finish(self._rates_name(d)[0], d.story([], letters, still, notes, first), d.sliders(letters), [*(d.equation("R_ff") if friction else []), *d.equation("R"), *d.equation("i")])  # fmt: skip


    def _draw_demand(self) -> Graph:
        """The AD curve alone, with inflation as a number that moves the economy along it: Figures 13.1 and 13.2."""
        def one(m: ASAD) -> DemandCurve:
            return DemandCurve.make(self.name, **{i: m._values[i] for i in DemandCurve.keywords if i in m._values})

        made = one(self)
        made.place, made._before = self.place, self._before and one(self._before)
        return made._draw_curve()


class DemandCurve(Book):
    """The AD curve of one year. Inflation is given here, and the AS curve decides it in the whole model."""

    keywords = ("π", "a", "f", "π_bar", "m", "b", "r_bar")
    arguments = {"π": "pi", "π_bar": "pi_bar"}
    optional = {"f": 0.0}
    positive = ("b",)
    limits = {"f": ASAD.limits["f"]}
    meaning = {i: ASAD.meaning[i] for i in ("π", "π_bar", "m", "b", "r_bar", "Y_tilde", "R")} | {"a": "aggregate demand shock (percent)", "f": "risk premium, the financial friction (percent)", "answer": "rise of the real interest rate (points)"}
    shown = ASAD.shown
    axes = (("π", "Y_tilde"),)
    reach = {"π": (0.0, 6.0)} | {i: ASAD.reach[i] for i in ("a", "f", "π_bar", "m", "b")}
    main = "Y_tilde"

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        return [f"Y_tilde = a{' − b f' if 'f' in letters else ''} − b m (π − π_bar)", "answer = m (π − π_bar)", "R = r_bar + answer"]

    def _draw_curve(self) -> Graph:
        d = Drawing(self)
        ends = ends_of(d, "π", -1, 6)
        rate = d.now("answer")
        chain = words(
            "Inflation is ", d.now("π"), " percent, and the target is ", d.now("π_bar"), " percent. So the central bank sets the real interest rate ",
            if_positive(calc("-", calc("size", rate), 5e-4), words(calc("size", rate), if_positive(rate, " points above", " points below"), " the marginal product of capital of "), "at the marginal product of capital, "), d.now("r_bar"), " percent, and ", _small(standing(d.now("Y_tilde"))), ".",
        )  # fmt: skip
        deaf = calc("-", 1e-9, d.now("m"))
        made = d.curve(
            "π", "Y_tilde", flip=True, ends=ends, height=room(at_ends(d, "Y_tilde", "π", ends), -4, 4), title=words("The aggregate demand curve of ", d.place()),
            still="Inflation rises: move pi up by 1 point. Does the curve move, or only the point?",
            reasons={
                "π": ("Inflation is higher", "Inflation is lower", if_positive(deaf, "The central bank does not react to inflation (m = 0), so output stays.", "The central bank answers with a higher real interest rate, so firms invest less."), if_positive(deaf, "The central bank does not react to inflation (m = 0), so output stays.", "The central bank answers with a lower real interest rate, so firms invest more.")),
                "a": (*DEMAND_MOVES, "At the same inflation, output is higher.", "At the same inflation, output is lower."),
                "f": ("Banks add a larger risk premium to every loan", "Banks add a smaller risk premium to every loan", "Firms pay more for their loans and invest less at every inflation.", "Firms pay less for their loans and invest more at every inflation."),
                "π_bar": ("The central bank accepts a higher inflation", "The central bank wants a lower inflation", "At the same inflation, it now sets a lower interest rate.", "At the same inflation, it now sets a higher interest rate."),
                "m": ("The central bank reacts more strongly to inflation", "The central bank reacts less strongly to inflation", "The curve turns around the point where inflation is on its target."),
                "b": ("Investment reacts more strongly to the interest rate", "Investment reacts less strongly to the interest rate", "The curve turns around the point where inflation is on its target."),
            },
        )  # fmt: skip
        picture = made._picture
        picture.story["first"] = when("any", "", chain)
        picture.story["notes"] = [*picture.story["notes"], {"moved": [i for i in self.keywords if i in d.now_numbers], "text": chain}]
        return made


DEMAND_MOVES = "Households, firms, the government, or foreigners want to buy more", "Households, firms, the government, or foreigners want to buy less"


def _small(text: dict) -> dict:
    from pymacro102.models.shortrun import _lower

    return _lower(text)


def as_ad(
    o: float = 0, a: float = 0, years: int = 1, f: float | None = None, pi_bar: float = 2, m: float = 0.5, nu: float = 1, b: float = 2, r_bar: float = 2,
    pi_start: float | None = None, credibility: float | None = None, name: str | None = None, country: str | None = None, start: int | None = None, end: int | None = None, data: object = None,
) -> ASAD:  # fmt: skip
    """The AS/AD framework of Chapter 13: short-run output and inflation, year by year.

    pm.as_ad().change(o=2).plot()                            an inflation shock: the AS curve shifts
    pm.as_ad().change(o=2).plot(steps=True)                  the same shock in small steps, and then year by year
    pm.as_ad(pi_bar=4).change(pi_bar=2).plot()               a disinflation: a lower target
    pm.as_ad(years=9).change(a=2).plot()                     a demand shock that lasts nine years
    pm.as_ad(b=1, m=1, nu=0.5, years=8).change(a=-2, f=4).plot()    a financial crisis (Chapter 14)
    pm.as_ad().change(o=2).plot("loop")                      one point for each year
    pm.as_ad().change(a=-4).plot("interest rate")            the policy rule and the zero lower bound
    pm.as_ad(pi_bar=4, credibility=1).change(pi_bar=2).plot()    a disinflation without a recession, because people believe the new target
    pm.as_ad().change(o=2).plot("aggregate demand")          the AD curve alone: higher inflation is a movement along it
    pm.phillips_curve(nu=1).plot()                           the AS curve alone is the Phillips curve

    With true data:

    usa = pm.as_ad(country="United States", start=1979, end=1986)    the model starts from the inflation of 1978
    usa.plot("data")                                         the loop of the model beside the one of the data
    usa.change(o=3).plot("data")                             the same with an inflation shock in 1979
    usa.sources()                                            where each number comes from

    All rates and short-run output are in percent: 2 is 2 percent.

    o: inflation shock in year 1, in points
    a: aggregate demand shock from year 1 on, in percent of potential output
    years: how many years the demand shock and the risk premium last
    f: risk premium of a financial crisis, the financial friction, from year 1 on. Without it, firms borrow at the rate of the central bank.
        With it, R is the real rate that firms pay, and R_ff is the real rate of the central bank, as in pm.is_mp.
    pi_bar: inflation target
    m: response of the central bank to inflation, in the policy rule R = r_bar + m (π − pi_bar). It has to be larger than -1 / (b nu).
    nu: sensitivity of inflation to short-run output, the slope of the AS curve
    b: sensitivity of output to the interest rate
    r_bar: marginal product of capital, which is also the real interest rate in the steady state
    pi_start: inflation in year 0. Without it, inflation starts at the target.
    credibility: how much people trust the inflation target, from 0 to 1. They expect an inflation of credibility × pi_bar +
        (1 − credibility) × the inflation of last year. Without it, they expect the inflation of last year.
    name: the name of the economy
    country: a real country, such as "Japan" or "JPN". Then the data set pi_start, the inflation of the year before `start`. All
        other numbers stay the ones of the book, or yours.
    start, end: the first and the last year of the data. Year 1 of the model is `start`. Without start, it is 2021, and without
        end, the data stop after eight years.
    data: your own table, with the columns year and inflation (percent). With output_gap (percent of potential output), your
        economy also has the graph "data".

    The graphs are "diagram", "path", "loop", "interest rate", and "aggregate demand", and with a country also "data".
    """
    if country is not None or data is not None or start is not None or end is not None:
        refuse(country, data, pi_start=pi_start)
        real = Real(country, start, end, data)
        real.need("inflation")
        real.first = first_of_years(real, "inflation", 2021)
        before = inflation_before(real, record(real), real.first)
        made = as_ad(o, a, years, f, pi_bar, m, nu, b, r_bar, before, credibility, name or real.country)
        return real.tell(made, {"past π": before})
    name = name or "Islandia"
    numbers = {"o": 0.0, "a": 0.0, "f": f and 0.0, "years of a": years, "π_bar": pi_bar, "credibility": credibility, "m": m, "ν": nu, "b": b, "r_bar": r_bar, "past π": pi_bar if pi_start is None else pi_start}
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

    function = "deflationary_spiral"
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
    called = "deflationary_spiral"
    real_letters = ("i_bar", "past π")
    path_graph = "path"
    shape = "line"
    speak = "level"
    main = "Y_tilde"
    years = 3
    first_year = 1
    when = 1

    def _read(self, text: str) -> None:
        super()._read(text)
        two_rates(self)

    def _draw_data(self) -> Graph:
        return spiral_beside_data(self)

    def _simulate_years(self, years: int, shocks: dict):
        found = super()._simulate_years(years, shocks)
        rows = [i for i in ("Y_tilde", "π") if i in found.data]
        if rows and float(found.data[rows].abs().max().max()) > FAR:
            found._more["note"] = " ".join(i for i in (found._more["note"], TOO_FAR) if i)
        return found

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
        paid = "the real interest rate that firms pay" if "f" in d.now_numbers else "the real interest rate"

        def told(of, *opening: object) -> dict:
            """What one economy does. `of` is d.now, or d.start for the other economy of a comparison."""
            gap, one = of("Y_tilde"), Other(d) if of == d.start else d
            calm = calc("-", 1e-6, calc("size", gap))
            far = calc("most", *(calc("max", calc("size", one.years(n, y))) for y in ("Y_tilde", "π")))
            why = if_positive(gap, " Inflation rises, and the nominal rate does not move, so the real rate falls and the boom becomes larger", " Inflation falls, and the nominal rate does not move, so the real rate rises and the recession becomes deeper")
            return words(*opening, "n year 1 of the model, " if self.true is not None else "n year 1, ", f"{paid} is ", of("R"), " percent, and ", _small(standing(gap)), ".", if_positive(
                calm, " Inflation does not change, so the economy stays here. But any small shock would move it away.",
                words(why, ": each year, the output gap is ", of("factor"), " times as large. In year 2, it is ", of("Y_tilde", year=1), " percent, and in year 3, ", of("Y_tilde", year=2), " percent."),
            ), if_positive(calc("-", far, FAR), " " + TOO_FAR, ""))  # fmt: skip

        first = words(told(d.now, "I"), year_one(self)) if self.true is not None else told(d.now, "I")
        if d.named:
            first = words(told(d.now, NAME, ": i"), " ", told(d.start, START_NAME, ": i"))
        reasons = {
            "i_bar": ("The nominal interest rate is stuck at a higher level", "The nominal interest rate is stuck at a lower level"), "a": ("Spending is higher at every interest rate", "Spending is lower at every interest rate"),
            "f": ("Banks add a larger risk premium to every loan", "Banks add a smaller risk premium"), "b": ("Investment reacts more strongly to the interest rate", "Investment reacts less strongly to the interest rate"),
            "ν": ("Prices react more strongly to short-run output", "Prices react less strongly to short-run output"), "r_bar": ("The marginal product of capital is higher", "The marginal product of capital is lower"), "past π": ("Inflation was higher last year", "Inflation was lower last year"),
        }  # fmt: skip
        s = Steps(d, ())
        s.start("Start", words(f"In year 1, {paid} is ", d.start("R"), " percent, short-run output is ", d.start("Y_tilde"), " percent, and inflation is ", d.start("π"), " percent."))
        for i in letters:
            s.round([i])
            why = words(moves(d, i, words(reasons[i][0], ": ", change(d, i), ". "), words(reasons[i][1], ": ", change(d, i), ". ")))
            for t in (0, 1, 2):
                was, now = (tuple(f(y, year=t) for y in ("R", "Y_tilde", "π")) for f in (d.start, d.now))
                with s.drawn():
                    d.arrow([t + 1] * 2, [was[1], now[1]], GAP, 1, "2")
                numbers = words(instead(f"In year {t + 1}, {paid}", was[0], now[0], " percent"), ". ", instead("Short-run output", was[1], now[1], " percent"), ". ", instead("Inflation", was[2], now[2], " percent"), ".")
                before = why if not t else words("The nominal rate stays, but people expect the inflation of last year, ", d.now("past π", year=t), " percent. ")
                s.step("plain", f"Year {t + 1}", words(before, numbers), again="Now the next change." if not t else None)
        s.finish()
        # the nominal rate that brings output to potential in year 1. Below zero, no central bank can set it.
        need = d.now("r_bar + past π + a / b − f" if "f" in d.now_numbers else "r_bar + past π + a / b")
        still = first_of(
            (calc("-", 1e-6, calc("size", d.now("Y_tilde"))), "Raise i_bar by 3 points, and then lower a by 3 points. Why does the recession become deeper every year?"),
            (calc("-", need, -1e-9), "Which value of i_bar would stop this in year 1? Move it and see."),
            otherwise="Can a lower i_bar alone stop this in year 1? If not, which other slider can?",
        )
        return d.finish(words("A stuck interest rate in ", d.place()), d.story([], letters, still, [], first), d.sliders(letters), [*d.equation("R"), *d.equation("Y_tilde"), *d.equation("π"), *d.equation("factor")])  # fmt: skip


class SpiralBelowZero(Spiral):
    """The same model for a year in which the short-term rate was a little below zero, as in the euro area from 2015 to 2021."""

    limits = Spiral.limits | {"i_bar": (-2, None, "Some central banks have set a rate a little below zero, but not below minus 2 percent, because people would hold cash.")}


def deflationary_spiral(
    i_bar: float = Usual(2), a: float = 0, b: float = 1, nu: float = 0.5, r_bar: float = 2, pi_start: float = Usual(0), f: float | None = None, name: str | None = None,
    country: str | None = None, start: int | None = None, end: int | None = None, data: object = None,
) -> Spiral:  # fmt: skip
    """The deflationary spiral of Chapter 14: the nominal interest rate is stuck, so falling inflation raises the real interest rate.

    pm.deflationary_spiral().change(i_bar=5, a=-3).plot()        the Great Depression of 1929
    pm.deflationary_spiral(i_bar=0, pi_start=2).change(a=-2, f=4).plot()    the zero lower bound with a financial crisis
    pm.deflationary_spiral(i_bar=5, a=-3).table(years=5)

    With true data:

    japan = pm.deflationary_spiral(country="Japan", start=1998, end=2003)    the interest rate of 1998, and the inflation of 1997
    japan.change(a=-5).plot("data")                              the model beside inflation and output in the data
    japan.sources()                                              where each number comes from
    pm.deflationary_spiral(country="United States", start=1931, end=1933).plot("data")    the Great Depression

    All rates and short-run output are in percent: 5 is 5 percent.

    i_bar: nominal interest rate, which does not move. It cannot be below zero.
    a: aggregate demand shock, in percent of potential output
    b: sensitivity of output to the interest rate
    nu: sensitivity of inflation to short-run output
    r_bar: marginal product of capital
    pi_start: inflation in the year before year 1. It is the inflation that people expect for year 1.
    f: risk premium of a financial crisis. Without it, firms borrow at the rate of the central bank.
    name: the name of the economy
    country: a real country, such as "Japan" or "JPN". Then the data set i_bar, the short-term interest rate of the first year, and
        pi_start, the inflation of the year before. The United States before 1960 have no such interest rate in the data, so
        i_bar stays the one of the book, or yours. Their inflation is then the one of the GDP deflator, and their short-run
        output before 1949 is only a rough estimate of the book.
    start, end: the first and the last year of the data. Without start, the first year since 1990 with an interest rate below 1
        percent. Without end, five more years.
    data: your own table, with the columns year, short_rate, and inflation (percent). With output_gap (percent of potential
        output), your economy also has the graph "data".

    The graphs are "path", and with a country also "data".
    """
    if country is not None or data is not None or start is not None or end is not None:
        real = Real(country, start, end, data)
        real.need("short_rate", "inflation")
        known = record(real)
        real.first = stuck_from(real, known)
        facts = {"i_bar": None, "past π": inflation_before(real, known, real.first)}
        rate = known.t.i.get(real.first)
        if rate is not None and rate == rate:
            facts["i_bar"] = real.fact(rate, f"the short-term interest rate of {real.first}, the first year of the model", [real.first], "short_rate")
        refuse(country, data, **({} if facts["i_bar"] is None else {"i_bar": i_bar}), pi_start=pi_start)
        numbers = {"i_bar": facts["i_bar"] if facts["i_bar"] is not None else i_bar, "a": a, "b": b, "ν": nu, "r_bar": r_bar, "past π": facts["past π"], "f": f}
        kind = SpiralBelowZero if numbers["i_bar"] < 0 else Spiral
        return real.tell(kind.make(name or real.country, **numbers), facts)
    return Spiral.make(name or "Islandia", **{"i_bar": i_bar, "a": a, "b": b, "ν": nu, "r_bar": r_bar, "past π": pi_start, "f": f})


__all__ = ["ASAD", "Spiral", "as_ad", "deflationary_spiral"]
