"""The exchange rate, a fixed exchange rate, and trade beside true data: Chapters 19 and 20."""

from __future__ import annotations

import pandas as pd

from pymacro102._data import source_of
from pymacro102._facts import Fact, Real, span, world
from pymacro102._live import NAME, THE_NAME, Graph, pick, words
from pymacro102._look import ALONG, BLUE, GRAY, SHIFT
from pymacro102._say import tenth
from pymacro102._words import show, the
from pymacro102.models.truedata import lines_of_country, path_beside_data

US = "United States"
BASKET = 100.0  # dollars: the goods that cost so much in the United States have the price P in the other country
MIXED = {"Zimbabwe": "its inflation is in its own money, and its exchange rate in the data is the one of the US dollar"}
PEGGED = 2.0  # an exchange rate that moves by less than so many percent between its lowest and its highest year is called fixed


def signed(x: float, digits: int = 1) -> str:
    return show(round(x, digits)).replace("-", "−")


def points(x: float, digits: int = 1) -> str:
    """0.7 percentage points, and 1 percentage point"""
    told = signed(abs(x), digits)
    return f"{told} percentage {'point' if told == '1' else 'points'}"


def abroad(real: Real, *columns: str) -> pd.DataFrame:
    """The same columns for the United States, from the table of the library."""
    return real.table[real.table.country == US].set_index("year")[list(columns)]


def with_the_us(real: Real) -> None:
    if real.country == US:
        raise ValueError('This model compares a country with the United States, so it needs another country, such as country="Japan".')
    if real.country in MIXED and real.country not in real.mine:
        raise ValueError(f"{real.country} is left out here, because {MIXED[real.country]}.")


# The exchange rate ------------------------------------------------------------------------------------------


def currency_years(real: Real) -> pd.DataFrame:
    """The exchange rate and the two inflation rates, for the last years without a gap. The first year needs only its exchange rate."""
    t = real.rows.set_index("year")[["exchange_rate", "price_level", "inflation"]]
    t = t.join(abroad(real, "inflation").rename(columns={"inflation": "inflation_w"}))
    values = real.values("exchange_rate", "price_level", "inflation", least=6)
    last = int(values.dropna().index[-1])
    first = last
    while first - 1 in t.index and t.loc[first, ["exchange_rate", "inflation", "inflation_w"]].notna().all() and pd.notna(t.exchange_rate[first - 1]):
        first -= 1
    t = t.loc[first:last]
    if len(t) < 6:
        raise ValueError(f"The exchange rate or the prices of {the(real.country)} have gaps in these years. Choose others with start= and end=.")
    return t


def exchange_numbers(real: Real) -> tuple[dict[str, Fact | None], pd.DataFrame]:
    """Prices and interest rates of the last year, and the inflation rates of all years."""
    with_the_us(real)
    t = currency_years(real)
    first, last = int(t.index[0]), int(t.index[-1])
    later = t.iloc[1:]

    def yearly(column: str, whose: str) -> Fact:
        rate = float((1 + later[column] / 100).prod()) ** (1 / len(later)) - 1
        return Fact(rate, f"the average inflation rate{whose}, {span((first + 1, last))}", (first + 1, last), len(later), ("inflation",), real.source("inflation") if not whose else source_of("inflation", US, real.table))

    facts: dict[str, Fact | None] = {
        "P": real.fact(BASKET * t.price_level[last] * t.exchange_rate[last], f"the price, in the currency of the country, of the goods that cost {BASKET:g} dollars in the United States, {last}", [last], "price_level", "exchange_rate"),
        "π": yearly("inflation", ""), "π_w": yearly("inflation_w", " of the United States"), "i": None, "i_w": None,
    }  # fmt: skip
    if real.has("short_rate"):
        own, theirs = real.all.set_index("year").short_rate.get(last), abroad(real, "short_rate").short_rate.get(last)
        if pd.notna(own) and pd.notna(theirs):
            facts["i"] = real.fact(own / 100, f"the short-term interest rate of {last}", [last], "short_rate")
            facts["i_w"] = Fact(theirs / 100, f"the short-term interest rate of the United States in {last}", (last, last), 1, ("short_rate",), source_of("short_rate", US, real.table))
    return facts, t


FAR_APART = 0.10  # two inflation rates that differ by more than this: the interest rates then say more about prices than about the gain of investors


def in_the_data(model, d) -> object:
    """What one unit of the currency is worth in the model and in the data, and a warning when the two inflation rates are far apart."""
    if model.true is None:
        return ""
    facts, t = exchange_numbers(model.true.real)
    last, where = int(t.index[-1]), the(model.true.country)
    told = f" US dollars in the model. In the data, it was worth {show(float(f'{1 / t.exchange_rate[last]:.3g}'))} US dollars in {last}, on average."
    gap = facts["π"] - facts["π_w"]
    if abs(gap) > FAR_APART and facts["i"] is not None:
        told += (
            f" From {t.index[1]} to {last}, inflation of {where} was {signed(100 * abs(gap))} points a year {'higher' if gap > 0 else 'lower'} than in the United States. "
            "A large part of the difference between the interest rates then pays for inflation that people expect. This model leaves such inflation out, so its answer does not describe these years."
        )
    return words(f" One unit of the currency of {where} is worth ", d.now("E"), told)


