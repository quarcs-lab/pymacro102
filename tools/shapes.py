"""The forms of the words for the website and the notebooks, and `say`, which puts the numbers of the library into them."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

import pymacro102 as pm
from pymacro102._words import show


@dataclass
class Chapter:
    number: str
    title: str
    question: str
    words: str  # one or two sentences for the card
    notebook: str
    models: list[str]
    book: str  # the page of the chapter


@dataclass
class Page:
    title: str
    question: str
    idea: str
    graphs: list[tuple[str, str, str]]  # a heading, a few words, and the code
    real: list[tuple[str, str, str]] = field(default_factory=list)
    figures: list[tuple[str, str, str]] = field(default_factory=list)  # a figure of the book, its words, and the code


@dataclass
class TrueData:
    """A model with the numbers of a real country: the section "With true data"."""

    call: str  # one line that makes the model and gives it a short name: bolivia = pm.solow(country="Bolivia")
    sets: str  # what the data set, from where, and what stays from the book
    graphs: list[tuple[str, str, str]]  # a heading, a few words, and the code. The first model keeps its name in all of them
    own: str = ""  # the table of a student, with its units as comments, and the call
    own_words: str = ""
    care: str = ""  # what the data cannot say

    @property
    def name(self) -> str:
        return self.call.split(" = ")[0]


@dataclass
class Study:
    """A function for data analysis, without equations: its page on the website and its notebook."""

    title: str
    question: str
    idea: str
    call: str  # the first example
    graphs: list[tuple[str, str, str]]  # a heading, what to look at, and the code
    own: str = ""  # an example with a table of the student
    own_words: str = ""
    care: tuple[str, ...] = ()  # what the data cannot say
    yours: str = ""  # a small task for the student
    from_library: bool = True  # False when all numbers come from the student, and none from the data of the library


@dataclass
class Try:
    """One change of a model: say first what you expect, and then look."""

    written: str  # the call with its usual numbers written out, for a student who wants to change them
    change: str
    ask: str
    answer: str
    start: str = ""  # numbers of the economy before the change, when they are not the usual ones


@dataclass
class Learn:
    """A model that a student types, one change, and one line with a mistake."""

    text: str
    change: str
    ask: str
    answer: str
    wrong: str  # the wrong line
    mistake: str
    more: tuple[str, str, str] | None = None  # a second model with the same function: heading, words, and its lines


def after(model, letter: str, year: int) -> float:
    """A letter some years after the start."""
    return float(model.simulate(years=max(year, 1)).data[letter].loc[year])


def say(text: str, **names) -> str:
    """The number of a calculation in a sentence, so it always agrees with the library.

    ⟦new["y*"]⟧ gives three digits as in the graphs, and ⟦new["y*"] : 1⟧ gives one decimal.
    """

    def number(found: re.Match) -> str:
        source, _, digits = found[1].rpartition(" : ")
        value = float(eval(source or digits, {"pm": pm, "after": after, **names}))  # noqa: S307 (only the texts of this folder)
        return (f"{value:,.{int(digits)}f}" if source else show(value)).replace("-", "−")

    return re.sub(r"⟦(.+?)⟧", number, text)


def tried(name: str, one: Try) -> Try:
    old = eval(f"pm.{name}({one.start})", {"pm": pm})  # noqa: S307
    new = eval(f"old.change({one.change})", {"old": old, "pm": pm})  # noqa: S307
    one.ask, one.answer = (say(i, old=old, new=new) for i in (one.ask, one.answer))
    return one


def learned(name: str, one: Learn) -> Learn:
    old = getattr(pm.learn, name)(one.text)
    one.answer = say(one.answer, old=old, new=old.change(one.change))
    return one
