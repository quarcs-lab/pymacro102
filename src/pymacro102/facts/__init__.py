"""The facts of the book: each function draws one topic with true data, and its arguments choose the data.

pm.facts.inflation()                                      the figure of the book
pm.facts.inflation(["Bolivia", "Japan"], start=1990)      other countries, other years

All functions share the same words, in the same order. The first argument has the countries: a name, a list, a group such as "OECD", or "all".
country= follows or marks one country, start=, end=, and year= choose the years, form= is the form of the numbers, and by= makes groups or decades.
"""

from inspect import signature

from pymacro102.facts import abroad, assets, capital, external, government, growth, households, prices, shortrun, work
from pymacro102.facts._call import door, no_such_topic
from pymacro102.facts.abroad import *  # noqa: F403
from pymacro102.facts.assets import *  # noqa: F403
from pymacro102.facts.capital import *  # noqa: F403
from pymacro102.facts.external import *  # noqa: F403
from pymacro102.facts.government import *  # noqa: F403
from pymacro102.facts.growth import *  # noqa: F403
from pymacro102.facts.households import *  # noqa: F403
from pymacro102.facts.prices import *  # noqa: F403
from pymacro102.facts.shortrun import *  # noqa: F403
from pymacro102.facts.work import *  # noqa: F403

TOPICS = {  # the order of the documentation
    "Income and growth": [*growth.__all__, *capital.__all__], "Work and wages": work.__all__, "Prices and money": prices.__all__, "Interest rates and assets": assets.__all__, "Output in the short run": shortrun.__all__,
    "Households and firms": households.__all__, "Government": government.__all__, "The world economy": [*abroad.__all__, *external.__all__],
}  # fmt: skip
__all__ = [name for names in TOPICS.values() for name in names]

for _name in __all__:  # each function gets the help for the shared arguments, and one way to say what is wrong
    globals()[_name] = door(globals()[_name], str(signature(globals()[_name]).return_annotation) in ("Points", "PeopleByIncome"))
del _name
del growth, capital, prices, assets, external, government  # noqa: F821  modules, and not topics: pm.facts.growth() then gets a hint


def __dir__() -> list[str]:
    return sorted(__all__)


def __getattr__(word: str):
    if word.startswith("_"):
        raise AttributeError(word)
    raise AttributeError(no_such_topic(word, __all__))
