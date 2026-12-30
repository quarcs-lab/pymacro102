"""Goods, money, and foreign lending in one diagram: IS-LM, the Mundell-Fleming model, and overshooting, Appendix K.

All values are changes from the start, in percent or in points. e is the change of E, the price of the home money in foreign
money, as in Chapter 20. So a depreciation is a negative e.
"""

from __future__ import annotations

from pymacro102._draw import Drawing
from pymacro102._live import Graph, calc, if_positive, level, words
from pymacro102._look import BLUE, GAP, GRAY, INK, QUIET, SHIFT, axis
from pymacro102._say import first_of, minus, tenth
from pymacro102._steps import Steps, both, change, differ, goes, moves, size, together
from pymacro102.models._make import Book, bar
from pymacro102.models.diagram import AGAIN, Line, cross, name_lines
from pymacro102.models.external import DUST

GAP_NAME = (r"\tilde{Y}", "Ỹ")
ZERO = {"zerolinewidth": 1.6}
SHOWN = {
    "Y_tilde": GAP_NAME, "a": bar("a"), "b_i": bar("b", "i"), "b_e": bar("b", "e"), "b_y": bar("b", "y"), "b_k": bar("b", "k"), "ψ": bar("ψ"), "i_w": ("i^w", "i<sup>w</sup>"),
    "e_e": ("e^e", "e<sup>e</sup>"),
}  # fmt: skip
MEANING = {
    "a": "change in demand (percent)",
    "m": "change in the quantity of money (percent)",
    "u": "change in the demand for money (percent)",
    "e": "change of the exchange rate (percent)",
    "i": "change of the interest rate (points)",
    "i_w": "change of the interest rate abroad (points)",
    "f": "change of the risk premium (points)",
    "e_e": "expected change of the exchange rate (percent a year)",
    "n": "years until the exchange rate returns",
    "b_i": "sensitivity of investment to the interest rate",
    "b_e": "sensitivity of net exports to the exchange rate",
    "b_y": "sensitivity of imports to output",
    "b_k": "mobility of capital",
    "ψ": "sensitivity of the demand for money to the interest rate",
    "Y_tilde": "output, compared with normal (percent)",
    "nx": "change of net exports (percent of output)",
}
REACH = {"a": (-6.0, 6.0), "m": (-8.0, 8.0), "u": (-8.0, 8.0), "e": (-20.0, 20.0), "i": (-4.0, 4.0), "i_w": (-3.0, 3.0), "f": (-3.0, 5.0), "e_e": (-6.0, 6.0), "n": (1.0, 6.0), "b_i": (0.25, 3.0), "b_e": (0.1, 1.0), "b_y": (0.05, 1.0), "b_k": (0.1, 10.0), "ψ": (0.5, 6.0)}
POSITIVE = ("b_i", "b_e", "b_y", "b_k", "ψ", "n")
CAUSE = {
    "a": ("Households, firms, the government, or foreigners want to buy more", "Households, firms, the government, or foreigners want to buy less"),
    "m": ("The central bank supplies more money", "The central bank supplies less money"),
    "u": ("People want to hold more money at every interest rate", "People want to hold less money at every interest rate"),
    "e": ("The home money is worth more foreign money, so exports fall and imports rise", "The home money is worth less foreign money, so exports rise and imports fall"),
    "i": ("The central bank raises its interest rate", "The central bank lowers its interest rate"),
    "i_w": ("The interest rate abroad rises", "The interest rate abroad falls"),
    "f": ("Foreign lenders ask for a larger risk premium", "Foreign lenders ask for a smaller risk premium"),
    "e_e": ("People expect the home money to gain more value, or to lose less", "People expect the home money to lose more value, or to gain less"),
    "n": ("The exchange rate needs more years to return", "The exchange rate returns sooner"),
    "b_i": ("Investment reacts more strongly to the interest rate", "Investment reacts less strongly to the interest rate"),
    "b_e": ("Trade reacts more strongly to the exchange rate", "Trade reacts less strongly to the exchange rate"),
    "b_y": ("A larger part of each additional unit of income is spent on imports", "A smaller part of each additional unit of income is spent on imports"),
    "b_k": ("Foreign lenders react more strongly to a difference in returns", "Foreign lenders react less strongly to a difference in returns"),
    "ψ": ("The demand for money reacts more strongly to the interest rate", "The demand for money reacts less strongly to the interest rate"),
}  # fmt: skip


def why(d: Drawing, letter: str) -> dict:
    """The reason of a change, as a sentence: demand rises: a goes from 0 to 4."""
    up, down = CAUSE[letter]
    return words(moves(d, letter, words(up, ": ", change(d, letter), ". "), words(down, ": ", change(d, letter), ". ")))


def level_of_output(d: Drawing, y: object = None) -> dict:
    """Output is 3.2 percent above normal."""
    y = d.now("Y_tilde") if y is None else y
    return first_of(
        (calc("-", y, DUST), words("Output is ", tenth(y), " percent above normal")), (calc("-", minus(y), DUST), words("Output is ", tenth(size(y)), " percent below normal")), otherwise="Output is at its normal level",
    )  # fmt: skip


def level_of_rate(i: object, what: str = "the interest rate") -> dict:
    """the interest rate is 1.1 points higher than before"""
    return first_of(
        (calc("-", i, DUST), words(f"{what} is ", tenth(i), if_positive(calc("-", 1e-9, size(calc("-", tenth(i), 1))), " point", " points"), " higher")),
        (calc("-", minus(i), DUST), words(f"{what} is ", tenth(size(i)), if_positive(calc("-", 1e-9, size(calc("-", tenth(size(i)), 1))), " point", " points"), " lower")),
        otherwise=f"{what} is where it was",
    )  # fmt: skip


def by(what: str, x: object, up: str, down: str, same: str, unit: str = " percent") -> dict:
    """the home money is 12 percent stronger"""
    return first_of((calc("-", x, DUST), words(what, " ", tenth(x), unit, " ", up)), (calc("-", minus(x), DUST), words(what, " ", tenth(size(x)), unit, " ", down)), otherwise=words(what, " ", same))


# IS-LM ---------------------------------------------------------------------------------------------


