"""The labor market of Chapter 7: demand and supply, an income tax, a rigid wage, and the bathtub model of unemployment."""

from __future__ import annotations

import math
from copy import copy

from pymacro102._draw import Drawing, Pair
from pymacro102._facts import Real, Usual, refuse, yours
from pymacro102._live import CLOCK, Graph, calc, if_positive, level, words
from pymacro102._look import BLUE, GAP, INK, axis
from pymacro102._say import first_of, goes, hundredth, is_at, tenth
from pymacro102._steps import Steps, both, change, differ, instead, moves, neither, one_by_one, points, size, together
from pymacro102._steps import goes as from_to
from pymacro102.models._make import Book, bar, dated
from pymacro102.models.diagram import AGAIN, HELD, ORDER, Line, cross, path_steps, window
from pymacro102.models.yearsdata import employment_graph, unemployment_graph

CAUSES = {
    "a_d": ("Firms value each worker more", "Firms value each worker less"),
    "b_d": ("The value of an additional worker falls faster", "The value of an additional worker falls more slowly"),
    "a_s": ("People ask for a higher wage before they work", "People accept a lower wage before they work"),
    "b_s": ("Each additional worker asks for a larger rise of the wage", "Each additional worker asks for a smaller rise of the wage"),
    "τ": ("The tax on labor income rises, so workers need a higher wage from the firm to take home the same amount", "The tax on labor income falls, so workers take home the same amount at a lower wage from the firm"),
}  # fmt: skip


def people(x: object, one: str, more: str) -> object:
    """1 person finds no job, 2.5 people find no job"""
    return if_positive(is_at(tenth(x), 1), f"1 person {one}", words(tenth(x), f" people {more}"))


def of_100(x: object, one: str, more: str) -> object:
    """Of 100 people: nobody loses a job, 1 loses a job, 0.9 lose a job"""
    x = hundredth(x)
    return first_of((is_at(x, 0), f"nobody {one}"), (is_at(x, 1), f"1 {one}"), otherwise=words(x, f" {more}"))


