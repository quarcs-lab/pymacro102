"""Four ways to lose a fixed exchange rate, and what a depreciation does to debtors: the crisis models of Appendix K.

E is the price of the home money in foreign money, as in Chapter 20. So a depreciation is a fall of E.
"""

from __future__ import annotations

from pymacro102._draw import Drawing
from pymacro102._facts import Usual, refuse
from pymacro102._live import NAN, Graph, calc, if_positive, level, words
from pymacro102._look import BLUE, GAP, GRAY, INK, QUIET, axis
from pymacro102._say import first_of, minus, tenth
from pymacro102._steps import Steps, both, change, differ, goes, moves, size
from pymacro102._words import show
from pymacro102.models._make import Book, bar
from pymacro102.models.diagram import AGAIN
from pymacro102.models.external import DUST
from pymacro102.models.mundell import CAUSE, SHOWN, ZERO

TOLD_NONE = "No data measure the numbers of this model for a real country, so it has no country=."


def several(x: object, one: str) -> dict:
    return words(x, if_positive(calc("-", 1e-9, size(calc("-", x, 1))), f" {one}", f" {one}s"))


# Crisis 1: reserves run out --------------------------------------------------------------------------


class SpeculativeAttack(Book):
    """Credit drains the reserves of a central bank, and people buy the rest in one day, before the reserves are gone."""

    keywords = ("M", "DC", "g_DC", "ψ")
    arguments = {"ψ": "psi"}
    example = "T = max(0, ln(M / DC) / g_DC − ψ)"
    positive = ("M", "DC", "g_DC")
    limits = {"g_DC": (0.005, 1, "It is a growth rate as a fraction, so 15 percent is g_DC=0.15. Without growth of credit, there is no attack."), "ψ": (0, 20, "It is the fall of the demand for money for each point of the interest rate, so it is zero or more.")}
    meaning = {
        "M": "money before the attack",
        "DC": "domestic credit of the central bank in year 0",
        "g_DC": "growth rate of domestic credit",
        "ψ": "sensitivity of the demand for money to the interest rate",
        "T_end": "end of the reserves without an attack (years)",
        "T": "date of the attack (years)",
        "lost": "reserves that leave on the day of the attack",
        "shadow": "shadow exchange rate in year 0 (fixed rate = 100)",
    }
    shown = {"g_DC": ("g_{DC}", "g<sub>DC</sub>"), "DC": ("DC_0", "DC<sub>0</sub>"), "ψ": bar("ψ"), "T_end": (r"T_{\text{end}}", "T<sub>end</sub>"), "shadow": ("E^s_0", "E<sup>s</sup><sub>0</sub>")}
    rows = ["T_end = ln(M / DC) / g_DC", "T = max(0, T_end − ψ)", "lost = M − DC exp(g_DC T)", "shadow = 100 exp(−ln(DC / M) − ψ g_DC)"]
    axes = (("g_DC", "T"), ("ψ", "T"), ("DC", "T"), ("g_DC", "lost"))
    reach = {"M": (50.0, 200.0), "DC": (10.0, 90.0), "g_DC": (0.05, 0.4), "ψ": (0.0, 6.0)}
    graphs = {"attack": "_draw_attack", "reserves": "_draw_reserves", "exchange rate": "_draw_rate", "date": "_draw_date"}
    main = "T"

    WHY = {
        "M": ("People hold more money", "People hold less money", "With the same credit, more money means more reserves at the start."),
        "DC": ("The central bank has given more credit at the start", "The central bank has given less credit at the start", "The rest of the money is backed by reserves, so the reserves at the start are different."),
        "g_DC": ("Credit grows faster", "Credit grows more slowly", "Each unit of new credit takes away one unit of reserves."),
        "ψ": ("The demand for money falls more when the currency begins to lose value", "The demand for money falls less when the currency begins to lose value", "This is the money that people bring to the central bank on the day of the attack, so the attack comes earlier when it is larger."),
    }  # fmt: skip

    def _solve(self) -> None:
        super()._solve()
        v = self._values
        if v.get("DC", 0) > v.get("M", 1) * (1 + 1e-9):
            raise ValueError(f"Domestic credit ({show(v['DC'])}) is larger than money ({show(v['M'])}), so the central bank would have no reserves at the start. Choose a smaller DC.")

    def _told(self, d: Drawing) -> object:
        t, end, lost = d.now("T"), d.now("T_end"), d.now("lost")
        return first_of(
            (calc("-", 1e-6, t), "The reserves are smaller than the money that people would return, so the fixed rate ends on the first day."),
            (calc("-", 1e-6, d.now("ψ")), words("The demand for money does not react, so nobody has a reason to attack. The reserves last ", tenth(end), " years.")),
            otherwise=words("The attack comes after ", tenth(t), " years, and not after ", tenth(end), ", when credit alone would have used up the reserves. On that day, people buy the last ", tenth(lost), " of the reserves at once."),
        )  # fmt: skip

    def _years(self, d: Drawing) -> dict:
        return level(10, calc("*", calc("most", calc("least", d.now("T_end"), 60), calc("least", d.start("T_end"), 60)), 1.15))

    def _steps_of(self, d: Drawing, letters: list[str]) -> None:
        s = Steps(d, ())
        s.start("Start", words("Without an attack, the reserves would last ", tenth(d.start("T_end")), " years. The attack comes after ", tenth(d.start("T")), " years."))
        for i in letters:
            s.round([i])
            up, down, lesson = self.WHY[i]
            s.step("plain", "The end without an attack", words(moves(d, i, words(up, ": ", change(d, i), ". "), words(down, ": ", change(d, i), ". ")), goes("Without an attack, the end of the reserves", tenth(d.start("T_end")), tenth(d.now("T_end")), " years"), "."), again=AGAIN)
            s.step("end", "The date of the attack", words(goes("The date of the attack", tenth(d.start("T")), tenth(d.now("T")), " years"), ". ", lesson))
        s.finish()

    def _add_reserves(self, d: Drawing, right: dict, panel: str = "") -> None:
        t, end, lost = d.now("T"), d.now("T_end"), d.now("lost")
        hover = "year %{x:.3~g}<br>reserves: %{y:.3~g}"
        quiet = d.sweep("part", 0, 1, "M − DC exp(g_DC (T + part (T_end − T)))", 30, even=True)
        d.line(d.sweep("part", 0, 1, "T + part (T_end − T)", 30, even=True), quiet, GRAY, "without an attack<br>" + hover, panel, width=1.8, dash="dot")

        def path(of) -> tuple[list, list]:
            """Points of the reserves until the attack, then a fall to zero."""
            parts = [k / 16 for k in range(17)]
            xs = [calc("*", of("T"), k) for k in parts]
            return [*xs, of("T"), right], [*(of("M − DC exp(g_DC when)", at={"when": x}) for x in xs), 0, 0]

        (x0, y0), (x1, y1) = path(d.start), path(d.now)
        d.old(x0, y0, (x1, y1), BLUE, hover, panel)
        d.line(x1, y1, BLUE, hover, panel)
        d.dot(t, lost, color=INK, panel=panel, hover=words("<b>the attack</b><br>year ", tenth(t), "<br>", tenth(lost), " leave in one day"))
        d.note(end, 0, if_positive(calc("-", calc("-", end, t), 0.8), "no attack", ""), QUIET, panel, xanchor="center", yanchor="bottom", yshift=3)
        top = level(1.33 * max(1.0, d.start_values("M − DC")), calc("*", d.now("M − DC"), 1.15))
        more = {"anchor": "y" + panel} if panel else {}
        d.layout["xaxis" + panel] = axis("Years", range=[0, right], zeroline=False, **more)
        d.layout["yaxis" + panel] = axis("Reserves, in the unit of money", range=[0, top], **({"anchor": "x" + panel} if panel else {}))

    def _add_rate(self, d: Drawing, right: dict, panel: str = "") -> None:
        shadow = "100 exp(−ln(DC / M) − g_DC when − ψ g_DC)"
        x = d.sweep("when", 0, right, "when", even=True)
        new, old = d.sweep("when", 0, right, shadow, even=True), d.sweep("when", 0, right, shadow, even=True, start=True)
        d.line(x, new, GRAY, "shadow rate<br>year %{x:.3~g}: %{y:.3~g}", panel, width=1.8, dash="dot")

        def path(of) -> tuple[list, list]:
            after = [k / 16 for k in range(17)]
            xs = [calc("+", of("T"), calc("*", calc("-", right, of("T")), k)) for k in after]
            return [0, of("T"), *xs], [100, 100, *(calc("least", 100, of(shadow, at={"when": i})) for i in xs)]

        (x0, y0), (x1, y1) = path(d.start), path(d.now)
        d.old(x0, y0, (x1, y1), BLUE, "year %{x:.3~g}<br>E: %{y:.3~g}", panel)
        d.line(x1, y1, BLUE, "year %{x:.3~g}<br>E: %{y:.3~g}", panel)
        d.dot(d.now("T"), calc("least", 100, d.now(shadow, at={"when": d.now("T")})), color=INK, panel=panel, hover=words("<b>the attack</b><br>year ", tenth(d.now("T"))))
        top = level(1.15 * max(120.0, d.start_values("shadow")), calc("*", d.now("shadow"), 1.1))
        near = calc("*", right, 0.06)
        d.note(near, d.now(shadow, at={"when": near}), "shadow rate", QUIET, panel, xanchor="left", yanchor="bottom", xshift=5, yshift=2)
        d.layout["xaxis" + panel] = axis("Years", range=[0, right], zeroline=False, **({"anchor": "y" + panel} if panel else {}))
        d.layout["yaxis" + panel] = axis("E, fixed rate = 100", range=[0, top], **({"anchor": "x" + panel} if panel else {}))
        _ = old

    def _finish(self, d: Drawing, title: str, still: str, equations: tuple[str, ...]) -> Graph:
        letters = [i for i in self.keywords if i in d.now_numbers]
        self._steps_of(d, letters)
        return d.finish(words(title, d.place()), d.story([], letters, still, [], self._told(d)), d.sliders(letters), [row for i in equations for row in d.equation(i)])

    def _draw_attack(self) -> Graph:
        """The reserves on the left, and the exchange rate with its shadow on the right: Figure K.10."""
        d = Drawing(self)
        right = self._years(d)
        self._add_reserves(d, right)
        self._add_rate(d, right, "2")
        d.two_panels()
        d.layout["margin"] |= {"r": 20}
        return self._finish(d, "A speculative attack on the currency of ", "Move g_DC to 0.25. How many years are left now, and how many of them do people take away?", ("T_end", "T"))

    def _draw_reserves(self) -> Graph:
        """The reserves alone."""
        d = Drawing(self)
        self._add_reserves(d, self._years(d))
        d.layout["margin"] |= {"r": 24}
        return self._finish(d, "The reserves of the central bank of ", "Move psi to zero. Why does the attack disappear?", ("T", "lost"))

    def _draw_rate(self) -> Graph:
        """The exchange rate, and the shadow rate that would hold if the fixed rate ended today."""
        d = Drawing(self)
        self._add_rate(d, self._years(d))
        d.layout["margin"] |= {"r": 24}
        return self._finish(d, "The fixed rate and its shadow in ", "Why would an attack before this date bring a loss, and one day later a sure profit?", ("shadow", "T"))

    def _draw_date(self) -> Graph:
        """The date of the attack for every growth rate of credit."""
        d = Drawing(self)
        high = level(20, calc("*", calc("least", calc("most", d.now("T"), d.start("T")), 60), 1.2))
        reasons = self.WHY | {"said": "the date of the attack", "unit": " years"}
        return d.curve("g_DC", "T", ends=(0.04, level(0.4, calc("*", d.now("g_DC"), 1.05))), height=[0, high], title=words("The date of the attack in ", d.place()), first=self._told(d), reasons=reasons, still="Move g_DC from 0.15 to 0.1. How many more years does the fixed rate have?")


