"""The labor market in the middle of a DSGE model, Chapter 15: a simple version with consumption taken as given.

A shock to productivity fades over the quarters. With flexible prices and wages, the real wage clears the labor market in
every quarter. With a sticky wage, the real wage is W_bar / P, and the short side of the market sets employment. In each
quarter, the share 1 − ξ of the nominal wages changes to the level that clears the market, so the wage catches up in time.
The book says this in words, and Appendix I gives the share: 0.74 of the wages stay the same in one quarter.

With sticky prices, firms produce the output that their customers demand, Y_d. Then the production function gives employment,
so labor demand is upright, and the real wage is read off labor supply. This is a picture of one quarter.
"""

from __future__ import annotations

from pymacro102._draw import Drawing
from pymacro102._facts import Real, Usual, refuse
from pymacro102._live import THE_NAME, Graph, calc, if_positive, level, when, words
from pymacro102._look import BLUE, GAP, INK, axis
from pymacro102._model import Model
from pymacro102._say import first_of, hundredth, tenth
from pymacro102._steps import Steps, both, change, differ, goes, moves, neither, size, together
from pymacro102._words import show
from pymacro102.models._make import Book, dated
from pymacro102.models.diagram import AGAIN, HELD, ORDER, Line, before_and_after, cross, path_steps
from pymacro102.models.micro import rounded
from pymacro102.models.shortrundata import dsge_beside_data, productivity_shock

STAYS = 0.74  # the share of the wages that stay the same in one quarter: ξ_w of the model of Smets and Wouters in Appendix I of the book
ONE_FRICTION = "Choose one friction: a sticky wage (W_bar, P, and xi) or sticky prices (Y_d). For example pm.dsge(W_bar=0.75) or pm.dsge(Y_d=1)."
NO_COUNTRY = "No data measure the output demanded (Y_d) in this model, so give it without a country."
CALM = {"A": 1}  # productivity without a shock. After 400 quarters, a persistent shock is not gone yet.


class AtOnce(Drawing):
    """A curve of this model holds in every quarter: the labor market clears at once, so the point moves along the curve."""

    def curve(self, x: str, y: str, *more, **options) -> Graph:
        if y != "ΔA":  # the equation of the fading shock says nothing about the quarter of the curve
            self.lines = [i for i in self.lines if i.name != "ΔA"]
        return super().curve(x, y, *more, **options)


