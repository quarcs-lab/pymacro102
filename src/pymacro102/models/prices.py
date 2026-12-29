"""Purchasing power parity and the real exchange rate of Chapter 20, for the prices of two countries."""

from __future__ import annotations

import numpy as np

from pymacro102._data import LEFT_OUT
from pymacro102._draw import Drawing
from pymacro102._facts import OWN, Fact, Real, Usual, across, find, refuse, world
from pymacro102._live import NAME, THE_NAME, Graph, calc, if_positive, level, pick, words
from pymacro102._look import BLUE, GAP, INK, axis
from pymacro102._say import first_of, tenth
from pymacro102._steps import Steps, change, goes, moves
from pymacro102._words import clean, show, the
from pymacro102.models._make import Book, bar, dated
from pymacro102.models.diagram import Line, cross
from pymacro102.models.identities import one_year
from pymacro102.models.realdata import cloud, named_points
from pymacro102.models.truedata import fitted

US = "United States"
LAST = 2023
SERVICES = {"a", "θ"}
EURO = {  # the first year with the euro. The Penn World Table counts in euros also in the years before it
    **dict.fromkeys(("Austria", "Belgium", "Finland", "France", "Germany", "Ireland", "Italy", "Luxembourg", "Netherlands", "Portugal", "Spain"), 1999),
    "Greece": 2001, "Slovenia": 2007, "Cyprus": 2008, "Malta": 2008, "Slovakia": 2009, "Estonia": 2011, "Latvia": 2014, "Lithuania": 2015, "Croatia": 2023,
}  # fmt: skip