def speculative_attack(M: float = 100, DC: float = 40, g_DC: float = 0.15, psi: float = 2, name: str = "Islandia") -> SpeculativeAttack:
    """Crisis 1, Appendix K: credit drains the reserves, and a speculative attack ends the fixed rate before they are gone.

    pm.speculative_attack().plot()                        the reserves, and the exchange rate with its shadow
    pm.speculative_attack().change(g_DC=0.25).plot()      credit that grows faster
    pm.speculative_attack().change(psi=0).plot()          no reaction of the demand for money, and no attack
    pm.speculative_attack().plot("date")                  the date of the attack, for every growth rate of credit
    pm.speculative_attack().simulate(g_DC=[0.1, 0.15, 0.25]).table()    the three cases of the book

    The attack comes at T = ln(M / DC) / g_DC − ψ. The first part is the time that the reserves would last without an attack.

    M: money before the attack, which is domestic credit plus reserves
    DC: domestic credit of the central bank in year 0
    g_DC: growth rate of domestic credit as a fraction, 0.15 for 15 percent a year. After the end of the fixed rate, it is also the rate at which the currency loses value.
    psi: fall of the demand for money, in percent, for each point of expected loss of value
    name: the name of the economy

    The graphs are "attack", "reserves", "exchange rate", and "date". No data measure these numbers for a real country before its crisis, so the model
    has no country=. For the reserves of real countries and a simple forecast of their end, use pm.facts.international_reserves.
    """
    return SpeculativeAttack.make(name, M=M, DC=DC, g_DC=g_DC, ψ=psi)


# Crisis 2: defend or quit --------------------------------------------------------------------------


