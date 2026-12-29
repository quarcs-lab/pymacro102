"""The labor market in the middle of a DSGE model, Chapter 15: a simple version with consumption taken as given.

A shock to productivity fades over the quarters. With flexible prices and wages, the real wage clears the labor market in
every quarter. With a sticky wage, the real wage is W_bar / P, and the short side of the market sets employment.
"""

from __future__ import annotations

from pymacro102._draw import Drawing
from pymacro102._live import THE_NAME, Graph, calc, if_positive, level, when, words
from pymacro102._look import BLUE, GAP, INK, axis
from pymacro102._say import first_of, hundredth, tenth
from pymacro102._steps import Steps, both, change, differ, goes, moves, neither, size, together
from pymacro102.models._make import Book, bar, dated
from pymacro102.models.diagram import AGAIN, HELD, ORDER, Line, before_and_after, cross, path_steps
from pymacro102.models.micro import rounded

CALM = {"A": 1}  # productivity without a shock. After 400 quarters, a persistent shock is not gone yet.


class AtOnce(Drawing):
    """A curve of this model holds in every quarter: the labor market clears at once, so the point moves along the curve."""

    def curve(self, x: str, y: str, *more, **options) -> Graph:
        if y != "ΔA":  # the equation of the fading shock says nothing about the quarter of the curve
            self.lines = [i for i in self.lines if i.name != "ΔA"]
        return super().curve(x, y, *more, **options)


