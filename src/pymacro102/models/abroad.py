"""The exchange rate and the open economy of Chapter 20."""

from __future__ import annotations

import re

from pymacro102._draw import Drawing
from pymacro102._facts import Real, Usual, refuse
from pymacro102._live import Graph, calc, if_positive, level, words
from pymacro102._look import BLUE, GAP, INK, SHIFT, axis
from pymacro102._say import first_of, hundredth, is_at, tenth
from pymacro102._words import show, the
from pymacro102.models._make import Book, bar, dated
from pymacro102.models.abroaddata import (
    BASKET,
    currency_beside_data,
    exchange_numbers,
    in_the_data,
    peg_beside_data,
    peg_note,
    peg_numbers,
    without_a_peg,
)
from pymacro102.models.asad import ASAD, Other
from pymacro102.models.shortrun import GAP_NAME, ZERO, at_ends, ends_of, level_low, room
from pymacro102.models.shortrundata import (
    first_of_years,
    inflation_before,
    open_economy_beside_data,
    partner_of,
    rate_abroad,
    record,
)

NO_YEARS = "The difference of the interest rates lasts for zero years, so the exchange rate stays at its value of the long run."
SAME_RATES = "The two interest rates are equal, so there is no gain in any year, and the exchange rate does not react."
QUOTED = "The exchange rate is the foreign money for one unit of the own currency. When it rises, the own currency appreciates."
E_AXIS = "Exchange rate, E (foreign money per unit)"


def about(x: object) -> dict:
    """One decimal place, and two for a number that would become zero."""
    return if_positive(calc("-", calc("size", x), 0.05), tenth(x), hundredth(x))

# The exchange rate ---------------------------------------------------------------------------------