class ISLM(Book):
    """The goods market and the money market of one country, for a given exchange rate."""

    keywords = ("a", "m", "i", "u", "e", "b_i", "b_e", "b_y", "ψ")
    arguments = {"ψ": "psi"}
    example = "i = (Y_tilde − m + u) / ψ"
    positive = POSITIVE
    meaning = MEANING
    shown = SHOWN
    axes = (("i", "Y_tilde"), ("a", "Y_tilde"), ("m", "Y_tilde"), ("m", "i"), ("e", "Y_tilde"), ("u", "Y_tilde"))
    flipped = (("i", "Y_tilde"),)
    reach = REACH
    graphs = {"diagram": "_draw_diagram", "goods market": "_draw_goods", "money market": "_draw_money"}
    main = "Y_tilde"
    shape = "line"

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        if "i" in letters:  # the central bank fixes the interest rate, and money follows
            return ["Y_tilde = (a − b_i i − b_e e) / (1 + b_y)", "m = Y_tilde − ψ i + u", "nx = −b_e e − b_y Y_tilde"]
        return ["Y_tilde = (a − b_e e + (b_i / ψ) (m − u)) / (1 + b_y + b_i / ψ)", "i = (Y_tilde − m + u) / ψ", "nx = −b_e e − b_y Y_tilde"]

    def change(self, *lines: str, name: str | None = None, **new):
        told = {("m", True): "The central bank fixes the interest rate here, so the quantity of money follows, and you cannot choose it. Change i, or make the economy with bank=\"fixed money\".", ("i", False): "The central bank fixes money here, so the interest rate follows, and you cannot choose it. Change m, or make the economy with bank=\"fixed rate\"."}
        for i in new:
            if text := told.get((i, "i" in self._numbers)):
                raise ValueError(text)
        if "bank" in new:
            raise ValueError("The rule of the central bank belongs to the whole economy. Make a new one, such as pm.is_lm(a=4, bank=\"fixed rate\").")
        return super().change(*lines, name=name, **new)

    change.__doc__ = Book.change.__doc__

    def _draw_diagram(self) -> Graph:
        """The goods market and the money market together: Figure K.3."""
        d = Drawing(self)
        fixed = "i" in d.now_numbers
        less, more = "Borrowing is more expensive, so firms invest less, and output is lower.", "Borrowing is cheaper, so firms invest more, and output is higher."
        goods = Line("IS", "(a − b_e e − (1 + b_y) Y_tilde) / b_i", BLUE, {i: CAUSE[i] for i in ("a", "e", "b_i", "b_e", "b_y")}, (less, more), word="IS curve", pivot="(a − b_e e) / (1 + b_y)")
        if fixed:
            second = Line("interest rate", "i", INK, {"i": CAUSE["i"]}, ("The central bank keeps its interest rate and supplies the money that people want. So nothing slows the boom, and output rises by the full amount.", "The central bank keeps its interest rate and takes back the money that people do not want. So output falls by the full amount."), way="up", falls=False, word="line of the central bank", by="x")
        else:
            second = Line("LM", "(Y_tilde − m + u) / ψ", INK, {i: CAUSE[i] for i in ("m", "u", "ψ")}, ("Higher output needs more money. The central bank does not supply it, so the interest rate rises, and this slows the boom.", "Lower output needs less money, so the interest rate falls, and this softens the slump."), falls=False, word="LM curve", pivot="m − u")
        wide = level(6, calc("*", calc("most", size(d.now("Y_tilde")), size(d.start("Y_tilde"))), 1.35))
        tall = level(4, calc("*", calc("most", size(d.now("i")), size(d.start("i"))), 1.35))
        cross(d, "Y_tilde", "i", [goods, second], ((minus(wide), wide), (minus(tall), tall)), ("output", "the interest rate"), (" percent", " points"), titles=("Output, compared with normal, Ỹ (percent)", "Interest rate, change in points"))  # fmt: skip
        d.layout["xaxis"] |= ZERO
        d.layout["yaxis"] |= ZERO
        i, m = d.now("i"), d.now("m")
        first = words(level_of_output(d), ", and ", level_of_rate(i), ".")
        if fixed:
            first = words(first, " The central bank fixes the interest rate, so ", by("it has to supply", m, "more money", "less money", "no other quantity of money"), ".")
        else:
            brake = d.now("(a − b_e e) / (1 + b_y)")
            slowed = both(calc("-", calc("size", d.now("a − b_e e")), DUST), calc("-", 1e-9, calc("most", size(d.now("m")), size(d.now("u")))))
            first = words(first, if_positive(slowed, words(" With an unchanged interest rate, output would change by ", tenth(brake), " percent. The interest rate takes away the rest, because the central bank does not supply more or less money."), ""))
        letters = [k for k in self.keywords if k in d.now_numbers]
        still = "Raise a to 4. Why does output rise by the full amount here?" if fixed else "Raise a to 4. Why does output not rise by the full 3.2 percent?"
        return d.finish(words("Output and the interest rate in ", d.place()), d.story([], letters, still, [], first), d.sliders(letters), [*d.equation("Y_tilde"), *d.equation("i"), *d.equation("m")], "IS: the goods market is in balance. " + ("The flat line is the interest rate of the central bank." if fixed else "LM: the money market is in balance."))  # fmt: skip

    def _draw_goods(self) -> Graph:
        """The goods market alone, at an interest rate that does not move: Figure K.1."""
        def part(m: ISLM) -> GoodsMarket:
            return GoodsMarket.make(self.place, i=m._numbers.get("i", 0.0), **{k: m[k] for k in ("a", "e", "b_i", "b_e", "b_y")})

        made = part(self)
        made._before = part(self._before) if self._before is not None else None
        return made._draw()

    def _draw_money(self) -> Graph:
        """The money market alone, at an output that does not move: Figure K.2."""
        def part(m: ISLM) -> MoneyMarket:
            return MoneyMarket.make(self.place, Y_tilde=0.0, **{k: 0.0 if k == "m" and "i" in m._numbers else m[k] for k in ("m", "u", "ψ")})

        made = part(self)
        made._before = part(self._before) if self._before is not None else None
        return made._draw()


class GoodsMarket(Book):
    """The IS curve: output for every interest rate, at a given exchange rate."""

    keywords = ("i", "a", "e", "b_i", "b_e", "b_y")
    example = "Y_tilde = (a − b_i i − b_e e) / (1 + b_y)"
    positive, meaning, shown, reach = POSITIVE, MEANING, SHOWN, REACH
    rows = ["Y_tilde = (a − b_i i − b_e e) / (1 + b_y)"]
    axes = (("i", "Y_tilde"),)
    main = "Y_tilde"

    def _draw(self) -> Graph:
        d = Drawing(self)
        reasons = {i: (*CAUSE[i], "") for i in self.keywords} | {"i": (*CAUSE["i"], "Borrowing is more expensive, so firms invest less.", "Borrowing is cheaper, so firms invest more."), "e": (*CAUSE["e"], "")}
        low = minus(level(4, calc("*", calc("most", size(d.now("i")), size(d.start("i"))), 1.1)))
        first = words("At this interest rate, ", _small(level_of_output(d)), ".")
        side = level(6, calc("*", calc("most", size(d.now("Y_tilde")), size(d.start("Y_tilde"))), 1.35))
        return d.curve("i", "Y_tilde", flip=True, ends=(low, minus(low)), height=[minus(side), side], title=words("The goods market of ", d.place()), first=first, reasons=reasons, still="The currency loses 10 percent: move e to −10. By how much does output rise at an unchanged interest rate?")  # fmt: skip


class MoneyMarket(Book):
    """The LM curve: the interest rate at which people hold the existing money, for every output."""

    keywords = ("Y_tilde", "m", "u", "ψ")
    arguments = {"ψ": "psi"}
    example = "i = (Y_tilde − m + u) / ψ"
    positive, meaning, shown = POSITIVE, MEANING, SHOWN
    reach = REACH | {"Y_tilde": (-6.0, 6.0)}
    rows = ["i = (Y_tilde − m + u) / ψ"]
    axes = (("Y_tilde", "i"),)
    main = "i"

    def _draw(self) -> Graph:
        d = Drawing(self)
        reasons = {i: (*CAUSE[i], "") for i in ("m", "u", "ψ")} | {"Y_tilde": ("Output is higher, so people need more money for their purchases", "Output is lower, so people need less money for their purchases", "The quantity of money is the same, so people hold it only at another interest rate."), "unit": " points"}
        side = level(6, calc("*", calc("most", size(d.now("Y_tilde")), size(d.start("Y_tilde"))), 1.1))
        tall = level(4, calc("*", calc("most", size(d.now("i")), size(d.start("i"))), 1.35))
        first = words("At this output, ", level_of_rate(d.now("i")), ".")
        return d.curve("Y_tilde", "i", ends=(minus(side), side), height=[minus(tall), tall], title=words("The money market of ", d.place()), first=first, reasons=reasons, still="The central bank supplies 4 percent more money: move m to 4. What happens to the interest rate at an unchanged output?")  # fmt: skip


