"""The debt of a government and the foreign debt of a country, both compared with GDP: Chapters 18 and 19."""

from __future__ import annotations

import numpy as np
import pandas as pd

from pymacro102._data import data
from pymacro102._draw import Drawing
from pymacro102._facts import Fact, Real, Usual, refuse, span
from pymacro102._live import NAN, Graph, calc, if_positive, level, words
from pymacro102._look import GAP, GRAY
from pymacro102._model import Check, Maths, Result
from pymacro102._say import first_of, hundredth, is_at, tenth
from pymacro102._steps import both, differ, goes, instead
from pymacro102._words import show, the
from pymacro102.models._make import Book, bar, dated
from pymacro102.models.diagram import capital_, path_steps
from pymacro102.models.truedata import gdp_inflation, path_beside_data


class Debts(Drawing):
    """A drawing in which the ratio has a steady state only when GDP grows faster than the interest rate.

    With i above g, the formula of the steady state still gives a number, but the ratio moves away from it. Then the
    steady state has no value here, as after a division by zero.
    """

    def __init__(self, model, *args, **more):
        super().__init__(model, *args, **more)
        rest, rate = model.stock + "*", model.rate
        if not {rest, "g", rate} <= self.names:  # a student can leave out a line
            return
        for engine in (self.engine, self.before):
            if engine:
                engine.steps.append({"set": rest, "to": ["+", rest, ["*", 0, ["/", 1, ["call", "max", [0, ["-", "g", rate]]]]]]})
                engine.groups.append(None)

    def range(self, starts: list, nows: list, room: float = 1.25) -> list:
        """A ratio that stays at zero needs an axis too."""
        low, high = super().range(starts, nows, room)
        return [low, calc("most", high, calc("+", low, self.model.whole_ratio))]

    def curve(self, x: str, y: str, *args, **more) -> Graph:
        m, rest = self.model, self.model.stock + "*"
        # the steady state has g minus i below the line, and every ratio has 1 + g there
        m.shape = "curve" if x == "g" or (x == m.rate and y == rest) else "line"
        if y != rest or not {"g", m.rate} <= self.names:
            return super().curve(x, y, *args, **more)
        now, start = (calc("-", f(f"g − {m.rate}"), 1e-9) for f in (self.now, self.start))
        ends = [if_positive(now, self.now(rest), 0), if_positive(start, self.start(rest), 0)]
        size = level(3 * (abs(self.start_values(rest)) or 100 * m.whole_ratio), calc("*", calc("most", *(calc("size", e) for e in ends)), 1.15))
        above, below = calc("-", calc("most", *ends), 1e-9), calc("-", calc("least", *ends), -1e-9)
        height = [if_positive(calc("*", below, -1), calc("*", size, -1), 0), if_positive(calc("most", above, below), size, 0)]
        what = f"{m.what} in the steady state"
        made = super().curve(x, y, *args, **{"reasons": {"said": what}} | more | {"height": height})
        story, steps = made._picture.story, made._picture.steps
        nowhere = f"With {m.rate} at or above g, the ratio does not converge, so it has no steady state here."
        if more.get("values") and " ?" in self.value_of(story["still"]):
            story["still"] = f"Where {m.rate} is at or above g, the curve has no point, because the ratio does not converge there. What happens to {y} when {m.rate} comes close to g?"
        if story["outcomes"]:
            appears = words(f"the ratio converges again, and {what} is ", self.now(rest), m.after)
            story |= {"outcomes": [], "tell": [first_of((calc("*", now, -1), "?"), (start, goes(what, self.start(rest), self.now(rest), m.after)), otherwise=appears)]}
        story["first"] = first_of((calc("*", now, -1), nowhere), otherwise=story["first"] or "")
        if steps:
            always = calc("-", calc("least", self.now("g"), self.start("g")), calc("most", self.now(m.rate), self.start(m.rate)))
            why = f"The steps compare two steady states, so g has to be above {m.rate} before the change and after it."
            steps |= {"able": calc("-", always, 1e-9), "why": why}
        return made


