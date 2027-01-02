"""The life-cycle model of consumption, Chapter 11: income changes a lot over a life, and consumption does not."""

from __future__ import annotations

from pymacro102._draw import Drawing
from pymacro102._live import Graph, calc, if_positive, level, when, words
from pymacro102._look import BLUE, GAP, INK, SHIFT, axis
from pymacro102._say import is_at, tenth
from pymacro102._steps import change, goes, moves, one_by_one
from pymacro102._words import show
from pymacro102.models._make import Book

PART = "(retire − 37.5) / T"  # the years at full income, as a part of the life
STARTS, ENDS = f"20 + 30 × {PART}", f"retire − 5 × {PART}"  # the ages at which income crosses consumption
LIFE = [("0", "y_low"), ("20", "y_low"), ("50", "y_high"), ("retire − 5", "y_high"), ("retire", "y_low"), ("T", "y_low")]
LENT, SAVED, SPENT = "rgba(138,109,0,0.20)", "rgba(15,138,109,0.20)", "rgba(138,109,0,0.20)"


class Ages(Drawing):
    """An age on the horizontal axis stays between its limits: nobody retires at 160."""

    def curve(self, x: str, y: str, *more, **options) -> Graph:
        if x in ("retire", "T"):
            low, high = self.model.reach[x]
            options.setdefault("ends", (low, calc("most", high, calc("most", self.now(x), self.start(x)))))
        return super().curve(x, y, *more, **options)


