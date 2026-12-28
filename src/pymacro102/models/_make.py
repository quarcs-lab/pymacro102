"""What the models of the library share: how the short form writes a model, and which graphs a typed model gets."""

from __future__ import annotations

import re

from pymacro102 import _equations as eq
from pymacro102._draw import Drawing
from pymacro102._live import Graph
from pymacro102._model import Model, Result, _neighbors
from pymacro102._words import typed


def write(numbers: dict[str, float], equations: list[str]) -> str:
    return "\n".join([f"{i} = {typed(float(v))}" for i, v in numbers.items()] + equations)


def fast(kind, name: str, numbers: dict[str, float], equations: list[str] | None = None):
    """A model of the simulation group. Every number is checked first, with the words of the model."""

    class Rules:
        meaning, parts, limits, switches = kind.meaning, kind.parts, kind.limits, kind.switches
        positive = kind.positive
        whole = kind.whole
        only_positive = False

    checked = {i: kind._number(Rules, i, v) for i, v in numbers.items()}
    return kind(write(checked, equations or kind.rows), name)


def plus_and_minus(model, letter: str) -> tuple[str, str]:
    """What a line such as Δk = s y − d k adds, and what it takes away."""
    line = next((x for x in model._lines if x.name == letter), None)
    if line is None or not (isinstance(line.right, eq.Two) and line.right.sign == "-"):
        raise ValueError(f"This graph needs a line such as {model.example}.")
    return eq.text(line.right.left), eq.text(line.right.right)


def own_letters(kind, text: str) -> str:
    """The letters of the library in the text of a student: A0 = 2 is the start of A, and gpk is another name for g_pk."""
    for word, letter in getattr(kind, "also", {}).items():
        if not isinstance(text, str):
            return text
        if word.endswith("0"):  # in the equations, A is this number in every year
            text = re.sub(rf"(^|[,;\n])(\s*){word}(\s*=)", rf"\1\2{letter}\3", text)
        elif word.isascii():
            text = re.sub(rf"(?m)^[^#\n]*", lambda row: re.sub(rf"(?<!\w){word}(?![\w*])", letter, row[0]), text)  # noqa: B023, F541
    return text


class Book(Model):
    """A model of the book with ready graphs and ready words.

    The graphs and the steps are true only for the equations of the book. So a typed model gets them when its equations
    give the same results as the book, also with other numbers, and any other model gets the graph of its own equation.
    """

    optional: dict[str, object] = {}  # parameters that a model can leave out, and the value at which they change nothing

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        """The equations for these parameters. With more parameters, an equation can have more terms."""
        return cls.rows

    @classmethod
    def make(cls, name: str, **numbers: float | None):
        """The short form. A parameter that is None is not in the model."""
        given = {i: v for i, v in numbers.items() if v is not None}
        return fast(cls, name, given, cls.rows_of(set(given)))

    def _read(self, text: str) -> None:
        super()._read(text)
        self.rows = type(self).rows_of(set(self._numbers))

    # More parameters -----------------------------------------------------------------------------

    def _with(self, letters: set[str]):
        """The same economy with more parameters, at the values at which they change nothing."""
        new = {i: v(self) if callable(v) else v for i, v in self.optional.items() if i in letters and i not in self._numbers}
        if not new or not self._as_taught():
            return self
        numbers = self._numbers | new
        order = [i for i in (*self.keywords, *numbers) if i in numbers]
        made = type(self).make(self.name, **{i: numbers[i] for i in dict.fromkeys(order)})
        made.place, made.years = self.place, self.years
        if self._before is not None:
            made._before = self._before._with(letters)
        return made

    def change(self, *lines: str, name: str | None = None, **new):
        lines = tuple(own_letters(type(self), row) for row in lines)
        wants = {i for i in self._own_names(new) if i in self.optional}
        wants |= {eq.greek(row.partition("=")[0].strip()) for row in lines if isinstance(row, str)} & set(self.optional)
        if (more := self._with(wants)) is not self:
            return more.change(*lines, name=name, **new)
        return super().change(*lines, name=name, **new)

    change.__doc__ = Model.change.__doc__

    def _own_names(self, numbers: dict[str, object]) -> dict[str, object]:
        found = super()._own_names(numbers)
        words = {self.arguments.get(i, i): i for i in self.optional}
        return {words.get(i, i): v for i, v in found.items()}

    def predict(self, *lines: str, after: int | str | None = None, **numbers):
        more = self._with({i for i in self._own_names(numbers) if i in self.optional})
        return Model.predict(more, *lines, after=after, **numbers)

    predict.__doc__ = Model.predict.__doc__

    def compare(self, *others) -> Result:
        models = [self, *others]
        if all(type(m) is type(self) for m in models):
            every = set().union(*(m._numbers for m in models))
            models = [m._with(every) for m in models]
        return Model.compare(*models)

    compare.__doc__ = Model.compare.__doc__

    # Typed models --------------------------------------------------------------------------------

    def _library(self) -> Model | None:
        """The same economy as the library writes it, when the equations of the student give the same results."""
        if self._as_taught() or self._fast is None:
            return None
        before = self._before
        found = []
        for m in (self, before):
            if m is None:
                continue
            try:
                other = self._fast(m._numbers)
                near = [(m, other), *((n, self._fast(n._numbers)) for n in _neighbors(m, m.inputs)[:4])]
            except (ValueError, TypeError):
                return None
            for mine, theirs in near:
                shared = [i for i in mine._values if i in theirs._values and i not in mine._numbers]
                if not shared or any(abs(mine._values[i] - theirs._values[i]) > 1e-6 * max(1, abs(theirs._values[i])) for i in shared):
                    return None
            other.name, other.place, other.years, other._two = m.name, m.place, m.years, m._two
            found.append(other)
        made = found[0]
        made._before = found[1] if before is not None else None
        return made

    def _plot(self, graph, x, y) -> Graph:
        graph = graph.replace("_", " ").replace("-", " ") if isinstance(graph, str) else graph
        if x is None and y is None and graph not in self.worlds and not self._as_taught():
            if (whole := self._library()) is not None:
                return whole._plot(graph, None, None)
            if graph is not None and graph in self.graphs:
                raise ValueError(f"The graph {graph!r} belongs to the equations of the book, and this model has other ones. "
                                 ".plot() draws your equation, and .check() compares it with the book.")  # fmt: skip
            if graph is None and (pair := self._typed_pair()):
                return Drawing(self).curve(*pair)
        if x is None and y is None and (graph is None or graph in self.graphs):
            return self._key_graph(graph)
        return super()._plot(graph, x, y)

    def plot(self, graph=None, *args, **options) -> Graph:
        return super().plot(graph.replace("_", " ").replace("-", " ") if isinstance(graph, str) else graph, *args, **options)

    plot.__doc__ = Model.plot.__doc__

    def _stands(self, letter: str) -> bool:
        return letter in self._numbers


def bar(letter: str, below: str = "") -> tuple[str, str]:
    """The notation of the book for a parameter: a letter with a bar, as LaTeX and as HTML."""
    tex = "\\" + eq.LATIN[letter] if letter in eq.LATIN else letter
    sub = (f"_{{{below}}}", f"<sub>{below}</sub>") if below else ("", "")
    return rf"\bar{{{tex}}}{sub[0]}", f"{letter}\u0304{sub[1]}"


def dated(letter: str, tex: str = "", when: str = "t") -> tuple[str, str]:
    """A variable of one period: y with a small t."""
    return f"{tex or letter}_{{{when}}}" if len(when) > 1 else f"{tex or letter}_{when}", f"{letter}<sub>{when}</sub>"
