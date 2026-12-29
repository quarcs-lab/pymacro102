"""The production model of Chapter 4: how capital, labor, and productivity become GDP, wages, and returns to capital."""

from __future__ import annotations

from pymacro102._draw import Drawing
from pymacro102._facts import OWN, Real, Usual, refuse
from pymacro102._live import Graph, calc, if_positive, labels, level, was, words
from pymacro102._look import ALONG, BLUE, INK, axis
from pymacro102._model import Result
from pymacro102._say import goes, tenth
from pymacro102._steps import RULES, both, differ, neither, one_by_one
from pymacro102._words import show, the
from pymacro102.models._make import Book, bar
from pymacro102.models.diagram import Line, cross, window
from pymacro102.models.productiondata import (
    FIRST,
    LAST,
    capital_and_income_graph,
    predicted_income_graph,
    productivity_graph,
    relative_income,
)
from pymacro102.models.truedata import not_used, with_note

CAUSES = {
    "A": ("Total factor productivity rises, so the same capital and labor produce more", "Total factor productivity falls, so the same capital and labor produce less"),
    "K": ("The economy has more capital", "The economy has less capital"),
    "L": ("The economy has more workers", "The economy has fewer workers"),
    "α": ("The exponent of capital is larger, so capital earns a larger share of GDP", "The exponent of capital is smaller, so capital earns a smaller share of GDP"),
}  # fmt: skip
LESS, LOST = "Capital has diminishing returns: each additional unit adds less output than the one before.", "Capital has diminishing returns, so the last units added less than the first ones."


