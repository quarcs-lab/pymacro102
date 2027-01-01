"""A slowdown of potential output that the central bank mistakes for a recession, Chapter 12: a reason for the high inflation of the 1970s."""

from __future__ import annotations

from pymacro102._draw import Drawing
from pymacro102._live import Graph, calc, if_positive, level, words
from pymacro102._look import BLUE, GAP, INK, axis
from pymacro102._say import first_of, hundredth, is_at, minus
from pymacro102._steps import Steps, change, differ, instead, moves, points
from pymacro102.models._make import Book, bar
from pymacro102.models.shortrun import GAP_NAME, ZERO

EARLIER = 5  # years before the slowdown in the graph
TOLD = 7  # the year about which the sentence speaks: 1980, when year 0 is 1973


class MistakenRecession(Book):
    """Potential output grows more slowly, and the central bank still believes in the old growth."""

    function = "mistaken_recession"
    keywords = ("g_old", "g_new", "answer", "ν", "past π")
    arguments = {"ν": "nu", "past π": "pi_start"}
    also = {"nu": "ν", "past pi": "past π", "mistake0": "mistake", "mistake_0": "mistake"}
    example = "Δmistake = g_old − g_new"
    positive = ("ν",)
    limits = {
        "g_old": (-5, 15, "It is a growth rate in percent, from −5 to 15."),
        "g_new": (-5, 15, "It is a growth rate in percent, from −5 to 15."),
        "answer": (0, 1, "It is the share of the recession in its data that the central bank closes, so it is between zero and one."),
    }
    meaning = {
        "g_old": "growth rate of potential output until year 0, and in the belief of the central bank (percent)",
        "g_new": "true growth rate of potential output from year 0 on (percent)",
        "answer": "share of the perceived recession that the central bank closes",
        "ν": "sensitivity of inflation to short-run output",
        "past π": "inflation of last year (percent)",
        "mistake": "distance between believed and true potential output (percent)",
        "Y_tilde": "true short-run output (percent)",
        "Y_seen": "short-run output in the belief of the central bank (percent)",
        "π": "inflation (percent)",
        "Δmistake": "change of the mistake (points)",
    }
    shown = {
        "g_old": bar("g", "old"), "g_new": bar("g", "new"), "answer": (r"\text{answer}", "answer"), "ν": bar("ν"), "past π": (r"\pi_{t-1}", "π<sub>t−1</sub>"), "π": (r"\pi_t", "π<sub>t</sub>"),
        "mistake": (r"\text{mistake}_t", "mistake<sub>t</sub>"), "Δmistake": (r"\Delta\text{mistake}_{t+1}", "Δmistake<sub>t+1</sub>"), "Y_tilde": GAP_NAME, "Y_seen": (r"\tilde{Y}^{\text{seen}}_t", "Ỹ<sub>t</sub><sup>seen</sup>"),
    }  # fmt: skip
    starts = {"mistake": (r"\text{mistake}_0", "mistake<sub>0</sub>")}
    rows = ["Y_tilde = answer × mistake", "Y_seen = Y_tilde − mistake", "π = past π + ν Y_tilde", "Δmistake = g_old − g_new"]
    axes = (("g_new", "π"), ("answer", "π"), ("g_new", "Y_tilde"), ("g_new", "Y_seen"))
    columns = ("Y_tilde", "Y_seen", "π")
    reach = {"g_old": (1.0, 5.0), "g_new": (1.0, 5.0), "answer": (0.0, 1.0), "ν": (0.1, 1.0), "past π": (0.0, 10.0)}
    graphs = {"potential": "_draw_potential"}
    path_graph = "potential"
    speak = "level"
    main = "π"
    years = 10
    when = TOLD

    @classmethod
    def make(cls, name: str, **numbers: float | None):
        """In year 0, the central bank still knows potential output, so the mistake begins at zero."""
        return super().make(name, **{"mistake": 0.0} | numbers)

    def _draw_potential(self) -> Graph:
        """Output with its true and its believed potential, and below them short-run output and inflation: Figure 12.13."""
        d = Drawing(self)
        n = self.years
        d.timed, letters = True, list(self.keywords)
        d.shift = letters
        years = list(range(-EARLIER, n + 1))
        # All distances are in percent of potential output, as differences of logarithms, so that they add up. Until year 0, the three lines are one.
        before = [f"100 exp(g_old × {t} / 100)" for t in range(-EARLIER, 0)]

        def line(f, more: str) -> list:
            return [*(f(i) for i in before), *(f(f"100 exp((g_new × {t} + ({more}) × (mistake + (g_old − g_new) × {t})) / 100)") for t in range(n + 1))]

        found = []
        for name, more, color, dash in (("potential output in the belief of the central bank", "1", GAP, "dot"), ("true potential output", "0", INK, "dot"), ("output", "answer", BLUE, None)):
            new, old = line(d.now, more), line(d.start, more)
            d.old(years, old, new, color, f"year %{{x}}<br>{name}: %{{y:.4~g}}")
            d.line(years, new, color, f"year %{{x}}<br>{name}: %{{y:.4~g}}", dash=dash, width=2.6 if dash is None else 2)
            found += [new, old]
        every = [calc(do, x) for x in found for do in ("max", "min")]
        high, low = (self._end(do, every) for do in ("most", "least"))
        d.layout["xaxis"] = axis("Year", range=[-EARLIER - 0.3, n + 0.3], dtick=5, zeroline=False, anchor="y")
        d.layout["yaxis"] = axis("Output (year 0 = 100)", range=[calc("-", calc("least", low, 80), 2), level(150, calc("*", high, 1.02))], anchor="x")
        later, more_found = list(range(n + 1)), []
        for letter, color, name in (("π", INK, "inflation"), ("Y_tilde", BLUE, "true short-run output"), ("Y_seen", GAP, "perceived short-run output")):
            new, old = d.years(n, letter), d.years(n, letter, start=True)
            d.old(later, old, new, color, f"year %{{x}}<br>{name}: %{{y:.3~g}} percent", "2")
            d.line(later, new, color, f"year %{{x}}<br>{name}: %{{y:.3~g}} percent", "2", mode="lines+markers", marker={"size": 6})
            more_found += [calc(do, x) for x in (new, old) for do in ("max", "min")]
        top, bottom = (self._end(do, more_found) for do in ("most", "least"))
        d.layout["xaxis2"] = axis("Year", range=[-0.3, n + 0.3], dtick=2, zeroline=False, anchor="y2")
        d.layout["yaxis2"] = axis("Percent", range=[minus(level(6, calc("*", minus(bottom), 1.1))), level(16, calc("*", top, 1.1))], anchor="x2", **ZERO)
        d.two_panels()
        d.layout["margin"] |= {"r": 20}
        d.legend = [
            {"mark": "line", "text": "output, and true short-run output", "color": BLUE, "show": True}, {"mark": "dots", "text": "true potential output", "color": INK, "show": True},
            {"mark": "dots", "text": "what the central bank believes", "color": GAP, "show": True}, {"mark": "line", "text": "inflation", "color": INK, "show": True},
        ]  # fmt: skip

        def told(f) -> dict:
            mistake, true, seen, rate = (f(i, year=TOLD) for i in ("mistake", "Y_tilde", "Y_seen", "π"))
            here = calc("size", mistake)
            slower = calc("-", mistake, 1e-9)
            right = words("Potential output grows as before, by ", f("g_new"), " percent a year, and the central bank is right about it. So output is at potential, and inflation stays at ", f("past π"), " percent.")
            belief = words(f"In year {TOLD}, the central bank believes that potential output is ", here, if_positive(slower, " percent higher", " percent lower"), " than it is. ")
            looks = if_positive(
                calc("-", calc("size", seen), 1e-9),
                words("So it sees output ", calc("size", seen), if_positive(slower, " percent below potential, and calls this a recession. ", " percent above potential, and calls this a boom. ")),
                if_positive(slower, "Its cheap money keeps output on the old path, so it sees no recession at all. ", "Its expensive money keeps output on the old path, so it sees no boom at all. "),
            )
            truth = if_positive(
                calc("-", calc("size", true), 1e-9),
                words("In truth, output is ", calc("size", true), if_positive(slower, " percent above potential. Inflation has risen from ", " percent below potential. Inflation has fallen from "), f("past π"), " to ", hundredth(rate), " percent."),
                words("In truth, output is at potential. The central bank does nothing about what it sees (answer = 0), so inflation stays at ", f("past π"), " percent."),
            )
            return if_positive(calc("-", here, 1e-9), words(belief, looks, truth), right)

        self._steps(d, told)
        still = first_of(
            (is_at(d.now("g_new"), 2.5), "The central bank could do nothing about the recession that it sees: move answer to 0. What happens to inflation?"),
            otherwise="Move g_new to the value of g_old. Which lines come together, and what happens to inflation?",
        )
        return d.finish(words("Output and its potential in ", d.place(), ": the belief and the truth"), d.story([], letters, still, [], told(d.now)), d.sliders(letters), [*d.equation("Y_tilde"), *d.equation("Y_seen"), *d.equation("π")])  # fmt: skip

    @staticmethod
    def _end(do: str, numbers: list) -> object:
        end = numbers[0]
        for x in numbers[1:]:
            end = calc(do, end, x)
        return end

    def _steps(self, d: Drawing, told) -> None:
        reasons = {
            "g_old": ("Potential output grew faster until year 0, and the central bank believes that it still does", "Potential output grew more slowly until year 0, and the central bank believes that it still does"),
            "g_new": ("Potential output grows faster from year 0 on", "Potential output grows more slowly from year 0 on"),
            "answer": ("The central bank fights a larger part of what it believes to be a recession or a boom", "The central bank fights a smaller part of what it believes to be a recession or a boom"),
            "ν": ("Prices react more strongly to short-run output", "Prices react less strongly to short-run output"),
            "past π": ("Inflation is higher in year 0", "Inflation is lower in year 0"),
        }
        s = Steps(d, ())
        s.start("Start", told(d.start))
        for i in self.keywords:
            if i not in d.now_numbers:
                continue
            s.round([i])
            why = words(moves(d, i, words(reasons[i][0], ": ", change(d, i), ". "), words(reasons[i][1], ": ", change(d, i), ". ")))
            mistake, was = d.now("mistake", year=TOLD), d.start("mistake", year=TOLD)
            s.step("plain", "The mistake", words(why, f"In year {TOLD}, the central bank is wrong about potential output by ", points(mistake), ", and not by ", points(was), "."), differ(mistake, was), again="Now the next change.")
            gap, old = d.now("Y_tilde", year=TOLD), d.start("Y_tilde", year=TOLD)
            s.step("plain", "True short-run output", words(why, instead(f"In year {TOLD}, true short-run output", old, gap, " percent"), ". ", instead("In the belief of the central bank, it", d.start("Y_seen", year=TOLD), d.now("Y_seen", year=TOLD), " percent"), "."), differ(gap, old), again="Now the next change.")
            s.step("end", "Inflation", words(why, "Every year with output away from potential moves inflation once more. ", instead(f"In year {TOLD}, inflation", hundredth(d.start("π", year=TOLD)), hundredth(d.now("π", year=TOLD)), " percent"), "."), again="Now the next change.")
        s.finish()