class ExchangeRate(Book):
    """The nominal and the real exchange rate, in the long run and in the short run."""

    function = "exchange_rate"
    keywords = ("P", "P_w", "i", "i_w", "n", "π", "π_w")
    arguments = {"π": "pi", "π_w": "pi_w"}
    also = {"pi_w": "π_w"}
    example = "E = E_bar ((1 + i) / (1 + i_w))^n"
    positive = ("P", "P_w")
    limits = {
        "i": (-0.05, 1, "It is a fraction, so 5 percent is i=0.05."),
        "i_w": (-0.05, 1, "It is a fraction, so 5 percent is i_w=0.05."),
        "n": (0, 20, "It is a number of years from 0 to 20."),
        "π": (-0.2, 1, "It is a fraction, so 2 percent is pi=0.02."),
        "π_w": (-0.2, 1, "It is a fraction, so 2 percent is pi_w=0.02."),
    }
    whole = ("n",)
    meaning = {
        "P": "price level of this country",
        "P_w": "price level abroad",
        "i": "interest rate of this country",
        "i_w": "interest rate abroad",
        "n": "years that the difference of the interest rates lasts",
        "π": "inflation of this country",
        "π_w": "inflation abroad",
        "E_bar": "exchange rate in the long run (foreign money per unit)",
        "E": "exchange rate today (foreign money per unit)",
        "RER": "real exchange rate today",
        "g_E": "growth rate of the exchange rate in the long run",
    }
    shown = {"P": bar("P"), "P_w": (r"\bar{P}^w", "P\u0304<sup>w</sup>"), "i": dated("i"), "i_w": ("i^w", "i<sup>w</sup>"), "π_w": (r"\pi^w", "π<sup>w</sup>"), "E_bar": bar("E"), "E": dated("E"), "g_E": ("g_E", "g<sub>E</sub>")}
    rows = ["E_bar = P_w / P", "E = E_bar ((1 + i) / (1 + i_w))^n", "RER = E P / P_w", "g_E = (1 + π_w) / (1 + π) − 1"]
    axes = (("i", "E"), ("i_w", "E"), ("P", "E_bar"), ("P_w", "E_bar"), ("i", "RER"), ("n", "E"))
    reach = {"P": 3.0, "P_w": 3.0, "i": (0.0, 0.12), "i_w": (0.0, 0.12), "n": (0.0, 10.0), "π": (0.0, 0.1), "π_w": (0.0, 0.1)}
    graphs = {"interest rate": "_draw_interest", "path": "_draw_path", "long run": "_draw_long"}
    path_graph = "long run"
    speak = "level"
    main = "E"
    called = "exchange_rate"
    real_letters = ("P", "i", "i_w", "π", "π_w")
    WHY = {
        "i": ("The central bank raises the interest rate", "The central bank cuts the interest rate", "Bonds of this country pay more than before, so investors buy its currency, and it appreciates at once.", "Bonds of this country pay less than before, so investors sell its currency, and it depreciates at once."),
        "i_w": ("The interest rate abroad rises", "The interest rate abroad falls", "Foreign bonds pay more than before, so investors sell the currency of this country, and it depreciates at once.", "Foreign bonds pay less than before, so investors buy the currency of this country, and it appreciates at once."),
        "n": ("The difference of the interest rates lasts longer", "The difference of the interest rates ends earlier", "The gain of each year is added up, so the exchange rate has to react more strongly.", "The gain of each year is added up, so the exchange rate reacts less strongly."),
        "P": ("Prices in this country are higher", "Prices in this country are lower", "In the long run, a basket of goods has the same price in both countries, so each unit of the currency buys less foreign money.", "In the long run, a basket of goods has the same price in both countries, so each unit of the currency buys more foreign money."),
        "P_w": ("Prices abroad are higher", "Prices abroad are lower", "In the long run, a basket of goods has the same price in both countries, so each unit of the currency buys more foreign money.", "In the long run, a basket of goods has the same price in both countries, so each unit of the currency buys less foreign money."),
    }  # fmt: skip

    def _shown(self, models: list) -> tuple[list, str]:
        return models, QUOTED

    def _plot(self, graph: str | None, x: str | None, y: str | list[str] | None) -> Graph:
        made = super()._plot(graph, x, y)
        if y == "RER" and made._picture.steps:  # the price levels are in this equation, and they cancel out
            begin = made._picture.steps["first"]["text"]["parts"]
            begin[:] = [re.sub(r" A change of (.+?) (shifts|shifts or turns) the whole", self._real, p) if isinstance(p, str) else p for p in begin]
        return made

    @staticmethod
    def _real(found: re.Match) -> str:
        names = [i for i in re.split(r", | or ", found[1]) if i not in ("P", "P_w")]
        names = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " or " + names[-1]
        return f" A change of P or P_w does not change the real exchange rate, because the nominal one moves against it. A change of {names} {found[2]} the whole"

    def _draw_interest(self) -> Graph:
        """The exchange rate for every interest rate: uncovered interest parity, equation (7)."""
        d = Drawing(self)
        base = d.start_values("E_bar") if self._before is not None else self["E_bar"]
        ends = [if_positive(calc("+", calc("least", d.now("i"), d.start("i")), 1e-9), 0, -0.05), level(0.12, calc("most", d.now("i"), d.start("i")))]
        d.line(ends, [d.now("E_bar")] * 2, INK, "exchange rate in the long run: %{y:.4~g}", width=1.4, dash="dot")
        d.note(ends[1], d.now("E_bar"), "long run", INK, xanchor="right", yanchor="top", yshift=-2)
        low, high = (d.now("E", at={"i": e}) for e in ends)
        still = first_of(
            (calc("-", d.now("n"), 4.5), "Raise i by one percentage point. How much stronger is the currency?"),
            (calc("-", d.now("i_w − i"), 0.0099), "Move n to 5. How much weaker is the currency?"),
            otherwise="Raise i by one percentage point, and then n to 5. How much stronger is the currency?",
        )  # fmt: skip
        reasons = {i: (*self.WHY[i][:2], *(self._why(d, i, told, True) for told in self.WHY[i][2:])) for i in self.WHY}
        made = d.curve("i", "E", ends=ends, height=[calc("*", calc("least", low, 0.9 * base), 0.97), calc("*", calc("most", high, 1.1 * base), 1.03)], title=words("The exchange rate of ", d.place()), still=still, reasons=reasons)  # fmt: skip
        made._picture.layout["yaxis"]["title"]["text"] = E_AXIS
        gap = calc("*", calc("-", calc("/", d.now("E"), d.now("E_bar")), 1), 100)
        begin, data_ = "In the model, the currency is " if self.true is not None else "The currency is ", in_the_data(self, d)
        told = if_positive(calc("-", calc("size", gap), 5e-3), words(begin, about(calc("size", gap)), if_positive(gap, " percent stronger", " percent weaker"), " than in the long run."), if_positive(calc("-", 0.5, d.now("n")), NO_YEARS, "The two interest rates are equal, so the exchange rate is at its value of the long run."))
        made._picture.story["first"] = words(told, data_) if data_ else told
        return made

    def _draw_data(self) -> Graph:
        """The value of a real currency in dollars, and what the two inflation rates alone would give."""
        return currency_beside_data(self)

    def _why(self, d: Drawing, i: str, told: str, after: bool = False) -> object:
        """Why the exchange rate reacts to this change, for the interest rates of now. With `after`, also what comes next."""
        if i not in ("i", "i_w", "n"):
            return told
        gap = d.now("i − i_w")
        same, never = is_at(gap, 0), calc("-", 0.5, d.now("n"))
        if after:
            told = words(told, first_of(
                (same, " Now the two interest rates are equal, so the exchange rate is at its value of the long run."),
                otherwise=words(" From this value, the currency is expected to ", if_positive(gap, "depreciate, and this loss", "appreciate, and this gain"), " makes the two returns equal. This is uncovered interest parity."),
            ))  # fmt: skip
        else:  # over the years, the dashed line is the same year without the change
            for way, there in (("appreciates", "stronger"), ("depreciates", "weaker")):
                told = told.replace(f"it {way} at once", f"it is {there} in year 0 than without this change")
        if i == "n":
            return first_of((same, SAME_RATES), (never, NO_YEARS), otherwise=told)
        return if_positive(never, NO_YEARS, told)

    def _draw_path(self) -> Graph:
        """The exchange rate over the years: a jump at once, and then a slow way back."""
        d = Drawing(self)
        n = 12
        letters = ["i", "i_w", "n", "P", "P_w"]
        years = list(range(-2, n + 1))

        def of(f) -> list:
            return [f("E_bar") if t < 0 else f(f"E_bar ((1 + i) / (1 + i_w))^max(0, n − {t})") for t in years]

        now, old = of(d.now), of(d.start)
        d.timed = True
        dots = {"mode": "lines+markers", "marker": {"size": 7}}
        d.line([-2.3, n + 0.3], [d.now("E_bar")] * 2, INK, "exchange rate in the long run: %{y:.4~g}", width=1.4, dash="dot")
        d.old(years, old, now, BLUE, "year %{x}<br>exchange rate: %{y:.4~g}")
        d.line(years, now, BLUE, "year %{x}<br>exchange rate: %{y:.4~g}", **dots)
        base = d.start_values("E_bar") if self._before is not None else self["E_bar"]
        most, least = calc("most", calc("max", now), calc("max", old)), calc("least", calc("min", now), calc("min", old))
        d.layout["xaxis"] = axis("Year (the interest rates change in year 0)", range=[-2.3, n + 0.3], dtick=2, zeroline=False)
        d.layout["yaxis"] = axis(E_AXIS, range=[calc("least", 0.96 * base, calc("*", least, 0.99)), calc("most", 1.04 * base, calc("*", most, 1.01))])
        d.note(-2.2, d.now("E_bar"), "long run", INK, xanchor="left", yanchor=if_positive(calc("-", d.now("E"), calc("-", d.now("E_bar"), 1e-9)), "top", "bottom"), yshift=if_positive(calc("-", d.now("E"), calc("-", d.now("E_bar"), 1e-9)), -3, 3))
        jump = calc("*", calc("-", calc("/", d.now("E"), d.now("E_bar")), 1), 100)
        first = if_positive(calc("-", calc("size", jump), 5e-3), words("In the model, the currency " if self.true is not None else "In year 0, the currency ", if_positive(jump, "appreciates", "depreciates"), " by ", about(calc("size", jump)), " percent in year 0. Then it " if self.true is not None else " percent. Then it ", if_positive(jump, "depreciates", "appreciates"), " by about ", about(calc("size", self._each_year(d))), " percent a year, until it is back at ", d.now("E_bar"), " in year ", d.now("n"), "."), words("The exchange rate stays at its value of the long run, ", d.now("E_bar"), "."))  # fmt: skip
        if data_ := in_the_data(self, d):
            first = words(first, data_)
        self._jump_steps(d, letters, n)
        gap, lasts = d.now("i − i_w"), calc("-", d.now("n"), 0.5)
        low = calc("-", 0.0599, calc("most", d.now("i"), d.now("i_w")))
        still = first_of(
            (calc("*", is_at(gap, 0), -1), first_of(
                (calc("*", lasts, -1), "Move n to 5. Why does the exchange rate react in year 0?"),
                (gap, "Why does the currency depreciate after its jump in year 0?"),
                otherwise="Why does the currency appreciate after its fall in year 0?",
            )),
            otherwise=words(if_positive(low, "Raise i to 0.06", "Move i above i_w"), if_positive(calc("-", 1.5, d.now("n")), " and n to 5", ""), ". Why does the currency depreciate after its jump in year 0?"),
        )  # fmt: skip
        return d.finish(words("The exchange rate of ", d.place(), " over the years"), d.story([], letters, still, [], first), d.sliders(letters), [*d.equation("E_bar"), *d.equation("E")])  # fmt: skip

    def _each_year(self, d: Drawing) -> dict:
        """The change of the currency in each year after the jump, in percent: it takes away the difference of the interest."""
        return calc("*", calc("-", d.now("(1 + i_w) / (1 + i)"), 1), 100)

    def _jump_steps(self, d: Drawing, letters: list[str], n: int) -> None:
        from pymacro102._steps import Steps, both, change, differ, instead, moves

        s = Steps(d, ())
        s.start("Start", words("The exchange rate is ", d.start("E"), " in year 0, and ", d.start("E_bar"), " in the long run."))
        for i in letters:
            s.round([i])
            up, down, more, less = *self.WHY[i][:2], *(self._why(d, i, told) for told in self.WHY[i][2:])
            why = words(moves(d, i, words(up, ": ", change(d, i), ". "), words(down, ": ", change(d, i), ". ")))
            with s.drawn():
                s.arrow([0, 0], [d.start("E"), d.now("E")], "shift")
            s.step("plain", "At once", words(why, moves(d, i, more, less), " ", instead("In year 0, the exchange rate", d.start("E"), d.now("E")), "."), again="Now the next change.")
            back = self._each_year(d)
            s.step("end", "The years after", words("Each year, ", if_positive(back, "the currency appreciates", "the currency depreciates"), " by about ", about(calc("size", back)), " percent. This is about the difference between the two interest rates, so both bonds give the same return in every year. This is uncovered interest parity. In year ", d.now("n"), ", the exchange rate is ", d.now("E_bar"), "."), both(differ(d.now("i"), d.now("i_w")), calc("-", d.now("n"), 0.5)))
            s.step("end", "The years after", NO_YEARS, both(differ(d.now("i"), d.now("i_w")), calc("-", 0.5, d.now("n"))))
            s.step("end", "The years after", words("The two interest rates are equal, so the exchange rate stays at ", d.now("E_bar"), "."), calc("-", 1e-9, calc("size", d.now("i − i_w"))))
        s.finish()

    def _draw_long(self) -> Graph:
        """The exchange rate of the long run over the years: purchasing power parity, equation (4)."""
        d = Drawing(self)
        n = 25
        letters = ["π", "π_w", "P", "P_w"]
        years = list(range(n + 1))
        d.timed = True

        def of(f, t: int) -> dict:
            return f(f"E_bar ((1 + π_w) / (1 + π))^{t}")

        now, old = [of(d.now, t) for t in years], [of(d.start, t) for t in years]
        d.old(years, old, now, BLUE, "year %{x}<br>exchange rate: %{y:.4~g}")
        d.line(years, now, BLUE, "year %{x}<br>exchange rate: %{y:.4~g}")
        top = calc("most", calc("most", now[0], now[-1]), calc("most", old[0], old[-1]))
        d.layout["xaxis"] = axis("Year", range=[0, n])
        d.layout["yaxis"] = axis(E_AXIS, range=[0, calc("*", top, 1.2)])
        d.layout["margin"] |= {"r": 24}
        change_ = calc("*", d.now("g_E"), 100)
        end = calc("*", calc("-", calc("/", now[-1], now[0]), 1), 100)
        first = if_positive(calc("-", calc("size", change_), 5e-3), words("Inflation in this country is ", if_positive(change_, "lower", "higher"), " than abroad, so in the model the currency " if self.true is not None else " than abroad, so the currency ", if_positive(change_, "gains", "loses"), " about ", about(calc("size", change_)), f" percent of its value a year. After {n} years, it buys ", tenth(calc("size", end)), if_positive(end, " percent more", " percent less"), " foreign money."), "Inflation is the same in both countries, so the exchange rate stays the same.")  # fmt: skip
        from pymacro102._steps import Steps, change, instead, moves

        why = {"π": ("Inflation in this country is higher", "Inflation in this country is lower"), "π_w": ("Inflation abroad is higher", "Inflation abroad is lower"), "P": self.WHY["P"][:2], "P_w": self.WHY["P_w"][:2]}
        s = Steps(d, ())
        s.start("Start", words("The exchange rate is ", old[0], " in year 0 and ", old[-1], f" in year {n}."))
        for i in letters:
            s.round([i])
            told = words(moves(d, i, words(why[i][0], ": ", change(d, i), ". "), words(why[i][1], ": ", change(d, i), ". ")))
            for t in (0, n):
                with s.drawn():
                    s.arrow([t, t], [old[t], now[t]], "shift")
                more = "The exchange rate follows the two price levels in every year. This is purchasing power parity. " if t else told
                s.step("end" if t else "plain", f"Year {t}", words(more, instead(f"In year {t}, the exchange rate", old[t], now[t]), "."), again=None if t else "Now the next change.")
        s.finish()
        return d.finish(words("The exchange rate of ", d.place(), " in the long run"), d.story([], letters, if_positive(is_at(d.now("π"), 0.04), "Move pi to 0.02. How much foreign money does the currency buy after 25 years?", "Move pi to 0.04. How much foreign money does the currency buy after 25 years?"), [], first), d.sliders(letters), [*d.equation("E_bar"), *d.equation("g_E")])  # fmt: skip


