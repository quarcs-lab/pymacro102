"""Work and wages: jobs, unemployment, and who receives the income."""

from __future__ import annotations

import re
from dataclasses import replace

import numpy as np
import pandas as pd

from pymacro102._words import capital, the
from pymacro102.facts._ask import What, by_of
from pymacro102.facts._core import digits
from pymacro102.facts._files import File, alone_and_with, bolivia
from pymacro102.facts._forecasts import Forecasts
from pymacro102.facts._incomegroups import IncomeGroups
from pymacro102.facts._lines import Lines
from pymacro102.facts._sources import BLS, CBO, ILO, OECD, OUTLOOK, PENN, WEO, WID
from pymacro102.facts._told import IRELAND, Sparse, Told, cut_repeats, one_name, two_years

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
    What("", "the unemployment rate", "percent of the labor force", (File("ch11/fig11-6.csv", STIMULUS, f"{BLS}; {CBO}, letter of February 11, 2009", country=US, note="The forecasts are from February 2009, for the fourth quarter of each year. The program is the fiscal stimulus of 2009. Each one is compared with the average of October to December. A miss of the forecast says nothing about the effect of the program, because nobody can see the economy without it."),)),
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
SURVEYS = File("ch09/employment_quarterly.csv", {"employment": "jobs"}, OUTLOOK, unit=PEOPLE, note="The numbers count people with a job in a survey of households, also the self-employed.")
JOBS = {
    "all": What("jobs", "the number of jobs", "millions of jobs", (
        File("ch09/payroll_employment.csv", {"payroll_millions": "jobs"}, BLS, country=US, note="These are jobs in the books of firms and of the government, without farms."),
        SURVEYS,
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
    What("", "the number of jobs", "millions of jobs", (File("ch13/fig13-18.csv", SURVEY, f"Federal Reserve Bank of Philadelphia, Survey of Professional Forecasters; {BLS}", kept=False, country=US, note="Each forecast is the median of the survey, for its own quarter and the next four. Each line begins one quarter earlier, with the last number that the forecasters knew: the forecast of 2008 Q3 begins in 2008 Q2. What happened has the numbers of today, after later revisions, so a part of each miss is a revision and no error of the forecast."),), "amount"),
)  # fmt: skip


def _percent(t: pd.DataFrame) -> pd.DataFrame:
    return t.assign(labor_share=100 * t.labor_share)


def _measured(t: pd.DataFrame) -> pd.DataFrame:
    """The table repeats one number before the first estimate of a country and after its last one."""
    return _percent(cut_repeats(t, "labor_share"))


LABOR_SHARE = What("labor_share", "the labor share", "percent of GDP", (
    File("ch02/fig2-3.csv", {"labor_share": "labor_share"}, "U.S. Bureau of Economic Analysis, through FRED", country=US, shape=_percent, unit="percent of GDP without taxes on production",
         note="The income of the self-employed is split like the income of the other firms."),
    File("ch02/labor_share_world.csv", {"labor_share": "labor_share"}, PENN, shape=_measured, note="The table repeats one number for the years before the first estimate of a country and after its last one, and the library leaves these years out. Between two estimates, the table fills in the years. It counts the self-employed in another way than the usual graph of the United States, so its numbers for them are a few points lower."),
), about={"Ireland": IRELAND})  # fmt: skip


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

YEARLY = 1980  # the first year with a number for each year
REPEATS = "In many countries, the database repeats one number for all years before the first estimate and after the last one, and the library leaves these years out."


def _estimates(t: pd.DataFrame) -> pd.DataFrame:
    alone = "country" not in t
    return cut_repeats(t.assign(country="Bolivia") if alone else t, "top01_share", YEARLY)


TOP = File("ch07/top01_share_countries.csv", {"top01_share": "top_income_share"}, WID, kept=False, shape=_estimates, note=REPEATS)
TOP_BOLIVIA = bolivia("ch07", {"top01_share": "top_income_share"}, WID, note=REPEATS)
TOP_BOLIVIA = replace(TOP_BOLIVIA, shape=lambda t, first=TOP_BOLIVIA.shape: _estimates(first(t)))
TOP_INCOME_SHARE = What("top_income_share", "the income share of the richest 0.1 percent", "percent of national income", (
    File("ch07/fig7-11.csv", {"": "top_income_share"}, WID, kept=False, wide={"top01_share_us": US, "top01_share_france": "France"}, note="For the United States, the database repeats the estimate of 2022 in 2023 and 2024."),
    TOP,
    *alone_and_with(TOP_BOLIVIA, TOP),
), note="Income is counted before taxes and benefits.")  # fmt: skip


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

FIRST_FOR_MANY, LAST_FOR_MANY = 1995, 2019  # earlier and later, many countries have no estimate of their labor share
LARGEST = 2000  # million jobs: no country has so many
OF_ANOTHER_KIND = {"United States": 1997, "Canada": 1996, "Iceland": 1994}  # until this year, the source has these countries on another base: the costs would fall by a third or more in the next year


def _one_base(t: pd.DataFrame) -> pd.DataFrame:
    return t[t.country.map(OF_ANOTHER_KIND).fillna(0) < t.year]


UNIT_LABOR_COSTS = What("unit_labor_costs", "unit labor costs", "2020 = 100", (File("ch20/ulc_oecd.csv", {"ulc": "unit_labor_costs"}, "OECD, Productivity Database", shape=_one_base),), "index", note="Unit labor costs are the labor costs for one unit of output, in the currency of each country.", about={"Ireland": IRELAND})


class QuarterForecasts(Forecasts):
    """The forecasts are for the fourth quarter of a year, and what happened has months. So a forecast is compared with the average of October to December."""

    @property
    def misses(self) -> pd.DataFrame:
        rows, self._when = {}, {}
        real = self.path[capital(self.whats[0].short)]
        for i in self.path.columns[1:]:
            for k, v in self.path[i].dropna().items():
                months = real.reindex(pd.date_range(k, periods=3, freq="MS")).dropna()
                if len(months) < 3:
                    continue
                gap = v - months.mean()
                if i not in rows or abs(gap) > abs(rows[i]["difference"]):
                    rows[i] = {"for": f"{k.year} Q{k.quarter}", "forecast": digits(v), "what happened": digits(months.mean()), "difference": digits(gap)}
                    self._when[i] = rows[i]["for"]
        return pd.DataFrame(rows).T.astype({"forecast": float, "what happened": float, "difference": float}) if rows else pd.DataFrame(columns=["for", "forecast", "what happened", "difference"])

    def _hover(self, name: str) -> str:
        text = super()._hover(name)
        return text if name == capital(self.whats[0].short) else text.replace("%{x|%B %Y}", "%{x|%Y} Q4")


class Education(Told):
    """Both measures have notes of their own, and only the ones of this graph belong into the text."""

    def _said(self) -> str:
        text = super()._said()
        if self.own:
            return text
        here = {w.short for w in self.whats if self.lines_of != "variables" or capital(w.short) in self.path}
        gone = [w.short for w in self.whats if w.short not in here]
        words = {WAGES["wage premium"].short: r"(The|For Bolivia, the) wage premium compares[^.]*\. ?", WAGES["college share"].short: r"(The share counts people with a job|People with a college degree are here a share[^.]*)\. ?"}
        for name, sentence in words.items():
            if name not in here:
                text = re.sub(sentence, "", text)
        return " ".join([text.strip(), *(f"The data have no {i} for {the(self.people.names[0])}." for i in gone)])


def _source_of_jobs(f: Lines) -> str:
    """Another first year can bring another source, and with it another way to count."""
    if f.file is not SURVEYS or f.lines_country != US:
        return ""
    return "For the years before 2000, the source is another one than for the usual graph: that one counts jobs in the books of firms." if f.typed.get("start") is not None else ""


def _single_years(f: Lines) -> str:
    some = not f.years and f.by != "decade" and any(len(k) < Sparse.SHORT for i in f.path for k in f._pieces(f.path[i]))
    return "Points without a line are single years." if some else ""


def employment_rate(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """How many adults have a job, in percent of all adults.

    For the United States alone, the numbers are monthly. Other countries have one number a year since 1991.
    form: "level" or "change". "change" is in percentage points.
    by: "region" and "income" show the median country of each group of countries, and "decade" the average of each ten years.
    average: average=5 shows the average of the five years that end at each point.
    data: a table with the columns country, year, and employment_rate, in percent of adults.

    pm.facts.employment_rate(["Bolivia", "Japan", "South Africa"])
    pm.facts.employment_rate("OECD", country="Japan", year=2019)
    pm.facts.employment_rate("all", by="income")
    """
    return Told("employment_rate", locals(), EMPLOYMENT_RATE, [US], 1960, model='labor_market(country="Bolivia")', story="How far does the employment rate fall in a recession, and how long does it need to come back?", story_year="In which countries do many adults have no job? Not all of them look for one.")


def unemployment_rate(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """How many people look for a job and have none, in percent of the labor force.

    For the United States and most members of the OECD, the numbers are monthly. Other countries have one number a year since 1980.
    form: "level" or "change". "change" is in percentage points.
    by: "region" and "income" show the median country of each group of countries, and "decade" the average of each ten years.
    average: average=5 shows the average of the five years that end at each point.
    data: a table with the columns country, year, and unemployment_rate, in percent of the labor force.

    pm.facts.unemployment_rate(["Bolivia", "Peru", "Chile"], start=1990)
    pm.facts.unemployment_rate(["United States", "Europe", "Japan"])
    pm.facts.unemployment_rate("OECD", country="Spain", start=2000)
    """
    return Told("unemployment_rate", locals(), UNEMPLOYMENT_RATE, [US], 1950, model='bathtub(country="Bolivia")', story="Does unemployment rise as slowly as it falls?", story_year="Where is unemployment high, and is it high every year?")


def unemployment_forecasts(countries=None, *, country=None, start=None, end=None, form="level", measure=None, data=None) -> Forecasts:
    """What the Congressional Budget Office expected for unemployment in 2009, and what happened.

    The office works for the parliament of the United States, and there are such forecasts only for this country. They are for the fourth quarter of each year, and the last one is for 2019. With end=2014, the graph shows the years of the recession and hides the peak of 2020.
    form: "level" or "change". "change" is in percentage points over one year.
    measure: one line or a list of lines: "what happened", "forecast without the program", "forecast with a small effect of the program", and "forecast with a large effect of the program". The program is the fiscal stimulus of 2009. Without measure=, the graph has all four.
    data: a table with the columns country, year, unemployment_rate, without_the_program, with_a_small_effect, and with_a_large_effect, in percent of the labor force.

    pm.facts.unemployment_forecasts(end=2014)
    pm.facts.unemployment_forecasts(measure=["what happened", "forecast without the program"])
    pm.facts.unemployment_forecasts().table("misses")
    """
    return QuarterForecasts("unemployment_forecasts", locals(), UNEMPLOYMENT_FORECASTS, [US], topic="Unemployment and its forecasts of 2009", model='is_curve(country="United States")', story="When did the forecasts expect the highest unemployment, and when did it come?")


def number_of_jobs(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines:
    """How many jobs an economy has.

    For the United States since 2000, the numbers count jobs in the books of firms. For other countries and earlier years, they count people with a job.
    form: "level", "growth", "log", "index", or "relative". For "manufacturing share", it is "level" or "change", and for "monthly change" only "level".
    by: "region" and "income" show the median country of each group of countries, and "decade" one number for each ten years.
    measure: "all" is the usual one. "manufacturing" has the jobs in manufacturing, and "manufacturing share" has their share of all people with a job. "monthly change" is the change from one month to the next, in percent, only for the United States.
    average: average=5 with form="growth" gives growth over the last five years, as a rate for one year.
    data: a table with the columns country, year, and jobs, in millions: write 5.2, and not 5200000.

    pm.facts.number_of_jobs(["Bolivia", "Peru"], form="index")
    pm.facts.number_of_jobs(measure="manufacturing")
    pm.facts.number_of_jobs("all", measure="manufacturing share", by="income")
    """
    typed = locals()
    word = "all" if measure is None else " ".join(str(measure).lower().replace("_", " ").split())
    if word == "monthly change" and " ".join(str(form).lower().split()) in ("change", "changes"):
        raise ValueError('The numbers are changes already, from one month to the next, and the change of a change is hard to read. Write form="level", or measure="all" with form="growth" for the growth over one year.')
    made = Told("number_of_jobs", typed, JOBS, [US], 2000 if word == "all" else None, model='labor_market(country="Bolivia")', extra=_source_of_jobs, story_year="Where is this number large? A large country has many jobs." if word != "manufacturing share" else "In which countries do many people work in manufacturing?", story="In which countries does the share fall, and since when?" if word == "manufacturing share" else "How many jobs were lost in each recession, and when did they come back?")
    if made.own and word in ("all", "manufacturing") and float(made.levels.max().max()) > LARGEST:
        made.text += " Check the unit: the library counts in millions, so 5.2 million jobs are 5.2, and not 5200000."
    return made


def job_forecasts(countries=None, *, country=None, start=None, end=None, form="level", measure=None, data=None) -> Forecasts:
    """What professional forecasters expected for the number of jobs in the Great Recession, and what happened.

    There are such forecasts only for the United States.
    form: "level", "growth", or "log". "growth" compares each quarter with the one of the year before.
    measure: one line or a list of lines: "what happened", and one forecast for each quarter from "forecast of 2007 Q4" to "forecast of 2009 Q4". Without measure=, the graph has all of them.
    data: a table with the columns country, year, jobs, and forecast_2007q4 to forecast_2009q4, in millions.

    pm.facts.job_forecasts(measure=["what happened", "forecast of 2008 Q3"])
    pm.facts.job_forecasts().table("misses")
    """
    return Forecasts("job_forecasts", locals(), JOB_FORECASTS, [US], topic="The number of jobs and its forecasts", model='as_ad(country="United States")', story="In which direction do the forecasts miss, quarter after quarter?")


def labor_share(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """The part of GDP that goes to workers.

    form: "level" or "change". "change" is in percentage points.
    by: "region" and "income" show the median country of each group of countries. They cover 1995 to 2019, because many countries have no estimate for other years. "decade" shows the average of each ten years.
    average: average=5 shows the average of the five years that end at each point.
    data: a table with the columns country, year, and labor_share, in percent of GDP.

    pm.facts.labor_share(["Bolivia", "Japan", "Mexico"])
    pm.facts.labor_share("all", year=2015, country="Bolivia")
    pm.facts.labor_share("all", start=1995, by="income")
    """
    typed = locals()
    groups = by_of(by) in ("region", "income") and end is None and year is None and data is None
    made = Told("labor_share", typed | {"start": FIRST_FOR_MANY if start is None else start, "end": LAST_FOR_MANY} if groups else typed, LABOR_SHARE, [US], 1950, model='production(country="Bolivia")', story="Is the labor share close to two thirds, and does it stay there?", story_year="In which countries is the labor share close to two thirds?")
    made.typed = typed
    return made


def wages_and_education(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines:
    """How much more people with a college degree earn, and how many people have one.

    form: "level" or "change". "change" is in percentage points.
    by: "decade" shows the average of each ten years. With one measure and many countries, "region" and "income" show the median country of each group, from start=2015 on.
    measure: "wage premium" says how much more people with a college degree earn than people who finished high school, in percent. "college share" is the share of people with such a degree. Without it, the graph of one country has both.
    average: average=5 shows the average of the five years that end at each point.
    data: a table with the columns country, year, wage_premium, and college_share, both in percent.

    pm.facts.wages_and_education("Bolivia")
    pm.facts.wages_and_education(["Bolivia", "Chile", "Japan"], measure="college share")
    pm.facts.wages_and_education("OECD", measure="wage premium", year=2024)
    """
    typed = locals()

    def made(call: dict) -> Lines:
        f = Education("wages_and_education", call, WAGES, [US], None, several=list(WAGES), topic="Wages and education", model='labor_market(country="United States")', story="More people have a degree. Did their wage premium fall?", story_year="Is the wage premium higher where few people have a degree?")
        shown = list(f.path) if f.lines_of == "variables" else [capital(w.short) for w in f.whats]
        if shown == [capital(WAGES["college share"].short)] and not f.years:  # no question about a premium that is not in the graph
            f.story = "How fast does the share of people with a college degree rise?"
        return f

    try:
        return made(typed)
    except ValueError as first:
        if measure is not None or data is not None or not (country is not None and countries is None or one_name(countries)):
            raise
        wrong = first
    for one, other in (("college share", "wage premium"), ("wage premium", "college share")):  # some countries have only one of them
        try:
            f = made(typed | {"measure": one})
        except ValueError:
            continue
        f.typed = typed
        f.text += f" The data have no {WAGES[other].short} for {the(f.people.names[0])}."
        return f
    raise wrong


def top_income_share(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """The part of all income that goes to the richest 0.1 percent of the people: one person of a thousand.

    form: "level" or "change". "change" is in percentage points.
    by: "region" and "income" show the median country of each group of countries. They cover 1990 to 2015, because many countries have no estimate for other years. "decade" shows the average of each ten years.
    average: average=5 shows the average of the five years that end at each point.
    data: a table with the columns country, year, and top_income_share, in percent of national income.

    pm.facts.top_income_share(["Bolivia", "Chile", "Japan"], start=1980)
    pm.facts.top_income_share("OECD", country="Japan", year=2015)
    """
    typed = locals()
    groups = by_of(by) in ("region", "income") and end is None and year is None and data is None
    made = Sparse("top_income_share", typed | {"start": 1990 if start is None else start, "end": 2015} if groups else typed, TOP_INCOME_SHARE, [US, "France"], None, extra=_single_years, story="When did the share of the richest people fall, and in which countries did it rise again?", story_year="In which countries do the richest people receive a large part of all income?")
    made.typed = typed
    return made


def growth_by_income_group(countries=None, *, country=None, start=None, end=None, year=None, by=None, data=None) -> IncomeGroups:
    """How fast incomes grew inside a country, from its poorest to its richest people.

    The groups are the people of a country in the order of their income: percentile 10 has a tenth of the people below it. They are no groups of countries.
    year: a period in round brackets. The United States has (1946, 1980), (1980, 2014), and (1990, 2024), and the other countries have the last two.
    by: "region" and "income" show the median country of each group of countries.
    data: a table with the columns percentile (from 0 to 100) and growth (percent a year), and perhaps country.

    pm.facts.growth_by_income_group("Bolivia")
    pm.facts.growth_by_income_group(["United States", "France", "Japan"], year=(1980, 2014))
    pm.facts.growth_by_income_group("OECD", country="France", year=(1990, 2024))
    """
    return IncomeGroups("growth_by_income_group", locals(), GROWTH_BY_GROUP, story="A line that falls says that poorer people had faster growth. What does a line that rises say?")


def unit_labor_costs(countries=None, *, country=None, start=None, end=None, year=None, form="index", by=None, average=None, data=None) -> Lines:
    """What firms pay their workers to make one unit of output. These costs rise when wages grow faster than productivity.

    form: "index", "level", "growth", or "log". "index" is the usual form, and its first year is 100. "level" has 100 in 2020 in every country, so compare two years, and not the numbers of one year.
    by: "region" and "income" show the median country of each group of countries, and "decade" one number for each ten years.
    average: average=5 with form="growth" gives growth over the last five years, as a rate for one year.
    data: a table with the columns country, year, and unit_labor_costs, an index or an amount of money.

    pm.facts.unit_labor_costs(["Germany", "Spain"], start=2008)
    pm.facts.unit_labor_costs("euro area", country="Germany", start=2000)
    pm.facts.unit_labor_costs(["Greece", "Germany"], form="growth", by="decade")
    """
    typed = locals()
    two_years(typed, 2020, many=not (one_name(countries) and country is None or countries is None and country is not None), first=2000)
    return Told("unit_labor_costs", typed, UNIT_LABOR_COSTS, ["Greece", "Italy", "Spain", "France", "Germany"], 1995, story="In which countries did wages rise faster than productivity?", story_year="In which countries did wages rise faster than productivity between these years?")


__all__ = ["employment_rate", "unemployment_rate", "unemployment_forecasts", "number_of_jobs", "job_forecasts", "labor_share", "wages_and_education", "top_income_share", "growth_by_income_group", "unit_labor_costs"]