class PurchasingPower(Book):
    """The prices of the same basket in two countries, and the exchange rate that makes them equal."""

    function = "purchasing_power"
    keywords = ("P", "P_w", "E", "a", "θ")
    arguments = {"θ": "theta"}
    book_for_real = {"θ": 0.5}
    optional = {"a": 1.0, "θ": 0.5}
    example = "E_bar = P_w / P"
    positive = ("P", "P_w", "E", "a")
    limits = {"θ": (0, 1, "It is the share of goods that cross borders in the basket, so it is between zero and one.")}
    meaning = {
        "P": "price of the basket at home, in own money",
        "P_w": "price of the same basket abroad, in foreign money",
        "E": "exchange rate, foreign money for one unit of own money",
        "a": "productivity in tradable goods compared with services, relative to the other country",
        "θ": "share of tradable goods in the basket",
        "P_f": "price of the basket at home, in foreign money",
        "E_bar": "exchange rate that makes the prices equal",
        "RER": "real exchange rate",
        "RER_bar": "real exchange rate in the long run",
        "P_long": "price of the basket at home in the long run, in foreign money",
        "gap": "price at home compared with the long run (percent)",
    }
    shown = {"P_w": ("P^w", "P<sup>w</sup>"), "E": dated("E"), "P_f": (r"E_t \, P", "E<sub>t</sub> P"), "E_bar": bar("E"), "RER_bar": (r"\overline{RER}", "RER in the long run"), "θ": (r"\theta", "θ"), "P_long": (r"P^{\text{long run}}", "P<sup>long run</sup>"), "gap": (r"\text{gap}", "gap")}
    axes = (("E", "RER"), ("P", "E_bar"), ("P_w", "E_bar"), ("P", "RER"), ("a", "RER_bar"))
    reach = {"P": 2.5, "P_w": 2.5, "E": 4.0, "a": (0.2, 6.0), "θ": (0.0, 1.0)}
    graphs = {"prices": "_draw_prices", "services": "_draw_services", "data": "_draw_data"}
    worlds = ("data",)
    real_letters = ("P", "E")
    main = "RER"
    axis_names = {"RER_bar": "Real exchange rate in the long run", "a": "Productivity in tradable goods, relative, a"}

    def _read(self, text: str) -> None:
        super()._read(text)
        if "a" not in self._numbers and self.meaning.get("gap") == type(self).meaning["gap"]:
            self.meaning = self.meaning | {"gap": "price at home compared with abroad (percent)"}

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        if letters >= SERVICES:
            return ["P_f = E P", "RER = E P / P_w", "RER_bar = a^(1 − θ)", "P_long = RER_bar P_w", "E_bar = P_long / P", "gap = 100 (P_f / P_long − 1)"]
        return ["P_f = E P", "RER = E P / P_w", "E_bar = P_w / P", "gap = 100 (P_f / P_w − 1)"]

    def _with(self, letters: set[str]):
        """The two numbers of the long run come together."""
        return super()._with(letters | SERVICES if letters & SERVICES else letters)

    def _told(self, d: Drawing) -> object:
        """The basket at home, at the exchange rate of now, beside the basket abroad."""
        size = calc("*", calc("-", d.now("RER"), 1), 100)
        more = first_of(
            (calc("-", size, 0.05), words(tenth(size), " percent more than ")),
            (calc("-", calc("*", size, -1), 0.05), words(tenth(calc("size", size)), " percent less than ")),
            otherwise="the same as ",
        )  # fmt: skip
        if self.true is not None:
            begin = words("A basket that costs ", d.now("P_w"), " dollars in the United States costs ", d.now("P"), " units of the national currency in ", d.place(), ". At the exchange rate, this is ", d.now("P_f"), " dollars, ", more, "in the United States.")
        else:
            begin = words("At this exchange rate, the basket of ", d.place(), " costs ", d.now("P_f"), " in foreign money, ", more, "the ", d.now("P_w"), " abroad.")
        goal = " the price would be at its value of the long run." if "a" in d.now_numbers else " the two prices would be equal."
        return words(begin, " The real exchange rate is ", d.now("RER"), ". With an exchange rate of ", d.now("E_bar"), ",", goal)

    def _draw_prices(self) -> Graph:
        """The price of the basket at home in foreign money, for each exchange rate, and the price abroad: equations (1) to (3)."""
        d = Drawing(self)
        services, real = "a" in d.now_numbers, self.true is not None
        there = "P_long" if services else "P_w"
        rises = {"P_w": ("The basket abroad is more expensive", "The basket abroad is cheaper")}
        if services:
            rises |= {
                "a": ("The country is more productive in goods that cross borders. Wages are higher, also in services, so the basket at home can stay more expensive", "The country is less productive in goods that cross borders. Wages are lower, also in services, so the basket at home stays cheaper"),
                "θ": ("A larger part of the basket crosses borders, so prices differ less in the long run", "A smaller part of the basket crosses borders, so prices can differ more in the long run"),
            }  # fmt: skip
        home = Line("home", "E P", BLUE, {"P": ("The basket at home is more expensive in own money", "The basket at home is cheaper in own money")}, ("The price at the other line is higher, so one unit of own money has to buy more foreign money for equal prices.", "The price at the other line is lower, so one unit of own money has to buy less foreign money for equal prices."), way="up", falls=False, word="line of the basket at home")
        abroad = Line("long run" if services else "abroad", there, INK, rises, ("With a cheaper basket at home, one unit of own money has to buy more foreign money for equal prices.", "With a more expensive basket at home, one unit of own money has to buy less foreign money for equal prices."), way="up", by="x", falls=False, tag=0.99, word="line of the long run" if services else "line of the basket abroad")
        most = calc("most", calc("most", d.now("E"), d.start("E")), calc("most", d.now("E_bar"), d.start("E_bar")))
        right = level(1.6 * max(d.start_values("E"), d.start_values("E_bar")), calc("*", most, 1.25))
        tall = [f(i) for f in (d.now, d.start) for i in ("P_f", there)]
        top = level(1.6 * max(d.start_values("P_f"), d.start_values(there)), calc("*", calc("max", tall), 1.3))
        cross(
            d, "E_bar", there, [home, abroad], ((0, right), (0, top)), ("the exchange rate that makes the prices equal", "the price of the basket"), on=("E", "P_f"), point="equal prices",
            titles=("Exchange rate, E (dollars for one unit)" if real else "Exchange rate, E (foreign money for one unit)", "Price of the basket (dollars)" if real else "Price of the basket, in foreign money"),
        )  # fmt: skip
        d.old_dot(d.start("E"), d.start("P_f"), (d.now("E"), d.now("P_f")), GAP, "the economy")
        d.dot(d.now("E"), d.now("P_f"), "today", "bottom right", GAP, words("<b>today</b><br>exchange rate: ", d.now("E"), "<br>price at home, in foreign money: ", d.now("P_f")))
        d.data[-1]["marker"] = d.data[-1]["marker"] | {"size": 13}
        self._today(d)
        letters = [i for i in self.keywords if i in d.now_numbers]
        still = "Move E to the point where the lines cross. What is the real exchange rate there?"
        return d.finish(words("Prices at home and abroad: ", d.place()), d.story([], letters, still, [], self._told(d)), d.sliders(letters), [*d.equation("RER"), *(d.equation("RER_bar") if services else []), *d.equation("E_bar")])  # fmt: skip

    def _today(self, d: Drawing) -> None:
        """One more round of steps: another exchange rate is a movement along the line of the basket at home."""
        s = Steps(d, ("E_bar",))
        s.start("Start", "")
        s.round(["E"])
        with s.drawn():
            s.arrow([d.start("E"), d.now("E")], [d.start("P_f"), d.now("E P")], "along")
        why = moves(d, "E", words("The own money buys more foreign money: ", change(d, "E"), ". "), words("The own money buys less foreign money: ", change(d, "E"), ". "))
        s.step("along", "Movement along the line of the basket at home", words(why, goes("The price of the basket at home, in foreign money,", d.start("P_f"), d.now("P_f")), ", and ", goes("the real exchange rate", d.start("RER"), d.now("RER")), ". The two lines stay."), again="Now the next change.")
        rounds = d.steps["rounds"]
        d.steps = d.steps | {"rounds": [*rounds, *s.rounds], "quiet": [i for i in d.steps["quiet"] if i != "E"]}

    def _draw_services(self) -> Graph:
        """Why prices are higher in rich countries: equation (6), the real exchange rate of the long run with services."""
        m = self._with(SERVICES)
        if not m._numbers.keys() >= SERVICES:
            self._need("services", "RER_bar")
        d = Drawing(m)
        told = words("With a = ", d.now("a"), " and theta = ", d.now("θ"), ", the basket at home costs ", d.now("RER_bar"), " times the one abroad in the long run.")
        return d.curve(
            "a", "RER_bar", ends=[0.2, level(6, calc("most", d.now("a"), d.start("a")))], title=words("Productivity and prices: ", d.place()), first=told, still="Raise a to 4. How much more expensive is the basket at home in the long run? Then move theta to one.",
            reasons={
                "a": ("The country is more productive in goods that cross borders", "The country is less productive in goods that cross borders", "These goods have one world price, so higher productivity gives higher wages. A haircut needs as many hours as before, so services become more expensive.", "These goods have one world price, so lower productivity gives lower wages. A haircut needs as many hours as before, so services become cheaper."),
                "θ": ("A larger part of the basket crosses borders", "A smaller part of the basket crosses borders", "Only the prices of services differ between the countries, so their part of the basket decides."),
            },
        )  # fmt: skip

    def _draw_data(self, country: str | None = None) -> Graph:
        """The price level and GDP per person of real countries: the Penn effect."""
        real = self.true and self.true.real
        return prices_and_income(country or (real.country if real else "Bolivia"), real)


