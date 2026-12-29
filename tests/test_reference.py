"""The notebooks of the reference: each function has one, and the numbers in their answers are right."""

import sys
from pathlib import Path

import nbformat
import pytest

import pymacro102 as pm

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import build_reference_notebooks as made  # noqa: E402
from build_notebook import build  # noqa: E402
from build_site import COMMANDS, functions, slug  # noqa: E402
from reference_content import LEARN, OWN, TRY  # noqa: E402
from site_content import MODELS  # noqa: E402

from pymacro102._model import Model  # noqa: E402

FOLDER = ROOT / "notebooks" / "reference"


def last(model, letter, **span):
    return model.simulate(**span).data[letter].iloc[-1]


def test_every_function_and_every_command_has_its_own_notebook():
    assert {f.stem for f in FOLDER.glob("*.ipynb")} == {slug(n) for n in functions()} | {f"command-{c}" for c in COMMANDS} | {f"facts-{n}" for n in pm.facts.__all__}
    public = {n for n in vars(Model) if not n.startswith("_") and callable(getattr(Model, n))}
    assert public - {"solve", "share_limit"} == set(COMMANDS)  # these two are for the graphs, and not for students
    listed = {n for n in functions() if not n.startswith("learn.")}
    assert listed | {"learn", "facts"} == set(pm.__all__)
    assert {n.removeprefix("learn.") for n in functions() if n.startswith("learn.")} == set(pm.learn.__all__)


@pytest.mark.parametrize("name", made.names())
def test_a_notebook_shows_the_function_alone(name):
    rows = made.rows(name)
    assert (FOLDER / f"{slug(name)}.ipynb").read_text(encoding="utf-8") == nbformat.writes(build(rows)) + "\n"
    code = [r[1] for r in rows if not isinstance(r, str)]
    text = "\n".join(r for r in rows if isinstance(r, str))
    assert rows[0].startswith("# ") and f"reference/{slug(name)}.ipynb" in rows[0]
    plain = name.removeprefix("command.")
    called = f".{plain}(" if name.startswith("command.") else f"pm.{name}("
    assert sum(called in c for c in code) >= 3 or name.startswith("learn.") and called in code[1]
    assert "Your turn" in text and code[-1].startswith("help(pm.")
    assert "—" not in text and len(code) >= 6
    for i, row in enumerate(rows[1:], 1):  # words stand between two cells
        assert isinstance(row, str) or isinstance(rows[i - 1], str), row


def test_the_answer_of_the_solow_model():
    assert set(TRY) == set(MODELS)
    one = TRY["solow"]
    before = eval(f"pm.solow({one.start})")  # noqa: S307
    after = eval(f"before.change({one.change})", {"before": before})  # noqa: S307
    assert (after["y"], last(after, "y", years=20), after["y*"]) == pytest.approx((2, 2.34, 2.45), abs=0.005)
    usual, written = before.table().data, eval(f"pm.solow({one.written})").table().data  # noqa: S307
    assert usual.equals(written)


def test_the_answers_of_the_models_that_a_student_types():
    one = LEARN["solow"]
    typed = pm.learn.solow(one.text)
    new = typed.change(one.change)
    assert new["k*"] == pytest.approx(22.6, abs=0.05) and last(new, "y", years=1500) == pytest.approx(2.83, abs=0.005)
    assert "≠" not in typed.check().text and "≠" in typed.change(one.wrong).check().text
    people = pm.learn.solow(one.more[2])
    assert people["k*"] == pytest.approx(8) and "≠" not in people.check().text
    own = pm.learn.model(OWN.text)
    grows, stops = (m.simulate(years=300).data["y"] for m in (own, own.change(OWN.change)))
    assert grows.pct_change().iloc[-1] == pytest.approx(1.02**1.5 - 1, abs=1e-4)  # three halves of the growth of A
    assert stops.pct_change().iloc[50] < 0.001 and stops.iloc[-1] == pytest.approx(2, abs=1e-6)


def test_every_example_in_the_help_is_code():
    """An example needs two spaces before its words, and a sentence with the name of a function is no example."""
    from build_site import functions, help_of

    for name in functions():
        for source, _words in help_of(name)["examples"]:
            compile(source, name, "exec")
            assert "  " not in source.strip().split("\n")[0], (name, source)