class Ratio(Book):
    """A debt ratio: old debt grows with the interest rate and shrinks with the growth of GDP, and new debt comes on top."""

    path_graph = "path"
    years = 60
    when = 60
    graphs = {"path": "_draw_path", "dynamics": "_draw_dynamics"}
    what, after, stock, new, rate = "the debt ratio", "", "b", "d", "i"
    rate_name, each_year = "interest rate", "the primary deficit or surplus"
    old = ("old debt becomes", "old debt stays")
    whole_ratio = 1.0  # one percent of GDP in the unit of this model
    rises, falls = "so the ratio rises.", "so the ratio falls."
    why: dict[str, tuple] = {}
    here: dict[str, str] = {}  # the same reasons in the graph without time

    # No steady state ------------------------------------------------------------------------------

    def _solve(self) -> None:
        super()._solve()
        v, rest = self._values, self.stock + "*"
        if {rest, "g", self.rate} <= set(v) and not v["g"] - v[self.rate] > 1e-12:
            v[rest] = NAN

    def _nowhere(self, values: list) -> str:
        """A line below a table in which the steady state is empty."""
        return f"With {self.rate} at or above g, there is no steady state to which the ratio converges, so {self.stock}* is empty." if any(v != v for v in values) else ""

    def _shown(self, models: list) -> tuple[list, str]:
        return models, self._nowhere([m._values.get(self.stock + "*", 0) for m in models])

    def simulate(self, years: int | None = None, **values) -> Result:
        result, rest = super().simulate(years, **values), self.stock + "*"
        if rest in result.data and {"g", self.rate} <= set(self._values):
            t = result.data
            rate, g = (np.asarray(t[i] if i in t else t.index if t.index.name == i else [self._values[i]] * len(t), dtype=float) for i in (self.rate, "g"))
            t[rest] = t[rest].where(g - rate > 1e-12)
            result._more["note"] = " ".join(x for x in (result._more["note"], self._nowhere(list(t[rest]))) if x)
        return result

    simulate.__doc__ = Book.simulate.__doc__

    def steps(self) -> Maths:
        made = super().steps()
        if self._values.get(self.stock + "*", 0) != self._values.get(self.stock + "*", 0):
            told = f"with {self.rate} at or above g, the ratio does not converge to this number"
            made.rows = [(text, tex, told if text.startswith(f"{self.stock}* =") else means) for text, tex, means in made.rows]
        return made

    steps.__doc__ = Book.steps.__doc__

    def check(self) -> Check:
        made, rest = super().check(), self.stock + "*"
        made.text = made.text.replace(f"✓ {rest} = . Your", f"✓ {rest} has no value here, because {self.rate} is not below g. Your")
        return made

    check.__doc__ = Book.check.__doc__

    def _draw_bars(self, models: list, y: str | None = None) -> Graph:
        if y == self.stock + "*" and any(m._values[y] != m._values[y] for m in models):
            raise ValueError(f"With {self.rate} at or above g, there is no steady state to which the ratio converges, so {y} has no bar.")
        return super()._draw_bars(models, y)

    def _drawing(self, x: str, y: str, **more) -> Drawing:
        return Debts(self, **more)

    # The graphs -----------------------------------------------------------------------------------

    def _settles(self, d: Drawing, start: bool = False) -> dict:
        """Positive when GDP grows faster than the interest rate. Then the ratio converges to a steady state."""
        return calc("-", (d.start if start else d.now)(f"g − {self.rate}"), 1e-6)

    def _reasons(self, d: Drawing) -> dict[str, tuple]:
        """The words for a rise and for a fall of each letter, and the reason."""
        return self.why

    def _below(self, d: Drawing) -> object:
        """What a ratio below zero means."""
        return ""

    def _every_year(self, d: Drawing, letter: str, later: object) -> object:
        return later

    def _draw_path(self) -> Graph:
        """The debt ratio over the years, and its steady state."""
        d = Debts(self)
        n, y, unit = self.years, self.stock, self.after
        rest = d.now(f"(1 + g) {self.new} / max(0.000001, g − {self.rate})")
        settles = self._settles(d)
        rounds = [(i, up, down, self._every_year(d, i, later)) for i, (up, down, later) in self._reasons(d).items() if i in self.keywords]
        path_steps(d, y, n, self.what, rounds, unit=unit)
        first, last = self._round(d.now(y)), self._round(d.now(y, year=n))
        begin = if_positive(
            differ(first, last), words(capital_(self.what), " goes from ", first, self.after, " to ", last, self.after, f" in {n} years. "),
            words(capital_(self.what), " is ", last, self.after, f" today and also after {n} years. "),
        )  # fmt: skip
        first = words(begin, if_positive(
            settles, words(f"The growth rate of GDP is higher than the {self.rate_name}, so {self.old[0]} smaller compared with GDP, and the ratio converges to a steady state of ", self._say(rest), "."),
            if_positive(calc("-", calc("size", d.now(f"g − {self.rate}")), 1e-6), f"The {self.rate_name} is higher than the growth rate of GDP, so {self.old[0]} larger compared with GDP, and the ratio has no stable steady state.", f"The {self.rate_name} is equal to the growth rate of GDP, so {self.old[1]} the same compared with GDP, and only {self.each_year} of each year moves the ratio."),
        ), self._below(d))  # fmt: skip
        near = calc("least", settles, calc("-", calc("*", calc("most", calc("max", calc("size", d.years(n, y))), calc("max", calc("size", d.years(n, y, start=True)))), 2.2), calc("size", rest)))
        made = d.path(y, n, rest=if_positive(near, rest, d.now(y)), rests=near, first=first, title=words(self.title, d.place()), still=self._question(d),
                      tell=[instead(f"{self.what} in year {n}", self._round(d.start(y, year=n)), self._round(d.now(y, year=n)), self.after)])  # fmt: skip
        made._picture.story["outcomes"] = []
        made._picture.equations = [*d.equation("Δ" + y), *d.equation(y + "*"), *d.equation("stabilizing")]
        return made

    def _question(self, d: Drawing) -> object:
        """A question that fits the rates with which this economy starts."""
        rate, g, name = d.now(self.rate), d.now("g"), self.rate
        above, below = calc("-", calc("-", rate, g), 1e-6), calc("-", calc("-", g, rate), 1e-6)
        room, either = 0.95 * self.reach[self.rate][1], f"Move {name} and g. For which rates does the ratio converge?"
        return first_of(
            (above, if_positive(calc("-", g, 0.0011), f"Move {name} below g. Does the ratio converge now?", either)),
            (below, if_positive(calc("-", room, g), f"Move {name} above g. Does the ratio still converge?", either)),
            otherwise=f"Move g above {name}, and then below it. In which case does the ratio converge?",
        )  # fmt: skip

    def _say(self, x: object) -> dict:
        return words(self._round(x), self.after)

    def _round(self, x: object) -> dict:
        return tenth(x) if self.after else hundredth(x)

    def _draw_dynamics(self) -> Graph:
        """The change of the ratio for every ratio: where the line crosses zero, the ratio stays."""
        d = Debts(self)
        y = self.stock
        rest, settles = d.now(f"(1 + g) {self.new} / max(0.000001, g − {self.rate})"), self._settles(d)
        low, high = self._ends(d, if_positive(settles, rest, 0))
        seen = calc("least", settles, calc("least", calc("-", rest, low), calc("-", high, rest)))
        d.dot(rest, 0, if_positive(seen, "steady state", ""), "top right", GAP, words("steady state: ", rest), symbol="square", visible=if_positive(seen, True, False))
        why = {i: (up, down, self.here.get(i, "")) for i, (up, down, _) in self._reasons(d).items()}
        left, right = (d.now("Δ" + y, at={y: e}) for e in (low, high))
        still = first_of(
            (both(is_at(left, 0), is_at(right, 0)), "The line is at zero for every ratio. What does this mean?"),
            (calc("*", calc("*", left, right), -1), "Where does the line cross zero? What happens to the ratio on the left and on the right of this point?"),
            otherwise="Is there a ratio at which the change is zero? What does this mean for the path of the ratio?",
        )  # fmt: skip
        made = d.curve(y, "Δ" + y, ends=(low, high), title=words(self.short, d.place()), still=still, reasons=why)
        move = d.now("Δ" + y)
        told = if_positive(calc("-", calc("size", move), 1e-6), words("At this ratio, the change is ", if_positive(move, "positive, " + self.rises, "negative, " + self.falls)), "At this ratio, nothing changes.")
        made._picture.story["notes"] = [*made._picture.story["notes"], {"moved": [i for i in self.keywords if i in d.now_numbers], "text": told}]
        return made


