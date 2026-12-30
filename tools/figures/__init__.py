"""The data figures of the book, and the call that draws each one. This is the only place with the numbers of the figures.

When the book gets a new number, change it here: the gallery of the website and the tests read this list.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from importlib import import_module

PARTS = ("growth", "capital", "work", "prices", "assets", "shortrun", "households", "government", "abroad", "external")


@dataclass(frozen=True)
class Figure:
    number: str  # 8.1, or F.6
    call: str  # pm.facts.inflation()
    shows: str  # what the picture shows, in a few words
    file: str = ""  # of the data folder of the book, for the test
    columns: dict[str, str] = field(default_factory=dict)  # a column of this file, and the column of .data with the same numbers
    index: str = ""  # the column of the file that has the rows of .data. Without it: year, date, or country
    scale: float | dict[str, float] = 1  # the numbers of the book times this are the numbers here: 100 for a share that is in percent here. A dict has one for each column of the file
    more: bool = False  # the library has these points and more
    without: tuple[str, ...] = ()  # rows of the book that the library leaves out on purpose
    near: float = 0.006  # the largest difference, as a share of the usual size of the numbers
    scale: float = 1  # 100, when the file has 0.66 and the library 66 percent
    differs: str = ""  # where the library differs from the book on purpose, for the reader


MORE = {  # figures of the library that belong to a chapter, and that the book does not have
    "20": [
        Figure("", 'pm.facts.big_mac_index(["Switzerland", "Japan", "Brazil", "United Kingdom"])', "the Big Mac index of four currencies against the dollar, since 2000"),
        Figure("", 'pm.facts.big_mac_index(["Switzerland", "Japan", "Brazil", "United Kingdom"], measure="adjusted")', "the Big Mac index, adjusted for GDP per person"),
    ],
}


def figures() -> list[Figure]:
    found = [f for part in PARTS for f in import_module(f"figures.{part}").FIGURES]

    def place(f: Figure) -> tuple:
        chapter, _, n = f.number.partition(".")
        return (0, int(chapter), int(n)) if chapter.isdigit() else (1, ord(chapter[0]), int(n) if n.isdigit() else 99)

    return sorted(found, key=place)
