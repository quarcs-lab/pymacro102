"""Consumption, investment, and the price of a share: the decisions of households and firms in Chapters 16 and 17.

Interest rates, growth rates, and tax rates are fractions here, as in the book: 0.05 is 5 percent.
"""

from __future__ import annotations

import math

from pymacro102._draw import Drawing
from pymacro102._live import Graph, calc, if_positive, level, words
from pymacro102._look import BLUE, GAP, INK, axis
from pymacro102._say import hundredth, percent
from pymacro102._steps import Steps, both, change, differ, goes, moves, neither, together
from pymacro102.models._make import Book, bar
from pymacro102.models.diagram import AGAIN, HELD, Line, before_and_after, cross

# Consumption ---------------------------------------------------------------------------------------


class Consumption(Book):
    """A household with income today and in the future chooses how much to consume today."""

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
        "saving": "saving today",
        "wish": "consumption today without the borrowing constraint",
    }
    shown = {
        "y_today": (r"y_{\text{today}}", "y<sub>today</sub>"), "y_future": (r"y_{\text{future}}", "y<sub>future</sub>"), "f_today": (r"f_{\text{today}}", "f<sub>today</sub>"), "β": (r"\beta", "β"),
        "b_max": (r"b_{\text{max}}", "b<sub>max</sub>"), "X": bar("X"), "c_today": (r"c_{\text{today}}", "c<sub>today</sub>"), "c_future": (r"c_{\text{future}}", "c<sub>future</sub>"),
        "saving": (r"\text{saving}", "saving"), "wish": (r"c_{\text{wish}}", "c<sub>wish</sub>"),
    }  # fmt: skip
    axes = (("y_today", "c_today"), ("y_future", "c_today"), ("R", "c_today"), ("R", "c_future"), ("β", "c_today"), ("R", "saving"))
    reach = {"y_today": (0.0, 6.0), "y_future": (0.0, 10.0), "f_today": (0.0, 4.0), "R": (0.0, 1.0), "β": (0.5, 1.5), "b_max": (0.0, 4.0)}
    graphs = {"budget": "_draw_budget", "consumption function": "_draw_function"}
    main = "c_today"

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        rows = ["X = f_today + y_today + y_future / (1 + R)"]
        if "b_max" in letters:
            rows += ["wish = X / (1 + β)", "c_today = min(wish, f_today + y_today + b_max)"]
        else:
            rows += ["c_today = X / (1 + β)"]
        return [*rows, "c_future = (1 + R) (f_today + y_today − c_today) + y_future", "saving = f_today + y_today − c_today"]

    def _solve(self) -> None:
        super()._solve()
        if self._values.get("X", 1) <= 0:
            raise ValueError("Total wealth has to be positive, or the household has nothing to consume. Raise an income or the financial wealth.")

    REASONS = {
        "y_today": ("Income today is higher", "Income today is lower", "One more unit of income today raises total wealth by one unit, and the household spreads it over both periods."),
        "y_future": ("Income in the future is higher", "Income in the future is lower", "Future income is part of total wealth, so it changes consumption today too."),
        "f_today": ("The household has more financial wealth", "The household has less financial wealth", "Wealth is spread over both periods."),
        "R": ("The interest rate is higher", "The interest rate is lower", "The present value of future income changes. With log utility, the other effects of the interest rate on consumption today cancel out: saving pays more, but the household also needs less saving for the same future."),
        "β": ("The household gives more weight to the future", "The household gives less weight to the future", "Total wealth is the same. Only the split between the two periods changes."),
        "b_max": ("Banks give larger loans", "Banks give smaller loans", "The constraint matters only when the household wants to borrow more than this."),
    }  # fmt: skip

    def _told(self, d: Drawing) -> dict:
        saves = d.now("saving")
        loan = if_positive(
            calc("-", calc("size", saves), 5e-4),
            if_positive(saves, words("It saves ", hundredth(saves), "."), words("It borrows ", hundredth(calc("size", saves)), " and pays the loan back with interest from its future income.")),
            "It does not save, and it does not borrow.",
        )  # fmt: skip
        bound = ""
        if "b_max" in d.now_numbers:
            bound = if_positive(calc("-", d.now("wish"), calc("+", d.now("c_today"), 5e-4)), words(" The borrowing constraint binds: the household would like to consume ", hundredth(d.now("wish")), " today."), "")
        return words(before_and_after(("consumption today", hundredth(d.start("c_today")), hundredth(d.now("c_today")), "")), "Total wealth is ", hundredth(d.now("X")), ". The household consumes ", hundredth(d.now("c_today")), " today and ", hundredth(d.now("c_future")), " in the future. ", loan, bound)

    def _draw_budget(self) -> Graph:
        """The budget line, the best indifference curve, and the choice of the household."""
        d = Drawing(self)
        letters = [i for i in self.keywords if i in d.now_numbers]
        right = level(1.15 * d.number("X"), calc("*", d.now("X"), 1.1))
        top = level(1.15 * d.number("(1 + R) X"), calc("*", d.now("(1 + R) X"), 1.1))
        budget = "y_future + (1 + R) (f_today + y_today − c)"
        low, income = calc("*", right, 0.06), d.now("f_today + y_today")
        line = d.pair("", budget, budget, "c", (0, right), top, BLUE, "budget line", "c today = %{x:.3~g}<br>c future = %{y:.3~g}", pivot=income, ways=("to the right", "to the left"))
        d.pair("", "c_future (c_today / c)^(1 / β)", "c_future (c_today / c)^(1 / β)", "c", (low, right), top, INK, "indifference curve", "the same utility<br>c today = %{x:.3~g}<br>c future = %{y:.3~g}", pivot=d.now("c_today"), straight=False, even=False, ways=("to a higher level", "to a lower level"))
        x0, y0, x1, y1 = d.start("c_today"), d.start("c_future"), d.now("c_today"), d.now("c_future")
        with d.part("income"):
            d.dot(income, d.now("y_future"), if_positive(calc("-", calc("size", calc("-", income, x1)), calc("*", right, 0.12)), "income", ""), "top right", GAP, words("without saving or borrowing<br>today: ", d.now("f_today + y_today"), "<br>future: ", d.now("y_future")), symbol="square")
        if "b_max" in d.now_numbers:
            wall = d.now("f_today + y_today + b_max")
            seen = calc("-", right, wall)
            d.line([wall] * 2, [0, top], GAP, "largest consumption today: %{x:.3~g}", width=1.4, dash="dot", visible=if_positive(seen, True, False))
            d.note(wall, top, if_positive(seen, "borrowing constraint", ""), GAP, xanchor="left", yanchor="top", xshift=5)
        with d.part("was"):
            d.old_dot(x0, y0, (x1, y1), hover=words("c today = ", x0, "<br>c future = ", y0))
        with d.part("guides"):
            d.line([x1, x1, 0], [0, y1, y1], INK, "", width=1.1, dash="dot")
        with d.part("point"):
            d.dot(x1, y1, words("(", hundredth(x1), ", ", hundredth(y1), ")"), "top right", hover=words("<b>choice</b><br>c today = ", x1, "<br>c future = ", y1))
        d.layout["xaxis"] = axis("Consumption today", range=[0, right])
        d.layout["yaxis"] = axis("Consumption in the future", range=[0, top])
        d.layout["margin"] |= {"r": 24}
        s = Steps(d, ("c",))
        binds, was_bound = ((calc("-", f("wish"), calc("+", f("c_today"), 5e-4)) for f in (d.now, d.start)) if "b_max" in d.now_numbers else (-1, -1))
        s.start("Start: the choice", if_positive(was_bound, words("The household would like to consume ", hundredth(d.start("wish") if "b_max" in d.now_numbers else 0), " today, but it cannot borrow so much. So it chooses the last point that it can reach: ", hundredth(x0), " today and ", hundredth(y0), " in the future."), words("The household chooses the point of its budget line that touches the highest indifference curve: ", hundredth(x0), " today and ", hundredth(y0), " in the future.")))
        did = line.did(income, top)
        for i in letters:
            s.round([i])
            up, down, why = self.REASONS[i]
            if i in ("y_today", "f_today"):
                why = if_positive(binds, moves(d, i, "The household cannot borrow as much as it wants, so it consumes all of the additional money today.", "The household cannot borrow as much as it wants, so its consumption today falls by the whole amount."), why)
            elif i == "y_future":
                why = if_positive(binds, "The household would like to change its consumption today, but it cannot borrow more, so only consumption in the future changes.", why)
            reason = words(moves(d, i, words(up, ": ", change(d, i), ". "), words(down, ": ", change(d, i), ". ")))
            s.step("shift", "Shift of the budget line", words(reason, "The whole budget line shifts ", if_positive(did["jump"], "to the right", "to the left"), ", and its slope stays the same."), both(did["shifts"], neither(did["turns"])), again=AGAIN, **HELD)
            s.step("turn", "Turn of the budget line", words(reason, "The budget line turns around the point where the household neither saves nor borrows, and ", did["tilts"], "."), did["turns"], again=AGAIN, **HELD)
            s.step("plain", "The budget line stays", words(reason, "The budget line does not move."), neither(did["moves"]), again=AGAIN, **HELD)
            with s.drawn():
                s.arrow([x0, x1], [y0, y1], "jump")
            moved = calc("most", differ(x1, x0), differ(y1, y0))
            s.step("end", "New choice", words(why, " ", goes("Consumption today", hundredth(x0), hundredth(x1)), ", and ", goes("consumption in the future", hundredth(y0), hundredth(y1)), "."), moved)
            s.step("plain", "The choice stays", "The best point is the same as before.", neither(moved))
        if len(letters) > 1:
            together(s, d, letters, goes("consumption today", hundredth(x0), hundredth(x1)), ", and ", goes("consumption in the future", hundredth(y0), hundredth(y1)))
        s.finish()
        return d.finish(words("The choice of a household in ", d.place()), d.story([], letters, "Raise y_today by one unit. By how much does consumption today rise?", [], self._told(d)), d.sliders(letters), [*d.equation("X"), *d.equation("c_today"), *d.equation("c_future")])  # fmt: skip

    def _draw_function(self) -> Graph:
        """Consumption today for every income of today."""
        d = Drawing(self)
        right = level(8, calc("*", d.now("y_today"), 1.15))
        d.line([0, right], [0, right], GAP, "consumption = income<br>%{x:.3~g}", width=1.4, dash="dot")
        made = d.curve("y_today", "c_today", ends=(0, right), height=[0, level(8, calc("*", d.now("c_today", at={"y_today": right}), 1.1))], title=words("The consumption function of ", d.place()), still="Raise y_today by one unit, and then y_future. How much does consumption today change?",
            reasons={i: (up, down, "") for i, (up, down, _) in self.REASONS.items()})  # fmt: skip
        made._picture.legend = [*made._picture.legend, {"mark": "dots", "text": "consumption equal to labor income", "color": GAP, "show": True}]
        return made