def prices_and_income(country: str, real: Real | None = None) -> Graph:
    """Are prices higher in richer countries? One point for each country, and the line of least squares in logs."""
    table = real.table if real else world()
    year = real.end if real and real.end else LAST
    me = find(country, table)
    keep = (me, *(real.mine if real else ()))
    t = across(table, year, year, {"price": ("price_level", "last"), "gdp": ("gdp_per_person", "last")}, keep=keep)
    names = list(t.index)
    find(me, table, names, f" in {year}")
    slope, constant, fit = fitted(np.log2(t.gdp), np.log2(t.price))
    d, places = cloud(me, names, {}, None)
    xs, ys = d.table("gdp", [clean(float(f"{v:.5g}")) for v in t.gdp]), d.table("price", [clean(float(f"{v:.4g}")) for v in t.price])
    said = d.table("line", [clean(float(f"{2 ** (constant + slope * np.log2(v)):.4g}")) for v in t.gdp])
    low, high = float(np.log2(t.gdp.min())) - 0.3, float(np.log2(t.gdp.max())) + 0.5
    bottom, top = min(-3.2, float(np.log2(t.price.min())) - 0.3), max(0.9, float(np.log2(t.price.max())) + 0.4)
    d.line([low, high], [constant + slope * low, constant + slope * high], INK, "the line of least squares", width=1.8)
    x, y, line = (pick(d.now("me"), i) for i in (xs, ys, said))
    named_points(d, calc("log2", xs), calc("log2", ys), names, [[round(float(a)), round(float(b), 3)] for a, b in zip(t.gdp, t.price, strict=True)], "GDP per person: $%{customdata[0]:,}<br>price level: %{customdata[1]:.2f} times the United States",
                 words("<b>", NAME, "</b><br>GDP per person: $", calc("round", x), "<br>price level: ", y, " times the United States"))  # fmt: skip
    ticks = [1000 * 4**k for k in range(4) if low <= np.log2(1000 * 4**k) <= high]
    heights = [v for v in (0.125, 0.25, 0.5, 1, 2, 4) if bottom <= np.log2(v) <= top]
    d.layout["xaxis"] = axis("GDP per person (US dollars of 2021, PPPs, ratio scale)", range=[low, high], tickvals=[float(np.log2(v)) for v in ticks], ticktext=[f"{v:,}" for v in ticks], zeroline=False)
    d.layout["yaxis"] = axis("Price level (United States = 1, ratio scale)", range=[bottom, top], tickvals=[float(np.log2(v)) for v in heights], ticktext=[show(v) for v in heights], zeroline=False)
    d.layout["margin"] |= {"r": 24}
    off = calc("*", calc("-", calc("/", y, line), 1), 100)
    twice_ = 100 * (2**slope - 1)
    twice = "about the same" if abs(twice_) < 3 else f"about {show(round(abs(twice_)))} percent {'higher' if twice_ > 0 else 'lower'}"
    first = words(
        f"In {year}, a basket that costs 100 dollars in the United States costs ", tenth(calc("*", y, 100)), " dollars in ", THE_NAME, ", at the exchange rate. The line has the slope ", show(round(slope, 2)).replace("-", "−"), ": a country with twice the GDP per person had prices that were ", twice, ". ",
        "Prices in ", THE_NAME, " were ", tenth(calc("size", off)), if_positive(off, " percent above", " percent below"), " the line.",
    )  # fmt: skip
    own = real is not None and real.country in real.mine
    d.source = (
        f"The line of least squares describes the pattern of {len(names)} countries (R² = {show(round(fit, 2))}). It does not show what causes it. Countries with at least 1 million people, without Venezuela, because {LEFT_OUT['Venezuela']}. "
        f"Data: {f'{OWN} for {the(me)}; the other countries: ' if own else ''}{real.source('price_level') if real and not own else _penn()}"
    )
    return d.finish(f"Prices and income in {len(names)} countries", d.story([], [], "Which countries are far from the line? What could make their prices high or low?", [], first), [], [], "each point is a country, and both axes have a ratio scale", places=places, height=480)  # fmt: skip


