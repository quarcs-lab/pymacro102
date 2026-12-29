"""Two countries, two goods, and one factor: the model of trade of Chapter 19.

People spend one half of their income on each good, as in the book. Before trade, each country makes both goods. With free
trade, each country makes the good in which it has a comparative advantage.
"""

from __future__ import annotations

from pymacro102 import _say
from pymacro102._draw import Drawing
from pymacro102._live import Graph, calc, if_positive, level, when, words
from pymacro102._look import BLUE, GAP, INK, axis
from pymacro102._say import first_of, is_at
from pymacro102._steps import Steps, both, change, differ, goes, moves, neither, one_by_one, together
from pymacro102._steps import capital as begins
from pymacro102._words import capital
from pymacro102.models._make import Book, bar
from pymacro102.models.abroaddata import trade_over_the_years
from pymacro102.models.diagram import AGAIN

SIDES = (("n", "North", ""), ("s", "South", "2"))
WORLD = "The world"  # the name of this economy: it holds two countries, and not only Islandia
TURNED = "Here the South has the comparative advantage in computers: a computer costs fewer apples there. The model calls the country with cheap computers the North"
BETWEEN = "When these numbers change one after the other, there is a step at which the South has the comparative advantage in computers, and the model has no answer there. Change fewer numbers to see the steps."
WELFARE = "The gain from trade is a measure of welfare: how many percent more of both goods, without trade, would be just as good for a person."
QUANTITY = "L_s x_s / (L_n z_n)"  # the price at which the North makes all computers and the South all apples


def tenth(x: object) -> dict:
    """One decimal place, also while a number has no value: nothing with this 0 is in the graph then."""
    return _say.tenth(if_positive(calc("-", 1e15, calc("size", x)), x, 0))


def hundredth(x: object) -> dict:
    return _say.hundredth(if_positive(calc("-", 1e15, calc("size", x)), x, 0))


def of(x: object, one: str) -> dict:
    """1 computer, and 2 computers"""
    return words(x, if_positive(is_at(x, 1), f" {one}", f" {one}s"))


class World(Drawing):
    """A drawing in which the model has no answer when the South has the comparative advantage in computers.

    A slider can bring the economy there. Then the price and everything that depends on it have no value, as after a
    division by zero, so no line and no number of another economy stands in the graph.
    """

    least = 0.0  # the smallest height of an axis: gains of zero still need one

    def __init__(self, model, *args, **more):
        super().__init__(model, *args, **more)
        self.guarded = {"p", "p_n", "p_s"} <= self.names
        if not self.guarded:  # a student can leave out a line
            return
        for engine in (self.engine, self.before):
            for step in list(engine.steps) if engine else ():
                name = step.get("set")
                if name in ("p", "w_n", "w_s") or (name and set(self.needs(name)) >= set(model.keywords)):
                    room = ["call", "max", [0, ["+", ["-", "p_s", "p_n"], 1e-9]]]
                    engine.steps.append({"set": name, "to": ["+", name, ["*", 0, ["/", 1, room]]]})
                    engine.groups.append(None)

    def range(self, starts: list, nows: list, room: float = 1.25) -> list:
        low, high = super().range(starts, nows, room)
        return [low, calc("most", high, self.least)]

    def turned(self, **more) -> dict:
        """Positive when the South has the comparative advantage in computers."""
        return calc("-", self.now("p_n − p_s", **more), 1e-9) if self.guarded else -1

    def turned_on_the_way(self) -> object:
        """The same at any step of a change that is told one number after the other."""
        found, letters = self.turned(), [i for i in self.model.keywords if i in self.now_numbers]
        for k in range(1, len(letters)):
            found = calc("most", found, self.turned(start=letters[k:]))
        return found

    def title_of(self, what: str) -> object:
        return capital(what) if self.model.place == WORLD else super().title_of(what)

    def moves_or_turns(self, shape: str, x: str, y: str, low, high, height, flip: bool) -> object:
        """The curves of this model have flat parts, and a change often moves only one part of a curve."""
        return if_positive(self.moved_at(x, y, low, high, height), f"The {shape}, or a part of it, has another place.", f"The {shape} does not move.")

    def curve(self, x: str, y: str, *args, **more) -> Graph:
        made = super().curve(x, y, *args, **more)
        story = made._picture.story
        story["first"] = if_positive(self.turned(), TURNED + ".", story["first"] or "")
        if made._picture.steps:
            made._picture.steps |= self.able()
            self.only_a_part(made._picture.steps, shape=self.model.shape)
        return made

    def only_a_part(self, steps: dict, shape: str) -> None:
        """The steps of a curve say that all of it shifts, and here it is often only one part."""
        begin = steps["first"]["text"]["parts"]
        begin[:] = [p.replace(f" shifts the whole {shape}.", f" moves the {shape}, or a part of it.") if isinstance(p, str) else p for p in begin]
        for one in (one for r in steps["rounds"] for one in r["steps"] if one["kind"] == "shift"):
            first, _, _, way, *_, end = one["text"]["parts"]
            one |= {"kind": "plain", "rule": "", "name": f"The {shape}", "text": words(first, f"The {shape}, or a part of it, moves ", way, ".", end)}

    def able(self) -> dict:
        return {"able": calc("*", self.turned_on_the_way(), -1), "why": if_positive(self.turned(), TURNED + ", so move a slider back.", BETWEEN)}