class DefendOrQuit(Book):
    """A government keeps a fixed rate only while the defense costs less than its promise is worth, so fear can decide."""

    keywords = ("a", "δ", "q", "b_i", "b_y")
    arguments = {"δ": "delta"}
    example = "Y_fear = (a − b_i δ) / (1 + b_y)"
    positive = ("b_i", "b_y")
    limits = {"δ": (0, None, "It is the loss of value that people fear, so it is zero or more."), "q": (0, None, "It is a cost, so it is zero or more.")}
    meaning = {
        "a": "change in demand (percent)", "δ": "loss of value that people fear (percent)", "q": "cost of giving up the fixed rate (percent of output)", "b_i": CAUSE["b_i"][0] and "sensitivity of investment to the interest rate", "b_y": "sensitivity of imports to output",
        "Y_trust": "output when people trust the fixed rate (percent)", "Y_fear": "output when people fear a devaluation (percent)",
        "safe": "demand above which the fixed rate is safe (percent)", "doomed": "demand below which the fixed rate is lost (percent)",
    }  # fmt: skip
    shown = {"a": bar("a"), "δ": (r"\delta", "δ"), "q": bar("q"), "b_i": bar("b", "i"), "b_y": bar("b", "y"), "Y_trust": (r"\tilde{Y}_{\text{trust}}", "Ỹ<sub>trust</sub>"), "Y_fear": (r"\tilde{Y}_{\text{fear}}", "Ỹ<sub>fear</sub>")}
    rows = ["Y_trust = a / (1 + b_y)", "Y_fear = (a − b_i δ) / (1 + b_y)", "safe = −(1 + b_y) q + b_i δ", "doomed = −(1 + b_y) q"]
    axes = (("a", "Y_fear"), ("δ", "Y_fear"), ("δ", "safe"), ("q", "safe"), ("q", "doomed"))
    reach = {"a": (-10.0, 4.0), "δ": (0.0, 10.0), "q": (0.0, 8.0), "b_i": (0.25, 3.0), "b_y": (0.05, 1.0)}
    graphs = {"zones": "_draw_zones"}
    main = "Y_fear"
    shape = "line"

    WHY = {
        "a": ("Demand is higher", "Demand is lower"), "δ": ("People fear a larger devaluation, so the interest rate has to be higher", "People fear a smaller devaluation, so a lower interest rate is enough"),
        "q": ("The government loses more when it breaks its promise", "The government loses less when it breaks its promise"), "b_i": CAUSE["b_i"], "b_y": CAUSE["b_y"],
    }  # fmt: skip

    def _zone(self, d: Drawing) -> object:
        a, safe, doomed = d.now("a"), d.now("safe"), d.now("doomed")
        return first_of(
            (calc("-", calc("-", doomed, a), 1e-9), words("The fixed rate is doomed: even when everybody trusts it, output would fall by more than ", d.now("q"), " percent, so the government gives it up.")),
            (calc("-", calc("-", safe, a), 1e-9), words("The fixed rate is fragile, and beliefs decide. With trust, output is ", tenth(d.now("Y_trust")), " percent, and the government keeps the rate. With fear, output would be ", tenth(d.now("Y_fear")), " percent, and it gives up. Both beliefs come true.")),
            otherwise=words("The fixed rate is safe: even when people fear a devaluation of ", d.now("δ"), " percent, output would be ", tenth(d.now("Y_fear")), " percent, and the government keeps the rate."),
        )  # fmt: skip

    def _draw_zones(self) -> Graph:
        """Output with trust and with fear, for every level of demand, and the three zones: Figure K.11."""
        d = Drawing(self)
        letters = [i for i in self.keywords if i in d.now_numbers]
        d.shift = letters
        a = d.now("a")
        left = minus(level(10, calc("*", calc("most", minus(d.now("doomed")), calc("most", minus(a), minus(d.start("a")))), 1.25)))
        right = level(4, calc("*", calc("most", d.now("safe"), calc("most", a, d.start("a"))), 1.3))
        lows = [f("Y_fear", at={"a": left}) for f in (d.now, d.start)]
        bottom, top = minus(level(13, calc("*", minus(calc("min", lows)), 1.05))), level(5.5, calc("*", d.now("Y_trust", at={"a": right}), 1.5))
        doomed, safe = (calc("most", left, calc("least", right, d.now(i))) for i in ("doomed", "safe"))
        tones = ("rgba(196,101,26,0.16)", "rgba(220,174,29,0.18)", "rgba(15,138,109,0.14)")
        for (x0, x1), tone, name in zip(((left, doomed), (doomed, safe), (safe, right)), tones, ("doomed", "fragile", "safe"), strict=True):
            d.data.append({"type": "scatter", "mode": "lines", "x": [x0, x0, x1, x1], "y": [bottom, top, top, bottom], "fill": "toself", "fillcolor": tone, "line": {"width": 0, "color": tone}, "hoverinfo": "skip"})
            wide = calc("-", calc("-", x1, x0), calc("*", calc("-", right, left), 0.1))
            d.note(calc("/", calc("+", x0, x1), 2), top, if_positive(wide, f"<b>{name}</b>", ""), INK, yanchor="top", yshift=-3)
        d.line([left, right], [d.now("−q")] * 2, GAP, "below this line, the government gives up: %{y:.3~g} percent", width=1.8, dash="dot")
        d.note(right, d.now("−q"), "the government gives up below", GAP, xanchor="right", yanchor="top", yshift=-2)
        for y, color, name in (("Y_trust", INK, "with trust"), ("Y_fear", BLUE, "with fear")):
            ends = lambda f, y=y: [f(y, at={"a": left}), f(y, at={"a": right})]  # noqa: E731
            hover = f"{name}<br>demand: %{{x:.3~g}} percent<br>output: %{{y:.3~g}} percent"
            d.old([left, right], ends(d.start), ends(d.now), color, hover)
            d.line([left, right], ends(d.now), color, hover)
            at = calc("+", left, calc("*", calc("-", right, left), 0.04))
            d.note(at, d.now(y, at={"a": at}), name, color, xanchor="left" if y == "Y_fear" else "right", yanchor="top" if y == "Y_fear" else "bottom", xshift=6 if y == "Y_fear" else 40, yshift=-2 if y == "Y_fear" else 14)
            d.old_dot(d.start("a"), d.start(y), (a, d.now(y)), color)
            d.dot(a, d.now(y), color=color, hover=words(f"<b>{name}</b><br>demand: ", a, " percent<br>output: ", d.now(y), " percent"))
        d.layout["xaxis"] = axis("Demand, change from normal (percent)", range=[left, right])
        d.layout["yaxis"] = axis("Output if the central bank defends (percent)", range=[bottom, top])
        d.layout["margin"] |= {"r": 24}
        s = Steps(d, ("a",))
        s.start("Start", words("The fixed rate is safe above a demand of ", d.start("safe"), " percent, and lost below ", d.start("doomed"), " percent."))
        for i in letters:
            s.round([i])
            up, down = self.WHY[i]
            why = words(moves(d, i, words(up, ": ", change(d, i), ". "), words(down, ": ", change(d, i), ". ")))
            zones = calc("most", differ(d.now("safe"), d.start("safe")), differ(d.now("doomed"), d.start("doomed")))
            s.step("shift", "The zones move", words(why, goes("The fixed rate is safe above a demand that", d.start("safe"), d.now("safe"), " percent"), ", and ", goes("it is lost below a demand that", d.start("doomed"), d.now("doomed"), " percent"), "."), zones, again=AGAIN)
            s.step("along", "The economy moves", words(why, goes("Output with fear", tenth(d.start("Y_fear")), tenth(d.now("Y_fear")), " percent"), ". The zones stay."), both(calc("*", zones, -1), differ(d.now("Y_fear"), d.start("Y_fear"))), again=AGAIN)
            s.step("end", "The zone of this economy", self._zone(d))
        s.finish()
        return d.finish(words("Defend or quit: ", d.place()), d.story([], letters, "Move a from 0 down to −8. In which zone do beliefs decide?", [], self._zone(d)), d.sliders(letters, ("a",)), [*d.equation("Y_trust"), *d.equation("Y_fear"), *d.equation("safe"), *d.equation("doomed")])  # fmt: skip


