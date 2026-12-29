"""The Solow growth model of Chapter 5: capital accumulation, the steady state, and transition dynamics."""

from __future__ import annotations

import copy
import re

from pymacro102 import _equations as eq
from pymacro102._draw import Drawing
from pymacro102._facts import Real, Usual, refuse
from pymacro102._live import CLOCK, START_NAME, THE_NAME, Graph, calc, if_positive, level, when, words
from pymacro102._look import BLUE, GAP, GRAY, GUESS, INK, axis
from pymacro102._model import Model, Result
from pymacro102._say import goes, tenth
from pymacro102._steps import both, differ
from pymacro102.models._make import fast, plus_and_minus
from pymacro102.models.solowdata import capital_output_graph, convergence_graph, income_graph, investment_graph
from pymacro102.models.solowsteps import (
    golden_rule_steps,
    growth_reasons,
    output_steps,
    solow_steps,
    transition_steps,
)
from pymacro102.models.truedata import not_used, with_note

BASIC = [
    "y = A k^(1/3)",
    "c = (1 − s) × y",
    "Δk = s y − d k",
    "g_k = Δk / k",
    "k* = (s A / d)^(3/2)",
    "y* = (s / d)^(1/2) × A^(3/2)",
    "c* = (1 − s) × y*",
    "KY* = s / d",
    "r* = 1/3 × d / s",
]
WITH_POPULATION = [
    "y = A k^(1/3)",
    "c = (1 − s) × y",
    "Δk = s y − (n + d) k",
    "g_k = Δk / k",
    "k* = (s A / (n + d))^(3/2)",
    "y* = A^(3/2) × (s / (n + d))^(1/2)",
    "c* = (1 − s) × y*",
    "KY* = s / (n + d)",
    "r* = 1/3 × (n + d) / s",
    "g_Y* = n",
]
PER_PERSON = "change in capital per person"  # with population growth, this is not net investment: new people need capital too
GOLDEN = 1 / 3  # the exponent of capital is the investment rate with the highest consumption in the steady state


