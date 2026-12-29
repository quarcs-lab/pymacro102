"""Output in the short run: booms, recessions, and what moves with them."""

from __future__ import annotations

import pandas as pd

from pymacro102._words import suggest
from pymacro102.facts._ask import What
from pymacro102.facts._files import File, alone_and_with
from pymacro102.facts._lines import Lines
from pymacro102.facts._points import Points
from pymacro102.facts._sources import BEA, BLS, CBO, OUTLOOK, PENN, WDI, WEO
from pymacro102.models.truedata import trend

US = "United States"
AGENCIES = f"{BEA}; {CBO}"
FEWEST = 15  # years for a trend


def _trillions(t: pd.DataFrame) -> pd.DataFrame:
    return t.assign(gdp=t.gdp / 1000)


REAL_OUTPUT = What("real_output", "real GDP", "trillions of dollars of 2017, at a yearly rate", (
    File("ch11/spending_quarterly.csv", {"gdp": "real_output"}, BEA, country=US, shape=_trillions),
    File("penn.csv", {"billions": "real_output"}, PENN, library=True, shape=lambda t: t.assign(billions=t.real_gdp / 1000), unit="billions of dollars of 2021, national prices"),
    File("ch10/gdp_quarterly_panel.csv", {"gdp_index": "real_output"}, "OECD, Quarterly National Accounts", unit="2019 Q4 = 100", kind="index"),
), "amount")  # fmt: skip


def _no_mainland(t: pd.DataFrame) -> pd.DataFrame:
    return t[t.country != "Norway"]  # its potential output is the one of the mainland, without oil, and its GDP is the one of the whole country


