"""A fixed cost and increasing returns, Chapter 6: an idea costs much to find, and almost nothing to use once more."""

from __future__ import annotations

from pymacro102._draw import Drawing
from pymacro102._live import Graph, calc, if_positive, level, words
from pymacro102._look import BLUE, GAP, INK, axis
from pymacro102._say import first_of, hundredth
from pymacro102._steps import both, change, goes, moves, neither, one_by_one
from pymacro102.models._make import Book, bar
from pymacro102.models.diagram import Line, name_lines

USUAL = 7.2  # the spending of Figure 6.1
TINY = 1e-9
CAUSES = {
    "F": ("The idea costs more", "The idea costs less"),
    "b": ("Each unit of input above the fixed cost makes more output", "Each unit of input above the fixed cost makes less output"),
    "X": ("The firm spends more", "The firm spends less"),
    "p": ("The firm sells each unit at a higher price", "The firm sells each unit at a lower price"),
}  # fmt: skip


class FixedCost(Book):
    """Nothing comes out until the fixed cost is paid. After that, output is proportional to the rest of the input."""

    keywords = ("F", "b", "X", "p")
    example = "Y = b × max(0, X − F)"
    positive = ("b", "X", "p")
    limits = {"F": (0, None, "A cost cannot be below zero. With F=0, there is no fixed cost.")}
    meaning = {
        "F": "fixed cost, the input before the first unit of output",
        "b": "output for each unit of input above the fixed cost",
        "X": "input, all the spending of the firm",
        "p": "price of one unit of output",
        "Y": "output",
        "AP": "average product, output for each unit of input",
        "Y_half": "output with half of the input",
        "AP_half": "average product with half of the input",
        "c": "marginal cost, the input for one more unit of output",
        "profit": "profit, the revenue minus all the input",
        "Y_even": "break-even output, at which the revenue pays for all costs",
    }
    shown = {"F": bar("F"), "Y_half": (r"Y_{\text{half}}", "Y<sub>half</sub>"), "AP": (r"\text{AP}", "AP"), "AP_half": (r"\text{AP}_{\text{half}}", "AP<sub>half</sub>"), "profit": (r"\text{profit}", "profit"), "Y_even": (r"Y_{\text{even}}", "Y<sub>even</sub>")}  # fmt: skip
    rows = [
        "Y = b × max(0, X − F)", "AP = Y / X", "Y_half = b × max(0, X / 2 − F)", "AP_half = Y_half / (X / 2)",
        "c = 1 / b", "profit = p Y − X", "Y_even = F / max(0, p − c)",
    ]  # fmt: skip
    axes = (("X", "Y"), ("X", "AP"), ("F", "Y"), ("F", "AP"), ("b", "Y"), ("p", "Y_even"), ("F", "Y_even"), ("p", "profit"), ("X", "profit"), ("b", "Y_even"))
    axis_names = {"AP": "Average product, Y/X", "Y_even": "Break-even output", "X": "Input, X", "profit": "Profit"}
    reach = {"b": 3.0, "X": 2.0, "p": 5.0}
    graphs = {"returns": "_draw_returns", "break even": "_draw_even"}
    main = "Y"

    def _read(self, text: str) -> None:
        super()._read(text)
        if self._numbers.keys() >= {"F", "X"}:  # the slider of the fixed cost also goes to zero
            self.reach = type(self).reach | {"F": (0.0, 2 * self._numbers["F"] or self._numbers["X"])}

    def _shown(self, models: list) -> tuple[list, str]:
        never = any(m._values.get("Y_even", 0) != m._values.get("Y_even", 0) for m in models)
        return models, "At a price that is not above the marginal cost, the firm never pays for the fixed cost, so Y_even is empty." if never else ""

    # Output against the input ------------------------------------------------------------------------

    def _returns_said(self, d: Drawing) -> object:
        """What twice the input does to output."""
        x, y, half, y_half = d.now("X"), d.now("Y"), d.now("X / 2"), d.now("Y_half")
        return first_of(
            (calc("-", TINY, y), words("The whole input of ", x, " goes into the fixed cost of ", d.now("F"), ", so there is no output.")),
            (calc("-", TINY, y_half), words("An input of ", half, " is not larger than the fixed cost of ", d.now("F"), ", so there is no output. Twice the input, ", x, ", gives an output of ", y, ".")),
            (calc("-", TINY, d.now("F")), words("An input of ", half, " gives an output of ", y_half, ". Twice the input, ", x, ", gives exactly twice as much, ", y, ". Without a fixed cost, there are constant returns to scale.")),
            otherwise=words("An input of ", half, " gives an output of ", y_half, ". Twice the input, ", x, ", gives an output of ", y, ", which is ", hundredth(calc("/", y, y_half)), " times as much. Output for each unit of input rises from ", d.now("AP_half"), " to ", d.now("AP"), ", so there are increasing returns to scale."),
        )  # fmt: skip

    def _draw_returns(self) -> Graph:
        """Output for each input, and the average product at two inputs as the slope of a line from zero: Figure 6.1."""
        d = Drawing(self)
        x, y, half, y_half = d.now("X"), d.now("Y"), d.now("X / 2"), d.now("Y_half")
        for name, across, up, slope in (("half of the input", half, y_half, d.now("AP_half")), ("the whole input", x, y, d.now("AP"))):
            d.line([0, across], [0, up], GAP, words(f"{name}<br>average product: ", slope), width=1.8, dash="dot")
        d.dot(half, y_half, words("Y = ", y_half), if_positive(calc("-", y_half, TINY), "bottom right", "top right"), GAP, words("<b>half of the input</b><br>X = ", half, "<br>Y = ", y_half))
        made = d.curve(
            "X", "Y", ends=(0, level(1.4 * d.number("X"), calc("*", x, 1.06))), title="Output with a fixed cost", first=self._returns_said(d),
            still=if_positive(calc("-", d.now("F"), TINY), "Move F to zero. How many times as large is output then, with twice the input?", "Raise F. Does twice the input still give twice the output?"),
            reasons={i: (*CAUSES[i], why) for i, why in (
                ("F", "The fixed cost comes first, and only the rest of the input makes output."),
                ("b", "Below the fixed cost nothing changes, because there is no output."),
                ("X", "The fixed cost is paid only once, so all of the additional input makes output."),
            )},
        )  # fmt: skip
        made._picture.legend = [*made._picture.legend, {"mark": "dots", "text": "slope: average product, at X/2 and at X", "color": GAP, "show": True}]
        made._picture.equations = [*d.equation("Y"), *d.equation("AP_half"), *d.equation("AP")]
        return made

    # Revenue and costs -------------------------------------------------------------------------------

    def _even_said(self, d: Drawing) -> object:
        """How many units pay for all costs, and why some prices never do."""
        price, cost, fixed = d.now("p"), d.now("c"), d.now("F")
        margin, free = calc("-", calc("-", price, cost), calc("*", cost, TINY)), calc("-", TINY, fixed)
        below = calc("-", calc("-", cost, price), calc("*", cost, TINY))
        begin = words("At a price of ", price, ", each unit of output brings in ")
        return if_positive(
            margin,
            words(begin, calc("-", price, cost), " more than its marginal cost of ", cost, ". ", if_positive(free, "Without a fixed cost, the firm earns a profit from the first unit on.", words("So the firm needs an output of ", d.now("Y_even"), " to pay for the fixed cost of ", fixed, ". With a smaller output, it makes a loss."))),
            words(begin, if_positive(below, words("less than its marginal cost of ", cost, ". "), "exactly its marginal cost. "), if_positive(free, if_positive(below, "So the firm loses money on every unit.", "There is no fixed cost, so the revenue is equal to the cost at every output."), words("Nothing is left to pay for the fixed cost of ", fixed, ", so the firm makes a loss at every output."))),
        )  # fmt: skip

    def _draw_even(self) -> Graph:
        """Revenue and all costs for each output, and the output at which they are equal: Figure 6.7."""
        d = Drawing(self)
        letters = [i for i in ("F", "b", "p") if i in d.now_numbers]
        above, was = (calc("-", calc("-", f("p"), f("c")), calc("*", f("c"), TINY)) for f in (d.now, d.start))  # positive: there is a break-even point
        n = self._before or self
        base = next(v for v in (2.2 * n["Y_even"] if n["p"] > n["c"] * (1 + TINY) else 0, 2.2 * n["F"] * n["b"], 1.1 * n["b"]) if v > 0)
        right = level(base, if_positive(above, calc("*", d.now("Y_even"), 1.15), 0))
        ends = (0, right)
        # the costs decide the height: at a high price, the revenue line leaves the picture, and the point where the lines cross stays in it
        top = calc("*", calc("most", *(f("F + c side", at={"side": right}) for f in (d.now, d.start))), 1.35)
        for line, hover in (
            (Line("revenue", "p Y", BLUE, falls=False, way="up"), "output: %{x:.3~g}<br>revenue: %{y:.3~g}"),
            (Line("all costs", "F + c Y", INK, falls=False, way="up", side=-1), "output: %{x:.3~g}<br>all costs: %{y:.3~g}"),
        ):  # fmt: skip
            pair = d.pair("", line.of, line.of, "Y", ends, top, line.color, line.name, hover, rides=False)
            name_lines(d, line, pair, ends, (0, top))
            for note in d.layout["annotations"][-2:]:  # a steep line stands close to the left axis, so its name goes to the other side
                steep = calc("-", calc("*", right, 0.2), note["x"])
                note |= {"xanchor": if_positive(steep, "left", note["xanchor"]), "xshift": if_positive(steep, 6, note["xshift"])}
            if line.name == "all costs":  # a cost line that did not move has its name near the left axis, far from the point where the lines cross
                name = d.layout["annotations"][-2]
                near = if_positive(both(neither(pair.moved), calc("-", d.now("F"), TINY)), calc("*", right, 0.08), name["x"]["place"])
                name |= {i: name[i] | {"place": near} for i in ("x", "y")}
        seen = {"visible": if_positive(above, True, False)}
        here, there = [if_positive(t, f("Y_even"), 0) for t, f in ((above, d.now), (was, d.start))], [if_positive(t, f("p Y_even"), 0) for t, f in ((above, d.now), (was, d.start))]
        d.line([here[0], here[0]], [0, there[0]], INK, width=1.1, dash="dot", **seen)
        d.old_dot(here[1], there[1], (here[0], there[0]), hover=words("output: ", here[1], "<br>revenue and costs: ", there[1]), visible=if_positive(was, True, False))
        d.dot(here[0], there[0], words("break-even output: ", here[0]), if_positive(calc("-", here[0], calc("*", right, 0.5)), "top left", "bottom right"), hover=words("<b>break-even point</b><br>output: ", here[0], "<br>revenue and costs: ", there[0]), **seen)
        d.layout["xaxis"] = axis("Output, Y", range=[0, right])
        d.layout["yaxis"] = axis("Revenue and costs", range=[0, top])
        d.layout["margin"] |= {"r": 24}

        def moved(name: str) -> object:
            """The break-even output before and now. At some prices, there is none."""
            return if_positive(above, if_positive(was, goes(name, here[1], here[0]), words("now the firm breaks even, at an output of ", here[0])), if_positive(was, "the firm does not break even any more", "the firm breaks even at no output"))

        def told(i: str, *more: object) -> object:
            up, down = CAUSES[i]
            result = if_positive(above, if_positive(was, goes("The break-even output", here[1], here[0]), words("Now the firm breaks even, at an output of ", here[0])), if_positive(was, "The firm does not break even any more", "The firm breaks even at no output"))
            return words(moves(d, i, words(up, ": ", change(d, i), ". "), words(down, ": ", change(d, i), ". ")), *more, " ", result, ".")

        steeper = lambda i, yes, no: if_positive(calc("-", d.now(i), d.start(i)), yes, no)  # noqa: E731
        one_by_one(d, self._even_said(d), [
            (["F"], [("shift", "Shift of the cost line", told("F", "The fixed cost is the same for every output, so the whole cost line shifts ", steeper("F", "up", "down"), ", and its slope stays."))]),
            (["b"], [("turn", "Turn of the cost line", told("b", "The slope of the cost line is the marginal cost 1/b, so the line becomes ", steeper("b", "flatter", "steeper"), ". It still starts at the fixed cost."))]),
            (["p"], [("turn", "Turn of the revenue line", told("p", "The slope of the revenue line is the price, so the line becomes ", steeper("p", "steeper", "flatter"), ". The costs stay."))]),
        ], words("Together: ", moved("the break-even output"), "."))  # fmt: skip
        still = first_of(
            (neither(above), "Move p up. From which price on can the firm pay for all its costs?"),
            (both(above, calc("-", d.now("F"), TINY)), "Move p down. What happens to the break-even output when the price comes close to the marginal cost?"),
            otherwise="Raise F. Why does the firm need a market that is large enough now?",
        )
        return d.finish("Revenue and costs with a fixed cost", d.story([], letters, still, [], self._even_said(d), [moved("the break-even output")]), d.sliders(letters), [*d.equation("c"), *d.equation("Y_even", never="∞")])  # fmt: skip