class DSGE(Book):
    """The labor market of a small DSGE model."""

    keywords = ("A", "ρ", "K", "τ", "ℓ", "c", "W_bar", "P")
    arguments = {"ρ": "rho", "τ": "tau", "ℓ": "l"}
    also = {"l": "ℓ", "l_bar": "ℓ"}
    optional = {"τ": 0.0, "W_bar": lambda m: m["w*"], "P": 1.0}
    example = "L* = ((1 − τ) × 2/3 × A K^(1/3) ℓ / c)^(3/4)"
    positive = ("A", "K", "ℓ", "c", "W_bar", "P")
    limits = {
        "ρ": (0, 0.999, "It is the share of the shock that is left after one quarter, so it is between zero and one."),
        "τ": (0, 0.9, "It is a share, so 10 percent is tau=0.1."),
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
    }
    shown = {
        "A": dated("A"), "ρ": (r"\rho", "ρ"), "τ": (r"\tau", "τ"), "ℓ": (r"\bar{\ell}", "ℓ\u0304"), "W_bar": bar("W"), "L_d": ("L^d", "L<sup>d</sup>"), "L_s": ("L^s", "L<sup>s</sup>"),
        "ΔA": (r"\Delta A_{t+1}", "ΔA<sub>t+1</sub>"),
    }  # fmt: skip
    starts = {"A": ("A_0", "A<sub>0</sub>")}
    axes = (("A", "L*"), ("A", "Y*"), ("τ", "L*"), ("c", "L*"), ("P", "L"), ("P", "U"), ("K", "L*"))
    reach = {"A": (0.7, 1.3), "ρ": (0.5, 0.99), "K": 3.0, "τ": (0.0, 0.5), "ℓ": (0.4, 1.8), "c": (0.3, 1.2), "W_bar": (0.4, 1.2), "P": (0.7, 1.4)}
    graphs = {"diagram": "_draw_diagram", "impulse response": "_draw_response"}
    path_graph = "impulse response"
    speak = "level"
    main = "Y*"
    years = 40
    when = 0  # the labor market answers in the same quarter, so a prediction is about quarter 0

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        after = "(1 − τ) × 2/3 × A K^(1/3)" if "τ" in letters else "2/3 × A K^(1/3)"
        rows = [f"L* = ({after} ℓ / c)^(3/4)", "w* = c L* / ℓ", "Y* = A K^(1/3) L*^(2/3)"]
        if "W_bar" in letters:
            rows += ["w = W_bar / P", f"L_d = ({after} / w)^3", "L_s = ℓ w / c", "L = min(L_d, L_s)", "U = max(0, L_s − L_d)", "Y = A K^(1/3) L^(2/3)"]
        return [*rows, "ΔA = (ρ − 1) (A − 1)"]

    def _with(self, letters: set[str]):
        """A sticky wage needs a price level, and the other way round."""
        made = super()._with(letters | {"W_bar", "P"} if letters & {"W_bar", "P"} else letters)
        if made is not self:
            made._flexible = "W_bar" in made._numbers and "W_bar" not in self._numbers
        return made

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
            note = f"{note} The wage is flexible in {' and '.join(free)}: W_bar shows there only the wage that clears the market in quarter 0.".strip()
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

    def _draw_diagram(self) -> Graph:
        """Labor demand and labor supply: Figures 15.2 to 15.8."""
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
        letters = [i for i in self.keywords if i in d.now_numbers and i != "ρ"]
        output = d.now("Y" if sticky else "Y*")
        told = words(before_and_after(("employment", hundredth(d.start(work)), hundredth(d.now(work)), ""), ("the real wage", hundredth(d.start(wage)), hundredth(d.now(wage)), "")), if_positive(when("any", -1, 1), words("Employment is ", hundredth(d.now(work)), ", and the real wage is ", hundredth(d.now(wage)), ". "), ""), "Output is ", hundredth(output), ".")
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
        (y, work, rest), (y0, work0, rest0) = (("Y", "L", "its level without the shock") if one else ("Y*", "L*", "its steady state") for one in (sticky, was_sticky))
        d.shift = [i for i in self.keywords if i in d.now_numbers]
        years, d.timed = list(range(n + 1)), True
        found = []
        for letter, letter0, color, name in (("A", "A", INK, "productivity"), (y, y0, BLUE, "output"), (work, work0, GAP, "employment")):
            new, old = (calc("*", calc("-", calc("/", d.years(n, i, **more), of(i, at=CALM)), 1), 100) for i, of, more in ((letter, d.now, {}), (letter0, d.start, {"start": True})))
            d.old(years, old, new, color, f"quarter %{{x}}<br>{name}: %{{y:.3~g}} percent")
            d.line(years, new, color, f"quarter %{{x}}<br>{name}: %{{y:.3~g}} percent from {'its steady state' if letter == 'A' else rest}")
            found += [new, old]
        side = level(4, calc("*", calc("most", *(calc("most", calc("max", calc("size", found[k])), calc("max", calc("size", found[k + 1]))) for k in (0, 2))), 1.2))
        side = calc("most", side, calc("*", calc("max", calc("size", found[4])), 1.2))
        for k, (name, color) in enumerate((("productivity", INK), ("output", BLUE), ("employment", GAP))):
            d.note(n, side, name, color, xanchor="right", yanchor="top", yshift=-3 - 18 * k)
        d.layout["xaxis"] = axis("Quarter", range=[0, n])
        d.layout["yaxis"] = axis(f"Percent from {'the level without the shock' if sticky or was_sticky else 'the steady state'}", range=[calc("*", side, -1), side], zerolinewidth=1.6)
        d.layout["margin"] |= {"r": 24}
        shock, before = d.now("A − 1"), d.start("A − 1")
        none, none_before = (calc("-", 1e-9, size(x)) for x in (shock, before))
        if d.named:
            other = {"$": "name", "start": True, "article": True}
            first = if_positive(both(none, none_before), words("There is no shock in ", THE_NAME, ", and none in ", other, "."), words(_quarter_0(d, d.now, y, work, rest, THE_NAME), " ", _quarter_0(d, d.start, y0, work0, rest0, other)))
            first = words(first, " Each line shows the distance from the level without a shock in its own economy, so the graph does not show that these levels can differ. The table of .compare() shows the two economies in quarter 0.")
        else:
            first = words(_quarter_0(d, d.now, y, work, rest), when("any", if_positive(none, " Move A away from 1 to see a shock.", ""), ""))
        if sticky or (d.named and was_sticky):
            where = "" if not d.named or sticky == was_sticky else words("In ", THE_NAME if sticky else other, ", ")
            some = if_positive(both(none, none_before), -1, 1) if d.named else neither(none)
            level_ = "" if d.named else words(", ", hundredth(d.now("L*", at=CALM)))
            first = words(first, if_positive(some, words(" ", where, "the nominal wage never changes" if where else "The nominal wage never changes here", ", so employment returns to the level that it has without the shock. In the book, the nominal wage catches up in time, and then employment is at its market-clearing level", level_, "."), ""))
        if d.named and sticky != was_sticky:
            first = words(first, " In ", other if sticky else THE_NAME, ", the wage is flexible, so W_bar is only the wage that clears the market in quarter 0.")
        fades = if_positive(none, "", f"The shock fades, so every variable comes back to {rest}.")
        sign = if_positive(shock, "positive", "negative")
        news = first_of(
            (none, "There is no shock now, so productivity stays in its steady state"),
            (none_before, words("Now there is a ", sign, " shock in quarter 0")),
            (calc("*", calc("*", shock, before), -1), words("The shock of quarter 0 is ", sign, " now, and not ", if_positive(before, "positive", "negative"))),
            otherwise=words("The ", sign, " shock of quarter 0 is ", if_positive(calc("-", size(shock), size(before)), "larger", "smaller")),
        )  # fmt: skip
        left = if_positive(none, "But there is no shock, so nothing is different.", moves(d, "ρ", "A larger persistence means that more of the shock is left in every later quarter.", "A smaller persistence means that less of the shock is left in every later quarter."))
        path_steps(d, "A", n, "productivity", [("A", news, news, fades), ("ρ", "The shock is more persistent", "The shock is less persistent", left)])
        still = if_positive(calc("-", d.start("ρ"), 0.505), "Make rho smaller. How long does the shock last now?", "Make rho larger. How long does the shock last now?")
        if example:
            still = words("This picture has a shock of −3 percent as an example. ", still)
        return d.finish(words("The impulse response of ", d.place()), d.story([], ["A", "ρ"], still, [], first), d.sliders(["A", "ρ"]), [*d.equation("ΔA"), *d.equation(work), *d.equation(y)])  # fmt: skip


