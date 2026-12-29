"""Households and firms: income, saving, debt, wealth, and investment."""

from __future__ import annotations

from dataclasses import replace

import pandas as pd

from pymacro102.facts._ask import What
from pymacro102.facts._files import File, bolivia
from pymacro102.facts._lines import Lines
from pymacro102.facts._sources import BEA, BIS, FED, OECD, WDI
from pymacro102.facts._told import IRELAND, Told, one_name, two_years

US = "United States"
CHARITIES = "The numbers of the United States also count nonprofit organizations, such as churches and private universities."
MONTHLY = File("ch12/fig12-17.csv", {"real_disp_income": "income", "real_consumption": "consumption"}, BEA, country=US)
DASHBOARD = File("ch12/household_quarterly.csv", {"income_pc": "income", "consumption_pc": "consumption"}, f"{OECD}, household dashboard", note="These are indexes for one person, so compare their changes and not their levels.")
IN_DOLLARS = {
    "income": What("income", "real income of households", "trillions of US dollars of 2017, at a yearly rate", (MONTHLY,), kind="amount", money=True, label="income after taxes and transfers"),
    "consumption": What("consumption", "real consumption of households", "trillions of US dollars of 2017, at a yearly rate", (MONTHLY,), kind="amount", money=True, label="consumption"),
}
IN_INDEXES = {
    "income": What("income", "real income of households per person", "first quarter of 2007 = 100", (DASHBOARD,), kind="index", label="income after taxes and transfers"),
    "consumption": What("consumption", "real consumption of households per person", "first quarter of 2007 = 100", (DASHBOARD,), kind="index", label="consumption"),
}