class LifeCycle(Book):
    """A household earns little when it is young and old, and it consumes its average income in every year."""

    keywords = ("y_low", "y_high", "retire", "T")
    example = "C = (y_low T + (y_high − y_low) (retire − 37.5)) / T"
    positive = ("y_high", "T")
    limits = {
        "y_low": (0, None, "An income cannot be below zero."),
        "retire": (55, 75, "The income of this life is highest from age 50 until five years before retirement, so the age of retirement is between 55 and 75."),
        "T": (76, 120, "The life has to be longer than the work, and retirement is possible until age 75. So T is between 76 and 120."),
    }
    whole = ("retire", "T")
    meaning = {
        "y_low": "income of one year when young and when old",
        "y_high": "highest income of one year, from age 50",
        "retire": "age of retirement",
        "T": "length of life (years)",
        "Y_life": "income of the whole life",
        "C": "consumption of each year",
        "saved": "saving of all years in which income is higher than consumption",
    }
    shown = {"y_low": (r"y_{\text{low}}", "y<sub>low</sub>"), "y_high": (r"y_{\text{high}}", "y<sub>high</sub>"), "retire": (r"\text{retire}", "retire"), "Y_life": (r"Y_{\text{life}}", "Y<sub>life</sub>"), "saved": (r"\text{saved}", "saved")}  # fmt: skip
    rows = ["Y_life = y_low T + (y_high − y_low) (retire − 37.5)", "C = Y_life / T", f"saved = (y_high − C) (retire − 55 + 17.5 (1 − {PART}))"]
    axes = (("T", "C"), ("retire", "C"), ("y_high", "C"), ("y_low", "C"), ("retire", "saved"))
    reach = {"retire": (55.0, 75.0), "T": (76.0, 100.0)}
    graphs = {"life": "_draw_life"}
    speak = "level"
    main = "C"

    def _solve(self) -> None:
        super()._solve()
        n = self._numbers
        if {"y_low", "y_high"} <= n.keys():
            if n["y_high"] < n["y_low"] - 1e-9:
                raise ValueError(f"y_high (highest income) cannot be {show(n['y_high'])}, because it is below y_low = {show(n['y_low'])}.")
            middle = (n["y_low"] + n["y_high"]) / 2  # the two sliders meet here, so the highest income is never the lower one
            self.reach = type(self).reach | {"y_low": (0.0, middle), "y_high": (middle, 2 * n["y_high"])}

    def _drawing(self, x: str = "", y: str = "", **more) -> Drawing:
        return Ages(self, **more)

    def _draw_life(self) -> Graph:
        """Income and consumption at each age, and what the household borrows, saves, and spends later: Figure 11.5."""
        d = Drawing(self)
        c, ages, income = d.now("C"), [], []
        for k, ((a, y), (b, z)) in enumerate(zip(LIFE, LIFE[1:], strict=False)):  # some points between two corners, so that a reader can point at any age
            for j in range(8 if k < len(LIFE) - 2 else 9):
                ages.append(f"({a}) + {j / 8} × (({b}) − ({a}))")
                income.append(f"({y}) + {j / 8} × (({z}) − ({y}))")
        starts, ends, seen = d.now(STARTS), d.now(ENDS), calc("-", d.now("y_high − y_low"), 1e-9)
        corner = lambda *names: [d.now(i) for i in names]  # noqa: E731
        for across, up, color in (
            (corner("0", "20", STARTS, "0"), corner("y_low", "y_low", "C", "C"), LENT),
            (corner(STARTS, "50", "retire − 5", ENDS), corner("C", "y_high", "y_high", "C"), SAVED),
            (corner(ENDS, "retire", "T", "T"), corner("C", "y_low", "y_low", "C"), SPENT),
        ):
            d.data.append({"type": "scatter", "mode": "lines", "hoverinfo": "skip", "x": across, "y": up, "fill": "toself", "fillcolor": color, "line": {"width": 0}, "visible": if_positive(seen, True, False)})
        d.shift = list(self.keywords)
        lines = ((ages, income, BLUE, "income"), ([f"{j / 8} × T" for j in range(9)], ["C"] * 9, INK, "consumption"))
        for across, up, color, name in lines:
            (x, y), (x0, y0) = (([f(i) for i in across], [f(i) for i in up]) for f in (d.now, d.start))
            hover = f"age %{{x:.3~g}}<br>{name}: %{{y:.3~g}}"
            d.old(x0, y0, (x, y), color, hover)
            d.line(x, y, color, hover)
        d.note(d.now("T"), c, "consumption", INK, xanchor="right", yanchor="bottom", yshift=3)
        under = calc("-", d.now("y_low"), calc("*", d.now("y_high"), 0.08))  # an income near zero has no room for a name below its line
        d.note(d.now("T"), d.now("y_low"), "income", BLUE, xanchor="right", yanchor=if_positive(under, "top", "bottom"), yshift=if_positive(under, -3, 3))
        room = calc("-", calc("-", ends, starts), 1)
        for across, up, text in (
            (calc("*", starts, 0.42), d.now("(y_low + C) / 2"), "borrows,<br>or gets help"),
            (calc("*", calc("+", d.now("50"), d.now("retire − 5")), 0.5), d.now("(C + y_high) / 2"), "saves"),
            (calc("*", calc("+", d.now("retire"), d.now("T")), 0.5), d.now("(y_low + C) / 2"), "uses<br>savings"),
        ):  # fmt: skip
            d.note(across, up, if_positive(calc("least", seen, room), text, ""), SHIFT if text == "saves" else GAP, xanchor="center", yanchor="middle", bgcolor="rgba(0,0,0,0)")
        right, top = level(90, calc("*", d.now("T"), 1.02)), level(1.25 * d.number("y_high"), calc("*", d.now("y_high"), 1.1))
        d.layout["xaxis"] = axis("Age (years)", range=[0, right])
        d.layout["yaxis"] = axis("Income and consumption of one year", range=[0, top])
        d.layout["margin"] |= {"r": 24}
        d.legend = [{"mark": "line", "text": "income", "color": BLUE, "show": True}, {"mark": "line", "text": "consumption", "color": INK, "show": True}]

        def told(f, opening: object) -> dict:
            first, last = (calc("round", f(i)) for i in (STARTS, ENDS))
            return words(
                opening, "This is the average income of ", f("T"), " years. ",
                if_positive(calc("-", f("y_high − y_low"), 1e-9), words(
                    "Income is higher than this from age ", first, " to age ", last, ", and in these years the household saves ", tenth(f("saved")),
                    " in all. The same amount pays for its debts from the years before, and for its consumption after age ", last, "."),
                    "Income is the same in every year, so the household never borrows and never saves."),
            )  # fmt: skip

        result = goes("Consumption", d.start("C"), d.now("C"))

        def round_(letter: str, up: str, down: str, *why: str) -> tuple:
            first = moves(d, letter, words(up, ": ", change(d, letter), ". "), words(down, ": ", change(d, letter), ". "))
            return [letter], [("plain", "Another average income", words(first, result, ". ", moves(d, letter, why[0], why[-1])))]

        stays = lambda f: words("Consumption is ", f("C"), " in every year. ")  # noqa: E731
        one_by_one(d, told(d.start, stays(d.start)), [
            round_("y_low", "The household earns more when it is young and old", "The household earns less when it is young and old", "It borrows and saves less, because its income changes less over the life.", "It borrows and saves more, because its income changes more over the life."),
            round_("y_high", "The household earns more in the middle of its life", "The household earns less in the middle of its life", "It consumes a part of this income in every year of its life, also when it is young and old. So consumption rises by less than the highest income.", "It spreads this loss over every year of its life. So consumption falls by less than the highest income."),
            round_("retire", "The household works longer", "The household stops working earlier", "Income of the whole life is higher, and the number of years is the same.", "Income of the whole life is lower, and the number of years is the same."),
            round_("T", "The household lives longer", "The life is shorter", "The same work has to pay for more years in old age, so the household saves more in the middle of its life.", "The same work pays for fewer years in old age, so the household saves less in the middle of its life."),
        ], words("Together: ", goes("consumption", d.start("C"), d.now("C"))))  # fmt: skip
        still = if_positive(is_at(d.now("retire"), 70), "The household lives for 90 years: move T. Why does it consume less, although its income is the same?", "The household works until age 70: move retire. Does consumption change only in old age, or in every year?")
        letters = [i for i in self.keywords if i in d.now_numbers]
        return d.finish(words("Income and consumption over the life of ", d.place()), d.story([], letters, still, [], told(d.now, when("any", words(result, " in every year. "), stays(d.now)))), d.sliders(letters), [*d.equation("Y_life"), *d.equation("C")])  # fmt: skip


