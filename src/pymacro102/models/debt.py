"""The debt of a government and the foreign debt of a country, both compared with GDP: Chapters 18 and 19."""

from __future__ import annotations

from pymacro102._draw import Drawing
from pymacro102._live import Graph, calc, if_positive, level, words
from pymacro102._look import GAP
from pymacro102._say import hundredth, tenth
from pymacro102._steps import instead
from pymacro102.models._make import Book, bar, dated
from pymacro102.models.diagram import capital_, path_steps


class Ratio(Book):
    """A debt ratio: old debt grows with the interest rate and shrinks with the growth of GDP, and new debt comes on top."""

    path_graph = "path"
    years = 60
    when = 60
    graphs = {"path": "_draw_path", "dynamics": "_draw_dynamics"}
    what, after, stock, new, rate = "the debt ratio", "", "b", "d", "i"
    shape, called = "line", "interest rate"
    why: dict[str, tuple] = {}

    def _settles(self, d: Drawing, start: bool = False) -> dict:
        """Positive when GDP grows faster than the interest rate. Then the ratio converges to a steady state."""
        return calc("-", (d.start if start else d.now)(f"g − {self.rate}"), 1e-6)

    def _draw_path(self) -> Graph:
        """The debt ratio over the years, and its steady state."""
        d = Drawing(self)
        n, y, unit = self.years, self.stock, self.after
        rest = d.now(f"(1 + g) {self.new} / max(0.000001, g − {self.rate})")
        settles = self._settles(d)
        rounds = [(i, *self.why[i]) for i in self.keywords if i in self.why]
        path_steps(d, y, n, self.what, rounds, unit=unit)
        begin = words(capital_(self.what), " goes from ", self._say(d.now(y)), " to ", self._say(d.now(y, year=n)), f" in {n} years. ")
        first = words(begin, if_positive(
            settles, words(f"GDP grows faster than the {self.called}, so the old balance becomes smaller compared with GDP, and the ratio converges to a steady state of ", self._say(rest), "."),
            if_positive(calc("-", calc("size", d.now(f"g − {self.rate}")), 1e-6), f"The {self.called} is higher than the growth of GDP, so the old balance becomes larger compared with GDP, and the ratio has no stable steady state.", f"The {self.called} is equal to the growth of GDP, so the old balance stays the same compared with GDP, and only the new balance of each year moves the ratio."),
        ))  # fmt: skip
        near = calc("least", settles, calc("-", calc("*", calc("most", calc("max", calc("size", d.years(n, y))), calc("max", calc("size", d.years(n, y, start=True)))), 2.2), calc("size", rest)))
        made = d.path(y, n, rest=if_positive(near, rest, d.now(y)), rests=near, first=first, title=words(self.title, d.place()), still=self.still,
                      tell=[instead(f"{self.what} in year {n}", self._round(d.start(y, year=n)), self._round(d.now(y, year=n)), self.after)])  # fmt: skip
        made._picture.story["outcomes"] = []
        made._picture.equations = [*d.equation("Δ" + y), *d.equation(y + "*"), *d.equation("stabilizing")]
        return made

    def _say(self, x: object) -> dict:
        return words(self._round(x), self.after)

    def _round(self, x: object) -> dict:
        return tenth(x) if self.after else hundredth(x)

    def _draw_dynamics(self) -> Graph:
        """The change of the ratio for every ratio: where the line crosses zero, the ratio stays."""
        d = Drawing(self)
        y = self.stock
        rest, settles = d.now(f"(1 + g) {self.new} / max(0.000001, g − {self.rate})"), self._settles(d)
        low, high = self._ends(d, if_positive(settles, rest, 0))
        seen = calc("least", settles, calc("least", calc("-", rest, low), calc("-", high, rest)))
        d.dot(rest, 0, if_positive(seen, "steady state", ""), "top right", GAP, words("steady state: ", rest), symbol="square", visible=if_positive(seen, True, False))
        why = {i: (up, down, later) for i, (up, down, later) in self.why.items()}
        why[y] = (*self.why[y][:2], "")
        made = d.curve(y, "Δ" + y, ends=(low, high), title=words(self.short, d.place()), still="Where does the line cross zero? What happens to the ratio on the left and on the right of this point?", reasons=why)
        move = d.now("Δ" + y)
        told = if_positive(calc("-", calc("size", move), 1e-6), words("At this ratio, the change is ", if_positive(move, "positive, so the ratio rises.", "negative, so the ratio falls.")), "At this ratio, nothing changes.")
        made._picture.story["notes"] = [*made._picture.story["notes"], {"moved": [i for i in self.keywords if i in d.now_numbers], "text": told}]
        return made