class Solow(Model):
    """Capital that people build with their investment, and capital that depreciates."""

    function = "solow"
    book_for_real = {"d": 0.05}  # the rate with which the book estimates the capital of real countries
    keywords = ("s", "d", "A", "n", "k")
    arguments = {"k": "k0"}
    also = {"k0": "k", "k_0": "k"}
    example = "Δk = s y − d k"
    positive = ("s", "d", "A", "k")
    parts = ("s", "d")
    limits = {"n": (-0.05, 0.5, "It is the growth rate of the population as a fraction, so 2 percent is n=0.02.")}
    meaning = {
        "s": "investment rate",
        "d": "depreciation rate",
        "A": "productivity",
        "n": "population growth rate",
        "k": "capital per person",
        "y": "output per person",
        "c": "consumption per person",
        "Δk": "net investment, the change in capital per person",
        "g_k": "growth rate of capital per person",
        "k*": "capital per person in the steady state",
        "y*": "output per person in the steady state",
        "c*": "consumption per person in the steady state",
        "KY*": "capital-output ratio in the steady state",
        "r*": "real interest rate in the steady state: marginal product of capital, before depreciation",
        "g_Y*": "growth rate of total GDP in the steady state",
    }
    shown = {
        "s": (r"\bar{s}", "s̄"),
        "d": (r"\bar{d}", "d̄"),
        "A": (r"\bar{A}", "Ā"),
        "n": (r"\bar{n}", "n̄"),
        "k": ("k_t", "k<sub>t</sub>"),
        "y": ("y_t", "y<sub>t</sub>"),
        "c": ("c_t", "c<sub>t</sub>"),
        "Δk": (r"\Delta k_{t+1}", "Δk<sub>t+1</sub>"),
        "g_k": ("g_{k,t}", "g<sub>k,t</sub>"),
        "KY*": (r"\frac{K^*}{Y^*}", "K*/Y*"),
        "g_Y*": ("g_Y^*", "g<sub>Y</sub>*"),
    }
    starts = {"k": (r"\bar{k}_0", "k̄<sub>0</sub>")}
    axes = (("k", "y"), ("s", "y*"), ("s", "k*"), ("s", "c*"), ("k", "g_k"), ("s", "KY*"), ("s", "r*"))
    reach = {"s": (0.02, 0.9), "d": (0.02, 0.3), "A": (0.5, 2.0), "n": (0.0, 0.1), "k": 3.0}
    graphs = {
        "diagram": "_draw_diagram",
        "output": "_draw_output",
        "transition": "_draw_transition",
        "growth": "_draw_growth",
        "golden rule": "_draw_golden_rule",
        "data": "_draw_data",
        "capital output": "_draw_capital_output",
        "convergence": "_draw_convergence",
        "investment": "_draw_investment",
    }
    real_letters = ("s", "n")
    worlds = ("data", "capital output", "convergence", "investment")
    path_graph = "transition"
    lines_of = {"output": ("k*", "y*", "c*"), "growth": ("g_k", "k*"), "golden rule": ("y*", "c*")}  # a graph asks for them
    columns = ("c",)
    main = "y"
    years = 60
    when = "steady state"

    def _read(self, text: str) -> None:
        super()._read(text)
        self.rows = WITH_POPULATION if "n" in self._numbers else BASIC
        if "n" in self._numbers and self.meaning.get("Δk") == type(self).meaning["Δk"]:
            self.meaning["Δk"] = PER_PERSON

    def _solve(self) -> None:
        n, d = self._numbers.get("n", 0), self._numbers.get("d")
        if d is not None and n + d <= 0:
            raise ValueError("n + d has to be larger than zero. Without it, capital per person grows without a steady state.")
        super()._solve()

    # Population growth --------------------------------------------------------------------------

    def _with_population(self) -> Solow:
        """The same economy with the equations of population growth, and with n = 0."""
        if "n" in self._numbers or not self._as_taught():
            return self
        numbers = [f"{i} = {v!r}" for i, v in self._numbers.items() if i != "k"]
        made = type(self)("\n".join([*numbers, "n = 0", f"k = {self._numbers['k']!r}", *WITH_POPULATION]), self.name)
        made.place, made.years = self.place, self.years
        return made

    def change(self, *lines: str, name: str | None = None, **new):
        """A copy of the economy with other numbers or another equation. The first economy stays as it is.

        islandia.change(s=0.6)                a higher investment rate
        islandia.change(k0=4)                 an earthquake destroys half of the capital
        islandia.change(n=0.02)               population growth, with the equations of the extended model
        islandia.change("y = A k^(1/2)")      another equation

        The economy starts with the capital of before, so a change in s, d, A, or n starts a transition.
        """
        wants = "n" in new or any(isinstance(i, str) and re.match(r"\s*n\s*=", i) for i in lines)
        if wants and (more := self._with_population()) is not self:
            return more.change(*lines, name=name, **new)
        return super().change(*lines, name=name, **new)

    def compare(self, *others) -> Result:
        """Several economies side by side. For two of them, a sentence splits the income ratio as equation (7) does."""
        models = [self, *others]
        if all(isinstance(m, Solow) for m in models) and any("n" in m._numbers for m in models):
            models = [m._with_population() for m in models]
        first, *rest = models
        found = Model.compare(first, *rest)
        if len(rest) == 1 and isinstance(rest[0], Solow) and first._as_taught() and rest[0]._as_taught():
            found.text = first._ratio(rest[0])
        return found

    def _ratio(self, other: Solow) -> str:
        """y1*/y2* = (A1/A2)^(3/2) × (s1/s2)^(1/2), and the same for depreciation when it differs."""
        from pymacro102._words import show, the

        mine, theirs = (m._numbers["d"] + m._numbers.get("n", 0) for m in (self, other))
        a, s, d = (self["A"] / other["A"]) ** 1.5, (self["s"] / other["s"]) ** 0.5, (theirs / mine) ** 0.5
        parts = [f"{show(a)} from productivity", f"{show(s)} from the investment rate"]
        if abs(d - 1) > 1e-9:
            parts.append(f"{show(d)} from {'depreciation and population growth' if 'n' in self._numbers else 'the depreciation rate'}")
        joined = " × ".join(parts)
        one, two = (self.place, other.place) if self.place != other.place else ("the first economy", "the second one")
        return f"In the steady state, output per person of {the(one)} is {show(self['y*'] / other['y*'])} times that of {the(two)}: {joined}."

    # The steady state ---------------------------------------------------------------------------

    def _warning(self) -> str:
        """Another equation for output or for capital needs another k*, y*, and r*, because these lines do not follow by themselves."""
        if not {"k*", "Δk"} <= set(self._values) or "k" not in self._numbers:
            return ""
        try:
            there = self.change(k=self["k*"])
            left = there["Δk"]
        except (ValueError, ZeroDivisionError, OverflowError):
            return ""
        others = [i for i in ("y*", "r*") if i in self._values and "y" in self._values]
        if abs(left) > 0.01 * max(abs(self["k*"]) * self._numbers.get("d", 0.1), 1e-9):
            what = "capital per person is not constant" if "n" in self._numbers else "net investment is not zero"
            lines = " and ".join(["k*", *others]) if len(others) < 2 else "k*, y*, and r*"
            return f"But {what} at this k*, because k* comes from another equation. Write new lines for {lines}, or watch where the years lead."
        right = {"y*": there["y"] if "y" in self._values else 0.0}
        if "r*" in others:  # the marginal product of capital in the steady state
            k = self["k*"]
            high, low = (self.change(k=k * part)["y"] for part in (1.001, 0.999))
            right["r*"] = (high - low) / (0.002 * k)
        old = [i for i in others if abs(self[i] - right[i]) > 0.01 * abs(right[i])]
        if not old:
            return ""
        return f"But {' and '.join(old)} still belong{'' if len(old) > 1 else 's'} to another production function. Write {'new lines' if len(old) > 1 else 'a new line'} for {'them' if len(old) > 1 else 'it'} too."

    def solve(self) -> Result:
        result = super().solve()
        # a table has no Play button, so the task of the graph is left out
        result.text = re.sub(r"\s*(Press Play to follow the transition\. Then|This economy does not move\. Raise s, and then press Play:).*?forever\?", "", result.text)
        if (more := self._warning()) not in result.text:
            result.text = f"{result.text} {more}".strip()
        return result

    def _completed(self) -> Solow | None:
        """A typed economy with the lines that the student left out, when every line of the student is one of the book.

        So a short model has the same graphs and the same steps as pm.solow. The lines that it adds follow from the typed ones.
        """
        own = {x.name for x in self._lines if x.name and not x.is_number}
        if not {"y", "Δk"} <= own:
            return None
        more = [row for row in self.rows if row.partition(" = ")[0] not in own]
        before = self._before and self._before._completed()
        if not more or (self._before and before is None):
            return None
        made = copy.copy(self)
        try:
            made._read("\n".join([self._text(), *more]))
        except eq.EquationError:
            return None
        made._before = before
        return made if made._as_taught() else None

    def _plot(self, graph, x, y) -> Graph:
        graph = graph.replace("_", " ").replace("-", " ") if isinstance(graph, str) else graph
        if x is None and y is None and graph not in self.worlds:
            if graph in self.lines_of:
                self._need(graph, *self.lines_of[graph])
            if (whole := self._completed()) is not None:
                return whole._plot(graph, None, None)
        made = super()._plot(graph, x, y)
        if graph not in self.worlds and (more := self._warning()):
            story = made._picture.story
            still = words(story["still"], " ", more) if story["still"] else more
            told = {"moved": [i["letter"] for i in story["inputs"]], "text": more}
            made._picture.story = story | {"still": still, "notes": [*story["notes"], told]}
        return made

    def plot(self, graph=None, *args, **options) -> Graph:
        return super().plot(graph.replace("_", " ").replace("-", " ") if isinstance(graph, str) else graph, *args, **options)

    plot.__doc__ = Model.plot.__doc__

    def _loss(self, d: Drawing) -> tuple[str, str]:
        """The name of the line that takes capital away, and the words for what it takes."""
        change = next((x for x in self._lines if x.name == "Δk"), None)
        if "n" in d.now_numbers and (change is None or "n" in eq.letters_in(change.right)):
            return "(n̄ + d̄)k", "depreciation and population growth take away"
        return "depreciation", "depreciation takes away"

    def _steady(self, d: Drawing, letter: str, **more) -> dict:
        """The value to which the economy converges. Without a line for it, it is the value after many years."""
        if letter + "*" in d.names:
            return d.now(letter + "*", **more)
        if "k*" in d.names:  # the student wrote k* and not y*: output follows from k*
            return d.now(letter, at={"k": d.now("k*", **more)}, **more)
        return if_positive(self._converges(d, **more), d.now(letter, year=1500, **more), d.now(letter, year=0, **more))

    def _converges(self, d: Drawing, **more) -> dict | None:
        """Positive when capital stops changing after many years. With y = A k, it never does."""
        if "k*" in d.names:
            return None
        k, change = (d.now(i, year=1500, **more) for i in ("k", "Δk"))
        still = calc("-", calc("*", calc("most", calc("size", k), 1e-3), 1e-3), calc("size", change))
        return if_positive(self._lost(d, **more), -1, still)

    @staticmethod
    def _lost(d: Drawing, **more) -> dict:
        """Positive when nearly all capital is gone after many years, and the rest still falls. With y = A k, this can happen."""
        k, change, first = d.now("k", year=1500, **more), d.now("Δk", year=1500, **more), d.now("k", year=0, **more)
        falls = if_positive(calc("-", calc("*", first, 1e-12), k), 1, calc("-", calc("*", change, -1), calc("*", k, 1e-6)))
        return both(calc("-", calc("*", first, 0.01), k), falls)

    # The graphs ---------------------------------------------------------------------------------

    def _draw_diagram(self) -> Graph:
        """The Solow diagram beside output per person over the years: Figures 5.1, 5.4 to 5.7, and 5.11 to 5.13."""
        gain, loss = plus_and_minus(self, "Δk")
        d = Drawing(self, year=0)
        letters = d.needs("y", gain, loss)
        d.shift = [*letters, "equation"]
        new_rest, old_rest = self._steady(d, "k"), self._steady(d, "k", start=True)
        rests, rested = self._converges(d), self._converges(d, start=True)
        far_k = new_rest if rests is None else if_positive(rests, new_rest, d.now("k", year=self.years))
        shown, shown_old = ({} if i is None else {"visible": if_positive(i, True, False)} for i in (rests, rested))
        high = level(
            1.9 * max(d.value_of(old_rest), d.start_numbers["k"]), calc("*", calc("most", far_k, d.now("k")), 1.12)
        )
        d.timed = d.brief = True
        height, pairs = d.range([d.sweep("k", 0, high, i, start=True) for i in (gain, loss)], [d.sweep("k", 0, high, i) for i in (gain, loss)], 1.1), []  # fmt: skip
        line, takes = self._loss(d)
        for source, color, name in ((gain, BLUE, "investment"), (loss, INK, line)):
            hover = f"k = %{{x:.3~g}}<br>{name} = %{{y:.3~g}}"
            pairs.append(d.pair("", source, source, "k", (0, high), height[1], color, name, hover, pivot=high if color == BLUE else 0, straight=color == INK, even=False, rides=False))  # fmt: skip
        crowded = calc("-", new_rest, calc("*", high, 0.65))  # the names leave the place where the lines cross
        far, near = calc("*", high, if_positive(crowded, 0.4, 0.99)), calc("*", high, if_positive(crowded, 0.3, 0.8))
        with d.part("tags"):
            d.beside(pairs[0], far, calc("*", high, 0.99), 1)
            d.beside(pairs[1], near, calc("*", high, if_positive(crowded, 0.3, 0.99)), if_positive(crowded, -1, 1), if_positive(crowded, "left", "right"))
            # the key above the picture names the dashed lines, and a narrow panel has no room for their names
            d.layout["annotations"] = [a for a in d.layout["annotations"] if "of" not in a]
            if "n" in d.now_numbers and "d" in d.now_numbers:  # the gray line of Figure 5.11: depreciation alone
                there = if_positive(calc("-", calc("size", d.now("n")), 1e-9), True, False)
                d.line(d.sweep("k", 0, high, "k"), d.sweep("k", 0, high, "d k"), GRAY, "k = %{x:.3~g}<br>depreciation alone = %{y:.3~g}", width=1.6, dash="dot", visible=there)  # fmt: skip
        spot = d.now(loss, at={"k": new_rest})
        with d.part("was"):
            d.old_dot(old_rest, d.start(loss, at={"k": old_rest}), (new_rest, spot), symbol="square", hover=words("steady state: k* = ", old_rest), **shown_old)  # fmt: skip
        left = calc("-", new_rest, calc("*", high, 0.5))
        with d.part("rest"):
            d.line([new_rest] * 2, [0, spot], INK, width=1.4, dash="dot", **shown)
            d.mark(new_rest, spot, hover=words("steady state<br>k* = ", new_rest), **shown)
            named = words("k* = ", new_rest)
            d.note(
                new_rest, 0, named if rests is None else if_positive(rests, named, ""), yanchor="bottom", yshift=3,
                xanchor=if_positive(left, "right", "left"), xshift=if_positive(left, -4, 4),
            )  # fmt: skip
        at = {"year": CLOCK}
        with d.part("gap"):
            d.line(
                [d.now("k", **at)] * 2, [d.now(loss, **at), d.now(gain, **at)], GAP,
                words(f"{PER_PERSON if 'n' in d.now_numbers else 'net investment'}: Δk = ", d.now(f"{gain} − ({loss})", **at)), width=6,
            )  # fmt: skip
        with d.part("point"):
            d.dot(d.now("k", **at), d.now(gain, **at), color=INK, hover=words("year ", CLOCK, "<br>k = ", d.now("k", **at)))
        d.layout["xaxis"] = axis(d.axis("k"), range=[0, high])
        d.layout["yaxis"] = axis(f"Investment and {line}", range=height)
        d.time(["y"], self.years, panel="2", clock=True, rest=self._steady(d, "y"), rests=rests)
        d.two_panels()
        d.layout["margin"] = d.layout["margin"] | {"r": 20}
        if self._as_taught():
            solow_steps(d, *pairs, (old_rest, new_rest), (d.start("y*"), d.now("y*")), high, height[1], loss, takes)
        plus, minus = d.now(gain, **at), d.now(loss, **at)
        net = calc("-", plus, minus)
        close = calc("-", calc("*", minus, 0.004), calc("size", net))
        rest, what = ("Capital per person does not change", "The difference") if "n" in d.now_numbers else ("Net investment is zero", "Net investment")
        first = words(
            "Year ", CLOCK, ": investment adds ", plus, f" to capital per person, and {takes} ", minus, ". ",
            if_positive(close, f"{rest}: this is the steady state.", words(f"{what} is ", net, ", so capital per person ", if_positive(net, "grows.", "falls."))),
        )  # fmt: skip
        ends = self._steady(d, "y"), self._steady(d, "y", start=True)
        tell = [words(goes(d, "capital per person in the steady state", new_rest, old_rest), ", and ", goes(d, "output per person", *ends))]
        if rests is not None:
            never = words("the economy has no steady state, even after 1,500 years, because output ", if_positive(d.now("Δk", year=self.years), "keeps growing", "keeps falling"))  # fmt: skip
            again = words("the economy now has a steady state, with an output per person of ", ends[0])
            gone = "the economy loses all its capital in the end, and output per person converges to 0"
            tell = [if_positive(self._lost(d), gone, if_positive(rests, if_positive(rested, tell[0], again), never))]
        gains, loses = d.now(gain, year=0), d.now(loss, year=0)
        calm = calc("-", calc("*", loses, 0.004), calc("size", calc("-", gains, loses)))
        still = if_positive(
            calm, "This economy does not move. Raise s, and then press Play: does output per person grow forever?",
            "Press Play to follow the transition. Then raise s: does output per person grow forever?",
        )  # fmt: skip
        return d.finish(
            words("The Solow diagram of ", d.place()),
            d.story([], letters, still, [], first, tell),
            d.sliders(letters),
            [*d.equation("Δk"), *d.equation("k*")],
            f"investment = {self._html(gain)} &nbsp; and &nbsp; {'depreciation' if 'n' not in d.now_numbers else 'depreciation and population growth'} = {self._html(loss)}",
            clock={"last": self.years, "unit": "year", "pace": 160},
        )

    def _html(self, source: str) -> str:
        names = {x.name for x in self._lines if x.name}
        return eq.write(eq.Reader(eq.split(source.translate(eq.TYPED), ""), names, "").whole(), "html", None, self.shown)

    def _draw_output(self) -> Graph:
        """The Solow diagram with the output curve: Figure 5.2. Consumption is the gap between output and investment."""
        self._need("output", "k*", "y*", "c*")
        gain, loss = plus_and_minus(self, "Δk")
        d = Drawing(self)
        letters = [i for i in d.needs("y", gain, loss) if i != "k"]
        d.shift = [*letters, "equation"]
        new, old = {i: d.now(f"{i}*") for i in "kyc"}, {i: d.start(f"{i}*") for i in "kyc"}
        high = level(1.9 * d.value_of(old["k"]), calc("*", new["k"], 1.12))
        sources = ("y", gain, loss)
        height = d.range([d.sweep("k", 0, high, "y", start=True)], [d.sweep("k", 0, high, "y")], 1.12)
        line, _ = self._loss(d)
        across = d.sweep("k", 0, high, "k")
        for source, color, name in zip(sources, (GUESS, BLUE, INK), ("output", "investment", line), strict=True):
            was, now = d.sweep("k", 0, high, source, start=True), d.sweep("k", 0, high, source)
            d.old(across, was, now, color, visible=when(d.shift, True, False))
            d.line(across, now, color, f"k = %{{x:.3~g}}<br>{name} = %{{y:.3~g}}")
            d.note(high, d.now(source, at={"k": high}), name, color, xanchor="left", xshift=6)
        i_new, i_old = d.now(loss, at={"k": new["k"]}), d.start(loss, at={"k": old["k"]})
        d.old_dot(old["k"], old["y"], (new["k"], new["y"]), GUESS, words("k* = ", old["k"], "<br>y* = ", old["y"]))
        d.old_dot(old["k"], i_old, (new["k"], i_new), INK, words("k* = ", old["k"]), symbol="square")
        d.line([new["k"]] * 2, [0, i_new], INK, width=1.4, dash="dot")
        d.line([new["k"]] * 2, [i_new, new["y"]], GAP, words("consumption: c* = ", new["c"]), width=6)
        d.mark(new["k"], i_new, hover=words("steady state<br>k* = ", new["k"], "<br>investment = ", i_new))
        d.dot(new["k"], new["y"], words("y* = ", new["y"]), "top left", GUESS, words("k* = ", new["k"], "<br>y* = ", new["y"]))
        left = calc("-", new["k"], calc("*", high, 0.7))
        side = {"xanchor": if_positive(left, "right", "left"), "xshift": if_positive(left, -7, 7)}
        d.note(new["k"], calc("*", calc("+", i_new, new["y"]), 0.5), words("c* = ", new["c"]), GAP, **side)
        d.note(new["k"], 0, words("k* = ", new["k"]), INK, yanchor="bottom", yshift=3, **side)
        d.layout["xaxis"] = axis(d.axis("k"), range=[0, high])
        d.layout["yaxis"] = axis("Output and its uses, per person", range=height)
        d.layout["margin"]["r"] = 96
        if self._as_taught():
            output_steps(d)
        first = words("In the steady state, output per person is ", new["y"], ". Investment uses ", i_new, " of it, and people consume ", new["c"], ".")
        still = "Raise s step by step. Output rises, but does consumption also rise?"
        tell = [words(goes(d, "output per person in the steady state", new["y"], old["y"]), ", and ", goes(d, "consumption", new["c"], old["c"]))]
        return d.finish(
            words("The Solow diagram with output, ", d.place()),
            d.story([], letters, still, [], first, tell),
            d.sliders(letters),
            [*d.equation("k*"), *d.equation("y*"), *d.equation("c*")],
            f"consumption is the gap between output and investment: {self._html('c')} = {self._html('(1 − s) × y')}" if self._as_taught() else "",
        )

    def _draw_transition(self) -> Graph:
        """Output per person over the years: the right-hand panels of Figures 5.5, 5.7, and 5.13."""
        d = Drawing(self)
        if self._as_taught():
            transition_steps(d, self._steady(d, "y"), self._steady(d, "y", start=True), self.years, self._loss(d))
        y0, late = (d.now("y"), d.start("y")), (d.now("y", year=self.years), d.start("y", year=self.years))
        after = f", and after {self.years} years it is "
        if not d.named:
            tell = [words(goes(d, "output per person in year 0", *y0), after, late[0], if_positive(differ(*late, 5e-3), words(" instead of ", late[1]), ", as without the change"))]
        else:
            tell = [words(goes(d, "output per person in year 0", *y0), ", ", goes(d, f"and after {self.years} years it", *late))]

        def speed(of) -> dict:
            return tenth(calc("*", calc("-", calc("/", of("y", year=1), of("y")), 1), 100))

        def runs(of, whose: object, calm: object) -> dict:
            """What output per person does in the first year. `whose` stands behind it when two economies are in the graph."""
            rate = speed(of)
            grows = words("output per person", whose, if_positive(rate, " grows", " falls"), " by ", calc("size", rate), " percent")
            return if_positive(calc("-", calc("size", rate), 0.05), grows, calm)

        if d.named:
            both_run = [runs(of, words(" of ", who), words("output per person of ", who, " hardly changes")) for of, who in ((d.now, THE_NAME), (d.start, START_NAME))]
            first = words("In the first year, ", both_run[0], ", and ", both_run[1], ".")
        else:
            at_rest = differ(d.now("y"), self._steady(d, "y"), 1e-6)
            calm = if_positive(at_rest, "In the first year, output per person hardly changes.", "In year 0, output per person is in its steady state.") if "y*" in d.names else ""
            first = if_positive(calc("-", calc("size", speed(d.now)), 0.05), words("In the first year, ", runs(d.now, "", ""), "."), calm)
        made = d.path(
            "y", self.years, first=first, tell=tell, rest=self._steady(d, "y"), rests=self._converges(d), ratio="offer",
            still="Raise s, and then lower k0. Which change has a permanent effect?",
            room=d.twice_the_first("y", self.years),
        )  # fmt: skip
        made._picture.equations = [row for i in ("Δk", "y*") for row in d.equation(i)]
        return made

    def _draw_growth(self) -> Graph:
        """The principle of transition dynamics, equation (6): the growth rate of capital against capital."""
        self._need("growth", "g_k", "k*")
        d = Drawing(self)
        k0, rest = d.start_numbers["k"], d.now("k*")
        high = level(1.9 * max(d.value_of(d.start("k*")), k0), calc("*", calc("most", rest, d.now("k")), 1.12))
        low = calc("*", high, 0.03)
        lowest = calc("*", d.now("g_k", at={"k": high}), -1.25)
        first_rate = max(0.0, d.value_of(d.start("g_k")))
        height = [calc("*", level(0.06, lowest), -1), level(max(0.3, 1.3 * first_rate), calc("*", d.now("g_k"), 1.15))]
        made = d.curve(
            "k", "g_k", ends=(low, high), height=height, reasons=growth_reasons(d),
            title=words("Transition dynamics in ", d.place()),
            still="Move k0 away from the steady state. Where does capital per person grow fastest?",
        )  # fmt: skip
        note = Drawing(self)
        note.mark(rest, 0, hover=words("steady state<br>k* = ", rest, "<br>growth = 0"))
        note.note(rest, 0, words("k* = ", rest), INK, yanchor="top", yshift=-7)
        for t in note.data:
            for key in ("twin", "key", "long"):
                t.pop(key, None)
        made._picture.data += note.data
        made._picture.layout["annotations"] += note.layout["annotations"]
        made._picture.layout["yaxis"]["title"] = {"text": "Growth rate of capital per person", "standoff": 8}
        made._picture.layout["xaxis"]["range"] = [0, high]
        if self._as_taught():
            loss = "(n̄ + d̄)" if "n" in d.now_numbers else "d̄"
            size = "(⟦n⟧ + ⟦d⟧)" if "n" in d.now_numbers else "⟦d⟧"
            rule = f"g<sub>k,t</sub> = {loss} × [(k* / k<sub>t</sub>)<sup>2/3</sup> − 1]"
            made._picture.equations = [f"{rule} = {size} × [(⟦k*⟧ / ⟦k⟧)<sup>2/3</sup> − 1] = ⟦!g_k⟧", *d.equation("k*")]
            made._picture.subtitle = rule
        return made

    def _draw_golden_rule(self) -> Graph:
        """Output and consumption in the steady state for every investment rate."""
        self._need("golden rule", "y*", "c*")
        if "s" not in self._numbers:
            raise ValueError("This graph needs a number for the investment rate, such as s = 0.4.")
        d = Drawing(self)
        taught = self._as_taught()
        if taught:
            golden_rule_steps(d)
        made = d.curves("s", ["y*", "c*"], title=words("The golden rule in ", d.place()))
        picture = made._picture
        picture.equations = [row for i in ("y*", "c*") for row in d.equation(i)]
        picture.layout["yaxis"]["title"] = {"text": "Per person, in the steady state", "standoff": 8}
        picture.story["still"] = "Which investment rate gives the highest consumption per person in the steady state?"
        if taught:
            best = d.now("c*", at={"s": GOLDEN})
            note = Drawing(self)
            note.line([GOLDEN] * 2, [0, best], GAP, "", width=1.6, dash="dot")
            note.dot(GOLDEN, best, color=GAP, hover=words("golden rule: s = 1/3<br>c* = ", best), symbol="diamond")
            note.note(GOLDEN, 0, "golden rule: s = 1/3", GAP, yanchor="bottom", xanchor="left", xshift=5, yshift=3)
            for t in note.data:
                for key in ("twin", "key", "long"):
                    t.pop(key, None)
            picture.data += note.data
            picture.layout["annotations"] += note.layout["annotations"]
            more = calc("-", d.now("s"), GOLDEN)
            exact = calc("-", 5e-4, calc("size", more))  # 0.333 is 1/3
            near = calc("-", calc("*", best, 0.01), calc("-", best, d.now("c*")))  # rounded, both numbers can be the same
            lesson = if_positive(
                exact, "This is the golden rule: no other investment rate gives more consumption in the steady state.",
                if_positive(
                    near, words("This investment rate is a little ", if_positive(more, "above", "below"), " the golden rule of 1/3, so consumption is almost at its highest."),
                    if_positive(
                        more, words("This investment rate is above the golden rule of 1/3: with s = 1/3, consumption would be ", best, ", and it would also be higher during the transition."),
                        words("This investment rate is below the golden rule of 1/3: with s = 1/3, consumption would be ", best, " in the steady state, but lower at first."),
                    ),
                ),
            )  # fmt: skip
            picture.story["notes"] = [{"moved": ["s", "d", "A", "n"], "text": lesson}]
        return made

    def _draw_data(self, country: str | None = None) -> Graph:
        """The steady state of the model beside the income of real countries, with the same productivity everywhere."""
        return with_note(income_graph(country, self.true and self.true.real, self._numbers.get("d") if self.true else None), not_used(self, "d"))

    def _draw_capital_output(self, country: str = "South Korea") -> Graph:
        """The capital-output ratio of real countries, beside the prediction s/d: Figure 5.3."""
        return capital_output_graph(country)

    def _draw_convergence(self, country: str = "South Korea") -> Graph:
        """First income and later growth of real countries: Figures 5.8 and 5.9."""
        return convergence_graph(country)

    def _draw_investment(self, country: str | list[str] = "South Korea") -> Graph:
        """The investment rates of real countries over the years: Figure 5.10."""
        return investment_graph(country)


