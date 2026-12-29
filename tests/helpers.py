"""Small tools that several tests share."""

import json
import math
import random
import re
from pathlib import Path

from economies import ECONOMIES, REAL, STUDIES, TWO

import pymacro102 as pm
from pymacro102._live import Graph, State

HERE = Path(__file__).parent
ROOT = HERE.parent
NO_END = 1e15  # where a formula divides by zero, one computer finds 0, and another one 0.00000000000001


def page_of(graph: Graph) -> dict:
    return json.loads(re.search(r'id="page">(.*?)</script>', graph.page(), re.S)[1])


def moved(graph: Graph, now: dict, year: int | None = None) -> Graph:
    """The same graph after a student moved some sliders."""
    year = graph._state.year if year is None else year
    state = State(**{**graph._state.__dict__, "now": graph._state.now | now, "year": year})
    return Graph(graph._engine, graph._before, state, graph._picture)


def positions_of(graph: Graph, some: int = 12) -> list[dict]:
    """Every slider at both ends and in the middle, and some moves at once."""
    chance, sliders = random.Random(7), graph._picture.sliders
    ends = [{s["letter"]: s["values"][i]} for s in sliders for i in (0, len(s["values"]) // 3, 2 * len(s["values"]) // 3, -1)]
    return [{}, *ends, *({s["letter"]: chance.choice(s["values"]) for s in sliders} for _ in range(some))]


def same(a, b, where: str = "") -> None:
    """The picture of Python and the picture of the browser."""
    if isinstance(a, dict):
        assert set(a) == set(b), where
        for k in a:
            same(a[k], b[k], f"{where}.{k}")
    elif isinstance(a, (list, tuple)):
        assert len(a) == len(b), where
        for i, (x, y) in enumerate(zip(a, b)):
            same(x, y, f"{where}[{i}]")
    elif isinstance(a, (int, float)) and not isinstance(a, bool):
        if not math.isfinite(a) or abs(a) > NO_END:
            assert b is None or abs(b) > NO_END, where
        else:
            assert b is not None and math.isclose(a, b, rel_tol=1e-7, abs_tol=1e-7), (where, a, b)
    else:
        assert a == b, where


TYPED = """
    s = 0.4, d = 0.1, A = 1, k0 = 2.7
    y = A k^(1/3)
    Δk = s y - d k
"""
FULL = TYPED + """
    c = (1 - s) y
    k* = (s A / d)^(3/2)
    y* = (s / d)^(1/2) × A^(3/2)
    c* = (1 - s) × y*
"""


def all_graphs() -> dict[str, Graph]:
    base, people = pm.solow(), pm.solow(d=0.08, n=0.02)
    models = ("diagram", "output", "transition", "growth", "golden rule")
    changes = {
        "start": base, "below": pm.solow(k0=2.7), "more investment": base.change(s=0.6), "more depreciation": base.change(d=0.15),
        "earthquake": base.change(k0=4), "all at once": base.change(s=0.3, d=0.12, A=1.4, k0=3), "population": people,
        "faster population": people.change(n=0.03), "population begins": base.change(n=0.05), "typed": pm.learn.solow(FULL),
    }  # fmt: skip
    graphs = {f"{g}, {name}": m.plot(g) for name, m in changes.items() for g in models if not (name == "typed" and g == "growth")}
    graphs |= {g: base.plot(g) for g in base.worlds}
    graphs |= {
        "typed with two equations": pm.learn.solow(TYPED).plot(),
        "typed transition": pm.learn.solow(TYPED).plot("transition"),
        "another production function": base.change("y = A k^(1/2)").plot(),
        "no diminishing returns": pm.learn.solow("A = 0.5, s = 0.4, d = 0.1, k = 8 \n y = A k \n Δk = s y - d k").plot(),
        "all capital is lost": pm.learn.solow("A = 0.5, s = 0.1, d = 0.1, k = 8 \n y = A k \n Δk = s y - d k").plot(),
        "two economies": pm.solow(A=2, name="Mainland").compare(base).plot(),
        "three economies": base.compare(pm.solow(s=0.3, name="Mainland"), pm.solow(A=2, name="Farland")).plot("y*"),
        "a prediction": base.predict(s=0.6, y=2.4),
        "a prediction for a year": base.predict(s=0.6, y="up", after=20),
        "a wrong equation": pm.learn.solow(TYPED.replace("^(1/3)", "^(1/2)")).check().plot(),
        "own axes": base.plot(x="s", y="k*"),
        "own lines": base.plot(x="k", y=["s y", "d k", "y"]),
        "years of capital": base.change(s=0.6).simulate(years=50).plot("k"),
        "a temporary shock": base.simulate(years=30, s={1: 0.6, 2: 0.6}).plot(),
        "many values": base.simulate(s=[0.2, 0.4, 0.6]).plot("c*"),
        "one table": pm.data("capital output").head(8).plot("capital_output"),
    }
    for calls in ECONOMIES.values():
        for n, call in enumerate(calls):
            model = eval(call, {"pm": pm})  # noqa: S307
            graphs |= {f"{call[3:]}, {g}": model.plot(g) for g in model.graphs if n == 0 or g not in model.worlds}
    for call in REAL:
        model = eval(call, {"pm": pm})  # noqa: S307
        graphs |= {f"{call[3:]}, {g}": model.plot(g) for g in model.graphs if g == "data" or g not in model.worlds}
    for call in STUDIES:
        study = eval(call, {"pm": pm})  # noqa: S307
        graphs |= {f"{call[3:]}, {g}": study.plot(g) for g in study.graphs}
    graphs |= {f"two: {call[3:]}": eval(call, {"pm": pm}).plot() for call in TWO}  # noqa: S307
    return graphs