def exchange_rate(
    P: float = Usual(100), P_w: float = Usual(92), i: float = Usual(0.05), i_w: float = Usual(0.05), n: int = 1, pi: float = Usual(0.02), pi_w: float = Usual(0.02), name: str | None = None,
    country: str | None = None, start: int | None = None, end: int | None = None, data: object = None,
) -> ExchangeRate:  # fmt: skip
    """The exchange rate of Chapter 20: the foreign money that one unit of the currency of this country buys.

    pm.exchange_rate().plot()                               the exchange rate for every interest rate
    pm.exchange_rate(n=5).change(i=0.06).plot("path")       a higher interest rate for five years
    pm.exchange_rate().change(pi=0.04).plot("long run")     more inflation than abroad
    pm.exchange_rate().change(P=120).table()                higher prices, and the exchange rate of the long run

    With true data:

    japan = pm.exchange_rate(country="Japan")               Japan and the United States: prices, interest rates, and inflation
    japan.plot("data")                                      the value of the yen, and what relative prices alone would give
    pm.exchange_rate().plot("data", country="Bolivia")      the same graph for another country
    japan.sources()                                         where each number comes from

    Rates are fractions: 0.05 is 5 percent. When E rises, the currency of this country appreciates.

    P, P_w: price level of this country and abroad
    i, i_w: interest rate of this country and abroad
    n: how many years the difference of the interest rates lasts
    pi, pi_w: inflation of this country and abroad, for the long run
    name: the name of the economy
    country: a real country, such as "Japan" or "JPN". The country abroad is then the United States. P_w is 100 dollars, and P is
        what the same goods cost in the currency of the country in the last year of the data. i and i_w are the short-term
        interest rates of that year (51 countries; elsewhere both keep the value of the book). pi and pi_w are averages of the years.
    start, end: the first and the last year of the data. Without them, all years since 2000.
    data: your own table, with the columns year, exchange_rate (national currency for one US dollar), price_level (United States = 1),
        inflation, and, if you have it, short_rate (both percent a year)

    The graphs are "interest rate", "path", "long run", and with a country also "data".
    """
    if country is not None or data is not None or start is not None or end is not None:
        refuse(country, data, P=P, P_w=P_w, i=i, i_w=i_w, pi=pi, pi_w=pi_w)
        real = Real(country, start, end, data, since=2000)
        real.need("exchange_rate", "price_level", "inflation")
        facts, _ = exchange_numbers(real)
        found = {"i": i, "i_w": i_w} | {k: v for k, v in facts.items() if v is not None}
        made = ExchangeRate.make(name or real.country, P=found["P"], P_w=BASKET, i=found["i"], i_w=found["i_w"], n=n, π=found["π"], π_w=found["π_w"])
        return real.tell(made, facts, "E is in US dollars for one unit of the currency.", {"P_w": "100 US dollars, for the goods with the price P"})
    return ExchangeRate.make(name or "Islandia", P=P, P_w=P_w, i=i, i_w=i_w, n=n, π=pi, π_w=pi_w)