class LaborMarket(Book):
    """Labor demand and labor supply. The wage makes the two equal, when it can move."""

    keywords = ("a_d", "b_d", "a_s", "b_s", "τ", "w_bar")
    arguments = {"τ": "tau"}
    optional = {"τ": 0.0, "w_bar": 0.0}
    example = "w* = a_d − b_d L*"
    positive = ("a_d", "b_d", "b_s")
    limits = {
        "a_s": (0, None, "It is the lowest wage at which anybody works, so it is zero or more."),
        "τ": (0, 0.9, "It is a share of the wage, so 25 percent is tau=0.25, and it stops at 0.9."),
        "w_bar": (0, None, "It is a wage, so it is zero or more."),
    }
    meaning = {
        "a_d": "intercept of labor demand",
        "b_d": "slope of labor demand",
        "a_s": "intercept of labor supply",
        "b_s": "slope of labor supply",
        "τ": "tax rate on labor income",
        "w_bar": "rigid wage",
        "L*": "employment in equilibrium",
        "w*": "wage in equilibrium",
        "w_net": "wage that workers keep after the tax",
        "wedge": "tax wedge",
        "w_0": "wage without the tax",
        "by_firms": "what firms pay more for a worker because of the tax",
        "by_workers": "what a worker keeps less because of the tax",
        "revenue": "tax revenue",
        "w": "wage that firms pay",
        "L": "employment",
        "N": "people who want to work at this wage",
        "U": "people who want a job and find none",
    }
    shown = {
        "a_d": bar("a", "d"), "b_d": bar("b", "d"), "a_s": bar("a", "s"), "b_s": bar("b", "s"), "τ": bar("τ"), "w_bar": bar("w"),
        "w_net": (r"w_{\text{net}}", "w<sub>net</sub>"), "wedge": (r"\text{wedge}", "wedge"), "w_0": ("w_0", "w<sub>0</sub>"),
        "by_firms": (r"\text{by firms}", "by firms"), "by_workers": (r"\text{by workers}", "by workers"), "revenue": (r"\text{revenue}", "revenue"),
    }  # fmt: skip
    axes = (("a_d", "L*"), ("a_d", "w*"), ("a_s", "L*"), ("a_s", "w*"), ("τ", "L*"), ("τ", "w_net"), ("τ", "w*"), ("τ", "revenue"), ("w_bar", "L"), ("w_bar", "U"), ("a_d", "U"))
    reach = {"a_d": (55.0, 160.0), "b_d": (0.3, 3.0), "a_s": (0.0, 40.0), "b_s": (0.2, 3.0), "τ": (0.0, 0.6), "w_bar": (0.0, 90.0)}
    axis_names = {"revenue": "Tax revenue"}
    graphs = {"diagram": "_draw_diagram", "tax": "_draw_tax", "tax revenue": "_draw_revenue", "data": "_draw_data"}
    worlds = ("data",)
    main = "L*"
    shape = "line"

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        rows = ["L* = (a_d − a_s) / (b_d + b_s)", "w* = a_d − b_d L*"]
        if "τ" in letters:
            rows = ["L* = ((1 − τ) a_d − a_s) / ((1 − τ) b_d + b_s)", "w* = a_d − b_d L*"]
        paid = "w" if "w_bar" in letters else "w*"
        if "w_bar" in letters:
            keeps = "(1 − τ) w" if "τ" in letters else "w"
            rows += ["w = max(w*, w_bar)", "L = max(0, (a_d − w) / b_d)", f"N = ({keeps} − a_s) / b_s", "U = N − L"]
        if "τ" in letters:
            free = "a_d − b_d (a_d − a_s) / (b_d + b_s)"
            free, work = (f"max({free}, w_bar)", "L") if "w_bar" in letters else (free, "L*")
            rows += [f"w_net = (1 − τ) {paid}", f"wedge = τ {paid}", f"w_0 = {free}", f"by_firms = {paid} − w_0", "by_workers = w_0 − w_net", f"revenue = wedge × max(0, {work})"]
        return rows

    def _solve(self) -> None:
        super()._solve()
        if self._values.get("L*", 1) <= 0:
            raise ValueError("With these numbers, no wage brings firms and workers together: people ask for more than firms can pay. Choose a higher a_d or a lower a_s.")

    def _usual(self, table) -> str | None:
        """With a rigid wage, L* is only the employment that a flexible wage would give."""
        return "L" if "L" in table else super()._usual(table)

    def _with_sliders(self, top: float = 0.6, share: float = 0.7) -> LaborMarket:
        """A copy for one graph. All its sliders together leave a wage at which somebody works: (1 − τ) a_d stays above a_s."""
        made = copy(self)
        both = [self._numbers, *([self._before._numbers] if self._before is not None else [])]
        a_d, a_s, tax = min(n["a_d"] for n in both), max(n["a_s"] for n in both), max(n.get("τ", 0) for n in both)
        if (1 - tax) * a_d <= 1.05 * a_s:  # the economy before and the one of now are too far apart for this
            return made
        most = tax
        if "τ" in self._numbers:
            most = max(tax, min(top, int(100 * share * (1 - a_s / a_d)) / 100))
        high = max(a_s, min(20 if most else 40, int(0.5 * (1 - most) * a_d)))
        low = min(a_d, max(math.ceil(1.05 * high / (1 - most)), min(55, int(0.6 * a_d))))
        why = "Then no wage brings firms and workers together: people ask for more than firms can pay."
        made.reach = type(self).reach | {"a_d": (low, 160.0), "a_s": (0.0, high), "τ": (0.0, most)}
        made.limits = type(self).limits | {"a_d": (low, None, why), "a_s": (0, high, why), "τ": (0, most, why)}
        return made

    def _demand(self, d: Drawing) -> Line:
        old = d.start("w*")
        nobody = words("At the old wage of ", old, ", no firm wants a worker now, because this wage is not below the value of the first worker. ", tenth(d.start("L*")), " people want to work, so the wage falls.")
        return Line(
            "labor demand", "a_d − b_d L", BLUE, {i: CAUSES[i] for i in ("a_d", "b_d")},
            ("The higher wage makes workers more expensive, so firms employ fewer of them.", "The lower wage makes workers cheaper, so firms employ more of them."),
            lambda here: if_positive(calc("-", here, 0.05), words("At the old wage of ", old, ", firms want ", tenth(here), " workers now, but ", tenth(d.start("L*")), " people want to work. ", if_positive(calc("-", here, d.start("L*")), "Firms look for more workers than they find, so the wage rises.", "More people look for a job than firms need, so the wage falls.")), nobody),
            side=-1,
        )  # fmt: skip

    def _supply(self, d: Drawing) -> Line:
        old = d.start("w*")
        nobody = words("At the old wage of ", old, ", nobody wants to work now. Firms look for ", tenth(d.start("L*")), " workers and find none, so the wage rises.")
        return Line(
            "labor supply", "(a_s + b_s L) / (1 − τ)" if "τ" in d.now_numbers else "a_s + b_s L", INK, {i: CAUSES[i] for i in ("a_s", "b_s", "τ")},
            ("The higher wage brings more people to work.", "At the lower wage, fewer people want to work."),
            lambda here: if_positive(calc("-", here, 0.05), words("At the old wage of ", old, ", ", people(here, "wants", "want"), " to work now, but firms want ", tenth(d.start("L*")), " workers. ", if_positive(calc("-", d.start("L*"), here), "Firms look for more workers than they find, so the wage rises.", "More people look for a job than firms need, so the wage falls.")), nobody),
            falls=False,
        )  # fmt: skip

    def _box(self, d: Drawing) -> tuple:
        right = window(d, "L*", 2 * d.number("L*"), *(["N"] if "N" in d.names else []), room=1.3)
        top = window(d, "w*", 1.95 * d.number("w*"), *(["w"] if "w" in d.names else []), room=1.3)
        return (0, right), (0, top)

    def _draw_diagram(self) -> Graph:
        """The labor market: Figures 7.3 to 7.6."""
        d = Drawing(self._with_sliders())
        lines = [self._demand(d), self._supply(d)]
        rigid = "w_bar" in d.now_numbers
        titles = ("Employment, L", "Wage that firms pay, w" if "τ" in d.now_numbers else "Wage, w")
        names = ("employment", "the wage that firms pay" if "τ" in d.now_numbers else "the wage")
        box = self._box(d)
        pairs = cross(d, "L" if rigid else "L*", "w" if rigid else "w*", lines, box, names, titles=titles, on=("L", "w"), steps=not rigid)
        letters = [i for i in self.keywords if i in d.now_numbers]
        somebody = calc("-", d.now("L*"), 1e-9)
        tell = [if_positive(somebody, words(goes(d, "employment", d.now("L" if rigid else "L*"), d.start("L" if rigid else "L*")), ", and ", goes(d, "the wage that firms pay" if "τ" in d.now_numbers else "the wage", d.now("w" if rigid else "w*"), d.start("w" if rigid else "w*"))), "?")]
        notes = []
        if "τ" in d.now_numbers:
            self._wedge(d, box, "w" if rigid else "w*", "L" if rigid else "L*")
            work = d.now("L" if rigid else "L*")
            notes.append({"moved": ["τ"], "text": if_positive(calc("least", calc("-", work, 1e-9), calc("-", d.now("τ"), 1e-9)), words("Workers keep ", tenth(d.now("w_net")), " of the wage of ", tenth(d.now("w" if rigid else "w*")), ". The difference, ", tenth(d.now("wedge")), ", is the tax wedge. ", self._who_pays(d)), "")})
        if rigid:
            self._rigid(d, box)
            rigid_steps(d, lines, pairs, box)
            d.moves[1]["text"] = self._off_supply(d, pairs[1], box, d.moves[1]["text"])
            none = d.now("U")
            notes.append({"moved": letters, "text": if_positive(calc("-", none, 1e-6), words("The wage cannot fall below ", d.now("w_bar"), ". ", if_positive(calc("-", d.now("L"), 1e-9), "", "At this wage, no firm wants a worker. "), "So ", people(none, "wants a job at this wage and finds none.", "want a job at this wage and find none.")), "The rigid wage does not bind, so everybody who wants a job at this wage has one.")})
        d.steps["able"] = somebody
        still = "Which slider moves employment and the wage in the same direction, and which one moves them in opposite directions?"
        if rigid:
            still = "Now lower a_d, the value of a worker. How many people lose their job, and how many would lose it if the wage could fall?"
        return d.finish(
            words("The labor market of ", d.place()), d.story([], letters, still, notes, None, tell), d.sliders(letters),
            [*d.equation("L*"), *d.equation("w*"), *(d.equation("U") if rigid else [])],
            f"labor demand: w = {self._bar(d, 'a_d − b_d L')} &nbsp; and &nbsp; labor supply: {'(1 − τ̄) w' if 'τ' in d.now_numbers else 'w'} = {self._bar(d, 'a_s + b_s L')}",
        )  # fmt: skip

    def _bar(self, d: Drawing, source: str) -> str:
        from pymacro102 import _equations as eq

        names = {*d.names, "L", "w"}
        return eq.write(eq.Reader(eq.split(source.translate(eq.TYPED), ""), names, "").whole(), "html", None, self.shown)

    def _off_supply(self, d: Drawing, supply: Pair, box: tuple, text: object) -> object:
        """While the rigid wage binds, the number of jobs comes from demand alone, so the point is not on the supply line."""
        stuck, was_stuck = (calc("-", f("U"), 1e-6) for f in (d.now, d.start))
        off = words("the line does not move. The rigid wage binds, so employment is not on this line: at a wage of ", d.now("w"), ", ", people(d.now("N"), "wants to work.", "want to work."))
        before = "the line does not move. Before the change, the rigid wage was binding, and employment was not on this line. Now it is."
        return if_positive(supply.did(d.start("L"), box[0][1])["moves"], text, if_positive(stuck, off, if_positive(was_stuck, before, text)))

    def _wedge(self, d: Drawing, box: tuple, paid: str, work: str) -> None:
        """The tax for each worker: from the wage that firms pay down to the wage that workers keep."""
        there = if_positive(calc("-", d.now("τ"), 1e-9), True, False)
        firms_pay, keeps, before = d.now(paid), d.now("w_net"), d.now("w_0")
        with d.part("wedge"):
            seen = if_positive(calc("least", calc("-", d.now("τ"), 1e-9), calc("-", d.now(work), 1e-9)), True, False)
            corners = {"x": [0, d.now(work), d.now(work), 0, 0], "y": [firms_pay, firms_pay, keeps, keeps, firms_pay]}
            d.data.append({"type": "scatter", "mode": "lines", **corners, "fill": "toself", "fillcolor": "rgba(130,110,0,0.13)", "line": {"width": 0}, "hoverinfo": "skip", "visible": seen})
            d.line([0, d.now(work)], [before] * 2, GAP, "wage without the tax: %{y:.3~g}", width=1.4, dash="dot", visible=seen)
            d.note(0, calc("*", calc("+", keeps, firms_pay), 0.5), if_positive(calc("least", calc("-", d.now("τ"), 1e-9), calc("-", d.now(work), 1e-9)), words("tax revenue ", tenth(d.now("revenue"))), ""), GAP, xanchor="left", xshift=6)
            d.line(d.sweep("L", 0, box[0][1], "L"), d.sweep("L", 0, box[0][1], "a_s + b_s L"), INK, "labor supply against the wage that workers keep<br>L = %{x:.3~g}<br>wage = %{y:.3~g}", width=1.6, dash="dot", visible=there)  # fmt: skip
            d.line([d.now(work)] * 2, [d.now("w_net"), d.now(paid)], GAP, words("tax wedge: ", d.now("wedge")), width=6, visible=there)
            text = if_positive(calc("-", d.now("τ"), 1e-9), words("tax wedge ", tenth(d.now("wedge"))), "")
            d.note(d.now(work), calc("*", calc("+", d.now("w_net"), d.now(paid)), 0.5), text, GAP, xanchor="right", xshift=-8)

    def _who_pays(self, d: Drawing) -> dict:
        """Who bears the tax, compared with the same market without it, and what the government gets."""
        firms, workers = d.now("by_firms"), d.now("by_workers")
        more = if_positive(calc("-", firms, 0.05), words("firms pay ", tenth(firms), " more"), "firms pay the same wage")
        return words("Compared with a market without the tax, ", more, ", and workers keep ", tenth(workers), " less. The tax revenue is ", tenth(d.now("revenue")), ".")

    def _rigid(self, d: Drawing, box: tuple) -> None:
        """The rigid wage, and the people without a job at this wage."""
        none = calc("-", d.now("U"), 1e-6)
        right = box[0][1]
        with d.part("floor"):
            d.old([0, right], [d.start("w_bar")] * 2, [d.now("w_bar")] * 2, GAP)
            d.line([0, right], [d.now("w_bar")] * 2, GAP, "rigid wage: %{y:.3~g}", width=1.8)
            d.note(right, d.now("w_bar"), "rigid wage", GAP, xanchor="right", yanchor="bottom", yshift=2)
        with d.part("jobless"):
            d.line([d.now("L"), d.now("N")], [d.now("w")] * 2, GAP, words("without a job: ", tenth(d.now("U"))), width=6, visible=if_positive(none, True, False))
            d.note(calc("*", calc("+", d.now("L"), d.now("N")), 0.5), d.now("w"), if_positive(none, words(tenth(d.now("U")), " without a job"), ""), GAP, yanchor="top", yshift=-8)

    def _draw_tax(self) -> Graph:
        """Employment for every tax rate, equation (4)."""
        d = Drawing(self._with({"τ"})._with_sliders())
        if "w_bar" in d.now_numbers:
            return self._draw_tax_with_rigid_wage(d)
        return d.curve("τ", "L*", ends=(0, 0.85), height=[0, level(1.6 * d.number("L*"), calc("*", d.now("L*"), 1.2))], reasons={
            "τ": ("The tax on labor income rises", "The tax on labor income falls", "Workers keep less of the wage, so fewer people work.", "Workers keep more of the wage, so more people work."),
            **{i: (*CAUSES[i], "") for i in ("a_d", "b_d", "a_s", "b_s")},
        }, title=words("Employment and the tax rate in ", d.place()))  # fmt: skip


    def _draw_revenue(self) -> Graph:
        """The tax revenue for every tax rate. It is not in the book: a higher tax takes more from each worker, and fewer people work."""
        d = Drawing(self._with({"τ"})._with_sliders(0.8, 0.9))
        rigid = "w_bar" in d.now_numbers
        ends, n = (0, 0.9), 180
        best = None
        for _ in range(2):  # the second look is between the two neighbors of the best tax rate of the first one
            around = ends if best is None else (calc("most", 0, calc("-", best, 0.005)), calc("least", 0.9, calc("+", best, 0.005)))
            rates, found = d.sweep("τ", *around, "τ", n), d.sweep("τ", *around, "revenue", n)
            peak = calc("max", found)
            best = calc("/", calc("sum", calc("*", rates, calc("-", 1, calc("above", peak, found)))), calc("sum", calc("-", 1, calc("above", peak, found))))
        # no diamond when nobody works at any tax rate, or when the revenue still rises at the end of the picture
        inside = both(peak, calc("-", ends[1] - 0.001, best))
        spot = calc("/", best, calc("above", inside, 0))
        d.line([spot, spot], [0, peak], GAP, "", width=1.6, dash="dot")
        d.dot(spot, peak, color=GAP, hover=words("highest revenue: ", tenth(peak), "<br>τ = ", hundredth(best)), symbol="diamond")
        d.note(best, 0, if_positive(inside, words("highest revenue at τ = ", hundredth(best)), ""), GAP, yanchor="bottom", xanchor="right", xshift=-5, yshift=3)
        fewer = calc("-", d.now("L", at={"τ": d.start("τ")}), d.now("L")) if rigid else 0  # while the rigid wage binds, the tax does not change employment
        made = d.curve("τ", "revenue", ends=ends, height=[0, level(1.3 * d.value_of(calc("max", d.sweep("τ", *ends, "revenue", n, start=True))), calc("*", peak, 1.2))], reasons={
            "τ": ("The tax on labor income rises", "The tax on labor income falls", *((words("The government takes more from each worker", if_positive(fewer, ", but fewer people work.", ".")), words("The government takes less from each worker", if_positive(calc("*", fewer, -1), ", but more people work.", "."))) if rigid else ("The government takes more from each worker, but fewer people work.", "The government takes less from each worker, but more people work."))),
            **{i: (*CAUSES[i], "") for i in ("a_d", "b_d", "a_s", "b_s")}, "w_bar": ("The rigid wage is higher", "The rigid wage is lower", ""),
        }, title=words("Tax revenue and the tax rate in ", d.place()), still="Raise tau step by step. Does a higher tax rate always bring more revenue?")  # fmt: skip
        side = first_of(
            (calc("-", 0.005, size(calc("-", d.now("τ"), best))), "Here the revenue is at its highest."),
            (calc("-", best, d.now("τ")), "Here a higher tax rate brings more revenue."),
            otherwise="Here a higher tax rate brings less revenue, because employment falls so much.",
        )  # fmt: skip
        made._picture.story["notes"] = [*made._picture.story["notes"], {"moved": [i for i in self.keywords if i in d.now_numbers], "text": first_of(
            (calc("-", 1e-9, peak), "No firm wants a worker here, so there is no tax revenue at any tax rate."),
            (calc("-", best, ends[1] - 0.001), "Here the revenue rises up to the highest tax rate of this graph, 90 percent."),
            otherwise=words(side, " The highest revenue is ", tenth(peak), ", at a tax rate of about ", tenth(calc("*", best, 100)), " percent."),
        )}]
        made._picture.source = "This graph is not in the book. The revenue is the tax wedge times employment. The model leaves out what the government does with the money." + (" While the rigid wage binds, firms decide how many people work." if rigid else "")
        return made

    def _draw_tax_with_rigid_wage(self, d: Drawing) -> Graph:
        """While the rigid wage binds, firms decide how many people work, and the tax changes only how many want to."""
        made = d.curve("τ", "L", ends=(0, 0.85), height=[0, level(1.6 * d.number("L*"), calc("*", calc("most", d.now("L"), d.now("L*")), 1.2))], still="Raise the tax rate step by step. Is there a part of the line where employment stays the same?", title=words("Employment and the tax rate in ", d.place()))
        stuck, w0, w1 = calc("-", d.now("U"), 1e-6), d.start("w"), d.now("w")
        about = if_positive(stuck, words("The rigid wage of ", d.now("w_bar"), " binds at this tax rate, so firms decide how many people work. A small change of the tax does not change employment. It changes the number of people who want to work."), "The rigid wage does not bind at this tax rate, so employment is lower when the tax is higher.")
        made._picture.story["notes"] = [{"moved": list(d.now_numbers), "text": about}]
        result = words("At τ = ", d.now("τ"), ", ", from_to("employment", tenth(d.start("L")), tenth(d.now("L"))), ".")
        pays = if_positive(differ(w1, w0), words(" The wage that firms pay ", if_positive(calc("-", w1, w0), "rises", "falls"), " from ", w0, " to ", w1, "."), "")
        same = moves(d, "τ", " The rigid wage binds, so firms pay the same wage and employ the same number of people. Workers keep less of the wage, so fewer of them want to work.", " The rigid wage binds, so firms pay the same wage and employ the same number of people. Workers keep more of the wage, so more of them want to work.")
        rounds = [(["τ"], [("along", "Movement along the line", words(moves(d, "τ", "The tax on labor income rises: ", "The tax on labor income falls: "), change(d, "τ"), ". τ is on the axis, so the line stays, and the point moves along it. ", result, if_positive(differ(w1, w0), pays, same)))])]
        far = calc("max", calc("size", calc("-", d.sweep("τ", 0, 0.85, "L", 60), d.sweep("τ", 0, 0.85, "L", 60, start=True))))
        for i, (up, down) in (CAUSES | {"w_bar": ("The rigid wage is higher", "The rigid wage is lower")}).items():
            if i == "τ":
                continue
            why = words(moves(d, i, words(up, ": "), words(down, ": ")), change(d, i), ". ")
            rounds.append(([i], [
                ("plain", "Another line", words(why, f"{i} is not on the axes, so this is not a movement along the line. The line itself is different now. ", result, pays), calc("-", far, 1e-6)),
                ("plain", "The line stays", words(why, "This does not change employment at any tax rate in the picture."), calc("-", 1e-6, far)),
            ]))  # fmt: skip
        begin = words("At τ = ", d.now("τ"), ", employment is ", tenth(d.now("L")), ". ", if_positive(stuck, words("The rigid wage of ", d.now("w_bar"), " binds. On the flat part of the line, the tax does not change employment."), "The rigid wage does not bind at this tax rate."))
        one_by_one(d, begin, rounds, words("Together, ", from_to("employment", tenth(d.start("L")), tenth(d.now("L"))), "."), able=calc("-", d.now("L*"), 1e-9), free=("τ", "L"))
        made._picture.steps = d.steps
        return made

    def _draw_data(self, country: str = "Bolivia") -> Graph:
        """The employment rate of a real country over the years. The numbers of the model stay the ones of the book."""
        return employment_graph(country)