def mistaken_recession(g_old: float = 3.5, g_new: float = 2.5, answer: float = 0.5, nu: float = 0.5, pi_start: float = 2, name: str = "Islandia") -> MistakenRecession:
    """A slowdown that looks like a recession, Chapter 12: potential output grows more slowly, and the central bank does not know it.

    pm.mistaken_recession().plot()                      output, its true potential, and what the central bank believes
    pm.mistaken_recession().change(g_new=3.5).plot()    without a slowdown, there is no mistake, and inflation stays
    pm.mistaken_recession().change(answer=0).plot()     a central bank that waits
    pm.mistaken_recession().table(years=7)              the numbers of seven years

    Until year 0, potential output grows by g_old. After that, it grows by g_new, and the central bank still believes in g_old. So its
    mistake grows every year. It sees output below the old path, and its cheap money brings output closer to this path. But true
    potential output is lower, so there is a boom, and inflation rises every year.

    g_old: growth rate of potential output until year 0, in percent
    g_new: true growth rate of potential output from year 0 on, in percent
    answer: share of the recession in its data that the central bank closes. With 1, output follows the old path. With 0, it does nothing.
    nu: sensitivity of inflation to short-run output
    pi_start: inflation in year 0, in percent
    name: the name of the economy

    Y_tilde is true short-run output, and Y_seen is the one that the central bank believes in, both in percent. When year 0 is 1973,
    year 7 is 1980. This is a simple story with one reason for inflation. The data of the 1970s also have two oil shocks.

    The only graph is "potential".
    """
    return MistakenRecession.make(name, **{"g_old": g_old, "g_new": g_new, "answer": answer, "ν": nu, "past π": pi_start})


__all__ = ["MistakenRecession", "mistaken_recession"]