def consumption(y_today: float = 1, y_future: float = 5, f_today: float = 0, R: float = 0.05, beta: float = 1, b_max: float | None = None, name: str = "Islandia") -> Consumption:
    """The model of consumption of Chapter 16: a household spreads its total wealth over today and the future.

    pm.consumption().plot()                             the budget line and the choice of the household
    pm.consumption().change(y_today=2).plot()           more income today, and one half of it is saved
    pm.consumption().change(R=0.5).plot()               a higher interest rate
    pm.consumption().change(b_max=0).plot()             a household that cannot borrow
    pm.consumption().plot("consumption function")       consumption for every income

    y_today: labor income today
    y_future: labor income in the future
    f_today: financial wealth today
    R: real interest rate, such as 0.05 for 5 percent
    beta: weight of the future in the utility of the household. With 1, both periods have the same weight.
    b_max: the largest loan that the household can get. With 0, it cannot borrow. Without it, there is no borrowing constraint.
    name: the name of the economy

    The graphs are "budget" and "consumption function".
    """
    return Consumption.make(name, y_today=y_today, y_future=y_future, f_today=f_today, R=R, β=beta, b_max=b_max)


# Investment ----------------------------------------------------------------------------------------


class Investment(Book):
    """A firm invests until the marginal product of capital is equal to the user cost of capital."""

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
    reach = {"R": (0.005, 0.15), "d": (0.02, 0.2), "g_pk": (-0.05, 0.05), "τ": (0.0, 0.6), "A": (0.1, 0.6), "L": 3.0, "K": (0.3, 3.0), "g_K": (0.0, 0.08)}
    graphs = {"diagram": "_draw_diagram", "investment rate": "_draw_rate", "tobin q": "_draw_q"}
    main = "K*"

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        cost = "uc = (R + d − g_pk) / (1 − τ)" if "τ" in letters else "uc = R + d − g_pk"
        return [cost, "K* = L (A / (3 uc))^(3/2)", "investment rate = (g_K + d) / (3 uc)", "MPK = A / 3 × (L / K)^(2/3)", "q = (MPK − d) / R"]

    def _solve(self) -> None:
        super()._solve()
        if self._values.get("uc", 1) <= 0:
            raise ValueError("With these numbers, capital costs nothing to use, because its price rises faster than R + d. Choose a lower gpk or a higher R.")

    COSTS = {
        "R": ("The interest rate rises, so the money in a machine could earn more in the bank", "The interest rate falls, so the money in a machine would earn less in the bank"),
        "d": ("A larger share of the capital wears out each year", "A smaller share of the capital wears out each year"),
        "g_pk": ("The price of capital is expected to rise faster, so the firm gains when it sells the machine", "The price of capital is expected to rise more slowly, so the firm gains less when it sells the machine"),
        "τ": ("The tax takes a larger share of what a machine earns, so a machine has to earn more before the tax", "The tax takes a smaller share of what a machine earns, so a machine can earn less before the tax"),
    }  # fmt: skip
    PRODUCT = {
        "A": ("The firm is more productive, so each unit of capital adds more output", "The firm is less productive, so each unit of capital adds less output"),
        "L": ("The firm has more workers, so each unit of capital adds more output", "The firm has fewer workers, so each unit of capital adds less output"),
    }  # fmt: skip

    def _draw_diagram(self) -> Graph:
        """The marginal product of capital and the user cost: Figures 17.1 and 17.2."""
        d = Drawing(self)
        product = Line("MPK", "A / 3 × (L / K)^(2/3)", BLUE, self.PRODUCT, ("The user cost is higher than what the last machines add. The firm lets some capital wear out, until the last unit earns its user cost again.", "The user cost is lower than what one more machine adds. The firm invests, until the last unit earns no more than its user cost."), straight=False, inverse="L (A / (3 level))^(3/2)", word="MPK curve")  # fmt: skip
        cost = Line("user cost", "uc", INK, self.COSTS, ("The user cost is the same. The firm invests, until the last unit of capital earns no more than its user cost.", "The user cost is the same. The firm lets some capital wear out, until the last unit earns its user cost again."), way="up", falls=False, by="x", word="user-cost line")  # fmt: skip
        right = level(2.6 * d.number("K*"), calc("*", d.now("K*"), 1.35))
        top = level(2.6 * d.number("uc"), calc("*", d.now("uc"), 1.35))
        left = calc("*", right, 0.02)
        cross(d, "K*", "uc", [product, cost], ((left, right), (0, top)), ("desired capital", "the user cost"), titles=("Capital, K", "Marginal product and user cost"), on=("K", "uc"), start=words("The firm invests until the marginal product of capital is equal to the user cost. This is the case at a capital of ", hundredth(d.start("K*")), ", where both are ", d.start("uc"), "."))  # fmt: skip
        letters = [i for i in ("R", "d", "g_pk", "τ", "A", "L") if i in d.now_numbers]
        told = words(before_and_after(("desired capital", hundredth(d.start("K*")), hundredth(d.now("K*")), "")), "One unit of capital costs ", percent(d.now("uc")), " percent of its price for each year. The firm wants a capital of ", hundredth(d.now("K*")), ", because the last unit then adds just as much output.")
        return d.finish(words("Desired capital in ", d.place()), d.story([], letters, "Raise the interest rate. What happens to the capital that the firm wants?", [], told), d.sliders(letters), [*d.equation("uc"), *d.equation("K*")])  # fmt: skip

    def _draw_rate(self) -> Graph:
        """The investment rate for every tax rate, equation (7)."""
        m = self._with({"τ"})
        d = Drawing(m)
        why = {i: (*v, "") for i, v in self.COSTS.items()} | {"g_K": ("The firm wants its capital to grow faster", "The firm wants its capital to grow more slowly", "")}
        why["τ"] = (*self.COSTS["τ"], "The user cost is higher, so the firm invests a smaller share of its output.", "The user cost is lower, so the firm invests a larger share of its output.")
        why["d"] = ("A larger share of the capital wears out each year", "A smaller share of the capital wears out each year", "Worn capital has to be replaced, but the user cost changes too.")
        return d.curve("τ", "investment rate", ends=(0, 0.8), height=[0, level(0.5, calc("*", d.now("investment rate", at={"τ": 0}), 1.2))], title=words("The investment rate and the corporate tax in ", d.place()), reasons=why, still="Move tau to 0.35. How much does the investment rate fall?")  # fmt: skip

    def _draw_q(self) -> Graph:
        """Tobin's q for every capital of the firm, equation (12)."""
        d = Drawing(self)
        right = level(2.5, calc("*", d.now("K"), 1.2))
        d.line([0, right], [1, 1], GAP, "q = 1: the firm has its desired capital", width=1.4, dash="dot")
        made = d.curve("K", "q", ends=(0.2, right), height=[0, level(8, calc("*", d.now("q"), 1.2))], title=words("Tobin's q in ", d.place()), still="At which capital is q equal to one?", reasons={
            "K": ("The firm has more capital", "The firm has less capital", "The last machine adds less output, so the stock market value of each machine is lower.", "The last machine adds more output, so the stock market value of each machine is higher."),
            "R": ("The interest rate is higher", "The interest rate is lower", "The market discounts the profits of a machine more strongly.", "The market discounts the profits of a machine less strongly."),
            "d": ("A larger share of the capital wears out each year", "A smaller share of the capital wears out each year", ""), **{i: (*v, "") for i, v in self.PRODUCT.items()},
        })  # fmt: skip
        q = d.now("q")
        told = if_positive(calc("-", calc("size", calc("-", q, 1)), 5e-3), if_positive(calc("-", q, 1), "q is above one: the stock market pays more for the firm than its capital costs, so the firm should invest.", "q is below one: the firm is worth less than its capital costs, so it should not replace all of the capital that wears out."), "q is one: the firm has its desired capital.")
        other = [calc("size", d.now(i)) for i in ("τ", "g_pk") if i in d.now_numbers]
        if other:
            only = if_positive(calc("-", calc("max", other), 1e-9), "This q leaves out the tax and the change of the price of capital, as in the book. With them, the desired capital is not where q is one.", "")
            told = if_positive(calc("-", calc("max", other), 1e-9), only, told)
            if self._before is None and any(self[i] for i in ("τ", "g_pk") if i in d.now_numbers):
                made._picture.story["first"] = only
        story = made._picture.story
        story["notes"] = [*story["notes"], {"moved": [i for i in self.keywords if i in d.now_numbers], "text": told}]
        return made