class Production(Book):
    """One production function with constant returns to scale, and two competitive markets."""

    function = "production"
    keywords = ("A", "K", "L", "α")
    arguments = {"α": "alpha"}
    example = "Y* = A K^α L^(1 − α)"
    positive = ("A", "K", "L")
    limits = {"α": (0.05, 0.95, "It is the share of capital in GDP, so it is between 0.05 and 0.95. The book uses 1/3.")}
    meaning = {
        "A": "total factor productivity",
        "K": "capital",
        "L": "labor",
        "α": "exponent of capital",
        "Y*": "GDP",
        "r*": "rental price of capital",
        "w*": "wage",
        "k": "capital per person",
        "y*": "GDP per person",
    }
    shown = {"A": bar("A"), "K": bar("K"), "L": bar("L"), "α": bar("α"), "k": (r"\bar{k}", "k̄")}
    rows = ["Y* = A K^α L^(1 − α)", "r* = α Y* / K", "w* = (1 − α) Y* / L", "k = K / L", "y* = A k^α"]
    axes = (("K", "Y*"), ("A", "Y*"), ("L", "Y*"), ("K", "y*"), ("K", "r*"), ("L", "w*"), ("K", "w*"), ("L", "r*"), ("A", "y*"), ("α", "y*"))
    reach = {"A": (0.2, 3.0), "K": 3.0, "L": 3.0, "α": (0.1, 0.7)}
    graphs = {"output": "_draw_output", "per person": "_draw_person", "capital market": "_draw_capital", "labor market": "_draw_labor", "shares": "_draw_shares",
              "data": "_draw_data", "predicted income": "_draw_predicted", "capital and income": "_draw_two_countries", "productivity": "_draw_productivity"}  # fmt: skip
    real_letters = ("K", "A")
    worlds = ("data", "predicted income", "capital and income", "productivity")
    main = "Y*"

    def _reasons(self, y: str, more: dict | None = None) -> dict:
        return {i: (*CAUSES[i], "") for i in CAUSES} | {"K": (*CAUSES["K"], LESS, LOST)} | (more or {})

    def _draw_output(self) -> Graph:
        """GDP against capital, with the same labor."""
        d = Drawing(self)
        return d.curve("K", "Y*", reasons=self._reasons("Y*"), title=words("The production function of ", d.place()),
                       still="Move K, and then A. Which one moves the economy along the curve, and which one shifts the curve?")  # fmt: skip

    def _draw_person(self) -> Graph:
        """GDP per person against capital per person, y* = A k^(1/3)."""
        d = Drawing(self)
        letters = ["A", "K", "L", "α"]
        d.shift = [i for i in ("A", "α", "equation")]
        k1, k0, y1, y0 = d.now("k"), d.start("k"), d.now("y*"), d.start("y*")
        high = level(2.5 * d.number("k"), calc("*", k1, 1.06))
        old, new = d.sweep("side", 0, high, "A side^α", start=True), d.sweep("side", 0, high, "A side^α")
        across = d.sweep("side", 0, high, "side")
        hover = "k = %{x:.3~g}<br>y* = %{y:.3~g}"
        of = d.old(across, old, new, BLUE, hover)
        d.line(across, new, BLUE, hover)
        d.arrow(d.sweep("side", k0, k1, "side", 30, even=True), d.sweep("side", k0, k1, "A side^α", 30, even=True, start=True), ALONG, 30)
        from pymacro102._look import SHIFT

        d.arrow([k1, k1], [d.now("A side^α", at={"side": k1}, start=["A", "α"]), y1], SHIFT, 1)
        d.old_dot(k0, y0, (k1, y1), hover=words("k = ", k0, "<br>y* = ", y0))
        d.dot(k1, y1, words("y* = ", y1), "top left", hover=words("k = ", k1, "<br>y* = ", y1))
        d.ends(high, d.now("A side^α", at={"side": high}), d.start("A side^α", at={"side": high}), of)
        d.layout["xaxis"] = axis("Capital per person, k", range=[0, high])
        d.layout["yaxis"] = axis("GDP per person, y*", range=d.range([old], [new, y1]))
        same = neither(differ(k1, k0, 1e-9))
        alone = both(same, *(neither(differ(d.now(i), d.start(i), 1e-9)) for i in ("A", "α")))
        larger = calc("-", d.now("α"), d.start("α"))
        one_by_one(d, words("Capital per person is ", k1, ", and GDP per person is ", y1, "."), [
            (["K"], [("along", "Movement along the curve", words(_why(d, "K"), "Each person has ", if_positive(calc("-", k1, k0), "more", "less"), " capital. Capital per person is on the axis, so the curve stays, and the economy moves along it. ", _from_to("GDP per person", y0, y1), "."))]),
            (["L"], [("along", "Movement along the curve", words(_why(d, "L"), "The same capital is shared among ", if_positive(calc("-", d.now("L"), d.start("L")), "more", "fewer"), " people, so capital per person ", if_positive(calc("-", k1, k0), "rises", "falls"), ". It is on the axis, so the economy moves along the curve. ", _from_to("GDP per person", y0, y1), "."), calc("*", same, -1))]),
            (["A"], [("shift", "Shift of the curve", words(_why(d, "A"), "A is not on the axes, so the whole curve shifts ", if_positive(calc("-", d.now("A"), d.start("A")), "up", "down"), ". ", _from_to("GDP per person", y0, y1), "."))]),
            (["α"], [("turn", "Another form of the curve", words(_why(d, "α"), "alpha is an exponent and not on the axes, so the curve gets another form. It stays where it is at k = 1. It is ", if_positive(larger, "higher", "lower"), " than before above k = 1, and ", if_positive(larger, "lower", "higher"), " below k = 1. ", _from_to("GDP per person", y0, y1), "."))]),
        ], words("Together, ", _from_to("GDP per person", y0, y1), "."))  # fmt: skip
        notes = [{"moved": ["K", "L"], "text": if_positive(alone, "Capital per person is the same, so GDP per person is the same: the production function has constant returns to scale.", if_positive(same, "Capital per person is the same, so K and L together change nothing here: the production function has constant returns to scale.", ""))}]
        return d.finish(
            words("GDP per person in ", d.place()), d.story([d.outcome("y*")], letters, "Double K and L at the same time. What happens to GDP per person?", notes),
            d.sliders(letters), d.equation("y*"), self._line_html("y*"),
        )  # fmt: skip

    def _line_html(self, name: str) -> str:
        from pymacro102 import _equations as eq

        return next((eq.write(row, "html", None, self.shown) for row in self._lines if row.name == name), "")

    def _market(self, x: str, price: str, what: str, demand: str, higher: str, lower: str) -> Graph:
        """One factor market: a fixed supply, and a demand that is the marginal product."""
        d = Drawing(self)
        other = "L" if x == "K" else "K"
        source = "α A (L / K)^(1 − α)" if x == "K" else "(1 − α) A (K / L)^α"
        noun = "capital" if x == "K" else "labor"
        old = d.start(price)
        inverse = "L × (α A / level)^(1 / (1 − α))" if x == "K" else "K × ((1 − α) A / level)^(1 / α)"
        lines = [
            Line(f"demand for {noun}", source, BLUE, {i: CAUSES[i] for i in ("A", other, "α")},
                 (f"The higher {what} makes {noun} more expensive, so firms want to use less of it.", f"The lower {what} makes {noun} cheaper, so firms want to use more of it."),
                 lambda here: words(f"At the old {what} of ", old, f", the demand for {noun} is ", _beside(here, d.now(x), " now, and the supply is ", ""), ". ", if_positive(calc("-", here, d.now(x)), f"Firms compete for {noun}, so the {what} rises.", f"Some {noun} finds no use, so the {what} falls.")),
                 straight=False, inverse=inverse, word=f"demand curve for {noun}"),
            Line(f"supply of {noun}", x, INK, {x: CAUSES[x]},
                 (f"The supply of {noun} is fixed, so only the {what} moves: it rises until firms want exactly the {noun} that exists.", f"The supply of {noun} is fixed, so only the {what} moves: it falls until firms want exactly the {noun} that exists."),
                 lambda here: words(f"At the old {what} of ", old, f", the demand for {noun} is ", _beside(d.start(x), d.now(x), ", and the supply is ", " now"), ". ", if_positive(calc("-", d.now(x), d.start(x)), f"Some {noun} finds no use, so the {what} falls.", f"Firms compete for {noun}, so the {what} rises.")),
                 turned=True, tag=0.93, word=f"supply curve of {noun}"),
        ]  # fmt: skip
        right = window(d, x, 2.2 * d.number(x), room=1.25)
        top = window(d, price, 2.3 * d.number(price), room=1.25)
        low = calc("*", right, 0.04)
        demand_line, _ = cross(d, x, price, lines, ((low, right), (0, top)), (noun, f"the {what}"), titles=(f"{noun.capitalize()}, {x}", f"{what.capitalize()}, {price}"))
        _another_form(d, demand_line, x, noun)
        letters = ["A", "K", "L", "α"]
        more = if_positive(calc("-", d.now(x), d.start(x)), higher, lower)
        notes = [
            {"moved": [x], "text": more},
            {"moved": [other], "text": if_positive(calc("-", d.now(other), d.start(other)), f"More {'labor' if x == 'K' else 'capital'} alone raises the marginal product of {noun}.", f"Less {'labor' if x == 'K' else 'capital'} alone lowers the marginal product of {noun}.")},
            {"moved": ["A"], "text": "Productivity is in both marginal products, so it moves the wage and the rental price in the same direction."},
        ]  # fmt: skip
        return d.finish(
            words(f"The market for {noun} in ", d.place()), d.story([d.outcome(price)], letters, f"Move {other}. The supply of {noun} stays. What happens to the {what}?", notes),
            d.sliders(letters), d.equation(price), f"demand: {price.removesuffix('*')} = marginal product of {noun} &nbsp; and &nbsp; supply: {x} is fixed",
        )  # fmt: skip

    def _draw_capital(self) -> Graph:
        """Demand and supply for capital: the left panel of Figure 4.2."""
        return self._market("K", "r*", "rental price", "", "More capital alone lowers its marginal product.", "Less capital alone raises its marginal product.")

    def _draw_labor(self) -> Graph:
        """Demand and supply for labor: the right panel of Figure 4.2."""
        return self._market("L", "w*", "wage", "", "More labor alone lowers its marginal product.", "Less labor alone raises its marginal product.")

    def _draw_shares(self) -> Graph:
        """How GDP is paid out: to labor, and to capital."""
        d = Drawing(self)
        letters = ["A", "K", "L", "α"]
        d.shift = letters
        for source, color, what in (("(w*) × L", BLUE, "labor"), ("(r*) × K", ALONG, "capital")):
            values = [d.start(source), d.now(source)]
            parts = [calc("round", calc("*", calc("/", f(source), f("Y*")), 100)) for f in (d.start, d.now)]
            d.data.append({
                "type": "bar", "orientation": "h", "y": [was("before"), {"$": "name", "or": "now"}], "x": values, "width": 0.62,
                "marker": {"color": color, "opacity": [0.55, 1], "line": {"color": "white", "width": 2}}, "text": labels(parts, f"{what}: ", "%"),
                "textposition": "inside", "insidetextanchor": "middle", "textangle": 0, "textfont": {"color": "white"}, "customdata": labels(values),
                "hovertemplate": f"{what}: %{{customdata}}<extra></extra>",
            })  # fmt: skip
        d.layout |= {"barmode": "stack", "margin": d.layout["margin"] | {"r": 24}}
        d.layout["xaxis"] = axis("GDP, Y*", range=[0, level(1.5 * d.number("Y*"), calc("*", d.now("Y*"), 1.03))])
        d.layout["yaxis"] = axis("", autorange="reversed", showgrid=False, zeroline=False)
        share, before = (calc("*", calc("-", 1, f("α")), 100) for f in (d.now, d.start))
        told = words("Labor earns ", tenth(share), " percent of GDP, and capital earns ", tenth(calc("-", 100, share)), " percent. ")
        same = if_positive(calc("-", 1e-6, calc("size", calc("-", share, before))), "The shares do not change, because they depend only on the exponent of capital.", words("The share of labor was ", tenth(before), " percent before. It changed because the exponent of capital changed."))
        story = d.story([d.outcome("Y*")], letters, "Which slider changes the two shares?", [{"moved": letters, "text": words(told, same)}], if_positive(1, ""))
        return d.finish(
            words("Who earns the GDP of ", d.place(), "?"), story, d.sliders(letters),
            ["labor: w* × L̄ = ⟦w*⟧ × ⟦L⟧", "capital: r* × K̄ = ⟦r*⟧ × ⟦K⟧"], "w* L̄ + r* K̄ = Y*", height=230,
        )  # fmt: skip

    def _draw_data(self, country: str | None = None) -> Graph:
        """The income that capital alone predicts, and the one in the data, in the year of the model."""
        real = self.true.real if self.true is not None else None
        return with_note(predicted_income_graph(country, real.start if real is not None else LAST, self._numbers.get("α", 1 / 3), real), not_used(self, "α"))

    def _draw_predicted(self, country: str = "China") -> Graph:
        """The income that capital alone predicts, and the actual one, in 110 real countries."""
        return predicted_income_graph(country)

    def _draw_two_countries(self, country: str = "China") -> Graph:
        """The production function of a real country, and the one with American productivity."""
        return capital_and_income_graph(country)

    def _draw_productivity(self, country: str = "China") -> Graph:
        """Total factor productivity of 110 real countries, year by year."""
        return productivity_graph(country)

    def compare(self, *others) -> Result:
        """Several economies side by side. For two of them, a sentence splits the income ratio into productivity and capital."""
        found = Book.compare(self, *others)
        other = others[0] if len(others) == 1 else None
        if isinstance(other, Production) and self._as_taught() and other._as_taught() and self["α"] == other["α"]:
            skill, tools = self["A"] / other["A"], (self["k"] / other["k"]) ** self["α"]
            one, two = (self.place, other.place) if self.place != other.place else ("the first economy", "the second one")
            found.text = f"GDP per person of {the(one)} is {show(self['y*'] / other['y*'])} times that of {the(two)}: {show(skill)} from productivity × {show(tools)} from capital per person."
        return found


