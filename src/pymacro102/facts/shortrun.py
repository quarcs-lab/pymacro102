"""Output in the short run: booms, recessions, and what moves with them."""

from __future__ import annotations

from dataclasses import replace

import pandas as pd

from pymacro102._words import suggest
from pymacro102.facts._ask import What, plain_year
from pymacro102.facts._careful import Careful, Cloud
from pymacro102.facts._files import File, alone_and_with
from pymacro102.facts._lines import Lines
from pymacro102.facts._points import Points
from pymacro102.facts._sources import BEA, BLS, CBO, OUTLOOK, PENN, WDI, WEO
from pymacro102.models.truedata import trend

US = "United States"
AGENCIES = f"{BEA}; {CBO}"
FEWEST = 15  # years for a trend


PPP = "These are dollars at purchasing power (PPP): one of them buys in every country what a dollar bought in the United States in 2021. In a country with low prices, the number is larger than GDP at the exchange rate. The changes from year to year are the ones at national prices."


def _trillions(t: pd.DataFrame) -> pd.DataFrame:
    return t.assign(gdp=t.gdp / 1000)


REAL_OUTPUT = What("real_output", "real GDP", "trillions of dollars of 2017, at a yearly rate", (
    File("ch11/spending_quarterly.csv", {"gdp": "real_output"}, BEA, country=US, shape=_trillions),
    File("penn.csv", {"billions": "real_output"}, PENN, library=True, shape=lambda t: t.assign(billions=t.real_gdp / 1000), unit="billions of dollars of 2021 at PPP", note=PPP),
    File("ch10/gdp_quarterly_panel.csv", {"gdp_index": "real_output"}, "OECD, Quarterly National Accounts", unit="2019 Q4 = 100", kind="index"),
), "amount")  # fmt: skip


def _no_mainland(t: pd.DataFrame) -> pd.DataFrame:
    return t[t.country != "Norway"]  # its potential output is the one of the mainland, without oil, and its GDP is the one of the whole country


POTENTIAL = "Potential output cannot be seen. It is an estimate, and it changes when new data come."
OF_BOLIVIA = "The potential output of Bolivia is an estimate of the book, a smooth trend of its GDP."
WORLD = File("ch14/potential_world.csv", {"gdp": "actual", "potential_gdp": "potential"}, f"{OUTLOOK}; for Bolivia {WDI}", shape=_no_mainland, unit="actual GDP of 2007 = 100", kind="index")
TWO_VIEWS = File("ch14/fig14-5.csv", {"gdp_actual": "actual", "gdp_potential_latest": "potential", "gdp_potential_2007": "potential_2007"}, AGENCIES, country=US, unit="trillions of dollars of 2017, at a yearly rate", note="The estimate of 2007 was made before the Great Recession, and it ends in 2017.")  # fmt: skip
SINCE_1929 = File("ch09/fig9-2.csv", {"gdp_actual": "actual", "gdp_potential": "potential"}, AGENCIES, country=US)
UNIT = "trillions of dollars of 2022"
OUTPUT = {
    "actual": What("actual", "real GDP", UNIT, (SINCE_1929, TWO_VIEWS, WORLD), "amount", label="actual GDP", about={"Bolivia": OF_BOLIVIA}),
    "potential": What("potential", "potential GDP", UNIT, (SINCE_1929, TWO_VIEWS, WORLD), "amount", note=POTENTIAL, about={"Bolivia": OF_BOLIVIA}),
    "potential as seen in 2007": What("potential_2007", "potential GDP as seen in 2007", UNIT, (TWO_VIEWS,), "amount", note=POTENTIAL),
}


def _gap_of_bolivia(t: pd.DataFrame) -> pd.DataFrame:
    t = t[t.country == "Bolivia"]
    return t.assign(gap=100 * (t.gdp / t.potential_gdp - 1))