class GovernmentDebt(Ratio):
    """The debt-GDP ratio of a government."""

    function = "government_debt"
    keywords = ("i", "g", "d", "b")
    arguments = {"b": "b0"}
    also = {"b0": "b", "b_0": "b"}
    example = "Δb = (i − g) / (1 + g) × b + d"
    limits = {
        "i": (-0.05, 0.5, "It is a fraction, so 3 percent is i=0.03."),
        "g": (-0.1, 0.5, "It is the growth rate of nominal GDP as a fraction, so 4 percent is g=0.04."),
        "d": (-50, 50, "It is a percentage of GDP. A primary surplus is negative."),
        "b": (0, 1000, "It is a percentage of GDP, so it is zero or more."),
    }
    meaning = {
        "i": "nominal interest rate on the debt",
        "g": "growth rate of nominal GDP",
        "d": "primary deficit (percent of GDP)",
        "b": "debt-GDP ratio (percent)",
        "Δb": "change of the debt-GDP ratio (points)",
        "b*": "debt-GDP ratio in the steady state (percent)",
        "stabilizing": "primary surplus that keeps the ratio constant (percent of GDP)",
    }
    shown = {"b": dated("b"), "Δb": (r"\Delta b_{t+1}", "Δb<sub>t+1</sub>"), "stabilizing": (r"-d_{\text{stable}}", "stabilizing surplus")}
    starts = {"b": ("b_0", "b<sub>0</sub>")}
    rows = ["Δb = (i − g) / (1 + g) × b + d", "b* = (1 + g) d / (g − i)", "stabilizing = (i − g) / (1 + g) × b"]
    axes = (("b", "Δb"), ("d", "Δb"), ("i", "stabilizing"), ("b", "stabilizing"))
    reach = {"i": (0.0, 0.1), "g": (0.0, 0.1), "d": (-6.0, 6.0), "b": (0.0, 250.0)}
    main = "b"
    what, after, title, short = "the debt-GDP ratio", " percent", "Government debt in ", "Debt dynamics in "
    why = {
        "i": ("The government pays a higher interest rate", "The government pays a lower interest rate", "Interest is added to the old debt every year"),
        "g": ("GDP grows faster", "GDP grows more slowly", "The ratio is debt divided by GDP, so growth changes the ratio every year, also without new debt."),
        "d": ("", "", "The primary balance of each year is added to the debt, so the difference becomes larger with time."),
        "b": ("The government starts with more debt", "The government starts with less debt", "The primary balance and the two rates are the same, so only the old debt makes the difference."),
    }  # fmt: skip
    called = "government_debt"
    real_letters = ("b", "i", "g", "d")
    here = {
        "i": "The government pays interest on its old debt, so the line moves more where the ratio is higher.",
        "g": "Growth makes the old debt smaller compared with GDP, so the line moves more where the ratio is higher.",
        "d": "The primary balance is added at every ratio, so the line moves by the same amount everywhere.",
    }

    def _reasons(self, d: Drawing) -> dict[str, tuple]:
        """A primary deficit below zero is a surplus, and it needs its own words."""
        if "d" not in d.now_numbers:
            return self.why
        now, was = d.now("d"), d.start("d")
        more, less = ": the government spends more, or it taxes less", ": the government spends less, or it taxes more"
        up = first_of((calc("+", was, 1e-9), "The primary deficit is larger" + more), (now, "The primary surplus becomes a deficit" + more), otherwise="The primary surplus is smaller" + more)
        down = first_of((calc("+", now, 1e-9), "The primary deficit is smaller" + less), (was, "The primary deficit becomes a surplus" + less), otherwise="The primary surplus is larger" + less)
        return self.why | {"d": (up, down, self.why["d"][2])}

    def _below(self, d: Drawing) -> object:
        below = calc("walk", calc("above", 0, d.years(self.years, self.stock)))  # 0 until the first year below zero
        first = calc("sum", calc("above", 0.5, below))
        return if_positive(calc("-", self.years + 0.5, first), words(" From year ", first, " on, the ratio is below zero: the government owns more than it owes."), "")

    def _every_year(self, d: Drawing, letter: str, later: object) -> object:
        """A higher interest rate raises the debt in every later year, as long as there is a debt."""
        if letter != "i":
            return later
        gaps = calc("-", d.years(self.years, self.stock, first=2), d.years(self.years, self.stock, start=True, first=2))
        return first_of(
            (calc("-", calc("min", gaps), 1e-9), later + ", so a higher rate raises the ratio in every later year."),
            (calc("-", calc("*", calc("max", gaps), -1), 1e-9), later + ", so a lower rate lowers the ratio in every later year."),
            (calc("-", 1e-9, calc("max", calc("size", gaps))), "There is no debt on which the government pays interest, so the rate changes nothing."),
            otherwise=later + ". When the ratio is below zero, the government receives interest, and then the effect goes the other way.",
        )  # fmt: skip

    def _draw_data(self) -> Graph:
        """The path of the model beside the debt of a real country."""
        return debt_beside_data(self)

    def _ends(self, d: Drawing, rest: object) -> tuple:
        return 0, level(250, calc("*", calc("most", d.now("b"), if_positive(calc("-", 400, rest), rest, 0)), 1.2))


