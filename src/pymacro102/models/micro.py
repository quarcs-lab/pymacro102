"""Consumption, investment, and the price of a share: the decisions of households and firms in Chapters 16 and 17.

Interest rates, growth rates, and tax rates are fractions here, as in the book: 0.05 is 5 percent.
"""

from __future__ import annotations

import math

from pymacro102 import _equations as eq
from pymacro102._draw import Drawing
from pymacro102._facts import Real, Usual, refuse
from pymacro102._live import Engine, Graph, calc, if_positive, level, when, words
from pymacro102._look import BLUE, GAP, INK, axis
from pymacro102._say import first_of, hundredth, percent
from pymacro102._steps import Steps, both, change, differ, goes, moves, neither, size, together
from pymacro102._words import the
from pymacro102.models._make import Book, bar
from pymacro102.models.diagram import AGAIN, Line, before_and_after, cross
from pymacro102.models.microdata import (
    cost_beside_data,
    firm_numbers,
    household_numbers,
    saving_graph,
    share_numbers,
    shares_beside_data,
)

# Numbers without a meaning -------------------------------------------------------------------------
# A slider can reach numbers for which a formula still gives a number, and the number means nothing: a share with a price
# below zero. There, the graph draws nothing, and its text says why.


class Axes(Drawing):
    """A result without a value does not count for the size of an axis."""

    sees: object = 1  # positive while the result has a value

    def range(self, starts: list, nows: list, room: float = 1.25) -> list:
        return super().range(starts, [n if isinstance(n, dict) and n.get("$") == "sweep" else if_positive(self.sees, n, 0) for n in nows], room)

    def curve(self, x: str, y: str, guess: float | None = None, **more) -> Graph:
        """A rate of growth on the horizontal axis goes from a small fall up to its limit, and not from −500 to 500 percent."""
        limit = self.model.growth.get(x)
        if limit and "ends" not in more and y in self.model._bounds():
            now, start = self.now(x), self.start(x)
            near = [calc("*", calc("+", f(x), f(limit)), 0.5) for f in (self.now, self.start)]
            right = calc("most", calc("-", calc("least", self.now(limit), self.start(limit)), 0.005), calc("most", *near))
            more |= {
                "ends": (calc("least", -0.05, calc("-", calc("least", now, start), 0.01)), right),
                "height": [0, level(3 * (self.model._before or self.model)[y], calc("*", calc("most", 0 if guess is None else guess, if_positive(self.sees, self.now(y), 0)), 1.2))],
            }
        return super().curve(x, y, guess, **more)


class Bounded(Book):
    """A model in which a result has a meaning only while another number is not below zero."""

    bounds: dict[str, str] = {}  # the result, and the number that must not be below zero
    growth: dict[str, str] = {}  # a rate of growth, and the rate that it cannot reach

    def _bounds(self) -> dict[str, str]:
        """An equation that only the student has keeps its own numbers."""
        return self.bounds if self._as_taught() or self._library() is not None else {}

    def _bounded(self, engine: Engine | None) -> None:
        for letter, test in self._bounds().items() if engine else ():
            for step in engine.steps:
                if step.get("set") == letter:  # the root of a number below zero has no value, and 0 times any other root is zero
                    tree = eq.plain(eq.Reader(eq.split(test.translate(eq.TYPED), test), set(self._values), test).whole())
                    step["to"] = ["+", step["to"], ["*", 0.0, ["call", "sqrt", [tree]]]]
        if engine:
            engine._memory.clear()

    def _drawing(self, x: str = "", y: str = "", **more) -> Drawing:
        d = Axes(self, **more)
        self._bounded(d.engine)
        self._bounded(d.before)
        if y in self._bounds():
            d.sees = calc("+", d.now(self.bounds[y]), 1e-12)
        return d

    def _draw_bars(self, models: list, y: str | None = None) -> Graph:
        made = super()._draw_bars(models, y)
        self._bounded(made._engine)
        letter = eq.greek(y) if isinstance(y, str) else ""
        if letter in self._bounds():
            story = made._picture.story
            for m in models:
                d = Drawing(m)
                if d.value_of(d.now(self.bounds[letter])) < -1e-12:
                    story["still"] = words(story["still"] or "", f" There is no bar for {the(m.place)}. ", m._no_value(letter))
        return made

    def _no_value(self, y: str) -> str:
        """Why the result y has no value there."""
        return ""

    def _plot(self, graph, x, y) -> Graph:
        made = super()._plot(graph, x, y)
        if (x is not None or y is not None) and isinstance(y, str) and (y := eq.greek(y)) in self._bounds():
            self._says_why(made, y)
        return made

    def _says_why(self, made: Graph, y: str) -> Graph:
        """The reason stands before "The model has no answer for these numbers", and there are no steps."""
        test = Drawing(self).now(self.bounds[y])
        story, steps = made._picture.story, made._picture.steps
        story["first"] = if_positive(calc("+", test, 1e-12), story["first"] or "", self._no_value(y))
        if steps:
            steps |= {"able": all_the_way(Drawing(self), self.bounds[y], steps), "why": "With one of these changes, the model has no answer."}
        return made


def all_the_way(d: Drawing, source: str, steps: dict) -> object:
    """Positive when a number is not below zero at the start, and after each of the changes that the steps tell one by one."""
    rounds = [r["letters"] for r in steps["rounds"] if not r.get("whole")]
    waits = [[i for later in rounds[k:] for i in later] for k in range(1, len(rounds) + 1)]
    return calc("+", both(d.start(source), *(d.now(source, start=w) for w in waits)), 1e-12)


def trend(d: Drawing, letter: str, rise: tuple, fall: tuple) -> tuple[object, object]:
    """The words for a rate of growth that rose or fell. A rate below zero is a fall, so "grows more slowly" is wrong there.

    rise: now it is zero, still below zero, above zero for the first time, or it was above zero before.
    fall: now it is zero, it was below zero before, it is below zero for the first time, or still above zero.
    """
    if letter not in d.now_numbers:
        return "", ""
    now, start = d.now(letter), d.start(letter)
    zero, below, was_below = calc("-", 1e-9, size(now)), calc("*", now, -1), calc("*", start, -1)
    up = first_of((zero, rise[0]), (below, rise[1]), (calc("+", was_below, 1e-9), rise[2]), otherwise=rise[3])
    down = first_of((zero, fall[0]), (both(below, calc("-", was_below, 1e-9)), fall[1]), (below, fall[2]), otherwise=fall[3])
    return up, down


def rounded(x: object) -> dict:
    """Two decimals inside a sentence, and more when the number would look like zero."""
    return if_positive(calc("-", size(x), 5e-3), hundredth(x), x)