def _quarter_0(d: Drawing, of, y: str, work: str, rest: str, name: object = None) -> dict:
    """The shock of one economy in quarter 0, and how fast it fades. `of` is d.now or d.start."""
    shock, rho = of("A − 1"), of("ρ")
    who = words("In ", name, ", ") if name else ""
    half = calc("/", 0.6931471805599453, calc("*", of("ln(max(0.000001, ρ))"), -1))
    fades = first_of(
        (calc("-", 1e-9, rho), " In the next quarter, the shock is gone."),
        (calc("-", 0.4995, rho), words(" In the next quarter, only ", tenth(calc("*", rho, 100)), " percent of the shock is left.")),
        otherwise=words(" One half of the shock is gone after ", tenth(half), if_positive(calc("-", 0.05, size(calc("-", half, 1))), " quarter.", " quarters.")),
    )  # fmt: skip
    told = words(
        who or "In quarter 0, ", "productivity is ", _off(shock), f" its steady state{' in quarter 0' if name else ''}, output is ", _gap(of, y), f" {rest}, and employment is ", _gap(of, work), f" {rest}.", fades
    )
    calm = words(who, "there is no shock" if name else "There is no shock", ", so productivity, output, and employment do not change." if rest != "its steady state" else ", so productivity, output, and employment stay in their steady state.")
    return if_positive(calc("-", size(shock), 1e-9), told, calm)


def _off(part: object) -> dict:
    """3 percent above, or 3 percent below"""
    percent = calc("*", size(part), 100)
    return words(if_positive(calc("-", percent, 0.05), tenth(percent), percent), if_positive(part, " percent above", " percent below"))


def _gap(of, letter: str) -> dict:
    """A variable of quarter 0, compared with its value without the shock."""
    gap = calc("-", calc("/", of(letter), of(letter, at=CALM)), 1)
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


def dsge(A: float = 1, rho: float = 0.958, K: float = 1, tau: float | None = None, l: float = 0.9, c: float = 0.6, W_bar: float | None = None, P: float | None = None, name: str = "Islandia") -> DSGE:  # noqa: E741
    """A simple DSGE model, Chapter 15: the labor market, a productivity shock that fades, and a sticky wage.

    pm.dsge().plot()                                 labor demand, labor supply, and the equilibrium
    pm.dsge().change(A=0.9).plot()                   a negative productivity shock
    pm.dsge().change(tau=0.1).plot()                 a sales tax
    pm.dsge(W_bar=0.75).change(P=1.05).plot()        a higher price level with a sticky wage
    pm.dsge(A=0.97).plot("impulse response")         the shock over 40 quarters

    A: total factor productivity in quarter 0. In the steady state, it is 1.
    rho: persistence of the productivity shock, the share that is left after one quarter
    K: capital
    tau: tax rate on sales, such as 0.1 for 10 percent. Without it, there is no tax.
    l: willingness of households to work
    c: consumption, which the model takes as given
    W_bar: sticky nominal wage. Without it, the wage is flexible.
    P: price level. It matters only with a sticky wage, and the real wage is then W_bar / P.
    name: the name of the economy

    The graphs are "diagram" and "impulse response".
    """
    if W_bar is not None and P is None:
        P = 1
    if P is not None and W_bar is None:
        raise ValueError("The price level matters only with a sticky nominal wage, so give both, for example pm.dsge(W_bar=0.75, P=1.05).")
    return DSGE.make(name, **{"A": A, "ρ": rho, "K": K, "τ": tau, "ℓ": l, "c": c, "W_bar": W_bar, "P": P})


__all__ = ["DSGE", "dsge"]