def _beside(demand: object, supply: object, between: str, after: str) -> object:
    """Demand and supply at the old price. When they are close, both can be the same after rounding, so words tell the difference."""
    near = calc("-", calc("*", supply, 0.01), calc("size", calc("-", demand, supply)))
    more = if_positive(calc("-", demand, supply), "larger", "smaller")
    return if_positive(near, words("now slightly ", more, " than the supply of ", supply), words(demand, between, supply, after))


def _another_form(d: Drawing, pair, x: str, noun: str) -> None:
    """A change of alpha does not shift the demand curve to one side: the old curve and the new one cross once."""
    gap, (low, high) = pair.gap(d.now(x)), pair.ends
    cross_once = calc("*", calc("*", pair.gap(low), pair.gap(high)), -1)  # positive when they cross inside the picture
    seen = both(cross_once, *(calc("-", calc("size", pair.gap(end)), pair.small) for end in (low, high)))
    move = next(m for m in d.moves if m["name"] == f"Demand for {noun}")
    move["text"] = if_positive(seen, "the curve gets another form, and it crosses the old one.", move["text"])
    says = if_positive(gap, "higher than before", "lower than before")
    form = if_positive(cross_once, "it is higher than before in one part of the picture, and lower in the other part", words("in this picture, it is ", says, f" at every {x}"))
    for one in d.steps["rounds"]:
        for step in one["steps"] if one["letters"] == ["α"] else []:
            if step["kind"] == "shift":
                step |= {
                    "kind": "turn", "name": f"Another form of the demand curve for {noun}", "rule": RULES["turn"],
                    "text": words(_why(d, "α"), f"alpha is an exponent, so the demand curve for {noun} gets another form: ", form, f". At {x} = ", d.now(x), f", the marginal product of {noun} is ", says, f". The supply curve of {noun} stays."),
                }  # fmt: skip