def _yearly(rates: pd.Series) -> float:
    """The constant growth rate that gives the same nominal GDP in the last year as the rates of all years."""
    return float((1 + rates).prod() ** (1 / len(rates)) - 1)


def debt_numbers(real: Real) -> tuple[dict[str, Fact], pd.DataFrame]:
    """The numbers of the model from the budget: the first debt, and averages of the later years. The table has the numbers of each year."""
    columns = ("debt", "budget_balance", "primary_balance", "growth", "deflator_inflation")
    t = real.values(*columns, least=6)
    prices, said = gdp_inflation(real, t)
    years = np.asarray(t.index)
    t = t[years >= max([years[0], *(years[1:][np.diff(years) > 1])])]  # the last years without a gap
    if len(t) < 6:
        raise real.gaps(columns, len(t), 6)
    before = t.debt.shift()
    t = t.assign(
        g=(1 + t.growth / 100) * (1 + prices / 100) - 1,  # growth of nominal GDP
        i=(t.primary_balance - t.budget_balance) / 100 * ((1 + t.growth / 100) * (1 + prices / 100)) / (before / 100),  # interest of this year / debt of last year
        d=-t.primary_balance,
    )
    later = t.iloc[1:]
    span_ = f"{later.index[0]} to {later.index[-1]}"
    nominal = ("growth", "deflator_inflation", *(["inflation"] if "take its place" in said else []))
    return {
        "i": real.fact(later.i.mean(), f"the average of net interest paid in a year, divided by the debt of the year before, {span_}", later.index, "budget_balance", "primary_balance", "debt"),
        "g": real.fact(_yearly(later.g), f"the average (compound) growth rate of nominal GDP, {span_}", later.index, *nominal),
        "d": real.fact(later.d.mean(), f"the average primary deficit, {span_}", later.index, "primary_balance"),
        "b": real.fact(t.debt.iloc[0], f"the government debt at the end of {t.index[0]}", [t.index[0]], "debt"),
    }, t  # fmt: skip