# A fixed exchange rate -----------------------------------------------------------------------------


class CurrencyPeg(Book):
    """The interest rate and the price level that a fixed exchange rate allows."""

    function = "currency_peg"
    keywords = ("i_w", "fall", "P_w", "E_fix")
    example = "i = (1 + i_w) / (1 − fall) − 1"
    positive = ("P_w", "E_fix")
    limits = {
        "i_w": (-0.05, 1, "It is a fraction, so 5 percent is i_w=0.05."),
        "fall": (0, 0.9, "It is the fall of the currency that investors expect, as a fraction: 10 percent is fall=0.1."),
    }
    meaning = {
        "i_w": "interest rate abroad",
        "fall": "fall of the currency that investors expect (as a fraction)",
        "P_w": "price level abroad",
        "E_fix": "fixed exchange rate (foreign money per unit)",
        "E_e": "exchange rate that investors expect (foreign money per unit)",
        "i": "interest rate that defends the peg",
        "P": "price level in the long run",
    }
    shown = {"i_w": ("i^w", "i<sup>w</sup>"), "fall": (r"\text{fall}", "fall"), "P_w": (r"\bar{P}^w", "P\u0304<sup>w</sup>"), "E_fix": (r"E_{\text{fix}}", "E<sub>fix</sub>"), "E_e": (r"E^e_{t+1}", "E<sup>e</sup><sub>t+1</sub>"), "i": dated("i"), "P": bar("P")}
    rows = ["E_e = E_fix (1 − fall)", "i = (1 + i_w) / (1 − fall) − 1", "P = P_w / E_fix"]
    axes = (("fall", "i"), ("i_w", "i"), ("P_w", "P"), ("E_fix", "P"))
    reach = {"i_w": (0.0, 0.12), "fall": (0.0, 0.3), "P_w": (50.0, 150.0), "E_fix": (0.5, 1.5)}
    graphs = {"interest rate": "_draw_interest", "price level": "_draw_prices"}
    main = "i"
    called = "currency_peg"
    real_letters = ("i_w", "fall", "E_fix")
    WHY = {
        "i_w": ("The interest rate abroad rises", "The interest rate abroad falls", "With a fixed exchange rate and free flows of money, both currencies must give the same expected return. So the central bank has to follow the rate abroad, also when its own economy needs something else.", "With a fixed exchange rate and free flows of money, both currencies must give the same expected return. So the central bank has to follow the rate abroad, also when its own economy needs something else."),
        "fall": ("Investors expect a larger fall of the currency", "Investors expect a smaller fall of the currency", "They hold the currency only when its interest rate pays for the fall. If the central bank does not pay so much, it loses its foreign reserves, and at the end the peg breaks.", "They hold the currency for a lower interest rate."),
        "P_w": ("Prices abroad are higher", "Prices abroad are lower", "With a fixed exchange rate, a basket of goods costs the same in both countries only when prices in this country follow.", "With a fixed exchange rate, a basket of goods costs the same in both countries only when prices in this country follow."),
        "E_fix": ("The central bank fixes a stronger currency", "The central bank fixes a weaker currency", "Each unit of the currency buys more foreign goods, so prices in this country have to be lower in the long run.", "Each unit of the currency buys fewer foreign goods, so prices in this country have to be higher in the long run."),
    }  # fmt: skip

    def _shown(self, models: list) -> tuple[list, str]:
        return models, QUOTED

    def _draw_data(self) -> Graph:
        """The interest rates of a real country and of the United States, and the exchange rate."""
        return peg_beside_data(self)

    def _draw_interest(self) -> Graph:
        """The interest rate that defends the peg, for every fall that investors expect."""
        d = Drawing(self)
        right = level(0.3, calc("most", d.now("fall"), d.start("fall")))
        d.line([0, right], [d.now("i_w")] * 2, INK, "interest rate abroad: %{y:.3~g}", width=1.4, dash="dot")
        d.note(right, d.now("i_w"), "interest rate abroad", INK, xanchor="right", yanchor="top", yshift=-2)
        made = d.curve("fall", "i", ends=(0, right), height=[level_low(d.now("i_w")), level(0.6, calc("*", d.now("i", at={"fall": right}), 1.1))], title=words("The interest rate that would fix the exchange rate of " if without_a_peg(self) else "The interest rate that defends the peg of ", d.place()), still="Move fall, the loss that investors expect. Which interest rate keeps them?", reasons=self.WHY)  # fmt: skip
        high = calc("*", calc("-", d.now("i"), d.now("i_w")), 100)
        away = without_a_peg(self)
        if away:
            begin = f"The exchange rate of {the(self.true.country)} was not fixed to the US dollar in {away}. If it were, "
            told = words(begin, if_positive(
                calc("-", high, 5e-3), words("the central bank would have to pay ", about(high), if_positive(is_at(about(high), 1), " percentage point", " percentage points"), " more than abroad for investors who expect such a fall."),
                "and if investors expected no fall of the currency, the interest rate would have to be the one abroad. The central bank would have no monetary policy of its own.",
            ))  # fmt: skip
            made._picture.story["first"] = told
            return made
        told = if_positive(calc("-", high, 5e-3), words("In the model, the central bank must pay " if self.true is not None else "The central bank must pay ", about(high), if_positive(is_at(about(high), 1), " percentage point", " percentage points"), " more than abroad, or it loses its foreign reserves."), "In the model, investors trust this peg, so the interest rate is the one abroad. The central bank has no monetary policy of its own." if self.true is not None else "Investors trust the peg, so the interest rate is the one abroad. The central bank has no monetary policy of its own.")
        made._picture.story["first"] = told
        return made

    def _draw_prices(self) -> Graph:
        """The price level of the long run follows the one abroad."""
        d = Drawing(self)
        still = if_positive(is_at(d.now("P_w"), 92), "Prices abroad rise by 25 percent: move P_w from 92 to 115. What happens at home in the long run?", "Move P_w up. What happens at home in the long run?")
        right = level(160, calc("most", d.now("P_w"), d.start("P_w")))
        return d.curve("P_w", "P", ends=(0, right), height=[0, level(180, calc("*", d.now("P", at={"P_w": right}), 1.05))], title=words("Prices with a fixed exchange rate in ", d.place()), still=still, reasons=self.WHY)  # fmt: skip


