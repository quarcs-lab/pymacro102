"""The exchange rate and the open economy of Chapter 20."""

from __future__ import annotations

from pymacro102._draw import Drawing
from pymacro102._equations import ALWAYS
from pymacro102._live import Graph, calc, if_positive, level, words
from pymacro102._look import BLUE, GAP, INK, axis
from pymacro102._say import tenth
from pymacro102.models._make import Book, bar, dated
from pymacro102.models.asad import ASAD
from pymacro102.models.shortrun import GAP_NAME, ZERO, level_low

NO_YEARS = "The difference of the interest rates lasts for zero years, so the exchange rate stays at its value of the long run."

# The exchange rate ---------------------------------------------------------------------------------


class ExchangeRate(Book):
    """The nominal and the real exchange rate, in the long run and in the short run."""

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
        "E_bar": "exchange rate in the long run",
        "E": "exchange rate today",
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
    WHY = {
        "i": ("The central bank raises the interest rate", "The central bank cuts the interest rate", "Bonds of this country pay more, so investors buy its currency. The currency appreciates at once, and then it depreciates again: only then do both bonds have the same return.", "Bonds of this country pay less, so investors sell its currency. The currency depreciates at once, and then it appreciates again: only then do both bonds have the same return."),
        "i_w": ("The interest rate abroad rises", "The interest rate abroad falls", "Foreign bonds pay more, so investors sell the currency of this country.", "Foreign bonds pay less, so investors buy the currency of this country."),
        "n": ("The difference of the interest rates lasts longer", "The difference of the interest rates ends earlier", "The gain of each year is added up, so the exchange rate has to react more strongly.", "The gain of each year is added up, so the exchange rate reacts less strongly."),
        "P": ("Prices in this country are higher", "Prices in this country are lower", "In the long run, a basket of goods has the same price in both countries, so each unit of the currency buys less foreign money.", "In the long run, a basket of goods has the same price in both countries, so each unit of the currency buys more foreign money."),
        "P_w": ("Prices abroad are higher", "Prices abroad are lower", "In the long run, a basket of goods has the same price in both countries, so each unit of the currency buys more foreign money.", "In the long run, a basket of goods has the same price in both countries, so each unit of the currency buys less foreign money."),
    }  # fmt: skip

    def _draw_interest(self) -> Graph:
        """The exchange rate for every interest rate: uncovered interest parity, equation (7)."""
        d = Drawing(self)
        base = d.start_values("E_bar") if self._before is not None else self["E_bar"]
        d.line([0, 0.12], [d.now("E_bar")] * 2, INK, "exchange rate in the long run: %{y:.4~g}", width=1.4, dash="dot")
        d.note(0.12, d.now("E_bar"), "long run", INK, xanchor="right", yanchor="top", yshift=-2)
        low, high = d.now("E", at={"i": 0}), d.now("E", at={"i": 0.12})
        made = d.curve("i", "E", ends=(0, 0.12), height=[calc("*", calc("least", low, 0.9 * base), 0.97), calc("*", calc("most", high, 1.1 * base), 1.03)], title=words("The exchange rate of ", d.place()), still="Raise i by one point, and then n to 5. How much stronger is the currency?", reasons=self.WHY)  # fmt: skip
        gap = calc("*", calc("-", calc("/", d.now("E"), d.now("E_bar")), 1), 100)
        told = if_positive(calc("-", calc("size", gap), 5e-3), words("The currency is ", tenth(calc("size", gap)), if_positive(gap, " percent stronger", " percent weaker"), " than in the long run."), if_positive(calc("-", 0.5, d.now("n")), NO_YEARS, "The two interest rates are equal, so the exchange rate is at its value of the long run."))
        story = made._picture.story
        story["notes"] = [*story["notes"], {"moved": [i for i in self.keywords if i in d.now_numbers], "text": told}]
        if self._before is None:
            story["first"] = told
        return made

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
        d.layout["yaxis"] = axis("Exchange rate, E", range=[calc("least", 0.96 * base, calc("*", least, 0.99)), calc("most", 1.04 * base, calc("*", most, 1.01))])
        d.note(-2.2, d.now("E_bar"), "long run", INK, xanchor="left", yanchor=if_positive(calc("-", d.now("E"), calc("-", d.now("E_bar"), 1e-9)), "top", "bottom"), yshift=if_positive(calc("-", d.now("E"), calc("-", d.now("E_bar"), 1e-9)), -3, 3))
        jump = calc("*", calc("-", calc("/", d.now("E"), d.now("E_bar")), 1), 100)
        first = if_positive(calc("-", calc("size", jump), 5e-3), words("In year 0, the currency ", if_positive(jump, "appreciates", "depreciates"), " by ", tenth(calc("size", jump)), " percent. Then it ", if_positive(jump, "depreciates", "appreciates"), " by about ", tenth(calc("size", calc("*", d.now("i − i_w"), 100))), " percent a year, until it is back at ", d.now("E_bar"), " in year ", d.now("n"), "."), words("The exchange rate stays at its value of the long run, ", d.now("E_bar"), "."))  # fmt: skip
        self._jump_steps(d, letters, n)
        return d.finish(words("The exchange rate of ", d.place(), " over the years"), d.story([], letters, "Raise i to 0.06 and n to 5. Why does the currency depreciate after its jump in year 0?", [], first), d.sliders(letters), [*d.equation("E_bar"), *d.equation("E")])  # fmt: skip

    def _jump_steps(self, d: Drawing, letters: list[str], n: int) -> None:
        from pymacro102._steps import Steps, both, change, differ, instead, moves

        s = Steps(d, ())
        s.start("Start", words("The exchange rate is ", d.start("E"), " in year 0, and ", d.start("E_bar"), " in the long run."))
        for i in letters:
            s.round([i])
            up, down, more, less = self.WHY[i]
            why = words(moves(d, i, words(up, ": ", change(d, i), ". "), words(down, ": ", change(d, i), ". ")))
            with s.drawn():
                s.arrow([0, 0], [d.start("E"), d.now("E")], "shift")
            s.step("plain", "At once", words(why, moves(d, i, more, less), " ", instead("In year 0, the exchange rate", d.start("E"), d.now("E")), "."), again="Now the next change.")
            back = calc("*", d.now("i − i_w"), 100)
            s.step("end", "The years after", words("Each year, ", if_positive(back, "the currency depreciates", "the currency appreciates"), " by about ", tenth(calc("size", back)), " percent. This is just the difference between the two interest rates, so no bond is better than the other one. In year ", d.now("n"), ", the exchange rate is ", d.now("E_bar"), "."), both(differ(d.now("i"), d.now("i_w")), calc("-", d.now("n"), 0.5)))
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
        d.layout["yaxis"] = axis("Exchange rate, E", range=[0, calc("*", top, 1.2)])
        d.layout["margin"] |= {"r": 24}
        change_ = calc("*", d.now("g_E"), 100)
        end = calc("*", calc("-", calc("/", now[-1], now[0]), 1), 100)
        first = if_positive(calc("-", calc("size", change_), 5e-3), words("Prices in this country rise ", if_positive(change_, "more slowly", "faster"), " than abroad, so the currency ", if_positive(change_, "gains", "loses"), " about ", tenth(calc("size", change_)), f" percent a year. After {n} years, it buys ", tenth(calc("size", end)), if_positive(end, " percent more", " percent less"), " foreign money."), "Prices rise at the same rate in both countries, so the exchange rate stays the same.")  # fmt: skip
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
                more = "The law of one price holds in every year, so the exchange rate follows the two price levels. " if t else told
                s.step("end" if t else "plain", f"Year {t}", words(more, instead(f"In year {t}, the exchange rate", old[t], now[t]), "."), again=None if t else "Now the next change.")
        s.finish()
        return d.finish(words("The exchange rate of ", d.place(), " in the long run"), d.story([], letters, "Move pi to 0.04. How much is the currency worth after 25 years?", [], first), d.sliders(letters), [*d.equation("E_bar"), *d.equation("g_E")])  # fmt: skip