def fixed_cost(F: float = 2.5, b: float = 100, X: float | None = None, p: float = 0.02, name: str = "the firm") -> FixedCost:
    """A fixed cost and increasing returns, Chapter 6: output is Y = b (X − F) when the input X is larger than the fixed cost F, and zero otherwise.

    pm.fixed_cost().plot()                               twice the input gives more than twice the output
    pm.fixed_cost().change(F=0).plot()                   without a fixed cost, it gives exactly twice the output
    pm.fixed_cost().plot("break even")                   how many units pay for all costs?
    pm.fixed_cost().change(p=0.01).plot("break even")    at a price equal to the marginal cost, none do
    pm.fixed_cost(F=100, b=1, p=20).plot("break even")   a program that costs 100 million to write, and 1 dollar for each copy
    pm.fixed_cost(F=100, b=1, p=20)["Y_even"]            the break-even output alone

    F: fixed cost, the input that the firm pays once, before the first unit of output. A new medicine costs 2.5 billion dollars of research.
    b: output for each unit of input above the fixed cost. One billion dollars then makes 100 million doses, so a dose costs 10 dollars.
    X: input, all the spending of the firm. Without it: 7.2, or twice the fixed cost when this is larger.
    p: price of one unit of output, in the units of X and Y. With billions of dollars and millions of doses, p=0.02 is 20 dollars for one dose.
    name: the name of the firm

    AP is the average product Y / X, and it rises with X as long as there is a fixed cost. The letters Y_half and AP_half are the same two
    numbers with half of the input. The marginal cost is c = 1 / b, and Y_even = F / (p − c) is the output at which the revenue pays for all costs.

    The graphs are "returns" and "break even".
    """
    FixedCost.make(name, F=F, b=b, X=1, p=p)  # F is checked first, because the usual X depends on it
    return FixedCost.make(name, F=F, b=b, X=max(USUAL, 2 * F) if X is None else X, p=p)


__all__ = ["FixedCost", "fixed_cost"]