def defend_or_quit(a: float = -3, delta: float = 5, q: float = 5, b_i: float = 1, b_y: float = 0.25, name: str = "Islandia") -> DefendOrQuit:
    """Crisis 2, Appendix K: a government compares the cost of the defense with the cost of quitting, so fear alone can end a fixed rate.

    pm.defend_or_quit().plot()                    a fragile fixed rate: beliefs decide
    pm.defend_or_quit().change(a=0).plot()        demand is back to normal: the fixed rate is safe
    pm.defend_or_quit().change(a=-7).plot()       a slump that no belief can save
    pm.defend_or_quit().change(delta=2).plot()    people fear a smaller devaluation

    When people fear a loss of delta percent, the interest rate has to be delta points higher, and this lowers output.

    a: change in demand, in percent. A slump is negative.
    delta: the loss of value that people fear, in percent
    q: the cost of breaking the promise, as a fall of output in percent that hurts the government as much
    b_i: fall of investment for each point of the interest rate
    b_y: rise of imports for each percent of output
    name: the name of the economy

    The fixed rate is safe above a = −(1 + b_y) q + b_i delta, lost below a = −(1 + b_y) q, and fragile between them. The graph is "zones".
    No data measure fear and the cost of a broken promise, so the model has no country=. For the numbers around real crises, use pm.facts.currency_crises.
    """
    return DefendOrQuit.make(name, a=a, δ=delta, q=q, b_i=b_i, b_y=b_y)


# Crisis 3: lending stops ---------------------------------------------------------------------------


class SuddenStop(Book):
    """Foreign lending ends, so net exports have to rise at once: with a fixed rate through a slump, and with a flexible rate through a fall of the currency."""

    function = "sudden_stop"
    keywords = ("s", "b_y", "b_k", "b_e", "b_i", "ψ")
    arguments = {"ψ": "psi"}
    example = "Y_fixed = −s / b_y"
    positive = ("b_y", "b_e", "b_i", "ψ")
    limits = {"b_k": (0, 100, "It is the lending that other foreign lenders add for each point of the interest rate, so it is zero or more.")}
    meaning = {
        "s": "foreign lending that stops (percent of output)", "b_y": "sensitivity of imports to output", "b_k": "lending of others for each point of the interest rate",
        "b_e": "sensitivity of net exports to the exchange rate", "b_i": "sensitivity of investment to the interest rate", "ψ": "sensitivity of the demand for money to the interest rate",
        "Y_fixed": "output with a fixed rate (percent)", "i_fixed": "rise of the interest rate with a fixed rate (points)", "Y_money": "output with a flexible rate and fixed money (percent)", "e_money": "exchange rate with fixed money (percent)",
        "Y_rate": "output with a flexible rate and a fixed interest rate (percent)", "e_rate": "exchange rate with a fixed interest rate (percent)",
    }  # fmt: skip
    shown = {
        "b_y": bar("b", "y"), "b_k": bar("b", "k"), "b_e": bar("b", "e"), "b_i": bar("b", "i"), "ψ": bar("ψ"), "Y_fixed": (r"\tilde{Y}_{\text{fixed}}", "Ỹ<sub>fixed</sub>"), "i_fixed": (r"i_{\text{fixed}}", "i<sub>fixed</sub>"),
        "Y_money": (r"\tilde{Y}_{\text{money}}", "Ỹ<sub>money</sub>"), "e_money": (r"e_{\text{money}}", "e<sub>money</sub>"), "Y_rate": (r"\tilde{Y}_{\text{rate}}", "Ỹ<sub>rate</sub>"), "e_rate": (r"e_{\text{rate}}", "e<sub>rate</sub>"),
    }  # fmt: skip
    rows = [
        "Y_fixed = −s / (b_y + b_k (1 + b_y) / b_i)", "i_fixed = −(1 + b_y) Y_fixed / b_i",
        "Y_money = s / (1 + (b_i + b_k) / ψ)", "e_money = −(1 + b_y + b_i / ψ) Y_money / b_e",
        "Y_rate = s", "e_rate = −(1 + b_y) s / b_e",
    ]  # fmt: skip
    axes = (("s", "Y_fixed"), ("b_y", "Y_fixed"), ("s", "e_money"), ("b_k", "Y_fixed"))
    reach = {"s": (0.0, 10.0), "b_y": (0.05, 1.0), "b_k": (0.0, 3.0), "b_e": (0.1, 1.0), "b_i": (0.25, 3.0), "ψ": (0.5, 6.0)}
    graphs = {"rules": "_draw_rules", "openness": "_draw_openness", "data": "_draw_data"}
    worlds = ("data",)
    real_letters = ("s",)
    main = "Y_fixed"

    WHY = {
        "s": ("A larger part of foreign lending stops", "A smaller part of foreign lending stops", "Net exports have to rise by the whole amount."),
        "b_y": ("A larger part of income is spent on imports", "A smaller part of income is spent on imports", "Imports fall more in a slump when a country is open, so a smaller slump closes the gap."),
        "b_k": ("Other lenders come for a higher interest rate", "Fewer other lenders come for a higher interest rate", "They fill a part of the gap, so less is left for trade."),
        "b_e": (*CAUSE["b_e"], "A stronger reaction of trade needs a smaller fall of the currency."), "b_i": (*CAUSE["b_i"], ""), "ψ": (*CAUSE["ψ"], ""),
    }  # fmt: skip

    def _told(self, d: Drawing) -> object:
        y, e1, e2 = d.now("Y_fixed"), d.now("e_money"), d.now("e_rate")
        begin = words("Foreign lending of ", tenth(d.now("s")), " percent of output stops. ")
        return if_positive(calc("-", d.now("s"), DUST), words(
            begin, "With a fixed rate, output has to fall by ", tenth(size(y)), " percent, until people buy so few imports that the gap is closed. With a flexible rate, the currency loses ", tenth(size(e1)), " percent, or ", tenth(size(e2)), " when the central bank also keeps its interest rate. Output then rises in this model, because firms and banks have no debts in foreign money here. Real stops come with deep recessions, and the model of debts in foreign money adds the missing part.",
        ), "Nothing stops here. Move s up, and foreign lending ends.")  # fmt: skip

    def _draw_rules(self) -> Graph:
        """Output and the exchange rate after the same stop, for three rules of the central bank: Figure K.12."""
        d = Drawing(self)
        letters = [i for i in self.keywords if i in d.now_numbers]
        d.shift = letters
        names = ["fixed<br>rate", "flexible rate,<br>fixed money", "flexible rate,<br>fixed interest<br>rate"]
        pairs = (("output", BLUE, ("Y_fixed", "Y_money", "Y_rate"), -0.2), ("exchange rate, E", GAP, ("0 s", "e_money", "e_rate"), 0.2))
        every = []
        for name, color, of, off in pairs:
            xs = [k + off for k in range(3)]
            now, was = [d.now(i) for i in of], [d.start(i) for i in of]
            d.frame(xs, was, now, width=0.38)
            d.data.append({"type": "bar", "x": xs, "y": now, "width": 0.32, "marker": {"color": color, "opacity": 0.9}, "hovertemplate": f"{name}: %{{y:.3~g}} percent<extra></extra>"})
            for x, y in zip(xs, now, strict=True):
                d.note(x, y, words(tenth(y)), INK, yanchor=if_positive(calc("+", y, 1e-9), "bottom", "top"), yshift=if_positive(calc("+", y, 1e-9), 3, -3))
            every += [*now, *was]
        low, high = calc("min", every), calc("max", every)
        d.layout["barmode"] = "overlay"
        d.layout["xaxis"] = axis("", range=[-0.55, 2.55], tickvals=[0, 1, 2], ticktext=names, showgrid=False, zeroline=False, tickangle=0)
        d.layout["yaxis"] = axis("Change (percent)", range=[minus(level(16, calc("*", minus(low), 1.2))), level(6, calc("*", high, 1.3))], **ZERO)
        d.layout["margin"] |= {"r": 20, "b": 76}
        s = Steps(d, ())
        s.start("Start", words("With a stop of ", d.start("s"), " percent of output, output falls by ", tenth(size(d.start("Y_fixed"))), " percent with a fixed rate."))
        for i in letters:
            s.round([i])
            up, down, lesson = self.WHY[i]
            s.step("plain", "With a fixed rate", words(moves(d, i, words(up, ": ", change(d, i), ". "), words(down, ": ", change(d, i), ". ")), goes("Output", tenth(d.start("Y_fixed")), tenth(d.now("Y_fixed")), " percent"), ". ", lesson), again=AGAIN)
            s.step("end", "With a flexible rate", words("With fixed money, ", goes("the exchange rate", tenth(d.start("e_money")), tenth(d.now("e_money")), " percent"), ", and ", goes("output", tenth(d.start("Y_money")), tenth(d.now("Y_money")), " percent"), "."))
        s.finish()
        made = d.finish(words("Foreign lending to ", d.place(), " stops"), d.story([], letters, "Double b_y, so that the country is more open. Why does the slump become smaller?", [], self._told(d)), d.sliders(letters), [*d.equation("Y_fixed"), *d.equation("e_money"), *d.equation("e_rate")])  # fmt: skip
        made._picture.legend = [{"mark": "bar", "text": name, "color": color, "show": True} for name, color, *_ in pairs] + made._picture.legend
        return made

    def _draw_openness(self) -> Graph:
        """The slump with a fixed rate, for every openness of a country."""
        d = Drawing(self)
        ends = (0.08, 1.0)
        low = calc("*", minus(calc("least", d.now("Y_fixed"), d.start("Y_fixed"))), 1.2)
        reasons = self.WHY | {"said": "output with a fixed rate", "unit": " percent"}
        return d.curve("b_y", "Y_fixed", ends=ends, height=[minus(level(20, low)), 2], title=words("Openness and the slump after a stop in ", d.place()), first=self._told(d), reasons=reasons, still="Compare b_y = 0.25 with b_y = 0.5. What happens to the slump?")

    def _draw_data(self, country: str | None = None) -> Graph:
        """The current account and growth of a real country over the years."""
        from pymacro102.models.externaldata import stop_beside_data

        return stop_beside_data(self, country)