def _small(text: dict) -> dict:
    """The same sentence inside another one."""

    def low(x: object) -> object:
        if isinstance(x, str) and x.startswith("Output is"):
            return "output is" + x[9:]
        if isinstance(x, dict):
            return {k: low(v) for k, v in x.items()}
        return [low(v) for v in x] if isinstance(x, list) else x

    return low(text)


BANK = ("fixed money", "fixed rate")


def is_lm(
    a: float = 0, m: float | None = None, u: float = 0, e: float = 0, bank: str = "fixed money", i: float | None = None,
    b_i: float = 1, b_e: float = 1 / 3, b_y: float = 0.25, psi: float = 2, name: str = "Islandia",
) -> ISLM:  # fmt: skip
    """The goods market and the money market, Appendix K: output and the interest rate for a given exchange rate.

    pm.is_lm().change(a=4).plot()                    a boom in demand, when the central bank fixes the quantity of money
    pm.is_lm(bank="fixed rate").change(a=4).plot()   the same boom, when it fixes the interest rate
    pm.is_lm().change(m=4).plot(steps=True)          more money, step by step
    pm.is_lm().change(e=-10).plot("goods market")    a depreciation of 10 percent, at an unchanged interest rate
    pm.is_lm().change(m=4).plot("money market")      more money, at an unchanged output

    All values are changes from the start: 4 is 4 percent, or 4 points for an interest rate.

    a: change in demand, such as a tax cut
    m: change in the quantity of money. It belongs to bank="fixed money".
    u: change in the demand for money, such as a panic in which people want cash
    e: change of the exchange rate E, the price of the home money in foreign money. A depreciation is negative.
    bank: what the central bank holds constant, "fixed money" or "fixed rate"
    i: the interest rate that the central bank sets. It belongs to bank="fixed rate".
    b_i: fall of investment for each point of the interest rate
    b_e: fall of net exports for each percent of e
    b_y: rise of imports for each percent of output
    psi: fall of the demand for money for each point of the interest rate
    name: the name of the economy

    The graphs are "diagram", "goods market", and "money market". No data measure the shocks and the reactions of a real country, so this
    model has no country=. With pm.is_mp(country=...), you can compare a model of this kind with true data.
    """
    if bank not in BANK:
        raise ValueError(f'bank is "fixed money" or "fixed rate", and not {bank!r}.')
    if i is not None or bank == "fixed rate":
        if m is not None:
            raise ValueError("The central bank chooses the quantity of money or the interest rate, and not both. Leave out m or i.")
        return ISLM.make(name, a=a, i=i or 0.0, u=u, e=e, b_i=b_i, b_e=b_e, b_y=b_y, ψ=psi)
    return ISLM.make(name, a=a, m=m or 0.0, u=u, e=e, b_i=b_i, b_e=b_e, b_y=b_y, ψ=psi)


# The Mundell-Fleming model -------------------------------------------------------------------------

RATE_ABROAD = "The interest rate of this country cannot move away from the one that foreign lenders ask."


