"""What a student types in a function of `pm.facts`: countries, years, and the form of the numbers."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from pymacro102._facts import find, listed, match, world
from pymacro102._groups import group_names, members
from pymacro102._words import capital, suggest, the
from pymacro102.facts._files import File, Joined, Library

FORMS = {  # what the student types, and what it is
    "level": "the numbers themselves", "growth": "growth in percent a year", "log": "a ratio scale, where equal distances are equal changes in percent. The table has natural logarithms",
    "index": "the first year is 100", "relative": "the United States is 100 in each year", "change": "the change from one year to the next",
}  # fmt: skip
FITS = {"amount": ("level", "growth", "log", "index", "relative"), "index": ("level", "growth", "log", "index"), "ratio": ("level", "change", "log", "index"), "rate": ("level", "change")}
WHY_NOT = {
    ("rate", "growth"): "these numbers ({what}) are percentages already, and the growth of a percentage is easy to misread. Their change in percentage points is clear",
    ("rate", "log"): "these numbers ({what}) are percentages. A percentage can be close to zero or below, and there a logarithm is no help",
    ("rate", "index"): "these numbers ({what}) are percentages. A percentage can be zero, so it is no good base for an index",
    ("rate", "relative"): "these numbers ({what}) are percentages. The one of the United States can be zero, so a ratio has no clear meaning",
    ("amount", "change"): "a change in {unit} grows with the size of the economy. Growth in percent compares countries and years",
    ("index", "change"): "an index has no unit of its own, so its change has no clear size. Growth in percent does",
    ("index", "relative"): "these numbers ({what}) are an index with its own base in each country, so the level does not compare countries",
    ("ratio", "growth"): "these numbers ({what}) are ratios already. Their change is easier to read than their growth",
    ("ratio", "relative"): "these numbers ({what}) are ratios already, so compare their level",
}  # fmt: skip
INSTEAD = {("rate", "growth"): "change", ("amount", "change"): "growth", ("index", "change"): "growth", ("index", "relative"): "index", ("ratio", "growth"): "change"}
WORDS_OF_FORM = {"levels": "level", "growth rate": "growth", "growth rates": "growth", "logs": "log", "logarithm": "log", "logarithms": "log", "ratio": "log", "ratio scale": "log", "indexes": "index", "changes": "change", "relative to the united states": "relative"}
BY = ("region", "income", "decade")


@dataclass(frozen=True)
class What:
    """A variable of a topic."""

    column: str
    name: str  # inside a sentence: income per person
    unit: str  # percent of GDP
    files: tuple[File | Joined | Library, ...]  # the first one is the file of the figure in the book, and the others have more countries
    kind: str = "rate"  # amount, index, ratio, or rate: it says which forms make sense
    money: bool = False
    note: str = ""  # what a reader has to know about the measure
    label: str = ""  # beside other variables in one graph: exports
    alone: dict[str, File] = field(default_factory=dict, hash=False)  # a country that has a better file of its own, when it is the only one
    about: dict[str, str] = field(default_factory=dict, hash=False)  # what a reader has to know about one country, when it is in the call
    after: str = ""  # after a number in this unit: " million"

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
        found = members(countries)  # "euro area" alone is the group, and in a list it is the whole area
        if found is not None and (countries.lower() not in here or sum(i.lower() in here for i in found[0]) >= 3):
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


def choose(what: What, country: object, countries: object, usual: list[str] | None = None, start: object = None) -> File | Joined | Library:
    """The file of the book when it has all countries of the call, and otherwise the one that has most of them.

    When the call wants earlier years than this file has, another file with the same countries can begin earlier."""
    if countries is None and country is None and (start is None or not usual):
        return what.files[0]
    typed = list(usual or []) if countries is None and country is None else [] if countries is None else [countries] if isinstance(countries, str) else list(countries) if isinstance(countries, (list, tuple, set)) else []
    typed += [country] if country is not None else []
    wanted: list[str] = []
    for i in typed:
        if isinstance(i, str):
            wanted += [k.lower() for k in (members(i)[0] if members(i) and match(i, world()) is None else [match(i, world()) or i])]
    if len(wanted) == 1 and (own := next((f for i, f in what.alone.items() if i.lower() == wanted[0]), None)):
        return own
    best, most, late = what.files[0], -1, None
    first = None if start is None else int(start) if isinstance(start, (int, np.integer)) else time_of("start", start).year
    for f in what.files:
        names = {i.lower() for i in f.names()}
        have = sum(i in names for i in wanted)
        if have == len(wanted):
            if first is None:
                return f
            begins = _begins(f, wanted, what.column)
            if begins <= first:
                return f
            if late is None or begins < late[0]:
                late = (begins, f)
        elif have > most:
            best, most = f, have
    return late[1] if late else best


def _begins(f: File | Joined | Library, wanted: list[str], column: str) -> int:
    t = f.table()
    t = t.dropna(subset=[column]) if column in t else t
    first = t.time[t.country.str.lower().isin(wanted)].min()
    return first.year if isinstance(first, pd.Timestamp) else int(first)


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


__all__ = ["BY", "FITS", "FORMS", "What", "Who", "by_of", "choose", "form_of", "time_of", "when", "who", "without", "years_of"]