# Consumption ---------------------------------------------------------------------------------------


class Consumption(Bounded):
    """A household with income today and in the future chooses how much to consume today."""

    function = "consumption"
    keywords = ("y_today", "y_future", "f_today", "R", "β", "b_max")
    arguments = {"β": "beta"}
    optional = {"b_max": lambda m: math.ceil(max(m["y_future"], m["y_future"] / (1 + m["R"])))}  # a loan that the future income can pay back
    example = "c_today = X / (1 + β)"
    positive = ("β",)
    limits = {
        "y_today": (0, None, "It is an income, so it is zero or more."),
        "y_future": (0, None, "It is an income, so it is zero or more."),
        "R": (-0.9, 5, "It is a fraction, so 5 percent is R=0.05."),
        "β": (0.05, 2, "It is the weight of the future. With beta=1, the household values both periods in the same way."),
        "b_max": (0, None, "It is the largest loan, so it is zero or more. With b_max=0, the household cannot borrow."),
    }
    meaning = {
        "y_today": "labor income today",
        "y_future": "labor income in the future",
        "f_today": "financial wealth today",
        "R": "real interest rate",
        "β": "weight of the future",
        "b_max": "largest loan that the household can get",
        "X": "total wealth",
        "c_today": "consumption today",
        "c_future": "consumption in the future",
        "f_future": "wealth carried into the future (a debt when it is negative)",
        "saving": "saving today (income minus consumption)",
        "wish": "consumption today without the borrowing constraint",
    }
    shown = {
        "y_today": (r"y_{\text{today}}", "y<sub>today</sub>"), "y_future": (r"y_{\text{future}}", "y<sub>future</sub>"), "f_today": (r"f_{\text{today}}", "f<sub>today</sub>"), "β": (r"\beta", "β"),
        "b_max": (r"b_{\text{max}}", "b<sub>max</sub>"), "X": bar("X"), "c_today": (r"c_{\text{today}}", "c<sub>today</sub>"), "c_future": (r"c_{\text{future}}", "c<sub>future</sub>"),
        "f_future": (r"f_{\text{future}}", "f<sub>future</sub>"), "saving": (r"\text{saving}", "saving"), "wish": (r"c_{\text{wish}}", "c<sub>wish</sub>"),
    }  # fmt: skip
    axes = (("y_today", "c_today"), ("y_future", "c_today"), ("R", "c_today"), ("R", "c_future"), ("β", "c_today"), ("R", "saving"))
    reach = {"y_today": (0.1, 6.0), "y_future": (0.0, 10.0), "f_today": (0.0, 4.0), "R": (0.0, 1.0), "β": (0.5, 1.5), "b_max": (0.0, 4.0)}
    graphs = {"budget": "_draw_budget", "consumption function": "_draw_function", "data": "_draw_data"}
    worlds = ("data",)
    real_letters = ("y_future", "R")
    main = "c_today"

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        rows = ["X = f_today + y_today + y_future / (1 + R)"]
        if "b_max" in letters:
            rows += ["wish = X / (1 + β)", "c_today = min(wish, f_today + y_today + b_max)"]
        else:
            rows += ["c_today = X / (1 + β)"]
        return [*rows, "f_future = f_today + y_today − c_today", "c_future = (1 + R) f_future + y_future", "saving = y_today − c_today"]

    def _solve(self) -> None:
        super()._solve()
        v = self._values
        if v.get("X", 1) <= 0:
            raise ValueError("Total wealth has to be positive, or the household has nothing to consume. Raise an income or the financial wealth.")
        if {"f_today", "y_today", "b_max"} <= set(v) and v["f_today"] + v["y_today"] + v["b_max"] <= 0:
            raise ValueError("The household cannot pay for any consumption today, because its wealth, its income of today, and its largest loan together are not above zero. Raise y_today, f_today, or b_max.")

    @property
    def bounds(self) -> dict[str, str]:
        """Consumption today is above zero when the household has some wealth, and can use some of it today."""
        some = "min(X, f_today + y_today + b_max)" if "b_max" in self._numbers else "X"
        return dict.fromkeys(("c_today", "f_future", "c_future", "saving"), some)

    def _no_value(self, y: str) -> str:
        return "With these numbers, the household cannot pay for any consumption today."

    REASONS = {
        "y_today": ("Income today is higher", "Income today is lower"),
        "y_future": ("Income in the future is higher", "Income in the future is lower"),
        "f_today": ("The household has more financial wealth", "The household has less financial wealth"),
        "R": ("The interest rate is higher", "The interest rate is lower"),
        "β": ("The household gives more weight to the future", "The household gives less weight to the future"),
        "b_max": ("Banks give larger loans", "Banks give smaller loans"),
    }  # fmt: skip

    def _why(self, d: Drawing, letter: str, binds: object, was_bound: object) -> object:
        """Why consumption changes. It depends on the borrowing constraint, before this change and after it."""
        spread = "One more unit today raises total wealth by one unit, and the household spreads it over both periods."
        cancel = "With log utility, the substitution effect and the income effect cancel out"

        def wealth_effect(way: str, rate: str) -> str:
            return f"The present value of future income {way}, so total wealth {way}, and consumption today {way} too. This is the wealth effect. For a given total wealth, {rate} rate does not change consumption today: {cancel[0].lower()}{cancel[1:]}."

        free = {
            "y_today": spread,
            "f_today": spread,
            "y_future": "Future income is part of total wealth, so it changes consumption today too.",
            "R": if_positive(
                calc("-", d.now("y_future"), 1e-9),
                moves(d, "R", wealth_effect("falls", "a higher"), wealth_effect("rises", "a lower")),
                f"There is no future income, so total wealth stays the same. {cancel}, so consumption today stays the same.",
            ),
            "β": "Total wealth is the same. Only the split between the two periods changes.",
            "b_max": "",
        }[letter]  # fmt: skip
        bound = {
            "y_today": ("The household cannot borrow as much as it wants, so it consumes all of the additional money today.", "The household cannot borrow as much as it wants, so its consumption today falls by the whole amount."),
            "y_future": ("The household would like to consume more today, but it cannot borrow more, so only consumption in the future changes.",) * 2,
            "R": ("The borrowing constraint binds, so consumption today cannot change. The loan costs more, so less is left for the future.", "The borrowing constraint binds, so consumption today does not change. The loan costs less, so more is left for the future."),
            "b_max": ("The household wants this larger loan, so it consumes more today and less in the future.", "The household wants a larger loan than this, so it has to consume less today, and it has more in the future."),
            "β": ("", ""),
        }  # fmt: skip
        return if_positive(
            binds,
            if_positive(was_bound, moves(d, letter, *bound["y_today" if letter == "f_today" else letter]), "Now the household would like to borrow more than it can, so the borrowing constraint binds. It consumes all that it can today."),
            if_positive(was_bound, "Now the household does not want to borrow more than it can, so the constraint does not bind any more. It follows the Euler equation again.", free),
        )  # fmt: skip

    def _told(self, d: Drawing) -> dict:
        carried, wealth, saving = d.now("f_future"), d.now("f_today"), d.now("saving")
        none, has, owes = calc("-", 1e-6, size(carried)), calc("-", wealth, 1e-9), calc("-", calc("*", wealth, -1), 1e-9)
        back = rounded(d.now("(1 + R) f_future"))
        future = first_of(
            (none, if_positive(calc("-", size(wealth), 1e-9), " It carries neither wealth nor debt into the future.", " It neither saves nor borrows.")),
            (carried, if_positive(calc("-", size(wealth), 1e-9), words(" It carries a financial wealth of ", rounded(carried), " into the future."), words(" It saves ", rounded(carried), " for the future."))),
            (owes, words(" It carries a debt of ", rounded(size(carried)), " into the future, and it then has to pay back ", size(back), ".")),
            otherwise=words(" It borrows ", rounded(size(carried)), ", and in the future it has to pay back ", size(back), "."),
        )  # fmt: skip
        flow = if_positive(calc("most", has, owes), words(" Its saving today, income minus consumption, is ", rounded(saving), "."), "")
        bound = ""
        if "b_max" in d.now_numbers:
            bound = if_positive(calc("-", d.now("wish"), calc("+", d.now("c_today"), 5e-4)), words(" The borrowing constraint binds: the household would like to consume ", hundredth(d.now("wish")), " today."), "")
        told = words(before_and_after(("consumption today", hundredth(d.start("c_today")), hundredth(d.now("c_today")), "")), "Total wealth is ", hundredth(d.now("X")), ". The household consumes ", hundredth(d.now("c_today")), " today and ", hundredth(d.now("c_future")), " in the future.", future, flow, bound)
        return if_positive(calc("-", d.now(self.bounds["c_today"]), 1e-9), told, words(self._no_value("c_today"), " The model has no answer here. Move a slider back."))

    def _draw_budget(self) -> Graph:
        """The budget line, the best indifference curve, and the choice of the household."""
        d = Drawing(self)
        letters = [i for i in self.keywords if i in d.now_numbers]
        right = level(1.15 * d.number("X"), calc("*", d.now("X"), 1.1))
        top = level(1.15 * d.number("(1 + R) X"), calc("*", d.now("(1 + R) X"), 1.1))
        budget = "y_future + (1 + R) (f_today + y_today − c)"
        low, income = calc("*", right, 0.06), d.now("f_today + y_today")
        line = d.pair("", budget, budget, "c", (0, right), top, BLUE, "budget line", "c today = %{x:.3~g}<br>c future = %{y:.3~g}", pivot=income, ways=("to the right", "to the left"))
        lives = calc("-", d.now(self.bounds["c_today"]), 1e-9)  # with log utility, a household without any consumption today has no best plan
        d.pair("", "c_future (c_today / c)^(1 / β)", "c_future (c_today / c)^(1 / β)", "c", (low, right), top, INK, "indifference curve", "the same utility<br>c today = %{x:.3~g}<br>c future = %{y:.3~g}", pivot=d.now("c_today"), straight=False, even=False, ways=("to a higher level", "to a lower level"))
        d.data[-1]["visible"] = if_positive(lives, True, False)
        x0, y0, x1, y1 = d.start("c_today"), d.start("c_future"), d.now("c_today"), d.now("c_future")
        with d.part("income"):
            d.dot(income, d.now("y_future"), if_positive(calc("-", calc("size", calc("-", income, x1)), calc("*", right, 0.12)), "income", ""), "top right", GAP, words("without a loan, and with nothing carried into the future<br>today: ", d.now("f_today + y_today"), "<br>future: ", d.now("y_future")), symbol="square")
        if "b_max" in d.now_numbers:
            wall = d.now("f_today + y_today + b_max")
            seen = calc("-", right, wall)
            d.line([wall] * 2, [0, top], GAP, "largest consumption today: %{x:.3~g}", width=1.4, dash="dot", visible=if_positive(seen, True, False))
            d.note(wall, top, if_positive(seen, "borrowing constraint", ""), GAP, xanchor="left", yanchor="top", xshift=5)
        with d.part("was"):
            d.old_dot(x0, y0, (x1, y1), hover=words("c today = ", x0, "<br>c future = ", y0))
        with d.part("guides"):
            d.line([x1, x1, 0], [0, y1, y1], INK, "", width=1.1, dash="dot", visible=if_positive(lives, True, False))
        with d.part("loan"):  # the way from the income to the choice: a loan to the right, and wealth for the future to the left
            carried = calc("-", income, x1)
            wide = both(lives, calc("-", size(carried), calc("*", right, 0.01)))
            what = if_positive(carried, "for the future: ", if_positive(calc("*", d.now("f_today"), -1), "debt: ", "loan: "))
            d.line([income, x1], [0, 0], GAP, words(what, size(carried)), width=9, visible=if_positive(wide, True, False), cliponaxis=False)
            d.note(calc("*", calc("+", income, x1), 0.5), 0, if_positive(both(wide, calc("-", size(carried), calc("*", right, 0.12))), words(what, rounded(size(carried))), ""), GAP, yanchor="bottom", yshift=7)
        with d.part("point"):
            d.dot(x1, y1, words("(", hundredth(x1), ", ", hundredth(y1), ")"), "top right", hover=words("<b>choice</b><br>c today = ", x1, "<br>c future = ", y1), visible=if_positive(lives, True, False))
        d.layout["xaxis"] = axis("Consumption today", range=[0, right])
        d.layout["yaxis"] = axis("Consumption in the future", range=[0, top])
        d.layout["margin"] |= {"r": 24}
        s = Steps(d, ("c",))
        binds, was_bound = ((calc("-", f("wish"), calc("+", f("c_today"), 5e-4)) for f in (d.now, d.start)) if "b_max" in d.now_numbers else (-1, -1))
        s.start("Start: the choice", if_positive(was_bound, words("The household would like to consume ", hundredth(d.start("wish") if "b_max" in d.now_numbers else 0), " today, but it cannot borrow so much. So it chooses the last point that it can reach: ", hundredth(x0), " today and ", hundredth(y0), " in the future."), words("The household chooses the point of its budget line that touches the highest indifference curve: ", hundredth(x0), " today and ", hundredth(y0), " in the future.")))
        did = line.did(income, top)
        held = {"old": ("point", "guides"), "hide": ("was", "loan")}
        for i in letters:
            s.round([i])
            up, down = self.REASONS[i]
            why = self._why(d, i, binds, was_bound)
            reason = words(moves(d, i, words(up, ": ", change(d, i), ". "), words(down, ": ", change(d, i), ". ")))
            s.step("shift", "Shift of the budget line", words(reason, "The whole budget line shifts ", if_positive(did["jump"], "to the right", "to the left"), ", and its slope stays the same."), both(did["shifts"], neither(did["turns"])), again=AGAIN, **held)
            s.step("turn", "Turn of the budget line", words(reason, "The budget line turns around the point where the household carries neither wealth nor debt into the future, and ", did["tilts"], "."), did["turns"], again=AGAIN, **held)
            s.step("plain", "The budget line stays", words(reason, "The budget line does not move."), neither(did["moves"]), again=AGAIN, **held)
            with s.drawn():
                s.arrow([x0, x1], [y0, y1], "jump")
            moved = calc("most", differ(x1, x0), differ(y1, y0))
            s.step("end", "New choice", words(why, " ", goes("Consumption today", hundredth(x0), hundredth(x1)), ", and ", goes("consumption in the future", hundredth(y0), hundredth(y1)), "."), moved)
            s.step("plain", "The choice stays", "The best point is the same as before.", neither(moved))
        if len(letters) > 1:
            together(s, d, letters, goes("consumption today", hundredth(x0), hundredth(x1)), ", and ", goes("consumption in the future", hundredth(y0), hundredth(y1)))
        s.finish()
        d.steps |= {"able": calc("-", all_the_way(d, self.bounds["c_today"], d.steps), 1e-9), "why": "With one of these changes, the household cannot pay for any consumption today."}
        return d.finish(words("The choice of a household in ", d.place()), d.story([], letters, "Raise y_today by one unit. By how much does consumption today rise?", [], self._told(d)), d.sliders(letters), [*d.equation("X"), *d.equation("c_today"), *d.equation("f_future"), *d.equation("c_future")])  # fmt: skip

    def _draw_function(self) -> Graph:
        """Consumption today for every income of today."""
        d = self._drawing()
        right = level(8, calc("*", d.now("y_today"), 1.15))
        d.line([0, right], [0, right], GAP, "consumption = income<br>%{x:.3~g}", width=1.4, dash="dot")
        made = d.curve("y_today", "c_today", ends=(0, right), height=[0, level(8, calc("*", d.now("c_today", at={"y_today": right}), 1.1))], title=words("The consumption function of ", d.place()), still="Raise y_today by one unit, and then y_future. How much does consumption today change?",
            reasons={i: (*v, "") for i, v in self.REASONS.items()})  # fmt: skip
        made._picture.legend = [*made._picture.legend, {"mark": "dots", "text": "consumption equal to labor income", "color": GAP, "show": True}]
        return self._says_why(made, "c_today")

    def _draw_data(self, country: str | None = None) -> Graph:
        """The saving rate of households beside the growth of income, in many countries."""
        return saving_graph(self, country)


