"""The money market, Chapter 12: the central bank chooses the supply of money or the interest rate, and never both."""

from __future__ import annotations

import re

from pymacro102._draw import Drawing
from pymacro102._live import Graph, calc, if_positive, level, words
from pymacro102._look import BLUE, INK
from pymacro102._say import first_of, hundredth
from pymacro102._steps import differ
from pymacro102._words import show
from pymacro102.models._make import Book
from pymacro102.models.diagram import Line, before_and_after, cross

M = 5  # the supply of money of Figure 12.18
ONE_OF_TWO = "The central bank chooses the supply of money M_s or the interest rate i, and the market gives the other one. So give only one of them, for example pm.money_market(M_s=4) or pm.money_market(i=5)."


class MoneyMarket(Book):
    """Money demand falls with the nominal interest rate. The central bank gives the other line."""

    keywords = ("M_s", "i", "m_0")
    example = "i = m_0 − M_s"
    positive = ("m_0",)
    limits = {
        "M_s": (0, None, "An amount of money cannot be below zero."),
        "i": (0, None, "The nominal interest rate cannot fall below zero, because people would hold cash. This is the zero lower bound."),
    }
    shape = "line"
    meaning = {
        "M_s": "supply of money",
        "i": "nominal interest rate (percent)",
        "m_0": "money that people want to hold at an interest rate of zero",
    }
    shown = {"M_s": ("M^s", "M<sup>s</sup>"), "m_0": ("m_0", "m<sub>0</sub>")}
    axes = (("M_s", "i"), ("m_0", "i"), ("i", "M_s"), ("m_0", "M_s"))
    graphs = {"diagram": "_draw_diagram"}
    speak = "level"

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        return ["M_s = m_0 − i"] if "i" in letters else ["i = m_0 − M_s"]

    def _read(self, text: str) -> None:
        super()._read(text)
        mine = "i" if "i" in self._numbers else "M_s"
        self.main = "M_s" if mine == "i" else "i"
        self.axes = tuple(a for a in type(self).axes if a[1] == self.main)

    def _solve(self) -> None:
        super()._solve()
        n = self._numbers
        if {"M_s", "m_0"} <= n.keys() and n["M_s"] > n["m_0"] + 1e-9:
            raise ValueError(f"M_s (supply of money) cannot be {show(n['M_s'])} here. At an interest rate of zero, people want to hold {show(n['m_0'])}, and the nominal interest rate cannot fall below zero.")
        if {"i", "m_0"} <= n.keys() and n["i"] > n["m_0"] + 1e-9:
            raise ValueError(f"i (nominal interest rate) cannot be {show(n['i'])} percent here. At {show(n['m_0'])} percent, people already want to hold no money at all.")
        mine = "i" if "i" in n else "M_s"
        if {mine, "m_0"} <= n.keys():  # the sliders stop where the other number would fall below zero
            middle = n[mine] + 0.6 * (n["m_0"] - n[mine])
            self.reach = {mine: (0.0, middle), "m_0": (middle, 1.5 * n["m_0"])}

    def change(self, *lines: str, name: str | None = None, **new):
        other = self.main
        if other in new or any(isinstance(row, str) and re.fullmatch(rf"\s*{other}\s*=[\s\d.]+", row) for row in lines):
            kept = "interest rate i" if other == "M_s" else "supply of money M_s"
            value = new.get(other, self[other])
            value = show(float(value)) if isinstance(value, (int, float)) else "..."
            raise ValueError(f"In this economy, the central bank sets the {kept}, and the market gives {other}. To set {other}, begin with pm.money_market({other}={value}).")
        return super().change(*lines, name=name, **new)

    change.__doc__ = Book.change.__doc__

    def _draw_diagram(self) -> Graph:
        """Money demand and the supply of money: Figures 12.18 to 12.20."""
        d = Drawing(self)
        target = "i" in d.now_numbers
        demand = Line(
            "money demand", "m_0 − M", BLUE,
            {"m_0": ("People want to hold more money at every interest rate, for example because prices or output are higher", "People want to hold less money at every interest rate, for example because they pay more often with a card")},
            ("The interest rate is higher, so money is more expensive to hold, and people hold less of it.", "The interest rate is lower, so money is cheaper to hold, and people hold more of it."),
            gap=None if target else lambda q: words("At the old interest rate of ", d.start("i"), " percent, people want to hold ", q, " and there is only a supply of ", d.now("M_s"), if_positive(calc("-", q, d.now("M_s")), ". So banks offer a higher interest rate to keep the money of their customers.", ". So people put the rest into savings accounts and bonds, and the interest rate falls.")),
        )  # fmt: skip
        if target:
            supply = Line(
                "money supply", "i", INK, {"i": ("The central bank sets a higher interest rate", "The central bank sets a lower interest rate")},
                ("The central bank supplies as much money as people want to hold at its interest rate, so the amount of money rises, and the interest rate stays.", "The central bank supplies only as much money as people want to hold at its interest rate, so the amount of money falls, and the interest rate stays."),
                falls=False, way="up", by="x", tag=0.97,
            )  # fmt: skip
        else:
            supply = Line(
                "money supply", "M_s", INK, {"M_s": ("The central bank supplies more money", "The central bank supplies less money")},
                ("The supply of money is fixed, so the whole change of demand becomes a change of the interest rate: it rises.", "The supply of money is fixed, so the whole change of demand becomes a change of the interest rate: it falls."),
                turned=True, falls=False,
                gap=lambda q: words("At the old interest rate of ", d.start("i"), " percent, people want to hold ", d.now("m_0 − i", at={"i": d.start("i")}), ", and the supply is ", q, if_positive(calc("-", d.start("M_s"), q), ". Money is scarce, so banks have to offer a higher interest rate.", ". There is more money than people want to hold, so the interest rate falls.")),
            )  # fmt: skip
        wide = level(1.2 * d.number("m_0"), calc("*", d.now("m_0"), 1.05))
        cross(
            d, "M_s", "i", [demand, supply], ((0, wide), (0, wide)), ("the amount of money", "the interest rate"), ("", " percent"),
            titles=("Money, M", "Nominal interest rate, i (percent)"), on=("M", "i"),
        )  # fmt: skip
        letters = ["i" if target else "M_s", "m_0"]
        rate, money = hundredth(d.now("i")), hundredth(d.now("M_s"))
        fixed = d.now("m_0 − x", at={"x": d.start("M_s")})  # the rate when the supply stays as it was
        if target:
            told = words(
                "The central bank holds the interest rate at ", rate, " percent. For this, it supplies all the money that people want to hold at this rate: ", money, ".",
                if_positive(differ(d.now("m_0"), d.start("m_0"), 1e-9), if_positive(calc("+", fixed, 1e-9), words(" With a fixed supply of ", hundredth(d.start("M_s")), ", the interest rate would be ", hundredth(fixed), " percent."), ""), ""),
            )  # fmt: skip
            still = "People want to hold more money: raise m_0 by 1. What happens to the interest rate, and what happens to the supply of money?"
        else:
            told = words("People want to hold exactly the supply of ", money, " when the interest rate is ", rate, " percent.")
            still = "The central bank wants a higher interest rate. Does it need more money, or less? Move M_s and see."
        told = words(before_and_after(("the interest rate", hundredth(d.start("i")), rate, " percent"), ("the amount of money", hundredth(d.start("M_s")), money, "")), told)
        never = first_of(
            (calc("-", -1e-9, d.now("i")), " But the nominal interest rate cannot fall below zero, so the market cannot reach this point."),
            (calc("-", -1e-9, d.now("M_s")), " But nobody can hold less than no money, so the central bank cannot reach this point."),
        )
        told = words(told, never)
        return d.finish(
            words("The money market in ", d.place()), d.story([], letters, still, [], told), d.sliders(letters), d.equation("M_s" if target else "i"),
            "money demand: M = m<sub>0</sub> − i",
        )  # fmt: skip


