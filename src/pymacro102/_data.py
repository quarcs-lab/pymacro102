"""Real data of the book, ready to use with one command."""

from __future__ import annotations

import unicodedata
from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache
from importlib.resources import files

import pandas as pd

PENN = "Penn World Table 11.0 (Feenstra, Inklaar, and Timmer 2015), CC BY 4.0"
PENN10 = "Penn World Table 10.0 (Feenstra, Inklaar, and Timmer 2015), CC BY 4.0"
OECD = "OECD, Members and partners"
WORLD_BANK = "World Bank, World Development Indicators, broad money growth and inflation of consumer prices, 1990 to 2025, CC BY 4.0"
UNITED_STATES = "U.S. Bureau of Economic Analysis (GDP and net foreign assets), Congressional Budget Office (potential GDP and natural rate), Bureau of Labor Statistics (prices and unemployment), and Federal Reserve (money), 1929 to 2025, via FRED"
BANK = "World Bank, World Development Indicators, CC BY 4.0"
IMF = "International Monetary Fund, World Economic Outlook Database, October 2026, https://data.imf.org/en/datasets/IMF.RES:WEO"
OUTLOOK = "OECD, Economic Outlook 119 (June 2026)"
BIS = "Bank for International Settlements, central bank policy rates"
OECD_PRICES = "OECD, consumer prices without food and energy"
OECD_ACCOUNTS = "OECD, National Accounts at a Glance"
OECD_TAX = "OECD, Corporate Tax Statistics"
BUDGET = "U.S. Congressional Budget Office, via FRED"
LABOR = "U.S. Bureau of Labor Statistics, via FRED"
FED = "Board of Governors of the Federal Reserve System, via FRED"
SMOOTH = 100  # how smooth the trend of Hodrick and Prescott is: the usual number for yearly data, as in the book
LEFT_OUT = {"Venezuela": "hyperinflation broke its price data in 2023"}
MISSING = {  # why a country that is in other tables is not in this one
    "production": "This table has only countries with data since 1960",
    "capital output": "This table has only countries with data since 1960, and it leaves out Venezuela",
    "catching up": "This table leaves out oil producers, countries with fewer than 1 million people, and countries without data since 1960",
}
SHORT = {  # other names of a country, without accents and without "the"
    "usa": "united states",
    "us": "united states",
    "united states of america": "united states",
    "uk": "united kingdom",
    "britain": "united kingdom",
    "great britain": "united kingdom",
    "korea": "south korea",
    "republic of korea": "south korea",
    "turkey": "turkiye",
    "czech republic": "czechia",
    "ivory coast": "cote d'ivoire",
    "burma": "myanmar",
    "holland": "netherlands",
    "swaziland": "eswatini",
    "cape verde": "cabo verde",
    "macedonia": "north macedonia",
    "east timor": "timor-leste",
    "macau": "macao",
    "naoero": "nauru",
    "eurozone": "euro area",
    "west bank and gaza": "state of palestine",
    "drc": "democratic republic of the congo",
    "uae": "united arab emirates",
    "palestine": "state of palestine",
    "russian federation": "russia",
    "viet nam": "vietnam",
    "dr congo": "democratic republic of the congo",
    "democratic republic of congo": "democratic republic of the congo",
    "republic of the congo": "congo",
}


@lru_cache
def _file(name: str) -> pd.DataFrame:
    with (files("pymacro102") / "datasets" / name).open(encoding="utf-8") as file:
        return pd.read_csv(file)


def _growth() -> pd.DataFrame:
    return _file("growth.csv").sort_values(["country", "year"], ignore_index=True)


def _capital_output() -> pd.DataFrame:
    return _file("capital_output.csv").sort_values("country", ignore_index=True)


def _oecd() -> pd.DataFrame:
    return _file("oecd.csv").sort_values(["joined", "country"], ignore_index=True)


def _production() -> pd.DataFrame:
    table = _file("production.csv").sort_values(["country", "year"], ignore_index=True)
    return table.assign(productivity=(table.income / table.capital ** (1 / 3)).round(5))


def _money() -> pd.DataFrame:
    return _file("money.csv").sort_values("country", ignore_index=True)


def _united_states() -> pd.DataFrame:
    return _file("united_states.csv").sort_values("year", ignore_index=True)


def _accounting() -> pd.DataFrame:
    return _file("accounting.csv").sort_values(["country", "year"], ignore_index=True)


def _catching_up() -> pd.DataFrame:
    return _file("catching_up.csv").sort_values(["country", "year"], ignore_index=True)