def consumption(
    y_today: float = 1, y_future: float = Usual(5), f_today: float = 0, R: float = Usual(0.05), beta: float = 1, b_max: float | None = None, name: str | None = None,
    country: str | None = None, start: int | None = None, end: int | None = None, data: object = None,
) -> Consumption:  # fmt: skip
    """The model of consumption of Chapter 16: a household spreads its total wealth over today and the future.

    pm.consumption().plot()                             the budget line and the choice of the household
    pm.consumption().change(y_today=2).plot()           more income today, and one half of it is saved
    pm.consumption().change(R=0.5).plot()               a higher interest rate
    pm.consumption().change(b_max=0).plot()             a household that cannot borrow
    pm.consumption().plot("consumption function")       consumption for every income

    With true data:

    japan = pm.consumption(country="Japan")             income that grows as in Japan, and its real interest rate
    japan.plot()                                        the choice of a household with these numbers
    japan.plot("data")                                  growth and the saving rate of households in many countries
    japan.sources()                                     where each number comes from

    y_today: labor income today
    y_future: labor income in the future
    f_today: financial wealth today
    R: real interest rate, such as 0.05 for 5 percent
    beta: weight of the future in the utility of the household. With 1, both periods have the same weight.
    b_max: the largest loan that the household can get. With 0, it cannot borrow. Without it, there is no borrowing constraint.
    name: the name of the economy
    country: a real country, such as "Japan" or "JPN". Then each of the two periods has 10 years. y_future is y_today after 10 years
        of growth, at the average rate of real GDP per person, and R is the real interest rate over 10 years. In countries without
        a short-term interest rate, R keeps the value of the book. No data measure beta and b_max.
    start, end: the first and the last year of the data. Without them, all years since 1990, and since 2000 in the graph "data".
    data: your own table, with the columns year, real_gdp, and population, or short_rate and inflation (percent a year), or all of them.
        For the graph "data", also household_saving (percent of income).

    The graphs are "budget", "consumption function", and "data".
    """
    if country is not None or data is not None or start is not None or end is not None:
        refuse(country, data, y_future=y_future, R=R)
        real = Real(country, start, end, data)
        facts = household_numbers(real, y_today)
        found = {"y_future": y_future, "R": R} | {k: v for k, v in facts.items() if v is not None}
        made = Consumption.make(name or real.country, y_today=y_today, y_future=found["y_future"], f_today=f_today, R=found["R"], β=beta, b_max=b_max)
        return real.tell(made, facts, "Each period has 10 years, and the household expects the growth of the past.")
    return Consumption.make(name or "Islandia", y_today=y_today, y_future=y_future, f_today=f_today, R=R, β=beta, b_max=b_max)