def exchange_rate(P: float = 100, P_w: float = 92, i: float = 0.05, i_w: float = 0.05, n: int = 1, pi: float = 0.02, pi_w: float = 0.02, name: str = "Islandia") -> ExchangeRate:
    """The exchange rate of Chapter 20: the foreign money that one unit of the currency of this country buys.

    pm.exchange_rate().plot()                               the exchange rate for every interest rate
    pm.exchange_rate(n=5).change(i=0.06).plot("path")       a higher interest rate for five years
    pm.exchange_rate().change(pi=0.04).plot("long run")     more inflation than abroad
    pm.exchange_rate().change(P=120).table()                higher prices, and the exchange rate of the long run

    Rates are fractions: 0.05 is 5 percent. When E rises, the currency of this country appreciates.

    P, P_w: price level of this country and abroad
    i, i_w: interest rate of this country and abroad
    n: how many years the difference of the interest rates lasts
    pi, pi_w: inflation of this country and abroad, for the long run
    name: the name of the economy

    The graphs are "interest rate", "path", and "long run".
    """
    return ExchangeRate.make(name, P=P, P_w=P_w, i=i, i_w=i_w, n=n, π=pi, π_w=pi_w)


# A fixed exchange rate -----------------------------------------------------------------------------


class CurrencyPeg(Book):
    """The interest rate and the price level that a fixed exchange rate allows."""

    keywords = ("i_w", "fall", "P_w", "E_fix")
    example = "i = (1 + i_w) / (1 − fall) − 1"
    positive = ("P_w", "E_fix")
    limits = {
        "i_w": (-0.05, 1, "It is a fraction, so 5 percent is i_w=0.05."),
        "fall": (0, 0.9, "It is the fall of the currency that investors expect, as a fraction: 10 percent is fall=0.1."),
    }
    meaning = {
        "i_w": "interest rate abroad",
        "fall": "fall of the currency that investors expect",
        "P_w": "price level abroad",
        "E_fix": "fixed exchange rate",
        "E_e": "exchange rate that investors expect",
        "i": "interest rate that defends the peg",
        "P": "price level in the long run",
    }
    shown = {"i_w": ("i^w", "i<sup>w</sup>"), "fall": (r"\text{fall}", "fall"), "P_w": (r"\bar{P}^w", "P\u0304<sup>w</sup>"), "E_fix": (r"E_{\text{fix}}", "E<sub>fix</sub>"), "E_e": (r"E^e_{t+1}", "E<sup>e</sup><sub>t+1</sub>"), "i": dated("i"), "P": bar("P")}
    rows = ["E_e = E_fix (1 − fall)", "i = (1 + i_w) / (1 − fall) − 1", "P = P_w / E_fix"]
    axes = (("fall", "i"), ("i_w", "i"), ("P_w", "P"), ("E_fix", "P"))
    reach = {"i_w": (0.0, 0.12), "fall": (0.0, 0.3), "P_w": (50.0, 150.0), "E_fix": (0.5, 1.5)}
    graphs = {"interest rate": "_draw_interest", "price level": "_draw_prices"}
    main = "i"
    WHY = {
        "i_w": ("The interest rate abroad rises", "The interest rate abroad falls", "With a fixed exchange rate, both currencies must pay the same. So the central bank has to follow, also when its own economy needs something else.", "With a fixed exchange rate, both currencies must pay the same. So the central bank has to follow, also when its own economy needs something else."),
        "fall": ("Investors expect a larger fall of the currency", "Investors expect a smaller fall of the currency", "They hold the currency only when its interest rate pays for the fall. If the central bank does not pay so much, it loses its foreign reserves, and at the end the peg breaks.", "They hold the currency for a lower interest rate."),
        "P_w": ("Prices abroad are higher", "Prices abroad are lower", "With a fixed exchange rate, a basket of goods costs the same in both countries only when prices in this country follow.", "With a fixed exchange rate, a basket of goods costs the same in both countries only when prices in this country follow."),
        "E_fix": ("The central bank fixes a stronger currency", "The central bank fixes a weaker currency", "Each unit of the currency buys more foreign goods, so prices in this country have to be lower in the long run.", "Each unit of the currency buys fewer foreign goods, so prices in this country have to be higher in the long run."),
    }  # fmt: skip

    def _draw_interest(self) -> Graph:
        """The interest rate that defends the peg, for every fall that investors expect."""
        d = Drawing(self)
        d.line([0, 0.3], [d.now("i_w")] * 2, INK, "interest rate abroad: %{y:.3~g}", width=1.4, dash="dot")
        d.note(0.3, d.now("i_w"), "interest rate abroad", INK, xanchor="right", yanchor="top", yshift=-2)
        made = d.curve("fall", "i", ends=(0, 0.3), height=[level_low(d.now("i_w")), level(0.6, calc("*", d.now("i", at={"fall": 0.3}), 1.1))], title=words("The interest rate that defends the peg of ", d.place()), still="Move fall, the loss that investors expect. Which interest rate keeps them?", reasons=self.WHY)  # fmt: skip
        high = calc("*", calc("-", d.now("i"), d.now("i_w")), 100)
        told = if_positive(calc("-", high, 5e-3), words("The central bank must pay ", tenth(high), " points more than abroad, or it loses its foreign reserves."), "Investors trust the peg, so the interest rate is the one abroad. The central bank has no monetary policy of its own.")
        story = made._picture.story
        story["notes"] = [*story["notes"], {"moved": [i for i in ("i_w", "fall") if i in d.now_numbers], "text": told}]
        if self._before is None:
            story["first"] = told
        return made

    def _draw_prices(self) -> Graph:
        """The price level of the long run follows the one abroad."""
        d = Drawing(self)
        return d.curve("P_w", "P", ends=(0, 160), height=[0, level(180, calc("*", d.now("P", at={"P_w": 160}), 1.05))], title=words("Prices with a fixed exchange rate in ", d.place()), still="Prices abroad rise by 10 percent: move P_w from 92 to 101.2. What happens at home in the long run?", reasons=self.WHY)  # fmt: skip