def rigid_steps(d: Drawing, lines: list[Line], pairs: list, box: tuple) -> None:
    """The steps when the wage cannot fall below the rigid wage."""
    w0, w1, l0, l1 = d.start("w"), d.now("w"), d.start("L"), d.now("L")
    stuck = calc("-", d.now("U"), 1e-6)
    was_stuck = calc("-", d.start("U"), 1e-6)
    s = Steps(d, ("w", "L"))
    hide = ("was", "point", "jobless", "guides", "wedge")
    s.start("Start", words(if_positive(was_stuck, words("The rigid wage of ", w0, " is above the wage at which the lines cross. Firms employ ", tenth(l0), " workers, and ", people(d.start("U"), "wants a job and finds none.", "want a job and find none.")), words("Labor demand and labor supply cross at a wage of ", w0, " and an employment of ", tenth(l0), ". Everybody who wants a job at this wage has one.")), ORDER))  # fmt: skip
    jobs = from_to("employment", tenth(l0), tenth(l1))
    others = d.now(f"({'(1 − τ) w' if 'τ' in d.now_numbers else 'w'} − a_s) / b_s", at={"w": w0})  # they want to work at the old wage
    ends = words(
        if_positive(stuck, words("The market does not clear, and ", jobs, ". At the wage of ", w1, ", ", people(d.now("N"), "wants", "want"), " to work, so ", people(d.now("U"), "finds no job.", "find no job.")), words("The market clears at a wage of ", w1, ": ", jobs, ". Everybody who wants a job at this wage has one.")),
    )  # fmt: skip
    for k, (line, pair) in enumerate(zip(lines, pairs, strict=True)):
        other = lines[1 - k]
        for letter in line.causes:
            if letter not in d.now_numbers:
                continue
            s.round([letter])
            up, down = line.causes[letter]
            reason = words(moves(d, letter, words(up, ": ", change(d, letter), ". "), words(down, ": ", change(d, letter), ". ")))
            did = pair.did(l0, box[0][1])
            right = ("to the right", "to the left") if line.falls else ("to the left", "to the right")
            s.step("shift", f"Shift of the {line.word}", words(reason, f"The whole {line.word} shifts ", if_positive(did["jump"], *right), f". The {other.word} stays."), neither(did["turns"]), again=AGAIN, **HELD)  # fmt: skip
            s.step("turn", f"Turn of the {line.word}", words(reason, f"The whole {line.word} turns and ", did["tilts"], f". The {other.word} stays."), did["turns"], again=AGAIN, **HELD)  # fmt: skip
            with s.drawn():
                s.arrow([l0, l1], [w0, w1], "along", width=5)
            s.step("along", f"Movement along the {other.word}", words(if_positive(calc("-", w1, w0), *other.along)), both(neither(stuck), neither(was_stuck), differ(w1, w0)), **HELD)  # fmt: skip
            s.step("gap", "The rigid wage does not bind any more", words("At the old wage of ", w0, ", firms now want ", tenth(d.now("(a_d − w) / b_d", at={"w": w0})), " workers, but ", if_positive(calc("-", others, 0.05), words("only ", people(others, "wants", "want")), "nobody wants"), " to work. Firms look for more workers than they find, so the wage rises above the rigid wage."), both(was_stuck, neither(stuck), calc("-", w1, calc("+", w0, 1e-6))), hide=("was",))  # fmt: skip
            s.step("gap", "The rigid wage binds", words("The new lines cross at a wage of ", tenth(d.now("w*")), ", but the wage cannot fall below ", w1, ". Firms choose employment from their demand at this wage. With a flexible wage, employment would be ", tenth(d.now("L*")), ". With the rigid wage, it is ", tenth(l1), "."), stuck, hide=("was",))  # fmt: skip
            s.step("end", if_positive(stuck, "Unemployment", "New equilibrium"), ends)
    s.round(["w_bar"])
    told = moves(d, "w_bar", words("The rigid wage is higher: ", change(d, "w_bar"), ". "), words("The rigid wage is lower: ", change(d, "w_bar"), ". "))  # fmt: skip
    with s.drawn():
        s.arrow([l0, l1], [w0, w1], "along", width=5)
    s.step("along", "Movement along labor demand", words(told, "The wage is on the axis, so neither line shifts. ", if_positive(differ(l1, l0), "", "At both wages, no firm wants a worker."), if_positive(neither(differ(l1, l0)), "", if_positive(calc("-", w1, w0), "Workers are more expensive, so firms move along their demand and employ fewer of them.", "Workers are cheaper, so firms move along their demand and employ more of them."))), differ(w1, w0), hide=hide, again=AGAIN)  # fmt: skip
    s.step("end", if_positive(stuck, "Unemployment", "New equilibrium"), ends, differ(w1, w0))
    s.step("plain", "Nothing changes", words(told, "The rigid wage is not above the wage of the market, so it does not bind."), neither(differ(w1, w0)), again=AGAIN)
    together(s, d, [*(i for line in lines for i in line.causes), "w_bar"], jobs, ", and ", from_to("the wage", w0, w1))
    s.finish()