class Trade(Book):
    """The North and the South, with and without trade."""

    keywords = ("x_n", "z_n", "L_n", "x_s", "z_s", "L_s")
    example = "p = L_s x_s / (L_n z_n)"
    positive = keywords
    axis_names = {"p": "Price of a computer (apples), p"}
    meaning = {
        "x_n": "apples that a worker in the North can make",
        "z_n": "computers that a worker in the North can make",
        "L_n": "workers in the North",
        "x_s": "apples that a worker in the South can make",
        "z_s": "computers that a worker in the South can make",
        "L_s": "workers in the South",
        "p_n": "price of a computer in the North before trade (apples)",
        "p_s": "price of a computer in the South before trade (apples)",
        "p": "price of a computer with free trade (apples)",
        "w_n": "wage in the North with free trade (apples)",
        "w_s": "wage in the South with free trade (apples)",
        "apples_n": "apples for each person in the North",
        "computers_n": "computers for each person in the North",
        "apples_s": "apples for each person in the South",
        "computers_s": "computers for each person in the South",
        "gain_n": "gain from trade in the North (percent)",
        "gain_s": "gain from trade in the South (percent)",
    }
    shown = {i: bar(*i.split("_")) for i in ("x_n", "z_n", "L_n", "x_s", "z_s", "L_s")} | {
        "apples_n": (r"c_{A,n}", "c<sub>A,n</sub>"), "computers_n": (r"c_{C,n}", "c<sub>C,n</sub>"), "apples_s": (r"c_{A,s}", "c<sub>A,s</sub>"), "computers_s": (r"c_{C,s}", "c<sub>C,s</sub>"),
        "gain_n": (r"\text{gain}_n", "gain<sub>n</sub>"), "gain_s": (r"\text{gain}_s", "gain<sub>s</sub>"),
    }  # fmt: skip
    rows = [
        "p_n = x_n / z_n",
        "p_s = x_s / z_s",
        "p = max(p_n, min(p_s, L_s x_s / (L_n z_n)))",
        "w_n = max(x_n, p z_n)",
        "w_s = max(x_s, p z_s)",
        "apples_n = w_n / 2",
        "computers_n = w_n / (2 p)",
        "apples_s = w_s / 2",
        "computers_s = w_s / (2 p)",
        "gain_n = 100 (w_n / x_n × (p_n / p)^(1/2) − 1)",
        "gain_s = 100 (w_s / x_s × (p_s / p)^(1/2) − 1)",
    ]
    axes = (("L_s", "p"), ("L_n", "p"), ("L_s", "gain_n"), ("L_s", "gain_s"), ("z_n", "gain_s"))
    reach = {"x_n": (100.0, 240.0), "z_n": (10.0, 30.0), "L_n": (40.0, 240.0), "x_s": (60.0, 180.0), "z_s": (0.5, 8.0), "L_s": (100.0, 1000.0)}
    graphs = {"consumption": "_draw_consumption", "price": "_draw_price", "gains": "_draw_gains", "data": "_draw_data"}
    worlds = ("data",)
    main = "p"

    def __init__(self, text: str, name: str):
        super().__init__(text, WORLD if name == "Islandia" else name)

    def _solve(self) -> None:
        super()._solve()
        v = self._values
        if {"p_n", "p_s"} <= set(v) and v["p_n"] > v["p_s"]:
            raise ValueError("Here the South has the comparative advantage in computers: a computer costs fewer apples there. The model calls the country with cheap computers the North, so exchange the numbers of the two countries.")

    WHY = {
        "x_n": ("A worker in the North can make more apples", "A worker in the North can make fewer apples", "With free trade, the North makes only computers, so this changes what it gives up, and not what it sells."),
        "z_n": ("A worker in the North can make more computers", "A worker in the North can make fewer computers", "The North sells computers, so the supply of computers in the world changes, and with it their price."),
        "L_n": ("The North has more workers", "The North has fewer workers", "The North makes computers, so the supply of computers in the world changes, and with it their price."),
        "x_s": ("A worker in the South can make more apples", "A worker in the South can make fewer apples", "The South sells apples, so the supply of apples in the world changes, and with it the price of a computer in apples."),
        "z_s": ("A worker in the South can make more computers", "A worker in the South can make fewer computers", "With free trade, the South makes only apples, so this changes what it gives up, and not what it sells."),
        "L_s": ("The South has more workers", "The South has fewer workers", "The South makes apples, so the supply of apples in the world changes, and with it the price of a computer in apples."),
    }  # fmt: skip

    def _drawing(self, x: str, y: str, **more) -> Drawing:
        return World(self, **more)

    def _plot(self, graph: str | None, x: str | None, y: str | list[str] | None) -> Graph:
        if graph is None and x in (None, "L_s") and y == "p" and self._as_taught():
            graph, x, y = "price", None, None  # the same graph, with its own words
        return super()._plot(graph, x, y)

    def _shown(self, models: list) -> tuple[list, str]:
        return models, WELFARE if all(i in self._values for i in ("gain_n", "gain_s")) else ""

    def _who(self, f) -> dict[str, dict]:
        """Which goods the countries make, as tests that are positive: f is d.now or d.start.

        same: a computer costs the same in both countries, also without trade
        s, n: the South or the North makes both goods, because the other country is too small
        """
        q, low, high = f(QUANTITY), f("p_n"), f("p_s")
        return {
            "same": is_at(calc("-", high, low), 0), "s": calc("-", calc("-", q, high), 1e-6), "n": calc("-", calc("-", low, q), 1e-6),
            "just s": calc("-", 1e-6, calc("size", calc("-", q, high))), "just n": calc("-", 1e-6, calc("size", calc("-", q, low))),
        }  # fmt: skip

    def _later(self, d: Drawing, i: str) -> object:
        """Why the price moves. When one country makes both goods, the world price is its own price before trade."""
        now, was = self._who(d.now), self._who(d.start)
        alone = "The {} makes both goods here, so the world price is its own price before trade"
        turn = "Before, the {} made both goods, so the world price was its own price before trade. Now it makes only {}, so the supply of both goods in the world sets the price."
        own = {k: ", and this price changes." if i in (f"x_{k}", f"z_{k}") else "." for k in "ns"}
        return first_of(
            (now["same"], "A computer costs the same in both countries, also without trade, so this is the world price."),
            (now["s"], alone.format("South") + own["s"]), (now["n"], alone.format("North") + own["n"]),
            (was["same"], "Before, a computer cost the same in both countries. Now each country makes only one good, so the supply of both goods in the world sets the price."),
            (was["s"], turn.format("South", "apples")), (was["n"], turn.format("North", "computers")),
            otherwise=self.WHY[i][2],
        )  # fmt: skip

    def _specialized(self, d: Drawing) -> dict:
        now = self._who(d.now)
        begin = words("The price of ", d.now("p"), " apples is ")
        just = " Each country makes only one good, and the {} gains nothing from trade."
        return first_of(
            (d.turned(), TURNED + ", so move a slider back."),
            (now["same"], words("A computer costs ", d.now("p"), " apples in both countries, also without trade. Nobody has a comparative advantage, so nobody gains from trade.")),
            (now["s"], words(begin, "the price of the South before trade. The North is too small to make all computers, so the South makes both goods and gains nothing from trade.")),
            (now["n"], words(begin, "the price of the North before trade. The South is too small to make all apples, so the North makes both goods and gains nothing from trade.")),
            (now["just s"], words(begin, "just the price of the South before trade.", just.format("South"))),
            (now["just n"], words(begin, "just the price of the North before trade.", just.format("North"))),
            otherwise=words(begin, "between the prices before trade, ", d.now("p_n"), " and ", d.now("p_s"), ". So each country makes only one good: the North makes computers, and the South makes apples."),
        )  # fmt: skip

    def _worth(self, d: Drawing) -> dict:
        """The gains as a measure of welfare. A country that gains nothing is not in this sentence."""
        gains = {k: d.now(f"gain_{k}") for k in "ns"}
        seen = {k: calc("-", g, 0.05) for k, g in gains.items()}
        one = {k: words(f" For a person in the {name}, trade is as good as ", tenth(gains[k]), " percent more of both goods without trade") for k, name, _ in SIDES}
        return first_of(
            (both(seen["n"], seen["s"]), words(one["n"], ", and for a person in the South, it is as good as ", tenth(gains["s"]), " percent more.")),
            (seen["n"], words(one["n"], ".")), (seen["s"], words(one["s"], ".")),
        )  # fmt: skip

    def _draw_consumption(self) -> Graph:
        """What one person can consume with and without trade, in the North and in the South."""
        d = World(self)
        letters, olds = list(self.keywords), []
        for k, name, panel in SIDES:
            price = d.now("p")
            before = (d.now(f"x_{k} / 2"), d.now(f"z_{k} / 2"))
            wide, tall = (
                level(1.15 * d.number(f"max({own}_{k}, {with_})"), calc("*", calc("most", if_positive(d.turned(), 0, d.now(with_)), d.now(f"{own}_{k}")), 1.1))
                for own, with_ in (("x", f"w_{k}"), ("z", f"w_{k} / p"))
            )  # fmt: skip
            hover = "apples: %{x:.3~g}<br>computers: %{y:.3~g}"
            ends = [d.now(f"w_{k}"), 0], [0, calc("/", d.now(f"w_{k}"), price)]
            old = [d.start(f"w_{k}"), 0], [0, d.start(f"w_{k} / p")]
            d.line([d.now(f"x_{k}"), 0], [0, d.now(f"z_{k}")], GAP, "without trade<br>" + hover, panel, width=2, dash="dot")
            olds.append(d.old(*old, ends, BLUE, "", panel))
            d.line(*ends, BLUE, "with free trade<br>" + hover, panel, width=2.4)
            now, was = ((f(f"apples_{k}"), f(f"computers_{k}")) for f in (d.now, d.start))
            with d.part("was"):
                d.old_dot(*was, now, panel=panel, hover=words("before: ", was[0], " apples, ", was[1], " computers"))
            d.dot(*before, color=GAP, symbol="square", panel=panel, hover=words("without trade<br>apples: ", before[0], "<br>computers: ", before[1]))
            d.dot(*now, words("(", tenth(now[0]), ", ", tenth(now[1]), ")"), "top right", panel=panel, hover=words("with free trade<br>apples: ", now[0], "<br>computers: ", now[1]))
            d.layout["xaxis" + panel] = axis("Apples for each person", range=[0, wide], **({"anchor": "y2"} if panel else {}))
            d.layout["yaxis" + panel] = axis("Computers for each person", range=[0, tall], **({"anchor": "x2"} if panel else {}))
            d.note(wide, tall, f"<b>{name}</b>", INK, panel, xanchor="right", yanchor="top", yshift=-3)
        d.two_panels()
        d.layout["margin"] |= {"r": 24}
        d.legend = [{"mark": "line", "text": "with free trade", "color": BLUE, "show": True}, {"mark": "dots", "text": "without trade", "color": GAP, "show": True}, {"mark": "dash", "text": "free trade before the change", "color": BLUE, "traces": olds}]
        first = words(self._specialized(d), if_positive(d.turned(), "", self._worth(d)))
        s = Steps(d, ())
        p0, p1 = d.start("p"), d.now("p")
        unit = if_positive(is_at(hundredth(p1), 1), " apple", " apples")
        s.start("Start: free trade", words("A computer costs ", of(hundredth(p0), "apple"), ". ", if_positive(calc("-", calc("least", d.start("gain_n"), d.start("gain_s")), 1e-6), "Each country consumes more than it can make alone.", "A country gains from trade only when this price is different from its own price before trade.")))
        for i in letters:
            s.round([i])
            up, down, later = *self.WHY[i][:2], self._later(d, i)
            why = words(moves(d, i, words(up, ": ", change(d, i), ". "), words(down, ": ", change(d, i), ". ")))
            s.step("plain", "The price", words(why, later, " ", goes("The price of a computer", hundredth(p0), hundredth(p1), unit), "."), again=AGAIN)
            for k, name, panel in SIDES:
                now, was = ((f(f"apples_{k}"), f(f"computers_{k}")) for f in (d.now, d.start))
                far = calc("most", differ(now[0], was[0]), differ(now[1], was[1]))
                with s.drawn():
                    d.arrow([was[0], now[0]], [was[1], now[1]], "#6b7280", 1, panel)
                s.step("end" if k == "s" else "plain", name, words("Each person consumes ", of(tenth(now[0]), "apple"), " and ", of(tenth(now[1]), "computer"), ", and not ", tenth(was[0]), " and ", tenth(was[1]), "."), far)
                s.step("end" if k == "s" else "plain", name, "Each person consumes the same as before.", neither(far))
        together(s, d, letters, goes("the price of a computer", hundredth(p0), hundredth(p1), unit))
        s.finish(**d.able())
        inside = self._who(d.now)
        still = first_of(
            (inside["same"], "Move z_s down. Who gains from trade now?"),
            (calc("most", calc("most", inside["s"], inside["just s"]), calc("most", inside["n"], inside["just n"])), "Move L_s and L_n. When do both countries gain from trade?"),
            (calc("-", 599.5, d.now("L_s")), "The South becomes larger: move L_s to 600. Who gains, and who loses?"),
            otherwise="The South becomes larger: move L_s up. Who gains, and who loses?",
        )  # fmt: skip
        return d.finish("Trade between the North and the South", d.story([], letters, still, [], first), d.sliders(letters), [*d.equation("p"), *d.equation("w_n"), *d.equation("w_s")])  # fmt: skip

    def _draw_data(self, country: str | None = None) -> Graph:
        """True exports and imports over the years. The numbers of the model stay invented: no data measure them."""
        return trade_over_the_years(country)

    def _draw_price(self) -> Graph:
        """The world price for every size of the South, between the two prices before trade."""
        d = World(self)
        right = level(1300, calc("*", d.now("L_s"), 1.2))
        for i, text in (("p_n", "price of the North before trade"), ("p_s", "price of the South before trade")):
            d.line([0, right], [d.now(i)] * 2, GAP, text + ": %{y:.3~g} apples", width=1.4, dash="dot")
            d.note(right, d.now(i), text, GAP, xanchor="right", yanchor="top" if i == "p_n" else "bottom", yshift=-2 if i == "p_n" else 2)
        never = calc("-", d.now("L_n / z_s × z_n"), self.reach["L_s"][1])  # the South would have to be larger than the slider allows
        still = if_positive(calc("most", never, self._who(d.now)["same"]), "Move L_s up. What happens to the price of a computer, and why?", "When is the South so large that it gains nothing from trade?")
        made = d.curve("L_s", "p", ends=(0, right), height=[0, level(1.25 * d.number("p_s"), calc("*", d.now("p_s"), 1.25))], title="The price of a computer with free trade", still=still)
        others = [i for i in self.keywords if i != "L_s" and i in d.now_numbers]
        parts = self._parts(d)
        made._picture.story["notes"] = [
            {"moved": ["L_s"], "text": when([*others, "equation"], "", "The point moves along the curve.")},
            {"moved": [*others, "equation"], "text": if_positive(d.moved_at("L_s", "p", 0, right, []), "The curve has another place.", "The curve does not move.") if d.other else parts},
        ]  # fmt: skip
        if made._picture.steps and self._as_taught():
            self._price_steps(d, others, parts)
            made._picture.steps = d.steps | d.able()
        return made

    def _parts(self, d: Drawing) -> dict:
        """What each part of the curve does: it is flat, then it rises, and then it is flat again."""
        now, was = (calc("-", f("p_s − p_n"), 1e-9) for f in (d.now, d.start))
        flat, was_flat = calc("*", now, -1), calc("*", was, -1)
        slope = [f("x_s / (L_n z_n)") for f in (d.now, d.start)]

        def way(pair: list, up: object, down: object, stays: object = "") -> dict:
            far = calc("-", *pair)
            return if_positive(calc("-", calc("size", far), calc("*", calc("size", pair[1]), 1e-9)), if_positive(far, up, down), stays)

        ends = {i: [d.now(i), d.start(i)] for i in ("p_n", "p_s")}
        low, high = (
            way(ends[i], *(f"The {part} flat part of the curve moves {to}: it is the price of the {who} before trade." for to in ("up", "down")))
            for i, part, who in (("p_n", "lower", "North"), ("p_s", "upper", "South"))
        )  # fmt: skip
        steep = way(slope, "The rising part of the curve becomes steeper.", "The rising part of the curve becomes flatter.")
        turns, lower, upper = way(slope, 1, 1, -1), way(ends["p_n"], 1, 1, -1), way(ends["p_s"], 1, 1, -1)
        found = first_of(
            (both(flat, was_flat), way(ends["p_n"], "The curve is flat, and it moves up.", "The curve is flat, and it moves down.")),
            (flat, "Now a computer costs the same in both countries, also without trade, so the whole curve is flat."),
            (was_flat, "Before, a computer cost the same in both countries, and the curve was flat. Now it has a part that rises."),
            otherwise=words(steep, if_positive(both(turns, calc("most", lower, upper)), " ", ""), low, if_positive(both(lower, upper), " ", ""), high),
        )  # fmt: skip
        moved = first_of((calc("most", lower, upper), 1), (both(now, turns), 1), otherwise=-1)
        return if_positive(moved, found, "The curve does not move.")

    def _price_steps(self, d: Drawing, others: list[str], parts: object) -> None:
        what = "the price of a computer with free trade"
        p0, p1 = d.start("p"), d.now("p")
        unit = if_positive(is_at(p1, 1), " apple", " apples")
        rounds = []
        for i in ("L_s", *others):
            up, down = self.WHY[i][:2]
            why = moves(d, i, words(up, ": ", change(d, i), ". "), words(down, ": ", change(d, i), ". "))
            later = self._later(d, i)
            if i == "L_s":
                text = words(why, "L_s is on the axis, so the curve stays, and the point moves along it. ", begins(goes(what, p0, p1, unit)), ". ", later)
                rounds.append(([i], [("along", "Movement along the curve", text)]))
                continue
            text = words(why, f"{i} is not on the axes, so this is not a movement along the curve. ", parts, " At L_s = ", d.now("L_s"), ", ", goes(what, p0, p1, unit), ". ", later)
            rounds.append(([i], [("plain", "The curve", text)]))
        begin = words("At L_s = ", d.now("L_s"), f", {what} is ", of(p1, "apple"), ". L_s is on the axis, so a change of L_s moves the point along the curve. ", if_positive(
            self._who(d.now)["same"], "A computer costs the same in both countries, also without trade, so the whole curve is flat.",
            "A change of L_n, z_n, or x_s makes the rising part of the curve steeper or flatter, and a change of x_n, z_n, x_s, or z_s moves one of its flat parts.",
        ))  # fmt: skip
        one_by_one(d, begin, rounds, words("Together, ", goes(what, p0, p1, unit), "."), free=("L_s", "p"))

    def _draw_gains(self) -> Graph:
        """The gains from trade of both countries for every size of the South."""
        d = World(self)
        d.least = 10.0
        made = d.curves("L_s", ["gain_n", "gain_s"], title="The gains from trade")
        made._picture.layout["yaxis"]["title"] = {"text": "Gain from trade (percent)", "standoff": 8}
        told = words("With ", d.now("L_s"), " workers in the South, the North gains ", tenth(d.now("gain_n")), " percent and the South ", tenth(d.now("gain_s")), " percent. A gain of 10 percent means that trade is as good as 10 percent more of both goods without trade. For each country, divide the higher of its two prices, with and without trade, by the lower one: the country with the larger ratio gains more.")
        here, small, large = d.now("L_s"), d.now("gain_n − gain_s", at={"L_s": 200}), d.now("gain_n − gain_s", at={"L_s": 800})
        usual = both(calc("*", small, -1), large, calc("*", is_at(here, 200), -1), calc("*", is_at(here, 800), -1))
        still = first_of(
            (self._who(d.now)["same"], "A computer costs the same in both countries, so nobody gains from trade. Move z_s down. Which country gains now?"),
            (usual, "Move L_s to 200 and then to 800. Which country gains more?"),
            otherwise="Move L_s up and down. When does the North gain more than the South?",
        )  # fmt: skip
        made._picture.story |= {"first": if_positive(d.turned(), TURNED + ", so move a slider back.", told), "still": still, "outcomes": []}
        return made