# Investment ----------------------------------------------------------------------------------------


class Investment(Bounded):
    """A firm invests until the marginal product of capital is equal to the user cost of capital."""

    function = "investment"
    keywords = ("R", "d", "g_pk", "τ", "A", "L", "K", "g_K")
    arguments = {"τ": "tau", "g_pk": "gpk"}
    optional = {"τ": 0.0}
    example = "K* = L (A / (3 uc))^(3/2)"
    positive = ("R", "A", "L", "K")
    parts = ("d",)
    limits = {
        "R": (0.0001, 1, "It is a fraction above zero, so 2 percent is R=0.02."),
        "g_pk": (-0.5, 0.5, "It is a growth rate as a fraction, so 2 percent is gpk=0.02."),
        "g_K": (-0.05, 0.5, "It is a growth rate as a fraction, so 2 percent is g_K=0.02."),
        "τ": (0, 0.9, "It is a share of profits, so 35 percent is tau=0.35."),
    }
    also = {"gpk": "g_pk"}
    meaning = {
        "R": "real interest rate",
        "d": "depreciation rate",
        "g_pk": "growth of the price of capital",
        "τ": "corporate income tax rate",
        "A": "productivity",
        "L": "labor",
        "K": "capital that the firm has now",
        "g_K": "growth rate of capital",
        "uc": "user cost of capital",
        "K*": "desired capital",
        "MPK": "marginal product of capital",
        "q": "Tobin's q",
        "investment rate": "investment rate",
    }
    shown = {
        "d": bar("d"), "g_pk": (r"\frac{\Delta p_k}{p_k}", "Δp<sub>k</sub>/p<sub>k</sub>"), "τ": (r"\tau", "τ"), "A": bar("A"), "L": bar("L"), "g_K": ("g_K", "g<sub>K</sub>"), "K*": (r"K^{\text{desired}}", "K<sup>desired</sup>"),
        "investment rate": (r"\frac{I_t}{Y_t}", "I<sub>t</sub>/Y<sub>t</sub>"),
    }  # fmt: skip
    axes = (("R", "K*"), ("τ", "K*"), ("τ", "investment rate"), ("K", "q"), ("K", "MPK"), ("A", "K*"))
    reach = {"R": (0.005, 0.15), "d": (0.02, 0.2), "g_pk": (-0.05, 0.05), "τ": (0.0, 0.6), "A": (0.1, 0.6), "L": 3.0, "K": (0.3, 1.35), "g_K": (0.0, 0.08)}
    graphs = {"diagram": "_draw_diagram", "investment rate": "_draw_rate", "tobin q": "_draw_q"}
    main = "K*"
    called = "investment"
    real_letters = ("R", "τ", "g_K")

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        cost = "uc = (R + d − g_pk) / (1 − τ)" if "τ" in letters else "uc = R + d − g_pk"
        profit = "((1 − τ) MPK − d) / R" if "τ" in letters else "(MPK − d) / R"  # the tax takes a share of the MPK, as in the user cost
        return [cost, "K* = L (A / (3 uc))^(3/2)", "investment rate = (g_K + d) / (3 uc)", "MPK = A / 3 × (L / K)^(2/3)", f"q = {profit}"]

    FREE = "Capital costs nothing to use with these numbers, because its price rises as fast as R + d, or faster. So the firm would want more and more capital, without any limit."
    WASTE = "Here a machine earns less than its depreciation. The formula of q assumes that the firm always replaces the capital that wears out, and then each machine would lose money. A real firm would stop replacing its machines, so its value would not fall below zero. The formula has no meaning here: the firm has far too much capital."
    WITH_TAX = "The book writes q without a tax. Here a tax takes the share τ of what a machine earns, as in the user cost of the book, so q is one exactly when the firm has its desired capital."

    @property
    def bounds(self) -> dict[str, str]:
        # a little below 0.0001, so that no slider and no point of a curve stands exactly on the limit
        return {"K*": "uc − 0.000097", "investment rate": "uc − 0.000097", "q": "(1 − τ) MPK − d" if "τ" in self._numbers else "MPK − d"}

    growth = {"g_pk": "R + d"}

    def _solve(self) -> None:
        n, free = self._numbers, "With these numbers, capital costs nothing to use, because its price rises as fast as R + d, or faster. Choose a lower gpk or a higher R."
        try:
            super()._solve()
        except eq.EquationError:
            if {"R", "d", "g_pk"} <= set(n) and n["R"] + n["d"] - n["g_pk"] < 1e-4:
                raise ValueError(free) from None
            raise
        if self._values.get("uc", 1) < 1e-4:
            raise ValueError(free)
        self.reach = type(self).reach | self._reach_of_capital()

    def _reach_of_capital(self) -> dict[str, tuple[float, float]]:
        """The slider of K goes past the capital at which q is one, and ends before q falls to zero."""
        n = self._numbers
        if not {"R", "d", "A", "L", "K"} <= set(n):
            return {}
        if n["R"] + n["d"] <= 0:
            return {}
        keeps = 1 - n.get("τ", 0)  # what is left of the MPK after the tax
        one, most = (n["L"] * (n["A"] / (3 * cost)) ** 1.5 if cost > 0 else math.inf for cost in ((n["R"] + n["d"]) / keeps, n["d"] / keeps))
        starts = [m._numbers["K"] for m in (self, self._before) if m is not None and "K" in m._numbers]
        return {"K": (min(0.3 * one, *(0.5 * k for k in starts)), min(0.966 * most, 3 * one))}

    def _no_value(self, y: str) -> str:
        if y != "q":
            return self.FREE
        return self.WASTE.replace("Here a", "After the tax, a").replace("depreciation.", "depreciation here.", 1) if "τ" in self._numbers else self.WASTE

    def _plot(self, graph, x, y) -> Graph:
        if (graph, x, y) == (None, "K", "q") and self._bounds():  # near zero, q has no end, so this curve needs its own axes
            return super()._plot("tobin q", None, None)
        return super()._plot(graph, x, y)

    def _shown(self, models: list) -> tuple[list, str]:
        """The formula gives a q below zero for a firm with far too much capital, and a table has to say what it is worth."""
        below = [m for m in models if m._values.get("q", 0) < 0 and self._bounds()]
        taxed = " after the tax" if any(m._numbers.get("τ") for m in below) else ""
        note = f"A q below zero has no meaning. It says that a machine earns less than its depreciation{taxed}, so a real firm would stop replacing its machines." if below else ""
        if any(m._numbers.get("τ") for m in models) and self._as_taught():
            note = f"{note} {self.WITH_TAX if not any(m._numbers.get('g_pk') for m in models) else self.WITH_TAX.partition(', so q is one')[0] + '.'}".strip()
        return super()._shown(models)[0], note

    COSTS = {
        "R": ("The interest rate rises, so the money in a machine could earn more in the bank", "The interest rate falls, so the money in a machine would earn less in the bank"),
        "d": ("A larger share of the capital wears out each year", "A smaller share of the capital wears out each year"),
        "τ": ("The tax takes a larger share of what a machine earns, so a machine has to earn more before the tax", "The tax takes a smaller share of what a machine earns, so a machine can earn less before the tax"),
    }  # fmt: skip

    def _costs(self, d: Drawing) -> dict:
        """The reasons for a new user cost. The price of capital can also fall, and then the firm has a loss."""
        price, sells = "The price of capital is expected to", "when it sells the machine"
        rise = (f"{price} stay the same, so the firm has no loss any more {sells}", f"{price} fall more slowly, so the firm loses less {sells}", f"{price} rise, so the firm gains {sells}", f"{price} rise faster, so the firm gains more {sells}")
        fall = (f"{price} stay the same, so the firm has no gain any more {sells}", f"{price} fall faster, so the firm loses more {sells}", f"{price} fall, so the firm loses {sells}", f"{price} rise more slowly, so the firm gains less {sells}")
        costs = self.COSTS | {"g_pk": trend(d, "g_pk", rise, fall)}
        return {i: costs[i] for i in ("R", "d", "g_pk", "τ") if i in d.now_numbers}

    PRODUCT = {
        "A": ("The firm is more productive, so each unit of capital adds more output", "The firm is less productive, so each unit of capital adds less output"),
        "L": ("The firm has more workers, so each unit of capital adds more output", "The firm has fewer workers, so each unit of capital adds less output"),
    }  # fmt: skip

    def _draw_diagram(self) -> Graph:
        """The marginal product of capital and the user cost: Figures 17.1 and 17.2."""
        d = self._drawing()
        product = Line("MPK", "A / 3 × (L / K)^(2/3)", BLUE, self.PRODUCT, ("The user cost is higher than what the last machines add. The firm lets some capital wear out, until the last unit earns its user cost again.", "The user cost is lower than what one more machine adds. The firm invests, until the last unit earns no more than its user cost."), straight=False, inverse="L (A / (3 level))^(3/2)", word="MPK curve")  # fmt: skip
        cost = Line("user cost", "uc", INK, self._costs(d), ("The user cost is the same. The firm invests, until the last unit of capital earns no more than its user cost.", "The user cost is the same. The firm lets some capital wear out, until the last unit earns its user cost again."), way="up", falls=False, by="x", word="user-cost line")  # fmt: skip
        right = level(2.6 * d.number("K*"), calc("*", d.now("K*"), 1.35))
        top = level(2.6 * d.number("uc"), calc("*", d.now("uc"), 1.35))
        left = calc("*", right, 0.02)
        cross(d, "K*", "uc", [product, cost], ((left, right), (0, top)), ("desired capital", "the user cost"), titles=("Capital, K", "Marginal product and user cost"), on=("K", "uc"), start=words("The firm invests until the marginal product of capital is equal to the user cost. This is the case at a capital of ", hundredth(d.start("K*")), ", where both are ", d.start("uc"), "."))  # fmt: skip
        letters = [i for i in ("R", "d", "g_pk", "τ", "A", "L") if i in d.now_numbers]
        told = words(before_and_after(("desired capital", hundredth(d.start("K*")), hundredth(d.now("K*")), "")), "One unit of capital costs ", percent(d.now("uc")), " percent of its price for each year. The firm wants a capital of ", hundredth(d.now("K*")), ", because the last unit then adds just as much output.")
        costs = calc("+", d.now(self.bounds["K*"]), 1e-12)
        told = if_positive(costs, told, words(self.FREE, " The model has no answer here. Move a slider back."))
        for k in d.parts["guides"][1]:
            d.layout["annotations"][k]["visible"] = if_positive(costs, True, False)
        d.steps |= {"able": all_the_way(d, self.bounds["K*"], d.steps), "why": "With one of these changes, capital costs nothing to use, and the model has no answer."}
        return d.finish(words("Desired capital in ", d.place()), d.story([], letters, "Raise the interest rate. What happens to the capital that the firm wants?", [], told), d.sliders(letters), [*d.equation("uc"), *d.equation("K*")])  # fmt: skip

    def _draw_rate(self) -> Graph:
        """The investment rate for every tax rate, equation (7)."""
        m = self._with({"τ"})
        d = m._drawing()
        why = {i: (*v, "") for i, v in self._costs(d).items()} | {"g_K": ("The firm wants its capital to grow faster", "The firm wants its capital to grow more slowly", "")}
        why["τ"] = (*self.COSTS["τ"], "The user cost is higher, so the firm invests a smaller share of its output.", "The user cost is lower, so the firm invests a larger share of its output.")
        why["d"] = ("A larger share of the capital wears out each year", "A smaller share of the capital wears out each year", "Worn capital has to be replaced, but the user cost changes too.")
        made = d.curve("τ", "investment rate", ends=(0, 0.8), height=[0, level(0.5, calc("*", d.now("investment rate", at={"τ": 0}), 1.2))], title=words("The investment rate and the corporate tax in ", d.place()), reasons=why, still=if_positive(calc("-", d.start("τ"), 0.75), "Lower tau. What happens to the share of its output that the firm invests?", "Raise tau. What happens to the share of its output that the firm invests?"))  # fmt: skip
        return m._says_why(made, "investment rate")

    def _draw_q(self) -> Graph:
        """Tobin's q for every capital of the firm, equation (12). The firm keeps its capital constant."""
        d = self._drawing()
        if "τ" in d.now_numbers:  # the slider of the tax ends before the machines earn less than their depreciation
            both_ = [m for m in (self, self._before) if m is not None]
            most = min(1 - m["d"] / m["MPK"] for m in both_)
            if most > 0:
                self.reach = self.reach | {"τ": (0.0, max(min(0.6, 0.95 * most), *(m._numbers.get("τ", 0) for m in both_)))}
        right = level(2.5, calc("*", d.now("K"), 1.2))
        # without a change of the price of capital, q is one at desired capital
        other = calc("-", size(d.now("g_pk")), 1e-9) if "g_pk" in d.now_numbers else -1
        d.line([0, right], [1, 1], GAP, if_positive(other, "q = 1", "q = 1: the firm has its desired capital"), width=1.4, dash="dot")
        q = d.now("q")
        at_one = calc("-", 5e-3, size(calc("-", q, 1)))
        still = if_positive(at_one, "Lower K. What happens to q, and what does the stock market tell the firm?", "At which capital is q equal to one?")
        made = d.curve("K", "q", ends=(calc("least", 0.2, calc("*", d.now("K"), 0.8)), right), height=[0, level(8, calc("*", q, 1.2))], title=words("Tobin's q in ", d.place()), still=still, reasons={
            "K": ("The firm has more capital", "The firm has less capital", "The last machine adds less output, so the stock market value of each machine is lower.", "The last machine adds more output, so the stock market value of each machine is higher."),
            "R": ("The interest rate is higher", "The interest rate is lower", "The market discounts the profits of a machine more strongly.", "The market discounts the profits of a machine less strongly."),
            "τ": ("The tax takes a larger share of what a machine earns", "The tax takes a smaller share of what a machine earns", "Less profit is left for the owners, so the stock market value of each machine is lower.", "More profit is left for the owners, so the stock market value of each machine is higher."),
            "d": ("A larger share of the capital wears out each year", "A smaller share of the capital wears out each year", ""), **{i: (*v, "") for i, v in self.PRODUCT.items()},
        })  # fmt: skip
        told = if_positive(at_one, "q is one: the firm has its desired capital.", if_positive(calc("-", q, 1), "q is above one: the stock market pays more for the firm than its capital costs, so the firm should invest.", "q is below one: the firm is worth less than its capital costs, so it should not replace all of the capital that wears out."))
        only = "This q leaves out the change of the price of capital, as in the book. With it, the desired capital is not where q is one."
        if "τ" in self._numbers:
            made._picture.source = self.WITH_TAX if not self._numbers.get("g_pk") else self.WITH_TAX.partition(", so q is one")[0] + "."
        story, begin = made._picture.story, self._before or self
        story["first"] = when("any", "", if_positive(other, only, ""))
        story["notes"] = [*story["notes"], {"moved": [i for i in self.keywords if i in d.now_numbers], "text": if_positive(other, only, told)}]
        if begin["q"] < 0:  # there is no q at the start, so nothing rises or falls from there
            story["outcomes"], story["tell"] = [], [if_positive(calc("+", d.now(self.bounds["q"]), 1e-12), words("Tobin's q is ", q), "?")]
        return self._says_why(made, "q")

    def _draw_data(self) -> Graph:
        """The user cost with the numbers of each year, beside the investment of a real country."""
        return cost_beside_data(self)