def currency_peg(
    i_w: float = Usual(0.05), fall: float = Usual(0), P_w: float = Usual(92), E_fix: float = Usual(0.92), name: str | None = None,
    country: str | None = None, start: int | None = None, end: int | None = None, data: object = None,
) -> CurrencyPeg:  # fmt: skip
    """A fixed exchange rate, Chapter 20: which interest rate and which price level it allows.

    pm.currency_peg().plot()                       a peg that investors trust
    pm.currency_peg().change(fall=0.1).plot()      investors expect a fall of 10 percent
    pm.currency_peg().change(i_w=0.06).plot()      the interest rate abroad rises
    pm.currency_peg().plot("price level")          prices follow the prices abroad

    With true data:

    bolivia = pm.currency_peg(country="Bolivia", start=2012)    years with a fixed exchange rate to the US dollar
    bolivia.plot("data")                                        both interest rates and the exchange rate over the years
    bolivia.sources()                                           where each number comes from

    Rates are fractions: 0.05 is 5 percent. Money moves freely between the two countries.

    i_w: interest rate abroad
    fall: the fall of the currency that investors expect. Zero means that they trust the peg.
    P_w: price level abroad
    E_fix: the exchange rate that the central bank promises
    name: the name of the economy
    country: a real country with a short-term interest rate, such as "Bolivia" or "BOL". The country abroad is then the United States.
        i_w is its average short-term interest rate, E_fix is the exchange rate of the last year, and P_w is 100 dollars. fall is
        the number that would explain why the own interest rate is higher. It also holds every other reason for a higher rate,
        such as risk. When the own rate is lower, fall stays at zero. The library does not check whether the country had a peg.
    start, end: the first and the last year of the data. Without them, all years since 2000.
    data: your own table, with the columns year, short_rate (percent a year), and exchange_rate (national currency for one US dollar)

    The graphs are "interest rate", "price level", and with a country also "data".
    """
    if country is not None or data is not None or start is not None or end is not None:
        refuse(country, data, i_w=i_w, P_w=P_w, E_fix=E_fix, fall=fall)
        real = Real(country, start, end, data, since=2000)
        real.need("short_rate", "exchange_rate")
        facts, _ = peg_numbers(real)
        made = CurrencyPeg.make(name or real.country, i_w=facts["i_w"], fall=0.0 if facts["fall"] is None else facts["fall"], P_w=BASKET, E_fix=facts["E_fix"])
        return real.tell(made, facts, peg_note(real), {"P_w": "100 US dollars, for the goods with the price P"})
    return CurrencyPeg.make(name or "Islandia", i_w=i_w, fall=fall, P_w=P_w, E_fix=E_fix)