# One table for all countries and years ----------------------------------------------------------------------


@dataclass(frozen=True)
class Variable:
    """A column of the table of countries: its name in a sentence, its unit, and its source."""

    what: str
    unit: str
    source: str
    never_small: bool = False  # a share in percent that is never below one, so 0.25 is a mistake in the unit


VARIABLES = {
    "population": Variable("population", "millions of people", PENN),
    "gdp_per_person": Variable("GDP per person", "US dollars of 2021, international prices (PPPs), to compare countries", PENN),
    "real_gdp": Variable("real GDP", "millions of US dollars of 2021, national prices, for growth over the years", PENN),
    "real_capital": Variable("capital stock", "millions of US dollars of 2021, national prices", PENN),
    "capital_per_person": Variable("capital per person", "US dollars of 2021, international prices (PPPs), estimate of the book with 5 percent depreciation", PENN),
    "workers": Variable("number of workers", "millions of people", PENN),
    "investment_rate": Variable("investment rate", "percent of GDP, international prices", PENN, True),
    "human_capital": Variable("human capital of a worker", "index, from years of schooling and their returns", PENN),
    "labor_share": Variable("labor share", "percent of GDP", PENN, True),
    "productivity": Variable("total factor productivity", "index, 2021 = 1, national prices, for growth over the years", PENN),
    "productivity_level": Variable("total factor productivity", "United States = 1 in the same year, to compare countries", PENN),
    "price_level": Variable("price level of GDP", "United States = 1 in the same year", PENN),
    "exchange_rate": Variable("exchange rate", "national currency for one US dollar, average of the year", PENN),
    "inflation": Variable("inflation rate", "percent a year, consumer prices", BANK),
    "deflator_inflation": Variable("inflation rate of the GDP deflator", "percent a year", BANK),
    "money_growth": Variable("growth rate of broad money", "percent a year", BANK),
    "consumption": Variable("share of consumption", "percent of GDP", BANK, True),
    "investment": Variable("share of investment", "percent of GDP, national prices", BANK, True),
    "government": Variable("share of government consumption", "percent of GDP", BANK, True),
    "net_exports": Variable("share of net exports", "percent of GDP", BANK),
    "exports": Variable("share of exports", "percent of GDP", BANK, True),
    "imports": Variable("share of imports", "percent of GDP", BANK, True),
    "employment_rate": Variable("employment rate", "percent of the people of 15 years and older, estimate of the ILO", BANK, True),
    "growth": Variable("growth rate of real GDP", "percent a year, national prices", IMF),
    "unemployment": Variable("unemployment rate", "percent of the labor force", IMF),
    "natural_unemployment": Variable("natural rate of unemployment", "percent of the labor force, estimate for the United States", BUDGET),
    "budget_balance": Variable("budget balance", "percent of GDP, general government, a deficit is below zero", IMF),
    "primary_balance": Variable("primary balance", "percent of GDP, general government, without net interest", IMF),
    "revenue": Variable("government revenue", "percent of GDP", IMF, True),
    "spending": Variable("government spending", "percent of GDP", IMF, True),
    "debt": Variable("government debt", "percent of GDP, gross debt of the general government, end of the year", IMF),
    "net_debt": Variable("net government debt", "percent of GDP, end of the year", IMF),
    "current_account": Variable("current account balance", "percent of GDP", IMF),
    "national_saving": Variable("national saving rate", "percent of GDP", IMF),
    "total_investment": Variable("total investment rate", "percent of GDP, national prices", IMF, True),
    "output_gap": Variable("short-run output", "percent of potential GDP, official estimate", OUTLOOK),
    "short_rate": Variable("short-term interest rate", "percent a year, about 3 months, average of the year", OUTLOOK),
    "policy_rate": Variable("policy rate of the central bank", "percent a year, average of the year", BIS),
    "core_inflation": Variable("core inflation rate", "percent a year, without food and energy, average of the year", OECD_PRICES),
    "household_saving": Variable("saving rate of households", "percent of disposable income, net", OECD_ACCOUNTS),
    "share_prices": Variable("real share price index", "average of 2015 = 100, share prices divided by consumer prices, average of the year", "OECD, Main Economic Indicators, share prices, and Bank for International Settlements, consumer prices"),
    "base_money": Variable("base money", "percent of GDP, currency in the United States, and base money at the end of the year in Bolivia", FED),
    "corporate_tax": Variable("corporate tax rate", "percent of profits, statutory rate of the central government", OECD_TAX, True),
}  # fmt: skip
OTHER = {  # the source of a column in one country, where it is not the usual one
    ("United States", "output_gap"): BUDGET,
    ("United States", "unemployment"): LABOR,
    ("United States", "short_rate"): FED,
    ("United States", "policy_rate"): FED,
    ("United States", "core_inflation"): "U.S. Bureau of Economic Analysis, consumption prices without food and energy, via FRED",
    ("Bolivia", "base_money"): "Banco Central de Bolivia, base money, through the IMF; " + BANK,
    ("Bolivia", "short_rate"): "Banco Central de Bolivia, interbank rate, through the IMF",
}  # fmt: skip


