"""One door for all functions of `pm.facts`: the same words, the same mistakes, and the same help for the arguments that they share."""

from __future__ import annotations

import inspect
import re
from collections.abc import Callable
from difflib import get_close_matches
from functools import wraps

from pymacro102._facts import match, world
from pymacro102._groups import members
from pymacro102._words import suggest
from pymacro102.facts._ask import plain_year, year_of

YEARLY = ("Points", "PeopleByIncome", "Contributions", "Gaps", "Coverage", "Speed", "Dispersion", "IncomeGroups", "Periods", "HighInflation")  # answers whose numbers have no months, so June 2008 is 2008
ONE_EACH = (  # topics with points, and one number for each country: a name alone marks this country among the others
    "growth_and_income", "predicted_and_actual_income", "investment_and_capital", "investment_and_income", "institutions_and_income", "settler_mortality_and_institutions", "settler_mortality_and_income",
    "pandemic_deaths_and_lost_output", "population_by_income",
)  # fmt: skip
WORDS = {  # what students type for a topic, and the functions about it
    "gdp": ("real_output", "output_and_population", "income_per_person"), "gdp_per_capita": ("income_per_person", "output_per_worker"), "gdp_per_person": ("income_per_person", "output_per_worker"), "growth": ("income_per_person", "growth_and_income", "sources_of_growth"),
    "jobs": ("number_of_jobs", "employment_rate"), "wages": ("wages_and_education", "labor_share"), "prices": ("price_level", "inflation", "commodity_prices"), "cpi": ("price_level", "inflation"), "interest_rate": ("policy_interest_rate", "nominal_and_real_interest_rates", "government_bond_rates"),
    "exchange_rate": ("currency_value", "real_exchange_rate"), "exchange_rates": ("currency_value", "real_exchange_rate"), "trade": ("exports_and_imports", "trade_balance"), "debt": ("government_debt_ratio", "household_debt"), "money": ("money_growth", "money_growth_and_inflation"),
    "tfp": ("productivity", "productivity_and_income"), "stocks": ("share_prices", "share_prices_and_earnings"), "stock_prices": ("share_prices", "share_prices_and_earnings"), "inequality": ("top_income_share", "growth_by_income_group", "income_dispersion"), "output_gap": ("short_run_output", "actual_and_potential_output"),
    "phillips_curve": ("short_run_output_and_inflation",), "okun": ("short_run_output_and_unemployment",), "yield_curve": ("interest_rates_by_maturity",), "convergence": ("speed_of_convergence", "income_dispersion"), "investment": ("investment_rate", "investment_by_type"),
    "population": ("output_and_population", "population_by_income"), "unemployment": ("unemployment_rate", "unemployment_forecasts"), "oil": ("commodity_prices",), "government": ("government_spending", "government_revenue_and_spending"), "current_accounts": ("current_account",),
}  # fmt: skip
SAME = {"years": "year", "time": "year", "date": "year", "from": "start", "since": "start", "to": "end", "until": "end", "group": "countries", "region": "by", "groups": "by", "variable": "measure", "log": "form", "growth": "form", "names": "countries", "table": "data", "df": "data"}


def _shared(name: str, f: Callable, known: dict) -> list[str]:
    """One line of help for each argument that many functions share, in the words that fit this function."""
    points, bars = str(inspect.signature(f).return_annotation) in ("Points", "PeopleByIncome"), "year" in known
    lines = {}
    if "countries" in known:
        lines["countries"] = 'one name, a list such as ["Bolivia", "Japan"], a group such as "OECD", "South Asia", or "low income", or "all"'
    if "country" in known:
        lines["country"] = "one country. Alone, it is the same as its name in countries, and together with a group it is the marked one"
        if name in ONE_EACH:
            lines["country"] = "the country that the graph marks"
        elif points:
            lines["country"] = "one country. Alone, each of its years is one point, and together with a group it is the marked one"
    if "start" in known and "end" in known:
        lines["start, end"] = "the first and the last year, such as start=1990"
    if bars:
        lines["year"] = "one year for all countries, or an average of a period in round brackets, such as year=(2003, 2007)" if points else "bars for one year, for a list such as year=[2000, 2020], or for the average of a period in round brackets, such as year=(2003, 2007)"
    if "by" in known:
        lines["by"] = '"region" or "income" shows the median country of each group, and "decade" shows one number for ten years'
    told = f.__doc__ or ""
    return [f"{k}: {v}" for k, v in lines.items() if not re.search(rf"^\s*(\w+, )*{k.split(',')[0]}(, \w+)*:", told, re.M)]


