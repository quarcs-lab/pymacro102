"""Every command of every model with true data: with a country, with the table of a student, and after a change."""

from __future__ import annotations

import re
import sys
from functools import lru_cache
from inspect import signature
from pathlib import Path

import pytest

import pymacro102 as pm
from pymacro102 import _equations as eq
from pymacro102._live import Graph
from pymacro102._model import Result
from pymacro102._words import show

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from true_data import TRUE_DATA  # noqa: E402

BESIDE = {"romer", "labor_market", "is_curve", "trade"}  # their numbers stay the ones of the book
NAMES = [i for i in TRUE_DATA if i not in BESIDE]
CASES = [(name, kind) for name in NAMES for kind in ("country", "own table") if kind == "country" or TRUE_DATA[name].own]


@lru_cache
def model(name: str, kind: str):
    """The example of the website: with a real country, or with the table of a student."""
    page = TRUE_DATA[name]
    space: dict = {"pm": pm}
    if kind == "country":
        exec(page.call, space)
        return space[page.name]
    *lines, last = page.own.split("\n")
    exec("\n".join([*lines, "made = " + re.sub(r"\.(sources|plot)\([^()]*\)$", "", last)]), space)
    return space["made"]


def a_number(m, of_data: bool) -> tuple[str, float] | None:
    """A number of the model from the data, or from the book, and another value for it that the model accepts."""
    for letter in m.inputs:
        if letter in m.quiet or letter in m.switches or letter in m.whole or (letter in m.true.facts) != of_data:
            continue
        v = m[letter]
        for new in (v * 1.1 if v else 0.1, v * 0.9 if v else 0.05, v + 1):
            try:
                m.change(**{m._keyword(letter): new})
            except ValueError:
                continue
            return letter, new
    return None


@pytest.mark.parametrize("name, kind", CASES)
def test_the_tables_and_the_equations(name, kind, tmp_path):
    m = model(name, kind)
    for made in (m, m.table(), m.equations(), m.steps(), m.sources(), m.check()):
        assert repr(made)
    assert not re.search(r"\bnan\b", repr(m.table()), re.I)
    where = m.true.country
    assert where in m.table().title and where in m.sources().title
    for file in ("model.html", "model.tex"):
        pm.save(m, tmp_path / file)
    pm.save(m.plot(), tmp_path / "graph.html")
    assert where in (tmp_path / "graph.html").read_text(encoding="utf-8")
    assert repr(pm.table({m._keyword(i).replace("_", " "): m[i] for i in m.true.facts}, title=where))


@pytest.mark.parametrize("name, kind", CASES)
def test_the_program_gives_the_same_numbers(name, kind):
    pytest.importorskip("scipy")
    m = model(name, kind)
    space: dict = {}
    exec(repr(m.python(years=3)), space)  # the program of the library
    last = m.simulate(years=3).data.iloc[-1] if eq.moves(m._lines) else {}
    for letter in m._values:
        found = space.get(eq._write_name(letter, "python"))
        if found is None:
            continue
        right = last[letter] if letter in last else m[letter] if letter in m._numbers or not eq.moves(m._lines) else None
        if right is not None and not (eq.moves(m._lines) and letter in m._numbers and letter not in last):
            assert found == pytest.approx(right, rel=1e-5, abs=1e-8), letter
    for letter, fact in m.true.facts.items():
        assert m[letter] == pytest.approx(float(fact), rel=1e-3), letter


@pytest.mark.parametrize("of_data", [True, False])
@pytest.mark.parametrize("name, kind", CASES)
def test_a_change_keeps_the_country_and_does_not_give_its_number_to_the_data(name, kind, of_data):
    m = model(name, kind)
    if (found := a_number(m, of_data)) is None:
        pytest.skip("this model has no such number")
    letter, new = found
    word, where = m._keyword(letter), m.true.country
    changed = m.change(**{word: new})
    assert changed.true.country == where and changed.place == m.place
    row = changed.sources().data.loc[m.arguments.get(letter, letter) if m.arguments.get(letter, letter).isascii() else letter, "where it comes from"]
    assert row.startswith("Your number")
    assert ("The data say" in row) == of_data
    graph = changed.plot()
    source = graph._picture.source
    if of_data:
        assert graph.title.endswith("(with other numbers)") and not m.plot().title.endswith("(with other numbers)")
        assert f"and it is {show(changed[letter])} here" in source
        assert " here" not in m.plot()._picture.source
    else:
        assert re.search(rf"Your numbers?: [^.]*{re.escape(word)} = {re.escape(show(changed[letter]))}", source)
        assert not re.search(rf"From the book: [^:]*\b{re.escape(word)} = ", source)
    if "data" in m.graphs:
        try:
            m.plot("data")
        except ValueError as why:  # the table of the student has too few columns for a graph of many countries, and the message says it
            assert kind == "own table" and re.search("your table|Your table|this graph leaves it out|no country", str(why))
        else:
            assert isinstance(changed.plot("data"), Graph)
    for made in (changed, changed.table(), changed.steps(), changed.equations(), changed.check(), changed.python()):
        assert repr(made)
    again = m.change(**{word: new}).change(**{word: m[letter]})  # back to the number of the data
    assert not again.plot().title.endswith("(with other numbers)")