POTENTIAL = "Potential output cannot be seen. It is an estimate, and it changes when new data come."
OF_BOLIVIA = "The potential output of Bolivia is an estimate of the book, a smooth trend of its GDP."
WORLD = File("ch14/potential_world.csv", {"gdp": "actual", "potential_gdp": "potential"}, f"{OUTLOOK}; for Bolivia {WDI}", shape=_no_mainland, unit="actual GDP of 2007 = 100", kind="index", note=OF_BOLIVIA)
TWO_VIEWS = File("ch14/fig14-5.csv", {"gdp_actual": "actual", "gdp_potential_latest": "potential", "gdp_potential_2007": "potential_2007"}, AGENCIES, country=US, unit="trillions of dollars of 2017, at a yearly rate", note="The estimate of 2007 was made before the Great Recession, and it ends in 2017.")  # fmt: skip
SINCE_1929 = File("ch09/fig9-2.csv", {"gdp_actual": "actual", "gdp_potential": "potential"}, AGENCIES, country=US, note="Before 1949 there is no official estimate, and potential output is a smooth trend of GDP.")
UNIT = "trillions of dollars of 2022"
OUTPUT = {
    "actual": What("actual", "actual real GDP", UNIT, (SINCE_1929, TWO_VIEWS, WORLD), "amount", label="actual GDP"),
    "potential": What("potential", "potential GDP", UNIT, (SINCE_1929, TWO_VIEWS, WORLD), "amount", note=POTENTIAL),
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


def real_output(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, data=None) -> Lines:
    """Real GDP: the size of an economy without the change of its prices.

    For the United States alone, the numbers are quarterly since 1947. Other countries have one number a year since 1970.
    With a start such as "2019 Q4", the members of the OECD have quarters too.

    pm.facts.real_output(["Bolivia", "Peru"], start=1990, form="index")
    pm.facts.real_output(["United States", "Spain", "South Korea"], start="2019 Q4")
    pm.facts.real_output("all", form="growth", year=2020, country="Bolivia")
    """
    return Lines("real_output", locals(), REAL_OUTPUT, [US], 2015, model='business_cycle(country="Bolivia")', story="How deep was the recession, and when was output back at its old level?")


def actual_and_potential_output(countries=None, *, country=None, start=None, end=None, year=None, form="level", measure=None, data=None) -> Lines:
    """Real GDP, and the GDP that an economy can produce without extra inflation.

    measure: "actual", "potential", or "potential as seen in 2007", or a list of them. Without it, the graph has the first two.

    pm.facts.actual_and_potential_output("Bolivia", start=1995)
    pm.facts.actual_and_potential_output(measure=["actual", "potential", "potential as seen in 2007"])
    pm.facts.actual_and_potential_output(["Japan", "Spain", "Germany"], measure="potential", form="growth")
    """
    return Lines("actual_and_potential_output", locals(), OUTPUT, [US], None, several=["actual", "potential"], topic="Actual and potential GDP", model='business_cycle(country="Bolivia")', story="When was output far below its potential?")


def short_run_output(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, data=None) -> Lines:
    """Short-run output: how far GDP is above or below potential GDP, in percent.

    measure: "latest", or "as seen in 2023" for the United States. The two differ, because GDP and the estimate of potential GDP are revised.

    pm.facts.short_run_output(["Bolivia", "Japan"])
    pm.facts.short_run_output(measure=["latest", "as seen in 2023"], start=2000)
    pm.facts.short_run_output("OECD", country="Spain", year=2009)
    """
    return Lines("short_run_output", locals(), SHORT_RUN, [US], 1970, topic="Short-run output, seen today and in 2023", model='as_ad(country="Bolivia")', story="Which recession was deeper, and which one was longer?")


def short_run_output_and_inflation(countries=None, *, country=None, start=None, end=None, year=None, inflation="change", data=None) -> Points:
    """Short-run output and inflation, one point for each year of a country.

    inflation: "change" compares the change of inflation from the year before, as the Phillips curve does. "level" shows inflation itself, and a thin line goes from year to year.
    With a group of countries, each country is one point.

    pm.facts.short_run_output_and_inflation(country="Bolivia")
    pm.facts.short_run_output_and_inflation(inflation="level", start=1960, end=1985)
    pm.facts.short_run_output_and_inflation("OECD", country="Japan", year=2009)
    """
    typed = locals()
    y = _one_of("inflation", inflation, INFLATION)
    level = y is INFLATION["level"]
    return Points("short_run_output_and_inflation", typed, GAP_AND_PRICES, y, usual_country=US, joined=level, model='phillips_curve(country="Bolivia")',
                  story="Do the years move in circles, and in which direction?" if level else "In which years did inflation rise, and was output high in these years?")  # fmt: skip


def short_run_output_and_unemployment(countries=None, *, country=None, start=None, end=None, year=None, form="level", measure=None, data=None) -> Points:
    """Short-run output and unemployment, one point for each year of a country.

    measure: "cyclical unemployment" is the usual one, as in the law of Okun: the unemployment rate minus its natural rate. "unemployment rate" shows the rate itself.
    With a group of countries, each country is one point.

    pm.facts.short_run_output_and_unemployment(country="Bolivia")
    pm.facts.short_run_output_and_unemployment(country="Japan", form="change")
    pm.facts.short_run_output_and_unemployment("OECD", country="Spain", year=2010)
    """
    typed = locals()
    y = UNEMPLOYMENT["cyclical unemployment"] if measure is None else _one_of("measure", measure, UNEMPLOYMENT)
    return Points("short_run_output_and_unemployment", typed, GAP_AND_JOBS, y, usual_country=US, model='okun_law(country="Bolivia")', story="In which years is unemployment high, and is output low in the same years?")


DATES = {2023: ("deaths_pm_2023_03_22", "gdp_loss_2022q3", "deaths until March 22, 2023, and output until 2022 Q3"), 2026: ("deaths_pm_2026_08_30", "gdp_loss_2026q2", "deaths until August 30, 2026, and output until 2026 Q2")}
PANDEMIC = File("ch10/fig10-5.csv", {k: k for a, b, _ in DATES.values() for k in (a, b)}, "Our World in Data, from the World Health Organization, CC BY 4.0; OECD, Quarterly National Accounts")
LOST = "Lost output adds up how far real GDP was below its level of the end of 2019, quarter by quarter. Growth that did not come is not counted."


def _bolivia_in_the_pandemic(t: pd.DataFrame) -> pd.DataFrame:
    v = {i: list(g.sort_values("date").value) for i, g in t.groupby("series")}
    return pd.DataFrame({"deaths_pm_2023_03_22": v["covid_deaths_pm"][:1], "gdp_loss_2022q3": v["gdp_loss"][:1], "deaths_pm_2026_08_30": v["covid_deaths_pm"][1:], "gdp_loss_2026q2": v["gdp_loss"][1:]})


PANDEMIC_BOLIVIA = File("ch10/bolivia.csv", PANDEMIC.columns, "Instituto Nacional de Estadistica of Bolivia", kept=False, country="Bolivia", shape=_bolivia_in_the_pandemic, plus=PANDEMIC, note="The output of Bolivia ends in 2024 Q4.")


def pandemic_deaths_and_lost_output(countries=None, *, country=None, year=None, data=None) -> Points:
    """The two costs of the pandemic: deaths, and lost output. Each country is one point.

    year: 2023 counts until March 2023, and 2026 until August 2026.

    pm.facts.pandemic_deaths_and_lost_output(country="Bolivia")
    pm.facts.pandemic_deaths_and_lost_output("OECD", country="Japan", year=2026)
    """
    typed = locals()
    if year is not None and (not isinstance(year, int) or year not in DATES):
        raise ValueError(f"The deaths are counted until March 2023 or until August 2026, so year is 2023 or 2026, and not {year!r}.")
    deaths, loss, period = DATES[year or 2023]
    asked = [country, *([countries] if isinstance(countries, str) else list(countries) if isinstance(countries, (list, tuple, set)) else [])]
    file = PANDEMIC_BOLIVIA if any(isinstance(i, str) and i.strip().lower() in ("bolivia", "bol") for i in asked) else PANDEMIC
    x = What("deaths", "the number of deaths for each million people", "deaths", (file,), "ratio")
    y = What("lost_output", "lost output", "percent of the GDP of one year", (file,), note=LOST)

    def cross(_: dict) -> tuple[pd.DataFrame, str]:
        return file.table().rename(columns={deaths: "deaths", loss: "lost_output"})[["country", "deaths", "lost_output"]], period

    return Points("pandemic_deaths_and_lost_output", typed, x, y, cross=cross, story="Did countries with more deaths also lose more output? The line is no proof of a cause.")


__all__ = ["real_output", "actual_and_potential_output", "short_run_output", "short_run_output_and_inflation", "short_run_output_and_unemployment", "pandemic_deaths_and_lost_output"]