# The open economy ----------------------------------------------------------------------------------


class OpenIS(Book):
    """The IS curve of an open economy: a higher interest rate also makes the currency stronger."""

    keywords = ("R", "R_w", "b_i", "b_nx", "a", "r_bar")
    example = "Y_tilde = a + b_nx (R_w − r_bar) − (b_i + b_nx) (R − r_bar)"
    positive = ("b_i",)
    limits = {"b_nx": (0, 20, "It is the fall of net exports for each point of the interest rate, so it is zero or more.")}
    meaning = {
        "R": "real interest rate (percent)",
        "R_w": "real interest rate abroad (percent)",
        "b_i": "sensitivity of investment to the interest rate",
        "b_nx": "sensitivity of net exports to the interest rate",
        "a": "aggregate demand shock (percent)",
        "r_bar": "marginal product of capital (percent)",
        "Y_tilde": "short-run output (percent)",
        "closed": "short-run output of a closed economy (percent)",
    }
    shown = {"R": dated("R"), "R_w": (r"\bar{R}^w", "R\u0304<sup>w</sup>"), "b_i": bar("b", "i"), "b_nx": bar("b", "nx"), "a": bar("a"), "r_bar": bar("r"), "Y_tilde": GAP_NAME, "closed": (r"\tilde{Y}^{\text{closed}}_t", "Ỹ<sub>closed</sub>")}
    rows = ["Y_tilde = a + b_nx (R_w − r_bar) − (b_i + b_nx) (R − r_bar)", "closed = a − b_i (R − r_bar)"]
    axes = (("R", "Y_tilde"),)
    reach = {"R": (0.0, 10.0), "R_w": (1.0, 9.0), "b_i": (0.5, 3.0), "b_nx": (0.0, 3.0), "a": (-6.0, 6.0), "r_bar": (1.0, 9.0)}
    graphs = {"diagram": "_draw_diagram"}
    main = "Y_tilde"

    def _draw_diagram(self) -> Graph:
        d = Drawing(self)
        ends = ends_of(d, "R", 0, 10)
        d.line(d.sweep("R", *ends, "R"), d.sweep("R", *ends, "closed"), GAP, "closed economy<br>Ỹ = %{x:.3~g}<br>R = %{y:.3~g}", width=1.6, dash="dot")  # the curve exchanges the two axes
        trades = calc("-", d.now("b_nx"), 1e-9)
        less = "Investment falls. The currency also becomes stronger, so exports are more expensive abroad and net exports fall too."
        more = "Investment rises. The currency also becomes weaker, so exports are cheaper abroad and net exports rise too."
        made = d.curve("R", "Y_tilde", flip=True, ends=ends, height=room(at_ends(d, "Y_tilde", "R", ends), -10, 10), title=words("The IS curve of the open economy ", d.place()),
            still="Move R up by 1 point. How much of the fall in output comes from net exports?", reasons={
                "R": ("The real interest rate rises", "The real interest rate falls", if_positive(trades, less, "Investment falls. Net exports do not react to the interest rate (b_nx = 0)."), if_positive(trades, more, "Investment rises. Net exports do not react to the interest rate (b_nx = 0).")), "R_w": tuple(if_positive(calc("-", d.now("b_nx"), 1e-9), w, f"The interest rate abroad is {k}, and net exports do not react to it") for w, k in zip(OPEN["R_w"], ("higher", "lower"), strict=True)) + ("",), "b_nx": (*OPEN["b_nx"], ""), "b_i": (*OPEN["b_i"], ""),
                "a": ("Households, firms, the government, or foreigners want to buy more at every interest rate", "Households, firms, the government, or foreigners want to buy less at every interest rate", ""),
                "r_bar": ("The marginal product of capital is higher", "The marginal product of capital is lower", ""),
            })  # fmt: skip
        made._picture.legend = [*made._picture.legend, {"mark": "dots", "text": "closed economy", "color": GAP, "show": True}]
        story = made._picture.story
        story["notes"] = [*story["notes"], {"moved": [i for i in self.keywords if i in d.now_numbers], "text": words("In a closed economy, short-run output would be ", d.now("closed"), " percent.")}]
        return made


OPEN = {
    "R_w": ("The interest rate abroad is higher, so the currency of this country becomes weaker, and net exports rise", "The interest rate abroad is lower, so the currency of this country becomes stronger, and net exports fall"),
    "b_nx": ("Net exports react more strongly to the interest rate", "Net exports react less strongly to the interest rate"),
    "b_i": ("Investment reacts more strongly to the interest rate", "Investment reacts less strongly to the interest rate"),
}  # fmt: skip


YEARS = 9  # how long the shocks last when nobody says it, in the short form and in the typed one


