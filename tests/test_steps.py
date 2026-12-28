"""One change, step by step: the words agree with the numbers, the picture keeps its size, and the browser tells the same."""

import json
import math
import re
import shutil
import subprocess

import pytest
from helpers import FULL, HERE, all_graphs, moved, page_of, positions_of, same

import pymacro102 as pm

STEPS = {name: g for name, g in all_graphs().items() if g.has_steps}
NUMBER = r"(−?\d[\d,]*(?:\.\d+)?)"


def number(text: str) -> float:
    return float(text.replace("−", "-").replace(",", ""))


def test_the_main_graphs_have_steps():
    for g in ("diagram", "output", "transition", "growth", "golden rule"):
        for model in (pm.solow(), pm.solow(d=0.08, n=0.02)):
            assert model.plot(g).has_steps, g
            changed = model.change(s=0.6).plot(g)
            assert len(changed.steps) > 1, g


@pytest.mark.parametrize("name", STEPS)
def test_the_words_have_no_hole_and_agree_with_their_own_numbers(name):
    graph = STEPS[name]
    for now in positions_of(graph, 6):
        here = moved(graph, now)
        walk, axes = here._walk(), set()
        for one in walk:
            text, where = one["text"], (now, one["name"], one["text"])
            assert text.endswith(".") and not re.search(r"\?|  | \.|\.\.|None|\bnan\b|: \.|, \.", text), where
            for way, a, b in re.findall(rf"(rises|falls) from {NUMBER} to {NUMBER}", text):
                assert (number(b) > number(a)) if way == "rises" else (number(b) < number(a)), where
            for a, b in re.findall(rf"goes from {NUMBER} to {NUMBER}", text):
                assert a != b, where
            data, layout, _ = here._step_picture(one)
            axes.add(json.dumps([v["range"] for k, v in sorted(layout.items()) if k[1:5] == "axis" and "range" in v]))
            for t in data[len(graph._picture.data) :]:  # what the step adds
                if t.get("visible") is not False and t.get("type", "scatter") == "scatter":
                    assert all(math.isfinite(v) for v in [*t["x"], *t["y"]] if isinstance(v, (int, float))), where
        assert len(axes) < 2, f"{now}: the picture changes its size"


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node")
def test_the_browser_tells_the_same_steps():
    pages, jobs, mine = [], [], []
    for n, graph in enumerate(STEPS.values()):
        pages.append(page_of(graph))
        for now in positions_of(graph, 1)[-2:]:
            jobs.append({"page": n, "now": now})
            here = moved(graph, now)
            mine.append([(one, here._step_picture(one)) for one in here._walk()])
    run = subprocess.run(["node", HERE / "steps.js"], input=json.dumps({"pages": pages, "jobs": jobs}), capture_output=True, text=True, check=True)
    for job, python, browser in zip(jobs, mine, json.loads(run.stdout), strict=True):
        where = f"{list(STEPS)[job['page']]} {job['now']}"
        assert [(one["name"], one["text"]) for one, _ in python] == [(b["name"], b["text"]) for b in browser], where
        for (_, (data, layout, _)), b in zip(python, browser, strict=True):
            same(data, b["data"], where)
            same(layout, b["layout"], where)


def names(model, graph=None) -> list[str]:
    return [s["name"] for s in model.plot(graph).steps]


def test_the_order_of_a_rise_in_the_investment_rate():
    """Shift first, then net investment, then the transition year by year along both lines, then the new steady state."""
    assert names(pm.solow().change(s=0.6)) == [
        "Start: the economy is in its steady state",
        "Shift of the investment curve",
        "Net investment is not zero at the old steady state",
        "Year 1: a movement along both lines",
        "Year 2: a movement along both lines",
        "The whole transition: along both lines",
        "The new steady state",
    ]


def test_depreciation_and_population_turn_the_straight_line():
    assert names(pm.solow().change(d=0.15))[1] == "Turn of the depreciation line"
    found = pm.solow().change(n=0.05).plot().steps
    assert found[1]["name"] == "Turn of the (n + d) k line" and "population grows faster" in found[1]["text"]
    both = names(pm.solow(d=0.08, n=0.02).change(n=0.04, d=0.06))
    assert both[1] == "The (n + d) k line stays" and both[-1] == "The economy is in its steady state"


def test_an_earthquake_shifts_no_line():
    steps = pm.solow().change(k0=4).plot().steps
    assert steps[1]["name"] == "Another capital stock, the same lines" and "k0 goes from 8 to 4" in steps[1]["text"]
    assert steps[-1]["name"] == "The same steady state" and not any("Shift" in s["name"] for s in steps)


def test_a_change_is_a_level_effect():
    for change in ({"s": 0.6}, {"A": 1.5}, {"d": 0.15}, {"n": 0.03}):
        assert names(pm.solow().change(**change), "transition")[-1] == "A level effect, not a growth effect"
    assert names(pm.solow().change(k0=4), "transition")[-1] == "No effect in the long run"


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node")
def test_the_buttons_walk_through_the_steps():
    page = page_of(pm.solow().change(s=0.6).plot())
    run = subprocess.run(["node", HERE / "buttons.js"], input=json.dumps({"page": page, "slider": "d", "to": 0}), capture_output=True, text=True, check=True)
    seen = json.loads(run.stdout)
    assert seen[0]["name"] is None and seen[1]["name"].startswith("Start") and seen[2]["name"] == "Shift of the investment curve"
    assert seen[0]["panels"] == ["x", "x2"] and seen[2]["panels"] == ["x"] and seen[-1]["panels"] == ["x", "x2"]
    assert "<i>k</i>" in seen[2]["equations"]  # the equation of a whole line


def test_a_graph_can_open_with_the_steps():
    graph = pm.solow().change(s=0.6).plot(steps=True)
    assert page_of(graph)["steps"]["open"] is True
    assert page_of(pm.solow().plot())["steps"]["open"] is False
    with pytest.raises(ValueError, match="no steps"):
        pm.solow().plot("convergence", steps=True)


def test_a_typed_model_with_other_equations_gets_no_ready_words():
    typed = pm.learn.solow(FULL.replace("^(1/3)", "^(1/2)"))
    assert not typed.change(s=0.5).plot().has_steps
