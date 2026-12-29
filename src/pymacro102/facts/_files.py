"""The files behind the facts of the book.

Every topic reads the same file as the figure of the book. The library has a copy of a file when the terms of its source allow one.
The other files stay in the public data folder of the book, and a function reads them from there, so it needs internet.
"""

from __future__ import annotations

import gzip
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from functools import cache
from importlib.resources import files
from io import BytesIO
from urllib.error import URLError
from urllib.request import urlopen

import pandas as pd

from pymacro102 import _data

FOLDER = "https://raw.githubusercontent.com/quarcs-lab/macro102-site/main/data/"
NAMES = {"Korea": "South Korea", "Slovak Republic": "Slovakia", "U.S.": "United States", "S. Korea": "South Korea", "U.K.": "United Kingdom", "UK": "United Kingdom", "USA": "United States"}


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
    plus: File | None = None  # its rows join the ones of this file: Bolivia beside the countries of the OECD
    note: str = ""  # what a reader has to know about these numbers, but not about the ones of the other files of a topic
    unit: str = ""  # when it is another unit than the one of the topic: 2020 = 100
    kind: str = ""  # and then perhaps another kind: index
    library: bool = False  # a table that the library already has for its models, and not a file of the book

    def names(self) -> list[str]:
        """The countries of this file, without reading a file about one country."""
        if self.plus and self.country:
            return [self.country, *self.plus.names()]
        return [self.country] if self.country else list(self.wide.values()) if self.wide else list(self.table().country.unique())

    def table(self) -> pd.DataFrame:
        """Tidy: country, time (a year, or the first day of a month, quarter, or week), and the variables."""
        return _shaped(self)

    @property
    def said(self) -> str:
        mine = self.source if self.kept else f"{self.source}, read from the data folder of the book"
        return "; ".join(dict.fromkeys([self.plus.said, mine])) if self.plus else mine

    @property
    def notes(self) -> str:
        a, b = self.plus.note if self.plus else "", self.note
        return f"{a} {b.replace(a, '')}".replace("  ", " ").strip() if a and a in b else " ".join(i for i in (a, b) if i)


@cache
def _shaped(f: File) -> pd.DataFrame:
    t = (_data._file(f.path) if f.library else raw(f.path, f.kept)).copy()
    if f.shape:
        t = f.shape(t)
    time = next((c for c in ("time", "date", "year") if c in t), None)
    if time == "date":
        t["time"] = pd.to_datetime(t["date"])
    elif time == "year":
        t["time"] = t["year"].astype(int)
    if f.wide:
        t = t.melt("time", list(f.wide), "country", f.columns[""]).assign(country=lambda d: d.country.map(f.wide))
    else:
        t = t.rename(columns=f.columns)
        if f.country:
            t["country"] = f.country
        t = t[["country", *(["time"] if time else []), *f.columns.values()]]
    known = {i: _name(i) for i in t.country.unique()}
    t["country"] = t.country.map(known)
    t = t.dropna(subset=list(f.columns.values()), how="all")
    if f.plus:
        t = pd.concat([f.plus.table().query("country not in @t.country.unique()"), t])
    return t.reset_index(drop=True)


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


def bolivia(chapter: str, series: dict[str, str], source: str, kept: bool = False) -> File:
    """Bolivia has a file of its own in many chapters, with a column series. All series of one File need the same rhythm: years, quarters, or months."""

    def shape(t: pd.DataFrame) -> pd.DataFrame:
        w = t[t.series.isin(series)].pivot(index="date", columns="series", values="value").reset_index()
        text = w["date"].astype(str)
        return w.assign(year=text.str[:4].astype(int)).drop(columns="date") if text.str.fullmatch(r"\d{4}(-01-01)?").all() else w

    return File(f"{chapter}/bolivia.csv", series, source, kept, "Bolivia", shape=shape)


def alone_and_with(alone: File, others: File) -> tuple[File, File]:
    """A file about one country, and the same file together with the one of many other countries."""
    return alone, replace(alone, plus=others)


__all__ = ["FOLDER", "File", "alone_and_with", "bolivia", "place", "raw"]