def sudden_stop(
    s: float = Usual(3), b_y: float = 0.25, b_k: float = 0, b_e: float = 1 / 3, b_i: float = 1, psi: float = 2, name: str | None = None, country: str | None = None, year: int | None = None, data: object = None,
) -> SuddenStop:  # fmt: skip
    """Crisis 3, Appendix K: foreign lending stops, and net exports have to rise at once, −b_e e − b_y Ỹ = s.

    pm.sudden_stop().plot()                     output and the exchange rate after the same stop, for three rules of the central bank
    pm.sudden_stop().change(s=5).plot()         a larger stop
    pm.sudden_stop().change(b_k=0.5).plot()     other lenders come for a higher interest rate
    pm.sudden_stop().plot("openness")           the slump with a fixed rate, for every openness

    With true data:

    mexico = pm.sudden_stop(country="Mexico", year=1995)    the change of the current account in the year of a stop
    mexico.plot()                                          what the model says about a stop of this size
    mexico.plot("data")                                    the current account and growth in the years around it
    mexico.sources()                                       where the number comes from

    s: foreign lending that stops, in percent of output
    b_y: rise of imports for each percent of output. It is high in an open country.
    b_k: lending that other foreigners add for each point of the interest rate. With 0, nobody fills the gap.
    b_e: fall of net exports for each percent of e
    b_i: fall of investment for each point of the interest rate
    psi: fall of the demand for money for each point of the interest rate
    name: the name of the economy
    country: a real country, such as "Mexico" or "MEX". Then the data set s: the rise of the current account, in percent of GDP, from the
        year before to the year that you choose. The other numbers stay the ones of the book, or yours.
    year: the year of the stop, such as 1995. Without it, the year since 1980 in which the current account rose the most.
    data: your own table, with the columns year and current_account (percent of GDP), and growth for the graph "data"

    A current account can also rise because exports boom, so not every rise is a stop. Compare it with growth in the graph "data".
    The graphs are "rules", "openness", and "data".
    """
    if country is not None or data is not None or year is not None:
        from pymacro102.models.externaldata import stop_numbers

        refuse(country, data, s=s)
        real, facts, note = stop_numbers(country, year, data)
        made = SuddenStop.make(name or real.country, s=facts["s"], b_y=b_y, b_k=b_k, b_e=b_e, b_i=b_i, ψ=psi)
        return real.tell(made, facts, note)
    return SuddenStop.make(name or "Islandia", s=s, b_y=b_y, b_k=b_k, b_e=b_e, b_i=b_i, ψ=psi)


# The real depreciation that a stop requires ----------------------------------------------------------

PUBLISHED = {"Argentina": (0.66, 46.2), "Brazil": (0.56, 52.5), "Chile": (0.81, 32.4), "Colombia": (0.70, 43.0), "Ecuador": (0.66, 46.1)}
CALVO = "Calvo, Izquierdo, and Talvi (2003)"


class RequiredDepreciation(Book):
    """The fall in the real exchange rate that closes the gap after a stop: large where people pay for few of their traded goods with their own income."""

    function = "required_depreciation"
    keywords = ("ω", "strength")
    arguments = {"ω": "omega"}
    example = "x = (1 − ω) / strength"
    positive = ("strength",)
    limits = {"ω": (0, 1, "It is a share, so it is between zero and one.")}
    meaning = {
        "ω": "share of traded goods that is paid with own income", "strength": "how strongly demand reacts to the price of traded goods",
        "x": "rise of the price of traded goods, compared with other goods", "fall": "real depreciation that is required (percent)",
    }  # fmt: skip
    axis_names = {"fall": "Real depreciation (percent)"}
    shown = {"ω": (r"\omega", "ω"), "strength": (r"\text{strength}", "strength"), "fall": (r"\text{fall}", "fall")}
    rows = ["x = (1 − ω) / strength", "fall = 100 x / (1 + x)"]
    axes = (("ω", "fall"), ("strength", "fall"), ("ω", "x"))
    reach = {"ω": (0.0, 1.0), "strength": (0.1, 1.5)}
    graphs = {"diagram": "_draw_diagram"}
    real_letters = ("ω",)
    main = "fall"

    def _draw_diagram(self) -> Graph:
        """The fall that is required, for every ω, with the five countries of the paper: Figure K.13."""
        d = Drawing(self)
        first = words("In ", d.place(), ", people pay ", tenth(calc("*", d.now("ω"), 100)), " percent of their traded goods with their own income, and foreign lending pays for the rest. When it stops, the real exchange rate has to fall by ", tenth(d.now("fall")), " percent.")
        xs, ys = [v[0] for v in PUBLISHED.values()], [v[1] for v in PUBLISHED.values()]
        d.data.append({"type": "scatter", "mode": "markers", "x": xs, "y": ys, "text": list(PUBLISHED), "marker": {"symbol": "square", "size": 9, "color": GAP}, "hovertemplate": "%{text}<br>ω = %{x}<br>published: %{y} percent<extra></extra>"})
        for name, (x, y) in PUBLISHED.items():
            if name != "Ecuador":  # its point lies on that of Argentina
                d.note(x, y, "Argentina, Ecuador" if name == "Argentina" else name, GAP, xanchor="right", yanchor="top", xshift=-7, font={"size": 12, "color": GAP})
        made = d.curve(
            "ω", "fall", ends=(0.4, 1), height=[0, level(65, calc("*", calc("most", d.now("fall", at={"ω": 0.4}), d.start("fall", at={"ω": 0.4})), 1.05))], title=words("The real depreciation that a stop requires in ", d.place()), first=first,
            still="Argentina becomes as open as Chile: move omega from 0.66 to 0.81. How much smaller is the fall?",
            reasons={
                "said": "the real depreciation that is required", "unit": " percent",
                "ω": ("The country pays a larger share of its traded goods with its own income", "The country pays a smaller share of its traded goods with its own income", "The part that foreign lenders paid is smaller, so a smaller change of prices closes the gap.", "The part that foreign lenders paid is larger, so prices have to change more."),
                "strength": ("Demand reacts more strongly to the price of traded goods", "Demand reacts less strongly to the price of traded goods", "A smaller change of prices is enough.", "Prices have to change more."),
            },
        )  # fmt: skip
        made._picture.source = " ".join(i for i in (made._picture.source, f"The squares are the values that {CALVO} publish for 1998. The line is equation (14), and it differs from them by at most 0.3 points, because ω is rounded.") if i)
        return made


