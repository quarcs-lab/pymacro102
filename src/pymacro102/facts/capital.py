"""Investment, capital, and the sources of growth and of income gaps."""

from __future__ import annotations

import numpy as np
import pandas as pd

from pymacro102._data import LEFT_OUT
from pymacro102._facts import listed, world
from pymacro102._words import capital, the
from pymacro102.facts._accounting import Contributions, Coverage, Gaps
from pymacro102.facts._ask import What, who
from pymacro102.facts._files import File
from pymacro102.facts._lines import Lines
from pymacro102.facts._sources import PENN
from pymacro102.facts._told import IRELAND, Cloud, Told, one_name

INVESTMENT_RATE = What("investment_rate", "the investment rate", "percent of GDP", (
    File("ch05/fig5-10.csv", {"": "investment_rate"}, PENN, wide={"inv_rate_kor": "South Korea", "inv_rate_usa": "United States", "inv_rate_phl": "Philippines"}),
    File("ch05/pwt_panel.csv", {"inv_rate": "investment_rate"}, PENN),
), note="The shares count goods at international prices.", label="investment rate", about={"Ireland": IRELAND})  # fmt: skip


def investment_rate(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """Investment in percent of GDP over the years, at international prices.

    form: "level" or "change". "change" is in percentage points.
    by: "region" and "income" show the median country of each group of countries, and "decade" the average of each ten years.
    average: average=10 shows the average of the ten years that end in each year.
    data: a table with the columns country, year, and investment_rate, in percent of GDP.

    pm.facts.investment_rate(["Bolivia", "Chile", "South Korea"], start=1970)
    pm.facts.investment_rate("OECD", country="Japan")
    pm.facts.investment_rate("Latin America and Caribbean", year=2023)
    """
    return Told("investment_rate", locals(), INVESTMENT_RATE, ["South Korea", "United States", "Philippines"], model='solow(country="South Korea")', story="Where did the investment rate rise for many years, and where did it stay?", story_year="Which countries invest a large part of their GDP, and are they growing fast?")


# Capital across countries -----------------------------------------------------------------------------------

CAPITAL_FILE = File("ch05/fig5-3.csv", {"inv_rate_avg_1990_2023": "investment_rate", "ky_2023": "capital_output_ratio"}, PENN)
INVESTMENT_AVERAGE = What("investment_rate", "the investment rate", "percent of GDP", (CAPITAL_FILE,), label="investment rate")
CAPITAL_OUTPUT = What("capital_output_ratio", "the capital-output ratio", "years of GDP", (CAPITAL_FILE,), kind="ratio", label="capital-output ratio")


def investment_and_capital(countries=None, *, country=None, start=None, end=None, form="level", data=None) -> Cloud:
    """The investment rate and the capital-output ratio, one point for each country.

    The investment rate is the average from start to end, and the capital-output ratio is the one of the last year. Without years: 1990 to 2023.
    form: only "level", because the investment rate is a percentage.
    data: a table with the columns country, investment_rate (percent of GDP), and capital_output_ratio (years of GDP), one row for each country.

    pm.facts.investment_and_capital(country="Bolivia")
    pm.facts.investment_and_capital("Latin America and Caribbean", start=1970, end=2000)
    """

    typed = locals()

    def cross(typed: dict) -> tuple[pd.DataFrame, str]:
        a, b = _period(typed, 1990, 2023, 1951)
        t = world()
        t = t[t.year.between(a, b) & ~t.country.isin(LEFT_OUT)]
        w = t.pivot(index="year", columns="country", values="investment_rate")
        x = w.mean().where(w.notna().sum() >= 0.9 * (b - a + 1))
        last = t[t.year == b].set_index("country")
        made = pd.DataFrame({"investment_rate": x, "capital_output_ratio": last.capital_per_person / last.gdp_per_person}).dropna()
        return made.rename_axis("country").reset_index(), f"investment rate, {a} to {b}, and capital-output ratio, {b}"

    usual = [i for i in CAPITAL_FILE.table().country if i not in LEFT_OUT]
    return Cloud("investment_and_capital", typed, INVESTMENT_AVERAGE, CAPITAL_OUTPUT, usual=usual, cross=cross, model='solow(country="Bolivia")', story="Do countries that invest more have more capital for each dollar of output? The Solow model says so.",
                  note="" if data is not None else "Capital is the estimate of the book: it adds up the investment of all years, and 5 percent of the capital wears out in a year.")  # fmt: skip


def _period(typed: dict, first: int, last: int, least: int, most: int = 2023) -> tuple[int, int]:
    """start and end of a topic with one number for a whole period."""
    a, b = (typed.get(i) if typed.get(i) is not None else usual for i, usual in (("start", first), ("end", last)))
    for name, v in (("start", a), ("end", b)):
        if isinstance(v, bool) or not isinstance(v, (int, np.integer)):
            raise ValueError(f"{name} is a year, such as {name}=1990, and not {v!r}.")
    if a >= b:
        raise ValueError(f"start={a} needs to be earlier than end={b}. This topic compares countries over a whole period.")
    if a < least or b > most:
        raise ValueError(f"These data go from {least} to {most}. Choose start= and end= inside of these years.")
    return a, b


# Investment and income --------------------------------------------------------------------------------------

STUDY = "Mankiw, Romer, and Weil (1992)"
MRW = File("appF/mrw1992.csv", {"inv_gdp": "investment_rate", "gdp_85": "income", "non_oil": "non_oil"}, f"{STUDY}, table of their appendix, from the Penn World Table 4.0", kept=False)
MRW_TODAY = File("appF/pwt_mrw.csv", {"s_k": "investment_rate_today", "gdppc_end": "income_today"}, f"Numbers of 1960 to 1985 from the {PENN}", kept=False, shape=lambda t: t[t.window == "1960-1985"].drop(columns=["start", "end"]))
SHARE = What("investment_rate", "the investment rate", "percent of GDP", (MRW,), kind="ratio", label="investment rate")
INCOME = What("income", "income", "US dollars of 1985 for each person of working age", (MRW,), kind="amount", money=True)
STUDIES = {
    "study of 1992": (SHARE, INCOME),
    "today": (What("investment_rate", "the investment rate", "percent of GDP", (File("ch05/pwt_panel.csv", {"inv_rate": "investment_rate"}, PENN),), kind="ratio", label="investment rate"),
              What("income", "income per person", "US dollars of 2021, international prices", (File("ch05/pwt_panel.csv", {"gdp_pc": "income"}, PENN),), kind="amount", money=True)),
    "investment, then and today": (What("investment_rate", "the investment rate in the study of 1992", "percent of GDP", (MRW,), kind="ratio", label="investment rate, study of 1992"), What("investment_rate_today", "the investment rate in the data of today", "percent of GDP", (MRW_TODAY,), kind="ratio", label="investment rate, today")),
    "income, then and today": (What("income", "income in the study of 1992", "US dollars of 1985 for each person of working age", (MRW,), kind="amount", money=True, label="income, study of 1992"), What("income_today", "income in the data of today", "US dollars of 2021 for each person", (MRW_TODAY,), kind="amount", money=True, label="income, today")),
}  # fmt: skip


def investment_and_income(countries=None, *, country=None, start=None, end=None, form="log", measure=None, data=None) -> Cloud:
    """The investment rate and income, one point for each country.

    The usual data are the ones of a famous study of economic growth, by Mankiw, Romer, and Weil (1992): investment from 1960 to 1985, and income in 1985.
    form: "log", with ratio scales, or "level".
    measure: "study of 1992" has the numbers of this study, and "today" the ones of the Penn World Table for the years of start= and end=. "investment, then and today" and "income, then and today" show how much the old and the new data agree.
    data: a table with the columns country, investment_rate (percent of GDP), and income (dollars for one person), one row for each country.

    pm.facts.investment_and_income(country="Bolivia")
    pm.facts.investment_and_income("all", start=1990, end=2023)
    pm.facts.investment_and_income(measure="investment, then and today")
    """
    typed = locals()
    years = start is not None or end is not None
    word = ("today" if years or data is not None else "study of 1992") if measure is None else " ".join(str(measure).lower().replace("_", " ").split())
    word = {"1992": "study of 1992", "then": "study of 1992"}.get(word, word)
    if word not in STUDIES:
        from pymacro102._words import suggest

        raise ValueError(f"There is no measure {measure!r} here.{suggest(word, STUDIES)} You can choose: {', '.join(repr(k) for k in STUDIES)}.")
    if years and word != "today":
        raise ValueError(f'The {STUDY.split(" (")[0]} study has only the years 1960 to 1985. With start= and end=, write measure="today".')
    x, y = STUDIES[word]

    def cross(typed: dict) -> tuple[pd.DataFrame, str]:
        if word == "today":
            a, b = _period(typed, 1990, 2023, 1950)
            t = STUDIES["today"][0].files[0].table().merge(STUDIES["today"][1].files[0].table(), how="outer", on=["country", "time"])
            t = t[t.time.between(a, b) & ~t.country.isin(LEFT_OUT)]
            w = t.pivot(index="time", columns="country", values="investment_rate")
            made = pd.DataFrame({"investment_rate": w.mean().where(w.notna().sum() >= 0.9 * (b - a + 1)), "income": t[t.time == b].set_index("country").income}).dropna()
            return made[made.investment_rate > 0].rename_axis("country").reset_index(), f"investment rate, {a} to {b}, and income, {b}"
        old = MRW.table().dropna()
        if word == "study of 1992":
            return old, "investment rate, 1960 to 1985, and income, 1985"
        return old.merge(MRW_TODAY.table(), on="country"), "investment rate, 1960 to 1985" if word.startswith("investment") else "1985"

    if word == "today":
        usual = "all" if data is not None else [i for i in CAPITAL_FILE.table().country if i not in LEFT_OUT]
    elif word == "study of 1992":
        usual = _non_oil()
    else:
        usual = [i for i in MRW.table().dropna().country if i in set(MRW_TODAY.table().country)]
    alone = country if country is not None else countries if isinstance(countries, str) else countries[0] if one_name(countries) else None
    note = {"study of 1992": _of_oil(alone) if countries is None or one_name(countries) else "", "today": "The investment rate counts goods at international prices.",
            "investment, then and today": "Both numbers describe the same countries and the same years. Prices, methods, and national accounts changed since then."}.get(word, "The two units differ, dollars of 1985 for each person of working age and dollars of 2021 for each person, so compare the order of the countries and not the numbers.")
    same = "Both variables measure the same thing in two releases of the data, so the line shows how well they agree, and no cause." if "then" in word and word != "study of 1992" else ""  # fmt: skip
    return Cloud("investment_and_income", typed, x, y, usual=usual, cross=cross, equal="equal numbers" if word.startswith("investment") else "", model='augmented_solow(country="Bolivia")', note=note if data is None else "", no_cause=same,
                  story="Are countries with a high investment rate richer?" if "then" not in word else "Which countries look different in the data of today?")  # fmt: skip


def _of_oil(alone: str | None) -> str:
    """The sample of the study, also when one country is marked that lives from oil."""
    name = who(alone, None, [], MRW.table()).marked if alone is not None else None
    more = f", but the graph has {the(name)}, because you chose it" if name and name not in _non_oil() and name in set(MRW.table().dropna().country) else ""
    return f"The sample leaves out countries that live mostly from oil{more}."


def _non_oil() -> list[str]:
    t = MRW.table().dropna()
    return list(t[t.non_oil == 1].country)


# Accounting -------------------------------------------------------------------------------------------------


def sources_of_growth(countries=None, *, country=None, start=None, end=None, by=None, measure="workers", alpha=0.33, data=None) -> Contributions:
    """Where the growth of GDP comes from: more capital, more labor, and productivity.

    One country: bars for each year. Several countries: the average of the period for each country, and .plot("years") shows one country after the other.
    Productivity is what capital and labor leave over. Without years: 1990 to 2023.
    by: "decade" makes one bar for each ten years.
    measure: how labor is counted. "workers", "hours", or "hours and schooling".
    alpha: the share of capital in GDP, between 0 and 1. The other part belongs to labor.
    data: a table with the columns country, year, real_gdp and real_capital (at constant prices), and workers.

    pm.facts.sources_of_growth("Bolivia")
    pm.facts.sources_of_growth(["Bolivia", "China", "Japan"], start=2000)
    pm.facts.sources_of_growth("South Korea", start=1970, by="decade", alpha=0.4)
    """
    return Contributions("sources_of_growth", locals(), model='growth_accounting(country="Bolivia")')


def sources_of_income_gaps(countries=None, *, country=None, year=2023, measure="workers", alpha=0.33, data=None) -> Gaps:
    """Why countries produce less than the United States: less capital, less schooling, or lower productivity.

    The first graph has the terms of a few countries. .plot("shares") has the part of productivity in the gap of every country, .plot("over time") the medians of all countries since 1970,
    and .plot("measures") the same with four ways to measure. Countries with more output than the United States have no gap, so they have no shares.
    year: one year from 1970 to 2023.
    measure: "workers" counts output for each worker, and "hours" for each hour. "labor shares" takes the capital share of each country, and "without natural resources" leaves out the income from oil, gas, and mines.
    alpha: the share of capital in GDP, between 0 and 1.
    data: a table with the columns country, year, output and real_capital (at international prices), workers, and human_capital. It needs the United States.

    pm.facts.sources_of_income_gaps(["Bolivia", "Chile", "Peru"])
    pm.facts.sources_of_income_gaps(year=1990).plot("shares")
    pm.facts.sources_of_income_gaps("Latin America and Caribbean", country="Bolivia", measure="hours")
    """
    return Gaps("sources_of_income_gaps", locals(), model='development_accounting(country="Bolivia")')


# Prices of commodities --------------------------------------------------------------------------------------

JACKS = "Jacks (2019), and World Bank, commodity prices, since 2021"
WORLD = "the world market"
SIX = ("aluminum", "coal", "copper", "lead", "iron ore", "zinc")
COMMODITY_INDEX = File("ch06/fig6-5.csv", {"commodity_index": "index", **{f"{i.replace(' ', '_')}_real_1900_100": i for i in SIX}}, JACKS, kept=False, country=WORLD)
OTHERS = ("barley", "bauxite", "beef", "chromium", "cocoa", "coffee", "corn", "cotton", "cottonseed", "gold", "hides", "lamb", "manganese", "natural gas", "nickel", "palm oil", "peanuts", "petroleum", "phosphate", "platinum", "pork", "potash", "rice", "rubber", "rye", "silver", "steel", "sugar", "sulfur", "tea", "tin", "tobacco", "wheat", "wool")  # fmt: skip


def _forty(t: pd.DataFrame) -> pd.DataFrame:
    return t.assign(commodity=t.commodity.str.lower()).pivot(index="year", columns="commodity", values="real_price_1900_100").reset_index()


FORTY = File("ch06/commodity_prices.csv", {i: i for i in sorted((*SIX, *OTHERS))}, JACKS, kept=False, country=WORLD, shape=_forty)
REAL = "A real price is the price in dollars, divided by the consumer prices of the United States."
OTHER_WORDS = {"oil": "petroleum", "crude oil": "petroleum", "crude": "petroleum", "gas": "natural gas", "iron": "iron ore", "maize": "corn", "aluminium": "aluminum", "cacao": "cocoa", "sulphur": "sulfur"}
PRICES = {
    "industrial commodities": What("index", "the real price of industrial commodities", "1900 = 100", (COMMODITY_INDEX,), kind="index", note=f"This index is the geometric mean of six metals and fuels: aluminum, coal, copper, lead, iron ore, and zinc. {REAL}", label="real price of industrial commodities"),
    **{i: What(i, f"the real price of {i}", "1900 = 100", (FORTY,), kind="index", note=REAL, label=f"real price of {i}") for i in sorted((*SIX, *OTHERS))},
}


class Prices(Told):
    """The prices of several goods share one title: real prices of copper, tin, and gold."""

    @property
    def title(self) -> str:
        names = [w.name.removeprefix("the real price of ") for w in self.whats]
        if len(names) < 2:
            return super().title
        told = f"real prices of {listed(names)}"
        return (f"Growth of {told}" if self.form == "growth" else capital(told)) + f" in {WORLD}" + (" by decade" if self.by else "") + self._years_asked


def _commodity(typed: object) -> object:
    """Oil is petroleum here."""
    if isinstance(typed, (list, tuple)):
        return [_commodity(i) for i in typed]
    return OTHER_WORDS.get(" ".join(typed.lower().replace("_", " ").split()), typed) if isinstance(typed, str) else typed


def commodity_prices(measure=None, *, start=None, end=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """Real prices of commodities in the world since 1900: metals, fuels, and food.

    measure: "industrial commodities" is an index of six metals and fuels, their geometric mean. Or one of 40 commodities, such as "copper", "tin", "oil", "natural gas", or "coffee", or a list of them.
    form: "level", "growth", "log", or "index". "level" has 100 in 1900, and "index" 100 in the first year.
    by: "decade" gives one number for each ten years.
    average: average=10 shows the average of the ten years that end in each year.
    data: a table with the columns year and index. With measure="copper", the column is copper.

    pm.facts.commodity_prices("tin")
    pm.facts.commodity_prices(["copper", "natural gas"], start=1970, form="index")
    pm.facts.commodity_prices("coffee", form="growth", by="decade")
    """
    typed = locals()
    if by not in (None, "decade"):
        raise ValueError(f'by="decade" is possible here, and not by={by!r}, because these are prices of the world market.')
    made = Prices("commodity_prices", typed | {"measure": _commodity(measure)}, PRICES, [WORLD], topic="Real prices of commodities", model="romer()", shade=False, story="Did commodities become scarce and expensive, or did new ideas make them cheaper?", story_year="Are the prices higher or lower than in 1900?")
    made.typed = typed
    return made


# Institutions -----------------------------------------------------------------------------------------------

AJR_SOURCE = "Acemoglu, Johnson, and Robinson (2001)"
AJR = File("appG/ajr2001.csv", {"avexpr": "protection", "income": "income", "mortality": "mortality", "base": "base"}, AJR_SOURCE, kept=False, shape=lambda t: t.assign(income=np.exp(t.logpgp95), mortality=np.exp(t.logem4)))  # the logarithms of the paper: its table has another number for Tanzania
PROTECTION = What("protection", "the protection of property", "index from 0 to 10", (AJR,), kind="ratio", label="protection of property")
INCOME_1995 = What("income", "income per person", "US dollars, international prices", (AJR,), kind="amount", money=True)
MORTALITY = What("mortality", "the mortality of settlers", "deaths per 1000 settlers a year", (AJR,), kind="amount", label="mortality of settlers")
PROTECTED = "The protection of property is the average of 1985 to 1995: 0 means a high risk that the government takes a private firm, and 10 a low risk."
TIME = "The income is the one of 1995."
NO_CAUSE = "A line shows how two variables go together. It is no proof of a cause: a third variable, such as the diseases of a country, can be behind both."
SETTLERS = "The mortality of settlers comes from reports about soldiers, bishops, and sailors before 1900, and several numbers are borrowed from a neighbor country."


def _colonies(columns: list[str], base: bool) -> tuple[list[str], object]:
    t = AJR.table().dropna(subset=columns)
    t = t.drop_duplicates("country")
    names = list(t[t.base == 1].country) if base else list(t.country)
    return names, lambda _: (t[["country", *columns]], "")


def _level_or_log(form: object, scale: str) -> None:
    """One number for each country, so there is no growth and no change."""
    if " ".join(str(form).lower().split()) not in ("level", "levels", "log", "logs"):
        raise ValueError(f'There is no form {form!r} here, because each country has one number. Here you can choose: level, log. log is a ratio scale for {scale}.')


def institutions_and_income(countries=None, *, country=None, form="log", data=None) -> Cloud:
    """The protection of property from 1985 to 1995, and income per person in 1995, one point for each country.

    form: "log", with a ratio scale for income, or "level".
    data: a table with the columns country, protection (from 0 to 10), and income (dollars for one person), one row for each country.

    pm.facts.institutions_and_income(country="Bolivia")
    pm.facts.institutions_and_income("Sub-Saharan Africa")
    """
    typed = locals()
    _level_or_log(form, "income")
    names, cross = _colonies(["protection", "income"], False)
    return Cloud("institutions_and_income", typed, PROTECTION, INCOME_1995, usual=names, cross=cross, logs="y", model="institutions()", note=f"{PROTECTED} {TIME}" if data is None else "", story="Are countries that protect property well also rich?")


def settler_mortality_and_institutions(countries=None, *, country=None, form="log", data=None) -> Cloud:
    """The mortality of settlers in colonial times, and the protection of property from 1985 to 1995, one point for each former colony.

    form: "log", with a ratio scale for mortality, or "level".
    data: a table with the columns country, mortality (deaths per 1,000 settlers a year), and protection (from 0 to 10), one row for each country.

    pm.facts.settler_mortality_and_institutions(country="Bolivia")
    pm.facts.settler_mortality_and_institutions("Latin America and Caribbean")
    """
    typed = locals()
    _level_or_log(form, "mortality")
    names, cross = _colonies(["mortality", "protection"], True)
    return Cloud("settler_mortality_and_institutions", typed, MORTALITY, PROTECTION, usual=names, cross=cross, logs="x", model="institutions()", no_cause=NO_CAUSE, note=f"{SETTLERS} {PROTECTED}" if data is None else "", story="Where many settlers died, was property less protected around 1990?")


def settler_mortality_and_income(countries=None, *, country=None, form="log", data=None) -> Cloud:
    """The mortality of settlers in colonial times, and income per person in 1995, one point for each former colony.

    form: "log", with two ratio scales, or "level".
    data: a table with the columns country, mortality (deaths per 1,000 settlers a year), and income (dollars for one person), one row for each country.

    pm.facts.settler_mortality_and_income(country="Bolivia")
    pm.facts.settler_mortality_and_income("Sub-Saharan Africa")
    """
    typed = locals()
    _level_or_log(form, "both numbers")
    names, cross = _colonies(["mortality", "income"], True)
    return Cloud("settler_mortality_and_income", typed, MORTALITY, INCOME_1995, usual=names, cross=cross, model="institutions()", no_cause=NO_CAUSE, note=f"{SETTLERS} {TIME}" if data is None else "", story="Were former colonies where many settlers died poorer in 1995?")


# Data -------------------------------------------------------------------------------------------------------


def data_coverage(countries=None, *, start=None, end=None, variable=None, data=None) -> Coverage:
    """How many countries have numbers in each year. A graph with many countries needs data for all of them, so it helps to look here first.

    countries: a group, or a list with at least two countries.
    variable: a column of pm.data("countries"), such as "inflation", or a list of them. pm.data("variables") has all names. Without it: six columns of the Penn World Table.
    data: a table with the columns country and year, and any other columns, which are counted.

    pm.facts.data_coverage("Latin America and Caribbean")
    pm.facts.data_coverage(variable=["inflation", "debt"])
    """
    return Coverage("data_coverage", locals())


__all__ = [
    "investment_rate", "investment_and_capital", "investment_and_income", "sources_of_growth", "sources_of_income_gaps", "commodity_prices",
    "institutions_and_income", "settler_mortality_and_institutions", "settler_mortality_and_income", "data_coverage",
]  # fmt: skip
