"""The functions of pm.facts: every one with every command, and every figure of the book against the data of the book."""

import inspect
import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import pymacro102 as pm
from pymacro102.facts import _files
from pymacro102.facts._list import all_files

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from figures import figures  # noqa: E402

BOOK = Path(os.environ.get("MACRO102_DATA", ROOT.parent / "quarcs-lab" / "macro102-site" / "data"))
if BOOK.exists():  # the public data folder of the book on this computer, so that the tests need no internet
    _files.FOLDER = BOOK.resolve().as_uri() + "/"
NAMES = pm.facts.__all__
COMMON = ["countries", "country", "start", "end", "year", "form", "by", "measure", "average", "data"]


def call(name: str, **more):
    return getattr(pm.facts, name)(**more)


@pytest.mark.parametrize("name", NAMES)
def test_every_command_works(name):
    f = call(name)
    assert f.text.strip().endswith((".", "?"))
    for g in f.graphs:
        page = f.plot(g)._description()
        assert not re.search(r"[\[,]\s*(NaN|-?Infinity)", page)
    for t in f.tables:
        table = f.table(t)
        assert repr(table) and table._repr_html_() and table.latex()
    assert repr(f) and f._repr_html_()
    assert len(f.sources().data if hasattr(f.sources(), "data") else repr(f.sources()))
    assert isinstance(f.data, pd.DataFrame) and len(f.data)
    code = str(f.python())
    space: dict = {}
    exec(
        "\n".join(i for i in code.splitlines() if "to_csv" not in i and "plot" not in i), space
    )  # the code gives the same numbers
    pd.testing.assert_frame_equal(space["numbers"], f.data)
    assert repr(f.change()) == repr(f)
    assert repr(f.compare(f))
    assert repr(pm.table(f.data))
    for word in ("simulate", "predict", "equations", "check"):
        with pytest.raises(AttributeError, match="equation|happened|model"):
            getattr(f, word)


@pytest.mark.parametrize("name", NAMES)
def test_the_arguments_have_one_order(name):
    given = list(inspect.signature(getattr(pm.facts, name)).parameters)
    common = [i for i in given if i in COMMON]
    assert [i for i in common if i != given[0]] == [i for i in COMMON if i in common and i != given[0]]
    assert given[-1] == "data"
    first = (
        "countries" if "countries" in given else "measure"
    )  # a topic without countries, such as world prices, begins with its measure
    assert given[0] == first
    kinds = {i: p.kind for i, p in inspect.signature(getattr(pm.facts, name)).parameters.items()}
    assert all(k == inspect.Parameter.KEYWORD_ONLY for i, k in kinds.items() if i != first)
    assert inspect.getdoc(getattr(pm.facts, name))


@pytest.mark.parametrize("name", NAMES)
def test_wrong_words_get_a_sentence(name):
    known = inspect.signature(getattr(pm.facts, name)).parameters
    for wrong in (
        {"countries": "Boliva"},
        {"countries": 7},
        {"start": 2010, "end": 2000},
        {"form": "cube"},
        {"country": 5},
        {"measure": "nothing"},
        {"year": "soon"},
        {"data": {"year": [2000]}},
    ):
        if set(wrong) <= set(known):
            with pytest.raises(ValueError) as told:
                call(name, **wrong)
            assert len(str(told.value)) > 20


@pytest.mark.parametrize("figure", [f for f in figures() if f.file], ids=lambda f: f"{f.number} {f.call}")
def test_the_figure_has_the_numbers_of_the_book(figure):
    t = _files.raw(figure.file, kept=False).copy()
    f = eval(figure.call, {"pm": pm})
    mine = f.data.copy()
    key = figure.index or next(i for i in ("year", "date", "country") if i in t)
    if key == "date" and isinstance(mine.index[0], pd.Timestamp):
        t[key] = pd.to_datetime(t[key])
    elif key == "date":  # fiscal years that the file writes as a day
        t[key] = pd.to_datetime(t[key]).dt.year
    if key == "country":
        t = _files.by_code(t)
        t[key] = t[key].map(_files._name)
    t = t.set_index(key)
    t = t[~t.index.isin(figure.without)]
    assert figure.differs or not figure.without
    for theirs, here in figure.columns.items():
        a = (figure.scale.get(theirs, 1) if isinstance(figure.scale, dict) else figure.scale) * t[theirs].dropna()
        b = mine[here].dropna()
        b = b[b.index.isin(a.index)] if figure.more else b
        both = a.index.intersection(b.index)
        assert (
            len(both) == len(a) == len(b) or figure.differs and len(both) >= 0.9 * len(a)
        ), (  # `differs` says it when the library has more years
            f"{here}: the book has {len(a)} points, the library {len(b)}, and {len(both)} are the same. Only one has: {[*a.index.symmetric_difference(b.index)][:8]}"
        )
        size = np.nanmean(np.abs(a[both])) or 1
        far = (a[both] - b[both]).abs().max() / size
        assert far <= figure.near, f"{here}: {far:.4f}"


def test_the_copies_are_the_files_of_the_book():
    if not BOOK.exists():
        pytest.skip("the data folder of the book is not on this computer")
    kept = [f for f in all_files() if f.kept and not f.library]
    assert kept
    for f in kept:
        pd.testing.assert_frame_equal(_files.raw(f.path), pd.read_csv(BOOK / f.path))


def test_no_function_names_a_figure():
    for path in (ROOT / "src" / "pymacro102" / "facts").glob("*.py"):
        assert not re.search(r"\b[Ff]igures? \d", path.read_text()), path.name