class MundellFleming(Book):
    """Goods, money, and foreign lending together. The regime says what the central bank holds constant: E, money, or its interest rate."""

    keywords = ("a", "m", "i", "u", "e", "i_w", "f", "e_e", "n", "b_k", "b_i", "b_e", "b_y", "ψ")
    arguments = {"ψ": "psi"}
    example = "Y_tilde = (a − b_i i − b_e e) / (1 + b_y)"
    positive = POSITIVE
    meaning = MEANING | {"part": "part of a lower foreign lending that trade has to replace"}
    shown = SHOWN
    hidden = ("part",)
    axes = (("a", "Y_tilde"), ("m", "Y_tilde"), ("i_w", "Y_tilde"), ("e", "Y_tilde"), ("a", "e"), ("m", "e"), ("i", "Y_tilde"), ("f", "Y_tilde"), ("b_k", "Y_tilde"))
    reach = REACH
    graphs = {"diagram": "_draw_diagram", "external balance": "_draw_external", "mobility": "_draw_mobility", "rules": "_draw_rules"}
    main = "Y_tilde"
    shape = "line"

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        goods, money, trade = "Y_tilde = (a − b_i i − b_e e) / (1 + b_y)", "m = Y_tilde − ψ i + u", "nx = −b_e e − b_y Y_tilde"
        moves_, back = "e = (a − b_i i − (1 + b_y) Y_tilde) / b_e", ["e_e = −e / n"] if "n" in letters else []
        if "e" in letters:  # a fixed exchange rate: money follows
            if "b_k" not in letters:
                return ["i = i_w + f − e_e", goods, money, trade]
            return ["Y_tilde = (a − b_i (i_w + f − e_e) − (b_e + b_i b_e / b_k) e) / (1 + b_y + b_i b_y / b_k)", "i = i_w + f − e_e + (b_e e + b_y Y_tilde) / b_k", money, trade]
        if "i" in letters:  # a flexible exchange rate, and the central bank sets its interest rate
            if "b_k" not in letters:
                return ["e = n (i − i_w − f)", goods, money, *back, trade]
            return ["part = b_e / (b_e + b_k / n)", "Y_tilde = (a − b_i i − part b_k (i − i_w − f)) / (1 + b_y − part b_y)", moves_, money, *back, trade]
        if "n" in letters:  # a flexible exchange rate that people expect to return
            if "b_k" not in letters:
                return ["i = (a + b_e n (i_w + f) − (1 + b_y) (m − u)) / (b_i + b_e n + ψ (1 + b_y))", "e = n (i − i_w − f)", "Y_tilde = m − u + ψ i", *back, trade]
            return ["part = b_e / (b_e + b_k / n)", "Y_tilde = (a + part b_k (i_w + f) + (b_i + part b_k) (m − u) / ψ) / (1 + b_y − part b_y + (b_i + part b_k) / ψ)", "i = (Y_tilde − m + u) / ψ", moves_, *back, trade]
        if "b_k" not in letters:
            return ["i = i_w + f − e_e", "Y_tilde = m − u + ψ i", moves_, trade]
        return ["Y_tilde = (a + b_k (i_w + f − e_e) + (b_i + b_k) (m − u) / ψ) / (1 + (b_i + b_k) / ψ)", "i = (Y_tilde − m + u) / ψ", moves_, trade]

    @property
    def rule(self) -> str:
        """What the central bank holds constant: the exchange rate, money, or the interest rate."""
        return "fixed" if "e" in self._numbers else "rate" if "i" in self._numbers else "money"

    def change(self, *lines: str, name: str | None = None, **new):
        told = {
            ("m", "fixed"): "With a fixed exchange rate, the central bank buys and sells foreign money at its promised rate, so it cannot choose the quantity of money. The model finds m.",
            ("i", "fixed"): "With a fixed exchange rate, the central bank cannot choose its interest rate. The model finds i.",
            ("e", "money"): "With a flexible exchange rate, the market decides the exchange rate. The model finds e.", ("e", "rate"): "With a flexible exchange rate, the market decides the exchange rate. The model finds e.",
            ("i", "money"): "The central bank fixes the quantity of money here, so the model finds i. For a central bank that sets its interest rate, write pm.mundell_fleming(\"flexible\", i=1).",
            ("m", "rate"): "The central bank sets its interest rate here, so the model finds m.",
        }  # fmt: skip
        for k in new:
            if k not in self._numbers and (text := told.get((k, self.rule))):
                raise ValueError(text)
        if "regime" in new:
            raise ValueError("The regime belongs to the whole economy. Make a new one, such as pm.mundell_fleming(\"flexible\", a=4).")
        if "b_k" in new and "b_k" not in self._numbers:
            raise ValueError(f"This economy has perfect capital mobility. Make it with another one first, such as pm.mundell_fleming(\"{'fixed' if self.rule == 'fixed' else 'flexible'}\", b_k=3).")
        return super().change(*lines, name=name, **new)

    change.__doc__ = Book.change.__doc__

    def _external(self, e: str = "e") -> str:
        """The interest rate at which foreign lending pays for the trade deficit, for every output."""
        numbers = self._numbers
        lenders = "i_w + f" + (f" + {e} / n" if "n" in numbers else " − e_e")
        return lenders + (f" + (b_e {e} + b_y Y_tilde) / b_k" if "b_k" in numbers else "")

    def _draw_diagram(self) -> Graph:
        """The three curves, before and after a change: Figures K.5 and K.6."""
        d, rule = Drawing(self), self.rule
        temp = self._at_first()
        y0, y1, i0, i1 = d.start("Y_tilde"), d.now("Y_tilde"), d.start("i"), d.now("i")
        first_y, first_i = d.now(temp[0], at=temp[2](d)), d.now(temp[1], at=temp[2](d))
        wide = level(6, calc("*", calc("most", size(first_y), calc("most", size(y1), size(y0))), 1.35))
        tall = level(4, calc("*", calc("most", size(first_i), calc("most", size(i1), size(i0))), 1.35))
        across, up = (minus(wide), wide), (minus(tall), tall)
        flat = "b_k" not in self._numbers
        lines = {
            "goods": Line("IS", "(a − b_e e − (1 + b_y) Y_tilde) / b_i", BLUE, tag=0.95, word="IS curve"),
            "money": Line("LM" if rule != "rate" else "interest rate", "(Y_tilde − m + u) / ψ" if rule != "rate" else "i", INK, falls=False, tag=0.95 if rule != "rate" else 0.02, word="LM curve"),
            "external": Line("BP", self._external(), SHIFT, falls=False, tag=0.06 if flat else 0.9, side=-1, word="BP curve"),
        }  # fmt: skip
        for part, line in lines.items():
            with d.part(part):
                hover = f"{line.name}<br>output: %{{x:.3~g}} percent<br>interest rate: %{{y:.3~g}} points"
                pair = d.pair("", line.of, line.of, "Y_tilde", across, calc("*", tall, 2), line.color, line.name, hover, pivot=y1, ways=("to the right", "to the left") if part == "goods" else ("to the left", "to the right") if part == "money" and rule != "rate" else (), rides=False)  # fmt: skip
                name_lines(d, line, pair, across, up)
        with d.part("was"):
            d.old_dot(y0, i0, (y1, i1), hover=words("output: ", y0, " percent<br>interest rate: ", i0, " points"))
        with d.part("point"):
            d.dot(y1, i1, hover=words("<b>equilibrium</b><br>output: ", y1, " percent<br>interest rate: ", i1, " points"))
        d.layout["xaxis"] = axis("Output, compared with normal, Ỹ (percent)", range=list(across), **ZERO)
        d.layout["yaxis"] = axis("Interest rate, change in points", range=list(up), **ZERO)
        d.layout["margin"] |= {"r": 24}
        letters = [k for k in self.keywords if k in d.now_numbers]
        self._steps_of(d, letters, temp, (first_y, first_i), across)
        title = {"fixed": "A fixed exchange rate in ", "money": "A flexible exchange rate in ", "rate": "A flexible exchange rate in "}[rule]
        still = {"fixed": "The government cuts taxes: move a to 4. Which curve has to follow, and why?", "money": "The central bank supplies more money: move m to 4. Then try a tax cut, a = 4. Which one works?", "rate": "The central bank lowers its interest rate: move i to −1. What happens to the exchange rate and to output?"}[rule]
        equations = [row for k in ("i", "Y_tilde", "e", "m") for row in d.equation(k)]
        under = "IS: goods market. " + ("LM: money market. " if rule != "rate" else "The flat black line is the interest rate of the central bank. ") + "BP: external balance, where foreign lending pays for the trade deficit."
        return d.finish(words(title, d.place()), d.story([], letters, still, [], self._told(d)), d.sliders(letters), equations, under)

    def _told(self, d: Drawing) -> object:
        """Output, and what had to follow: money with a fixed rate, and the exchange rate with a flexible one."""
        m, e = d.now("m"), d.now("e")
        begin = words(level_of_output(d), ", and ", level_of_rate(d.now("i")), ". ")
        currency = first_of((calc("-", e, DUST), words("The home money is ", tenth(e), " percent stronger, so net exports are weaker.")), (calc("-", minus(e), DUST), words("The home money is ", tenth(size(e)), " percent weaker, and this helps net exports.")), otherwise="The exchange rate is where it was.")
        if self.rule == "fixed":
            flow = first_of(
                (calc("-", m, DUST), words("To keep the exchange rate, the central bank buys foreign money with new home money, until money is ", tenth(m), " percent higher.")),
                (calc("-", minus(m), DUST), words("To keep the exchange rate, the central bank sells foreign money and takes back home money, until money is ", tenth(size(m)), " percent lower.")),
                otherwise="The central bank does not have to buy or sell foreign money.",
            )  # fmt: skip
            return words(begin, flow)
        if self.rule == "rate":
            return words(begin, currency)
        silent = both(calc("-", size(d.now("a")), DUST), calc("-", DUST, size(d.now("Y_tilde")))) if "b_k" not in self._numbers and "n" not in self._numbers else -1
        return words(begin, currency, if_positive(silent, " So demand changed, and output did not: trade pays for the whole change.", ""))

    def _at_first(self) -> tuple:
        """Output and the interest rate before money or the exchange rate has followed, and the numbers of the start that they need."""
        if self.rule == "fixed":
            y = "(a − b_e e + (b_i / ψ) (m_0 − u)) / (1 + b_y + b_i / ψ)"
            return y, f"({y} − m_0 + u) / ψ", lambda d: {"m_0": d.start("m")}
        if self.rule == "rate":
            return "(a − b_i i − b_e e_0) / (1 + b_y)", "i + 0 e_0", lambda d: {"e_0": d.start("e")}
        y = "(a − b_e e_0 + (b_i / ψ) (m − u)) / (1 + b_y + b_i / ψ)"
        return y, f"({y} − m + u) / ψ", lambda d: {"e_0": d.start("e")}

    def _steps_of(self, d: Drawing, letters: list[str], temp: tuple, spot: tuple, across: tuple) -> None:
        """Three steps for each change: the first effect, the flow of foreign money, and the new equilibrium."""
        rule, at = self.rule, temp[2](d)
        y0, y1, i0, i1 = d.start("Y_tilde"), d.now("Y_tilde"), d.start("i"), d.now("i")
        first_y, first_i = spot
        asked = calc("-", first_i, d.now(self._external("e_0" if rule != "fixed" else "e").replace("Y_tilde", f"({temp[0]})"), at=at))  # above zero, foreign money flows in
        s = Steps(d, ("Y_tilde", "i"))
        s.start("Start: the equilibrium", words("The three curves cross where output is ", y0, " percent and the interest rate is ", i0, " points away from the start.", " The steps follow the order of the explanation, and not an order in time."))
        follows = "money" if rule == "fixed" else "goods"
        old_line = {"money": "(Y_tilde − m_0 + u) / ψ", "goods": "(a − b_e e_0 − (1 + b_y) Y_tilde) / b_i"}[follows]
        for k in letters:
            s.round([k])
            held = "the old quantity of money" if rule == "fixed" else "the old exchange rate"
            with s.drawn():
                d.line(d.sweep("Y_tilde", *across, "Y_tilde", 20, even=True), d.sweep("side", *across, old_line.replace("Y_tilde", "side"), 20, even=True, at=at), INK if follows == "money" else BLUE, "", width=2, dash="dot")
                d.dot(first_y, first_i, color=GAP, hover=words("at first<br>output: ", first_y, " percent<br>interest rate: ", first_i, " points"))
                s.arrow([y0, first_y], [i0, first_i], "jump")
            s.step("plain", f"The first effect, at {held}", words(why(d, k), f"At {held}, ", goes("output", y0, tenth(first_y), " percent"), ", and ", goes("the interest rate", i0, tenth(first_i), " points"), "."), again=AGAIN, hide=(follows, "point"))  # fmt: skip
            off = both(calc("-", size(asked), 1e-6), calc("most", differ(first_y, y1), differ(first_i, i1)))
            if rule == "fixed":
                text = if_positive(asked, words("The interest rate is above the one that foreign lenders ask, so foreign money flows in. To keep the exchange rate, the central bank buys it with new home money: ", goes("money", d.start("m"), tenth(d.now("m")), " percent"), ". The LM curve shifts to the right."),
                                   words("The interest rate is below the one that foreign lenders ask, so foreign money flows out. To keep the exchange rate, the central bank sells its reserves and takes back home money: ", goes("money", d.start("m"), tenth(d.now("m")), " percent"), ". The LM curve shifts to the left."))  # fmt: skip
                name = "Foreign money flows, and money follows"
            else:
                text = if_positive(asked, words("The interest rate is above the one that foreign lenders ask, so they buy the home money, and it gains value: ", goes("e", d.start("e"), tenth(d.now("e")), " percent"), ". Exports fall and imports rise, so the IS curve shifts to the left."),
                                   words("The interest rate is below the one that foreign lenders ask, so they sell the home money, and it loses value: ", goes("e", d.start("e"), tenth(d.now("e")), " percent"), ". Exports rise and imports fall, so the IS curve shifts to the right."))  # fmt: skip
                name = "Foreign money flows, and the exchange rate follows"
            with s.drawn():
                d.dot(first_y, first_i, color=GAP, hover="at first")
                s.arrow([first_y, y1], [first_i, i1], "along")
            s.step("plain", name, text, off, hide=("was",))
            s.step("end", "The new equilibrium", words("From the start to the end, ", goes("output", y0, tenth(y1), " percent"), ", and ", goes("the interest rate", i0, tenth(i1), " points"), "."))
        if len(letters) > 1:
            together(s, d, letters, goes("output", y0, tenth(y1), " percent"), ", and ", goes("the interest rate", i0, tenth(i1), " points"))
        s.finish()

    def _draw_external(self) -> Graph:
        """The BP curve alone: the interest rate that attracts enough foreign lending, for every output. Figure K.4."""
        given = "b_k" in self._numbers

        def part(m: MundellFleming) -> ExternalBalance:
            fixed = {"e": m._numbers.get("e", 0.0), "e_e": m._numbers.get("e_e", 0.0)}
            return ExternalBalance.make(self.place, Y_tilde=4.0, b_k=m._numbers.get("b_k", 0.5), b_y=m["b_y"], b_e=m["b_e"], i_w=m["i_w"], f=m["f"], **fixed)

        made = part(self)
        made._before = part(self._before) if self._before is not None else None
        return made._draw(given)

    def _draw_mobility(self) -> Graph:
        """The effect of a tax cut and of more money, for every mobility of capital: Figure K.7."""
        def part(m: MundellFleming) -> Mobility:
            return Mobility.make(self.place, a=m["a"] or self["a"] or 4.0, m=m._numbers.get("m", 0.0) or self._numbers.get("m", 0.0) or 4.0, b_k=m._numbers.get("b_k", 100.0), b_i=m["b_i"], b_y=m["b_y"], ψ=m["ψ"])

        made = part(self)
        made._before = part(self._before) if self._before is not None else None
        return made._draw("b_k" in self._numbers)

    def _draw_rules(self) -> Graph:
        """Four shocks under three rules of the central bank: Figure K.8."""
        def part(m: MundellFleming) -> Rules:
            usual = {"a": -4.0, "i_w": 2.0, "f": -2.0, "u": 4.0}
            return Rules.make(self.place, **{k: m[k] or self[k] or v for k, v in usual.items()}, n=m._numbers.get("n", 3.0), **{k: m[k] for k in ("b_i", "b_e", "b_y", "ψ")})

        made = part(self)
        made._before = part(self._before) if self._before is not None else None
        return made._draw()


