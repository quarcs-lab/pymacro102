"""pymacro102: the models of intermediate macroeconomics, to learn and to simulate.

The companion library of the book "Data Science and Macroeconomic Models" (Macro 102).

Learn: type the numbers and the equations in normal mathematics.

    import pymacro102 as pm

    islandia = pm.learn.solow('''
        s = 0.4, d = 0.1, A = 1, k0 = 2.7
        y = A k^(1/3)         # output per person
        Δk = s y - d k        # net investment
    ''')
    islandia.plot()           # the graph of your own equations

Simulate: get the same results in one line.

    pm.solow(k0=2.7).plot()

Begin with .plot(), the graph with sliders. .table() shows the exact numbers.
"""

from pymacro102 import learn
from pymacro102._look import save
from pymacro102._table import data, table
from pymacro102.models.solow import solow

__version__ = "0.1.0"
__all__ = ["data", "learn", "save", "solow", "table"]


def __getattr__(word: str):
    """Python asks here only for a name that the library does not have, such as pm.solwo."""
    if word.startswith("_"):
        raise AttributeError(f"module 'pymacro102' has no attribute {word!r}")
    from pymacro102._words import suggest

    known = " It has: " + ", ".join(__all__) + "."
    raise AttributeError(f"The library has no {word!r}." + (suggest(word, __all__) or known))


def __dir__() -> list[str]:
    return [*__all__, "__version__"]  # a notebook suggests only these names