def currency_peg(i_w: float = 0.05, fall: float = 0, P_w: float = 92, E_fix: float = 0.92, name: str = "Islandia") -> CurrencyPeg:
    """A fixed exchange rate, Chapter 20: which interest rate and which price level it allows.

    pm.currency_peg().plot()                       a peg that investors trust
    pm.currency_peg().change(fall=0.1).plot()      investors expect a fall of 10 percent
    pm.currency_peg().change(i_w=0.06).plot()      the interest rate abroad rises
    pm.currency_peg().plot("price level")          prices follow the prices abroad

    Rates are fractions: 0.05 is 5 percent. Money moves freely between the two countries.

    i_w: interest rate abroad
    fall: the fall of the currency that investors expect. Zero means that they trust the peg.
    P_w: price level abroad
    E_fix: the exchange rate that the central bank promises
    name: the name of the economy

    The graphs are "interest rate" and "price level".
    """
    return CurrencyPeg.make(name, i_w=i_w, fall=fall, P_w=P_w, E_fix=E_fix)


# The open economy ----------------------------------------------------------------------------------


class OpenIS(Book):
    """The IS curve of an open economy: a higher interest rate also makes the currency stronger."""

    keywords = ("R", "R_w", "b_i", "b_nx", "a", "r_bar")
    example = "Y_tilde = a + b_nx (R_w − r_bar) − (b_i + b_nx) (R − r_bar)"
    positive = ("b_i",)
    limits = {"b_nx": (0, 20, "It is the fall of net exports for each point of the interest rate, so it is zero or more.")}
    shape = "line"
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
        rates = d.sweep("R", 0, 10, "R")
        d.line(rates, d.sweep("R", 0, 10, "closed"), GAP, "closed economy<br>Ỹ = %{x:.3~g}<br>R = %{y:.3~g}", width=1.6, dash="dot")  # the curve exchanges the two axes
        less = "Investment falls. The currency also becomes stronger, so exports are more expensive abroad and net exports fall too."
        more = "Investment rises. The currency also becomes weaker, so exports are cheaper abroad and net exports rise too."
        made = d.curve("R", "Y_tilde", flip=True, ends=(0, 10), height=[level(-10, d.now("Y_tilde", at={"R": 10})), level(10, d.now("Y_tilde", at={"R": 0}))], title=words("The IS curve of the open economy ", d.place()),
            still="Move R to 6. How much of the fall in output comes from net exports?", reasons={
                "R": ("The real interest rate rises", "The real interest rate falls", less, more), "R_w": tuple(if_positive(calc("-", d.now("b_nx"), 1e-9), w, f"The interest rate abroad is {k}, and net exports do not react to it") for w, k in zip(OPEN["R_w"], ("higher", "lower"), strict=True)) + ("",), "b_nx": (*OPEN["b_nx"], ""), "b_i": (*OPEN["b_i"], ""),
                "a": ("Households, firms, or foreigners want to buy more at every interest rate", "Households, firms, or foreigners want to buy less at every interest rate", ""),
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


class OpenEconomy(ASAD):
    """The AS/AD framework with net exports: a change of the interest rate abroad is a demand shock."""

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
        if {"R_w", "r_bar"} <= set(self._numbers):  # before and after the shock, both interest rates are equal
            plan["R_w"] = {"first": 1, "last": "years of a" if "years of a" in self._numbers else ALWAYS, "rest": "r_bar"}
        return plan

    def over(self, d: Drawing, at: dict, was: dict) -> object:
        far = lambda when_: calc("size", calc("-", d.now("R_w", **when_), d.now("r_bar")))  # noqa: E731
        ends = calc("least", calc("-", far(was), 1e-6), calc("-", 1e-6, far(at)))
        return if_positive(ends, words("The shock from abroad is over: the interest rate abroad is ", d.now("r_bar"), " percent again. "), "")

    def _line(self) -> str:
        return "AD curve: Ỹ<sub>t</sub> = ā + b̄<sub>nx</sub> (R̄<sup>w</sup> − r̄) − (b̄<sub>i</sub> + b̄<sub>nx</sub>) m̄ (π<sub>t</sub> − π̄)"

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
        first = words("In year 1, net exports are ", if_positive(calc("-", 5e-3, calc("size", d.now("NX", year=1))), "the same as", words(tenth(calc("size", d.now("NX", year=1))), if_positive(d.now("NX", year=1), " percent of potential output higher than", " percent of potential output lower than"))), " before. The interest rate is ", d.now("R", year=1), " percent in this country and ", d.now("R_w", year=1), " percent abroad.")
        return d.finish(words("Net exports of ", d.place()), d.story([], letters, "The interest rate abroad rises: move R_w to 7. When are net exports back at their old level?", [], first), d.sliders(letters), d.equation("NX"))


def open_economy(
    R_w: float | None = None, years: int = 9, a: float = 0, o: float = 0, b_nx: float = 1, b_i: float = 1, pi_bar: float = 2, m: float = 0.5, nu: float = 1, r_bar: float = 5,
    pi_start: float | None = None, name: str = "Islandia",
) -> OpenEconomy:  # fmt: skip
    """The open economy of Chapter 20: net exports in the IS curve, and the AS/AD framework.

    pm.open_economy().change(R_w=7).plot()              a higher interest rate abroad, for nine years
    pm.open_economy().change(R_w=7).plot(steps=True)    the same shock in small steps, and then year by year
    pm.open_economy().plot("is curve")                  the IS curve with and without trade
    pm.open_economy().change(R_w=7).plot("net exports")
    pm.open_economy(b_nx=0).change(a=2).plot()          a closed economy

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

    The graphs are "diagram", "path", "loop", "interest rate", "is curve", and "net exports".
    """
    numbers = {"R_w": r_bar, "years of a": years, "a": 0.0, "o": 0.0, "b_nx": b_nx, "b_i": b_i, "π_bar": pi_bar, "m": m, "ν": nu, "r_bar": r_bar, "past π": pi_bar if pi_start is None else pi_start}
    made = OpenEconomy.make(name, **numbers)
    shocks = {i: v for i, v in {"R_w": R_w, "a": a or None, "o": o or None}.items() if v is not None and v != numbers[i]}
    if shocks:
        made = made.change(**shocks)
        made.name = name
    return made


__all__ = ["ExchangeRate", "OpenEconomy", "exchange_rate", "open_economy"]