def required_depreciation(omega: float = Usual(0.66), strength: float = 0.4, name: str | None = None, country: str | None = None) -> RequiredDepreciation:
    """The real depreciation that a sudden stop requires, Appendix K: the fall in the real exchange rate is x / (1 + x), with x = (1 − ω) / 0.4.

    pm.required_depreciation().plot()                       the fall that is required, for every ω, with five countries of Latin America
    pm.required_depreciation(country="Chile").plot()        a country that pays for most of its traded goods
    pm.required_depreciation().change(omega=0.81).plot()    Argentina, as open as Chile
    pm.required_depreciation(country="Argentina").change(strength=0.8).table()    a demand that reacts more

    omega: share of traded goods that people pay with their own income. Foreign lending pays for the rest.
    strength: how strongly demand reacts to the price of traded goods. 0.4 is the lowest estimate that the authors found, so the true changes may be smaller.
    name: the name of the economy
    country: one of the five countries of Calvo, Izquierdo, and Talvi (2003): "Argentina", "Brazil", "Chile", "Colombia", or "Ecuador".
        Then omega is the number of their paper, for 1998.

    The graph is "diagram".
    """
    if country is None:
        return RequiredDepreciation.make(name or "Islandia", ω=omega, strength=strength)
    from pymacro102._facts import Fact, Real, find, world

    found = find(country, world())
    if found not in PUBLISHED:
        raise ValueError(f"The paper has no omega for {found}. It has five countries: {', '.join(PUBLISHED)}. For another country, type your own omega.")
    refuse(country, None, omega=omega)
    real = Real(found, 1998, 1998, least=1)
    facts = {"ω": Fact(PUBLISHED[found][0], "the share of traded goods that is paid with own income, 1998", (1998, 1998), 1, (), CALVO)}
    made = RequiredDepreciation.make(name or found, ω=facts["ω"], strength=strength)
    return real.tell(made, facts, f"The authors publish a fall of {show(PUBLISHED[found][1])} percent, and the equation with the rounded ω gives {show(round(made['fall'], 1))}.")


# Crisis 4: debts in foreign money --------------------------------------------------------------------

STATES = ("calm", "middle", "crisis")


class Losses(Drawing):
    """A drawing in which an outcome that does not reproduce itself has no value, as in the table of the model."""

    def __init__(self, model, *args, **more):
        super().__init__(model, *args, **more)
        if not {"e_calm", "h", "φ"} <= self.names:
            return
        for engine in (self.engine, self.before):
            if engine:
                for state, test in EXISTS.items():
                    for i in (f"e_{state}", f"f_{state}", f"Y_{state}"):
                        if i in self.names:
                            engine.steps.append({"set": i, "to": ["+", i, ["*", 0, ["/", 1, ["call", "max", [0, self.tree(test)]]]]]})
                            engine.groups.append(None)


EXISTS = {  # each of these is above zero when the outcome reproduces itself
    "calm": "φ (h + d e_calm) + 0.000000001",
    "middle": "min(φ (−d e_middle − h), F − φ (−d e_middle − h))",
    "crisis": "φ (−d e_crisis − h) − F + 0.000000001",
}