def currency_beside_data(model) -> Graph:
    """What one unit of the currency was worth in dollars, and what relative prices alone would give."""
    real = model.true.real
    _, t = exchange_numbers(real)
    first, last, where = int(t.index[0]), int(t.index[-1]), the(real.country)
    true = 100 * t.exchange_rate.iloc[0] / t.exchange_rate
    growth = ((1 + t.inflation_w / 100) / (1 + t.inflation / 100)).to_numpy()
    prices = [100.0]
    for one in growth[1:]:
        prices.append(prices[-1] * one)
    end, told = float(true.iloc[-1]), float(prices[-1])
    level_ = float(t.price_level[last])

    def went(x: float) -> str:
        return "about as much as at the start" if abs(x - 100) < 0.5 else f"{signed(abs(x - 100))} percent {'more' if x > 100 else 'fewer'}"

    first_ = (
        f"In {last}, one unit of the currency of {where} bought {went(end)}{' US dollars than in ' + str(first) if abs(end - 100) >= 0.5 else ''}. "
        f"If only the prices in the two countries counted, it would have bought {went(told)}. "
        f"The rest is a change of the real exchange rate. In {last}, the goods that cost 100 dollars in the United States cost {show(round(100 * level_, 1))} dollars in {where}, and not 100 as the model says for the long run."
    )  # fmt: skip
    return path_beside_data(
        model, lambda t: f"100 × ((1 + π_w) / (1 + π))^{t}", [int(y) for y in t.index], true, title=f"The value of the currency of {where} in US dollars, {first} to {last}",
        said="value of the currency", axis_title=f"Value in US dollars ({first} = 100)", first=first_,
        still="Move pi, the inflation of this country, until the black line ends where the blue one ends. Is this close to the true inflation rate?",
        more=(([round(v, 2) for v in prices], GRAY, "dot", "relative prices of each year"),), names=("the model, with average inflation", "the data"),
        note=f"The exchange rate is the average of each year. All lines begin at 100 in {first}, so the graph compares changes and not levels.",
    )  # fmt: skip


# A fixed exchange rate ------------------------------------------------------------------------------------------


def peg_numbers(real: Real) -> tuple[dict[str, Fact | None], pd.DataFrame]:
    """The average interest rate of the United States, what investors get in the country above it, and the exchange rate of the last year."""
    with_the_us(real)
    t = real.values("short_rate", "exchange_rate", least=3).join(abroad(real, "short_rate").rename(columns={"short_rate": "short_rate_w"})).dropna()
    years = list(t.index)
    start = max([i for i in range(1, len(years)) if years[i] - years[i - 1] > 1], default=0)
    t = t.iloc[start:]
    if len(t) < 3:
        raise ValueError(f"The interest rate or the exchange rate of {the(real.country)} has gaps in these years. Choose others with start= and end=.")
    before = real.all.set_index("year").exchange_rate.reindex([t.index[0] - 1, *t.index]).shift().loc[t.index]
    t = t.assign(loss=100 * (1 - before / t.exchange_rate)).dropna()  # how much of its value in dollars the currency lost in this year
    first, last = int(t.index[0]), int(t.index[-1])
    own, theirs = float(t.short_rate.mean()) / 100, float(t.short_rate_w.mean()) / 100
    asked = 1 - (1 + theirs) / (1 + own)
    when = span((first, last))
    return {
        "i_w": Fact(theirs, f"the average short-term interest rate of the United States, {when}", (first, last), len(t), ("short_rate",), source_of("short_rate", US, real.table)),
        "fall": real.fact(asked, f"the fall that would explain why the short-term interest rate was {points(100 * (own - theirs), 2)} higher than in the United States, {when}", t.index, "short_rate") if asked > 5e-5 else None,
        "E_fix": real.fact(1 / t.exchange_rate[last], f"the US dollars for one unit of the currency in {last}", [last], "exchange_rate"),
    }, t  # fmt: skip


def peg_note(real: Real) -> str:
    """What the two averages can say, for the source line below each graph."""
    _, t = peg_numbers(real)
    gap = t.short_rate.mean() - t.short_rate_w.mean()
    if gap > 0:
        return "The number of fall is what investors would have to expect if only the exchange rate counted. The gap of the interest rates also pays for other risks, and it depends on rules for flows of money."
    return f"The own interest rate was {points(gap, 2)} below the one of the United States on average, so these data show no fall that investors expect."


def moved(t: pd.DataFrame) -> float:
    return float(100 * (t.exchange_rate.max() / t.exchange_rate.min() - 1))