def labor_market(
    a_d: float = 100, b_d: float = 1, a_s: float = 10, b_s: float = 1, tau: float | None = None, w_bar: float | None = None, name: str = "Islandia"
) -> LaborMarket:
    """The labor market of Chapter 7: labor demand w = a_d − b_d L and labor supply w = a_s + b_s L.

    pm.labor_market().plot()                                  demand, supply, and the equilibrium
    pm.labor_market().change(tau=0.25).plot()                 a tax on labor income, and the tax wedge
    pm.labor_market().change(a_d=80).plot(steps=True)         a fall in labor demand, step by step
    pm.labor_market(w_bar=55).change(a_d=80).plot()           the same fall when the wage cannot fall
    pm.labor_market().plot("tax")                             employment for every tax rate
    pm.labor_market().plot("tax revenue")                     the revenue for every tax rate, and its highest value
    pm.labor_market(w_bar=65).plot("tax")                     the same when the wage cannot fall
    pm.labor_market().plot("data", country="Japan")           real data: the share of people with a job, 1991 to 2025

    a_d: intercept of labor demand, the value of the first worker for a firm
    b_d: slope of labor demand, the fall of this value with each additional worker
    a_s: intercept of labor supply, the lowest wage at which anybody works
    b_s: slope of labor supply, the rise of the wage that each additional worker asks for
    tau: tax rate on labor income, such as 0.25 for 25 percent. Without it, there is no tax.
    w_bar: rigid wage. The wage cannot fall below it. Without it, the wage is flexible.
    name: the name of the economy

    With true data: no data measure the lines of demand and supply, so country= belongs to plot("data") and not to this function.

    The graphs are "diagram", "tax", "tax revenue", and "data". With a tax, the table also shows who bears it: by_firms and by_workers.
    """
    return LaborMarket.make(name, a_d=a_d, b_d=b_d, a_s=a_s, b_s=b_s, τ=tau, w_bar=w_bar)