class DebtInForeignMoney(Book):
    """Firms owe foreign money, so a fall of the currency makes them poorer, frightens lenders, and can feed itself."""

    keywords = ("d", "z", "i", "β", "φ", "h", "F", "n", "b_e", "b_i", "b_y")
    arguments = {"β": "beta", "φ": "phi", "F": "f_max"}
    also = {"f_max": "F"}
    example = "Y_calm = (−b_i i − (b_e − β d) e_calm) / (1 + b_y)"
    positive = ("n", "b_e", "b_i", "b_y", "β")
    limits = {
        "d": (0, 5, "It is a share of GDP as a fraction, so a debt of 60 percent of GDP is d=0.6."), "φ": (0, None, "It is the rise of the premium for each percent of losses, so it is zero or more."),
        "h": (0, None, "It is a loss that the firms can carry, so it is zero or more."), "F": (0, None, "It is the highest premium, so it is zero or more."),
    }  # fmt: skip
    meaning = {
        "d": "debt in foreign money, as a share of GDP", "z": "outside shock to the exchange rate (percent)", "i": "change of the interest rate of the central bank (points)",
        "β": "fall of spending for each percent of losses", "φ": "rise of the risk premium for each percent of losses", "h": "losses that nobody notices (percent of GDP)", "F": "highest risk premium (points)", "n": "years until the exchange rate returns",
        "b_e": "sensitivity of net exports to the exchange rate", "b_i": "sensitivity of investment to the interest rate", "b_y": "sensitivity of imports to output",
        "e_calm": "exchange rate in the calm outcome (percent)", "Y_calm": "output in the calm outcome (percent)",
        "e_middle": "exchange rate in the outcome between them (percent)", "f_middle": "risk premium in this outcome (points)", "Y_middle": "output in this outcome (percent)",
        "e_crisis": "exchange rate in the crisis (percent)", "Y_crisis": "output in the crisis (percent)",
        "critical": "debt above which a small depreciation hurts (share of GDP)", "critical_fear": "debt above which a large depreciation hurts (share of GDP)", "circle": "further fall for each percent of fall",
    }  # fmt: skip
    shown = SHOWN | {
        "β": bar("β"), "φ": (r"\bar{\varphi}", "φ\u0304"), "h": bar("h"), "F": bar("f"), "critical": ("d^*", "d<sup>*</sup>"), "critical_fear": (r"d^*_{\text{fear}}", "d<sup>*</sup><sub>fear</sub>"), "circle": (r"\text{circle}", "circle"),
        **{f"{v}_{s}": (rf"{t}_{{\text{{{s}}}}}", f"{v if v != 'Y' else 'Ỹ'}<sub>{s}</sub>") for v, t in (("e", "e"), ("f", "f"), ("Y", r"\tilde{Y}")) for s in STATES},
    }  # fmt: skip
    rows = [
        "circle = n φ d",
        "e_calm = n i − z", "Y_calm = (−b_i i − (b_e − β d) e_calm) / (1 + b_y)",
        "e_middle = (n i − z + n φ h) / (1 − n φ d)", "f_middle = φ (−d e_middle − h)", "Y_middle = (−b_i (i + f_middle) − (b_e − β d) e_middle) / (1 + b_y)",
        "e_crisis = n (i − F) − z", "Y_crisis = (−b_i (i + F) − (b_e − β d) e_crisis) / (1 + b_y)",
        "critical = b_e / β", "critical_fear = b_e / (β + b_i φ)",
    ]  # fmt: skip
    axes = (("z", "e_calm"), ("d", "Y_calm"), ("d", "Y_crisis"), ("b_e", "critical"))
    reach = {"d": (0.0, 1.0), "z": (0.0, 20.0), "i": (0.0, 3.0), "β": (0.1, 2.0), "φ": (0.0, 2.0), "h": (0.0, 10.0), "F": (0.0, 15.0), "n": (1.0, 6.0), "b_e": (0.1, 1.0), "b_i": (0.25, 3.0), "b_y": (0.05, 1.0)}
    graphs = {"feedback": "_draw_feedback", "debt": "_draw_debt"}
    main = "Y_calm"

    WHY = {
        "d": ("Firms owe more foreign money", "Firms owe less foreign money", "The same fall of the currency brings larger losses."),
        "z": ("The outside shock is larger", "The outside shock is smaller", "The currency starts from a deeper fall."),
        "i": ("The central bank raises its interest rate", "The central bank lowers its interest rate", "A higher rate makes the currency stronger, and it lowers investment."),
        "β": ("Firms cut their spending more for each loss", "Firms cut their spending less for each loss", ""),
        "φ": ("Lenders are more nervous", "Lenders are less nervous", "Each loss raises the premium by a different amount, so the circle is stronger or weaker."),
        "h": ("Firms can carry larger losses before lenders notice", "Lenders notice smaller losses", "The premium begins at another fall of the currency."),
        "F": ("The premium can rise higher", "The premium cannot rise so high", "This decides how deep the crisis is."),
        "n": ("The exchange rate needs more years to return", "The exchange rate returns sooner", "Each point of premium moves the currency by n percent."),
        "b_e": (*CAUSE["b_e"], ""), "b_i": (*CAUSE["b_i"], ""), "b_y": (*CAUSE["b_y"], ""),
    }  # fmt: skip

    # An outcome that does not reproduce itself ----------------------------------------------------

    def _solve(self) -> None:
        super()._solve()
        v = self._values
        if not {"e_calm", "e_crisis", "h", "φ", "F", "d"} <= set(v):
            return
        middle = v.get("f_middle", NAN)
        there = {"calm": v["φ"] * (v["h"] + v["d"] * v["e_calm"]) >= -1e-9, "middle": 0 < middle < v["F"], "crisis": v["φ"] * (-v["d"] * v["e_crisis"] - v["h"]) - v["F"] >= -1e-9}
        for state, good in there.items():
            for i in (f"e_{state}", f"f_{state}", f"Y_{state}"):
                if i in v and not good and i not in self._numbers:
                    v[i] = NAN

    def _shown(self, models: list) -> tuple[list, str]:
        lost = any(m._values.get(f"e_{s}", 0) != m._values.get(f"e_{s}", 0) for m in models for s in STATES)
        return models, "An empty cell is an outcome that these numbers do not allow." if lost else ""

    def _drawing(self, x: str, y: str, **more) -> Drawing:
        return Losses(self, **more)

    @staticmethod
    def _is(d: Drawing, state: str, start: bool = False) -> dict:
        return calc("-", (d.start if start else d.now)(EXISTS[state].replace(f"e_{state}", f"({ {'calm': 'n i − z', 'middle': '(n i − z + n φ h) / (1 − n φ d)', 'crisis': 'n (i − F) − z'}[state] })")), 0)

    def _told(self, d: Drawing) -> object:
        calm, middle, crisis = (self._is(d, s) for s in STATES)
        both_ = words(
            "Two outcomes are possible. In the calm one, the currency loses ", tenth(size(d.now("n i − z"))), " percent, and output is ", tenth(d.now("Y_calm")), " percent. In the crisis, it loses ", tenth(size(d.now("e_crisis"))), " percent, and output is ", tenth(d.now("Y_crisis")),
            " percent. The border between them is a fall of ", tenth(size(d.now("e_middle"))), " percent: beyond it, fear feeds itself.",
        )  # fmt: skip
        return first_of(
            (both(calm, crisis), both_),
            (calm, words("Only the calm outcome is possible. The exchange rate changes by ", tenth(d.now("e_calm")), " percent, and output by ", tenth(d.now("Y_calm")), " percent.")),
            (crisis, words("Only the crisis is possible. The shock is so large that lenders ask for the highest premium. The currency loses ", tenth(size(d.now("e_crisis"))), " percent, and output is ", tenth(d.now("Y_crisis")), " percent.")),
            otherwise=words("One outcome is possible. Lenders ask for a premium of ", tenth(d.now("f_middle")), " points, the currency loses ", tenth(size(d.now("e_middle"))), " percent, and output is ", tenth(d.now("Y_middle")), " percent. Each round of fear is weaker than the one before, so the fall ends."),
        )  # fmt: skip

    def _draw_feedback(self) -> Graph:
        """The fall that people see, and the fall that their fear produces: Figure K.14."""
        d = Losses(self)
        letters = [i for i in self.keywords if i in d.now_numbers]
        d.shift = letters
        worst = calc("most", size(d.now("n (i − F) − z")), size(d.start("n (i − F) − z")))
        right = level(40, calc("*", worst, 1.15))
        low = minus(level(8, calc("*", calc("most", d.now("n i − z"), d.start("n i − z")), 1.2)))
        follows = "z − n i + n min(F, max(0, φ (d seen − h)))"
        x = d.sweep("seen", low, right, "seen", 120, even=True)
        d.line([low, right], [low, right], GRAY, "both falls are equal", width=1.6, dash="dot")
        d.note(right, right, "both are equal", QUIET, xanchor="right", yanchor="top", xshift=-22, yshift=6)
        new, old = d.sweep("seen", low, right, follows, 120, even=True), d.sweep("seen", low, right, follows, 120, even=True, start=True)
        hover = "people see a fall of %{x:.3~g} percent<br>and it produces %{y:.3~g} percent"
        d.old(x, old, new, BLUE, hover)
        d.line(x, new, BLUE, hover)
        d.note(right, calc("last", new), "the fall that follows", BLUE, xanchor="right", yanchor="top", yshift=-5)
        for state, color, name in (("calm", INK, "calm"), ("middle", GAP, "border"), ("crisis", INK, "crisis")):
            here = self._is(d, state)
            of = {"calm": "z − n i", "middle": "−(n i − z + n φ h) / (1 − n φ d)", "crisis": "z − n (i − F)"}[state]
            at = d.now(of)
            inside = both(here, calc("-", right, at))
            d.dot(at, at, name if state != "middle" else if_positive(both(self._is(d, "calm"), self._is(d, "crisis")), "border", "outcome"), "top left", color, words(f"<b>{name}</b><br>fall of the currency: ", at, " percent<br>output: ", d.now(f"Y_{state}"), " percent"), symbol="circle" if state != "middle" else "square", visible=if_positive(inside, True, False))
        d.layout["xaxis"] = axis("Fall of the currency that people see (percent)", range=[low, right])
        d.layout["yaxis"] = axis("Fall that follows (percent)", range=[low, right])
        d.layout["margin"] |= {"r": 24}
        s = Steps(d, ())
        s.start("Start", "Where the curve crosses the dotted line, a fall produces exactly itself. Only there can the currency stay.")
        for i in letters:
            s.round([i])
            up, down, lesson = self.WHY[i]
            s.step("shift", "The curve moves", words(moves(d, i, words(up, ": ", change(d, i), ". "), words(down, ": ", change(d, i), ". ")), lesson), again=AGAIN)
            s.step("end", "The outcomes", self._told(d))
        s.finish()
        return d.finish(words("When fear feeds itself in ", d.place()), d.story([], letters, "Move d from 0.6 down to 0.2. How many outcomes are left?", [], self._told(d)), d.sliders(letters), [*d.equation("circle"), *d.equation("critical"), *d.equation("critical_fear")])  # fmt: skip

    def _draw_debt(self) -> Graph:
        """Output in the worst outcome, for every debt in foreign money, and for three sizes of the shock: Figure K.15."""
        d = Losses(self)
        letters = [i for i in self.keywords if i in d.now_numbers]
        d.shift = [i for i in letters if i != "d"]
        right = level(0.8, calc("*", calc("most", d.now("d"), d.start("d")), 1.1))

        def worst(of, z: str) -> dict:
            """Output with the largest fall that reproduces itself, for a list of debts or for one."""
            crisis, calm = f"(n (i − F) − {z})", f"(n i − {z})"
            deep = calc("above", of(f"φ (−d {crisis} − h) − F + 0.000000001"), 0)
            still = calc("above", of(f"h + d {calm} + 0.000000001"), 0)
            some = calc("*", calc("-", 1, deep), calc("-", 1, still))
            middle = f"(({calm} + n φ h) / (1 − n φ d + 0.0000001))"
            parts = [
                calc("*", deep, of(f"(−b_i (i + F) − (b_e − β d) {crisis}) / (1 + b_y)")),
                calc("*", calc("*", calc("-", 1, deep), still), of(f"(−b_i i − (b_e − β d) {calm}) / (1 + b_y)")),
                calc("*", some, of(f"(−b_i (i + φ (−d {middle} − h)) − (b_e − β d) {middle}) / (1 + b_y)")),
            ]
            return calc("+", calc("+", parts[0], parts[1]), parts[2])

        x = d.sweep("d", 0, right, "d", 160, even=True)
        olds, news = [], []
        for z, color, name in (("z", BLUE, words("shock of ", d.now("z"), " percent")), ("20", INK, "shock of 20 percent")):
            new, old = (worst(lambda t, k=k: d.sweep("d", 0, right, t, 160, even=True, **k), z) for k in ({}, {"start": True}))
            hover = "debt: %{x:.0%} of GDP<br>output in the worst outcome: %{y:.3~g} percent"
            if z == "z":
                d.old(x, old, new, color, hover)
            d.line(x, new, color, hover, width=2.6 if z == "z" else 1.8)
            d.note(0, pick_first(new), name, color, xanchor="left", xshift=6, yanchor="bottom" if z != "z" else "top", yshift=3 if z != "z" else -12)
            olds.append(old)
            news.append(new)
        here, was = worst(d.now, "z"), worst(d.start, "z")
        d.old_dot(d.start("d"), was, (d.now("d"), here))
        d.dot(d.now("d"), here, hover=words("debt: ", d.now("d"), " of GDP<br>output in the worst outcome: ", here, " percent"))
        for at, name in ((d.now("critical_fear"), "d* with fear"), (d.now("critical"), "d*")):
            d.line([at, at], [calc("min", [calc("min", n) for n in news]), calc("max", [calc("max", n) for n in news])], GAP, name + ": %{x:.0%} of GDP", width=1.4, dash="dot", visible=if_positive(calc("-", right, at), True, False))
        d.layout["xaxis"] = axis("Debt in foreign money (share of GDP)", range=[0, right], tickformat=".0%")
        d.layout["yaxis"] = axis("Output in the worst outcome (percent)", range=d.range(olds, news, 1.3), **ZERO)
        d.layout["margin"] |= {"r": 24}
        first = words("With a debt of ", tenth(calc("*", d.now("d"), 100)), " percent of GDP, output in the worst outcome is ", tenth(here), " percent. A weaker currency helps exporters and hurts debtors. A small fall hurts when the debt is above ", tenth(calc("*", d.now("critical"), 100)), " percent of GDP, and a large one that frightens lenders already above ", tenth(calc("*", d.now("critical_fear"), 100)), " percent.")
        s = Steps(d, ("d",))
        s.start("Start", words("With a debt of ", d.start("d"), " of GDP, output in the worst outcome is ", tenth(was), " percent."))
        for i in letters:
            s.round([i])
            up, down, lesson = self.WHY[i]
            s.step("along" if i == "d" else "shift", "Another debt" if i == "d" else "The curve moves", words(moves(d, i, words(up, ": ", change(d, i), ". "), words(down, ": ", change(d, i), ". ")), lesson), again=AGAIN)
            s.step("end", "The worst outcome", words(goes("Output in the worst outcome", tenth(was), tenth(here), " percent"), "."))
        s.finish()
        return d.finish(words("Does a weaker currency help or hurt ", d.place(), "?"), d.story([], letters, "Move z to 10. At which debt does a shock change from help into harm?", [], first), d.sliders(letters, ("d",)), [*d.equation("critical"), *d.equation("critical_fear")])  # fmt: skip