class ExternalBalance(Book):
    """The BP curve: the interest rate that attracts enough foreign lending to pay for the trade deficit."""

    keywords = ("Y_tilde", "b_k", "b_y", "b_e", "i_w", "f", "e_e", "e")
    example = "i = i_w + f − e_e + (b_e e + b_y Y_tilde) / b_k"
    positive, meaning, shown = POSITIVE, MEANING, SHOWN
    reach = REACH | {"Y_tilde": (-6.0, 6.0)}
    rows = ["i = i_w + f − e_e + (b_e e + b_y Y_tilde) / b_k"]
    axes = (("Y_tilde", "i"),)
    main = "i"

    def _draw(self, given: bool) -> Graph:
        d = Drawing(self)
        side = level(6, calc("*", calc("most", size(d.now("Y_tilde")), size(d.start("Y_tilde"))), 1.1))
        tall = level(4, calc("*", calc("most", size(d.now("i")), size(d.start("i"))), 1.35))
        for k, name in ((0.2, "low mobility, 0.2"), (1e6, "perfect mobility")):
            line = f"i_w + f − e_e + (b_e e + b_y Y_tilde) / {k:g}".replace("1e+06", "1000000")
            d.line(d.sweep("Y_tilde", minus(side), side, "Y_tilde", 20, even=True), d.sweep("Y_tilde", minus(side), side, line, 20, even=True), GRAY, name, width=1.6, dash="dot")
            at = calc("*", side, -0.98) if k > 1 else calc("least", calc("*", side, 0.9), calc("*", calc("-", tall, 0), 0.6))
            d.note(at, d.now(line, at={"Y_tilde": at}), name, QUIET, xanchor="left" if k > 1 else "right", yanchor="bottom", yshift=2)
        reasons = {i: (*CAUSE[i], "") for i in ("b_k", "b_y", "b_e", "i_w", "f", "e_e", "e")} | {
            "Y_tilde": ("Output is higher, so imports are higher", "Output is lower, so imports are lower", "Foreign lenders have to pay for the additional imports, and they come only for a higher interest rate.", "The country needs fewer foreign loans, so a lower interest rate is enough."), "unit": " points",
        }  # fmt: skip
        lent = "" if given else words("This economy has perfect mobility, so the graph shows the one of b_k = ", d.now("b_k"), " beside it. ")
        first = words(lent, "With output ", d.now("Y_tilde"), " percent above normal, foreign lending pays for the imports when ", level_of_rate(d.now("i")), ".")
        return d.curve("Y_tilde", "i", ends=(minus(side), side), height=[minus(tall), tall], title=words("External balance in ", d.place()), first=first, reasons=reasons, still="Move b_k from 0.5 to 5. Which interest rate does the same output need now?")


