"""The pages and the gallery of pm.facts: every function has a page, every graph and measure stands on it, and every figure of the book runs."""

from __future__ import annotations

import contextlib
import inspect
import io
import re
import sys

import pytest
from test_facts import BOOK, ROOT

import pymacro102 as pm
from pymacro102._live import Graph
from pymacro102.facts import _files

sys.path.insert(0, str(ROOT / "tools"))

from facts_pages import FACTS  # noqa: E402
from facts_site import HOMES, NOT_COPIED, drawn, wide  # noqa: E402
from figures import MORE, figures  # noqa: E402

GUIDE = (ROOT / "docs" / "choose-data.qmd").read_text(encoding="utf-8")


def words_of(name: str) -> str:
    page = FACTS[name]
    return "\n".join([page.idea, page.question, page.own_words, page.yours, *page.care, *(w for head, text, _ in page.graphs for w in (head, text))])


def test_every_function_has_a_page_and_every_chapter_a_place():
    assert list(FACTS) == pm.facts.__all__ and len(FACTS) == 77
    assert sum(len(h.figures) for h in HOMES) == len(figures()) == 150
    assert "big_mac_index" in MORE["20"][0].call


@pytest.mark.parametrize("name", FACTS)
def test_a_page_is_plain_and_complete(name):
    page, text = FACTS[name], words_of(name)
    code = "\n".join([page.call, page.own, *(source for _, _, source in page.graphs)])
    assert not re.search(r"—|–|\b(don't|can't|isn't|it's|doesn't)\b|\w's\b", text.replace("McDonald's", "")), re.findall(r"\w+'\w+|—|–", text)
    assert page.question.endswith("?") and len(page.care) >= 2 and page.yours and len(page.graphs) >= 3
    assert f"pm.facts.{name}(" in page.call and code.count(f"pm.facts.{name}(") >= 4
    assert "Predict:" in text and not re.search(r"Figure \d", text)
    if "data" in inspect.signature(getattr(pm.facts, name)).parameters:
        assert page.own and "data=" in page.own


@pytest.mark.parametrize("f", [*figures(), *MORE["20"]], ids=lambda f: f.number or f.call)
def test_every_figure_of_the_gallery_draws_a_graph(f):
    if BOOK.exists():
        assert isinstance(eval(drawn(f.call), {"pm": pm}), Graph)  # noqa: S307
    assert f.shows[-1] != "." and "the one of" not in f.differs


def test_a_long_call_gets_several_lines_and_stays_the_same_call():
    long = [drawn(f.call) for f in figures() if len(f.call) > 60]
    assert long
    for call in long:
        assert "\n" in wide(call, 48) and re.sub(r"\s|,(?=\n?\))", "", wide(call, 48)) == re.sub(r"\s", "", call)
        compile(wide(call, 48), "call", "eval")


def printed() -> dict[str, str]:
    """Every code box that the website and the notebooks print for pm.facts, as a student copies it."""
    from build_reference_notebooks import facts_rows, figures_rows

    found = {f"gallery {f.number or f.call}": wide(drawn(f.call), 48) for f in [*figures(), *MORE["20"]]}
    for name, page in FACTS.items():
        boxes = [page.call, *(source for _, _, source in page.graphs), page.own, page.call.split(".plot(")[0].split(" = ")[-1] + ".sources()"]
        found[f"page {name}"] = "\n".join(wide(i) for i in boxes if i)
        found[f"notebook {name}"] = "\n".join(r[1] for r in facts_rows(f"facts.{name}")[2:] if not isinstance(r, str))
    for h in HOMES:
        found[f"notebook {h.place}"] = "\n".join(r[1] for r in figures_rows(h)[2:] if not isinstance(r, str))
    return found


PRINTED = printed()


@pytest.mark.parametrize("place", PRINTED)
def test_every_printed_code_box_can_be_copied_and_run(place):
    source = PRINTED[place]
    assert not re.search(r"\(\s*,", source)
    code = compile(source, place, "exec")
    if BOOK.exists() and not place.startswith("notebook"):  # the notebooks print the same calls, and tools/build_reference_notebooks.py --run runs them
        with contextlib.redirect_stdout(io.StringIO()):
            exec(code, {"pm": pm})  # noqa: S102


def test_the_built_pages_have_only_code_that_can_be_copied():
    """The pages of today, when the website is built here."""
    boxes = {f"{f.name} {i}": b for f in (ROOT / "docs" / "facts").glob("*.qmd") for i, b in enumerate(re.findall(r"^```python\n(.*?)^```", f.read_text(encoding="utf-8"), re.M | re.S))}
    for place, source in boxes.items():
        compile(source, place, "exec")


def test_the_site_knows_which_numbers_are_read_from_the_internet():
    if not BOOK.exists():
        pytest.skip("the data folder of the book is not here")
    _files.ONLINE.clear()
    pm.facts.inflation()
    for form in ({}, {"start": "2007-01", "end": "2010-12"}, {"by": "decade"}):
        pm.facts.interest_rate_spreads(**form)
    assert not _files.ONLINE
    pm.facts.interest_rate_spreads(measure="banks")
    assert _files.ONLINE
    _files.ONLINE.clear()
    pm.facts.share_prices_and_earnings()
    assert _files.ONLINE and "does not allow a copy" in NOT_COPIED


def test_the_guide_names_every_shared_argument_and_every_group():
    from pymacro102._groups import group_names

    for word in ("country=", "start=", "end=", "year=", "average=", "form=", "by=", "measure=", "data=", *(f'"{i}"' for i in ("level", "growth", "log", "index", "relative", "change", "region", "income", "decade", *group_names()))):
        assert word in GUIDE, word


def test_the_table_of_groups():
    t = pm.data("groups")
    assert t.set_index("country").loc["Japan", ["OECD", "G7", "euro area"]].tolist() == ["yes", "yes", ""] and len(t) == 217