def debt_beside_data(model: GovernmentDebt) -> Graph:
    """The path of the model with the average numbers, the one with the numbers of each year, and the debt in the data."""
    real = model.true.real
    _, t = debt_numbers(real)
    years, path = [int(y) for y in t.index], [float(t.debt.iloc[0])]
    for _, one in t.iloc[1:].iterrows():
        path.append(path[-1] * (1 + one.i) / (1 + one.g) + one.d)
    rest = float(t.debt.iloc[-1]) - path[-1]
    where, last = the(real.country), years[-1]
    d_first = words(
        f"From {years[0]} to {last}, the government debt of {where} went from {show(round(t.debt.iloc[0], 1))} to {show(round(t.debt.iloc[-1], 1))} percent of GDP. "
        f"With the interest, the growth, and the primary balance of each year, the equation of the model gives {show(round(path[-1], 1))} percent. "
        + (f"The rest, {show(round(abs(rest), 1))} points {'more' if rest > 0 else 'less'}, can come from things that the equation leaves out, such as a new exchange rate for foreign debt, help for banks, and assets that the government bought or sold." if abs(rest) >= 1 else "So the equation describes the debt almost exactly."),
    )  # fmt: skip
    return path_beside_data(
        model, "b", years, t.debt, title=f"The government debt of {where}, {years[0]} to {last}", said="debt-GDP ratio", axis_title="Government debt (percent of GDP)", unit=" percent",
        first=d_first, still="Move d until the black line ends where the blue one ends. How large would this primary deficit be?", drawing=Debts,
        more=(([round(v, 2) for v in path], GRAY, "dot", "the model with the numbers of each year"),),
        note="The black line uses the same average numbers in every year.",
    )  # fmt: skip


def government_debt(
    b0: float = Usual(99.5), i: float = Usual(0.03), g: float = Usual(0.04), d: float = Usual(2), name: str | None = None,
    country: str | None = None, start: int | None = None, end: int | None = None, data: object = None,
) -> GovernmentDebt:  # fmt: skip
    """The debt-GDP ratio of Chapter 18: old debt grows with the interest rate and shrinks with the growth of GDP.

    pm.government_debt().plot()                      the ratio over the years, and its steady state
    pm.government_debt().change(i=0.05).plot()       an interest rate above the growth of GDP
    pm.government_debt().change(d=0).plot()          a balanced primary budget
    pm.government_debt().plot("dynamics")            the change of the ratio, for every ratio
    pm.government_debt(i=0.05).table()               the primary surplus that keeps the ratio constant

    With true data:

    japan = pm.government_debt(country="Japan")      the debt, the interest, the growth, and the primary deficit since 2000
    japan.plot("data")                               the path of the model beside the debt in the data
    japan.sources()                                  where each number comes from

    b0: debt-GDP ratio in year 0, in percent
    i: nominal interest rate on the debt, such as 0.03 for 3 percent
    g: growth rate of nominal GDP, such as 0.04 for 4 percent. Inflation is in both rates.
    d: primary deficit in percent of GDP. A primary surplus is negative.
    name: the name of the economy
    country: a real country, such as "Japan" or "JPN". Then the data set all four numbers: the debt of the first year,
        and averages of the years after it. The interest rate is net interest divided by the debt of the year before.
    start, end: the first and the last year of the data. Without them, all years since 2000.
    data: your own table, with the columns year, debt, budget_balance, and primary_balance (percent of GDP), and growth and
        deflator_inflation (percent a year)

    The graphs are "path", "dynamics", and with a country also "data".
    """
    if country is not None or data is not None or start is not None or end is not None:
        refuse(country, data, b0=b0, i=i, g=g, d=d)
        real = Real(country, start, end, data, since=2000)
        real.need("debt", "budget_balance", "primary_balance", "growth", "deflator_inflation")
        facts, t = debt_numbers(real)
        if facts["i"] < 0:
            raise ValueError(
                f"The government of {the(real.country)} received more interest than it paid, so its net interest rate is {show(100 * facts['i'])} percent of its debt, {span(facts['i'].years)}. "
                "This model is about a government that pays for its debt. Choose another country, or other years with start= and end=."
            )
        real.fits(GovernmentDebt, facts)
        made = GovernmentDebt.make(name or real.country, **facts)
        note = "Interest is net of the interest that the government receives."
        return real.tell(made, facts, " ".join(i for i in (note, gdp_inflation(real, t.iloc[1:])[1]) if i))
    return GovernmentDebt.make(name or "Islandia", i=i, g=g, d=d, b=b0)


