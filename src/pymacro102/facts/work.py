"""Work and wages: jobs, unemployment, and who receives the income."""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pandas as pd

from pymacro102.facts._ask import What
from pymacro102.facts._files import File, alone_and_with, bolivia
from pymacro102.facts._forecasts import Forecasts
from pymacro102.facts._incomegroups import IncomeGroups
from pymacro102.facts._lines import Lines
from pymacro102.facts._sources import BLS, CBO, ILO, OECD, OUTLOOK, PENN, WEO, WID

US = "United States"
EUROPE = {"unrate_us": US, "unrate_europe": "Europe", "unrate_japan": "Japan"}
INE = "Instituto Nacional de Estadistica of Bolivia"

EMPLOYMENT_RATE = What("employment_rate", "the employment rate", "percent of adults", (
    File("ch07/fig7-1.csv", {"emp_pop_ratio": "employment_rate"}, BLS, country=US, note="Adults are people of 16 years and older."),
    File("ch01/employment_world.csv", {"emp_pop_ratio": "employment_rate"}, ILO, note="Adults are people of 15 years and older, and the numbers are estimates of the International Labour Organization."),
))  # fmt: skip

UNEMPLOYMENT_RATE = What("unemployment_rate", "the unemployment rate", "percent of the labor force", (
    File("ch07/fig7-2.csv", {"unemployment_rate": "unemployment_rate"}, BLS, country=US),
    File("ch07/unemployment_countries_monthly.csv", {"unemployment_rate": "unemployment_rate"}, f"{OECD}, harmonised unemployment rates, through FRED"),
    File("ch07/fig7-7.csv", {"": "unemployment_rate"}, f"{BLS}; {OECD}; European Commission, AMECO database", kept=False, wide=EUROPE, note="Europe is the euro area with its first 12 members."),
    File("imf.csv", {"unemployment": "unemployment_rate"}, WEO, library=True, note="Each country counts with its own definition, so small differences between countries mean little."),
))  # fmt: skip


def _paths(columns: dict[str, str], names: dict[str, str], what: What) -> dict[str, What]:
    """One measure for each column: what happened, and the forecasts."""
    return {names[c]: replace(what, column=columns[c], label=names[c]) for c in columns}


STIMULUS = {"unemployment_rate": "unemployment_rate", "cbo_no_stimulus": "without_the_program", "cbo_low": "with_a_small_effect", "cbo_high": "with_a_large_effect"}
UNEMPLOYMENT_FORECASTS = _paths(
    STIMULUS, {"unemployment_rate": "what happened", "cbo_no_stimulus": "forecast without the program", "cbo_low": "forecast with a small effect of the program", "cbo_high": "forecast with a large effect of the program"},
    What("", "the unemployment rate", "percent of the labor force", (File("ch11/fig11-6.csv", STIMULUS, f"{BLS}; {CBO}, letter of February 11, 2009", country=US, note="The forecasts are from February 2009, for the fourth quarter of each year. The program is the fiscal stimulus of 2009. A miss of the forecast says nothing about the effect of the program, because nobody can see the economy without it."),)),
)  # fmt: skip


def _in_millions(t: pd.DataFrame) -> pd.DataFrame:
    large = t.manufacturing_millions >= 0.05  # the file has three decimals, too few for the economies that are very small
    return t.assign(jobs=(100 * t.manufacturing_millions / t.manufacturing_share).where(large))


ILOSTAT = "International Labour Organization, ILOSTAT, modelled estimates"
BY_SECTOR = File(
    "ch07/manufacturing_countries.csv", {"jobs": "jobs", "manufacturing_millions": "manufacturing_jobs", "manufacturing_share": "manufacturing_share"}, ILOSTAT, kept=False, shape=_in_millions,
    note="The numbers count people with a job, also the self-employed, and not the jobs in the books of firms. They are estimates of the International Labour Organization.",
)  # fmt: skip
PEOPLE = "millions of people"
JOBS = {
    "all": What("jobs", "the number of jobs", "millions of jobs", (
        File("ch09/payroll_employment.csv", {"payroll_millions": "jobs"}, BLS, country=US, note="These are jobs in the books of firms and of the government, without farms."),
        File("ch09/employment_quarterly.csv", {"employment": "jobs"}, OUTLOOK, unit=PEOPLE, note="The numbers count people with a job in a survey of households, also the self-employed."),
        BY_SECTOR,
    ), "amount"),
    "manufacturing": What("manufacturing_jobs", "the number of jobs in manufacturing", "millions of jobs", (File("ch07/fig7-10.csv", {"manufacturing_emp_millions": "manufacturing_jobs"}, BLS, country=US, note="These are jobs in the books of firms."), BY_SECTOR), "amount"),
    "manufacturing share": What("manufacturing_share", "the share of manufacturing in all jobs", "percent", (BY_SECTOR,)),
    "monthly change": What("monthly_change", "the monthly change in the number of jobs", "percent", (File("ch09/fig9-4.csv", {"emp_change_pct": "monthly_change"}, BLS, country=US, note="These are jobs in the books of firms and of the government, without farms."),)),
}  # fmt: skip

