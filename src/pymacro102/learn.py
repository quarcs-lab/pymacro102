"""The learning group: you type the numbers and the equations in normal mathematics.

    islandia = pm.learn.solow('''
        s = 0.4                 # investment rate
        d = 0.1                 # depreciation rate
        A = 1                   # productivity
        k0 = 2.7                # capital per person in year 0
        y = A k^(1/3)           # output per person
        Δk = s y - d k          # net investment
        k* = (s A / d)^(3/2)    # capital per person in the steady state
    ''')
    islandia.steps()            # each equation with its numbers
    islandia.plot()             # the graph of your own equations, with a slider for each number
    islandia.check()            # do you agree with pm.solow?
    islandia.python()           # the same calculation in Python

The function without `learn`, such as pm.solow(k0=2.7), gives the same results in one line.
"""

from __future__ import annotations

from collections.abc import Callable

from pymacro102 import _equations as eq
from pymacro102._draw import UNNAMED
from pymacro102._model import Model
from pymacro102.models import solow as _solow

__all__ = ["model", "solow"]


def __dir__() -> list[str]:
    return __all__  # a notebook suggests only these names


def model(text: str, name: str = UNNAMED) -> Model:
    """Your own model, with any letters.

    Each line is a number (A = 2), an equation (y = A k^(1/3)), or a letter to find (P = ?).
    The words after # say what a letter means. The graph gets a slider for each number.

    A name can have a small letter or a bar: g_k, r_bar. The equations show them as in the book.
    """
    return Model(text, name)


def _typed(kind: type[Model], text: str, name: str, fast: Callable) -> Model:
    """A model of the library, written by a student."""
    made = kind(text, name)
    made.only_positive = False
    for i in (*made.parts, *made.limits, *made.positive):
        if i in made._numbers:
            made._number(i, made._numbers[i])

    def short_form(numbers: dict[str, float]) -> Model:
        return fast(name=name, **{kind.arguments.get(i, i): v for i, v in numbers.items() if i in kind.keywords})

    made._fast = short_form
    if len(made._lines) == len(made._numbers):
        raise eq.EquationError(f"The model has numbers but no equation yet. Add one, for example: {kind.example}")
    return made


def solow(text: str, name: str = "Islandia") -> Model:
    """The Solow growth model, typed by you.

    pm.learn.solow('''
        s = 0.4, d = 0.1, A = 1, k0 = 2.7
        y = A k^(1/3)
        Δk = s y - d k
    ''').plot()

    With population growth, add n = 0.02, and write Δk = s y - (n + d) k.
    More lines give more graphs. `.check()` compares each of them with pm.solow:

        k* = (s A / d)^(3/2)
        y* = (s / d)^(1/2) × A^(3/2)
        c* = (1 - s) × y*
    """
    return _typed(_solow.Solow, _solow.typed_text(text), name, _solow.solow)