def _penn() -> str:
    from pymacro102._data import PENN

    return PENN


def purchasing_power(
    P: float = Usual(100), P_w: float = Usual(92), E: float = Usual(1), a: float | None = None, theta: float | None = None, name: str | None = None,
    country: str | None = None, year: int | None = None, data: object = None,
) -> PurchasingPower:  # fmt: skip
    """Purchasing power parity, Chapter 20: the exchange rate at which a basket costs the same in two countries, and the real exchange rate RER = E P / P_w.

    pm.purchasing_power().plot()                         the price of the basket for each exchange rate
    pm.purchasing_power().change(E=0.8).plot()           a weaker currency makes the basket cheaper for foreigners
    pm.purchasing_power(a=4).plot()                      a country that is more productive in goods that cross borders
    pm.purchasing_power().change(a=4).plot("services")   why prices are higher in rich countries

    With true data:

    bolivia = pm.purchasing_power(country="Bolivia")     prices of Bolivia, compared with the United States
    bolivia.plot("data")                                 the price level and GDP per person of all countries
    bolivia.sources()                                    where each number comes from

    P: price of the basket at home, in own money
    P_w: price of the same basket abroad, in foreign money
    E: exchange rate, the foreign money for one unit of own money. When E rises, the own currency is stronger.
    a: productivity in goods that cross borders compared with services, relative to the other country, such as 4.
        Without it, the two baskets cost the same in the long run.
    theta: share of the goods that cross borders in the basket, such as 0.5. It goes together with a, and without it, it is 0.5.
    name: the name of the economy
    country: a real country, such as "Japan" or "JPN". Then the data set P and E, and the other country is the United States.
        P_w is a basket for 100 dollars, and P is the price of the same basket in the national currency.
    year: the year of the data, such as 2010. Without it, the last year with data.
    data: your own table, with the columns year, price_level (United States = 1), and exchange_rate (national currency for one US dollar)

    The table of the data has the exchange rate as national currency for one dollar, and E is one divided by it.
    The graphs are "prices", "services", and "data".
    """
    if (a is None) and theta is not None:
        raise ValueError("theta goes together with a. Give a too, such as a=4.")
    more = {} if a is None else {"a": a, "θ": 0.5 if theta is None else theta}
    if country is not None or data is not None or year is not None:
        refuse(country, data, P=P, P_w=P_w, E=E)
        real, year = one_year(country, year, data, "price_level", "exchange_rate")
        real.need("price_level", "exchange_rate")
        level_, rate = (float(real.rows[c].iloc[0]) for c in ("price_level", "exchange_rate"))
        facts: dict[str, Fact | None] = {
            "P": real.fact(100 * level_ * rate, f"the price, in the national currency, of a basket that costs 100 dollars in the United States, {year}", [year], "price_level", "exchange_rate"),
            "E": real.fact(1 / rate, f"one divided by the exchange rate of {year}, {show(clean(float(f'{rate:.4g}')))} units of the national currency for one US dollar", [year], "exchange_rate"),
        }  # fmt: skip
        made = PurchasingPower.make(name or real.country, P=facts["P"], P_w=100, E=facts["E"], **more)
        made.meaning = made.meaning | {"P": "price of the basket at home, in the national currency", "P_w": "price of the basket in the United States, in dollars", "E": "exchange rate, US dollars for one unit of the national currency", "P_f": "price of the basket at home, in dollars", "RER": "real exchange rate, the price level compared with the United States"}
        euro = EURO.get(real.country, 0) if real.country not in real.mine else 0
        before = f" The data count in euros in all years. People in {the(real.country)} used another money before {euro}, so nobody saw the prices and the exchange rate of {year} in this form." if year < euro else ""
        return real.tell(made, facts, before.strip() + (" " if before else "") + "The basket is the whole GDP, so it also has goods and services that never cross a border. The exchange rate is the average of the year.", {"P_w": "100 dollars, a round number for the basket"})
    return PurchasingPower.make(name or "Islandia", P=P, P_w=P_w, E=E, **more)


__all__ = ["PurchasingPower", "purchasing_power"]
