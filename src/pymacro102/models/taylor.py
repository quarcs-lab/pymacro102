"""The policy rule of Chapter 13: the interest rate that a central bank sets when it looks at inflation and at short-run output."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import numpy as np
import pandas as pd

from pymacro102._draw import Drawing
from pymacro102._facts import Fact, Real, Usual, find, refuse, world
from pymacro102._live import NAME, THE_NAME, Graph, calc, if_positive, pick, when, words
from pymacro102._look import ALONG, BLUE, GAP, GUESS, INK, SHIFT, axis
from pymacro102._say import first_of, hundredth, minus, tenth
from pymacro102._words import clean, show, the
from pymacro102.models._make import Book, bar, dated
from pymacro102.models.identities import Part, Told, bridge, one_year
from pymacro102.models.realdata import cloud
from pymacro102.models.shortrun import GAP_NAME, ZERO, at_ends, ends_of, room
from pymacro102.models.truedata import numbers, short_run_output

HIGH = 50  # after a year with more inflation than this, the graph starts anew
LEAST = 10  # the number of years that the graph needs
RATES = {"Bolivia": "short_rate"}  # its central bank has no policy rate in the data, so the interbank rate stands for it
MEASURES = ("core", "headline")
SOURCES = (
    "John Taylor suggested r_bar = 2, pi_bar = 2, m = 0.5, and x = 0.5. A central bank can have other numbers. Where the exchange rate is fixed, as in Hong Kong or Denmark, the interest rate follows another central bank. "
    "Data: interest rates of the Bank for International Settlements, the Federal Reserve (via FRED), and the Banco Central de Bolivia (through the IMF); inflation of the OECD, the U.S. Bureau of Economic Analysis (via FRED), and the World Bank; "
    "short-run output of the OECD and the U.S. Congressional Budget Office (via FRED), or real GDP of the IMF and the Penn World Table compared with its trend"
)
NUMBERS = {"r_bar": 2.0, "π_bar": 2.0, "m": 0.5, "x": 0.5}


class TaylorRule(Book):
    """The nominal interest rate that the rule sets, for each rate of inflation."""

    function = "taylor_rule"
    keywords = ("π", "Y_tilde", "r_bar", "π_bar", "m", "x")
    arguments = {"π": "pi", "π_bar": "pi_bar"}
    also = {"pi_bar": "π_bar"}
    example = "i = R + π"
    limits = {
        "m": (0, 10, "It is the number of points by which the real interest rate reacts to one point of inflation, so it is zero or more."),
        "x": (0, 10, "It is the number of points by which the interest rate reacts to one percent of short-run output, so it is zero or more."),
    }
    meaning = {
        "π": "inflation (percent)",
        "Y_tilde": "short-run output (percent)",
        "r_bar": "real interest rate in the long run (percent)",
        "π_bar": "inflation target (percent)",
        "m": "response to inflation",
        "x": "response to short-run output",
        "R": "real interest rate of the rule (percent)",
        "i": "nominal interest rate of the rule (percent)",
    }
    shown = {"π": (r"\pi_t", "π<sub>t</sub>"), "Y_tilde": GAP_NAME, "r_bar": bar("r"), "π_bar": bar("π"), "m": bar("m"), "x": bar("x"), "R": dated("R"), "i": dated("i")}
    rows = ["R = r_bar + m (π − π_bar) + x Y_tilde", "i = R + π"]
    axes = (("π", "i"), ("Y_tilde", "i"), ("π", "R"), ("m", "i"))
    reach = {"π": (-2.0, 12.0), "Y_tilde": (-8.0, 8.0), "r_bar": (-1.0, 5.0), "π_bar": (0.0, 6.0), "m": (0.0, 2.0), "x": (0.0, 2.0)}
    graphs = {"rule": "_draw_rule", "parts": "_draw_parts", "data": "_draw_data"}
    worlds = ("data",)
    real_letters = ("π", "Y_tilde")
    main = "i"
    axis_names = {"i": "Nominal interest rate (percent), i", "R": "Real interest rate (percent), R"}
    shape = "line"
    actual: Fact | None = None  # what the central bank did in the same year
    measure: str | None = None

    WHY = {
        "π": ("Inflation is higher", "Inflation is lower"),
        "Y_tilde": ("The economy produces more, compared with its potential", "The economy produces less, compared with its potential"),
        "r_bar": ("The real interest rate of the long run is higher", "The real interest rate of the long run is lower"),
        "π_bar": ("The central bank accepts more inflation", "The central bank accepts less inflation"),
        "m": ("The central bank reacts more strongly to inflation", "The central bank reacts less strongly to inflation"),
        "x": ("The central bank reacts more strongly to short-run output", "The central bank reacts less strongly to short-run output"),
    }  # fmt: skip

    def _bank(self, d: Drawing) -> object:
        """What the central bank did, compared with the rule of now."""
        if self.actual is None:
            return ""
        gap = calc("-", float(self.actual), d.now("i"))
        near = calc("-", 0.05, calc("size", gap))
        return words(
            f" In {self.actual.years[0]}, {self._who()} was {show(round(float(self.actual), 2)).replace('-', '−')} percent on average, ",
            if_positive(near, "about the same as the rate of the rule.", words(tenth(calc("size", gap)), if_positive(gap, " points above the rule.", " points below the rule."))),
        )  # fmt: skip

    def _when(self, d: Drawing) -> object:
        """The year of the data, as long as nobody moved its numbers."""
        return "" if self.true is None else if_positive(d.left_the_data(), "", f", the numbers of {self.true.facts['π'].years[0]}")

    def _who(self) -> str:
        return "the interbank rate" if self.actual is not None and self.actual.columns == ("short_rate",) else "the policy rate"

    def _told(self, d: Drawing) -> object:
        real, normal = d.now("R"), d.now("r_bar")
        return words(
            "With inflation at ", hundredth(d.now("π")), " percent and short-run output at ", hundredth(d.now("Y_tilde")), " percent", self._when(d), ", the rule sets a nominal interest rate of ", hundredth(d.now("i")), " percent. The real interest rate is ", hundredth(real), " percent, ",
            first_of(
                (calc("-", calc("-", real, normal), 5e-4), "above its value of the long run, so it slows spending down."),
                (calc("-", calc("-", normal, real), 5e-4), "below its value of the long run, so it supports spending."),
                otherwise="its value of the long run.",
            ),
            if_positive(calc("-", minus(d.now("i")), 5e-4), " The rule asks for a rate below zero. A central bank cannot go far below zero, because people would hold cash.", ""),
            self._bank(d),
        )  # fmt: skip

    def _draw_rule(self) -> Graph:
        """The nominal interest rate for each rate of inflation: equation (10), with the response to output."""
        d = Drawing(self)
        ends = ends_of(d, "π", -2, 12)
        steady = [d.now("r_bar + π", at={"π": e}) for e in ends]
        d.line(list(ends), steady, INK, "real interest rate at its value of the long run<br>π = %{x:.3~g}<br>i = %{y:.3~g}", width=1.4, dash="dot")
        d.note(ends[1], d.now("r_bar + π", at={"π": calc("+", ends[0], calc("*", calc("-", ends[1], ends[0]), 0.28))}), "dotted: constant real rate", INK, xanchor="right", yanchor="middle")
        heights = [*at_ends(d, "i", "π", ends), *steady]
        if self.actual is not None:
            here, rate = self.of_data_all["π"], float(self.actual)
            d.mark(here, rate, "central bank", if_positive(calc("-", here, 5), "bottom left", "bottom right"), GAP, words(f"{self._who()} in {self.actual.years[0]}: {show(rate)} percent"))
            heights.append(rate)
        why = {i: (*said, "", "") for i, said in self.WHY.items()}
        why["π"] = (*self.WHY["π"], "The nominal interest rate has to rise by more than inflation, or the real interest rate does not rise.", "The nominal interest rate falls by more than inflation, so the real interest rate falls too.")
        why["m"] = (*self.WHY["m"], "The line turns around the point where inflation is at the target.", "The line turns around the point where inflation is at the target.")
        made = d.curve("π", "i", ends=ends, height=room(heights, -4, 20), title=words("The policy rule of ", d.place()), first=when(list(self.keywords), "", self._told(d)), reasons=why, still=self._question())
        made._picture.equations = [*d.equation("R"), *d.equation("i")]
        story = made._picture.story
        story["notes"] = [*story["notes"], {"moved": [i for i in self.keywords if i in d.now_numbers], "text": words(if_positive(calc("-", 1e-6, d.now("m")), "With m = 0, the real interest rate does not react to inflation. ", ""), self._told(d))}]
        return made

    def _question(self) -> str:
        return "Raise pi by one point. By how many points does the nominal rate rise? Then move m to zero, and try it again."

    def _draw_parts(self) -> Graph:
        """The parts of the interest rate of the rule."""
        parts = [
            Part("Real<br>rate, r̄", "r_bar", "0", BLUE, "the real interest rate of the long run"),
            Part("Infla-<br>tion, π", "π", "r_bar", SHIFT, "the part of inflation itself"),
            Part("m̄ ×<br>(π − π̄)", "m (π − π_bar)", "r_bar + π", ALONG, "the response to inflation"),
            Part("x̄ × Ỹ", "x Y_tilde", "r_bar + π + m (π − π_bar)", GUESS, "the response to output"),
            Part("The<br>rule, i", "i", "0", INK, "the nominal interest rate of the rule"),
        ]
        causes = {
            "π": Told(*self.WHY["π"], ["π", "m (π − π_bar)"], "So the nominal interest rate moves by more than inflation, and the real interest rate moves in the same direction."),
            "Y_tilde": Told(*self.WHY["Y_tilde"], ["x Y_tilde"]),
            "r_bar": Told(*self.WHY["r_bar"], ["r_bar"]),
            "π_bar": Told(*self.WHY["π_bar"], ["m (π − π_bar)"]),
            "m": Told(*self.WHY["m"], ["m (π − π_bar)"]),
            "x": Told(*self.WHY["x"], ["x Y_tilde"]),
        }  # fmt: skip

        def bank(d: Drawing, xs: list[int]) -> None:
            if self.actual is not None:
                rate = float(self.actual)
                d.line([-0.6, len(xs) - 0.4], [rate, rate], GAP, f"{self._who()} in {self.actual.years[0]}: {show(rate)} percent", width=1.6, dash="dash")
                d.note(-0.55, rate, "the central bank", GAP, xanchor="left", yanchor="bottom", yshift=1)

        return bridge(self, parts, causes, title="The interest rate of the rule in ", still="Which part would become zero with inflation at its target?", told=self._told, result=("i", "the nominal interest rate of the rule"), axis_title="Percent", equations=["R", "i"], unit=" percent", extra=bank, most=float(self.actual or 0))  # fmt: skip

    def _draw_data(self, country: str | None = None) -> Graph:
        """The policy rate of a real country beside the rule: Figure 13.16, for whole years."""
        real = self.true and self.true.real
        return rule_beside_data(self, country or (real.country if real else "United States"), real)


# The data ----------------------------------------------------------------------------------------------------


@dataclass
class Bank:
    """What the graph needs of one country: a table with the years, inflation, short-run output, and the rate."""

    table: pd.DataFrame
    core: bool
    official: bool
    mine: bool  # the numbers come from the table of the student
    column: str  # the column of the interest rate


def _bank_of(table: pd.DataFrame, country: str, measure: str | None, own: bool = False) -> Bank | None:
    """The complete years of a country, or None when there are too few of them."""
    one = table[table.country == country].drop_duplicates("year").set_index("year").sort_index()
    column = RATES.get(country, "policy_rate") if not own else "policy_rate"
    if own:
        gap, official = one.output_gap, True
    else:
        gap, official = short_run_output(table, country)
    t = pd.DataFrame({"headline": one.inflation, "core": one.core_inflation, "gap": gap.reindex(one.index), "rate": one[column]})
    known = t.rate.dropna().index
    if not len(known):
        return None
    t = t.loc[known[0] : known[-1]]
    head, core = (t.dropna(subset=[i, "gap"]).index for i in ("headline", "core"))
    use = measure or ("core" if len(core) and len(core) >= 0.9 * len(head) else "headline")
    t = t.assign(pi=t[use]).dropna(subset=["pi", "gap"])
    years = np.asarray(t.index)
    if len(years) > 1:
        t = t[years >= max([years[0], *(years[1:][np.diff(years) > 1])])]  # the last years without a gap
    wild = t.index[t.pi > HIGH]
    if len(wild) and (t.index > wild[-1]).sum() >= LEAST:
        t = t[t.index > wild[-1]]
    if t.rate.notna().sum() < (3 if own else LEAST):
        return None
    return Bank(t[["pi", "gap", "rate"]], use == "core", official, own, column)


@lru_cache
def _banks(measure: str | None) -> dict[str, Bank]:
    t = world()
    names = sorted({*t[t.policy_rate.notna()].country, *RATES})
    return {i: b for i in names if (b := _bank_of(t, i, measure)) is not None}


def rule_beside_data(model: TaylorRule, country: str, real: Real | None = None) -> Graph:
    """The rate of the rule and the rate of the central bank over the years, with a list of countries and a slider for each number of the rule."""
    table = real.table if real else world()
    banks = dict(_banks(model.measure))
    if real is not None and real.mine and {"inflation", "output_gap", "policy_rate"} <= set(real.own):
        for i in real.mine:
            if own := _bank_of(table, i, "core" if model.measure == "core" else None, own=True):
                banks[i] = own
    me = find(country, table, None) if country not in banks else country
    if me not in banks:
        raise ValueError(f"The data have too few complete years of the interest rate, inflation, and short-run output for {the(me)}, so this graph leaves it out. It has {len(banks)} countries, such as the United States, Japan, and Bolivia. A country with the euro has no policy rate of its own.")
    names = sorted(banks)
    start = {i: model._numbers.get(i, v) for i, v in NUMBERS.items()}
    d, places = cloud(me, names, start, None)
    here = d.now("me")

    def row(name: str, make) -> dict:
        return pick(here, d.table(name, [make(banks[i]) for i in names]))

    years, pi, gap, rate = row("years", lambda b: [int(y) for y in b.table.index]), row("pi", lambda b: numbers(b.table.pi)), row("gap", lambda b: numbers(b.table.gap)), row("rate", lambda b: numbers(b.table.rate))
    letters = list(start)
    d.shift, d.timed = letters, True

    def rule(f) -> dict:
        return calc("+", calc("+", calc("+", f("r_bar"), pi), calc("*", calc("-", pi, f("π_bar")), f("m"))), calc("*", gap, f("x")))

    now, was = rule(d.now), rule(d.start)
    d.old(years, was, now, INK, "%{x}<br>the rule before: %{y:.3~g} percent", visible=when(letters, True, False))
    d.line(years, now, INK, "%{x}<br>the rule: %{y:.3~g} percent", width=2.4)
    d.line(years, rate, BLUE, words("<b>", NAME, "</b>, %{x}<br>the central bank: %{y:.3~g} percent"), width=3)
    d.legend = [{"mark": "line", "text": "the central bank", "color": BLUE, "show": True}, {"mark": "line", "text": "the rule", "color": INK, "show": True}]
    # a year without a rate counts as zero in both lists, and `has` leaves it out of the sums
    has, filled = row("has", lambda b: [float(v) for v in b.table.rate.notna()]), row("filled", lambda b: numbers(b.table.rate.fillna(0)))
    count = calc("sum", has)
    off = calc("*", calc("-", filled, now), has)
    mean, far = calc("/", calc("sum", off), count), calc("/", calc("sum", calc("size", off)), count)
    top = row("top", lambda b: clean(float(np.ceil(1.08 * max(8, b.table.rate.max())))))
    low = row("low", lambda b: clean(float(np.floor(1.1 * min(-1, b.table.rate.min())))))
    d.layout["xaxis"] = axis("Year", range=[calc("-", calc("min", years), 0.5), calc("+", calc("max", years), 0.5)])
    d.layout["yaxis"] = axis("Interest rate (percent, yearly average)", range=[calc("least", low, calc("*", calc("min", now), 1.1)), calc("most", top, calc("*", calc("max", now), 1.08))], **ZERO)
    d.layout["margin"] |= {"r": 24}
    text = lambda make: pick(here, d.table(make.__name__, [make(i) for i in names]))  # noqa: E731

    def begin(i: str) -> str:
        return str(banks[i].table.index[0])

    def end(i: str) -> str:
        return str(banks[i].table.index[-1])

    def said(i: str) -> str:
        return "core inflation, without food and energy" if banks[i].core else "headline inflation, with food and energy"

    def output(i: str) -> str:
        if banks[i].mine:
            return "All three numbers are from your table."
        return "The numbers for short-run output are official estimates." if banks[i].official else "Short-run output is an estimate of this library, real GDP compared with its own trend, and it is least reliable in the last years."

    def bank(i: str) -> str:
        if banks[i].column == "short_rate":
            return " The data have no policy rate here, so the blue line is the interest rate between banks."
        return " The blue line has a gap in the years without a policy rate." if banks[i].table.rate.isna().any() else ""

    told = words(
        "From ", text(begin), " to ", text(end), ", the interest rate of ", THE_NAME, " was ",
        if_positive(calc("-", 0.05, calc("size", mean)), "on average the same as the one of the rule", words(tenth(calc("size", mean)), if_positive(mean, " points above the rule on average", " points below the rule on average"))),
        ". The usual distance between the two lines is ", tenth(far), " points. The rule uses ", text(said), ". ", text(output), text(bank),
    )  # fmt: skip
    d.source = SOURCES
    still = words(if_positive(calc("-", d.now("x"), 1e-9), "Move x to zero: this is the simple rule of Chapter 13, which looks only at inflation. ", "With x = 0, this is the simple rule of Chapter 13, which looks only at inflation. "), "Which numbers bring the two lines close to each other, and in which years does no number help?")
    return d.finish(words("The interest rate of ", THE_NAME, " and the policy rule"), d.story([], [], still, [], told), d.sliders(letters), [], "i = r̄ + π + m̄ (π − π̄) + x̄ Ỹ", places=places, height=460)


# The function ------------------------------------------------------------------------------------------------


def taylor_rule(
    pi: float = Usual(4), Y_tilde: float = Usual(0), r_bar: float = 2, pi_bar: float = 2, m: float = 0.5, x: float = 0.5, name: str | None = None,
    country: str | None = None, year: int | None = None, inflation: str | None = None, data: object = None,
) -> TaylorRule:  # fmt: skip
    """The policy rule of Chapter 13: the central bank raises its interest rate when inflation is above the target, i = r_bar + π + m (π − π_bar) + x Ỹ.

    pm.taylor_rule().plot()                              the interest rate for each rate of inflation
    pm.taylor_rule().change(pi=6).plot(steps=True)       more inflation: a movement along the rule
    pm.taylor_rule().change(Y_tilde=-4).plot("parts")    a recession, and the parts of the interest rate
    pm.taylor_rule(x=0).plot()                           the simple rule of Chapter 13, without short-run output

    With true data:

    us = pm.taylor_rule(country="United States")         inflation and short-run output of the last year with a policy rate
    us.plot("data")                                      the rule beside the policy rate over the years, with a list of countries
    us.sources()                                         where each number comes from

    All rates and short-run output are in percent: 4 is 4 percent.

    pi: inflation
    Y_tilde: short-run output
    r_bar: real interest rate in the long run. John Taylor suggested 2 percent.
    pi_bar: inflation target
    m: response to inflation. With m=0.5, one more point of inflation raises the real rate by 0.5 points and the nominal rate by 1.5 points.
    x: response to short-run output. With x=0, the rule looks only at inflation.
    name: the name of the economy
    country: a real country, such as "Japan" or "JPN". Then the data set pi and Y_tilde. The four numbers of the rule stay.
    year: the year of the data, such as 2022. Without it, the last year that also has the interest rate of the central bank. For a
        country with the euro, this is a year before the euro, such as 1998 for Germany.
    inflation: "core" for prices without food and energy, or "headline" for all consumer prices. Without it, the library takes
        core inflation when the data have it for this country and this year, and else headline inflation.
    data: your own table, with the columns year, inflation (percent a year), output_gap (percent), and policy_rate (percent)

    The graphs are "rule", "parts", and "data".
    """
    numbers_ = {"r_bar": r_bar, "π_bar": pi_bar, "m": m, "x": x}
    if inflation is not None and inflation not in MEASURES:
        raise ValueError(f'inflation is "core" or "headline", and not {inflation!r}. A rate of inflation is pi, such as pi=4.')
    if country is None and data is None and year is None:
        made = TaylorRule.make(name or "Islandia", **{"π": pi, "Y_tilde": Y_tilde}, **numbers_)
        made.measure = inflation
        return made
    refuse(country, data, pi=pi, Y_tilde=Y_tilde)
    return _of_country(numbers_, name, country, year, inflation, data)


def _of_country(numbers_: dict[str, float], name: str | None, country: str | None, year: int | None, inflation: str | None, data: object) -> TaylorRule:
    """Inflation and short-run output of one year, and the rate that the central bank set."""
    real, _ = one_year(country, None, data, *(("inflation",) if inflation != "core" else ("core_inflation",)))
    own = real.own and real.country in real.mine
    one = real.all.set_index("year")
    if own:
        gap, official = (one.output_gap.dropna(), True) if real.has("output_gap") else (pd.Series(dtype=float), True)
    else:
        gap, official = short_run_output(real.table, real.country)
    column = "policy_rate" if own else RATES.get(real.country, "policy_rate")
    head, core = one.inflation.dropna(), one.core_inflation.dropna()
    price = core if inflation == "core" else head if inflation == "headline" else core.combine_first(head)
    ready = price.index.intersection(gap.index) if len(gap) else price.index
    if not own and not len(gap):
        raise ValueError(f"The data have too few years of real GDP for {the(real.country)}, so there is no short-run output.")
    if not len(ready):
        raise ValueError(f"No year of {the(real.country)} has both inflation and short-run output.")
    chosen = year
    if year is None:
        rate_too = ready.intersection(one[column].dropna().index)
        year = int((rate_too if len(rate_too) else ready).max())
    if isinstance(year, bool) or not isinstance(year, int):
        raise ValueError(f"year is one year, such as year=2023, and not {year!r}.")
    if year not in ready:
        raise ValueError(f"The data do not have inflation and short-run output of {the(real.country)} for {year}. They have both from {int(ready.min())} to {int(ready.max())}. Choose one of these years with year=.")
    real.start = real.end = year
    real.rows = real.all[real.all.year == year]
    is_core = inflation == "core" or (inflation is None and year in core.index)
    facts: dict[str, Fact | None] = {
        "π": real.fact(price[year], f"{'core inflation, without food and energy,' if is_core else 'headline inflation, with food and energy,'} in {year}", [year], "core_inflation" if is_core else "inflation"),
        "Y_tilde": real.fact(gap[year], f"short-run output in {year}, {'an official estimate' if official and not own else 'from your table' if own else 'an estimate of this library: real GDP compared with its own trend'}", [year], *(("output_gap",) if official else ("growth", "real_gdp"))) if len(gap) else None,
    }  # fmt: skip
    made = TaylorRule.make(name or real.country, **{"π": facts["π"], "Y_tilde": facts["Y_tilde"] if facts["Y_tilde"] is not None else 0.0}, **numbers_)
    made.measure = inflation
    note = ""
    if real.has(column) and year in one[column].dropna().index:
        made.actual = real.fact(one[column][year], "", [year], column)
        late = f"After {year}, the data have no such rate for {the(real.country)} alone. " if chosen is None and not own and year < int(ready.max()) else ""
        note = f"{late}The central bank: {'the interest rate between banks, because the data have no policy rate' if column == 'short_rate' else 'the average policy rate of the year'}, from {made.actual.source}."
    return real.tell(made, facts, note)


__all__ = ["TaylorRule", "taylor_rule"]