def household_income_and_consumption(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines:
    """Real income after taxes, and real consumption of households, month by month.

    The United States has monthly numbers in dollars. The other countries have quarterly indexes for one person, with 100 in the first quarter of 2007, so compare two years, and not the numbers of one year.
    form: "level", "growth", "log", or "index". "index" gives 100 to the first date.
    by: "decade" shows one number for each ten years. With one measure and many countries, "region" and "income" show the median country of each group.
    measure: "income" or "consumption". For several countries, choose one of them.
    average: average=5 with form="growth" gives growth over the last five years, as a rate for one year.
    data: a table with the columns country, year, income, and consumption, both in one unit, such as trillions of dollars.

    pm.facts.household_income_and_consumption("Germany", form="index")
    pm.facts.household_income_and_consumption(["Chile", "Germany", "United States"], measure="consumption", form="index", start=2019)
    pm.facts.household_income_and_consumption(form="growth", start=2019)
    """
    typed = locals()
    only = [i for i in ([countries] if isinstance(countries, str) else list(countries) if isinstance(countries, (list, tuple)) else []) + [country] if i is not None]
    whats = IN_DOLLARS if data is not None or all(str(i).lower() in ("united states", "usa", "us", "united states of america") for i in only) else IN_INDEXES
    if whats is IN_INDEXES:
        two_years(typed, "the first quarter of 2007", many=not (one_name(countries) and country is None or countries is None), first=2007)
    return Told("household_income_and_consumption", typed, whats, [US], several=["income", "consumption"], topic="Real income and consumption of households", model='consumption(country="United States")', story="When income jumps for a few months, does consumption jump too?", story_year="Did consumption grow as much as income?")


SAVING = What("saving_rate", "the household saving rate", "percent of income after taxes", (
    File("ch16/fig16-4.csv", {"saving_rate": "saving_rate"}, BEA, country=US),
    File("ch16/saving_rates.csv", {"saving_rate": "saving_rate"}, f"{OECD}, national accounts", note="This is net saving, after the wear of the homes and machines of households."),
    replace(bolivia("ch16", {"gross_national_saving": "saving_rate"}, WDI, kept=True), name="national saving", unit="percent of national income", note="Bolivia has no numbers for households alone. This is the saving of the whole country, with firms and the government, in percent of national income."),
), label="household saving rate")  # fmt: skip


def household_saving_rate(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """The part of their income that households save, in percent.

    form: "level" or "change". "change" is in percentage points over one year.
    by: "region" and "income" show the median country of each group of countries, and "decade" the average of each ten years.
    average: average=5 shows the average of the five years that end at each point.
    data: a table with the columns country, year, and saving_rate, in percent of income after taxes.

    pm.facts.household_saving_rate(["Japan", "Germany", "Chile"])
    pm.facts.household_saving_rate("OECD", country="United States", start=2000)
    pm.facts.household_saving_rate("OECD", year=2020)
    """
    return Told("household_saving_rate", locals(), SAVING, [US], model='consumption(country="United States")', story="When do households save more, in good years or in uncertain ones?", story_year="In which countries do households save much, and in which ones do they spend more than their income?")


DEBT = What("debt", "household debt", "percent of GDP", (
    File("ch16/fig16-3.csv", {"debt_gdp_pct": "debt"}, f"{FED}, and U.S. Bureau of Economic Analysis", country=US, note=CHARITIES),
    File("ch16/household_debt.csv", {"debt_gdp": "debt"}, f"{BIS}, total credit statistics"),
    replace(bolivia("ch16", {"private_credit_gdp": "debt"}, WDI, kept=True), name="credit of households and firms", note="Bolivia has no numbers for households alone. This is the credit of households and firms together."),
), about={"Ireland": IRELAND})  # fmt: skip


def household_debt(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """The debt of households in percent of GDP.

    form: "level" or "change". "change" is in percentage points over one year.
    by: "region" and "income" show the median country of each group of countries, and "decade" the average of each ten years.
    average: average=5 shows the average of the five years that end at each point.
    data: a table with the columns country, year, and debt, in percent of GDP.

    pm.facts.household_debt(["Australia", "Spain", "South Korea"], start=1995)
    pm.facts.household_debt("all", year=2024, country="Switzerland")
    pm.facts.household_debt(form="change")
    """
    return Told("household_debt", locals(), DEBT, [US], model='consumption(country="United States")', story="When did households borrow more, and what happened after the peak?", story_year="In which countries do households owe more than half of a year of GDP?")


WEALTH = What("wealth", "household wealth", "years of income after taxes", (
    File("ch16/fig16-5.csv", {"networth_dpi_ratio": "wealth"}, FED, country=US, note=CHARITIES),
    File("ch16/household_wealth.csv", {"net_worth_ratio": "wealth"}, f"{OECD}, national accounts", note="Here wealth is homes, land, and financial wealth, minus debt."),
), kind="ratio")  # fmt: skip


def household_wealth(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """The wealth of households, compared with their income: 6 means as much as the income of six years.

    form: "level", "change", "log", or "index". "change" is the difference to the year before, in years of income.
    by: "region" and "income" show the median country of each group of countries, and "decade" the average of each ten years.
    average: average=5 shows the average of the five years that end at each point.
    data: a table with the columns country, year, and wealth, in years of income.

    pm.facts.household_wealth(["Japan", "Germany", "United States"])
    pm.facts.household_wealth("OECD", year=2020)
    pm.facts.household_wealth(form="index", start=1990)
    """
    return Told("household_wealth", locals(), WEALTH, [US], model='consumption(country="United States")', story="When did wealth grow faster than income, and when did it fall?", story_year="In which countries do households own much, compared with their income?")


US_PARTS = File("ch17/fig17-4.csv", {"total": "total", "nonres_fixed": "nonres_fixed", "residential": "residential", "inventories": "inventories"}, BEA, country=US)
OECD_PARTS = File("ch17/investment_components.csv", {"total": "total", "nonres_fixed": "nonres_fixed", "residential": "residential", "inventories": "inventories"}, f"{OECD}, national accounts", shape=lambda t: t[t.iso3 != "BOL"])


def _bolivia(t: pd.DataFrame) -> pd.DataFrame:
    return t[t.iso3 == "BOL"]


BOLIVIA_PARTS = File("ch17/investment_components.csv", {"total": "total", "nonres_fixed": "nonres_fixed", "inventories": "inventories"}, WDI, shape=_bolivia, note="Bolivia does not publish houses or private investment alone, so buildings and machines hold houses and public investment too.")
PROFITS = {"Ireland": IRELAND}
KINDS = {
    "total": What("total", "total private investment", "percent of GDP", (US_PARTS, OECD_PARTS, BOLIVIA_PARTS), label="all parts together", about=PROFITS),
    "buildings and machines": What("nonres_fixed", "private investment in buildings and machines", "percent of GDP", (US_PARTS, OECD_PARTS, BOLIVIA_PARTS), label="buildings and machines", about=PROFITS),
    "houses": What("residential", "investment in houses", "percent of GDP", (US_PARTS, OECD_PARTS), label="houses", about=PROFITS),
    "stocks": What("inventories", "changes of stocks of goods", "percent of GDP", (US_PARTS, OECD_PARTS, BOLIVIA_PARTS), label="changes of stocks", about=PROFITS),
}  # fmt: skip


def investment_by_type(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines:
    """Private investment in percent of GDP: buildings and machines, houses, and changes of stocks of goods.

    form: "level" or "change". "change" is in percentage points over one year.
    by: "decade" shows the average of each ten years. With one measure and many countries, "region" and "income" show the median country of each group.
    measure: "total", "buildings and machines", "houses", or "stocks". "stocks" are goods that firms made and did not sell yet, and not shares of firms. For several countries, choose one measure.
    average: average=5 shows the average of the five years that end in each year.
    data: a table with the columns country, year, total, nonres_fixed (buildings and machines), residential (houses), and inventories (changes of stocks), in percent of GDP.

    pm.facts.investment_by_type("Germany")
    pm.facts.investment_by_type(["Australia", "Ireland", "United States"], measure="houses", start=1990)
    pm.facts.investment_by_type("Bolivia")
    """
    typed = locals()
    story = "Which kind of investment falls most in a recession?" if not isinstance(measure, str) else "In which years did it fall, and how fast did it come back?"
    return Told("investment_by_type", typed, KINDS, [US], several=["total", "buildings and machines", "houses", "stocks"], topic="Private investment by type", model='investment(country="United States")', story=story, story_year="Which countries invest much, and in what?")


__all__ = ["household_income_and_consumption", "household_saving_rate", "household_debt", "household_wealth", "investment_by_type"]
