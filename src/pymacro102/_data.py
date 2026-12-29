"""Real data of the book, ready to use with one command."""

from __future__ import annotations

import unicodedata
from collections.abc import Callable
from functools import lru_cache
from importlib.resources import files

import pandas as pd

PENN = "Penn World Table 11.0 (Feenstra, Inklaar, and Timmer 2015), CC BY 4.0"
PENN10 = "Penn World Table 10.0 (Feenstra, Inklaar, and Timmer 2015), CC BY 4.0"
OECD = "OECD, Members and partners"
WORLD_BANK = "World Bank, World Development Indicators, broad money growth and inflation of consumer prices, 1990 to 2025, CC BY 4.0"
UNITED_STATES = "U.S. Bureau of Economic Analysis (real GDP), Congressional Budget Office (potential GDP and natural rate), and Bureau of Labor Statistics (prices and unemployment), 1929 to 2025, via FRED"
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
        "actual and potential GDP, short-run output, inflation, and unemployment in the United States, by year, 1929 to 2025 (Chapter 9)",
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
}
COLUMNS: dict[str, dict[str, str]] = {  # what stands in each column
    "production": {"income": "GDP per person, United States = 1", "capital": "capital per person, United States = 1", "productivity": "total factor productivity, United States = 1"},
    "money growth": {"money_growth": "percent a year, simple average", "inflation": "percent a year, simple average"},
    "united states": {
        "gdp": "trillions of US dollars of 2022", "potential_gdp": "trillions of US dollars of 2022", "short_run_output": "percent of potential GDP", "inflation": "percent",
        "change_of_inflation": "percentage points", "unemployment": "percent of the labor force", "natural_unemployment": "percent of the labor force",
    },
    "growth": {"gdp_per_person": "US dollars of 2021", "investment_rate": "percent of GDP"},
    "capital output": {"investment_rate": "percent of GDP, average since 1990", "capital_output": "capital in years of GDP"},
    "accounting": {
        "gdp": "millions of US dollars of 2021, national prices", "capital": "millions of US dollars of 2021, national prices", "workers": "millions of people",
        "hours": "hours of work a year for each worker", "human_capital": "index", "output": "millions of US dollars of 2021, chained PPPs",
        "output_now": "millions of US dollars of 2021, current PPPs", "capital_now": "millions of US dollars of 2021, current PPPs",
    },  # fmt: skip
    "catching up": {"gdp_per_person": "US dollars of 2017"},
    "oecd": {"joined": "year", "in_figure": "True for the 24 countries of Figure 5.8"},
}  # fmt: skip


def data(name: str | None = None) -> pd.DataFrame:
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

    The source of a table is in `.attrs["source"]`.
    """
    if name is None:
        what = [words for words, _, _ in TABLES.values()]
        return pd.DataFrame({"table": TABLES.keys(), "what it holds": what}).set_index("table")
    from pymacro102._words import suggest

    if name not in TABLES:
        raise ValueError(f"There is no table {name!r}.{suggest(name, list(TABLES))} You can load: {', '.join(TABLES)}.")
    words, source, load = TABLES[name]
    table = load().copy()
    table.attrs |= {"title": words, "columns": COLUMNS.get(name, {})}
    table.attrs["source"] = source
    return table


def _plain(name: str) -> str:
    """The Gambia becomes gambia, and Côte d'Ivoire becomes cote d'ivoire."""
    letters = unicodedata.normalize("NFKD", name.strip().lower().replace("\u2019", "'"))
    return "".join(c for c in letters if not unicodedata.combining(c)).removeprefix("the ")


def look_up(name: object, table: str) -> str | None:
    """The name of a country in this table, from a name or from a code such as JPN, or None."""
    every = data(table).drop_duplicates("country")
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
        raise ValueError(f'There is no country {name!r} in this table.{suggest(str(name).strip(), list(data(table).country.unique()))} pm.data("{table}") lists all of them.')  # fmt: skip
    if one in LEFT_OUT:
        raise ValueError(f"{one} is left out, because {LEFT_OUT[one]}.")
    if one not in names:
        raise ValueError(f"The table has no complete data for {the(one)}{why}, so this graph leaves it out.")
    return one
