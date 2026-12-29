"""The files behind the facts of the book.

Every topic reads the same file as the figure of the book. The library has a copy of a file when the terms of its source allow one.
The other files stay in the public data folder of the book, and a function reads them from there, so it needs internet.
"""

from __future__ import annotations

import gzip
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import cache
from importlib.resources import files
from io import BytesIO
from urllib.error import URLError
from urllib.request import urlopen

import pandas as pd

from pymacro102 import _data
from pymacro102._facts import world

FOLDER = "https://raw.githubusercontent.com/quarcs-lab/macro102-site/main/data/"
NAMES = {"U.S.": "United States", "S. Korea": "South Korea", "U.K.": "United Kingdom", "UK": "United Kingdom", "USA": "United States"}


@dataclass(frozen=True, eq=False)
class File:
    """One file of the data folder of the book, and how the library reads it."""

    path: str  # ch10/fig10-2.csv
    columns: dict[str, str]  # a column of the file, and its name here
    source: str  # who made the numbers
    kept: bool = True  # the library has a copy
    country: str | None = None  # the whole file is about one country
    wide: dict[str, str] = field(default_factory=dict)  # a column for each country: the column, and the country. columns then has one entry, "": the name of the variable
    shape: Callable[[pd.DataFrame], pd.DataFrame] | None = None  # what has to happen to the file first
    note: str = ""  # what is special in this file: another definition, or a stand-in

    def names(self) -> list[str]:
        """The countries of this file, without reading a file about one country."""
        return [self.country] if self.country else list(self.wide.values()) if self.wide else list(self.table().country.unique())

    def table(self) -> pd.DataFrame:
        """Tidy: country, time (a year, or the first day of a month, quarter, or week), and the variables."""
        return _shaped(self)

    @property
    def said(self) -> str:
        return self.source if self.kept else f"{self.source}, read from the data folder of the book"


@dataclass(frozen=True, eq=False)
class Library:
    """The table of the library for all countries, pm.data("countries"), for a topic whose file has only a few of them."""

    columns: dict[str, str]  # a column of the library, and its name here
    source: str
    note: str = ""
    kept = True
    country = None

    def table(self) -> pd.DataFrame:
        t = world()[["country", "year", *self.columns]].rename(columns={"year": "time"} | self.columns)
        return t.dropna(subset=list(self.columns.values()), how="all").reset_index(drop=True)

    def names(self) -> list[str]:
        return list(self.table().country.unique())

    @property
    def said(self) -> str:
        return self.source


@dataclass(frozen=True, eq=False)
class Joined:
    """Two files with the same measure and different countries, such as the members of the OECD, and Bolivia. They need the same rhythm."""

    first: File
    second: File
    country = None

    @property
    def kept(self) -> bool:
        return self.first.kept and self.second.kept

    @property
    def note(self) -> str:
        return " ".join(dict.fromkeys(i for i in (self.first.note, self.second.note) if i))

    @property
    def said(self) -> str:
        return f"{self.first.said}; {self.second.said}"

    def names(self) -> list[str]:
        return list(dict.fromkeys([*self.first.names(), *self.second.names()]))

    def table(self) -> pd.DataFrame:
        a, b = self.first.table(), self.second.table()
        return pd.concat([a, b[~b.country.isin(set(a.country))]], ignore_index=True)


@cache
def _shaped(f: File) -> pd.DataFrame:
    t = raw(f.path, f.kept).copy()
    if f.shape:
        t = f.shape(t)
    if (code := next((c for c in ("iso3", "ccode") if c in t), None)) and "country" in t:  # a code says more than one of the many names of a country
        g = _data._file("groups.csv").set_index("code").country
        t = t.assign(country=t[code].map(g).fillna(t.country))
    time = next((c for c in ("time", "date", "year") if c in t), None)
    if time == "date":
        t["time"] = pd.to_datetime(t["date"])
    elif time == "year":
        t["time"] = t["year"].astype(int)
    t = by_code(t)
    if f.wide:
        t = t.melt("time", list(f.wide), "country", f.columns[""]).assign(country=lambda d: d.country.map(f.wide))
    else:
        t = t.rename(columns=f.columns)
        if f.country:
            t["country"] = f.country
        t = t[["country", *(["time"] if time else []), *f.columns.values()]]
    known = {i: _name(i) for i in t.country.unique()}
    t["country"] = t.country.map(known)
    return t.dropna(subset=list(f.columns.values()), how="all").reset_index(drop=True)


def by_code(t: pd.DataFrame) -> pd.DataFrame:
    """The names of countries from their codes, because a file can write Bolivia (Plurinational State of)."""
    if not {"iso3", "country"} <= set(t.columns):
        return t
    return t.assign(country=t.iso3.map(_data._file("groups.csv").set_index("code").country).fillna(t.country))


def _name(country: str) -> str:
    """The same name as in the other tables of the library: Turkiye and Turkey are one country."""
    country = NAMES.get(country, country)
    return _data.match(country, _data._file("groups.csv")) or country


def place(path: str) -> str:
    return path.replace("/", "_") + ".gz"


@cache
def raw(path: str, kept: bool = True) -> pd.DataFrame:
    """The file as it is."""
    if kept:
        return pd.read_csv(BytesIO(gzip.decompress((files("pymacro102") / "datasets" / "book" / place(path)).read_bytes())))
    try:
        with urlopen(FOLDER + path, timeout=30) as answer:
            return pd.read_csv(BytesIO(answer.read()))
    except (URLError, TimeoutError, OSError) as wrong:
        raise ConnectionError(f"These numbers are not part of pymacro102, because their owner does not allow a copy, or does not say so. They are read from the public data folder of the book, and that did not work now ({wrong}). Check your internet connection, and try again.") from None


def bolivia(chapter: str, series: dict[str, str], source: str, kept: bool = False, note: str = "") -> File:
    """Bolivia has a file of its own in many chapters, with a column series. All series of one File need the same rhythm: years, quarters, or months."""

    def shape(t: pd.DataFrame) -> pd.DataFrame:
        w = t[t.series.isin(series)].pivot(index="date", columns="series", values="value").reset_index()
        text = w["date"].astype(str)
        return w.assign(year=text.str[:4].astype(int)).drop(columns="date") if text.str.fullmatch(r"\d{4}(-01-01)?").all() else w

    return File(f"{chapter}/bolivia.csv", series, source, kept, "Bolivia", shape=shape, note=note)


__all__ = ["FOLDER", "File", "Joined", "Library", "bolivia", "place", "raw"]
