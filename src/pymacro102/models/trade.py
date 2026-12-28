"""Two countries, two goods, and one factor: the model of trade of Chapter 19.

People spend one half of their income on each good, as in the book. Before trade, each country makes both goods. With free
trade, each country makes the good in which it has a comparative advantage.
"""

from __future__ import annotations

from pymacro102._draw import Drawing
from pymacro102._live import Graph, calc, if_positive, level, words
from pymacro102._look import BLUE, GAP, INK, axis
from pymacro102._say import hundredth, tenth
from pymacro102._steps import Steps, change, differ, goes, moves, neither, together
from pymacro102.models._make import Book, bar
from pymacro102.models.diagram import AGAIN

SIDES = (("n", "North", ""), ("s", "South", "2"))


class Trade(Book):
    """The North and the South, with and without trade."""

    keywords = ("x_n", "z_n", "L_n", "x_s", "z_s", "L_s")
    example = "p = L_s x_s / (L_n z_n)"
    positive = keywords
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
    reach = {"x_n": (100.0, 240.0), "z_n": (10.0, 30.0), "L_n": (40.0, 240.0), "x_s": (60.0, 180.0), "z_s": (0.5, 4.0), "L_s": (100.0, 1000.0)}
    graphs = {"consumption": "_draw_consumption", "price": "_draw_price", "gains": "_draw_gains"}
    main = "p"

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

    def _later(self, d: Drawing, i: str) -> object:
        """Why the price moves. When one country makes both goods, the world price is its own price before trade."""
        at = {k: calc("-", 1e-6, calc("size", calc("-", d.now("p"), d.now(f"p_{k}")))) for k in "ns"}
        found = self.WHY[i][2]
        for k, name in (("s", "South"), ("n", "North")):
            own = i in (f"x_{k}", f"z_{k}")
            told = f"The {name} makes both goods here, so the world price is its own price before trade" + (", and this price changes." if own else ".")
            found = if_positive(at[k], told, found)
        return found

    def _specialized(self, d: Drawing) -> dict:
        low, high = calc("-", d.now("p"), d.now("p_n")), calc("-", d.now("p_s"), d.now("p"))
        same = calc("-", 1e-9, calc("size", calc("-", d.now("p_s"), d.now("p_n"))))
        return if_positive(same, words("A computer costs ", d.now("p"), " apples in both countries, also without trade. Nobody has a comparative advantage, so nobody gains from trade."), if_positive(
            calc("least", low, high), words("The price of ", d.now("p"), " apples is between the prices before trade, ", d.now("p_n"), " and ", d.now("p_s"), ". So each country makes only one good: the North makes computers, and the South makes apples."),
            if_positive(low, words("The price of ", d.now("p"), " apples is the price of the South before trade. The North is too small to make all computers, so the South makes both goods and gains nothing from trade."), words("The price of ", d.now("p"), " apples is the price of the North before trade. The South is too small to make all apples, so the North makes both goods and gains nothing from trade.")),
        ))  # fmt: skip

    def _draw_consumption(self) -> Graph:
        """What one person can consume with and without trade, in the North and in the South."""
        d = Drawing(self)
        letters, olds = list(self.keywords), []
        for k, name, panel in SIDES:
            price = d.now("p")
            before = (d.now(f"x_{k} / 2"), d.now(f"z_{k} / 2"))
            wide = level(1.15 * d.number(f"max(x_{k}, w_{k})"), calc("*", calc("most", d.now(f"w_{k}"), d.now(f"x_{k}")), 1.1))
            tall = level(1.15 * d.number(f"max(z_{k}, w_{k} / p)"), calc("*", calc("most", d.now(f"w_{k} / p"), d.now(f"z_{k}")), 1.1))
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
        first = words(self._specialized(d), " Trade is worth ", tenth(d.now("gain_n")), " percent more of both goods in the North, and ", tenth(d.now("gain_s")), " percent more in the South.")
        s = Steps(d, ())
        p0, p1 = d.start("p"), d.now("p")
        s.start("Start: free trade", words("A computer costs ", hundredth(p0), " apples. ", if_positive(calc("-", calc("least", d.start("gain_n"), d.start("gain_s")), 1e-6), "Each country consumes more than it can make alone.", "A country gains from trade only when this price is different from its own price before trade.")))
        for i in letters:
            s.round([i])
            up, down, later = *self.WHY[i][:2], self._later(d, i)
            why = words(moves(d, i, words(up, ": ", change(d, i), ". "), words(down, ": ", change(d, i), ". ")))
            s.step("plain", "The price", words(why, later, " ", goes("The price of a computer", hundredth(p0), hundredth(p1), " apples"), "."), again=AGAIN)
            for k, name, panel in SIDES:
                now, was = ((f(f"apples_{k}"), f(f"computers_{k}")) for f in (d.now, d.start))
                far = calc("most", differ(now[0], was[0]), differ(now[1], was[1]))
                with s.drawn():
                    d.arrow([was[0], now[0]], [was[1], now[1]], "#6b7280", 1, panel)
                s.step("end" if k == "s" else "plain", name, words("Each person consumes ", tenth(now[0]), " apples and ", tenth(now[1]), " computers, and not ", tenth(was[0]), " and ", tenth(was[1]), "."), far)
                s.step("end" if k == "s" else "plain", name, "Each person consumes the same as before.", neither(far))
        together(s, d, letters, goes("the price of a computer", hundredth(p0), hundredth(p1), " apples"))
        s.finish()
        return d.finish("Trade between the North and the South", d.story([], letters, "The South becomes larger: move L_s to 600. Who gains, and who loses?", [], first), d.sliders(letters), [*d.equation("p"), *d.equation("w_n"), *d.equation("w_s")])  # fmt: skip

    def _draw_price(self) -> Graph:
        """The world price for every size of the South, between the two prices before trade."""
        d = Drawing(self)
        right = level(1300, calc("*", d.now("L_s"), 1.2))
        for i, text in (("p_n", "price of the North before trade"), ("p_s", "price of the South before trade")):
            d.line([0, right], [d.now(i)] * 2, GAP, text + ": %{y:.3~g} apples", width=1.4, dash="dot")
            d.note(right, d.now(i), text, GAP, xanchor="right", yanchor="top" if i == "p_n" else "bottom", yshift=-2 if i == "p_n" else 2)
        return d.curve("L_s", "p", ends=(0, right), height=[0, level(1.25 * d.number("p_s"), calc("*", d.now("p_s"), 1.25))], title="The price of a computer with free trade", still="When is the South so large that it gains nothing from trade?", reasons={i: (*w[:2], self._later(d, i)) for i, w in self.WHY.items()})

    def _draw_gains(self) -> Graph:
        """The gains from trade of both countries for every size of the South."""
        d = Drawing(self)
        made = d.curves("L_s", ["gain_n", "gain_s"], title="The gains from trade")
        made._picture.layout["yaxis"]["title"] = {"text": "Gain from trade (percent)", "standoff": 8}
        made._picture.story |= {"first": words("With ", d.now("L_s"), " workers in the South, the North gains ", tenth(d.now("gain_n")), " percent and the South ", tenth(d.now("gain_s")), " percent. A country gains more when the world price is further away from its own price before trade."), "still": "Move L_s to 200 and then to 800. Which country gains more?", "outcomes": []}
        return made


def trade(x_n: float = 160, z_n: float = 16, L_n: float = 100, x_s: float = 100, z_s: float = 2, L_s: float = 400, name: str = "Islandia") -> Trade:
    """The model of trade of Chapter 19: the North and the South make apples and computers, with labor alone.

    pm.trade().plot()                       what each person consumes with and without trade
    pm.trade().change(L_s=600).plot()       a larger South
    pm.trade().change(z_n=20).plot()        a more productive computer industry in the North
    pm.trade().plot("price")                the price of a computer for every size of the South
    pm.trade().plot("gains")                who gains more from trade

    x_n, z_n: apples and computers that one worker in the North can make
    L_n: workers in the North
    x_s, z_s: apples and computers that one worker in the South can make
    L_s: workers in the South
    name: a name for the world of this model

    Prices and wages are in apples. The North is the country in which a computer costs fewer apples before trade.
    The graphs are "consumption", "price", and "gains".
    """
    return Trade.make(name, x_n=x_n, z_n=z_n, L_n=L_n, x_s=x_s, z_s=z_s, L_s=L_s)


__all__ = ["Trade", "trade"]