def source_of(column: str, country: str, table: pd.DataFrame | None = None) -> str:
    found = OTHER.get((country, column), VARIABLES[column].source)
    read = table.attrs.get("read") if table is not None else None
    return f"{found} (newest file, read on {read})" if read else found


def together(files_: dict[str, pd.DataFrame], us: pd.DataFrame) -> pd.DataFrame:
    """One table from the tables of each source. For the United States, output and unemployment come from its own agencies, as in the book."""
    whole = None
    for t in files_.values():
        whole = t if whole is None else whole.merge(t, on=["country", "code", "year"], how="outer", validate="one_to_one")
    here = us[us.year >= 1949].set_index("year")  # the budget office has no potential GDP before 1949
    whole = whole.set_index("year")
    mine = whole.country == "United States"
    for column, theirs in {"output_gap": "short_run_output", "unemployment": "unemployment", "natural_unemployment": "natural_unemployment"}.items():
        whole.loc[mine, column] = here[theirs].reindex(whole.index[mine]).to_numpy()
    whole = whole.reset_index()[["country", "code", "year", *VARIABLES]].sort_values(["country", "year"], ignore_index=True)
    whole.attrs["countries"] = True
    return whole


def countries(latest: bool = False) -> pd.DataFrame:
    """The table of all countries: from the files of the library, or from the newest files of the book on GitHub."""
    if not latest:
        return together({i: _file(f"{i}.csv") for i in ("penn", "world_bank", "imf", "rates")}, _united_states())
    from datetime import date

    from pymacro102 import _sources as s

    names = s.names_of(s.online, dict(_growth().drop_duplicates("code").set_index("code").country))
    money = _file("world_bank.csv").rename(columns={"code": "iso3"}).dropna(subset=["money_growth"])  # this series is not in the data folder
    found = together({"penn": s.penn(s.online, names), "bank": s.world_bank(s.online, names, money), "imf": s.imf(s.online, names), "rates": s.rates(s.online, names)}, s.united_states(s.online))
    found.attrs["read"] = f"{date.today():%B} {date.today().day}, {date.today().year}"
    return found


def _variables() -> pd.DataFrame:
    from pymacro102._words import the

    t = countries()
    rows = []
    for i, v in VARIABLES.items():
        one = t.dropna(subset=[i])
        others = "".join(f"; for {the(who)}: {s}" for (who, k), s in OTHER.items() if k == i)
        rows.append({"variable": i, "what it is": v.what, "unit": v.unit, "countries": one.country.nunique(), "first_year": int(one.year.min()), "last_year": int(one.year.max()), "source": v.source + others})
    return pd.DataFrame(rows)


def _country_list() -> pd.DataFrame:
    """Each country, and the years for which each group of data has something."""
    t = countries()
    out = t.drop_duplicates("country")[["country", "code"]].set_index("country")
    for name, column in {"income": "gdp_per_person", "prices": "inflation", "money": "money_growth", "unemployment": "unemployment", "debt": "debt", "output gap": "output_gap", "interest rate": "short_rate"}.items():
        years = t.dropna(subset=[column]).groupby("country").year.agg(["min", "max"])
        out[name] = (years["min"].astype(str) + "–" + years["max"].astype(str)).reindex(out.index).fillna("")
    return out.reset_index()


def _schooling() -> pd.DataFrame:
    return _file("schooling.csv").sort_values(["first_year", "country"], ignore_index=True)


def _groups() -> pd.DataFrame:
    t = _file("groups.csv").rename(columns={"euro": "euro area", "income": "income level"} | {i: i.upper() for i in ("oecd", "g7", "g20")})
    return t.assign(**{i: t[i].map({True: "yes", False: ""}) for i in ("OECD", "G7", "G20", "euro area")})