class OpenEconomy(ASAD):
    """The AS/AD framework with net exports: a change of the interest rate abroad is a demand shock."""

    base_of_data = ("r_bar",)  # the interest rate abroad from the data starts at this number
    function = "open_economy"
    keywords = ("R_w", "years of a", "a", "o", "b_nx", "b_i", "π_bar", "m", "ν", "r_bar", "past π")
    arguments = {"π_bar": "pi_bar", "ν": "nu", "past π": "pi_start", "years of a": "years"}
    optional: dict[str, object] = {}
    example = "Y_tilde = a + b_nx (R_w − r_bar) − (b_i + b_nx) m (π − π_bar)"
    positive = ("b_i", "ν")
    waits: dict[str, str] = {}
    limits = {
        "years of a": (1, 20, "It is a number of years from 1 to 20."),
        "b_nx": (0, 20, "It is the fall of net exports for each point of the interest rate, so it is zero or more."),
    }
    meaning = ASAD.meaning | {
        "R_w": "real interest rate abroad from year 1 (percent)",
        "years of a": "years that the shocks from abroad and to demand last",
        "b_nx": "sensitivity of net exports to the interest rate",
        "b_i": "sensitivity of investment to the interest rate",
        "b": "sensitivity of output to the interest rate",
        "NX": "net exports compared with the steady state (percent)",
    }
    shown = {k: v for k, v in ASAD.shown.items() if k not in ("f",)} | {"R_w": (r"\bar{R}^w", "R\u0304<sup>w</sup>"), "b_i": bar("b", "i"), "b_nx": bar("b", "nx"), "NX": (r"\frac{\Delta NX_t}{\bar{Y}_t}", "ΔNX<sub>t</sub>/Y\u0304<sub>t</sub>")}
    axes = (("R_w", "Y_tilde"), ("b_nx", "Y_tilde"), ("m", "Y_tilde"))
    reach = {k: v for k, v in ASAD.reach.items() if k not in ("f", "b")} | {"R_w": (1.0, 9.0), "b_nx": (0.0, 3.0), "b_i": (0.5, 3.0), "r_bar": (1.0, 9.0)}
    graphs = {"diagram": "_draw_diagram", "path": "_draw_path", "loop": "_draw_loop", "interest rate": "_draw_rate", "is curve": "_draw_is", "net exports": "_draw_exports"}
    called = "open_economy"
    real_letters = ("R_w", "years of a", "past π")
    demand = "a + b_nx (R_w − r_bar)"
    turning = {i: OPEN[i] for i in ("b_nx", "b_i")}
    shifting = {"R_w": OPEN["R_w"]}

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        return [
            "b = b_i + b_nx", "Y_tilde = a + b_nx (R_w − r_bar) − b m (π − π_bar)", "π = past π + ν Y_tilde + o", "R = r_bar + m (π − π_bar)", "i = R + π",
            "NX = b_nx (R_w − r_bar) − b_nx m (π − π_bar)", "share = 1 / (1 + b m ν)", "sacrifice = 1 / ν",
        ]  # fmt: skip

    def _plan(self) -> dict:
        plan = super()._plan()
        last = "years of a" if "years of a" in self._numbers else YEARS  # as in the short form
        if "a" in plan:
            plan["a"] = plan["a"] | {"last": last}
        if {"R_w", "r_bar"} <= set(self._numbers):  # before and after the shock, both interest rates are equal
            plan["R_w"] = {"first": 1, "last": last, "rest": "r_bar"}
        return plan

    def _draw_data(self) -> Graph:
        return open_economy_beside_data(self)

    def first_shock(self, d: Drawing) -> object:
        return "The interest rate abroad rises: move R_w up by 2 points. What happens to output in year 1, and what happens when the shock is over?"

    def _rates(self) -> list[tuple[str, str, str]]:
        return [*super()._rates(), ("R_w", SHIFT, "real rate abroad, R<sup>w</sup>")]

    def _rates_name(self, d: Drawing) -> tuple[object, str]:
        return words("The interest rates in ", d.place(), " and abroad"), "Interest rate (percent)"

    def _another_rate(self, d: Drawing) -> object:
        return words(" The real rate abroad is ", d.now("R_w", year=1), " percent.", self._made_with(d, " "))

    def over(self, d: Drawing, at: dict, was: dict) -> object:
        far = lambda when_: calc("size", calc("-", d.now("R_w", **when_), d.now("r_bar")))  # noqa: E731
        ends = calc("least", calc("-", far(was), 1e-6), calc("-", 1e-6, far(at)))
        return if_positive(ends, words("The shock from abroad is over: the interest rate abroad is ", d.now("r_bar"), " percent again. "), "")

    def _line(self) -> str:
        return "AD curve: Ỹ<sub>t</sub> = ā + b̄<sub>nx</sub> (R̄<sup>w</sup> − r̄) − (b̄<sub>i</sub> + b̄<sub>nx</sub>) m̄ (π<sub>t</sub> − π̄)"

    def _made_with(self, d: Drawing | Other, before: str = "") -> object:
        """R_w of the data is r_bar plus a change, so another r_bar without another R_w is also another shock from abroad."""
        if self.true is None or "R_w" not in self.true.facts:
            return ""
        base = self.true.real.r_bar
        return if_positive(
            calc("-", calc("size", calc("-", d.now("r_bar"), base)), 1e-9),
            words(f"{before}R_w was made from the data with r_bar = {show(base)}. With another r_bar, move R_w by the same number of points, or the shock from abroad changes too."), "",
        )  # fmt: skip

    def _draw_is(self) -> Graph:
        """The IS curve with and without the channel of trade, Figure 20.4."""
        first = self._before or self

        def curve(m: OpenEconomy) -> OpenIS:
            return OpenIS.make(self.place, R=first["r_bar"], **{i: m[i] for i in ("R_w", "b_i", "b_nx", "a", "r_bar")})

        made = curve(self)
        made._before = curve(first) if self._before is not None else None
        return made._draw_diagram()

    def _draw_exports(self) -> Graph:
        """Net exports over the years: they rise when the interest rate abroad is higher than at home."""
        d, letters = self._drawn()
        n = self.years
        years, d.timed = list(range(n + 1)), True
        new, old = d.years(n, "NX"), d.years(n, "NX", start=True)
        d.old(years, old, new, BLUE, "year %{x}<br>net exports: %{y:.3~g} percent")
        d.line(years, new, BLUE, "year %{x}<br>net exports: %{y:.3~g} percent of potential output", mode="lines+markers", marker={"size": 7})
        side = level(2, calc("*", calc("most", calc("max", calc("size", new)), calc("max", calc("size", old))), 1.25))
        d.layout["xaxis"] = axis("Year", range=[-0.3, n + 0.3], zeroline=False)
        d.layout["yaxis"] = axis("Net exports, change from year 0 (percent)", range=[calc("*", side, -1), side], **ZERO)
        d.layout["margin"] |= {"r": 24}
        gap = d.now("NX", year=1)
        first = words("In year 1, net exports are ", if_positive(calc("-", 5e-4, calc("size", gap)), "the same as", if_positive(calc("-", 0.05, calc("size", gap)), "almost the same as", words(tenth(calc("size", gap)), if_positive(gap, " percent of potential output higher than", " percent of potential output lower than")))), " in year 0. The real interest rate is ", d.now("R", year=1), " percent in this country and ", d.now("R_w", year=1), " percent abroad.")
        return d.finish(words("Net exports of ", d.place()), d.story([], letters, "The interest rate abroad rises: move R_w up by 2 points. In which years are net exports higher than in year 0, and in which years are they lower?", [], first), d.sliders(letters), d.equation("NX"))