def trade(x_n: float = 160, z_n: float = 16, L_n: float = 100, x_s: float = 100, z_s: float = 2, L_s: float = 400, name: str = WORLD) -> Trade:
    """The model of trade of Chapter 19: the North and the South make apples and computers, with labor alone.

    pm.trade().plot()                       what each person consumes with and without trade
    pm.trade().change(L_s=600).plot()       a larger South
    pm.trade().change(z_n=20).plot()        a more productive computer industry in the North
    pm.trade().plot("price")                the price of a computer for every size of the South
    pm.trade().plot("gains")                who gains more from trade

    With true data:

    pm.trade().plot("data", country="Bolivia")    exports and imports in percent of GDP over the years, for 186 countries

    The numbers of the model are invented, and no data measure them. So this graph stands beside the model and does not test it.

    x_n, z_n: apples and computers that one worker in the North can make
    L_n: workers in the North
    x_s, z_s: apples and computers that one worker in the South can make
    L_s: workers in the South
    name: a name for the world of this model

    Prices and wages are in apples. The North is the country in which a computer costs fewer apples before trade.
    The graphs are "consumption", "price", "gains", and "data".
    """
    return Trade.make(name, x_n=x_n, z_n=z_n, L_n=L_n, x_s=x_s, z_s=z_s, L_s=L_s)


__all__ = ["Trade", "trade"]
