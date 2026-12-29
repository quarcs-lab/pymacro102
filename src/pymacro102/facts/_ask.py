"""What a student types in a function of `pm.facts`: countries, years, and the form of the numbers."""

from __future__ import annotations

import re
from dataclasses import dataclass, field, replace

import numpy as np
import pandas as pd

from pymacro102._facts import find, listed, match, world
from pymacro102._groups import group_names, members
from pymacro102._words import capital, suggest, the
from pymacro102.facts._files import File

FORMS = {  # what the student types, and what it is
    "level": "the numbers themselves", "growth": "growth in percent a year", "log": "a ratio scale, where equal distances are equal changes in percent. The table has natural logarithms",
    "index": "the first year is 100", "relative": "the United States is 100 in each year", "change": "the change from one year to the next",
}  # fmt: skip
FITS = {"amount": ("level", "growth", "log", "index", "relative"), "index": ("level", "growth", "log", "index"), "ratio": ("level", "change", "log", "index"), "rate": ("level", "change")}
WHY_NOT = {
    ("rate", "growth"): "{what} is already a percentage, and the growth of a percentage is easy to misread. Its change in percentage points is clear",
    ("rate", "log"): "{what} is a percentage. It can come close to zero or below, and there a logarithm is no help",
    ("rate", "index"): "{what} is a percentage and can be zero, so it is no good base for an index",
    ("rate", "relative"): "{what} can be zero in the United States, so a ratio has no clear meaning",
    ("amount", "change"): "a change in {unit} grows with the size of the economy. Growth in percent compares countries and years",
    ("index", "change"): "an index has no unit of its own, so its change has no clear size. Growth in percent does",
    ("index", "relative"): "{what} is an index with its own base in each country, so its level does not compare countries",
    ("ratio", "growth"): "{what} is a ratio already. Its change is easier to read than its growth",
    ("ratio", "relative"): "{what} is a ratio already, so compare its level",
}  # fmt: skip
INSTEAD = {("rate", "growth"): "change", ("amount", "change"): "growth", ("index", "change"): "growth", ("index", "relative"): "index", ("ratio", "growth"): "change"}
WORDS_OF_FORM = {"levels": "level", "growth rate": "growth", "growth rates": "growth", "logs": "log", "logarithm": "log", "logarithms": "log", "ratio": "log", "ratio scale": "log", "indexes": "index", "changes": "change", "relative to the united states": "relative"}
BY = ("region", "income", "decade")
MOST = 0.8  # a file with so many members of a group is good enough, but every country that has a name in the call has to be there


@dataclass(frozen=True)
class What:
    """A variable of a topic."""

    column: str
    name: str  # inside a sentence: income per person
    unit: str  # percent of GDP
    files: tuple[File, ...]  # the first one is the file of the figure in the book, and the others have more countries
    kind: str = "rate"  # amount, index, ratio, or rate: it says which forms make sense
    money: bool = False
    note: str = ""  # what a reader has to know about the measure
    label: str = ""  # beside other variables in one graph: exports

    @property
    def short(self) -> str:
        return self.label or self.name


@dataclass
class Who:
    """The countries of one call."""

    names: list[str]
    words: str = ""  # of a group: members of the OECD
    marked: str | None = None
    asked: list[str] = field(default_factory=list)  # each one was typed by its name
    added: bool = False  # the marked country is no member of the group


def who(country: str | None, countries: object, usual: list[str], table: pd.DataFrame) -> Who:
    here = {str(i).lower(): i for i in table.country.unique()}

    def one(name: object) -> str:
        """A name of this table, such as "Euro area", or of the library, such as "USA"."""
        return here[name.lower()] if isinstance(name, str) and name.lower() in here else find(name, world())

    if countries is None:
        names = [one(country)] if country is not None else list(usual)
        return Who(names, marked=names[0] if country is not None else None, asked=names)
    marked = None if country is None else one(country)
    if isinstance(countries, str):
        if countries.lower() not in here and (found := members(countries)) is not None:
            names, text = found
            return Who(list(dict.fromkeys([*names, *([marked] if marked else [])])), text, marked, [marked] if marked else [], marked is not None and marked not in names)
        if countries.lower() not in here and match(countries, world()) is None:
            raise ValueError(f"There is no country and no group {countries!r}.{suggest(countries, [*group_names(), *world().country.unique()])} The groups are: {', '.join(group_names())}.")
        countries = [countries]
    try:
        typed = list(countries)
    except TypeError:
        raise ValueError(f'countries needs a name, a group, or a list, such as ["Bolivia", "Japan"], and not {countries!r}.') from None
    if not typed:
        raise ValueError('Your list of countries is empty. Write at least one name, such as ["Bolivia"].')
    names, asked = [], []
    for i in typed:
        inside = members(i) if isinstance(i, str) and i.lower() not in here and match(i, world()) is None else None
        if inside:
            names += inside[0]
        else:
            names.append(one(i))
            asked.append(names[-1])
    return Who(list(dict.fromkeys([*names, *([marked] if marked else [])])), "", marked, [*asked, *([marked] if marked else [])])