MADE = ("2007q4", "2008q1", "2008q2", "2008q3", "2008q4", "2009q1", "2009q2", "2009q3", "2009q4")
SURVEY = {"employment_actual": "jobs"} | {f"spf_{i}": f"forecast_{i}" for i in MADE}
JOB_FORECASTS = _paths(
    SURVEY, {"employment_actual": "what happened"} | {f"spf_{i}": f"forecast of {i[:4]} Q{i[-1]}" for i in MADE},
    What("", "the number of jobs", "millions of jobs", (File("ch13/fig13-18.csv", SURVEY, f"Federal Reserve Bank of Philadelphia, Survey of Professional Forecasters; {BLS}", kept=False, country=US, note="Each forecast is the median of the survey, for its own quarter and the next four."),), "amount"),
)  # fmt: skip


def _percent(t: pd.DataFrame) -> pd.DataFrame:
    if "country" in t:
        t = t[~((t.country == "Venezuela") & (t.year > 2018))]  # one number, repeated for five years
    return t.assign(labor_share=100 * t.labor_share)


LABOR_SHARE = What("labor_share", "the labor share", "percent of GDP", (
    File("ch02/fig2-3.csv", {"labor_share": "labor_share"}, "U.S. Bureau of Economic Analysis, through FRED", country=US, shape=_percent, unit="percent of GDP without taxes on production",
         note="The income of the self-employed is split like the income of the other firms."),
    File("ch02/labor_share_world.csv", {"labor_share": "labor_share"}, PENN, shape=_percent, note="Where a country has no number for a year, the table fills it in. It counts the self-employed in another way than the usual graph of the United States, so its numbers for them are a few points lower."),
))  # fmt: skip


def _premium(t: pd.DataFrame) -> pd.DataFrame:
    return t.assign(premium=t.relative_earnings - 100)


def _of_logs(t: pd.DataFrame) -> pd.DataFrame:
    t = t[t.series.isin(["college_premium", "bachelor_share"])].pivot(index="date", columns="series", values="value").reset_index()
    return t.assign(year=t.date.astype(int), premium=100 * (np.exp(t.college_premium / 100) - 1)).drop(columns="date")


OF_ADULTS = "People with a college degree are here a share of all adults from 25 to 64 years, and not of the people with a job."
EDUCATION_US = File("ch07/fig7-8.csv", {"college_premium_pct": "wage_premium", "college_share_employment_pct": "college_share"}, "Economic Policy Institute, State of Working America Data Library", kept=False, country=US,
                    note="The wage premium compares people of similar age, gender, race, and region. The share counts people with a job.")  # fmt: skip
EDUCATION = File("ch07/college_premium_countries.csv", {"premium": "wage_premium", "bachelor_share": "college_share"}, "OECD, Education at a Glance", shape=_premium,
                 note=f"The wage premium compares the yearly earnings of all full-time workers from 25 to 64 years, also when they differ in age or in other ways. {OF_ADULTS}")  # fmt: skip
EDUCATION_BOLIVIA = File("ch07/bolivia.csv", {"premium": "wage_premium", "bachelor_share": "college_share"}, f"{INE}, through ILOSTAT", kept=False, country="Bolivia", shape=_of_logs,
                         note=f"For Bolivia, the wage premium compares the hourly earnings of all employees. {OF_ADULTS}")  # fmt: skip
SCHOOLS = (EDUCATION_US, EDUCATION, *alone_and_with(EDUCATION_BOLIVIA, EDUCATION))
WAGES = {
    "wage premium": What("wage_premium", "the wage premium of a college degree", "percent", SCHOOLS, label="wage premium of a college degree"),
    "college share": What("college_share", "the share of people with a college degree", "percent", SCHOOLS, label="share of people with a college degree"),
}

TOP = File("ch07/top01_share_countries.csv", {"top01_share": "top_income_share"}, WID, kept=False)
TOP_INCOME_SHARE = What("top_income_share", "the income share of the richest 0.1 percent", "percent of national income", (
    File("ch07/fig7-11.csv", {"": "top_income_share"}, WID, kept=False, wide={"top01_share_us": US, "top01_share_france": "France"}),
    TOP,
    *alone_and_with(bolivia("ch07", {"top01_share": "top_income_share"}, WID), TOP),
), note="Income is counted before taxes and benefits. The database repeats its last estimate in some of the newest years.")  # fmt: skip