def money_market(M_s: float | None = None, m_0: float = 10, i: float | None = None, name: str = "Islandia") -> MoneyMarket:
    """The money market of Chapter 12: people hold less money when the nominal interest rate is higher, M = m_0 − i.

    The central bank chooses one of two numbers, and the market gives the other one:

    pm.money_market().plot()                       a fixed supply of money: the supply line is upright, and i = m_0 − M_s
    pm.money_market().change(M_s=4).plot()         less money, so a higher interest rate
    pm.money_market().change(m_0=11).plot()        people want more money: with a fixed supply, the interest rate rises
    pm.money_market(i=5).change(m_0=11).plot()     with a target for the interest rate, the supply of money rises, and i stays
    pm.money_market(m_0=11, i=5)["M_s"]            the supply that this target needs

    M_s: supply of money. Without M_s and without i, it is 5.
    m_0: money that people want to hold at an interest rate of zero. It is larger when prices or output are higher.
    i: nominal interest rate in percent, when the central bank sets a target for it. Then the supply line is flat, at i. Give M_s or i, not both.
    name: the name of the economy

    In the model, one more point of i lowers the demand for money by one unit. The nominal interest rate is the price of holding
    money, because cash pays no interest.

    The only graph is "diagram".
    """
    if M_s is not None and i is not None:
        raise ValueError(ONE_OF_TWO)
    return MoneyMarket.make(name, M_s=M if M_s is None and i is None else M_s, i=i, m_0=m_0)


__all__ = ["MoneyMarket", "money_market"]