def choose(what: What, country: object, countries: object, start: object = None, end: object = None, columns: tuple[str, ...] = ()) -> File:
    """The first file that has all countries of the call from its first year on, and otherwise the one that has most of them.

    columns: other variables that the file needs too. A start such as "2008-06" asks for months or quarters."""
    files = [f for f in what.files if set(columns) <= set(f.columns.values())] or list(what.files)
    if countries is None and country is None:
        return files[0]
    typed = [] if countries is None else [countries] if isinstance(countries, str) else list(countries) if isinstance(countries, (list, tuple, set)) else []
    typed += [country] if country is not None else []
    wanted, named = [], set()
    for i in typed:
        if isinstance(i, str):
            group = members(i) if match(i, world()) is None else None
            wanted += [k.lower() for k in (group[0] if group else [match(i, world()) or i])]
            named |= set() if group else {wanted[-1]}
    months = any(isinstance(i, str) and not re.fullmatch(r"\s*\d{4}\s*", i) for i in (start, end))
    best, most, full = files[0], -1, None
    for f in files:
        names = {i.lower() for i in f.names()}
        have = sum(i in names for i in wanted)
        if named <= names and have >= MOST * len(wanted):
            if _reaches(f, what.column, wanted, start, months):
                return f
            full = full or f
        if have > most:
            best, most = f, have
    return full or best


def _reaches(f: File, column: str, wanted: list[str], start: object, months: bool) -> bool:
    """Do the numbers of these countries begin early enough? And are they as fine as the student asks for?"""
    if start is None:
        return True
    t = f.table()
    dated = isinstance(t.time.iloc[0], pd.Timestamp)
    if months and not dated:
        return False
    first = t[t.country.str.lower().isin(wanted)].dropna(subset=[column]).groupby("country").time.min()
    year = time_of("start", start).year if isinstance(start, str) else start
    return not isinstance(year, (int, np.integer)) or bool(((first.dt.year if dated else first) <= year).all())


def in_file(what: What, f: File | None) -> What:
    """The variable with the unit of the file that it comes from."""
    if f is None or not (f.unit or f.kind):
        return what
    kind = f.kind or what.kind
    return replace(what, unit=f.unit or what.unit, kind=kind, money=what.money and kind == "amount")


Time = int | pd.Timestamp


def time_of(name: str, v: object, last: bool = False) -> pd.Timestamp | None:
    """1990, "2008-06", or "2008 Q2". A year alone means its first month as a start, and its last day as an end."""
    if v is None:
        return None
    if isinstance(v, (int, np.integer)) and not isinstance(v, bool):
        return pd.Timestamp(f"{v}-12-31" if last else f"{v}-01-01") if 1678 <= v <= 2261 else pd.Timestamp("1678-01-01" if v < 1678 else "2261-12-31")
    if isinstance(v, str):
        text = v.strip().upper()
        if found := re.fullmatch(r"(\d{4})[- ]?Q([1-4])", text):
            p = pd.Period(f"{found[1]}Q{found[2]}", "Q")
        elif re.fullmatch(r"\d{4}-\d{1,2}", text):
            p = pd.Period(text, "M")
        elif re.fullmatch(r"\d{4}", text):
            p = pd.Period(text, "Y")
        elif re.fullmatch(r"\d{4}-\d{1,2}-\d{1,2}", text):
            p = pd.Period(text, "D")
        else:
            p = None
        if p is not None:
            return (p.end_time if last else p.start_time).normalize()
    raise ValueError(f'{name} is a year, such as {name}=1990, or a month, such as {name}="2008-06", and not {v!r}.')


def when(start: object, end: object) -> None:
    a, b = time_of("start", start), time_of("end", end, True)
    small = isinstance(start, (int, np.integer)) and isinstance(end, (int, np.integer))
    if start is not None and end is not None and (start >= end if small else a >= b):
        raise ValueError(f"start={start!r} needs to be earlier than end={end!r}. For one year, write year={end!r}.")


def years_of(typed: object) -> list[tuple[int, int]]:
    """year=2019 is one year, year=[2007, 2019] are two, and year=(2003, 2007) is the average of a period. A list can have both."""

    def whole(v: object) -> bool:
        return isinstance(v, (int, np.integer)) and not isinstance(v, bool)

    if whole(typed):
        return [(int(typed), int(typed))]
    if isinstance(typed, tuple) and len(typed) == 2 and all(whole(v) for v in typed):
        if typed[0] >= typed[1]:
            raise ValueError(f"A period begins with its earlier year: year=({min(typed)}, {max(typed)}).")
        return [(int(typed[0]), int(typed[1]))]
    if isinstance(typed, (list, range)) and len(typed):
        return [k for v in typed for k in years_of(v)]
    raise ValueError(f"year is one year, such as year=2019, a list, such as year=[2007, 2019], or a period in round brackets for its average, such as year=(2003, 2007). It is not {typed!r}.")


def form_of(typed: object, what: What) -> str:
    word = " ".join(str(typed).lower().replace("_", " ").split())
    word = WORDS_OF_FORM.get(word, word)
    if word not in FORMS:
        raise ValueError(f"There is no form {typed!r}.{suggest(word, FITS[what.kind])} Here you can choose: {', '.join(FITS[what.kind])}.")
    if word not in FITS[what.kind]:
        raise ValueError(f'{capital(WHY_NOT[what.kind, word].format(what=what.name, unit=what.unit.split(",")[0]))}. Try form="{INSTEAD.get((what.kind, word), "level")}".')
    return word


def by_of(typed: object) -> str | None:
    if typed is None:
        return None
    word = str(typed).lower().replace("_", " ").removesuffix(" group").removesuffix("s")
    if word not in BY:
        raise ValueError(f'by is "region", "income", or "decade", and not {typed!r}.')
    return word


def without(names: list[str]) -> str:
    return f"Without data: {listed([the(i) for i in names[:8]])}{f', and {len(names) - 8} more' if len(names) > 8 else ''}." if names else ""


__all__ = ["BY", "FITS", "FORMS", "What", "Who", "by_of", "choose", "form_of", "in_file", "time_of", "when", "who", "without", "years_of"]
