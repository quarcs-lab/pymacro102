"""Estimates of several regressions side by side: a graph with their intervals, and the usual table of regressions."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from pymacro102._draw import Drawing
from pymacro102._facts import listed
from pymacro102._live import Graph, Picture
from pymacro102._look import ALONG, BLUE, GAP, GUESS, INK, SHIFT, axis
from pymacro102._model import Model
from pymacro102._study import Study
from pymacro102._table import Table
from pymacro102._words import clean, show, suggest

COLORS = (ALONG, BLUE, SHIFT, GUESS, INK, GAP)  # the groups, in their order. One group alone is blue
CONSTANT = ("Intercept", "const", "(Intercept)", "constant")
EXAMPLE = 'pm.estimates({"OLS": ols, "IV": iv}, "investment")'
OWN = "your own number"


@dataclass
class Fitted:
    """What a fitted model says, in one form for every package."""

    values: dict[str, float]
    errors: dict[str, float]
    ends: dict[str, tuple[float, float]]
    count: float = float("nan")
    r2: float = float("nan")
    adjusted: float = float("nan")
    explains: str = ""  # the variable on the left side
    package: str = ""


@dataclass
class One:
    """One estimate of the graph."""

    group: str
    name: str
    value: float
    low: float = float("nan")
    high: float = float("nan")
    error: float = float("nan")
    count: float = float("nan")
    source: str = field(default=OWN)

    @property
    def whole(self) -> str:
        return f"{self.group}: {self.name}" if self.group else self.name

    @property
    def sure(self) -> bool:
        return self.low == self.low and self.high == self.high


# Reading a fitted model --------------------------------------------------------------------------------------


def _ask(model: object, *names: str) -> object:
    """The first of these parts that the model has. Some packages keep a number, and others a method that gives it."""
    for name in names:
        if (found := getattr(model, name, None)) is not None:
            return found() if callable(found) else found
    return None


def _number(found: object) -> float:
    try:
        return float(found)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return float("nan")


def is_fitted(model: object) -> bool:
    """statsmodels and linearmodels have params, and pyfixest has the method coef."""
    return not isinstance(model, (dict, pd.Series, pd.DataFrame)) and (hasattr(model, "params") or callable(getattr(model, "coef", None)))


def _names(model: object, count: int) -> list[str]:
    """The names of the coefficients, when a regression was fitted with arrays and not with a table."""
    found = getattr(getattr(model, "model", None), "exog_names", None)
    return [str(i) for i in found] if found is not None and len(found) == count else [f"x{i}" for i in range(count)]


def read(model: object) -> Fitted:
    """The coefficients of a fitted model, with their standard errors and their 95 percent intervals."""
    values = _ask(model, "params") if hasattr(model, "params") else _ask(model, "coef")
    values = values if isinstance(values, pd.Series) else pd.Series(np.asarray(values, dtype=float).ravel())
    if isinstance(values.index, pd.RangeIndex):
        values.index = _names(model, len(values))
    letters = [str(i) for i in values.index]

    def column(found: object, k: int | None = None) -> dict[str, float]:
        if found is None:
            return {}
        rows = np.asarray(found, dtype=float)
        rows = rows[:, k] if k is not None else rows.ravel()
        return dict(zip(letters, map(float, rows), strict=True)) if len(rows) == len(letters) else {}

    ends = _ask(model, "conf_int", "confint")
    low, high = column(ends, 0), column(ends, 1)
    inner = getattr(model, "model", None)
    explains = getattr(inner, "endog_names", None) or getattr(model, "_depvar", None) or next(iter(getattr(getattr(inner, "dependent", None), "cols", [])), "")
    return Fitted(
        dict(zip(letters, map(float, values), strict=True)), column(_ask(model, "bse", "std_errors", "se")), {i: (low[i], high[i]) for i in letters if i in low},
        _number(_ask(model, "nobs", "_N")), _number(_ask(model, "rsquared", "_r2")), _number(_ask(model, "rsquared_adj", "_adj_r2")),
        explains if isinstance(explains, str) else "", type(model).__module__.split(".")[0],
    )  # fmt: skip


def _typed(group: str, name: str, found: object) -> One:
    """An estimate that a student types: a number, or a number with the two ends of its interval."""
    where = f"{group}: {name}" if group else name
    if isinstance(found, (int, float, np.integer, np.floating)) and not isinstance(found, bool):
        return One(group, name, float(found))
    if isinstance(found, (tuple, list, np.ndarray)) and len(found) == 3:
        value, low, high = map(_number, found)
        if not low <= value <= high:
            raise ValueError(f"The interval of {where} needs its numbers in this order: the estimate, the lower end, and the upper end, such as (0.94, 0.6, 1.29), and not {tuple(found)!r}.")
        return One(group, name, value, low, high)
    raise ValueError(f"{where} needs a fitted model, a number, or three numbers such as (0.94, 0.6, 1.29), and not {found!r}.")


# The answer ------------------------------------------------------------------------------------------------


class Estimates(Study):
    """What `pm.estimates` gives back."""

    graphs = {"estimates": "_draw_estimates"}

    def __init__(self, models: object, letter: str | None = None, title: str | None = None, names: dict[str, str] | None = None):
        if title is not None and (not isinstance(title, str) or not title.strip()):
            raise ValueError('title= is a text, such as title="Institutions and income".')
        if names is not None and not (isinstance(names, dict) and all(isinstance(i, str) for pair in names.items() for i in pair)):
            raise ValueError('names= is a dictionary with the words for some variables, such as names={"avexpr": "protection of property"}.')
        self._words = names or {}
        groups = self._groups(models)
        self.fitted = {(g, n): read(m) for g, one in groups.items() for n, m in one.items() if is_fitted(m)}
        every = [(g, n, m) for g, one in groups.items() for n, m in one.items()]
        known = list(dict.fromkeys(i for f in self.fitted.values() for i in f.values))
        if letter is not None and not isinstance(letter, str):
            raise ValueError(f"The second argument is the name of one coefficient in quotation marks, and not {letter!r}.")
        if letter is not None and self.fitted and letter not in known:
            raise ValueError(f"No model has the coefficient {letter!r}.{suggest(letter, known)} They have: {', '.join(known)}.")
        self.letter, self.known = letter, known
        slopes = [i for i in known if i not in CONSTANT]
        self._drawn = letter if letter is not None or not self.fitted else slopes[0] if len(slopes) == 1 else None
        self.every: list[One] = []
        self.without: list[str] = []  # the models that do not have this coefficient
        for g, n, m in every if self._drawn is not None or not self.fitted else []:
            if (g, n) not in self.fitted:
                self.every.append(_typed(g, n, m))
            elif self._drawn in (f := self.fitted[g, n]).values:
                low, high = f.ends.get(self._drawn, (float("nan"),) * 2)
                self.every.append(One(g, n, f.values[self._drawn], low, high, f.errors.get(self._drawn, float("nan")), f.count, f"a model of {f.package}"))
            else:
                self.without.append(f"{n} ({g})" if g else n)
        if self.fitted and self._drawn is None and len(self.fitted) < len(every):
            raise ValueError(f"Some of these are numbers and some are models with several coefficients, so say which coefficient to compare: {', '.join(known)}.")
        both = {"regressions": "_regressions", "estimates": "_estimates_table"}
        self.tables = {i: both[i] for i in (both if letter is None else reversed(both)) if self.fitted or i == "estimates"}
        explains = {f.explains for f in self.fitted.values()}
        self.explains = self._word(explains.pop()) if len(explains) == 1 else ""
        self._counted = f"{len(self.fitted)} {'regression' if len(self.fitted) == 1 else 'regressions'}" + (f" of {self.explains}" if self.explains else "")
        self.title = title or (f"Estimates of {self._word(self._drawn)}" if self._drawn else self._counted if self.fitted else "Estimates")
        self._own_title = title
        self.data = self._data()
        self.text = self._said() if self.every and (letter is not None or not self.fitted) else ""

    def _word(self, name: str) -> str:
        """The words of the student for a variable: protection of property, and not avexpr."""
        return self._words.get(name, name)

    def _order(self) -> list[str]:
        """The names of the rows from the top to the bottom. A name that only a later group has stands before the next one of this group, and not at the end."""
        found: list[str] = []
        for g in dict.fromkeys(o.group for o in self.every):
            mine = [o.name for o in self.every if o.group == g]
            for k, name in enumerate(mine):
                if name not in found:
                    found.insert(next((found.index(i) for i in mine[k + 1 :] if i in found), len(found)), name)
        return found

    @staticmethod
    def _groups(models: object) -> dict[str, dict[str, object]]:
        """Names with a model each, or names of groups with such a dictionary each. One group alone has no name."""
        if isinstance(models, pd.Series):
            models = models.to_dict()
        if is_fitted(models):
            raise ValueError(f"Give each model a name, such as {EXAMPLE}.")
        if not isinstance(models, dict) or not models:
            raise ValueError(f"models is a dictionary with names and models, such as {EXAMPLE}.")
        inside = [isinstance(m, (dict, pd.Series)) for m in models.values()]
        if not any(inside):
            return {"": {str(n): m for n, m in models.items()}}
        if not all(inside):
            raise ValueError('Some of these names are groups and some are not. Give each group a dictionary, such as {"OLS": {"all": a, "rich": b}, "IV": {"all": c, "rich": d}}.')
        found = {str(g): {str(n): m for n, m in dict(one).items()} for g, one in models.items()}
        if empty := [g for g, one in found.items() if not one]:
            raise ValueError(f"The group {empty[0]!r} is empty. Give it at least one model or number.")
        return found

    # The numbers -------------------------------------------------------------------------------------------

    def _data(self) -> pd.DataFrame:
        """One row for each coefficient, with all decimals."""
        rows = []
        if self.letter is None and self.fitted:
            for (g, n), f in self.fitted.items():
                rows += [{"group": g, "model": n, "coefficient": i, "estimate": v, "standard_error": f.errors.get(i, float("nan")), "low": f.ends.get(i, (float("nan"),) * 2)[0],
                          "high": f.ends.get(i, (float("nan"),) * 2)[1], "observations": f.count} for i, v in f.values.items()]  # fmt: skip
        else:
            rows = [{"group": o.group, "model": o.name, "coefficient": self.letter or "", "estimate": o.value, "standard_error": o.error, "low": o.low, "high": o.high, "observations": o.count} for o in self.every]  # fmt: skip
        t = pd.DataFrame(rows)
        return t.drop(columns=[c for c in t if t[c].isna().all() or (t[c] == "").all()])

    def _said(self) -> str:
        """The range of the estimates, and the intervals that hold zero."""
        groups = list(dict.fromkeys(o.group for o in self.every))
        told = []
        for g in groups:
            mine = sorted((o for o in self.every if o.group == g), key=lambda o: o.value)
            first, last = mine[0], mine[-1]
            here = f"{self._show(first.value)} ({first.name})" if len(mine) == 1 or self._show(first.value) == self._show(last.value) else f"from {self._show(first.value)} ({first.name}) to {self._show(last.value)} ({last.name})"
            told.append(f"{g}: {here}." if g else f"The {'estimate is' if len(mine) == 1 else 'estimates go' if here.startswith('from') else 'estimates are all'} {here}." if here.startswith("from") or len(mine) == 1 else f"All estimates are {self._show(first.value)}.")
        sure = [o for o in self.every if o.sure]
        if sure:
            zero = [f"{o.name} ({o.group})" if o.group else o.name for o in sure if o.low <= 0 <= o.high]
            if zero and len(zero) == len(sure) and len(sure) > 1:
                told.append("All 95 percent intervals include zero, so these data cannot say whether the numbers are above or below zero.")
            elif zero:
                told.append(f"The 95 percent {'interval' if len(zero) == 1 else 'intervals'} of {listed(zero)} {'includes' if len(zero) == 1 else 'include'} zero, so these data cannot say whether {'this number is' if len(zero) == 1 else 'these numbers are'} above or below zero.")
            else:
                told.append("The 95 percent interval does not include zero." if len(sure) == 1 else "No 95 percent interval includes zero.")
        if self.without:
            told.append(f"There is no coefficient {self._word(self._drawn)} in {listed(self.without)}.")
        return " ".join(told)

    def _show(self, v: float) -> str:
        """Two decimals say enough, and more for small numbers."""
        most = max(abs(o.value) for o in self.every)
        return (show(v, 2) if most >= 0.1 else show(float(f"{v:.3g}"))).replace("-", "−")

    # The tables --------------------------------------------------------------------------------------------

    def _estimates_table(self) -> Table:
        """One row for each estimate."""
        self._need()
        t = pd.DataFrame(
            {"estimate": [o.value for o in self.every], "standard error": [o.error for o in self.every], "low": [o.low for o in self.every], "high": [o.high for o in self.every], "observations": [o.count for o in self.every]},
            index=[o.whole for o in self.every],
        )  # fmt: skip
        t = t[[c for c in t if t[c].notna().any()]]
        meaning = {"low": "lower end of the 95 percent interval", "high": "upper end of the 95 percent interval"}
        return Table(self.title, t, self.text or self._said(), meaning=meaning if "low" in t else None, main="estimate" if len(t.columns) > 1 else None)

    def _regressions(self) -> Table:
        """The usual table: one column for each model, and the standard errors in parentheses."""
        rows: dict[str, dict[str, str]] = {}
        below = {i: {} for i in ("explained variable", "observations", "R²", "adjusted R²")}
        for (g, n), f in self.fitted.items():
            name = f"{g}: {n}" if g else n
            for i, v in f.values.items():
                error = f.errors.get(i, float("nan"))
                rows.setdefault("constant" if i in CONSTANT else self._word(i), {})[name] = _decimals(v) + (f" ({_decimals(error)})" if error == error else "")
            below["explained variable"][name] = "" if self.explains else self._word(f.explains)
            below["observations"][name] = f"{int(f.count):,}" if f.count == f.count else ""
            below["R²"][name], below["adjusted R²"][name] = (show(v, 2) if v == v else "" for v in (f.r2, f.adjusted))
        names = [f"{g}: {n}" if g else n for g, n in self.fitted]
        t = pd.DataFrame({n: {i: row.get(n, "") for i, row in (rows | {i: row for i, row in below.items() if any(row.values())}).items()} for n in names})
        one = any(e == e for f in self.fitted.values() for e in f.errors.values())
        note = f"The explained variable is {self.explains}. " if self.explains else ""
        return Table(self._own_title or self._counted, t, note=(note + ("The standard errors stand in parentheses." if one else "")).strip())

    def sources(self) -> Table:
        """Where each estimate comes from: a fitted model and its package, or a number that you typed."""
        return Table("The sources of the estimates", pd.DataFrame(self._sources()).set_index("variable"))

    def _sources(self) -> list[dict]:
        rows = [{"variable": o.whole, "what it is": f"the estimate of {self._word(self._drawn)}" if self._drawn else "an estimate", "source": o.source} for o in self.every]
        return rows or [{"variable": f"{g}: {n}" if g else n, "what it is": f"a regression{f' of {f.explains}' if f.explains else ''}", "source": f"a model of {f.package}"} for (g, n), f in self.fitted.items()]

    # The graph ---------------------------------------------------------------------------------------------

    def _need(self) -> None:
        if not self.every:
            raise ValueError(f'Each model has several coefficients, so name the one to compare, such as pm.estimates(models, "{next(i for i in [*self.known[1:], *self.known] if i not in CONSTANT)}"). They have: {", ".join(self.known)}.')

    def _draw_estimates(self) -> Graph:
        """Each estimate as a point, and its 95 percent interval as a line."""
        self._need()
        paper = Drawing(Model("one = 1\nsame = one", "the estimates"))
        names = self._order()
        groups = list(dict.fromkeys(o.group for o in self.every))
        apart = 0.28 if len(groups) < 3 else 0.72 / len(groups)
        colors = dict(zip(groups, [BLUE] if len(groups) == 1 else [COLORS[k % len(COLORS)] for k in range(len(groups))], strict=True))

        def place(o: One) -> float:
            return clean(round(-names.index(o.name) - apart * (groups.index(o.group) - (len(groups) - 1) / 2), 4))

        number: Callable[[float], float] = lambda v: clean(float(f"{v:.5g}"))  # noqa: E731
        for g in groups:
            mine = [o for o in self.every if o.group == g]
            sure = [o for o in mine if o.sure]
            if sure:
                paper.line([x for o in sure for x in (number(o.low), number(o.high), None)], [y for o in sure for y in (place(o), place(o), None)], colors[g], width=3)
            told = [f"<b>{o.whole}</b><br>estimate: {self._show(o.value)}" + (f"<br>95 percent interval: {self._show(o.low)} to {self._show(o.high)}" if o.sure else "") + (f"<br>observations: {int(o.count):,}" if o.count == o.count else "") for o in mine]
            paper.data.append({"type": "scatter", "mode": "markers", "x": [number(o.value) for o in mine], "y": [place(o) for o in mine], "marker": {"color": colors[g], "size": 11, "line": {"color": "white", "width": 1.5}}, "customdata": told, "hovertemplate": "%{customdata}<extra></extra>"})  # fmt: skip
            paper.data.append({"type": "scatter", "mode": "text", "x": [number(o.high if o.sure else o.value) for o in mine], "y": [place(o) for o in mine], "text": [f"  {self._show(o.value)}" for o in mine], "textposition": "middle right", "textfont": {"color": colors[g], "size": 13}, "hoverinfo": "skip", "cliponaxis": False})  # fmt: skip
        every = [v for o in self.every for v in (o.value, o.low, o.high) if v == v]
        low, high = min(every), max(every)
        if 0 < low < 2 * (high - low) or len(set(every)) == 1 and low > 0:  # zero is a number to compare with
            low = 0.0
        elif -2 * (high - low) < high < 0 or len(set(every)) == 1 and low < 0:
            high = 0.0
        room = (high - low) or 1.0
        paper.layout["xaxis"] = axis(f"Estimate of {self._word(self._drawn)}" if self._drawn else "Estimate", range=[low if low == 0 else low - 0.06 * room, high + 0.14 * room])
        paper.layout["yaxis"] = axis("", range=[-len(names) + 0.4, 0.6], tickvals=[-k for k in range(len(names))], ticktext=names, zeroline=False, showgrid=False)
        paper.layout["margin"] |= {"r": 24}
        if len(groups) > 1:
            paper.legend = [{"mark": "point", "text": g, "color": colors[g], "show": True} for g in groups]
        sure = any(o.sure for o in self.every)
        paper.source = "Each point is an estimate, and its line is the 95 percent interval." if sure else "Each point is an estimate. Without an interval, nobody can see how certain it is."
        still = "Which estimates are really different from each other? Compare their intervals." if sure and len(self.every) > 1 else ""
        made = Picture(self.title, paper.data, paper.layout, paper.story([], [], still, [], self.text or self._said()), source=paper.source, legend=paper.legend, height=max(200, 90 + len(names) * (26 + 22 * len(groups))))
        return Graph(paper.engine, paper.before, paper.state, made)


def _decimals(v: float) -> str:
    """Three decimals, as in most published tables, and more digits for a number close to zero."""
    return (show(v, 3) if v == 0 or abs(v) >= 0.001 else f"{v:.2g}").replace("-", "−")


def estimates(models: dict, letter: str | None = None, title: str | None = None, names: dict[str, str] | None = None) -> Estimates:
    """Estimates of several regressions, side by side: a graph with their 95 percent intervals, and the usual table.

    pm.estimates({"OLS": (0.52, 0.42, 0.62), "IV": (0.94, 0.60, 1.29)}).plot()       an estimate, and the two ends of its interval
    pm.estimates({"1960 to 1985": 0.31, "1990 to 2023": 0.47}, "alpha").table()      numbers alone, with a name for them
    pm.estimates({"OLS": {"no controls": (0.52, 0.42, 0.62), "latitude": (0.47, 0.34, 0.59)}, "IV": {"no controls": (0.94, 0.60, 1.29), "latitude": (1.00, 0.52, 1.47)}}).plot()

    The library does not estimate these regressions. Fit them with statsmodels, linearmodels, or pyfixest, and use the fitted models here.
    So estimates({"poor": a, "rich": b}, "investment").plot() compares one coefficient, and estimates({"poor": a, "rich": b}) is the table of all of them.

    models: a dictionary with a name for each fitted model. In the place of a model, a number or three numbers work too: the estimate, and the lower
        and the upper end of its interval. For two or more groups, each group has a dictionary of its own.
    letter: the coefficient to compare, with the name that it has in the regression, such as "investment". Without it, the table shows all coefficients
        with their standard errors in parentheses, the number of observations, and R².
    title: your own title for the graph and the tables
    names: words for the names of the variables, such as names={"avexpr": "protection of property"}. You still choose letter="avexpr".

    Its graph is .plot("estimates").
    Its tables are .table("estimates") and, for fitted models, .table("regressions").
    """
    return Estimates(models, letter, title, names)


__all__ = ["Estimates", "estimates"]