def open_economy(
    R_w: float | None = None, years: int = YEARS, a: float = 0, o: float = 0, b_nx: float = 1, b_i: float = 1, pi_bar: float = 2, m: float = 0.5, nu: float = 1, r_bar: float = 5,
    pi_start: float | None = None, name: str | None = None, country: str | None = None, partner: str | None = None, start: int | None = None, end: int | None = None, data: object = None,
) -> OpenEconomy:  # fmt: skip
    """The open economy of Chapter 20: net exports in the IS curve, and the AS/AD framework.

    pm.open_economy().change(R_w=7).plot()              a higher interest rate abroad, for nine years
    pm.open_economy().change(R_w=7).plot(steps=True)    the same shock in small steps, and then year by year
    pm.open_economy().plot("is curve")                  the IS curve with and without trade
    pm.open_economy().change(R_w=7).plot("net exports")
    pm.open_economy(b_nx=0).change(a=2).plot()          a closed economy

    With true data:

    japan = pm.open_economy(country="Japan", start=1981, end=1986)    the real interest rate of the United States rises
    japan.plot("data")                                  the interest rates, and net exports of the model and of the data
    japan.sources()                                     where each number comes from
    pm.open_economy(country="Bolivia", partner="Brazil", start=2022)    another country abroad

    All rates and short-run output are in percent: 5 is 5 percent.

    R_w: real interest rate abroad, from year 1 on. Without it, it is equal to r_bar.
    years: how many years the shocks last
    a: aggregate demand shock of this country, in percent of potential output
    o: inflation shock in year 1, in points
    b_nx: sensitivity of net exports to the interest rate. With 0, the economy is closed.
    b_i: sensitivity of investment to the interest rate
    pi_bar: inflation target
    m: response of the central bank to inflation
    nu: sensitivity of inflation to short-run output
    r_bar: marginal product of capital, which is the real interest rate in the steady state
    pi_start: inflation in year 0. Without it, inflation starts at the target.
    name: the name of the economy
    country: a real country, such as "Japan" or "JPN". Then the data set R_w, years, and pi_start, the inflation of the year before
        `start`. In the steady state, the interest rate abroad is equal to r_bar. So R_w is r_bar plus the change of the real
        interest rate abroad: its average from `start` to `end`, minus the one of the year before.
    partner: the country abroad. Without it, the United States, or Germany when the country is the United States.
    start, end: the first and the last year of the data. Year 1 of the model is `start`. Without them, all years since 2022.
    data: your own table, with the columns year and inflation (percent). With net_exports (percent of GDP), your economy also has
        the graph "data", and with short_rate (percent) its own real interest rate.

    The graphs are "diagram", "path", "loop", "interest rate", "is curve", and "net exports", and with a country also "data".
    """
    if country is not None or partner is not None or data is not None or start is not None or end is not None:
        real = Real(country, start, end, data)
        real.need("inflation")
        real.chosen, real.partner, real.first = partner, partner_of(real, partner), first_of_years(real, "inflation", 2022)
        before = inflation_before(real, record(real), real.first)
        real.r_bar = float(r_bar)  # R_w begins from this one
        rate, real.last_year = rate_abroad(real, real.partner, real.first, r_bar)
        lasts = real.last_year - real.first + 1
        refuse(country, data, R_w=R_w, pi_start=pi_start, **({} if years in (YEARS, lasts) else {"years": years}))
        made = open_economy(rate, lasts, a, o, b_nx, b_i, pi_bar, m, nu, r_bar, before, name or real.country)
        return real.tell(made, {"R_w": rate, "past π": before}, derived={"years of a": f"the number of years from {real.first} to {real.last_year}"})
    name = name or "Islandia"
    numbers = {"R_w": r_bar, "years of a": years, "a": 0.0, "o": 0.0, "b_nx": b_nx, "b_i": b_i, "π_bar": pi_bar, "m": m, "ν": nu, "r_bar": r_bar, "past π": pi_bar if pi_start is None else pi_start}
    made = OpenEconomy.make(name, **numbers)
    shocks = {i: v for i, v in {"R_w": R_w, "a": a or None, "o": o or None}.items() if v is not None and v != numbers[i]}
    if shocks:
        made = made.change(**shocks)
        made.name = name
    return made


__all__ = ["ExchangeRate", "OpenEconomy", "exchange_rate", "open_economy"]