def _psz(t: pd.DataFrame) -> pd.DataFrame:
    t = t[t.series.str.startswith("g-percentile")]
    t = t[(t.year > 1980) | (t.percentile <= 99)]  # above it, the numbers of the first period jump up and down
    return t.assign(time=t.percentile.astype(float), period=list(zip(t.start_year.astype(int), t.year.astype(int), strict=True)))


def _windows(period: pd.Series) -> list[tuple[int, int]]:
    ends = period.str.extract(r"(\d{4})\D(\d{4})").astype(int)
    return list(zip(ends[0], ends[1], strict=True))


def _wid(t: pd.DataFrame) -> pd.DataFrame:
    return t.assign(time=t.percentile.astype(float), period=_windows(t.period))


def _wid_bolivia(t: pd.DataFrame) -> pd.DataFrame:
    t = t[t.series.str.startswith("growth_")]
    return t.assign(time=t.date.astype(float), growth_pct=t.value, period=_windows(t.series))


GROWTH = {"growth_pct": "growth", "period": "period"}
BEFORE = "Income is counted before taxes and benefits. In many countries, the database gives all poorer people one common growth rate."
GROUPS_WORLD = File("ch07/percentile_growth_countries.csv", GROWTH, WID, kept=False, shape=_wid, note=BEFORE)
GROWTH_BY_GROUP = What("growth", "the growth of income", "percent a year", (
    File("ch07/fig7-12.csv", GROWTH, "Piketty, Saez, and Zucman (2018), Distributional National Accounts", kept=False, country=US, shape=_psz,
         note="Income is counted after taxes and benefits. The line of 1946 to 1980 stops at percentile 99, because the numbers above it jump up and down."),
    GROUPS_WORLD,
    *alone_and_with(File("ch07/bolivia.csv", GROWTH, WID, kept=False, country="Bolivia", shape=_wid_bolivia, note=BEFORE), GROUPS_WORLD),
))  # fmt: skip

UNIT_LABOR_COSTS = What("unit_labor_costs", "unit labor costs", "2020 = 100", (File("ch20/ulc_oecd.csv", {"ulc": "unit_labor_costs"}, "OECD, Productivity Database"),), "index", note="Unit labor costs are the labor costs for one unit of output, in the currency of each country.")


def employment_rate(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, data=None) -> Lines:
    """How many adults have a job, in percent of all adults.

    For the United States alone, the numbers are monthly. Other countries have one number a year since 1991.

    pm.facts.employment_rate(["Bolivia", "Japan", "South Africa"])
    pm.facts.employment_rate("OECD", country="Japan", year=2019)
    pm.facts.employment_rate("all", by="income")
    """
    return Lines("employment_rate", locals(), EMPLOYMENT_RATE, [US], 1960, model='labor_market(country="Bolivia")', story="How far does the employment rate fall in a recession, and how long does it need to come back?")


def unemployment_rate(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, data=None) -> Lines:
    """How many people look for a job and have none, in percent of the labor force.

    For the United States and most members of the OECD, the numbers are monthly. Other countries have one number a year since 1980.

    pm.facts.unemployment_rate(["Bolivia", "Peru", "Chile"], start=1990)
    pm.facts.unemployment_rate(["United States", "Europe", "Japan"])
    pm.facts.unemployment_rate("OECD", country="Spain", start=2000)
    """
    return Lines("unemployment_rate", locals(), UNEMPLOYMENT_RATE, [US], 1950, model='bathtub(country="Bolivia")', story="Does unemployment rise as slowly as it falls?")


def unemployment_forecasts(countries=None, *, country=None, start=None, end=None, form="level", measure=None, data=None) -> Forecasts:
    """What the Congressional Budget Office expected for unemployment in 2009, and what happened.

    measure: one line or a list of lines, such as ["what happened", "forecast without the program"]. Without it, the graph has all four.
    There are such forecasts only for the United States.

    pm.facts.unemployment_forecasts(end=2014)
    pm.facts.unemployment_forecasts(measure=["what happened", "forecast without the program"])
    """
    return Forecasts("unemployment_forecasts", locals(), UNEMPLOYMENT_FORECASTS, [US], topic="Unemployment and its forecasts of 2009", model='is_curve(country="United States")', story="When did the forecasts expect the highest unemployment, and when did it come?")