def solow(
    s: float = Usual(0.4), d: float = Usual(0.1), A: float = Usual(1), k0: float | None = None, n: float | None = None, name: str | None = None,
    country: str | None = None, start: int | None = None, end: int | None = None, data: object = None,
) -> Solow:  # fmt: skip
    """The Solow growth model of Chapter 5.

    pm.solow(k0=2.7).plot()                       the Solow diagram, with capital below its steady state
    pm.solow().change(s=0.6).plot()               a rise in the investment rate
    pm.solow().change(s=0.6).plot(steps=True)     the same change step by step, year after year
    pm.solow().change(k0=4).plot("transition")    an earthquake destroys half of the capital
    pm.solow(d=0.08, n=0.02).plot()               the model with population growth
    pm.solow().plot("convergence")                do poor countries catch up?

    With true data:

    bolivia = pm.solow(country="Bolivia")         investment and population growth of Bolivia, 1990 to 2023
    bolivia.plot()                                the Solow diagram with these numbers
    bolivia.plot("data")                          the steady state of the model beside the income in the data
    bolivia.sources()                             where each number comes from

    s: investment rate, the share of output that is invested, such as 0.4 for 40 percent
    d: depreciation rate, the share of capital that wears out each year. Without it: 0.1, and 0.05 for a real country,
        the rate with which the book estimates the capital of real countries.
    A: productivity
    k0: capital per person in year 0. Without it, the economy starts in its steady state.
    n: population growth rate, such as 0.02 for 2 percent a year. Without it, the population is constant.
    name: the name of the economy
    country: a real country, such as "Bolivia" or "BOL". Then the data set s and n.
    start, end: the first and the last year of the data. Without them, all years since 1990.
    data: your own table, with the columns year, investment_rate (percent of GDP), and population (millions of people).
        With gdp_per_person (US dollars of 2021, PPPs), your economy also stands in the graph "data".

    The graphs are "diagram", "output", "transition", "growth", and "golden rule". Four more show real countries:
    "data", "capital output", "convergence", and "investment".
    """
    if country is not None or data is not None or start is not None or end is not None:
        refuse(country, data, s=s, n=n)
        real = Real(country, start, end, data)
        facts = {"s": real.mean("investment_rate", 0.01), "n": real.growth("population", 0.01)}
        real.fits(Solow, facts)
        d = 0.05 if isinstance(d, Usual) else d
        made = solow(facts["s"] or s, d, A, k0, facts["n"], name or real.country)
        return real.tell(made, facts, *(("", {}) if k0 is not None else ({("k", "s", "n", "=d", "=A"): "The economy starts in its steady state."}, {"k": "the steady state with the first numbers of this economy"})))
    numbers = {"s": s, "d": d, "A": A} | ({} if n is None else {"n": n})
    name = name or "Islandia"
    fast(Solow, name, numbers | {"k": 1}, _rows(n))  # every number is checked before the steady state needs it
    if k0 is None:
        k0 = (s * A / (d + (n or 0))) ** 1.5
    return fast(Solow, name, numbers | {"k": k0}, _rows(n))


def _rows(n: float | None) -> list[str]:
    return BASIC if n is None else WITH_POPULATION


def typed_text(text: str) -> str:
    """A student writes k0 = 2.7 for the start of k, as the book does."""
    if not isinstance(text, str):
        return text
    text = re.sub(r"(?m)^(\s*k_?0\s*=[^#\n]*#.*?),? in year 0\s*$", r"\1", text)  # k is this capital in every year
    return re.sub(r"(^|[,;\n])(\s*)k_?0(\s*=)", r"\1\2k\3", text)
