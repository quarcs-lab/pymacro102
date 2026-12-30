"""Two accounts that always add up: the expenditure on GDP of Chapter 2, and saving and investment of Chapters 18 and 19."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

from pymacro102._draw import Drawing
from pymacro102._facts import Fact, Real, Usual, given, listed, refuse, world
from pymacro102._live import THE_NAME, Graph, calc, if_positive, level, pick, words
from pymacro102._look import ALONG, BLUE, GRAY, GUESS, INK, SHIFT, axis
from pymacro102._say import first_of, minus, tenth
from pymacro102._steps import Steps, change, goes, moves
from pymacro102._words import capital, clean, show, the, with_article
from pymacro102.models._make import Book
from pymacro102.models.truedata import lines_of_country

# One year of a country -------------------------------------------------------------------------------------


def one_year(country: str | None, year: int | None, data: object, *columns: str) -> tuple[Real, int]:
    """The data of a country and the year for the model: the one that the student chose, or the last one with data for all columns."""
    from pymacro102._data import VARIABLES

    if country is None and data is None:
        raise ValueError('year chooses a year of the data, so it needs a country too, such as country="Bolivia", or your own table with data=.')
    if year is not None and (isinstance(year, bool) or not isinstance(year, int)):
        raise ValueError(f"year is one year, such as year=2023, and not {year!r}.")
    real = Real(country, None, None, data, since=1950, least=1)
    real.comparable(*columns)
    columns = tuple(c for c in columns if real.has(c))
    years = [int(i) for i in real.all.dropna(subset=list(columns)).year] if columns else []
    if not years:
        what = listed([with_article(VARIABLES[c].what) for c in columns]) or "the numbers of this model"
        raise ValueError(f"The data have nothing about {what} of {the(real.country)}.")
    if year is not None and year not in years:
        what = listed([with_article(VARIABLES[c].what) for c in columns])
        holes = "" if years[-1] - years[0] + 1 == len(years) else ", with gaps"
        have = f"for {years[0]}" if len(years) == 1 else f"from {years[0]} to {years[-1]}{holes}"
        raise ValueError(f"The data do not have {what} of {the(real.country)} for {year}. They have them {have}. Choose one of these years with year=.")
    chosen = years[-1] if year is None else year
    real.start = real.end = chosen
    real.rows = real.all[real.all.year == chosen]
    return real, chosen


def fact_of(real: Real, year: int, column: str, what: str = "") -> Fact:
    """One number of this year, as the source has it."""
    from pymacro102._data import VARIABLES

    return real.fact(float(real.rows[column].iloc[0]), f"{what or 'the ' + VARIABLES[column].what} of {year}", [year], column)


# A bridge: each bar starts where the one before it ended ------------------------------------------------------


@dataclass
class Part:
    """One bar. `size` is its height, below zero when it takes something away, and `base` is where it starts."""

    label: str  # below the bar
    size: str
    base: str = "0"
    color: str = INK
    word: str = ""  # its name in a sentence
    shown: str = ""  # the number above the bar, when it is not its height


@dataclass
class Told:
    """The words for a rise and a fall of a letter, the parts that it moves, and what this teaches."""

    up: str
    down: str
    parts: list[str] = field(default_factory=list)
    lesson: object = ""


def bridge(
    model, parts: list[Part], causes: dict[str, Told], *, title: str, still: object, told: Callable, result: tuple[str, str], axis_title: str, equations: list[str], unit: str = "", extra: Callable | None = None, most: float = 0, apart: tuple[int, ...] = (),
) -> Graph:  # fmt: skip
    """Bars that add up to the last one. result: the letter of the last bar, and its name in a sentence. most: a height that the picture has to show too. apart: bars after which a new sum begins."""
    d = Drawing(model)
    letters = [i for i in causes if i in d.now_numbers]
    xs = list(range(len(parts)))
    now, was = ([f(p.size) for p in parts] for f in (d.now, d.start))
    base, base_was = ([f(p.base) for p in parts] for f in (d.now, d.start))
    ends, ends_was = ([calc("+", a, b) for a, b in zip(*pair, strict=True)] for pair in ((base, now), (base_was, was)))
    for k in xs[:-1]:  # where one bar ends, the next one starts
        if k in apart:
            continue
        d.line([k + 0.3, k + 0.7], [ends[k], ends[k]], GRAY, "", width=1.2, dash="dot")
    d.frame(xs, was, now, base=base_was, now_base=base, width=0.74)
    names = [capital(p.word or p.label.replace("<br>", " ")) for p in parts]
    d.data.append({"type": "bar", "x": xs, "y": now, "base": base, "width": 0.6, "marker": {"color": [p.color for p in parts], "opacity": 0.88}, "customdata": names, "hovertemplate": "%{customdata}: %{text}<extra></extra>", "text": [words(d.now(p.shown or p.size), unit) for p in parts], "textposition": "none"})  # fmt: skip
    for k, p in enumerate(parts):
        d.note(k, calc("most", calc("most", base[k], ends[k]), 0), words("<b>", d.now(p.shown or p.size), "</b>"), INK, yanchor="bottom", yshift=3)
    if extra:
        extra(d, xs)
    high = calc("most", *(calc("max", [*a, *b]) for a, b in ((base, ends), (base_was, ends_was))))
    low = calc("least", *(calc("min", [*a, *b]) for a, b in ((base, ends), (base_was, ends_was))))
    usual = max(most, *(max(d.start_values(p.base), d.start_values(p.base) + d.start_values(p.size)) for p in parts))
    top = level(max(1e-6, 1.15 * usual), calc("*", high, 1.15))
    room = max(1e-6, 0.12 * usual)
    d.layout["xaxis"] = axis("", range=[-0.6, len(parts) - 0.4], tickvals=xs, ticktext=[p.label for p in parts], showgrid=False, zeroline=False, tickangle=0, tickfont={"size": 12.5 if len(parts) < 6 else 11.5})
    d.layout["yaxis"] = axis(axis_title, range=[if_positive(calc("-", minus(low), 1e-9), minus(level(room, calc("*", low, -1.25))), 0), top], zerolinewidth=1.6)
    d.layout["margin"] |= {"r": 20, "b": 62}
    d.layout["barmode"] = "overlay"
    letter, name = result
    s = Steps(d, ())
    s.start("Start", words(capital(name), " is ", d.start(letter), unit, "."))
    of = {p.size: p for p in parts}
    for i in letters:
        s.round([i])
        why = causes[i]
        cause = moves(d, i, words(why.up, ": ", change(d, i), ". "), words(why.down, ": ", change(d, i), ". "))
        for one in why.parts:
            p = of[one]
            s.step("plain", "The part", words(cause, goes(capital(p.word), d.start(p.shown or p.size), d.now(p.shown or p.size), unit), "."), again="Now the next change.")
            cause = ""
        s.step("end", "The sum", words(cause, goes(capital(name), d.start(letter), d.now(letter), unit), ".", *([" ", why.lesson] if why.lesson else [])))
    s.finish()
    return d.finish(words(title, d.place()), d.story([], letters, still, [], told(d)), d.sliders(letters), [row for i in equations for row in d.equation(i)])


def signed(x: object) -> dict:
    """The next number of a sum: + 20, or − 5."""
    return words(if_positive(calc("+", x, 1e-9), " + ", " − "), calc("size", x))


# GDP as expenditure ------------------------------------------------------------------------------------------


SHARES = ("consumption", "investment", "government", "net_exports")
FAR_FROM_ALL = 5  # points: when the four shares miss 100 by more than this, the text says so
SOLD = {"C": "consumption", "I": "investment", "G": "government purchases", "NX": "net exports"}


class Expenditure(Book):
    """GDP as the sum of what is bought: consumption, investment, government purchases, and net exports."""

    function = "gdp_expenditure"
    keywords = ("C", "I", "G", "NX")
    example = "Y = C + I + G + NX"
    limits = {
        "C": (0, None, "Consumption is an amount or a share of GDP, so it is zero or more."),
        "G": (0, None, "Government purchases are an amount or a share of GDP, so they are zero or more."),
    }
    meaning = {
        "C": "consumption", "I": "investment", "G": "government purchases", "NX": "net exports, exports minus imports",
        "Y": "GDP", "used": "domestic spending", "share_C": "consumption as a share of GDP (percent)", "share_I": "investment as a share of GDP (percent)",
        "share_G": "government purchases as a share of GDP (percent)", "share_NX": "net exports as a share of GDP (percent)",
    }  # fmt: skip
    shown = {
        "used": (r"\text{domestic spending}", "domestic spending"), "share_C": (r"\text{share}_C", "share<sub>C</sub>"), "share_I": (r"\text{share}_I", "share<sub>I</sub>"),
        "share_G": (r"\text{share}_G", "share<sub>G</sub>"), "share_NX": (r"\text{share}_{NX}", "share<sub>NX</sub>"),
    }  # fmt: skip
    rows = ["used = C + I + G", "Y = C + I + G + NX", "share_C = 100 C / Y", "share_I = 100 I / Y", "share_G = 100 G / Y", "share_NX = 100 NX / Y"]
    axes = (("NX", "Y"), ("C", "Y"), ("C", "share_C"), ("NX", "used"))
    reach = {"C": 1.6, "I": 2.5, "G": 2.5, "NX": (-15.0, 15.0)}
    graphs = {"parts": "_draw_parts", "data": "_draw_data"}
    worlds = ("data",)
    real_letters = keywords
    main = "Y"
    shape = "line"

    def _solve(self) -> None:
        super()._solve()
        if self._values.get("Y", 1) <= 0:
            raise ValueError(f"These numbers add to a GDP of {show(self._values['Y'])}, and GDP has to be larger than zero.")

    def _draw_parts(self) -> Graph:
        """The four parts, one on top of the other, and their sum: Figure 2.1 in one year."""
        real = self.true is not None
        unit = " percent" if real else ""
        parts = [
            Part("Consump-<br>tion, C", "C", "0", BLUE, "consumption"),
            Part("Invest-<br>ment, I", "I", "C", SHIFT, "investment"),
            Part("Govern-<br>ment, G", "G", "C + I", ALONG, "government purchases"),
            Part("Net ex-<br>ports, NX", "NX", "C + I + G", GUESS, "net exports"),
            Part("GDP,<br>Y", "Y", "0", INK, "the sum" if real else "GDP"),
        ]
        same = "The other three parts are the same here, so the sum changes by the same amount. In a real economy, they can react."
        causes = {
            "C": Told("Households buy more", "Households buy less", ["C"], same),
            "I": Told("Firms and households invest more", "Firms and households invest less", ["I"], same),
            "G": Told("The government buys more", "The government buys less", ["G"], same),
            "NX": Told("The country sells more abroad, or it buys less there", "The country sells less abroad, or it buys more there", ["NX"], same),
        }  # fmt: skip

        def of_data(d: Drawing) -> object:
            """The same for a real country. Its four shares do not always add to its GDP, so the text compares with their sum."""
            c, i, g, nx, y, used = (d.now(k) for k in ("C", "I", "G", "NX", "Y", "used"))
            whole = sum(self.true.facts.get(k, self[k]) for k in ("C", "I", "G", "NX"))
            warning = f" In the data, the four shares add to {show(round(whole, 1))} and not to 100. So these numbers have a large error, and no share is exact." if abs(whole - 100) > FAR_FROM_ALL else ""
            return words(
                c, signed(i), signed(g), signed(nx), " = ", y, unit, ", the sum of the four shares. ",
                first_of(
                    (calc("-", minus(nx), 5e-4), words("Net exports are below zero, so the country buys more abroad than it sells there. It spends ", used, unit, ", which is more than the sum of ", y, unit, ".")),
                    (calc("-", nx, 5e-4), words("Net exports are above zero, so the country sells more abroad than it buys there. It spends ", used, unit, ", which is less than the sum of ", y, unit, ".")),
                    otherwise="Net exports are zero, so the country sells as much abroad as it buys there.",
                ),
                warning,
            )  # fmt: skip

        def told(d: Drawing) -> object:
            if real:
                return of_data(d)
            c, i, g, nx, y, used = (d.now(k) for k in ("C", "I", "G", "NX", "Y", "used"))
            return words(
                c, signed(i), signed(g), signed(nx), " = ", y, unit, ". ",
                first_of(
                    (calc("-", minus(nx), 5e-4), words("Net exports are below zero: the country spends ", used, unit, ", which is more than it produces. The rest comes from abroad.")),
                    (calc("-", nx, 5e-4), words("Net exports are above zero: the country spends ", used, unit, ", which is less than it produces. The rest goes abroad.")),
                    otherwise="Net exports are zero, so the country spends exactly what it produces.",
                ),
            )  # fmt: skip

        still = question_of(self)
        return bridge(self, parts, causes, title="The expenditure on GDP of ", still=still, told=told, result=("Y", "the sum" if real else "GDP"), axis_title="Percent of GDP" if real else "Expenditure, in the unit of your numbers", equations=["Y"], unit=unit)  # fmt: skip

    def _draw_data(self, country: str | None = None) -> Graph:
        """The four shares of a real country over the years: Figures 2.1 and 2.2."""
        real = self.true and self.true.real
        return shares_over_the_years(country or (real.country if real else "United States"), real)


def question_of(model: Expenditure) -> str:
    """A question that fits the start of this economy."""
    return "Move NX to zero. How much does the country spend and produce now?" if abs(model["NX"]) > 1e-9 else "Move NX below zero. Does the country spend more than it produces, or less?"


def of_country(d: Drawing, name: str, names: list[str], make: Callable) -> dict:
    """A number for each country of the list. The graph shows the one of the country with the name."""
    return pick(d.now("me"), d.table(name, [clean(float(f"{make(i):.4g}")) for i in names]))


def shares_over_the_years(country: str, real: Real | None = None) -> Graph:
    """Consumption, investment, government, and net exports in percent of GDP."""
    table = real.table if real else world()
    t = table.dropna(subset=list(SHARES))
    wide = {c: t.pivot(index="year", columns="country", values=c) for c in SHARES}
    names_ = {"consumption": "consumption", "investment": "investment", "government": "government consumption", "net_exports": "net exports"}
    colors = {"consumption": BLUE, "investment": SHIFT, "government": ALONG, "net_exports": GUESS}
    years = {i: g.year for i, g in t.groupby("country")}

    def first(d: Drawing, names: list[str]) -> object:
        def ends(c: str) -> tuple[dict, dict]:
            a, b = (of_country(d, f"{c} {k}", names, lambda i, k=k: wide[c].loc[getattr(years[i], k)(), i]) for k in ("min", "max"))
            return tenth(a), tenth(b)

        y0, y1 = (pick(d.now("me"), d.table(k, [str(getattr(years[i], k)()) for i in names])) for k in ("min", "max"))
        gap = of_country(d, "sum", names, lambda i: sum(wide[c][i] for c in SHARES).dropna().sub(100).abs().max())
        (c0, c1), (i0, i1), (n0, n1) = ends("consumption"), ends("investment"), ends("net_exports")
        return words(
            "In ", THE_NAME, ", consumption was ", c0, " percent of GDP in ", y0, " and ", c1, " percent in ", y1, ". Investment was ", i0, " percent and then ", i1, " percent, and net exports were ", n0, " percent and then ", n1, " percent. ",
            if_positive(calc("-", gap, 0.25), words("In this source, the four shares do not always add to 100: the largest difference in one year is ", tenth(gap), " points."), "The four shares add to 100 in every year, apart from rounding."),
        )  # fmt: skip

    own = real is not None and real.country in real.mine
    source = f"Shares at the prices of each year. Government is government consumption, and public investment is a part of investment. Data: {'your table for ' + the(real.country) + '; the other countries: ' if own else ''}{_source('consumption')}"
    return lines_of_country(
        table, {names_[c]: (wide[c], colors[c]) for c in SHARES}, country, title=words("The expenditure on GDP of ", THE_NAME), axis_title="Percent of GDP", bars=("net exports",),
        still="Which share moved the most? When net exports are below zero, the other three shares add to more than 100.", first=first, source=source, subtitle="Y = C + I + G + NX, each part in percent of GDP",
    )  # fmt: skip


def _source(column: str) -> str:
    from pymacro102._data import VARIABLES

    return VARIABLES[column].source


def gdp_expenditure(
    C: float = Usual(70), I: float = Usual(20), G: float = Usual(15), NX: float = Usual(-5), name: str | None = None,  # noqa: E741
    country: str | None = None, year: int | None = None, data: object = None,
) -> Expenditure:  # fmt: skip
    """GDP as expenditure, Chapter 2: Y = C + I + G + NX.

    pm.gdp_expenditure().plot()                            the four parts and their sum
    pm.gdp_expenditure().change(NX=0).plot()               a country without a trade deficit
    pm.gdp_expenditure(C=120, I=40, G=30, NX=10).table()   your own amounts, and the share of each part

    With true data:

    bolivia = pm.gdp_expenditure(country="Bolivia")        the four shares of GDP in the last year with data
    bolivia.plot("data")                                   the shares over the years, with a list of countries
    bolivia.sources()                                      where each number comes from

    C: consumption of households
    I: investment, also the one in new houses and in inventories
    G: government purchases. Pensions and other transfers are not in it, because nothing is bought with them yet.
    NX: net exports, exports minus imports. Below zero, it is a trade deficit.
    name: the name of the economy
    country: a real country, such as "Japan" or "JPN". Then the data set all four parts, in percent of GDP.
    year: the year of the data, such as 2010. Without it, the last year with data.
    data: your own table, with the columns year, consumption, investment, government, and net_exports (percent of GDP)

    All four numbers have the same unit: percent of GDP, or billions of your currency. The graphs are "parts" and "data".
    In the data, the four shares do not always add to 100, because statistical offices measure them in different ways.
    """
    if country is not None or data is not None or year is not None:
        refuse(country, data, C=C, I=I, G=G, NX=NX)
        real, year = one_year(country, year, data, *SHARES)
        real.need(*SHARES)
        facts = {i: fact_of(real, year, c, f"{'' if i != 'G' else 'government '}{'consumption' if i in 'CG' else 'investment' if i == 'I' else 'net exports'} in percent of GDP, the value") for i, c in zip(SOLD, SHARES, strict=True)}
        made = Expenditure.make(name or real.country, **facts)
        made.meaning = made.meaning | {"Y": "sum of the four shares (percent of GDP)", "used": "domestic spending (percent of GDP)", "G": "government consumption"}
        gap = made["Y"] - 100
        note = "In the data, the four shares add to 100." if abs(gap) < 0.05 else f"In this source, the four shares add to {show(round(made['Y'], 1))} and not to 100, because they are measured in different ways."
        return real.tell(made, facts, f"{note} Public investment is a part of investment, and not of G.")
    return Expenditure.make(name or "Islandia", C=C, I=I, G=G, NX=NX)


# Saving and investment ---------------------------------------------------------------------------------------


ACCOUNT = ("national_saving", "total_investment", "current_account", "budget_balance")
FROM_PARTS = {"S_private", "S_government"}
MISSED = 2  # points of GDP: with a larger difference between S − I and the current account, the text goes by the current account


class SavingAndInvestment(Book):
    """National saving, investment, and what the country lends to the rest of the world."""

    function = "saving_and_investment"
    keywords = ("Y", "C", "I", "G", "T", "S_private", "S_government")
    example = "NX = S − I"
    limits = {
        "Y": (0, None, "Income is zero or more."), "C": (0, None, "Consumption is zero or more."), "G": (0, None, "Government purchases are zero or more."),
        "T": (0, None, "Taxes minus transfers are zero or more here. A larger deficit needs a larger G."),
    }  # fmt: skip
    meaning = {
        "Y": "income of the country, GDP", "C": "consumption", "I": "investment", "G": "government purchases", "T": "taxes minus transfers",
        "S_private": "private saving", "S_government": "government saving", "S": "national saving", "NX": "net exports, S minus I", "S_foreign": "foreign saving, the money that comes from abroad",
    }  # fmt: skip
    shown = {"S_private": (r"S_{\text{private}}", "S<sub>private</sub>"), "S_government": (r"S_{\text{government}}", "S<sub>government</sub>"), "S_foreign": (r"S_{\text{foreign}}", "S<sub>foreign</sub>")}
    axes = (("T", "S_government"), ("G", "NX"), ("I", "NX"), ("S_government", "NX"), ("S_private", "NX"), ("C", "NX"))
    reach = {"Y": (60.0, 140.0), "C": (40.0, 100.0), "I": (0.0, 45.0), "G": (0.0, 40.0), "T": (0.0, 40.0), "S_private": (-10.0, 50.0), "S_government": (-15.0, 15.0)}
    graphs = {"parts": "_draw_parts", "data": "_draw_data"}
    worlds = ("data",)
    real_letters = ("S_private", "S_government", "I")
    main = "NX"
    shape = "line"

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        first = [] if letters >= FROM_PARTS else ["S_private = Y − T − C", "S_government = T − G"]
        return [*first, "S = S_private + S_government", "NX = S − I", "S_foreign = I − S"]

    def _draw_parts(self) -> Graph:
        """From private saving to the money that goes abroad: equations (1) to (4) of Chapter 19."""
        real = self.true is not None
        unit = " percent" if real else ""
        rest = "S − I" if real else "net exports"
        parts = [
            Part("Private<br>saving", "S_private", "0", BLUE, "private saving"),
            Part("Budget<br>balance" if real else "Govern-<br>ment<br>saving", "S_government", "S_private", ALONG, "the budget balance" if real else "government saving"),
            Part("National<br>saving, S", "S", "0", INK, "national saving"),
            Part("Invest-<br>ment, I", "−I", "S", SHIFT, "investment", "I"),
            Part("S − I" if real else "Net ex-<br>ports,<br>S − I", "NX", "0", GUESS, rest),
        ]
        adds = "Investment is the same here, so S − I changes by the same amount as national saving."
        causes = {
            "Y": Told("Income is higher", "Income is lower", ["S_private", "S"], "Taxes and consumption are the same here, so the whole difference is saved."),
            "C": Told("Households consume more", "Households consume less", ["S_private", "S"], adds),
            "T": Told("Households pay more taxes", "Households pay less taxes", ["S_private", "S_government"], "Consumption is the same here, so taxes only move saving between the households and the government, and S − I does not change because of them."),
            "G": Told("The government buys more", "The government buys less", ["S_government", "S"], "Taxes, consumption, and investment are the same here. So the budget and S − I move together: these are the twin deficits."),
            "S_private": Told("Households and firms save more", "Households and firms save less", ["S_private", "S"], adds),
            "S_government": Told("The budget balance is higher", "The budget balance is lower", ["S_government", "S"], "Private saving and investment are the same here. So the budget and S − I move together: these are the twin deficits. In the data, private saving and investment often react."),
            "I": Told("The country invests more", "The country invests less", ["−I"], "National saving is the same here, so the difference comes from abroad, or it goes there."),
        }  # fmt: skip

        def told(d: Drawing) -> object:
            private, gov, s, i, nx = (d.now(k) for k in ("S_private", "S_government", "S", "I", "NX"))
            begin = words("National saving is ", private, signed(gov), " = ", s, unit, ", and investment is ", i, unit, ". ")
            said = first_of(
                (calc("-", minus(nx), 5e-4), words("The country invests more than it saves, so ", minus(nx), unit, " come from abroad.")),
                (calc("-", nx, 5e-4), words("The country saves more than it invests, so ", nx, unit, " go abroad.")),
                otherwise="The country saves exactly what it invests.",
            )  # fmt: skip
            if not real:
                return words(begin, said)
            account = float(self.true.real.rows["current_account"].iloc[0])
            rest = clean(round(self.true.facts["S_private"] + self.true.facts["S_government"] - self.true.facts["I"], 2))
            gap = clean(round(account - rest, 2))
            how = "the two agree" if abs(gap) < 0.5 else f"the statistics leave {show(abs(round(gap, 1)))} points unexplained"
            flow = f"the current account is {show(round(account, 1)).replace('-', '−')} percent"
            if abs(gap) > MISSED or (rest * account < 0 and abs(gap) >= 0.5):  # the numbers of saving and investment do not show where the money went
                way = f"By this measure, {the(self.place)} {'lent more to them than it borrowed from them' if account > 0 else 'borrowed more from them than it lent to them'}." if account else ""
                careful = (
                    f"In these numbers, S − I is {show(round(rest, 1)).replace('-', '−')} percent, but {flow}, and {how}. "
                    f"Both should be equal, so the statistics have errors. The current account is the better measure of what a country lends to other countries. {way}"
                )  # fmt: skip
                return words(begin, if_positive(d.left_the_data(), words("In the model: ", said), careful))
            return words(begin, said, if_positive(d.left_the_data(), "", f" In the data, {flow}, and {how}."))

        still = "Move S_government to zero. What happens to S − I, when the other parts stay?" if set(self._numbers) >= FROM_PARTS else "Lower T by 5. Which bars change, and which ones do not?"
        return bridge(self, parts, causes, title="Saving and investment in ", still=still, told=told, result=("NX", rest), axis_title="Percent of GDP" if real else "In the unit of your numbers", equations=["S", "NX"], unit=unit)  # fmt: skip

    def _draw_data(self, country: str | None = None) -> Graph:
        """Saving, investment, the current account, and the budget of a real country over the years."""
        real = self.true and self.true.real
        return saving_over_the_years(country or (real.country if real else "United States"), real)


def saving_over_the_years(country: str, real: Real | None = None) -> Graph:
    """National saving, investment, the current account, and the budget balance, all from the same source."""
    table = real.table if real else world()
    t = table.dropna(subset=["national_saving", "total_investment", "current_account"])
    wide = {c: t.pivot(index="year", columns="country", values=c) for c in ACCOUNT}
    names_ = {"national_saving": "national saving", "total_investment": "investment", "current_account": "current account", "budget_balance": "budget balance"}
    colors = {"national_saving": INK, "total_investment": SHIFT, "current_account": GUESS, "budget_balance": ALONG}
    rows = {i: g.sort_values("year") for i, g in t.groupby("country")}

    def together(i: str) -> tuple[int, int]:
        """In how many years the budget balance and the current account moved the same way, and out of how many."""
        moved = rows[i].set_index("year")[["budget_balance", "current_account"]].reindex(range(rows[i].year.min(), rows[i].year.max() + 1)).diff().dropna()
        return int((moved.budget_balance * moved.current_account > 0).sum()), len(moved)

    def first(d: Drawing, names: list[str]) -> object:
        def mean(c: str) -> dict:
            return tenth(of_country(d, f"mean {c}", names, lambda i: rows[i][c].mean()))

        y0, y1 = (pick(d.now("me"), d.table(k, [str(getattr(rows[i].year, k)()) for i in names])) for k in ("min", "max"))
        pairs = {i: together(i) for i in names}
        same, all_ = (pick(d.now("me"), d.table(k, [float(pairs[i][n]) for i in names])) for n, k in enumerate(("same", "all")))
        gap = of_country(d, "gap", names, lambda i: (rows[i].national_saving - rows[i].total_investment - rows[i].current_account).abs().mean())
        account = mean("current_account")
        return words(
            "On average from ", y0, " to ", y1, ", ", THE_NAME, " saved ", mean("national_saving"), " percent of its GDP and invested ", mean("total_investment"), " percent. The current account was ", account, " percent. ",
            "S − I and the current account differ by ", tenth(gap), " points in a typical year. ",
            if_positive(calc("-", all_, 4.5), words("The budget balance and the current account moved in the same direction in ", same, " of ", all_, " years."), ""),
        )  # fmt: skip

    own = real is not None and real.country in real.mine
    source = f"Saving, investment, and the current account come from the same source, in percent of GDP. The budget is the one of the general government. Data: {'your table for ' + the(real.country) + '; the other countries: ' if own else ''}{_source('national_saving')}"
    return lines_of_country(
        table, {names_[c]: (wide[c], colors[c]) for c in ACCOUNT}, country, title=words("Saving, investment, and the current account of ", THE_NAME), axis_title="Percent of GDP", bars=("current account",),
        still="Look for years in which the budget balance fell. Did the current account fall too, or did private saving or investment change?", first=first, source=source, subtitle="current account = S − I",
    )  # fmt: skip


def saving_and_investment(
    Y: float = Usual(100), C: float = Usual(70), I: float = Usual(20), G: float = Usual(15), T: float = Usual(12), S_private: float | None = None, S_government: float | None = None,  # noqa: E741
    name: str | None = None, country: str | None = None, year: int | None = None, data: object = None,
) -> SavingAndInvestment:  # fmt: skip
    """Saving, investment, and the trade balance, Chapters 18 and 19: what a country saves and does not invest at home goes abroad, NX = S − I.

    pm.saving_and_investment().plot()                             from private saving to net exports
    pm.saving_and_investment().change(G=20).plot(steps=True)      a larger budget deficit: the twin deficits
    pm.saving_and_investment().change(T=17).plot()                more taxes with the same consumption
    pm.saving_and_investment(S_private=18, S_government=-3).table()    the same economy, from its two parts

    With true data:

    japan = pm.saving_and_investment(country="Japan")             saving, the budget, and investment in the last year with data
    japan.plot("data")                                            all of them over the years, with a list of countries
    japan.sources()                                               where each number comes from

    Y: income of the country. The other numbers have the same unit, such as percent of GDP.
    C: consumption
    I: investment
    G: government purchases
    T: taxes minus transfers, such as pensions
    S_private: private saving, Y − T − C. With it and S_government, the model needs no Y, C, G, and T.
    S_government: government saving, T − G. Below zero, the government has a deficit.
    name: the name of the economy
    country: a real country, such as "Japan" or "JPN". Then the data set S_government, S_private, and I, in percent of GDP.
        S_government is the budget balance, and S_private is national saving minus the budget balance.
    year: the year of the data, such as 2010. Without it, the last year with data.
    data: your own table, with the columns year, national_saving, total_investment, current_account, and budget_balance (percent of GDP)

    The budget balance of the data also pays for public investment, so it is lower than the government saving of a statistical
    office. The part called private is higher by the same amount, and national saving is not affected.
    The graphs are "parts" and "data".
    """
    typed = given(S_private=S_private, S_government=S_government)
    if country is not None or data is not None or year is not None:
        refuse(country, data, Y=Y, C=C, I=I, G=G, T=T, S_private=S_private, S_government=S_government)
        real, year = one_year(country, year, data, *ACCOUNT)
        real.need(*ACCOUNT)
        saved, budget = fact_of(real, year, "national_saving"), fact_of(real, year, "budget_balance")
        facts = {
            "S_private": real.fact(clean(round(float(saved) - float(budget), 6)), f"national saving minus the budget balance, {year}", [year], "national_saving", "budget_balance"),
            "S_government": budget,
            "I": fact_of(real, year, "total_investment"),
        }  # fmt: skip
        made = SavingAndInvestment.make(name or real.country, S_private=facts["S_private"], S_government=facts["S_government"], I=facts["I"])
        made.meaning = made.meaning | {
            "S_private": "private saving, with public investment", "S_government": "budget balance of the government", "NX": "S minus I, which should be equal to the current account", "I": "investment, private and public",
        }  # fmt: skip
        return real.tell(made, facts, "All numbers are in percent of GDP. The budget balance also pays for public investment, so it is lower than government saving, and the private part is higher by the same amount.")
    if typed:
        if len(typed) == 1:
            other = "S_government" if typed == ["S_private"] else "S_private"
            raise ValueError(f"S_private and S_government belong together. Give {other} too.")
        if more := given(Y=Y, C=C, G=G, T=T):
            raise ValueError(f"S_private and S_government replace Y, C, G, and T, so leave out {listed(more)}.")
        return SavingAndInvestment.make(name or "Islandia", S_private=S_private, S_government=S_government, I=I)
    return SavingAndInvestment.make(name or "Islandia", Y=Y, C=C, I=I, G=G, T=T)


__all__ = ["Expenditure", "SavingAndInvestment", "gdp_expenditure", "one_year", "saving_and_investment"]