TABLES: dict[str, tuple[str, str, Callable[[], pd.DataFrame]]] = {
    "production": (
        "GDP per person, capital per person, and total factor productivity in 111 countries, relative to the United States, by year, 1980 to 2023 (Chapter 4)",
        f"{PENN}. Capital is an estimate of the book, by perpetual inventory with 5 percent depreciation",
        _production,
    ),
    "growth": (
        "GDP per person and the investment rate in 185 countries, by year, 1950 to 2023 (Chapter 5)",
        PENN,
        _growth,
    ),
    "capital output": (
        "the average investment rate from 1990 to 2023 and the capital-output ratio in 2023, in 110 countries (Chapter 5)",
        f"{PENN}. Capital is an estimate of the book, by perpetual inventory with 5 percent depreciation",
        _capital_output,
    ),
    "oecd": (
        "the 38 members of the OECD, the year in which each one joined, and the 24 members of Figure 5.8",
        OECD,
        _oecd,
    ),
    "money growth": (
        "simple averages of the yearly growth of the money supply and of yearly inflation in 147 countries, over the same years between 1990 and 2025 (Chapter 8)",
        WORLD_BANK,
        _money,
    ),
    "united states": (
        "actual and potential GDP, short-run output, inflation, unemployment, money, and net foreign assets of the United States, by year, 1929 to 2025 (Chapters 8, 9, and 19)",
        UNITED_STATES,
        _united_states,
    ),
    "accounting": (
        "output, capital, workers, hours, and human capital, by country and year, 1970 to 2023 (Appendix D)",
        PENN,
        _accounting,
    ),
    "catching up": (
        "GDP per person in 84 countries, without oil producers and without countries of fewer than 1 million people, by year, 1960 to 2019 (Appendix E)",
        PENN10,
        _catching_up,
    ),
    "schooling": (
        "investment, population growth, schooling, and GDP per person in two periods, 1960 to 1985 and 1990 to 2023, one row for each country and period (Appendix F)",
        f"{PENN}; World Bank, World Development Indicators (secondary schooling), CC BY 4.0",
        _schooling,
    ),
    "countries": (
        f"the table behind country= in the models: {len(VARIABLES)} variables for 217 countries and the euro area, by year, 1950 to 2025",
        "one source for each column, in the table of variables",
        countries,
    ),
    "variables": (
        "the columns of the table of countries: what each one is, its unit, its years, and its source",
        "pymacro102, notes on the data",
        _variables,
    ),
    "country list": (
        "the names of all countries and of the euro area, and the years for which they have data",
        "the table of countries",
        _country_list,
    ),
    "groups": (
        "the groups of each country: its region, its income level, and the clubs that it belongs to",
        "World Bank, list of economies with their regions and income levels, CC BY 4.0; member lists of the OECD, the G7, the G20, and the euro area",
        _groups,
    ),
}
COLUMNS: dict[str, dict[str, str]] = {  # what stands in each column
    "countries": {i: v.unit for i, v in VARIABLES.items()},
    "production": {"income": "GDP per person, United States = 1", "capital": "capital per person, United States = 1", "productivity": "total factor productivity, United States = 1"},
    "money growth": {"money_growth": "percent a year, simple average", "inflation": "percent a year, simple average"},
    "united states": {
        "gdp": "trillions of US dollars of 2022", "potential_gdp": "trillions of US dollars of 2022", "short_run_output": "percent of potential GDP", "inflation": "percent",
        "change_of_inflation": "percentage points", "unemployment": "percent of the labor force", "natural_unemployment": "percent of the labor force",
        "nominal_gdp": "billions of US dollars", "deflator_inflation": "percent, GDP deflator", "foreign_assets": "percent of GDP, end of the year", "currency": "billions of US dollars, average of the year", "broad_money": "billions of US dollars, M2, average of the year",
    },
    "growth": {"gdp_per_person": "US dollars of 2021", "investment_rate": "percent of GDP"},
    "capital output": {"investment_rate": "percent of GDP, average since 1990", "capital_output": "capital in years of GDP"},
    "accounting": {
        "gdp": "millions of US dollars of 2021, national prices", "capital": "millions of US dollars of 2021, national prices", "workers": "millions of people",
        "hours": "hours of work a year for each worker", "human_capital": "index", "output": "millions of US dollars of 2021, chained PPPs",
        "output_now": "millions of US dollars of 2021, current PPPs", "capital_now": "millions of US dollars of 2021, current PPPs",
    },  # fmt: skip
    "catching up": {"gdp_per_person": "US dollars of 2017"},
    "schooling": {
        "first_gdp": "GDP per person in the first year, US dollars of 2021", "last_gdp": "GDP per person in the last year, US dollars of 2021", "investment_rate": "percent of GDP, average", "population_growth": "percent a year",
        "schooling": "percent of the people of working age who are in secondary school, average", "schooling_years": "years with data on schooling in this period", "oil": "True for oil producers", "small": "True for less than 1 million people",
    },
    "oecd": {"joined": "year", "in_figure": "True for the 24 countries of Figure 5.8"},
}  # fmt: skip