def investment(R: float = 0.02, d: float = 0.08, gpk: float = 0, tau: float | None = None, A: float = 0.3, L: float = 1, K: float = 1, g_K: float = 0.02, name: str = "Islandia") -> Investment:
    """The model of investment of Chapter 17: a firm invests until the marginal product of capital is equal to its user cost.

    pm.investment().plot()                          the MPK curve, the user cost, and desired capital
    pm.investment().change(R=0.04).plot()           a higher interest rate
    pm.investment().change(tau=0.35).plot()         a corporate income tax
    pm.investment().plot("investment rate")         the investment rate for every tax rate
    pm.investment().change(K=0.5).plot("tobin q")   a firm with too little capital

    All rates are fractions: 0.02 is 2 percent.

    R: real interest rate
    d: depreciation rate
    gpk: growth of the price of capital, the capital gain that the firm expects
    tau: corporate income tax rate, such as 0.35 for 35 percent. Without it, there is no tax.
    A: productivity
    L: labor
    K: capital that the firm has now. It counts only for the marginal product of today and for q.
    g_K: growth rate of capital, for the investment rate
    name: the name of the economy

    The graphs are "diagram", "investment rate", and "tobin q".
    """
    return Investment.make(name, R=R, d=d, g_pk=gpk, τ=tau, A=A, L=L, K=K, g_K=g_K)