class DSGE(Book):
    """The labor market of a small DSGE model."""

    function = "dsge"
    keywords = ("A", "ρ", "K", "τ", "ℓ", "c", "W_bar", "P", "ξ", "Y_d")
    arguments = {"ρ": "rho", "τ": "tau", "ℓ": "l", "ξ": "xi"}
    also = {"l": "ℓ", "l_bar": "ℓ", "xi_w": "ξ"}
    optional = {"τ": 0.0, "W_bar": lambda m: m["w*"], "P": 1.0, "ξ": lambda m: 1.0 if "W_bar" in m._numbers else STAYS, "Y_d": lambda m: m["Y*"]}  # a typed model without ξ has a wage that never changes
    example = "L* = ((1 − τ) × 2/3 × A K^(1/3) ℓ / c)^(3/4)"
    positive = ("A", "K", "ℓ", "c", "W_bar", "P", "Y_d")
    limits = {
        "ρ": (0, 0.999, "It is the share of the shock that is left after one quarter, so it is between zero and one."),
        "τ": (0, 0.9, "It is a share, so 10 percent is tau=0.1."),
        "ξ": (0, 1, "It is the share of the nominal wages that stay the same in one quarter, so it is between zero and one. With xi=1, the wage never catches up."),
    }
    time = "quarter"
    meaning = {
        "A": "total factor productivity",
        "ρ": "persistence of the productivity shock",
        "K": "capital",
        "τ": "tax rate on sales",
        "ℓ": "willingness to work",
        "c": "consumption",
        "W_bar": "sticky nominal wage",
        "P": "price level",
        "ξ": "share of nominal wages that stay the same in one quarter",
        "Y_d": "output demanded, when prices are sticky",
        "L*": "employment that clears the market",
        "w*": "real wage that clears the market",
        "Y*": "output that clears the market",
        "w": "real wage",
        "L_d": "labor demand at this real wage",
        "L_s": "labor supply at this real wage",
        "L": "employment",
        "U": "unemployment",
        "Y": "output",
        "ΔA": "change of productivity",
        "w_next": "real wage that clears the market in the next quarter",
        "ΔW_bar": "change of the nominal wage",
    }
    shown = {
        "A": dated("A"), "ρ": (r"\rho", "ρ"), "τ": (r"\tau", "τ"), "ℓ": (r"\bar{\ell}", "ℓ\u0304"), "W_bar": (r"\bar{W}_t", "W\u0304<sub>t</sub>"), "ξ": (r"\xi_w", "ξ<sub>w</sub>"), "Y_d": ("Y^d", "Y<sup>d</sup>"), "L_d": ("L^d", "L<sup>d</sup>"), "L_s": ("L^s", "L<sup>s</sup>"),
        "w_next": ("w^*_{t+1}", "w*<sub>t+1</sub>"), "ΔA": (r"\Delta A_{t+1}", "ΔA<sub>t+1</sub>"), "ΔW_bar": (r"\Delta \bar{W}_{t+1}", "ΔW\u0304<sub>t+1</sub>"),
    }  # fmt: skip
    starts = {"A": ("A_0", "A<sub>0</sub>"), "W_bar": (r"\bar{W}_0", "W\u0304<sub>0</sub>")}
    axes = (("A", "L*"), ("A", "Y*"), ("τ", "L*"), ("c", "L*"), ("P", "L"), ("P", "U"), ("K", "L*"), ("Y_d", "L"), ("Y_d", "w"))
    reach = {"A": (0.7, 1.3), "ρ": (0.5, 0.99), "K": 3.0, "τ": (0.0, 0.5), "ℓ": (0.4, 1.8), "c": (0.3, 1.2), "W_bar": (0.4, 1.2), "P": (0.7, 1.4), "ξ": (0.0, 1.0), "Y_d": (0.7, 1.4)}
    graphs = {"diagram": "_draw_diagram", "impulse response": "_draw_response"}
    called = "dsge"
    real_letters = ("A", "ρ")
    path_graph = "impulse response"
    speak = "level"
    main = "Y*"
    years = 40
    when = 0  # the labor market answers in the same quarter, so a prediction is about quarter 0

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        after = "(1 − τ) × 2/3 × A K^(1/3)" if "τ" in letters else "2/3 × A K^(1/3)"
        rows = [f"L* = ({after} ℓ / c)^(3/4)", "w* = c L* / ℓ", "Y* = A K^(1/3) L*^(2/3)"]
        if "Y_d" in letters:  # one quarter: with time, firms change their prices
            return [*rows, "L = (Y_d / (A K^(1/3)))^(3/2)", "w = c L / ℓ", "Y = A K^(1/3) L^(2/3)"]
        if "W_bar" in letters:
            rows += ["w = W_bar / P", f"L_d = ({after} / w)^3", "L_s = ℓ w / c", "L = min(L_d, L_s)", "U = max(0, L_s − L_d)", "Y = A K^(1/3) L^(2/3)"]
        if "ξ" in letters:
            rows += ["w_next = w* × ((1 + ρ (A − 1)) / A)^(3/4)", "ΔW_bar = (1 − ξ) (P w_next − W_bar)"]  # a new wage clears the market of its own quarter
        return [*rows, "ΔA = (ρ − 1) (A − 1)"]

    def _solve(self) -> None:
        super()._solve()
        if "Y_d" in self._numbers:
            self.graphs = {"diagram": "_draw_diagram"}

    def _plot(self, graph, x, y) -> Graph:
        if "Y_d" in self._numbers and isinstance(graph, str) and graph not in self.graphs:
            raise ValueError("With sticky prices (Y_d), the model is about one quarter, so it has only the graph \"diagram\". Leave out Y_d for the other graphs.")
        return super()._plot(graph, x, y)

    def _draw_data(self) -> Graph:
        return dsge_beside_data(self)

    def _with(self, letters: set[str]):
        """A sticky wage needs a price level and the share of the wages that stay, and the other way round."""
        sticky = {"W_bar", "P", "ξ"}
        if "Y_d" in (letters | set(self._numbers)) and (letters | set(self._numbers)) & sticky:
            raise ValueError(ONE_FRICTION)
        if "Y_d" in letters and "Y_d" not in self._numbers and self._as_taught():
            return self._with_sticky_prices()
        made = super()._with(letters | (sticky if "W_bar" not in self._numbers else set()) if letters & sticky else letters)
        if made is not self:
            made._flexible = "W_bar" in made._numbers and "W_bar" not in self._numbers
        return made

    def _with_sticky_prices(self):
        """The same economy when firms do not change their prices. Before a change, they sell what they would sell with flexible prices."""
        if self.true is not None:
            raise ValueError(NO_COUNTRY)
        numbers = {i: v for i, v in self._numbers.items() if i != "ρ"} | {"Y_d": self["Y*"]}
        made = type(self).make(self.name, **numbers)
        made.place, made.years, made._flexible = self.place, self.years, True
        if self._before is not None:
            made._before = self._before._with({"Y_d"})
        return made

    def compare(self, *others):
        """A sticky wage and sticky prices have no letter that could make them one model, so each economy keeps its own equations."""
        models = [m for m in (self, *others) if isinstance(m, DSGE)]
        if all(any(i in m._numbers for m in models) for i in ("W_bar", "Y_d")):
            made = Model.compare(self, *others)
            made._draw = self._no_picture
            return made
        return super().compare(*others)

    compare.__doc__ = Book.compare.__doc__

    @staticmethod
    def _no_picture(y: str | None = None) -> Graph:
        raise ValueError("These economies have different equations, so no graph shows both of them. Use .table() to see their numbers.")

    _flexible = False  # True when W_bar only repeats the wage of quarter 0, so that this economy can stand beside a sticky one

    def change(self, *lines: str, name: str | None = None, **new):
        made = super().change(*lines, name=name, **new)
        made._flexible = False
        return made

    change.__doc__ = Book.change.__doc__

    def _usual(self, table) -> str | None:
        """With a sticky wage, Y* is only the output that a flexible wage would give."""
        return "Y" if "Y" in table else super()._usual(table)

    def _drawing(self, x: str = "", y: str = "", **more) -> Drawing:
        return AtOnce(self, **more)

    def _shown(self, models: list) -> tuple[list, str]:
        rows, note = super()._shown(models)
        free = [m.name for m in models if m._flexible]
        if free and len(free) < len(models):
            where = " and ".join(free)
            told = f"Prices are flexible in {where}: Y_d shows there only the output that clears the market." if "Y_d" in models[0]._numbers else f"The wage is flexible in {where}: W_bar shows there only the wage that clears the market in quarter 0."
            note = f"{note} {told}".strip()
        return rows, note

    CAUSES = {
        "A": ("Workers are more productive, so firms want more of them at every real wage", "Workers are less productive, so firms want fewer of them at every real wage"),
        "K": ("Each worker has more capital, so firms want more workers at every real wage", "Each worker has less capital, so firms want fewer workers at every real wage"),
        "τ": ("The tax takes a larger share of what a worker produces, so firms want fewer workers at every real wage", "The tax takes a smaller share of what a worker produces, so firms want more workers at every real wage"),
        "ℓ": ("Households are more willing to work", "Households are less willing to work"),
        "c": ("Households consume more, so they feel richer and want to work less at every real wage", "Households consume less, so they feel poorer and want to work more at every real wage"),
    }  # fmt: skip

    def _both_lines(self) -> list[Line]:
        after = "(1 − τ) × 2/3 × A K^(1/3)" if "τ" in self._numbers else "2/3 × A K^(1/3)"
        demand = Line("labor demand", f"{after} / L^(1/3)", BLUE, {i: self.CAUSES[i] for i in ("A", "K", "τ")}, ("The real wage is higher, so firms employ fewer workers.", "The real wage is lower, so firms employ more workers."), straight=False, inverse=f"({after} / level)^3")  # fmt: skip
        supply = Line("labor supply", "c L / ℓ", INK, {i: self.CAUSES[i] for i in ("ℓ", "c")}, ("The real wage is higher, so households want to work more.", "The real wage is lower, so households want to work less."), falls=False)
        return [demand, supply]

    def _in_the_data(self) -> str:
        fact = self.true.facts["A"]
        return f" In the data, A was {fact:.4f} in {fact.years[0]}, so this shock of productivity {'is very small' if abs(fact - 1) < 0.005 else f'is {show(round(100 * abs(fact - 1), 1))} percent of its trend'}."

    def _draw_diagram(self) -> Graph:
        """Labor demand and labor supply: Figures 15.2 to 15.10."""
        if "Y_d" in self._numbers:
            return self._draw_sticky_prices()
        d = Drawing(self)
        sticky = "W_bar" in d.now_numbers
        lines = self._both_lines()
        work, wage = ("L", "w") if sticky else ("L*", "w*")
        right = level(2 * d.number("L*"), calc("*", calc("most", d.now(work), d.now("L_s") if sticky else 0), 1.25))
        top = level(1.9 * d.number("w*"), calc("*", d.now(wage), 1.3))
        box = ((calc("*", right, 0.04), right), (0, top))
        names = ("employment", "the real wage")
        titles = ("Employment, L", "Real wage, w")
        pairs = cross(d, work, wage, lines, box, names, titles=titles, on=("L", "w"), steps=not sticky)
        letters = [i for i in self.keywords if i in d.now_numbers and i not in ("ρ", "ξ")]  # these two count only in later quarters
        output = d.now("Y" if sticky else "Y*")
        told = words(before_and_after(("employment", hundredth(d.start(work)), hundredth(d.now(work)), ""), ("the real wage", hundredth(d.start(wage)), hundredth(d.now(wage)), "")), if_positive(when("any", -1, 1), words("Employment is ", hundredth(d.now(work)), ", and the real wage is ", hundredth(d.now(wage)), ". "), ""), "Output is ", hundredth(output), ".", *((self._in_the_data(),) if self.true is not None else ()))
        if sticky:
            none = calc("-", d.now("U"), 1e-3)
            short = calc("-", calc("-", d.now("L_d"), d.now("L_s")), 1e-3)
            with d.part("floor"):
                d.old([0, right], [d.start("w")] * 2, [d.now("w")] * 2, GAP)
                d.line([0, right], [d.now("w")] * 2, GAP, "sticky real wage: %{y:.3~g}", width=1.8)
                d.note(right, d.now("w"), "sticky real wage", GAP, xanchor="right", yanchor="bottom", yshift=2)
            with d.part("jobless"):
                d.line([d.now("L_d"), d.now("L_s")], [d.now("w")] * 2, GAP, words("unemployment: ", rounded(d.now("U"))), width=6, visible=if_positive(none, True, False))
                d.note(calc("*", calc("+", d.now("L_d"), d.now("L_s")), 0.5), d.now("w"), if_positive(none, words("unemployment ", rounded(d.now("U"))), ""), GAP, yanchor="top", yshift=-8)
            told = words(told, if_positive(
                none, words(" At this wage, households want to work ", hundredth(d.now("L_s")), ", so unemployment is ", rounded(d.now("U")), "."),
                if_positive(short, " The real wage is so low that households want to work less than firms need, so labor supply sets employment.", " The sticky wage is at the level that clears the market."),
            ))  # fmt: skip
            _sticky_steps(d, lines, pairs, (right, top))
        asks = "What happens to employment and to the real wage?"
        still = if_positive(calc("-", d.start("A"), 0.795), f"Lower A by 0.1, a negative productivity shock. {asks}", f"Raise A by 0.1, a positive productivity shock. {asks}") if not sticky else "Raise the price level P by 5 percent. What happens to the real wage and to employment?"
        rows = [*d.equation("w"), *d.equation("L")] if sticky else [*d.equation("L*"), *d.equation("w*"), *d.equation("Y*")]
        return d.finish(words("The labor market of the DSGE model for ", d.place()), d.story([], letters, still, [], told), d.sliders(letters), rows, f"labor demand: w = {'(1 − τ) ' if 'τ' in self._numbers else ''}2/3 A K<sup>1/3</sup> / L<sup>1/3</sup> &nbsp; labor supply: w = c L / ℓ̄")  # fmt: skip

    def _draw_sticky_prices(self) -> Graph:
        """An upright labor demand curve: firms need the workers who produce the output demanded. Figures 15.8 and 15.10."""
        d = Drawing(self)
        needs = Line(
            "labor demand", "(Y_d / (A K^(1/3)))^(3/2)", BLUE, {
                "Y_d": ("Customers want to buy more, and firms do not raise their prices, so they need more workers", "Customers want to buy less, and firms do not cut their prices, so they need fewer workers"),
                "A": ("Each worker produces more, so firms need fewer workers for the same output", "Each worker produces less, so firms need more workers for the same output"),
                "K": ("Each worker has more capital, so firms need fewer workers for the same output", "Each worker has less capital, so firms need more workers for the same output"),
            },
            ("Firms need the same number of workers at every real wage. Households want to work less than before, so firms have to pay a higher real wage.", "Firms need the same number of workers at every real wage. Households want to work more than before, so firms pay a lower real wage."),
            falls=False, turned=True,
        )  # fmt: skip
        supply = self._both_lines()[1]
        supply.along = ("Firms need more workers, so they have to pay a higher real wage.", "Firms need fewer workers, so they pay a lower real wage.")
        right = level(2 * d.number("L*"), calc("*", d.now("L"), 1.25))
        top = level(1.9 * d.number("w*"), calc("*", d.now("w"), 1.3))
        cross(d, "L", "w", [needs, supply], ((calc("*", right, 0.04), right), (0, top)), ("employment", "the real wage"), titles=("Employment, L", "Real wage, w"), on=("L", "w"))
        letters = [i for i in ("Y_d", "A", "K", "ℓ", "c") if i in d.now_numbers]
        more = calc("-", d.now("L"), d.now("L*"))
        told = words(
            before_and_after(("employment", hundredth(d.start("L")), hundredth(d.now("L")), ""), ("the real wage", hundredth(d.start("w")), hundredth(d.now("w")), "")),
            if_positive(when("any", -1, 1), words("Employment is ", hundredth(d.now("L")), ", and the real wage is ", hundredth(d.now("w")), ". "), ""),
            "Prices are sticky, so firms produce exactly what their customers demand, ", d.now("Y_d"), ", and they pay the real wage that brings them the workers for it. ",
            if_positive(calc("-", size(more), 5e-3), words("With flexible prices, employment would be ", if_positive(more, "only ", ""), hundredth(d.now("L*")), "."), "With flexible prices, employment would be the same."),
        )  # fmt: skip
        still = "Workers become more productive: raise A by 0.1, and the output demanded stays. What happens to employment?"
        return d.finish(words("The labor market of the DSGE model with sticky prices for ", d.place()), d.story([], letters, still, [], told), d.sliders(letters), [*d.equation("L"), *d.equation("w")], "labor demand: L = (Y<sup>d</sup> / (A K<sup>1/3</sup>))<sup>3/2</sup> &nbsp; labor supply: w = c L / ℓ̄")  # fmt: skip

    def _draw_response(self) -> Graph:
        """A productivity shock over the quarters: how much is left of it, and what output and employment do."""
        m, example = self, self["A"] == 1 and self._before is None
        if example:
            m = self.change(A=0.97)
            m._before, m.place = None, self.place
        d = Drawing(m)
        n = self.years
        # the wage of an economy with a flexible wage clears the market in every quarter, also beside a sticky one
        sticky, was_sticky = ("W_bar" in d.now_numbers and not one._flexible for one in (m, m._before or m))
        (y, work), (y0, work0) = (("Y", "L") if one else ("Y*", "L*") for one in (sticky, was_sticky))
        d.shift = [i for i in self.keywords if i in d.now_numbers]
        years, d.timed = list(range(n + 1)), True
        found = []
        for letter, letter0, base, color, name in (("A", "A", "A", INK, "productivity"), (y, y0, "Y*", BLUE, "output"), (work, work0, "L*", GAP, "employment")):
            new, old = (calc("*", calc("-", calc("/", d.years(n, i, **more), of(base, at=CALM)), 1), 100) for i, of, more in ((letter, d.now, {}), (letter0, d.start, {"start": True})))
            d.old(years, old, new, color, f"quarter %{{x}}<br>{name}: %{{y:.3~g}} percent")
            d.line(years, new, color, f"quarter %{{x}}<br>{name}: %{{y:.3~g}} percent from its steady state")
            found += [new, old]
        side = level(4, calc("*", calc("most", *(calc("most", calc("max", calc("size", found[k])), calc("max", calc("size", found[k + 1]))) for k in (0, 2))), 1.2))
        side = calc("most", side, calc("*", calc("most", calc("max", calc("size", found[4])), calc("max", calc("size", found[5]))), 1.2))
        for k, (name, color) in enumerate((("productivity", INK), ("output", BLUE), ("employment", GAP))):
            d.note(n, side, name, color, xanchor="right", yanchor="top", yshift=-3 - 18 * k)
        d.layout["xaxis"] = axis("Quarter", range=[0, n])
        d.layout["yaxis"] = axis("Percent from the steady state", range=[calc("*", side, -1), side], zerolinewidth=1.6)
        d.layout["margin"] |= {"r": 24}
        shock, before = d.now("A − 1"), d.start("A − 1")
        none, none_before = (calc("-", 1e-9, size(x)) for x in (shock, before))
        still_, still_before = (both(calm, calc("-", 1e-6, size(_away(of, w)))) for calm, of, w in ((none, d.now, work), (none_before, d.start, work0)))  # nothing moves at all
        if d.named:
            other = {"$": "name", "start": True, "article": True}
            first = if_positive(both(still_, still_before), words("There is no shock in ", THE_NAME, ", and none in ", other, "."), words(_quarter_0(d, d.now, y, work, THE_NAME), " ", _quarter_0(d, d.start, y0, work0, other)))
            first = words(first, " Each line shows the distance from the steady state of its own economy, so the graph does not show that these levels can differ. The table of .compare() shows the two economies in quarter 0.")
        else:
            first = words(_quarter_0(d, d.now, y, work), when("any", if_positive(still_, " Move A away from 1 to see a shock.", ""), ""))
        if sticky:
            first = words(first, if_positive(still_, "", _catches_up(d.now, words(" in ", THE_NAME) if d.named else "", "ξ" in d.now_numbers, work)))
        if d.named and was_sticky:
            first = words(first, if_positive(still_before, "", _catches_up(d.start, words(" in ", other), "ξ" in d.now_numbers, work0)))
        if d.named and sticky != was_sticky:
            first = words(first, " In ", other if sticky else THE_NAME, ", the wage is flexible, so W_bar is only the wage that clears the market in quarter 0.")
        fades = if_positive(none, "", "The shock fades, so every variable comes back to its steady state." if not sticky else "The shock fades, so productivity comes back to its steady state.")
        sign = if_positive(shock, "positive", "negative")
        news = first_of(
            (none, "There is no shock now, so productivity stays in its steady state"),
            (none_before, words("Now there is a ", sign, " shock in quarter 0")),
            (calc("*", calc("*", shock, before), -1), words("The shock of quarter 0 is ", sign, " now, and not ", if_positive(before, "positive", "negative"))),
            otherwise=words("The ", sign, " shock of quarter 0 is ", if_positive(calc("-", size(shock), size(before)), "larger", "smaller")),
        )  # fmt: skip
        left = if_positive(none, "But there is no shock, so nothing is different.", moves(d, "ρ", "A larger persistence means that more of the shock is left in every later quarter.", "A smaller persistence means that less of the shock is left in every later quarter."))
        rounds = [("A", news, news, fades), ("ρ", "The shock is more persistent", "The shock is less persistent", left)]
        letters = ["A", "ρ"]
        if sticky:
            later = "In time, the nominal wage catches up, so this effect disappears." if "ξ" in d.now_numbers else "The nominal wage never changes here, so this effect does not disappear."
            if "ξ" in d.now_numbers:
                later = if_positive(calc("-", d.now("ξ"), 1 - 1e-9), "The nominal wage never changes with xi=1, so this effect does not disappear.", later)
            rounds += [
                ("P", "The price level is higher, and the nominal wage does not follow at once, so the real wage is lower", "The price level is lower, and the nominal wage does not follow at once, so the real wage is higher", later),
                ("W_bar", "The nominal wage of quarter 0 is higher", "The nominal wage of quarter 0 is lower", later),
                ("ξ", "Fewer wages change in each quarter", "More wages change in each quarter", moves(d, "ξ", if_positive(calc("-", d.now("ξ"), 1 - 1e-9), "Now no wage changes, so the wage never reaches the level that clears the market.", "The wage needs more time to reach the level that clears the market."), if_positive(calc("-", d.start("ξ"), 1 - 1e-9), "Now the wage reaches the level that clears the market in time.", "The wage reaches the level that clears the market sooner."))),
            ]  # fmt: skip
            letters += [i for i in ("P", "ξ") if i in d.now_numbers]
            goal, moves_on = hundredth(d.now("L*", at=CALM)), calc("-", 1 - 1e-9, d.now("ξ")) if "ξ" in d.now_numbers else -1
            path_steps(d, "L", n, "employment", rounds, begin=if_positive(moves_on, words("In time, the wage catches up, and employment comes to its steady state, ", goal, "."), words("Its steady state is ", goal, ".")))
        else:
            path_steps(d, "A", n, "productivity", rounds)
        still = if_positive(calc("-", d.start("ρ"), 0.505), "Make rho smaller. How long does the shock last now?", "Make rho larger. How long does the shock last now?")
        if "ξ" in d.now_numbers and sticky:
            still = if_positive(calc("-", d.start("ξ"), 0.3), "Lower xi, so that more wages change in each quarter. How long does the effect on employment last now?", "Raise xi, so that fewer wages change in each quarter. How long does the effect on employment last now?")
        if example:
            still = words("This picture has a shock of −3 percent as an example. ", still)
        rows = [*d.equation("ΔA"), *([*d.equation("w_next"), *d.equation("ΔW_bar")] if "ΔW_bar" in d.names and sticky else []), *d.equation(work), *d.equation(y)]
        return d.finish(words("The impulse response of ", d.place()), d.story([], letters, still, [], first), d.sliders(letters), rows)