class Mobility(Book):
    """The effect of two policies on output for every mobility of capital."""

    keywords = ("b_k", "a", "m", "b_i", "b_y", "ψ")
    arguments = {"ψ": "psi"}
    example = "Y_fixed = a / (1 + b_y + b_i b_y / b_k)"
    positive, shown = POSITIVE, SHOWN
    meaning = MEANING | {"Y_fixed": "output after the change in demand, with a fixed rate (percent)", "Y_flexible": "output after the change in demand, with a flexible rate (percent)", "Y_money": "output after the change in money, with a flexible rate (percent)"}
    reach = REACH | {"b_k": (0.02, 100.0)}
    rows = ["Y_fixed = a / (1 + b_y + b_i b_y / b_k)", "Y_flexible = a / (1 + (b_i + b_k) / ψ)", "Y_money = (b_i + b_k) m / ψ / (1 + (b_i + b_k) / ψ)"]
    axes = (("b_k", "Y_fixed"),)
    main = "Y_fixed"

    def _draw(self, given: bool) -> Graph:
        d = Drawing(self)
        letters = [i for i in self.keywords if i in d.now_numbers and (given or i != "b_k")]
        d.shift = letters
        x = d.sweep("x", -2, 2, "x", 60, even=True)
        olds, news = [], []
        for y, color, name in (("Y_fixed", BLUE, "demand, fixed rate"), ("Y_flexible", INK, "demand, flexible rate"), ("Y_money", SHIFT, "money, flexible rate")):
            source = next(r.partition("= ")[2] for r in self.rows if r.startswith(y + " ")).replace("b_k", "(10^x)")
            hover = f"{name}<br>output: %{{y:.3~g}} percent"
            old, new = d.sweep("x", -2, 2, source, 60, even=True, start=True), d.sweep("x", -2, 2, source, 60, even=True)
            d.old(x, old, new, color, hover)
            d.line(x, new, color, hover)
            end = d.now(source, at={"x": 2 if y != "Y_flexible" else -1.95})
            d.note(2 if y != "Y_flexible" else -1.95, end, name, color, xanchor="right" if y != "Y_flexible" else "left", yanchor="top" if y != "Y_flexible" else "bottom", yshift=-6 if y != "Y_flexible" else 6)
            olds.append(old)
            news.append(new)
        d.layout["xaxis"] = axis("Mobility of capital, b_k (ratio scale)", range=[-2, 2], tickvals=[-2, -1, 0, 1, 2], ticktext=["0.01", "0.1", "1", "10", "100"], zeroline=False)
        d.layout["yaxis"] = axis("Output (percent)", range=d.range(olds, news, 1.15))
        d.layout["margin"] |= {"r": 24}
        first = words("With perfect mobility, a change in demand of ", d.now("a"), " percent moves output by ", tenth(d.now("a / (1 + b_y)")), " percent with a fixed rate, and by nothing with a flexible one. More money of ", d.now("m"), " percent moves output by ", tenth(d.now("m")), " percent with a flexible rate. With almost no mobility, it is the other way round: a change in demand moves output with a flexible rate, and a fixed rate stops it.")
        s = Steps(d, ())
        s.start("Start", "Each curve shows one policy in one regime, from an almost closed country on the left to a very open one on the right.")
        for i in letters:
            s.round([i])
            s.step("plain", "The three curves", words(why(d, i), "Compare each curve with its dashed line."), again=AGAIN)
        s.finish()
        return d.finish(words("Policy and the mobility of capital in ", d.place()), d.story([], letters, "Where do the two curves of the change in demand cross? What does this mean for a country that opens to foreign lenders?", [], first), d.sliders(letters), [])


class Rules(Book):
    """The same four shocks under a fixed rate, a flexible rate with fixed money, and a flexible rate with a central bank that moves its interest rate."""

    keywords = ("a", "i_w", "f", "u", "n", "b_i", "b_e", "b_y", "ψ")
    arguments = {"ψ": "psi"}
    example = "fixed_a = a / (1 + b_y)"
    positive, shown = POSITIVE, SHOWN
    meaning = MEANING | {"D": "sum of the reactions"} | {f"{r}_{k}": f"output after the shock to {k}, {n} (percent)" for r, n in (("fixed", "fixed rate"), ("money", "flexible rate with fixed money")) for k in ("a", "i_w", "f", "u")} | {
        "e_a": "exchange rate after the shock to demand, when the central bank moves its interest rate (percent)", "bank": "output when the central bank moves its interest rate (percent)",
    }  # fmt: skip
    reach = REACH
    rows = [
        "D = b_i + b_e n + ψ (1 + b_y)", "fixed_a = a / (1 + b_y)", "fixed_i_w = −b_i i_w / (1 + b_y)", "fixed_f = −b_i f / (1 + b_y)", "fixed_u = 0 u",
        "money_a = ψ a / D", "money_i_w = ψ b_e n i_w / D", "money_f = ψ b_e n f / D", "money_u = ψ (1 + b_y) u / D − u", "bank = 0 a", "e_a = n a / (b_i + b_e n)",
    ]  # fmt: skip
    axes = (("a", "fixed_a"),)
    main = "fixed_a"

    def _draw(self) -> Graph:
        d = Drawing(self)
        letters = [i for i in self.keywords if i in d.now_numbers]
        d.shift = letters
        groups = (("a", "Demand"), ("i_w", "Interest rate<br>abroad"), ("f", "Risk premium<br>of lenders"), ("u", "Demand for<br>money"))
        rules = (("fixed", BLUE, "fixed rate"), ("money", GRAY, "flexible rate, fixed money"), ("bank", SHIFT, "flexible rate, the bank moves its interest rate"))
        olds, news = [], []
        for n, (key, color, name) in enumerate(rules):
            xs = [k + 0.27 * (n - 1) for k in range(4)]
            now, was = ([f(f"{key}_{k}" if key != "bank" else "bank") for k, _ in groups] for f in (d.now, d.start))
            d.frame(xs, was, now, width=0.26)
            d.data.append({"type": "bar", "x": xs, "y": now, "width": 0.22, "marker": {"color": color, "opacity": 0.9}, "hovertemplate": f"{name}<br>output: %{{y:.3~g}} percent<extra></extra>"})
            for x, y in zip(xs, now, strict=True):
                d.note(x, y, words(tenth(y)), INK, yanchor=if_positive(calc("+", y, 1e-9), "bottom", "top"), yshift=if_positive(calc("+", y, 1e-9), 3, -3), font={"size": 12, "color": INK})
            olds.append(was)
            news.append(now)
        d.layout["barmode"] = "overlay"
        most = calc("*", calc("max", [size(y) for ys in (*news, *olds) for y in ys]), 1.25)
        top = level(4, most)
        d.layout["xaxis"] = axis("", range=[-0.55, 3.55], tickvals=[0, 1, 2, 3], ticktext=[words(t, "<br>", if_positive(calc("+", d.now(k), 1e-9), "+", ""), d.now(k)) for k, t in groups], showgrid=False, zeroline=False, tickangle=0)
        d.layout["yaxis"] = axis("Output, compared with normal (percent)", range=[minus(top), top], **ZERO)
        d.layout["margin"] |= {"r": 20, "b": 84}
        s = Steps(d, ())
        s.start("Start", "Each group of bars is one shock alone. The three bars are the same shock under three rules of the central bank.")
        for i in letters:
            s.round([i])
            s.step("plain", "The bars", words(why(d, i), "The gray frames show the bars before this change."), again=AGAIN)
        s.finish()
        first = words(
            "A fixed rate hands every shock to demand and from abroad to output: demand of ", d.now("a"), " percent moves output by ", tenth(d.now("fixed_a")), " percent. With a flexible rate and fixed money it is ", tenth(d.now("money_a")), " percent. A central bank that also moves its interest rate brings output back to normal, and the exchange rate moves by ",
            tenth(d.now("e_a")), " percent. A change in the demand for money is harmless with a fixed rate, because the central bank supplies what people want.",
        )  # fmt: skip
        made = d.finish(words("Four shocks and three rules in ", d.place()), d.story([], letters, "Which rule would you choose for a country with large shocks to its exports? And for one with a nervous demand for money?", [], first), d.sliders(letters), [])
        made._picture.legend = [{"mark": "bar", "text": name, "color": color, "show": True} for _, color, name in rules] + made._picture.legend
        return made