# The bathtub model --------------------------------------------------------------------------------


class Bathtub(Book):
    """Unemployment, month by month: workers lose jobs, and the unemployed find jobs. Shares are fractions of the labor force."""

    function = "bathtub"
    keywords = ("s", "f", "u")
    called = "bathtub"
    real_letters = ("u",)
    arguments = {"u": "u0"}
    also = {"u0": "u", "u_0": "u"}
    example = "Δu = s (1 − u) − f u"
    limits = {
        "s": (0, 1, "It is the share of the employed who lose their job in one month, so 1 percent is s=0.01."),
        "f": (0, 1, "It is the share of the unemployed who find a job in one month, so 20 percent is f=0.2."),
        "u": (0, 1, "It is a share of the labor force, so 10 percent is u0=0.1."),
    }
    positive = ("s", "f")
    meaning = {
        "s": "job separation rate",
        "f": "job finding rate",
        "u": "unemployment rate",
        "inflow": "inflow into unemployment",
        "outflow": "outflow from unemployment",
        "Δu": "change in the unemployment rate until the next month",
        "u*": "natural rate of unemployment",
    }
    shown = {
        "s": bar("s"), "f": bar("f"), "u": dated("u"), "Δu": (r"\Delta u_{t+1}", "Δu<sub>t+1</sub>"),
        "inflow": (r"\text{inflow}_t", "inflow<sub>t</sub>"), "outflow": (r"\text{outflow}_t", "outflow<sub>t</sub>"),
    }  # fmt: skip
    starts = {"u": ("u_0", "u<sub>0</sub>")}
    rows = ["inflow = s (1 − u)", "outflow = f u", "Δu = inflow − outflow", "u* = s / (s + f)"]
    axes = (("s", "u*"), ("f", "u*"), ("u", "Δu"), ("u", "inflow"), ("u", "outflow"))
    reach = {"s": (0.002, 0.04), "f": (0.05, 0.6), "u": (0.0, 0.25)}
    graphs = {"flows": "_draw_flows", "path": "_draw_path", "natural rate": "_draw_natural"}
    path_graph = "path"
    main = "u"
    time = "month"
    years = 24
    when = "steady state"

    def _draw_flows(self) -> Graph:
        """Inflow and outflow at every unemployment rate, beside the path of unemployment."""
        d = Drawing(self, year=0)
        letters = ["s", "f", "u"]
        d.shift, d.timed, d.brief = [*letters, "equation"], True, True
        rest, was = d.now("100 u*"), d.start("100 u*")
        high = level(max(12, 2.2 * d.value_of(was), 1.3 * 100 * d.start_numbers["u"]), calc("*", calc("most", rest, d.now("100 u")), 1.15))
        tall = level(2.6 * max(d.value_of(d.start("100 inflow")), d.value_of(d.start("100 outflow"))), calc("*", calc("most", d.now("100 inflow"), d.now("100 outflow")), 1.2))
        gain, loss = "100 s (1 − u)", "100 f u"
        at = {"year": CLOCK}
        ends, pairs = (0, calc("/", high, 100)), []
        for source, color, name in ((gain, INK, "inflow"), (loss, BLUE, "outflow")):
            made = d.pair("", source, source, "u", ends, tall, color, name, "", pivot=0, rides=False)
            for i in (-1, -2):  # the axis shows percent, and the model counts shares
                d.data[i]["x"] = {**d.data[i]["x"], "of": d.tree("100 u", ("u",))}
                d.data[i]["hovertemplate"] = f"u = %{{x:.3~g}} percent<br>{name}: %{{y:.3~g}} of 100 people<extra></extra>"
                d.data[i].pop("hoverinfo", None)
            pairs.append(made)
        with d.part("tags"):
            for source, color, name in ((gain, INK, "inflow"), (loss, BLUE, "outflow")):
                spot = 0.97 if color == INK else 0.8
                here = calc("/", calc("*", high, spot), 100)
                where = calc("least", d.now(source, at={"u": here}), calc("*", tall, 0.9))
                d.note(if_positive(calc("-", d.now(source, at={"u": here}), calc("*", tall, 0.9)), calc("*", calc("/", calc("*", tall, 0.9), d.now("f")), 0.97), calc("*", high, spot)), where, name, color, xanchor="right", yanchor="bottom", yshift=4)
        with d.part("was"):
            d.old_dot(was, d.start(gain, at={"u": d.start("u*")}), (rest, d.now(gain, at={"u": d.now("u*")})), symbol="square", hover=words("natural rate: u* = ", hundredth(was), " percent"))
        with d.part("rest"):
            d.line([rest] * 2, [0, d.now(gain, at={"u": d.now("u*")})], INK, width=1.4, dash="dot")
            d.mark(rest, d.now(gain, at={"u": d.now("u*")}), hover=words("natural rate<br>u* = ", hundredth(rest), " percent"))
            d.note(rest, 0, words("u* = ", tenth(rest)), INK, yanchor="bottom", yshift=3, xanchor="left", xshift=4)
        u = d.now("100 u", **at)
        with d.part("gap"):
            d.line([u, u], [d.now(loss, **at), d.now(gain, **at)], GAP, words("change in one month: ", if_positive(calc("*", d.now("100 Δu", **at), -1), "−", ""), points(hundredth(size(d.now("100 Δu", **at))))), width=6)
        with d.part("point"):
            d.dot(u, d.now(gain, **at), hover=words("month ", CLOCK, "<br>u = ", hundredth(u), " percent"))
        d.layout["xaxis"] = axis("Unemployment rate, u (percent)", range=[0, high])
        d.layout["yaxis"] = axis("Of 100 people, in one month", range=[0, tall])
        d.time(["100 u"], self.years, "month", panel="2", clock=True, rest=rest, label="Unemployment rate, u (percent)")
        for t in d.data:
            if t.get("yaxis") == "y2" and isinstance(t.get("hovertemplate"), str):
                t["hovertemplate"] = t["hovertemplate"].replace("100 u:", "unemployment rate:")
        for note in d.layout["annotations"]:
            if note.get("text") == "steady state":
                note["text"] = "natural rate"
        d.two_panels()
        d.layout["margin"] = d.layout["margin"] | {"r": 20}
        bathtub_steps(d, gain, loss)
        inn, out = d.now(gain, **at), d.now(loss, **at)
        net = calc("-", inn, out)
        close = calc("-", 0.004, size(net))
        first = words("Month ", CLOCK, ": of 100 people in the labor force, ", of_100(inn, "loses a job", "lose a job"), ", and ", of_100(out, "finds one", "find one"), ". ", if_positive(close, "The two flows are equal: this is the natural rate of unemployment.", words("So unemployment ", if_positive(net, "rises", "falls"), " by ", points(hundredth(size(net))), ".")))  # fmt: skip
        tell = [words(goes(d, "the natural rate of unemployment", tenth(rest), tenth(was), " percent"), ", and after ", self.years, " months unemployment is ", tenth(d.now("100 u", year=self.years)), " percent")]
        change_0 = d.now("100 Δu")
        still = first_of(
            (calc("-", 0.004, size(change_0)), "Press Play. The unemployment rate stays the same, although people lose and find jobs every month. Why?"),
            (calc("-", d.now("s + f"), 1 - 1e-9), "Press Play. Here, s and f are together 1 or more. Does unemployment come closer to its natural rate from one side, or does it jump from one side to the other?"),
            (change_0, "Press Play. Unemployment rises fast at first. Why does it then slow down?"),
            otherwise="Press Play. Unemployment falls fast at first. Why does it then slow down?",
        )
        return d.finish(
            words("The bathtub model of ", d.place()), d.story([], letters, still, [], first, tell),
            d.sliders(letters), [*d.equation("Δu"), *d.equation("u*")], f"inflow = {self._write('s (1 − u)')} &nbsp; and &nbsp; outflow = {self._write('f u')}",
            clock={"last": self.years, "unit": "month", "pace": 260},
        )  # fmt: skip

    def _write(self, source: str) -> str:
        from pymacro102 import _equations as eq

        return eq.write(eq.Reader(eq.split(source.translate(eq.TYPED), ""), set(self._values), "").whole(), "html", None, self.shown)

    def _draw_path(self) -> Graph:
        """The unemployment rate over the months, equation (8)."""
        d = Drawing(self)
        rest, was = d.now("100 u*"), d.start("100 u*")
        path_steps(d, "100 u", self.years, "the unemployment rate", [
            ("s", "Workers lose their job more often", "Workers lose their job less often", words("The path converges to another natural rate, ", tenth(rest), " and not ", tenth(was), " percent.")),
            ("f", "The unemployed find a job more easily", "The unemployed find a job with more difficulty", words("The path converges to another natural rate, ", tenth(rest), " and not ", tenth(was), " percent. It also gets there ", if_positive(calc("-", d.now("f"), d.start("f")), "faster", "more slowly"), ".")),
            ("u", "More people are unemployed in month 0", "Fewer people are unemployed in month 0", "Both paths converge to the same natural rate. It depends on the two flow rates, and not on the past."),
        ], rest, was, " percent", goal="its natural rate")  # fmt: skip
        d.steps |= {"able": calc("-", 1 - 1e-9, calc("most", d.now("s + f"), d.start("s + f"))), "why": "The steps need s and f that are together below 1. With more, unemployment jumps from one side of its natural rate to the other."}
        made = d.path("100 u", self.years, "month", rest=rest, label="Unemployment rate, u (percent)", title=words("The unemployment rate of ", d.place()), still="Move f, the job finding rate. What changes: the natural rate, the speed, or both?", first=self._told_path(d, rest), tell=[instead("the unemployment rate after 24 months", tenth(d.start("100 u", year=24)), tenth(d.now("100 u", year=24)), " percent")])  # fmt: skip
        _rename(made, "100 u", "unemployment rate")
        made._picture.story["outcomes"] = []
        for note in made._picture.layout["annotations"]:
            if note.get("text") == "steady state":
                note["text"] = "natural rate"
        made._picture.equations = [*d.equation("Δu"), *d.equation("u*")]
        return made

    def _told_path(self, d: Drawing, rest: object) -> object:
        """The distance to the natural rate shrinks every month by the factor 1 − s − f. Below zero, it also changes its side."""
        begin, both_flows = d.now("100 u"), d.now("s + f")
        far = size(calc("-", rest, begin))
        short = lambda x: if_positive(calc("-", 0.1, far), hundredth(x), tenth(x))  # noqa: E731
        goal = words("its natural rate, ", short(rest), " percent")
        starts = words("Unemployment starts at ", short(begin), " percent")
        return first_of(
            (calc("-", 0.005, far), words("Unemployment is at ", goal, ", so the path is flat.")),
            (is_at(both_flows, 2), words(starts, ". Because s and f are both 1, everybody without a job finds one, and everybody with a job loses it, in every month. So unemployment jumps between ", tenth(begin), " and ", tenth(calc("-", 100, begin)), " percent and never converges to ", goal, ".")),
            (is_at(both_flows, 1), words(starts, " and is at ", goal, ", after one month, because s and f are together 1.")),
            (calc("-", both_flows, 1), words(starts, " and converges to ", goal, ". Because s and f are together above 1, it jumps from one side of this rate to the other, and the jumps become smaller.")),
            otherwise=words(starts, " and converges to ", goal, "."),
        )

    def _draw_natural(self) -> Graph:
        """The natural rate for every job separation rate, equation (7)."""
        d = Drawing(self)
        made = d.curve("s", "100 u*", ends=(0, 0.05), title=words("The natural rate of unemployment in ", d.place()), reasons={
            "said": "the natural rate of unemployment", "unit": " percent",
            "s": ("Workers lose their job more often", "Workers lose their job less often", "More jobs are lost each month, so more people are unemployed when the two flows are equal.", "Fewer jobs are lost each month, so fewer people are unemployed when the two flows are equal."),
            "f": ("The unemployed find a job more easily", "The unemployed find a job with more difficulty", "People are unemployed for a shorter time, so fewer of them are unemployed in the same month.", "People are unemployed for a longer time, so more of them are unemployed in the same month."),
        })  # fmt: skip
        picture = made._picture
        picture.data, picture.layout = _in_percent(picture.data), _in_percent(picture.layout)
        picture.layout["xaxis"] |= {"title": {"text": "Job separation rate, s (percent of the workers in one month)", "standoff": 8}, "tickformat": "~%"}
        picture.layout["yaxis"] |= {"title": {"text": "Natural rate of unemployment, u* (percent)", "standoff": 8}}
        picture.story |= {"outcomes": [], "tell": [goes(d, "the natural rate of unemployment", d.now("100 u*"), d.start("100 u*"), " percent")]}
        picture.equations, picture.subtitle = d.equation("u*"), next(d.html(row) for row in d.lines if row.name == "u*")
        return made

    def _draw_data(self) -> Graph:
        """The unemployment rate of a real country over the years, beside the natural rate of the model."""
        return unemployment_graph(self)