def life_cycle(y_low: float = 1, y_high: float = 7.5, retire: float = 65, T: float = 80, name: str = "a household") -> LifeCycle:
    """The life-cycle model of consumption, Chapter 11: a household consumes its average income in every year of its life.

    pm.life_cycle().plot()                     income and consumption at each age, and the years of saving
    pm.life_cycle().change(retire=70).plot()   a longer work: more consumption in every year
    pm.life_cycle().change(T=90).plot()        a longer life: the same income for more years
    pm.life_cycle()["C"]                       consumption alone

    y_low: income of one year until age 20, and again from retirement on
    y_high: highest income of one year. Income rises from y_low at age 20 to y_high at age 50, and stays there until five years before
        retirement. Then it falls to y_low.
    retire: age of retirement, from 55 to 75
    T: length of life in years, from 76 to 120
    name: the name of the household

    There is no interest, so all consumption of the life is equal to all income of the life. Income of the life is
    Y_life = y_low T + (y_high − y_low) (retire − 37.5). The number 37.5 comes from the two slopes: income that rises from age 20 to 50 adds as
    much as a highest income from age 35 on, and the fall in the last five years takes away 2.5 years.
    saved is the saving of the years with a high income. It is also all that the household borrows when young and uses when old.

    The only graph is "life".
    """
    return LifeCycle.make(name, y_low=y_low, y_high=y_high, retire=retire, T=T)


__all__ = ["LifeCycle", "life_cycle"]