REGIMES = {"fixed": "fixed", "fixed rate": "fixed", "peg": "fixed", "flexible": "flexible", "flexible rate": "flexible", "float": "flexible", "floating": "flexible"}


def mundell_fleming(
    regime: str = "fixed", a: float = 0, m: float | None = None, u: float = 0, i_w: float = 0, f: float = 0, e: float | None = None, b_k: float | None = None, n: float | None = None,
    e_e: float | None = None, i: float | None = None, b_i: float = 1, b_e: float = 1 / 3, b_y: float = 0.25, psi: float = 2, name: str = "Islandia",
) -> MundellFleming:  # fmt: skip
    """The Mundell-Fleming model, Appendix K: output, the interest rate, and the exchange rate of a country that borrows and lends abroad.

    pm.mundell_fleming("fixed").change(a=4).plot(steps=True)      a tax cut with a fixed exchange rate: it works
    pm.mundell_fleming("flexible").change(a=4).plot(steps=True)   the same tax cut with a flexible one: the currency undoes it
    pm.mundell_fleming("flexible").change(m=4).plot()             more money with a flexible exchange rate
    pm.mundell_fleming("fixed").change(e=-10).plot()              a devaluation of 10 percent
    pm.mundell_fleming("fixed", b_k=0.5).plot("external balance")  the interest rate that foreign lenders ask
    pm.mundell_fleming().plot("mobility")                         both policies, for every mobility of capital
    pm.mundell_fleming().plot("rules")                            four shocks under three rules of the central bank

    All values are changes from the start: 4 is 4 percent, or 4 points for an interest rate or a premium.

    regime: "fixed" or "flexible". It says what follows by itself: money with a fixed exchange rate, and the exchange rate with a flexible one.
    a: change in demand, such as a tax cut or a boom of exports
    m: change in the quantity of money. The central bank can choose it only with a flexible exchange rate.
    u: change in the demand for money
    i_w: change of the interest rate abroad
    f: change of the risk premium that foreign lenders ask from this country
    e: change of the exchange rate E that the central bank decides with a fixed rate. A devaluation is negative, such as −10.
    b_k: mobility of capital, the foreign lending for each point of return. Without it, mobility is perfect, and the BP curve is flat.
    n: years until people expect the exchange rate to return to its normal value, such as 3. It belongs to a flexible rate. Without it, people expect no change.
    e_e: the change of the exchange rate that people expect, in percent a year. A feared devaluation is negative.
    i: the interest rate that the central bank sets, with a flexible exchange rate. Then money follows too, and n is 3 when you write none.
    b_i, b_e, b_y: fall of investment for each point of the interest rate, fall of net exports for each percent of e, and rise of imports for each percent of output
    psi: fall of the demand for money for each point of the interest rate
    name: the name of the economy

    The graphs are "diagram", "external balance", "mobility", and "rules". No data measure the shocks and the reactions of a real country, so this model
    has no country=. For real crises, use pm.facts.currency_crises, and for the trade and the interest rates of one country, pm.open_economy.
    """
    word = REGIMES.get(str(regime).strip().lower())
    if word is None:
        raise ValueError(f'regime is "fixed" or "flexible", and not {regime!r}.')
    more = {"i_w": i_w, "f": f, "b_i": b_i, "b_e": b_e, "b_y": b_y, "ψ": psi, "b_k": b_k}
    if word == "fixed":
        for k, v, told in (("m", m, "the quantity of money"), ("i", i, "its interest rate"), ("n", n, "a rate that returns: the rate does not move")):
            if v is not None:
                raise ValueError(f"With a fixed exchange rate, the central bank cannot choose {told}. Leave out {k}, or write \"flexible\"." if k != "n" else "With a fixed exchange rate, the rate does not move, so it needs no years to return. Leave out n, or write \"flexible\".")
        return MundellFleming.make(name, a=a, u=u, e=e or 0.0, e_e=e_e or 0.0, **more)
    if e is not None:
        raise ValueError("With a flexible exchange rate, the market decides the exchange rate, so the model finds e. Leave out e, or write \"fixed\".")
    if n is not None and e_e is not None:
        raise ValueError("n says that people expect the exchange rate to return, and e_e is a number that they expect. Choose one of them.")
    if i is not None:
        if m is not None:
            raise ValueError("The central bank chooses the quantity of money or its interest rate, and not both. Leave out m or i.")
        if e_e is not None:
            raise ValueError("With an interest rate of its own, the model needs people who expect the exchange rate to return, so use n and not e_e.")
        return MundellFleming.make(name, a=a, i=i, u=u, n=3.0 if n is None else n, **more)
    return MundellFleming.make(name, a=a, m=m or 0.0, u=u, **({"e_e": e_e or 0.0} if n is None else {"n": n}), **more)


# Overshooting --------------------------------------------------------------------------------------