# The price of a share ------------------------------------------------------------------------------


class StockPrice(Book):
    """The price of a share is the present value of its dividends."""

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

    def _solve(self) -> None:
        super()._solve()
        if {"R", "g"} <= set(self._values) and self._values["R"] - self._values["g"] < 1e-4:
            raise ValueError("The dividend cannot grow as fast as the interest rate forever, because the price would have no limit. Choose a g below R.")

    WHY = {
        "R": ("Investors ask for a higher return", "Investors accept a lower return", "Future dividends are discounted more strongly, so they are worth less today.", "Future dividends are discounted less strongly, so they are worth more today."),
        "g": ("Dividends are expected to grow faster", "Dividends are expected to grow more slowly", "The future dividends are larger, so the price is higher today.", "The future dividends are smaller, so the price is lower today."),
        "dividend": ("The dividend is higher", "The dividend is lower", "The price changes in the same proportion."),
        "payout": ("The firm pays a larger share of its earnings", "The firm pays a smaller share of its earnings", ""),
    }  # fmt: skip

    def _draw(self, y: str, high: float, title: str, still: str) -> Graph:
        d = Drawing(self)
        left = calc("+", calc("most", d.now("g"), d.start("g")), 0.01)
        return d.curve("R", y, ends=(left, 0.14), height=[0, level(high, calc("*", d.now(y), 1.3))], title=words(title, d.place()), still=still, reasons=self.WHY)

    def _draw_price(self) -> Graph:
        """The price of a share for every interest rate, equation (9)."""
        return self._draw("p_s", 3 * self["p_s"] if self._before is None else 3 * self._before["p_s"], "The price of a share in ", "Move g to 0.02. Why does the price rise although the dividend of this year is the same?")

    def _draw_earnings(self) -> Graph:
        """The price-earnings ratio for every interest rate, Figure 17.3."""
        return self._draw("PE", 40, "The price-earnings ratio in ", "Which R and g explain a price-earnings ratio of 25?")


def stock_price(dividend: float = 3, R: float = 0.05, g: float = 0, payout: float = 0.5, name: str = "Harbor Boatworks") -> StockPrice:
    """The price of a share in Chapter 17: the dividend divided by the interest rate minus the growth of the dividend.

    pm.stock_price().plot()                       the price for every interest rate
    pm.stock_price().change(g=0.02).plot()        dividends that grow
    pm.stock_price(g=0.02).change(R=0.07).plot("price earnings")    the price-earnings ratio

    Rates are fractions: 0.05 is 5 percent.

    dividend: dividend of this year
    R: interest rate, the return that investors can get in the bank
    g: growth rate of the dividend. It has to be lower than R.
    payout: share of the earnings that the firm pays as dividends
    name: the name of the firm

    The graphs are "price" and "price earnings".
    """
    return StockPrice.make(name, dividend=dividend, R=R, g=g, payout=payout)


__all__ = ["Consumption", "Investment", "StockPrice", "consumption", "investment", "stock_price"]