class ForeignDebt(Ratio):
    """The net foreign assets of a country, compared with its GDP. A negative number is a foreign debt."""

    function = "foreign_debt"
    keywords = ("nx", "g", "r", "f")
    arguments = {"f": "f0"}
    also = {"f0": "f", "f_0": "f"}
    example = "Δf = (r − g) / (1 + g) × f + nx"
    limits = {
        "nx": (-0.5, 0.5, "It is a share of GDP as a fraction, so a deficit of 3 percent is nx=-0.03."),
        "g": (-0.1, 0.5, "It is a growth rate as a fraction, so 4 percent is g=0.04."),
        "r": (-0.05, 0.5, "It is a fraction, so 2 percent is r=0.02."),
        "f": (-10, 10, "It is a share of GDP as a fraction, so a debt of 50 percent is f0=-0.5."),
    }
    axis_names = {"Δf": "Change of assets (share of GDP), Δf", "stabilizing": "Trade balance (share of GDP)"}
    meaning = {
        "nx": "trade balance as a share of GDP",
        "g": "growth rate of nominal GDP",
        "r": "return on foreign assets",
        "f": "net foreign assets as a share of GDP",
        "Δf": "change of net foreign assets as a share of GDP",
        "f*": "net foreign assets in the steady state",
        "stabilizing": "trade balance that keeps the ratio constant",
    }
    shown = {"g": bar("g"), "r": bar("r"), "f": dated("f"), "Δf": (r"\Delta f_{t+1}", "Δf<sub>t+1</sub>"), "stabilizing": (r"nx_{\text{stable}}", "nx<sub>stable</sub>")}
    starts = {"f": ("f_0", "f<sub>0</sub>")}
    rows = ["Δf = (r − g) / (1 + g) × f + nx", "f* = (1 + g) nx / (g − r)", "stabilizing = −(r − g) / (1 + g) × f"]
    axes = (("f", "Δf"), ("nx", "Δf"), ("nx", "f*"))
    reach = {"nx": (-0.06, 0.06), "g": (0.0, 0.1), "r": (0.0, 0.08), "f": (-1.5, 1.5)}
    main = "f"
    what, title, short, stock, new, rate = "the ratio of net foreign assets to GDP", "Net foreign assets of ", "The change of net foreign assets of ", "f", "nx", "r"
    rate_name, each_year = "return on foreign assets", "the trade balance"
    called = "foreign_debt"
    real_letters = ("nx", "g", "f")
    old = ("old foreign debts and assets become", "old foreign debts and assets stay")
    whole_ratio = 0.01
    rises = "so the ratio rises: compared with its GDP, the country owes less, or it owns more."
    falls = "so the ratio falls: compared with its GDP, the country owes more, or it owns less."
    why = {
        "nx": ("The trade balance is higher", "The trade balance is lower", "The trade balance of each year is added to the net foreign assets: a surplus makes them larger, and a deficit makes them smaller."),
        "g": ("GDP grows faster", "GDP grows more slowly", "Growth makes every debt and every asset smaller compared with GDP."),
        "r": ("The return on foreign assets is higher", "The return on foreign assets is lower", "The return is added to the old debt or to the old assets every year."),
        "f": ("The country starts with more foreign assets, or with a smaller debt", "The country starts with fewer foreign assets, or with a larger debt", "The trade balance and the two rates are the same, so only the old assets make the difference."),
    }  # fmt: skip

    here = {
        "nx": "The trade balance is added at every ratio, so the line moves by the same amount everywhere.",
        "g": "Growth makes every debt and every asset smaller compared with GDP, so the line moves more where these are larger.",
        "r": "The return is paid on the old debt or on the old assets, so the line moves more where these are larger.",
    }

    def _question(self, d: Drawing) -> object:
        nx = d.now("nx")
        return first_of(
            (calc("*", self._settles(d), -1), super()._question(d)),
            (nx, "Move nx to −0.03, a trade deficit. What does the country owe in the steady state?"),
            otherwise="Move nx to 0.03, a trade surplus. What does the country own in the steady state?",
        )  # fmt: skip

    graphs = Ratio.graphs | {"required surplus": "_draw_surplus"}

    def _draw_surplus(self) -> Graph:
        """The trade balance that keeps the ratio constant, for every ratio of net foreign assets: equation (4) of Appendix J."""
        d = Debts(self)
        low, high = self._ends(d, 0)
        need, r, g = d.now("stabilizing"), d.now("r"), d.now("g")
        amount = tenth(calc("*", calc("size", need), 100))
        what = first_of(
            (calc("-", need, 0.0005), words("the country needs a trade surplus of ", amount, " percent of GDP to keep the ratio constant.")),
            (calc("-", calc("*", need, -1), 0.0005), words("the country can have a trade deficit of ", amount, " percent of GDP, and the ratio stays constant.")),
            otherwise="the ratio stays constant when exports pay for imports.",
        )  # fmt: skip
        owes = words("With net foreign assets of ", tenth(calc("*", d.now("f"), 100)), " percent of GDP, ", what)
        why = first_of(
            (calc("-", calc("-", r, g), 1e-9), " Interest adds to the debt faster than GDP grows."),
            (calc("-", calc("-", g, r), 1e-9), " GDP grows faster than interest adds to the debt, so a debtor needs no surplus."),
            otherwise=" Interest and growth cancel each other.",
        )  # fmt: skip
        reasons = {
            "said": "the trade balance that keeps the ratio constant", "f": self.why["f"][:2] + ("A larger debt costs more interest, so it needs a larger surplus.",) * 2,
            "r": self.why["r"][:2] + ("Each unit of debt adds more interest, so the line becomes steeper.", "Each unit of debt adds less interest, so the line becomes flatter."), "g": self.why["g"][:2] + ("Growth makes the old debt smaller compared with GDP, so a smaller surplus is enough.", "Growth helps less, so a larger surplus is needed."),
        }  # fmt: skip
        return d.curve("f", "stabilizing", ends=(low, high), title=words("The trade balance that keeps the foreign debt of ", d.place(), " constant"), first=words(owes, why), reasons=reasons, still="Move r below g. What happens to the surplus that a debtor needs?")

    def _draw_data(self) -> Graph:
        """The path of the model beside the current accounts of a real country, added up."""
        return assets_beside_data(self)

    def _ends(self, d: Drawing, rest: object) -> tuple:
        side = level(1.5, calc("*", calc("most", calc("size", d.now("f")), if_positive(calc("-", 4, calc("size", rest)), calc("size", rest), 0)), 1.2))
        return calc("*", side, -1), side