def _told(name: str, f: Callable, known: dict) -> str:
    """The help of the function, and below it the lines about the shared arguments."""
    doc = inspect.cleandoc(f.__doc__ or "")
    lines = _shared(name, f, known)
    return doc + ("\n\n" + "\n".join(lines) if lines else "") + "\n"


def _fitting(message: str, known: dict) -> str:
    """The same message without a sentence that gives advice about an argument that this function does not have."""
    parts = re.split(r"(?<=[.?]) (?=[A-Z])", message)

    def works(i: str) -> bool:
        return "pm." in i or not (set(re.findall(r"\b(countries|country|start|end|year|form|by|measure|average)=", i)) - set(known))

    good = [i for i in parts if works(i)]
    return " ".join(good) if good else message


def door(f: Callable, points: bool) -> Callable:
    """The function as a student calls it. It keeps its name, its arguments, and its help."""
    signature, name = inspect.signature(f), f.__name__
    yearly = str(signature.return_annotation) in YEARLY
    known = signature.parameters
    first = next(iter(known))

    @wraps(f)
    def call(*args, **more):
        if len(args) > 1:
            if first == "countries" and all(isinstance(i, str) for i in args):
                raise TypeError(f"Several countries need square brackets: pm.facts.{name}([{', '.join(repr(i) for i in args)}]).")
            raise TypeError(f"Only {first} stands without its name. Write the name of every other argument, such as pm.facts.{name}({args[0]!r}, {'start=1990' if 'start' in known else list(known)[-1] + '=...'}).")
        if gone := next((i for i in more if i not in known), None):
            hint = f" Did you mean {SAME[gone]!r}?" if SAME.get(gone) in known else suggest(gone, known)
            hint = " This topic has only one measure." if gone == "measure" else hint
            raise TypeError(f"pm.facts.{name}() has no argument {gone!r}.{hint} It has: {', '.join(known)}.")
        if args and first in more:
            raise TypeError(f"Write {first} only once.")
        typed = dict(zip(known, args, strict=False)) | more
        for i in ("start", "end", "year"):
            if i in typed:
                typed[i] = plain_year(typed[i]) if i == "year" or not yearly or not isinstance(typed[i], str) else year_of(i, typed[i], i == "end")
        if "form" in typed and typed["form"] is None:
            typed["form"] = known["form"].default
        one = typed.get("country")
        if isinstance(one, (list, tuple)) and "countries" in known:
            if len(one) != 1:
                raise ValueError(f"country is one name. Several countries go first, without a name: pm.facts.{name}({list(one)!r}).")
            typed["country"] = one[0]
        if points and "country" in known and typed.get("country") is None and typed.get("data") is None:  # one name alone is one country, with or without country=
            many = typed.get("countries")
            alone = many[0] if isinstance(many, (list, tuple)) and len(many) == 1 else many
            if isinstance(alone, str) and (members(alone) is None or match(alone, world())):
                typed |= {"countries": None, "country": alone}
        try:
            return f(**typed)
        except ValueError as wrong:
            told = _fitting(str(wrong), known)
            if told == str(wrong):
                raise
            raise ValueError(told) from None

    call.__doc__ = _told(name, f, dict(known))
    call.__module__ = "pymacro102.facts"  # so that it can be found again under this name
    call.__qualname__ = name
    return call


def no_such_topic(word: str, names: list[str]) -> str:
    """pm.facts.gdp does not exist, and these functions are about it."""
    plain = word.lower()
    near = [i for i in WORDS.get(plain, ()) if i in names] or get_close_matches(plain, names, 1, 0.85)
    if not near and len(plain) > 2:
        near = [i for i in names if plain.rstrip("s") in i.split("_") or plain in i][:3]
    near = near or get_close_matches(plain, names, 1)
    hint = f" Try {', '.join(f'pm.facts.{i}()' for i in near[:-1])}{' or ' if len(near) > 1 else ''}pm.facts.{near[-1]}()." if near else ""
    return f"There is no topic {word!r} in pm.facts.{hint} This page has all topics: https://quarcs-lab.github.io/pymacro102/facts/"


__all__ = ["door", "no_such_topic"]