ABROAD = File("ch13/output_gaps_oecd.csv", {"output_gap": "short_run_output"}, OUTLOOK)
WITH_BOLIVIA = alone_and_with(File("ch14/potential_world.csv", {"gap": "short_run_output"}, WDI, country="Bolivia", shape=_gap_of_bolivia, note=OF_BOLIVIA), ABROAD)
QUARTERS = File("ch09/fig9-3.csv", {"short_run_output": "short_run_output", "short_run_output_book_vintage": "short_run_output_2023"}, AGENCIES, country=US)
OF_POTENTIAL = "percent of potential GDP"
SHORT_RUN = {
    "latest": What("short_run_output", "short-run output", OF_POTENTIAL, (QUARTERS, ABROAD, *WITH_BOLIVIA), note=POTENTIAL),
    "as seen in 2023": What("short_run_output_2023", "short-run output as seen in 2023", OF_POTENTIAL, (QUARTERS,), note=POTENTIAL),
}


def _change(t: pd.DataFrame) -> pd.DataFrame:
    """The change of inflation from the year before."""
    t = t.sort_values(["country", "year"]) if "country" in t else t.assign(country=US)
    before = t.groupby("country")[["inflation", "year"]].shift()
    return t.assign(change=(t.inflation - before.inflation).where(before.year == t.year - 1))


LOOPS = File("ch13/fig13-17.csv", {"output_gap": "short_run_output", "inflation": "inflation", "change": "inflation_change"}, f"{AGENCIES}; {BLS}", country=US, shape=_change)
PRICES = File("ch13/inflation_annual.csv", {"inflation": "inflation", "change": "inflation_change"}, WDI, shape=_change)
GAP_AND_PRICES = What("short_run_output", "short-run output", OF_POTENTIAL, (LOOPS, ABROAD, WITH_BOLIVIA[1]))
INFLATION = {
    "change": What("inflation_change", "the change of inflation", "percentage points", (LOOPS, PRICES)),
    "level": What("inflation", "inflation", "percent a year", (LOOPS, PRICES)),
}


def _cyclical(t: pd.DataFrame) -> pd.DataFrame:
    """Unemployment minus its own trend, for the last years without a gap."""
    parts = []
    for name, one in t.dropna(subset=["unemployment"]).sort_values("year").groupby("country"):
        cut = one.year.diff().gt(1)
        one = one[one.year >= one.year[cut].max()] if cut.any() else one
        if len(one) >= FEWEST:
            parts.append(one.assign(country=name, cyclical=one.unemployment - trend(one.unemployment.to_numpy())))
    return pd.concat(parts)


OKUN = File("ch09/fig9-8.csv", {"short_run_output": "short_run_output", "cyclical_unemployment": "cyclical_unemployment", "unrate": "unemployment"}, f"{AGENCIES}; {BLS}", country=US)
LABOR = File("imf.csv", {"cyclical": "cyclical_unemployment", "unemployment": "unemployment"}, WEO, library=True, shape=_cyclical)
TREND = "The natural rate is the smooth trend of the unemployment rate of each country, because there is no official estimate for all of them."
GAP_AND_JOBS = What("short_run_output", "short-run output", OF_POTENTIAL, (OKUN, ABROAD, WITH_BOLIVIA[1]))
CYCLICAL_ABROAD = File("imf.csv", {"cyclical": "cyclical_unemployment"}, WEO, library=True, shape=_cyclical, note=TREND)
UNEMPLOYMENT = {
    "cyclical unemployment": What("cyclical_unemployment", "cyclical unemployment", "percentage points", (OKUN, CYCLICAL_ABROAD), note="Cyclical unemployment is the unemployment rate minus its natural rate."),
    "unemployment rate": What("unemployment", "the unemployment rate", "percent of the labor force", (OKUN, LABOR)),
}


def _one_of(name: str, typed: object, known: dict[str, What]) -> What:
    word = " ".join(str(typed).lower().replace("_", " ").split())
    if word not in known:
        raise ValueError(f"{name} is {' or '.join(repr(i) for i in known)}, and not {typed!r}.{suggest(word, known)}")
    return known[word]