def _in_percent(x: object) -> object:
    """The hover texts and labels of the natural rate: u* = 4.76 percent, and not 100 u* = 4.76."""
    if isinstance(x, list):
        found = []
        for i, part in enumerate(x):
            found.append(_in_percent(part))
            if i and isinstance(x[i - 1], str) and x[i - 1].endswith("100 u* = "):
                found.append(" percent")
        return found
    if isinstance(x, dict):
        return {k: _in_percent(v) for k, v in x.items()}
    return x.replace("100 u* = %{y:.3~g}", "u* = %{y:.3~g} percent").replace("100 u*", "u*") if isinstance(x, str) else x


def _rename(graph: Graph, old: str, new: str) -> None:
    for t in graph._picture.data:
        text = t.get("hovertemplate")
        if isinstance(text, str):
            t["hovertemplate"] = text.replace(f"{old}:", f"{new}:")
        elif isinstance(text, dict):
            text["parts"] = [p.replace(f"{old}:", f"{new}:") if isinstance(p, str) else {**p, "parts": [q.replace(f"{old}:", f"{new}:") if isinstance(q, str) else q for q in p["parts"]]} if isinstance(p, dict) and "parts" in p else p for p in text["parts"]]


def bathtub_steps(d: Drawing, gain: str, loss: str) -> None:
    """Unemployment is on the axis, and the distance between the lines is its change in one month."""
    u0, u1 = d.start("u"), d.now("u")
    pc = lambda x: calc("*", x, 100)  # noqa: E731

    def at(source: str, u: object, start: object = ()) -> dict:
        return d.now(source, at={"u": u}, start=start)

    rest, was = d.now("u*"), d.start("u*")
    inn, out = at(gain, u1), at(loss, u1)
    up = calc("-", inn, out)
    calm = calc("-", 5e-5, size(calc("-", was, u0)))
    calm_now = calc("-", 5e-5, size(calc("-", rest, u1)))
    s = Steps(d, ("u",), "", 0, since=True)
    clean = ("rest", "was", "gap", "point")
    percent = lambda x: words(tenth(pc(x)), " percent")  # noqa: E731
    with s.drawn():
        d.mark(pc(u0), at(gain, u0, True), hover=words("u = ", percent(u0)))
    s.start(if_positive(calm, "Start: the natural rate", "Start: unemployment is on its way"), words(
        "At an unemployment rate of ", percent(u0), ", of 100 people in the labor force, ", of_100(at(gain, u0, True), "loses a job", "lose a job"), " each month, and ", of_100(at(loss, u0, True), "finds one", "find one"), ". ",
        if_positive(calm, "The two flows are equal, so the unemployment rate stays the same.", words("The two lines cross at the natural rate, ", percent(was), ", so unemployment is still changing.")),
    ), hide=clean)  # fmt: skip
    s.round(["u"])
    with s.drawn():
        d.dot(pc(u1), at(gain, u1, True), hover=words("u = ", percent(u1)))
    s.step("plain", "Another unemployment rate, the same lines", words(moves(d, "u", words("More people are unemployed at once: ", change(d, "u"), ". "), words("Fewer people are unemployed: ", change(d, "u"), ". ")), "The unemployment rate is on the axis, so neither line shifts. The economy stands at once at another place on the same two lines, and no month has passed yet."), hide=clean, again=AGAIN)  # fmt: skip
    s.round(["s"])
    with s.drawn():
        d.dot(pc(u1), at(gain, u1), hover=words("u = ", percent(u1)))
    s.step("shift", "Shift of the inflow line", words(moves(d, "s", words("Workers lose their job more often: ", change(d, "s"), ". "), words("Workers lose their job less often: ", change(d, "s"), ". ")), "At every unemployment rate, ", if_positive(calc("-", d.now("s"), d.start("s")), "more", "fewer"), " people lose a job, so the inflow line shifts ", if_positive(calc("-", d.now("s"), d.start("s")), "up", "down"), ". The outflow line stays."), again=AGAIN, hide=clean)  # fmt: skip
    s.round(["f"])
    with s.drawn():
        d.dot(pc(u1), at(gain, u1), hover=words("u = ", percent(u1)))
    s.step("turn", "Turn of the outflow line", words(moves(d, "f", words("The unemployed find a job more easily: ", change(d, "f"), ". "), words("The unemployed find a job with more difficulty: ", change(d, "f"), ". ")), "The line still starts at zero, so it turns there and becomes ", if_positive(calc("-", d.now("f"), d.start("f")), "steeper", "flatter"), ". The inflow line stays."), again=AGAIN, hide=clean)  # fmt: skip
    s.round([], whole=True)
    with s.drawn():
        d.line([pc(u1)] * 2, [out, inn], GAP, "", width=6)
        d.dot(pc(u1), inn, hover=words("u = ", percent(u1)))
    s.step("gap", "The two flows are not equal", words("At an unemployment rate of ", percent(u1), ", of 100 people in the labor force, ", of_100(inn, "loses a job", "lose a job"), " each month, and ", of_100(out, "finds one", "find one"), ". So the unemployment rate will be ", points(hundredth(size(up))), if_positive(up, " higher", " lower"), " after one month."), neither(calm_now), hide=clean)  # fmt: skip
    u2 = d.now("u", year=1)
    with s.drawn():
        for source in (gain, loss):
            s.arrow([pc(u1), pc(u2)], [at(source, u1), at(source, u2)], "along", 1, 4, short=True)
    s.step("along", "Month 1: a movement along both lines", words("After one month, the unemployment rate ", if_positive(up, "rises", "falls"), " from ", hundredth(pc(u1)), " to ", hundredth(pc(u2)), " percent. It is on the axis, so the economy moves along both lines, and neither line shifts."), neither(calm_now), hide=clean, year=1)  # fmt: skip
    with s.drawn():
        for source in (gain, loss):
            s.arrow([pc(u1), pc(rest)], [at(source, u1), at(source, rest)], "along", 1, 4)
    s.step("along", "The following months: along both lines", if_positive(up, "Month after month, unemployment rises. More unemployed people look for a job, so more of them find one, and the two flows come closer.", "Month after month, unemployment falls. Fewer unemployed people look for a job, so fewer of them find one, and the two flows come closer."), neither(calm_now), hide=clean)  # fmt: skip
    new = differ(rest, was, 1e-6)
    s.step("end", if_positive(new, "A new natural rate", "The same natural rate"), words("Unemployment converges to ", if_positive(new, "a new natural rate, ", "its natural rate, "), percent(rest), ". There, as many people find a job as lose one, so the rate does not change any more."), neither(calm_now), hide=("point", "gap"))  # fmt: skip
    s.step("plain", "Unemployment is at its natural rate", "The two flows are equal, so the unemployment rate does not change.", calm_now, hide=("gap",))
    ok = calc("-", 0.95, calc("most", d.now("s + f"), d.start("s + f")))
    s.finish(ok, "The steps need s and f that are together below 0.95. With more, one month is too long for this story.")