@pytest.mark.parametrize("name, kind", CASES)
def test_experiments_comparisons_and_predictions(name, kind):
    m = model(name, kind)
    letter, new = a_number(m, True)
    word = m._keyword(letter)
    results = m.simulate(**{word: [m[letter], new]})
    assert isinstance(results, Result) and isinstance(results.plot(), Graph) and repr(results.table())
    both = m.compare(m.change(**{word: new}, name="Another economy"))
    assert isinstance(both.plot(), Graph) and "Another economy" in repr(both.table()) and m.name in repr(both.table())
    moves = [i for i in results.data.columns if results.data[i].iloc[0] != results.data[i].iloc[-1]]
    moved = next((i for i in moves if not i.endswith("*")), moves[0])
    graph = m.predict(f"{letter if letter.isascii() and ' ' not in letter else word} = {new!r}", f"{moved} = up")
    assert re.match(r"You(r prediction| said)", graph.text)
    if eq.moves(m._lines):
        path = m.simulate(years=6)
        assert len(path.data) in (6, 7) and isinstance(path.plot(), Graph) and repr(m.table(years=6))


@pytest.mark.parametrize("name", NAMES)
def test_two_countries_side_by_side(name):
    """The last line of the graph names the data of both."""
    m = model(name, "country")
    other = "Mexico" if m.true.country != "Mexico" else "Japan"
    call = TRUE_DATA[name].call.split(" = ", 1)[1].replace(f'"{m.true.country}"', f'"{other}"')
    try:
        two = eval(call, {"pm": pm})
    except ValueError as why:
        assert other in str(why)  # the data of this country are not complete, and the message says it
        return
    graph = m.compare(two).plot()
    assert isinstance(graph, Graph)
    assert {m.name, two.name} <= set(m.compare(two).table().data.columns)


@pytest.mark.parametrize("name", NAMES)
def test_a_typed_number_beside_a_country_is_yours(name):
    """pm.solow(country="Bolivia", d=0.08): the data did not say 0.08, and neither did the book."""
    m = model(name, "country")
    call = TRUE_DATA[name].call.split(" = ", 1)[1]
    if (found := a_number(m, False)) is None or m.arguments.get(found[0], found[0]) in m.true.derived:
        pytest.skip("this model has no such number")
    letter, new = found
    word = m._keyword(letter)
    typed = eval(f"{call[:-1]}, {word}={new!r})", {"pm": pm})
    assert typed.sources().data.loc[word, "where it comes from"] == "Your number"
    assert re.search(rf"Your numbers?: [^.]*{re.escape(word)} = {re.escape(show(typed[letter]))}", typed.plot()._picture.source)
    assert "Your number" not in m.plot()._picture.source and "Your number" not in repr(m.sources())


def test_convergence_names_its_own_word_for_the_years():
    with pytest.raises(TypeError, match=r"period=\(1990, 2000\)"):
        pm.convergence(country="Japan", end=2000)
    with pytest.raises(ValueError, match="period"):
        pm.convergence(country="Japan", start=1990)
    assert "other" not in str(signature(pm.convergence))


def test_another_country_keeps_the_choices_of_the_student():
    graph = pm.is_mp(country="Germany", year=2018).change(b=0.5).plot("data", country="Bolivia")
    assert "Bolivia" in graph.title and "Your number: b = 0.5." in graph._picture.source and "of 2018" in graph._picture.source
    graph = pm.dsge(country="Bolivia", year=2020).change(tau=0.2).plot("data", country="Japan")
    assert "productivity of 2020" in graph._picture.source and "tau = 0.2" in graph._picture.source
    graph = pm.solow_romer(z=2).plot("data", country="Bolivia")
    assert "Your number: z = 2." in graph._picture.source and "d = 0.05" in graph._picture.source


def test_a_country_without_population_data_is_not_a_large_one():
    from pymacro102._facts import across, world

    make = {"balance": ("budget_balance", "mean")}
    assert "Palau" not in across(world(), 2000, 2025, make).index
    assert "Palau" in across(world(), 2000, 2025, make, keep=("Palau",)).index


@pytest.mark.parametrize("name", NAMES)
def test_the_typed_form_with_a_country(name):
    """The equations of a student with the numbers of a country: the same commands, and the same graph "data"."""
    typed = getattr(pm.learn, name)
    text = re.search(r"'''\n(.*?)'''", typed.__doc__, re.S)[1]
    m = model(name, "country")
    real = m.true.real
    years = {i: v for i, v in {"start": real.start, "end": real.end, "year": getattr(real, "chosen", None) or real.start, "period": None}.items() if v is not None and i in signature(typed).parameters}
    try:
        mine = typed(text, country=m.true.country, **years)
    except ValueError as why:
        assert re.search("your model has no such number|Type these three|type P_w = 100", str(why))
        return
    for letter in mine.true.facts:
        assert mine[letter] == pytest.approx(m[letter], rel=1e-3), letter
    for made in (mine, mine.table(), mine.steps(), mine.equations(), mine.python(), mine.sources(), mine.check(), mine.plot()):
        assert repr(made)
    if "data" in m.graphs:
        assert mine.plot("data").title == m.plot("data").title
    letter = next(iter(mine.true.facts))
    new = mine[letter] * 1.05 or 0.1
    changed = mine.change(**{mine._keyword(letter): new})
    assert changed.true.country == m.true.country and "Your number" in repr(changed.sources())
    assert changed.plot().title.endswith("(with other numbers)")