class Overshooting(Book):
    """More money lowers the exchange rate on the first day by more than in the end, because prices need years to follow."""

    keywords = ("m", "n", "ψ")
    arguments = {"ψ": "psi"}
    example = "e_today = −m (1 + n / ψ)"
    positive = ("ψ",)
    limits = {"n": (0, 20, "It is a number of years from 0 to 20.")}
    meaning = {
        "m": "change in the quantity of money (percent)", "n": "years until prices have adjusted", "ψ": "sensitivity of the demand for money to the interest rate",
        "e_today": "change of the exchange rate on the first day (percent)", "e_end": "change of the exchange rate in the end (percent)", "too_much": "part of the first change that is taken back (percent)", "i": "change of the interest rate while prices are fixed (points)",
    }  # fmt: skip
    axis_names = {"e_today": "Exchange rate on the first day (percent)"}
    shown = {"e_today": (r"e_{\text{today}}", "e<sub>today</sub>"), "e_end": (r"e_{\text{end}}", "e<sub>end</sub>"), "ψ": bar("ψ"), "too_much": (r"\text{too much}", "too much")}
    rows = ["e_today = −m (1 + n / ψ)", "e_end = −m", "too_much = −m n / ψ", "i = −m / ψ"]
    axes = (("m", "e_today"), ("n", "e_today"), ("ψ", "e_today"))
    reach = {"m": (-8.0, 8.0), "n": (0.0, 6.0), "ψ": (0.5, 6.0)}
    graphs = {"path": "_draw_path", "speed of prices": "_draw_speed"}
    main = "e_today"

    WHY = {
        "m": ("The central bank supplies more money for good", "The central bank supplies less money for good", "In the end, prices and the exchange rate change by the same percentage as money. Until then, the interest rate is different, so the exchange rate has to move further on the first day."),
        "n": ("Prices need more years to adjust", "Prices adjust sooner", "The interest rate stays different for this time, so the exchange rate has a longer way back."),
        "ψ": ("The demand for money reacts more strongly to the interest rate", "The demand for money reacts less strongly to the interest rate", "A stronger reaction needs a smaller change of the interest rate, so the way back is shorter in each year."),
    }  # fmt: skip

    def _told(self, d: Drawing) -> object:
        today, end = d.now("e_today"), d.now("e_end")
        falls = if_positive(minus(today), "loses ", "gains ")
        begin = words("On the first day, the home money ", falls, tenth(size(today)), " percent of its value. In the end, it has ", if_positive(minus(today), "lost ", "gained "), tenth(size(end)), " percent.")
        back = if_positive(calc("-", size(d.now("too_much")), DUST), words(" So the first move is too large by ", tenth(size(d.now("too_much"))), " percent, and the rate comes back over ", d.now("n"), if_positive(calc("-", 1e-9, size(calc("-", d.now("n"), 1))), " year.", " years.")), " Prices move at once, so nothing is taken back.")
        return if_positive(calc("-", size(today), DUST), words(begin, back), "Money does not change, so the exchange rate and prices stay where they are.")

    def _draw_path(self) -> Graph:
        """The exchange rate and prices, before the news and after it: Figure K.9."""
        d = Drawing(self)
        letters = [i for i in self.keywords if i in d.now_numbers]
        d.shift, d.timed = letters, False
        end = level(6, calc("+", calc("most", d.now("n"), d.start("n")), 1))
        ways = []
        for color, name, of in ((BLUE, "exchange rate, E", lambda f: ([-1, 0, 0, f("n"), end], [0, 0, f("e_today"), f("e_end"), f("e_end")])), (INK, "prices at home", lambda f: ([-1, 0, f("n"), f("n"), end], [0, 0, 0, f("m"), f("m")]))):
            (x0, y0), (x1, y1) = of(d.start), of(d.now)
            hover = f"{name}<br>year %{{x:.3~g}}<br>change: %{{y:.3~g}} percent"
            d.old(x0, y0, (x1, y1), color, hover)
            d.line(x1, y1, color, hover)
            d.note(end, y1[-1], name, color, xanchor="right", yanchor=if_positive(calc("+", y1[-1], 1e-9), "bottom", "top"), yshift=if_positive(calc("+", y1[-1], 1e-9), 4, -4))
            ways += [*y0, *y1]
        d.dot(0, d.now("e_today"), color=BLUE, hover=words("the first day<br>change: ", d.now("e_today"), " percent"))
        d.layout["xaxis"] = axis("Years after the news", range=[-1, end])
        high, low = calc("max", ways), calc("min", ways)
        top, bottom = level(8, calc("*", high, 1.2)), level(12, calc("*", minus(low), 1.15))
        d.layout["yaxis"] = axis("Change since the news (percent)", range=[minus(bottom), top], **ZERO)
        d.layout["margin"] |= {"r": 24}
        s = Steps(d, ())
        s.start("Start", words("On the first day, e is ", d.start("e_today"), " percent, and in the end it is ", d.start("e_end"), " percent."))
        for i in letters:
            s.round([i])
            up, down, lesson = self.WHY[i]
            s.step("plain", "The end", words(moves(d, i, words(up, ": ", change(d, i), ". "), words(down, ": ", change(d, i), ". ")), goes("In the end, e", d.start("e_end"), d.now("e_end"), " percent"), "."), again=AGAIN)
            s.step("end", "The first day", words(goes("On the first day, e", tenth(d.start("e_today")), tenth(d.now("e_today")), " percent"), ". ", lesson))
        s.finish()
        return d.finish(words("The exchange rate of ", d.place(), " after a change of money"), d.story([], letters, "Prices adjust in one year: move n to 1. How much smaller is the fall on the first day?", [], self._told(d)), d.sliders(letters), [*d.equation("e_today"), *d.equation("e_end")])

    def _draw_speed(self) -> Graph:
        """The move on the first day, for every number of years that prices need."""
        d = Drawing(self)
        right = level(6, calc("*", d.now("n"), 1.05))
        ends_ = [f("e_today", at={"n": right}) for f in (d.now, d.start)]
        top, bottom = level(4, calc("*", calc("max", ends_), 1.15)), level(20, calc("*", minus(calc("min", ends_)), 1.15))
        return d.curve("n", "e_today", ends=(0, right), height=[minus(bottom), top], title=words("Slow prices and the first day in ", d.place()), first=self._told(d), reasons=self.WHY | {"unit": " percent"}, still="What is the first move when prices adjust at once, with n = 0?")


def overshooting(m: float = 4, n: float = 3, psi: float = 2, name: str = "Islandia") -> Overshooting:
    """Overshooting, Appendix K: after a rise of money, the exchange rate falls too far on the first day, and then returns.

    pm.overshooting().plot()                       the exchange rate and prices, before the news and after it
    pm.overshooting().change(n=1).plot()           prices that adjust sooner
    pm.overshooting().change(psi=4).plot()         people who react more to the interest rate
    pm.overshooting().plot("speed of prices")      the first day, for every number of years that prices need

    The first change is e = −m (1 + n / ψ), and the last one is −m. While prices are fixed, the interest rate is m / ψ points lower,
    and people hold the home money only when it gains this much in each year.

    m: change in the quantity of money that lasts, in percent. A negative number is less money.
    n: years until prices have adjusted
    psi: fall of the demand for money for each point of the interest rate, in percent
    name: the name of the economy

    The graphs are "path" and "speed of prices". No data separate this reaction from other news of the same day, so the model has no country=.
    For the exchange rates of real countries, use pm.facts.currency_value.
    """
    return Overshooting.make(name, m=m, n=n, ψ=psi)


__all__ = ["is_lm", "mundell_fleming", "overshooting"]