def investment(
    R: float = Usual(0.02), d: float = 0.08, gpk: float = 0, tau: float | None = None, A: float = 0.3, L: float = 1, K: float = Usual(1), g_K: float = Usual(0.02), name: str | None = None,
    country: str | None = None, start: int | None = None, end: int | None = None, data: object = None,
) -> Investment:  # fmt: skip
    """The model of investment of Chapter 17: a firm invests until the marginal product of capital is equal to its user cost.

    pm.investment().plot()                          the MPK curve, the user cost, and desired capital
    pm.investment().change(R=0.04).plot()           a higher interest rate
    pm.investment().change(tau=0.35).plot()         a corporate income tax
    pm.investment().plot("investment rate")         the investment rate for every tax rate
    pm.investment().change(K=0.5).plot("tobin q")   a firm with too little capital

    With true data:

    japan = pm.investment(country="Japan")                    the interest rate, the tax, and the growth of capital
    japan.plot("data")                                        the user cost of each year beside investment
    pm.investment().plot("data", country="United States")     the same graph for another country
    japan.sources()                                           where each number comes from

    All rates are fractions: 0.02 is 2 percent.

    R: real interest rate
    d: depreciation rate
    gpk: growth of the price of capital, the capital gain that the firm expects
    tau: corporate income tax rate, such as 0.35 for 35 percent. Without it, there is no tax.
    A: productivity
    L: labor
    K: capital that the firm has now. It counts only for the marginal product of today and for q, which is the q of a firm
        that keeps its capital constant. With far too much capital, a machine earns less than its depreciation, and this q has no meaning.
        With a tax, q = ((1 - tau) MPK - d) / R. The book writes q without a tax.
    g_K: growth rate of capital, for the investment rate
    name: the name of the economy
    country: a real country, such as "Japan" or "JPN". Then R is the average short-term interest rate after the inflation of the GDP
        deflator (51 countries), tau is the average corporate tax rate of the central government (33 countries), and g_K is the
        average growth rate of capital. K is the capital that the firm wants with these numbers. A number without data keeps the value of the book, and so does an R that would not be above zero.
    start, end: the first and the last year of the data. Without them, all years since 1990. The tax rates begin in 2000.
    data: your own table, with the column year and one or more of these: short_rate with deflator_inflation (percent a year),
        corporate_tax (percent), and real_capital. For the graph "data", also investment (percent of GDP).

    The graphs are "diagram", "investment rate", "tobin q", and with a country also "data".
    """
    if country is not None or data is not None or start is not None or end is not None:
        real = Real(country, start, end, data)
        facts, note = firm_numbers(real)
        measured = {i: v for i, v in {"R": R, "tau": tau, "g_K": g_K}.items() if facts["τ" if i == "tau" else i] is not None}
        refuse(country, data, **measured)
        found = {"R": R, "τ": tau, "g_K": g_K} | {k: v for k, v in facts.items() if v is not None}
        rates = {"R": found["R"], "d": d, "g_pk": gpk, "τ": found["τ"], "A": A, "L": L}
        begins = isinstance(K, Usual)  # as in the book, the firm begins with the capital that it wants
        if begins:
            K = float(f"{Investment.make(name or real.country, **rates, K=1, g_K=found['g_K'])['K*']:.4g}")
        made = Investment.make(name or real.country, **rates, K=K, g_K=found["g_K"])
        return real.tell(made, facts, note, {"K": "the capital that the firm wants with these numbers"} if begins else None)
    return Investment.make(name or "Islandia", R=R, d=d, g_pk=gpk, τ=tau, A=A, L=L, K=K, g_K=g_K)