def data(name: str | None = None, latest: bool = False) -> pd.DataFrame:
    """Load a table of real data.

    pm.data()                   the list of tables
    pm.data("production")       income, capital, and productivity, one row for each country and year
    pm.data("growth")           GDP per person and investment, one row for each country and year
    pm.data("capital output")   investment and the capital-output ratio, one row for each country
    pm.data("oecd")             the members of the OECD
    pm.data("money growth")     money growth and inflation, one row for each country
    pm.data("united states")    output, inflation, and unemployment, one row for each year
    pm.data("accounting")       output, capital, and labor, one row for each country and year
    pm.data("catching up")      GDP per person from 1960 to 2019 in 84 countries

    pm.data("schooling")        investment, schooling, and income in two periods, one row for each country and period

    The models with country= use one large table:

    pm.data("countries")        43 variables, one row for each country and year
    pm.data("variables")        what each column is, its unit, and its source
    pm.data("country list")     the names of all countries, and their years
    pm.data("groups")           the region and the income level of each country, and whether it is in the OECD, the G7, the G20, and the euro area

    latest: True reads the newest files of the book from GitHub, and it needs the internet. Only the table of countries has it.
        A model uses them with data=: pm.solow(country="Bolivia", data=pm.data("countries", latest=True))

    The source of a table is in `.attrs["source"]`.
    """
    if name is None:
        what = [words for words, _, _ in TABLES.values()]
        return pd.DataFrame({"table": TABLES.keys(), "what it holds": what}).set_index("table")
    from pymacro102._words import suggest

    if name not in TABLES:
        raise ValueError(f"There is no table {name!r}.{suggest(name, list(TABLES))} You can load: {', '.join(TABLES)}.")
    words, source, load = TABLES[name]
    if latest and name != "countries":
        raise ValueError('Only the table of countries has a newer copy: pm.data("countries", latest=True).')
    table = countries(latest=True) if latest else load().copy()
    table.attrs |= {"title": words, "columns": COLUMNS.get(name, {})}
    table.attrs["source"] = source
    return table


def _plain(name: str) -> str:
    """The Gambia becomes gambia, and Côte d'Ivoire becomes cote d'ivoire."""
    letters = unicodedata.normalize("NFKD", name.strip().lower().replace("\u2019", "'"))
    return "".join(c for c in letters if not unicodedata.combining(c)).removeprefix("the ")


def look_up(name: object, table: str) -> str | None:
    """The name of a country in this table, from a name or from a code such as JPN, or None."""
    return match(name, data(table))


def match(name: object, table: pd.DataFrame) -> str | None:
    every = table.drop_duplicates("country")
    word = _plain(str(name))
    word = SHORT.get(word, word)
    found = every.country[(every.country.map(_plain) == word) | (every.code == str(name).strip().upper())]
    return str(found.iloc[0]) if len(found) else None


def find_country(name: object, names: list[str], table: str, why: str = "") -> str:
    """The name of a country as the graph writes it, from a name or from a code such as JPN."""
    from pymacro102._words import suggest, the

    one = look_up(name, table)
    if one is None:
        other = look_up(name, "growth") if table in MISSING else None
        if other:
            raise ValueError(f'There is no country {other!r} in this table. {MISSING[table]}. pm.data("{table}") lists its countries.')
        from pymacro102._facts import world

        if known := match(name, world()):
            raise ValueError(f'This table has no data for {the(known)}. pm.data("{table}") lists its countries.')
        raise ValueError(f'There is no country {name!r} in this table.{suggest(str(name).strip(), list(data(table).country.unique()))} pm.data("{table}") lists all of them.')  # fmt: skip
    if one in LEFT_OUT:
        raise ValueError(f"{one} is left out, because {LEFT_OUT[one]}.")
    if one not in names:
        raise ValueError(f"The table has no complete data for {the(one)}{why}, so this graph leaves it out.")
    return one