def _why(d: Drawing, letter: str) -> object:
    from pymacro102._steps import change, moves

    up, down = CAUSES[letter]
    return moves(d, letter, words(up, ": ", change(d, letter), ". "), words(down, ": ", change(d, letter), ". "))


def _from_to(what: str, old: object, new: object) -> dict:
    from pymacro102._steps import goes as from_to

    return from_to(what, old, new)


def production(
    A: float = Usual(1), K: float = Usual(1), L: float = Usual(1), alpha: float = 1 / 3, name: str | None = None,
    country: str | None = None, year: int | None = None, data: object = None,
) -> Production:  # fmt: skip
    """The production model of Chapter 4: Y = A K^(1/3) L^(2/3), with a competitive market for capital and one for labor.

    pm.production(K=8, L=64).plot()                         GDP against capital, with diminishing returns
    pm.production().change(K=2).plot("labor market")        more capital raises the wage
    pm.production().change(K=2).plot("capital market", steps=True)    and lowers the rental price of capital
    pm.production().plot("shares")                          two thirds for labor, one third for capital
    pm.production(A=4, K=8, name="Mainland").compare(pm.production())     why is one economy richer?

    With true data:

    bolivia = pm.production(country="Bolivia")     capital per person of Bolivia in 2023, compared with the United States
    bolivia.plot("per person")                     the production function through the income of Bolivia
    bolivia.plot("data")                           the income that capital alone predicts, beside the one in the data
    bolivia.sources()                              where each number comes from

    Three more graphs have real data for 110 countries. Choose one of them with country:

    pm.production().plot("predicted income")                        can capital alone explain incomes?
    pm.production().plot("capital and income", country="Bolivia")   how large is the part of productivity?
    pm.production().plot("productivity", country="Japan")           productivity since 1980. Press Play.

    A: total factor productivity
    K: capital
    L: labor
    alpha: exponent of capital, and the share of capital in GDP. The book uses 1/3.
    name: the name of the economy
    country: a real country, such as "Bolivia" or "BOL". Then every number is per person and compared with the United States, so
        L is 1, and Y* is GDP per person. K comes from the data. A is what is left: the productivity with which the
        model gives exactly the GDP per person of the data. Nobody measures it directly.
    year: the year of these data, from 1980 to 2023. Without it: 2023.
    data: your own table, with the columns year, gdp_per_person, and capital_per_person (both in US dollars of 2021, PPPs).
        Without year=, the last year of your table counts.

    The graphs are "output", "per person", "capital market", "labor market", "shares", "data", "predicted income",
    "capital and income", and "productivity".
    """
    if country is None and data is None:
        if year is not None:
            raise ValueError('year chooses the data of a real country, for example pm.production(country="Bolivia", year=1990).')
        return Production.make(name or "Islandia", A=A, K=K, L=L, α=alpha)
    refuse(country, data, A=A, K=K, L=L)
    real = one_year(country, year, data, ("gdp_per_person", "capital_per_person"))
    year = real.start
    income, capital = relative_income(real, year)
    Production.make("Islandia", A=1, K=1, L=1, α=alpha)  # alpha is checked first
    rich = real.country == "United States"
    columns = ("gdp_per_person", "capital_per_person")
    facts = {
        "K": real.fact(capital, f"the capital per person of {year}, {'the unit of every comparison' if rich else 'compared with the United States'}", [year], "capital_per_person"),
        "A": real.fact(income / capital**alpha, "the productivity of the country of comparison" if rich else f"the productivity with which the model gives the GDP per person of {year}, {show(float(f'{income:.3g}'))} times the American one, with alpha = {show(float(alpha))}", [year], *columns),
        "L": real.fact(1, "one person, because GDP and capital are per person", [year]),
    }  # fmt: skip
    facts["A"] = real.fact(income / facts["K"] ** alpha, facts["A"].what, [year], *columns)  # with the rounded K, so that the model gives the income of the data
    made = Production.make(name or real.country, **facts, α=alpha)
    return real.tell(made, facts, "Capital per person is an estimate of the book." if real.source(*columns) != OWN else "")


def one_year(country: str | None, year: int | None, data: object, columns: tuple[str, ...]) -> Real:
    """A country in one year: the year of the student, or the last one of the own table, or 2023."""
    if year is not None and (isinstance(year, bool) or not isinstance(year, int) or not FIRST <= year <= LAST):
        raise ValueError(f"year is a year from {FIRST} to {LAST}, such as year=2000, and not {year!r}.")
    real = Real(country, year or None, year or None, data)
    real.need(*columns)
    if year is None:
        mine = real.all.dropna(subset=list(columns)) if real.own else None
        year = LAST if mine is None or mine.empty else int(mine.year.max())
        real = Real(country, year, year, data)
    return real


__all__ = ["Production", "goes", "production"]