# The price of a share ------------------------------------------------------------------------------


class StockPrice(Bounded):
    """The price of a share is the present value of its dividends."""

    function = "stock_price"
    keywords = ("dividend", "R", "g", "payout")
    example = "p_s = dividend / (R − g)"
    positive = ("dividend", "R")
    limits = {
        "R": (0.001, 1, "It is a fraction above zero, so 5 percent is R=0.05."),
        "g": (-0.5, 0.5, "It is a growth rate as a fraction, so 2 percent is g=0.02."),
        "payout": (0.01, 1, "It is the share of earnings that the firm pays as dividends, so it is between zero and one."),
    }
    meaning = {
        "dividend": "dividend of this year",
        "R": "interest rate, the return that investors ask for",
        "g": "growth rate of the dividend",
        "payout": "share of earnings paid as dividends",
        "p_s": "price of a share",
        "yield": "dividend yield",
        "PE": "price-earnings ratio",
    }
    shown = {"dividend": (r"\text{dividend}", "dividend"), "payout": (r"\text{payout}", "payout"), "yield": (r"\text{dividend yield}", "dividend yield"), "PE": (r"\frac{p_s}{\text{earnings}}", "p<sub>s</sub>/earnings"), "p_s": ("p_s", "p<sub>s</sub>")}
    rows = ["p_s = dividend / (R − g)", "yield = dividend / p_s", "PE = payout / (R − g)"]
    axes = (("R", "p_s"), ("g", "p_s"), ("R", "PE"), ("g", "PE"))
    reach = {"dividend": 3.0, "R": (0.03, 0.12), "g": (-0.02, 0.03), "payout": (0.2, 1.0)}
    graphs = {"price": "_draw_price", "price earnings": "_draw_earnings"}
    main = "p_s"
    called = "stock_price"
    real_letters = ("g",)

    bounds = {"p_s": "R − g − 0.000097", "PE": "R − g − 0.000097"}
    growth = {"g": "R"}

    def _solve(self) -> None:
        n = self._numbers
        if {"R", "g"} <= set(n) and n["R"] - n["g"] < 1e-4:
            raise ValueError("The dividend cannot grow as fast as the interest rate forever, or faster, because the price would have no limit. Choose a g below R.")
        super()._solve()

    def _no_value(self, y: str) -> str:
        return "The dividend grows as fast as the interest rate, or faster, so the price of the share would have no limit."

    def _why(self, d: Drawing) -> dict:
        grow = "Dividends are expected to"
        rise = (f"{grow} stay the same, and not to shrink", f"{grow} shrink more slowly", f"{grow} grow", f"{grow} grow faster")
        fall = (f"{grow} stay the same, and not to grow", f"{grow} shrink faster", f"{grow} shrink", f"{grow} grow more slowly")
        return {
            "R": ("Investors ask for a higher return", "Investors accept a lower return", "Future dividends are discounted more strongly, so they are worth less today.", "Future dividends are discounted less strongly, so they are worth more today."),
            "g": (*trend(d, "g", rise, fall), "The future dividends are larger, so the price is higher today.", "The future dividends are smaller, so the price is lower today."),
            "dividend": ("The dividend is higher", "The dividend is lower", "The price changes in the same proportion."),
            "payout": ("The firm pays a larger share of its earnings", "The firm pays a smaller share of its earnings", ""),
        }  # fmt: skip

    def _draw(self, y: str, high: float, title: str, still: object) -> Graph:
        """The curve begins a little to the right of g, because the price has no limit there, and holds the point of now."""
        d = self._drawing()
        ends = [calc("+", calc("most", d.now("g"), d.start("g")), 0.01), *(calc("*", calc("+", f("g"), f("R")), 0.5) for f in (d.now, d.start))]
        left = calc("most", 0.002, calc("least", ends[0], calc("least", *ends[1:])))
        made = d.curve("R", y, ends=(left, level(0.14, calc("*", d.now("R"), 1.05))), height=[0, level(high, calc("*", d.now(y), 1.3))], title=words(title, d.place()), still=still, reasons=self._why(d))
        return self._says_why(made, y)

    def _draw_price(self) -> Graph:
        """The price of a share for every interest rate, equation (9)."""
        room = calc("-", Drawing(self).start("R − g"), 0.0151)
        asks = "What happens to the price of the share, although the dividend of this year is the same?"
        return self._draw("p_s", 3 * (self._before or self)["p_s"], "The price of a share in ", if_positive(room, f"Raise g by one percentage point. {asks}", f"Lower g by one percentage point. {asks}"))

    def _draw_earnings(self) -> Graph:
        """The price-earnings ratio for every interest rate, Figure 17.3."""
        here = calc("-", 0.05, size(calc("-", Drawing(self).start("PE"), 25)))
        return self._draw("PE", 40, "The price-earnings ratio in ", if_positive(here, "Which other pair of R and g gives a price-earnings ratio of 25?", "Which R and g explain a price-earnings ratio of 25?"))

    def _draw_data(self) -> Graph:
        """Real share prices beside real GDP, and the price of the model."""
        return shares_beside_data(self)