def bathtub(
    s: float = Usual(0.01), f: float = Usual(0.2), u0: float | None = Usual(0.1), name: str | None = None, country: str | None = None, start: int | None = None, end: int | None = None, data: object = None
) -> Bathtub:
    """The bathtub model of Chapter 7: the unemployment rate, month by month.

    pm.bathtub().plot()                             inflow, outflow, and the path of unemployment
    pm.bathtub().change(f=0.3).plot(steps=True)     the unemployed find a job more easily, step by step
    pm.bathtub(u0=None).change(s=0.02).plot()       from the natural rate to a new one
    pm.bathtub().plot("natural rate")               the natural rate for every job separation rate

    s: job separation rate, the share of the employed who lose their job in one month, such as 0.01 for 1 percent
    f: job finding rate, the share of the unemployed who find a job in one month, such as 0.2 for 20 percent
    u0: unemployment rate in month 0, such as 0.1 for 10 percent. With None, it starts at the natural rate.
    name: the name of the economy

    With true data:

    bolivia = pm.bathtub(country="Bolivia")       u0 is the unemployment rate of the last year
    bolivia.plot()                                from there to the natural rate of the model
    bolivia.plot("data")                          the unemployment rate since 1990, and the natural rate of the model
    bolivia.change(s=0.015).plot("data")          another job separation rate
    bolivia.sources()                             where each number comes from

    country: one of about 120 countries with unemployment rates. The data set only u0: they have no job separation rate and no job finding rate.
    start, end: the years of the data. u0 is the rate of the last one. Without them, 1990 to the last year.
    data: your own table, or a CSV file, with the columns year and unemployment (percent of the labor force).

    The graphs are "flows", "path", and "natural rate". With a country, also "data".
    """
    if country is not None or data is not None or start is not None or end is not None:
        refuse(country, data, u0=u0)
        real = Real(country, start, end, data, since=1990)
        real.need("unemployment")
        facts = {"u": real.last("unemployment", scale=0.01)}
        return real.tell(Bathtub.make(name or real.country, s=s, f=f, **facts), facts, "The data have no job flows, so s and f do not come from this country.", yours(s=s, f=f))
    name = name or "Islandia"
    if u0 is None:
        Bathtub.make(name, s=s, f=f, u=0.1)  # the numbers are checked before the natural rate needs them
        u0 = s / (s + f)
    return Bathtub.make(name, s=s, f=f, u=u0)