class Output(Careful):
    """Real GDP: what matters for its level does not matter for its growth."""

    def _said(self) -> str:
        text = super()._said()
        if self.own or self.form in ("level", "log", "relative"):
            return text
        return " ".join(text.replace(PPP, "").split())


def real_output(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """Real GDP: the size of an economy without the change of its prices.

    For the United States alone, the numbers are quarterly since 1947, at a yearly rate. Other countries have one number a year since 1950 or later, in dollars at purchasing power (PPP).
    With a start such as "2019 Q4", the members of the OECD have quarters too, as an index.

    form: "level", "growth" in percent over one year, "log" for a ratio scale, "index" with 100 in the first year, or "relative" with the United States = 100
    data: your own table with the columns country, year, and real_output, in any unit above zero

    pm.facts.real_output(["Bolivia", "Peru"], start=1990, form="index")
    pm.facts.real_output(["United States", "Spain", "South Korea"], start="2019 Q4")
    pm.facts.real_output("all", form="growth", year=2020, country="Bolivia")
    """
    typed = locals()
    first = plain_year(start)
    long = str(form).lower() in ("log", "index", "relative") and isinstance(first, int) and first < 2005 or by is not None  # a graph about growth, and not about one recession
    story = "Where did output grow fast, and in which years did it slow down?" if long and year is None else "How deep was the recession, and when was output back at its old level?" if year is None else "Which economies are large, and which ones are small?" if str(form).lower() == "level" else "Which countries had a deep recession in this year?"
    return Output("real_output", typed, REAL_OUTPUT, [US], 2015, model='business_cycle(country="Bolivia")', story=story)


class Gap(Output):
    """Two lines whose distance is short-run output. As an index, both have the actual GDP of the first year as their base, or the distance of this year would disappear."""

    BASE = "Actual GDP"

    @property
    def _together(self) -> bool:
        return self.form == "index" and self.lines_of == "variables" and not self.own and self.BASE in self.levels

    def _formed(self, wide: pd.DataFrame, names: list[str], first: object, *more: object) -> pd.DataFrame:
        if self.form != "index" or self.lines_of != "variables" or self.own or self.BASE not in wide:
            return super()._formed(wide, names, first, *more)
        self.base_at = wide[self.BASE].loc[first:].first_valid_index()
        w = 100 * wide[names] / wide[self.BASE][self.base_at]
        n = self.step * (self.average or 1)
        return w.rolling(n).mean() if self.average and self.average > 1 else w

    @property
    def unit(self) -> str:
        base = self.years[0][0] if self.years else self._time(self.base_at) if self._together else ""
        return f"actual GDP of {base} = 100" if self._together else super().unit


NORWAY = "The data have no numbers of potential GDP for Norway that fit its GDP. The potential output of Norway is about its mainland, without the oil in the sea, and its GDP is about the whole country, so the two do not fit together. pm.facts.short_run_output(\"Norway\") has the difference that the OECD calculates for the mainland."


def _careful_years(f: Lines) -> str:
    """The first years of the trend, and two lines that lie on each other."""
    parts = []
    if f.file is SINCE_1929 and min(a for a, _ in f.years) < 1949 if f.years else f.file is SINCE_1929 and f.start < 1949:
        parts.append("Before 1949 there is no official estimate, and potential output is a smooth trend of GDP.")
    if f.file is SINCE_1929 and not f.years and f.start <= 1930:
        parts.append("Do not trust the first years: the trend has no years before 1929, so it puts GDP 25 percent above its potential in 1929, and that is not plausible.")
    if f.lines_of == "variables" and f.form in ("level", "log", "index") and f.by is None and f._span > 45:
        parts.append("The two lines are close to each other here. Try start=2000.")
    return " ".join(parts)


def actual_and_potential_output(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines:
    """Real GDP, and potential GDP: what an economy can produce without extra inflation, when its workers and machines are used as much as usual.

    measure: "actual", "potential", or "potential as seen in 2007", or a list of them. Without it, the graph has the first two. Several countries need one of them.
    form: "level", "growth" in percent over one year, "log" for a ratio scale, "index", or "relative" with one measure for several countries. In an index, the actual GDP of the first year is 100 for both lines.
    data: your own table with the columns country, year, actual, and potential, in one unit above zero

    pm.facts.actual_and_potential_output("Bolivia", start=1995)
    pm.facts.actual_and_potential_output(measure=["actual", "potential", "potential as seen in 2007"])
    pm.facts.actual_and_potential_output(["Japan", "Spain", "Germany"], measure="potential", form="growth")
    """
    typed = locals()
    one = str(measure).lower() if isinstance(measure, str) else ""
    story = {"actual": "In which years did real GDP fall?", "": "When was output far below its potential?" if year is None else "Is output above its potential, or below?"}.get(one, "When did potential GDP grow fast, and when did it slow down?")
    return Gap("actual_and_potential_output", typed, OUTPUT, [US], None, several=["actual", "potential"], topic="actual and potential GDP", model='business_cycle(country="Bolivia")', story=story, out={"Norway": NORWAY}, tell=_careful_years)


def short_run_output(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines:
    """Short-run output: how far GDP is above or below potential GDP, in percent. Below zero, workers and machines are used less than usual.

    measure: "latest", or "as seen in 2023" for the United States. The two differ, because GDP and the estimate of potential GDP are revised. A list shows both.
    form: "level", or "change" for the change in percentage points over one year
    data: your own table with the columns country, year, and short_run_output, in percent of potential GDP

    pm.facts.short_run_output(["Bolivia", "Japan"])
    pm.facts.short_run_output(measure=["latest", "as seen in 2023"], start=2000)
    pm.facts.short_run_output("OECD", country="Spain", year=2009)
    """
    typed = locals()
    story = "Which recession was deeper, and which one was longer?" if year is None else "Which countries produced less than they can?"
    return Careful("short_run_output", typed, SHORT_RUN, [US], 1970, topic="short-run output, seen today and in 2023", model='as_ad(country="Bolivia")', story=story)


def short_run_output_and_inflation(countries=None, *, country=None, start=None, end=None, year=None, inflation="change", data=None) -> Points:
    """Short-run output and inflation, one point for each year of a country.

    With a group of countries, each country is one point.
    inflation: "change" compares the change of inflation from the year before, as the Phillips curve does. "level" shows inflation itself, and a thin line goes from year to year.
    data: your own table with the columns country, year, short_run_output in percent of potential GDP, and inflation_change in percentage points

    pm.facts.short_run_output_and_inflation(country="Bolivia")
    pm.facts.short_run_output_and_inflation(inflation="level", start=1960, end=1985)
    pm.facts.short_run_output_and_inflation("OECD", country="Japan", year=2009)
    """
    typed = locals()
    y = _one_of("inflation", inflation, INFLATION)
    level = y is INFLATION["level"]
    return Cloud("short_run_output_and_inflation", typed, GAP_AND_PRICES, y, usual_country=US, joined=level, model='phillips_curve(country="Bolivia")',
                 story="Do countries with high output have high inflation?" if countries is not None else "Do the years move in circles, and in which direction?" if level else "In which years did inflation rise, and was output high in these years?")  # fmt: skip


def short_run_output_and_unemployment(countries=None, *, country=None, start=None, end=None, year=None, form="level", measure=None, data=None) -> Points:
    """Short-run output and unemployment, one point for each year of a country.

    With a group of countries, each country is one point.
    measure: "cyclical unemployment" is the usual one, as in the law of Okun: the unemployment rate minus its natural rate. "unemployment rate" shows the rate itself.
    form: "level", or "change" for the change of both from one year to the next
    data: your own table with the columns country, year, short_run_output in percent of potential GDP, and cyclical_unemployment in percentage points

    pm.facts.short_run_output_and_unemployment(country="Bolivia")
    pm.facts.short_run_output_and_unemployment(country="Japan", form="change")
    pm.facts.short_run_output_and_unemployment("OECD", country="Spain", year=2010)
    """
    typed = locals()
    y = UNEMPLOYMENT["cyclical unemployment"] if measure is None else _one_of("measure", measure, UNEMPLOYMENT)
    return Cloud("short_run_output_and_unemployment", typed, GAP_AND_JOBS, y, usual_country=US, model='okun_law(country="Bolivia")', story="In which years is unemployment high, and is output low in the same years?" if countries is None else "Where is unemployment high, and is output low there too?")


DATES = {2023: ("deaths_pm_2023_03_22", "gdp_loss_2022q3", "deaths until March 22, 2023, and output until 2022 Q3"), 2026: ("deaths_pm_2026_08_30", "gdp_loss_2026q2", "deaths until August 30, 2026, and output until 2026 Q2")}
PANDEMIC = File("ch10/fig10-5.csv", {k: k for a, b, _ in DATES.values() for k in (a, b)}, "Our World in Data, from the World Health Organization, CC BY 4.0; OECD, Quarterly National Accounts")
CONFIRMED = "The death rate is the number of confirmed deaths from Covid-19 for each million people. Countries that tested few people count too few of them."
LOST = "Lost output adds up how far real GDP was below its level of the end of 2019, quarter by quarter. Growth that did not come is not counted."


def _bolivia_in_the_pandemic(t: pd.DataFrame) -> pd.DataFrame:
    v = {i: list(g.sort_values("date").value) for i, g in t.groupby("series")}
    return pd.DataFrame({"deaths_pm_2023_03_22": v["covid_deaths_pm"][:1], "gdp_loss_2022q3": v["gdp_loss"][:1], "deaths_pm_2026_08_30": v["covid_deaths_pm"][1:], "gdp_loss_2026q2": v["gdp_loss"][1:]})


PANDEMIC_BOLIVIA = File("ch10/bolivia.csv", PANDEMIC.columns, "Instituto Nacional de Estadistica of Bolivia", kept=False, country="Bolivia", shape=_bolivia_in_the_pandemic, plus=PANDEMIC)


def pandemic_deaths_and_lost_output(countries=None, *, country=None, year=None, data=None) -> Points:
    """The two costs of the pandemic of Covid-19: confirmed deaths, and lost output. Each country is one point.

    year: 2023 counts until March 2023, and 2026 until August 2026.
    data: your own table with the columns country, deaths in a million people, and lost_output in percent of the GDP of one year

    pm.facts.pandemic_deaths_and_lost_output(country="Bolivia")
    pm.facts.pandemic_deaths_and_lost_output("OECD", country="Japan", year=2026)
    """
    typed = locals()
    if year is not None and (not isinstance(year, int) or year not in DATES):
        raise ValueError(f"The deaths are counted until March 2023 or until August 2026, so year is 2023 or 2026, and not {year!r}.")
    deaths, loss, period = DATES[year or 2023]
    asked = [country, *([countries] if isinstance(countries, str) else list(countries) if isinstance(countries, (list, tuple, set)) else [])]
    file = PANDEMIC_BOLIVIA if any(isinstance(i, str) and i.strip().lower() in ("bolivia", "bol") for i in asked) else PANDEMIC
    x = What("deaths", "the death rate from Covid-19", "confirmed deaths in a million people", (file,), "ratio", note=CONFIRMED)
    y = What("lost_output", "lost output", "percent of the GDP of one year", (file,), note=LOST)

    def cross(_: dict) -> tuple[pd.DataFrame, str]:
        return file.table().rename(columns={deaths: "deaths", loss: "lost_output"})[["country", "deaths", "lost_output"]], period

    newest = file is PANDEMIC_BOLIVIA and year == 2026
    y = replace(y, note=f"{LOST} The output of Bolivia ends in 2024 Q4.") if newest else y
    return Cloud("pandemic_deaths_and_lost_output", typed, x, y, cross=cross, story="Did countries with more deaths also lose more output? The line is no proof of a cause.")


__all__ = ["real_output", "actual_and_potential_output", "short_run_output", "short_run_output_and_inflation", "short_run_output_and_unemployment", "pandemic_deaths_and_lost_output"]