def stock_price(
    dividend: float = 3, R: float = 0.05, g: float = Usual(0), payout: float = 0.5, name: str | None = None,
    country: str | None = None, start: int | None = None, end: int | None = None, data: object = None,
) -> StockPrice:  # fmt: skip
    """The price of a share in Chapter 17: the dividend divided by the interest rate minus the growth of the dividend.

    pm.stock_price().plot()                       the price for every interest rate
    pm.stock_price().change(g=0.02).plot()        dividends that grow
    pm.stock_price(g=0.02).change(R=0.07).plot("price earnings")    the price-earnings ratio

    With true data:

    japan = pm.stock_price(country="Japan")               a dividend that grows as fast as real GDP
    japan.plot("data")                                    real share prices, real GDP, and the price of the model
    pm.stock_price().plot("data", country="United States")    the same graph for another country
    japan.sources()                                       where each number comes from

    Rates are fractions: 0.05 is 5 percent.

    dividend: dividend of this year
    R: interest rate, the return that investors can get in the bank
    g: growth rate of the dividend. It has to be lower than R.
    payout: share of the earnings that the firm pays as dividends
    name: the name of the firm
    country: a real country, such as "Japan" or "JPN". Then g is the average growth rate of its real GDP, because the data have no
        dividends. R keeps the value of the book, and you can type another one: the short-term interest rate is no measure of
        the return that owners of shares ask for. When GDP grew faster than R, choose a higher R.
    start, end: the first and the last year of the data. Without them, all years since 1990 in which share prices exist too.
    data: your own table, with the columns year and growth (real GDP, percent a year), and for the graph "data" also share_prices
        (an index without inflation)

    The graphs are "price", "price earnings", and with a country also "data". The graph "data" needs share prices, which exist for 40 countries.
    """
    if country is not None or data is not None or start is not None or end is not None:
        refuse(country, data, g=g)
        real = Real(country, start, end, data)
        facts, note = share_numbers(real)
        if R - facts["g"] < 1e-4:
            raise ValueError(f"Real GDP of {the(real.country)} grew by {100 * facts['g']:.3g} percent a year, as fast as R or faster. No dividend can do this forever. Choose a higher R in the same call, such as pm.stock_price(country={real.country!r}, R={facts['g'] + 0.05:.2f}), or other years with start= and end=.")
        made = StockPrice.make(name or real.country, dividend=dividend, R=R, g=facts["g"], payout=payout)
        return real.tell(made, facts, note)
    return StockPrice.make(name or "Harbor Boatworks", dividend=dividend, R=R, g=g, payout=payout)


__all__ = ["Consumption", "Investment", "StockPrice", "consumption", "investment", "stock_price"]