def without_a_peg(model) -> str:
    """The years of the data, such as "2000 to 2023", when the exchange rate was not fixed in them. Without true data, or with a fixed exchange rate, nothing."""
    if model.true is None:
        return ""
    _, t = peg_numbers(model.true.real)
    return "" if moved(t) < PEGGED else span((int(t.index[0]), int(t.index[-1])))


def peg_beside_data(model) -> Graph:
    """Both interest rates, the one that the model asks for, and the loss of the currency in each year."""
    real = model.true.real
    _, t = peg_numbers(real)
    first, last, where = int(t.index[0]), int(t.index[-1]), the(real.country)
    own, theirs, spread = float(t.short_rate.mean()), float(t.short_rate_w.mean()), moved(t)
    fixed = spread < PEGGED
    begin = (
        f"From {first} to {last}, the exchange rate of {where} was {'fixed' if spread < 1e-6 else 'almost fixed'}: {show(float(f'{t.exchange_rate[last]:.4g}'))} units of its currency for one US dollar. " if fixed
        else f"From {first} to {last}, the exchange rate of {where} was not fixed to the US dollar: in its most expensive year, a dollar cost {signed(spread)} percent more than in its cheapest year. So the model of a peg does not describe these years. "
    )  # fmt: skip
    gap = own - theirs
    told = (
        f"{begin}The short-term interest rate was {signed(own)} percent on average, and {signed(theirs)} percent in the United States. "
        + (f"With free flows of money, the model needs a fall of {show(round(100 * model.true.facts['fall'], 2))} percent a year that investors expect, to explain the difference. Other risks and rules for flows of money can explain it too, and the data do not separate them." if "fall" in model.true.facts
           else f"It was {points(gap)} lower. " + ("With a peg that investors trust, the model says that both rates are equal. Rules for flows of money can keep them apart." if fixed else "Investors can accept this when they expect the currency to rise."))
    )  # fmt: skip
    rates = [round(v / 100, 6) for v in t.short_rate_w]
    return path_beside_data(
        model, lambda t: f"100 × ((1 + ({rates[t]:.6f})) / (1 − fall) − 1)", [int(y) for y in t.index], t.short_rate, title=f"The interest rate and the exchange rate of {where}, {first} to {last}",
        said="interest rate", axis_title="Percent a year", unit=" percent", low=None, first=told,
        still=("Set fall to zero: investors trust the peg." if "fall" in model.true.facts else "Raise fall, the loss that investors expect.") + " In which years is the blue line far from the black one?",
        more=(([round(v, 2) for v in t.short_rate_w], GRAY, "dot", "interest rate of the United States"), ([round(v, 2) for v in t.loss], ALONG, "dash", "loss of the currency against the dollar")),
        names=("the model: the rate that defends the peg", "interest rate of the country"), tell=(),
        note="The black line takes the interest rate of the United States of each year, and the same fall in every year. The exchange rate is the official one, as the average of the year.",
    )  # fmt: skip


# Trade over the years -----------------------------------------------------------------------------------------------


def trade_over_the_years(country: str | None) -> Graph:
    """Exports and imports of one country, in percent of its GDP."""
    t = world()
    wide = {i: t.pivot(index="year", columns="country", values=i).loc[1960:] for i in ("exports", "imports")}
    both = wide["exports"].notna() & wide["imports"].notna()
    names = sorted(both.columns[both.sum() >= 10])
    wide = {i: v.where(both)[names] for i, v in wide.items()}
    begin = {i: int(both[i][both[i]].index[0]) for i in names}
    end = {i: int(both[i][both[i]].index[-1]) for i in names}

    def first(d, all_: list[str]):
        def row(name: str, values: list) -> dict:
            return pick(d.now("me"), d.table(name, values))

        a, b = (row(f"open {k}", [round(float(wide["exports"][i][y[i]] + wide["imports"][i][y[i]]), 1) for i in all_]) for k, y in (("begin", begin), ("end", end)))
        return words(
            "Exports and imports together were ", tenth(a), " percent of the GDP of ", THE_NAME, " in ", row("begin", [str(begin[i]) for i in all_]), ", and ", tenth(b), " percent in ", row("end", [str(end[i]) for i in all_]),
            ". This number can be above 100, because GDP counts only the value that a country adds, and exports count the imported parts too.",
        )  # fmt: skip

    return lines_of_country(
        t, {"exports": (wide["exports"], BLUE), "imports": (wide["imports"], SHIFT)}, country or "Bolivia", title=words("The trade of ", NAME), axis_title="Percent of GDP",
        still="In the model, exports pay for imports in each country. In which years do the two lines differ here? The difference is net exports, the topic of foreign_debt.", first=first,
        source=f"Goods and services. The model of this page has invented numbers, and these data do not set them. Data: {source_of('exports', US)}",
    )  # fmt: skip


__all__ = ["currency_beside_data", "in_the_data", "exchange_numbers", "peg_beside_data", "peg_note", "peg_numbers", "trade_over_the_years", "without_a_peg"]