class GovernmentDebt(Ratio):
    """The debt-GDP ratio of a government."""

    keywords = ("i", "g", "d", "b")
    arguments = {"b": "b0"}
    also = {"b0": "b", "b_0": "b"}
    example = "Δb = (i − g) / (1 + g) × b + d"
    limits = {
        "i": (-0.05, 0.5, "It is a fraction, so 3 percent is i=0.03."),
        "g": (-0.1, 0.5, "It is the growth rate of GDP as a fraction, so 4 percent is g=0.04."),
        "d": (-50, 50, "It is a percentage of GDP. A primary surplus is negative."),
        "b": (0, 1000, "It is a percentage of GDP, so it is zero or more."),
    }
    meaning = {
        "i": "interest rate on the debt",
        "g": "growth rate of GDP",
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
    still = "Move i above g. Does the ratio still converge?"
    why = {
        "i": ("The government pays a higher interest rate", "The government pays a lower interest rate", "Interest is added to the old debt every year, so the effect becomes larger with time."),
        "g": ("GDP grows faster", "GDP grows more slowly", "The ratio is debt divided by GDP, so growth changes the ratio every year, also without new debt."),
        "d": ("The primary deficit is larger: the government spends more, or it taxes less", "The primary deficit is smaller: the government spends less, or it taxes more", "The primary balance of each year changes the debt, and interest comes on top, so the difference becomes larger with time."),
        "b": ("The government starts with more debt", "The government starts with less debt", "The deficit and the two rates are the same, so only the old debt makes the difference."),
    }  # fmt: skip

    def _ends(self, d: Drawing, rest: object) -> tuple:
        return 0, level(250, calc("*", calc("most", d.now("b"), if_positive(calc("-", 400, rest), rest, 0)), 1.2))


def government_debt(b0: float = 99.5, i: float = 0.03, g: float = 0.04, d: float = 2, name: str = "Islandia") -> GovernmentDebt:
    """The debt-GDP ratio of Chapter 18: old debt grows with the interest rate and shrinks with the growth of GDP.

    pm.government_debt().plot()                      the ratio over the years, and its steady state
    pm.government_debt().change(i=0.05).plot()       an interest rate above the growth of GDP
    pm.government_debt().change(d=0).plot()          a balanced primary budget
    pm.government_debt().plot("dynamics")            the change of the ratio, for every ratio
    pm.government_debt(i=0.05).table()               the primary surplus that keeps the ratio constant

    b0: debt-GDP ratio in year 0, in percent
    i: interest rate on the debt, such as 0.03 for 3 percent
    g: growth rate of GDP, such as 0.04 for 4 percent
    d: primary deficit in percent of GDP. A primary surplus is negative.
    name: the name of the economy

    The graphs are "path" and "dynamics".
    """
    return GovernmentDebt.make(name, i=i, g=g, d=d, b=b0)


class ForeignDebt(Ratio):
    """The net foreign assets of a country, compared with its GDP. A negative number is a foreign debt."""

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
    meaning = {
        "nx": "trade balance as a share of GDP",
        "g": "growth rate of nominal GDP",
        "r": "return on foreign assets",
        "f": "net foreign assets as a share of GDP",
        "Δf": "change of net foreign assets",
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
    called = "return on foreign assets"
    still = "Move nx to 0.03, a trade surplus. What does the country own in the steady state?"
    why = {
        "nx": ("The trade balance is higher", "The trade balance is lower", "The trade balance of each year is added to the net foreign assets: a surplus makes them larger, and a deficit makes them smaller."),
        "g": ("GDP grows faster", "GDP grows more slowly", "Growth makes every debt and every asset smaller compared with GDP."),
        "r": ("The return on foreign assets is higher", "The return on foreign assets is lower", "The return is added to the old debt or to the old assets every year."),
        "f": ("The country starts with more foreign assets", "The country starts with fewer foreign assets, or with a debt", "The trade balance and the two rates are the same, so only the old assets make the difference."),
    }  # fmt: skip

    def _ends(self, d: Drawing, rest: object) -> tuple:
        side = level(1.5, calc("*", calc("most", calc("size", d.now("f")), if_positive(calc("-", 4, calc("size", rest)), calc("size", rest), 0)), 1.2))
        return calc("*", side, -1), side


def foreign_debt(nx: float = -0.03, g: float = 0.04, r: float = 0, f0: float = 0, name: str = "Islandia") -> ForeignDebt:
    """The foreign debt of Chapter 19: a country with a trade deficit borrows from the rest of the world.

    pm.foreign_debt().plot()                     net foreign assets over the years, and their steady state
    pm.foreign_debt().change(r=0.02).plot()      a return on foreign assets
    pm.foreign_debt().change(nx=0.03).plot()     a trade surplus
    pm.foreign_debt().plot("dynamics")           the change of net foreign assets, for every ratio

    All numbers are fractions of GDP or rates: -0.03 is a deficit of 3 percent of GDP.

    nx: trade balance, net exports as a share of GDP
    g: growth rate of nominal GDP
    r: return on foreign assets, which is also the interest rate on a foreign debt
    f0: net foreign assets in year 0 as a share of GDP. A debt is negative.
    name: the name of the economy

    The graphs are "path" and "dynamics".
    """
    return ForeignDebt.make(name, nx=nx, g=g, r=r, f=f0)


__all__ = ["ForeignDebt", "GovernmentDebt", "foreign_debt", "government_debt"]