US = "United States"
FAST = 0.10  # with a growth rate of nominal GDP above this, foreign debts in dollars need a warning
OWN_MONEY = (
    "In the data, nominal GDP grew by {} percent a year, mostly because of prices in the own money. Most foreign debts are in dollars, and the dollar usually becomes more expensive too when prices at home rise so fast. "
    "So a debt in dollars does not shrink as fast, compared with GDP, as in this model."
)
OWNED = "Net foreign assets: U.S. Bureau of Economic Analysis, via FRED"


def foreign_numbers(real: Real) -> tuple[dict[str, Fact | None], pd.DataFrame]:
    """The numbers of the model: averages of the years after the first one, and for the United States also the first net foreign assets.

    The table has the numbers of each year, and the current accounts of the years added up, all in percent of the GDP of that year.
    """
    columns = ("net_exports", "current_account", "growth", "deflator_inflation")
    t = real.values(*columns, least=6)
    years = np.asarray(t.index)
    t = t[years >= max([years[0], *(years[1:][np.diff(years) > 1])])]  # the last years without a gap
    if len(t) < 6:
        raise real.gaps(columns, len(t), 6)
    owned = pd.Series(NAN, index=t.index)
    if real.country == US and US not in real.mine:
        owned = data("united states").set_index("year").foreign_assets.reindex(t.index)
        if not owned.notna().all():
            raise ValueError(f"The net foreign assets of the United States begin in {int(data('united states').dropna(subset=['foreign_assets']).year.min())}. Choose a later start.")
    first, last = int(t.index[0]), int(t.index[-1])
    prices, said = gdp_inflation(real, t.iloc[1:])
    nominal = ("growth", "deflator_inflation", *(["inflation"] if "take its place" in said else []))
    g = (1 + t.growth / 100) * (1 + prices / 100) - 1  # growth of nominal GDP
    begin = owned.iloc[0] if owned.notna().all() else 0.0
    trade, account = [begin], [begin]
    for year in t.index[1:]:
        trade.append(trade[-1] / (1 + g[year]) + t.net_exports[year])
        account.append(account[-1] / (1 + g[year]) + t.current_account[year])
    t = t.assign(g=g, owned=owned, trade=trade, account=account)
    later, span_ = t.iloc[1:], f"{first + 1} to {last}"
    return {
        "nx": real.fact(later.net_exports.mean() / 100, f"the average of net exports divided by GDP, {span_}", later.index, "net_exports"),
        "g": real.fact(_yearly(later.g), f"the average (compound) growth rate of nominal GDP, {span_}", later.index, *nominal),
        "f": Fact(begin / 100, f"the net foreign assets at the end of {first}, divided by GDP", (first, first), 1, ("foreign_assets",), OWNED) if begin else None,
    }, t  # fmt: skip