def number_of_jobs(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, data=None) -> Lines:
    """How many jobs an economy has.

    measure: "all" is the usual one. "manufacturing" has the jobs in manufacturing, and "manufacturing share" has their share of all people with a job.
    "monthly change" is the change from one month to the next, in percent, only for the United States.

    pm.facts.number_of_jobs(["Bolivia", "Peru"], form="index")
    pm.facts.number_of_jobs(measure="manufacturing")
    pm.facts.number_of_jobs("all", measure="manufacturing share", by="income")
    """
    typed = locals()
    begin = 2000 if measure in (None, "all") else None
    return Lines("number_of_jobs", typed, JOBS, [US], begin, model='labor_market(country="Bolivia")', story="In which countries does the share fall, and since when?" if measure == "manufacturing share" else "How many jobs were lost in each recession, and when did they come back?")


def job_forecasts(countries=None, *, country=None, start=None, end=None, form="level", measure=None, data=None) -> Forecasts:
    """What professional forecasters expected for the number of jobs in the Great Recession, and what happened.

    measure: one line or a list of lines, such as ["what happened", "forecast of 2008 Q3"]. Without it, the graph has all of them.
    There are such forecasts only for the United States.

    pm.facts.job_forecasts(measure=["what happened", "forecast of 2008 Q3"])
    pm.facts.job_forecasts().table("misses")
    """
    return Forecasts("job_forecasts", locals(), JOB_FORECASTS, [US], topic="The number of jobs and its forecasts", model='as_ad(country="United States")', story="In which direction do the forecasts miss, quarter after quarter?")


def labor_share(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, data=None) -> Lines:
    """The part of GDP that goes to workers.

    pm.facts.labor_share(["Bolivia", "Japan", "Mexico"])
    pm.facts.labor_share("all", year=2019, country="Bolivia")
    pm.facts.labor_share("all", start=1990, by="income")
    """
    return Lines("labor_share", locals(), LABOR_SHARE, [US], 1950, model='production(country="Bolivia")', story="Is the labor share close to two thirds, and does it stay there?")


def wages_and_education(countries=None, *, country=None, start=None, end=None, year=None, form="level", measure=None, data=None) -> Lines:
    """How much more people with a college degree earn, and how many people have one.

    measure: "wage premium" or "college share". Without it, the graph of one country has both.
    The wage premium says how much more they earn than people who finished high school, in percent.

    pm.facts.wages_and_education("Bolivia")
    pm.facts.wages_and_education(["Bolivia", "Chile", "Japan"], measure="wage premium")
    pm.facts.wages_and_education("OECD", measure="wage premium", year=2022)
    """
    return Lines("wages_and_education", locals(), WAGES, [US], None, several=list(WAGES), topic="Wages and education", model='labor_market(country="United States")', story="More people have a degree. Did their wage premium fall?")


def top_income_share(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, data=None) -> Lines:
    """The part of all income that goes to the richest 0.1 percent of the people.

    pm.facts.top_income_share(["Bolivia", "Chile", "Japan"], start=1980)
    pm.facts.top_income_share("OECD", country="Japan", year=2019)
    """
    return Lines("top_income_share", locals(), TOP_INCOME_SHARE, [US, "France"], None, story="When did the share of the richest people fall, and in which countries did it rise again?")


def growth_by_income_group(countries=None, *, country=None, start=None, end=None, year=None, by=None, data=None) -> IncomeGroups:
    """How fast incomes grew, from the poorest to the richest people.

    year: a period in round brackets. The United States have (1946, 1980), (1980, 2014), and (1990, 2024), and the other countries have the last two.
    data: a table with the columns percentile and growth.

    pm.facts.growth_by_income_group("Bolivia")
    pm.facts.growth_by_income_group(["United States", "France", "Japan"], year=(1980, 2014))
    pm.facts.growth_by_income_group("OECD", country="France", year=(1990, 2024))
    """
    return IncomeGroups("growth_by_income_group", locals(), GROWTH_BY_GROUP, story="A line that falls says that poorer people had faster growth. What does a line that rises say?")


def unit_labor_costs(countries=None, *, country=None, start=None, end=None, year=None, form="index", by=None, data=None) -> Lines:
    """The labor costs for one unit of output: wages compared with productivity.

    The numbers are an index. form="index" is the usual form, and its first year is 100.

    pm.facts.unit_labor_costs(["Germany", "Spain"], start=2008)
    pm.facts.unit_labor_costs("euro area", country="Germany", start=2000)
    pm.facts.unit_labor_costs(["Greece", "Germany"], form="growth", by="decade")
    """
    return Lines("unit_labor_costs", locals(), UNIT_LABOR_COSTS, ["Greece", "Italy", "Spain", "France", "Germany"], 1995, story="In which countries did wages rise faster than productivity?")


__all__ = ["employment_rate", "unemployment_rate", "unemployment_forecasts", "number_of_jobs", "job_forecasts", "labor_share", "wages_and_education", "top_income_share", "growth_by_income_group", "unit_labor_costs"]