def _away(of, letter: str) -> dict:
    """Output or employment of quarter 0, compared with its steady state: −0.03 is 3 percent below."""
    return calc("-", calc("/", of(letter), of(letter.rstrip("*") + "*", at=CALM)), 1)


def _catches_up(of, where: object, moves_: bool, work: str) -> dict:
    """What happens to the sticky wage after quarter 0. The library lets it catch up, and the book says this only in words."""
    rest = hundredth(of("L*", at=CALM))
    never = words(" The nominal wage", where, " never changes here, so employment returns to its steady state, ", rest, ", only if this wage clears the market without a shock.")
    if not moves_:
        return never
    share, length = tenth(calc("*", of("1 − ξ"), 100)), tenth(of("1 / max(0.000001, 1 − ξ)"))
    each = if_positive(
        calc("-", 1e-9, of("ξ")), words(" In the next quarter, all nominal wages", where, " change to the level that clears the market, so employment", where, " is then the one of a flexible wage."),
        words(" In each quarter, ", share, " percent of the nominal wages", where, " change to the level that clears the market, so a wage lasts ", length, if_positive(calc("-", 1.05, of("1 / max(0.000001, 1 − ξ)")), " quarter", " quarters"), " on average. The nominal wage catches up in time, and employment", where, " comes back to its steady state, ", rest, "."),
    )  # fmt: skip
    return if_positive(calc("-", of("ξ"), 1 - 1e-9), never, each)