def pick_first(values: object) -> dict:
    from pymacro102._live import pick

    return pick(0, values)


def debt_in_foreign_money(
    d: float = 0.6, z: float = 2, i: float = 0, beta: float = 0.75, phi: float = 0.75, h: float = 3, f_max: float = 8, n: float = 3, b_e: float = 1 / 3, b_i: float = 1, b_y: float = 0.25, name: str = "Islandia",
) -> DebtInForeignMoney:  # fmt: skip
    """Crisis 4, Appendix K: firms owe foreign money, so a weaker currency makes them poorer, and fear can feed itself.

    pm.debt_in_foreign_money().plot()                  a large debt and a small shock: a calm outcome and a crisis
    pm.debt_in_foreign_money().change(d=0.2).plot()    a smaller debt: only the calm outcome is left
    pm.debt_in_foreign_money().change(i=1.5).plot()    a defense with a higher interest rate
    pm.debt_in_foreign_money(z=20).table()             a large shock: only the crisis
    pm.debt_in_foreign_money().plot("debt")            output in the worst outcome, for every debt

    A fall of the currency by e percent costs the debtors d × e percent of GDP. Losses above h raise the risk premium by phi points for each
    percent, up to f_max, and a higher premium lowers the currency again.

    d: debt in foreign money as a share of GDP, 0.6 for 60 percent
    z: outside shock that lowers the exchange rate, in percent
    i: change of the interest rate of the central bank, in points
    beta: fall of spending for each percent of GDP of losses
    phi: rise of the risk premium, in points, for each percent of GDP of losses above h
    h: losses that firms can carry before lenders notice, in percent of GDP
    f_max: the highest risk premium, in points
    n: years until people expect the exchange rate to return
    b_e, b_i, b_y: fall of net exports for each percent of e, fall of investment for each point of the interest rate, and rise of imports for each percent of output
    name: the name of the economy

    The table has up to three outcomes. The calm one and the crisis can last, and e_middle is the border between them. An outcome that the
    numbers do not allow is empty. The graphs are "feedback" and "debt". The parameters show how the circle works, and they do not describe a real country,
    so the model has no country=. For real crises with debts in foreign money, use pm.facts.currency_crises.
    """
    return DebtInForeignMoney.make(name, d=d, z=z, i=i, β=beta, φ=phi, h=h, F=f_max, n=n, b_e=b_e, b_i=b_i, b_y=b_y)