def assets_beside_data(model: ForeignDebt) -> Graph:
    """The path of the model, the net exports and the current accounts of each year added up, and for the United States its true net foreign assets."""
    real = model.true.real
    _, t = foreign_numbers(real)
    where, years = the(real.country), [int(y) for y in t.index]
    first, last = years[0], years[-1]
    trade, account = t.trade.iloc[-1], t.account.iloc[-1]

    def percent(x: float) -> str:
        return f"{show(round(x, 1))} percent".replace("-", "−")

    known = bool(t.owned.notna().all())
    gap = account - trade
    income = (
        f"The difference of {show(round(abs(gap), 1))} points holds the incomes and transfers between countries, which net exports leave out, such as interest, dividends, wages, and money that families send. It also holds errors in the data."
        if abs(gap) >= 1 else "So the incomes and transfers between countries, which net exports leave out, almost cancel out."
    )  # fmt: skip
    more = [([round(v, 2) for v in t.trade], GRAY, "dot", "net exports of each year, added up")]
    grown = float((1 + t.g.iloc[1:]).prod())
    older = "Older balances count less, because nominal GDP has grown since then, through production and through prices. " if grown > 1 else "Older balances count more, because nominal GDP has fallen since then. "
    f0 = calc("*", Debts(model).now("f"), 100)
    begins = if_positive(calc("-", calc("size", f0), 1e-7), words(" The black line begins at ", f0, " percent of GDP, your f0, and the lines of the data begin at zero. So compare how much they change, and not how high they are."), "")
    if known:
        more.append(([round(v, 2) for v in t.account], GAP, "dash", "current accounts, added up"))
        true = t.owned.iloc[-1]
        other = true - account
        told = (
            f"From {first} to {last}, the net foreign assets of {where} went from {percent(t.owned.iloc[0])} to {percent(true)} of GDP. "
            f"With the first number and the current account of each year, one would expect {percent(account)}. "
            f"The rest, {show(round(abs(other), 1))} points {'more' if other > 0 else 'less'}, comes from new prices of shares and other assets, from exchange rates, and from errors in the data. The equation of the model leaves these out."
        )  # fmt: skip
        note = "The black line uses the average net exports, the average growth rate, and the return r in every year."
    else:
        told = words(
            f"From {first} to {last}, the current accounts of {where} add up to {percent(account)} of the GDP of {last}. {older}"
            f"The net exports of each year alone give {percent(trade)}. {income}", begins,
        )  # fmt: skip
        note = f"The lines of the data begin at zero and show the change since {first}. New prices of assets are not in these lines."
    return path_beside_data(
        model, "f", years, t.owned if known else t.account, scale=100, title=f"The net foreign assets of {where}, {first} to {last}" if known else f"Trade and foreign assets of {where} since {first}",
        said="ratio of net foreign assets to GDP", axis_title="Net foreign assets (percent of GDP)" if known else f"Change since {first} (percent of GDP)", unit=" percent", low=None,
        first=told, still="Move nx until the black line ends where the blue one ends. How large would this trade balance be?", drawing=Debts, names=("the model", "the data" if known else "current accounts, added up"),
        more=tuple(more), note=note,
    )  # fmt: skip


def foreign_debt(
    nx: float = Usual(-0.03), g: float = Usual(0.04), r: float = Usual(0), f0: float = Usual(0), name: str | None = None,
    country: str | None = None, start: int | None = None, end: int | None = None, data: object = None,
) -> ForeignDebt:  # fmt: skip
    """The foreign debt of Chapter 19: a country with a trade deficit borrows from the rest of the world.

    pm.foreign_debt().plot()                     net foreign assets over the years, and their steady state
    pm.foreign_debt().change(r=0.02).plot()      a return on foreign assets
    pm.foreign_debt().change(nx=0.03).plot()     a trade surplus
    pm.foreign_debt().plot("dynamics")           the change of net foreign assets, for every ratio
    pm.foreign_debt(f0=-0.4, r=0.07, g=0.02).plot("required surplus")    the trade surplus that keeps a foreign debt constant (Appendix J)

    With true data:

    usa = pm.foreign_debt(country="United States")      net exports and growth since 2000, and the first net foreign assets
    usa.plot("data")                                    the path of the model beside the data
    pm.foreign_debt().plot("data", country="Bolivia")   the same graph for another country
    usa.sources()                                       where each number comes from

    All numbers are fractions of GDP or rates: -0.03 is a deficit of 3 percent of GDP.

    nx: trade balance, net exports as a share of GDP
    g: growth rate of nominal GDP
    r: return on foreign assets, which is also the interest rate on a foreign debt
    f0: net foreign assets in year 0 as a share of GDP. A debt is negative.
    name: the name of the economy
    country: a real country, such as "Japan" or "JPN". Then the data set nx and g, the averages of the years after the first one.
        For the United States, they also set f0. For other countries, f0 stays at zero, and the graph shows the change since
        the first year. r keeps the value of the book, and you can type another one.
    start, end: the first and the last year of the data. Without them, all years since 2000.
    data: your own table, with the columns year, net_exports, and current_account (percent of GDP), and growth and
        deflator_inflation (percent a year)

    The graphs are "path", "dynamics", and with a country also "data".
    """
    if country is not None or data is not None or start is not None or end is not None:
        real = Real(country, start, end, data, since=2000)
        real.need("net_exports", "current_account", "growth", "deflator_inflation")
        facts, t = foreign_numbers(real)
        refuse(country, data, nx=nx, g=g, **({"f0": f0} if facts["f"] is not None else {}))
        real.fits(ForeignDebt, facts)
        made = ForeignDebt.make(name or real.country, nx=facts["nx"], g=facts["g"], r=r, f=f0 if facts["f"] is None else facts["f"])
        note = "" if facts["f"] is not None else "The data of this library have no net foreign assets of this country."
        if facts["g"] > FAST and (1 + facts["g"]) ** 0.5 < 1 + t.deflator_inflation.iloc[1:].mean() / 100:  # prices grew faster than production
            note = " ".join(i for i in (note, OWN_MONEY.format(show(round(100 * facts["g"], 1)))) if i)
        return real.tell(made, facts, " ".join(i for i in (note, gdp_inflation(real, t.iloc[1:])[1]) if i))
    return ForeignDebt.make(name or "Islandia", nx=nx, g=g, r=r, f=f0)


__all__ = ["ForeignDebt", "GovernmentDebt", "foreign_debt", "government_debt"]