def _quarter_0(d: Drawing, of, y: str, work: str, name: object = None) -> dict:
    """The shock of one economy in quarter 0, and how fast it fades. `of` is d.now or d.start."""
    shock, rho = of("A − 1"), of("ρ")
    who = words("In ", name, ", ") if name else ""
    half = calc("/", 0.6931471805599453, calc("*", of("ln(max(0.000001, ρ))"), -1))
    fades = first_of(
        (calc("-", 1e-9, rho), " In the next quarter, the shock is gone."),
        (calc("-", 0.4995, rho), words(" In the next quarter, only ", tenth(calc("*", rho, 100)), " percent of the shock is left.")),
        otherwise=words(" One half of the shock is gone after ", tenth(half), if_positive(calc("-", 0.05, size(calc("-", half, 1))), " quarter.", " quarters.")),
    )  # fmt: skip
    then = words("output is ", _gap(of, y), " its steady state, and employment is ", _gap(of, work), " its steady state.")
    told = words(who or "In quarter 0, ", "productivity is ", _off(shock), f" its steady state{' in quarter 0' if name else ''}, ", then, fades)
    calm = words(who, "there is no shock" if name else "There is no shock", ", so productivity, output, and employment stay in their steady state.")
    if not work.endswith("*"):  # a sticky wage can be away from the level that clears the market, also without a shock to productivity
        off = words(who, "there is no shock to productivity" if name else "There is no shock to productivity", ", but the real wage is ", if_positive(of("w − w*"), "above", "below"), " the level that clears the market. In quarter 0, ", then)
        calm = if_positive(calc("-", size(_away(of, work)), 1e-6), off, calm)
        alone = calc("-", calc("/", of(work, at=CALM), of(f"{work}*", at=CALM)), 1)  # the part of the wage: employment at the same wage, but without the shock
        told = words(told, if_positive(calc("-", size(alone), 1e-6), words(" The shock is not the only reason. The nominal wage does not clear the market without the shock either: employment would then be ", _off(alone), " its steady state in quarter 0."), ""))
    return if_positive(calc("-", size(shock), 1e-9), told, calm)


def _off(part: object) -> dict:
    """3 percent above, or 3 percent below"""
    percent = calc("*", size(part), 100)
    return words(if_positive(calc("-", percent, 0.05), tenth(percent), percent), if_positive(part, " percent above", " percent below"))


def _gap(of, letter: str) -> dict:
    """A variable of quarter 0, compared with its steady state."""
    gap = _away(of, letter)
    return if_positive(calc("-", size(gap), 1e-9), _off(gap), "at")


def _sticky_steps(d: Drawing, lines: list[Line], pairs: list, box: tuple) -> None:
    """The steps when the real wage is W_bar / P, and not the one that clears the market."""
    w0, w1, l0, l1 = d.start("w"), d.now("w"), d.start("L"), d.now("L")
    idle = calc("-", d.now("U"), 1e-3)
    s = Steps(d, ("L",))
    short = calc("-", d.now("L_d − L_s"), 1e-3)
    hide = ("was", "point", "jobless", "guides", "floor")

    def state(u: object, work: object, wage: object, more: object) -> dict:
        return words("The real wage is ", hundredth(wage), ", and firms employ ", hundredth(work), ". ", if_positive(calc("-", u, 1e-3), words("Households want to work more than that, so unemployment is ", rounded(u), "."), if_positive(more, "The real wage is so low that households want to work less than firms need. So labor supply sets employment, and firms cannot find all the workers that they want.", "There is no unemployment.")))

    s.start("Start", words(state(d.start("U"), l0, w0, calc("-", d.start("L_d − L_s"), 1e-3)), ORDER))
    ends = words(goes("Employment", hundredth(l0), hundredth(l1)), ". ", state(d.now("U"), l1, w1, short))
    for k, (line, pair) in enumerate(zip(lines, pairs, strict=True)):
        for letter in line.causes:
            if letter not in d.now_numbers:
                continue
            s.round([letter])
            up, down = line.causes[letter]
            reason = words(moves(d, letter, words(up, ": ", change(d, letter), ". "), words(down, ": ", change(d, letter), ". ")))
            did = pair.did(l0, box[0])
            way = ("to the right", "to the left") if line.falls else ("to the left", "to the right")
            s.step("shift", f"Shift of the {line.word}", words(reason, f"The whole {line.word} shifts ", if_positive(did["jump"], *way), f". The {lines[1 - k].word} stays."), did["moves"], again=AGAIN, **HELD)
            s.step("gap", "The wage does not move", words("The nominal wage is sticky, so the real wage stays at ", hundredth(w1), ". With a flexible wage, it would be ", hundredth(d.now("w*")), "."), both(did["moves"], neither(differ(w1, w0))), hide=("was",))
            s.step("end", if_positive(idle, "Unemployment", "New employment"), ends)
    for letter, up, down in (("W_bar", "The nominal wage is higher", "The nominal wage is lower"), ("P", "The price level is higher, and the nominal wage does not follow, so the real wage falls", "The price level is lower, and the nominal wage does not follow, so the real wage rises")):
        s.round([letter])
        told = moves(d, letter, words(up, ": ", change(d, letter), ". "), words(down, ": ", change(d, letter), ". "))
        works = f"min({lines[0].inverse}, ℓ level / c)"
        # the short side of the market sets employment: firms above the market-clearing wage, and households below it
        with s.drawn():
            s.arrow(d.sweep("level", w0, w1, works, 20, even=True), d.sweep("level", w0, w1, "level", 20, even=True), "along", 20, width=5)
        clears = d.now("w*")
        above, above_before = (calc("+", calc("-", w, clears), 2e-3) for w in (w1, w0))  # also at the market-clearing wage itself
        below, below_before = (calc("+", calc("-", clears, w), 2e-3) for w in (w1, w0))
        way = if_positive(
            calc("-", w1, w0),
            first_of(
                (below, "Work pays more, so households want to work more. They are still the short side of the market, so employment rises along labor supply."),
                (above_before, "Workers are more expensive, so firms want fewer of them."),
                otherwise=words("At first, households are the short side of the market. Work pays more, so employment rises along labor supply, until the real wage is at its market-clearing level of ", hundredth(clears), ". Above this wage, firms are the short side. They want fewer workers, so employment falls along labor demand."),
            ),
            first_of(
                (above, "Workers are cheaper, so firms want more of them."),
                (below_before, "Work pays less, so households want to work less. They are the short side of the market, so employment falls along labor supply."),
                otherwise=words("At first, firms are the short side of the market. Workers are cheaper, so employment rises along labor demand, until the real wage is at its market-clearing level of ", hundredth(clears), ". Below this wage, households are the short side. Work pays less, so employment falls along labor supply."),
            ),
        )  # fmt: skip
        title = first_of((both(below, below_before), "Movement along labor supply"), (both(above, above_before), "Movement along labor demand"), otherwise="Movement along labor demand and labor supply")
        s.step("along", title, words(told, "The real wage is on the axis, so neither line shifts. ", way), differ(w1, w0), hide=hide, again=AGAIN)
        s.step("end", if_positive(idle, "Unemployment", "New employment"), ends, differ(w1, w0))
    together(s, d, [*(i for line in lines for i in line.causes), "W_bar", "P"], goes("employment", hundredth(l0), hundredth(l1)), ", and ", goes("the real wage", hundredth(w0), hundredth(w1)))
    s.finish()


ROOT = (
    "The fourth root is an approximation: it is exact for the same moment of each year, and these data are averages of whole years."
)


def dsge(
    A: float = Usual(1), rho: float = Usual(0.958), K: float = 1, tau: float | None = None, l: float = 0.9, c: float = 0.6, W_bar: float | None = None, P: float | None = None, xi: float | None = None, Y_d: float | None = None,  # noqa: E741
    name: str | None = None, country: str | None = None, year: int | None = None, data: object = None,
) -> DSGE:  # fmt: skip
    """A simple DSGE model, Chapter 15: the labor market, a productivity shock that fades, and a sticky wage or sticky prices.

    pm.dsge().plot()                                 labor demand, labor supply, and the equilibrium
    pm.dsge().change(A=0.9).plot()                   a negative productivity shock
    pm.dsge().change(tau=0.1).plot()                 a sales tax
    pm.dsge(W_bar=0.75).change(P=1.05).plot()        a higher price level with a sticky wage
    pm.dsge(Y_d=1).change(Y_d=1.15).plot()           more demand with sticky prices: labor demand is upright
    pm.dsge(Y_d=1).change(Y_d=1.1, c=0.7).plot()     good news about the future with sticky prices
    pm.dsge(A=0.97).plot("impulse response")         the shock over 40 quarters
    pm.dsge(W_bar=0.75).change(P=1.05).plot("impulse response")    a higher price level, and a wage that catches up

    With true data:

    usa = pm.dsge(country="United States", year=2009)    productivity of 2009, compared with its own trend
    usa.plot("impulse response")                     how this shock fades in the model
    usa.plot("data")                                 productivity and real GDP over the years
    usa.sources()                                    where each number comes from

    A: total factor productivity in quarter 0. In the steady state, it is 1.
    rho: persistence of the productivity shock, the share that is left after one quarter
    K: capital
    tau: tax rate on sales, such as 0.1 for 10 percent. Without it, there is no tax.
    l: willingness of households to work
    c: consumption, which the model takes as given
    W_bar: sticky nominal wage. Without it, the wage is flexible.
    P: price level. It matters only with a sticky wage, and the real wage is then W_bar / P.
    xi: share of the nominal wages that stay the same in one quarter. The others change to the level that clears the market,
        so the wage catches up in time. Without it, a sticky wage has xi=0.74, the estimate of Smets and Wouters in
        Appendix I of the book: a wage then lasts about 4 quarters. With xi=1, the wage never changes, as in the
        pictures of Chapter 15.
    Y_d: output demanded, when prices are sticky. Without it, prices are flexible. Firms then produce exactly this output, so it gives
        employment: L = (Y_d / (A K^(1/3)))^(3/2). Demand does not follow consumption by itself: good news that raises c from 0.6 to 0.7
        also raises Y_d by 0.1. This is one quarter, so rho plays no role. Not together with W_bar, and not with a country.
    name: the name of the economy
    country: a real country, such as "Japan" or "JPN". Then the data set A, the productivity of one year compared with its own
        trend, and rho. The data are yearly, so rho is the fourth root of the share of a distance from the trend that is left
        after one year. All other numbers stay the ones of the book, or yours.
    year: the year of A. Without it, the last year with data. The trend is least reliable in the last years.
    data: your own table, with the columns year and productivity (an index), for at least 15 years. With real_gdp or growth, your
        economy also has the graph "data".

    The graphs are "diagram" and "impulse response", and with a country also "data".
    """
    if Y_d is not None and any(i is not None for i in (W_bar, P, xi)):
        raise ValueError(ONE_FRICTION)
    if Y_d is not None and any(i is not None for i in (country, data, year)):
        raise ValueError(NO_COUNTRY)
    if country is not None or data is not None or year is not None:
        refuse(country, data, A=A, rho=rho)
        real = Real(country, data=data)
        found, facts = productivity_shock(real, year)
        real.year, real.chosen = found, year
        made = dsge(facts["A"], facts["ρ"], K, tau, l, c, W_bar, P, xi, name=name or real.country)
        made.meaning = made.meaning | {"A": f"total factor productivity ({1 + (facts['A'] - 1):.4f} in {found})"}
        return real.tell(made, facts, ROOT)
    name = name or "Islandia"
    if W_bar is not None and P is None:
        P = 1
    if xi is not None and W_bar is None:
        raise ValueError("xi matters only with a sticky nominal wage, so give both, for example pm.dsge(W_bar=0.75, xi=0.5).")
    if W_bar is not None and xi is None:
        xi = STAYS
    if P is not None and W_bar is None:
        raise ValueError("The price level matters only with a sticky nominal wage, so give both, for example pm.dsge(W_bar=0.75, P=1.05).")
    return DSGE.make(name, **{"A": A, "ρ": rho if Y_d is None else None, "K": K, "τ": tau, "ℓ": l, "c": c, "W_bar": W_bar, "P": P, "ξ": xi, "Y_d": Y_d})


__all__ = ["DSGE", "dsge"]
