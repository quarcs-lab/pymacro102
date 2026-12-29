"""What the audit found in the shared parts: the words about lines, the words for two economies, and one rounding everywhere."""

import json
import math
import random
import re
import shutil
import subprocess

import pytest
from economies import ECONOMIES, TWO
from helpers import HERE, moved, page_of, positions_of

import pymacro102 as pm
from pymacro102 import _live
from pymacro102._draw import Drawing
from pymacro102._live import calc
from pymacro102._say import counted, several

needs_node = pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
NUMBER = r"−?\d[\d,]*(?:\.\d+)?"


def said(graph) -> dict[str, str]:
    return {m["name"]: m["text"] for m in graph._scene.resolve(graph._picture.moves)}


def key(graph) -> list[str]:
    return [one["text"] for one in graph._scene.resolve(graph._picture.legend)]


def some_positions(graph, n: int, seed: int = 4) -> list[dict]:
    r = random.Random(seed)
    return [{s["letter"]: r.choice(s["values"]) for s in graph._picture.sliders if r.random() < 0.6} for _ in range(n)]


def browser(expression: str, of: object) -> object:
    code = f"const live = require({json.dumps(str(HERE.parent / 'src/pymacro102/web/live.js'))}); const of = JSON.parse(require('fs').readFileSync(0, 'utf8')); process.stdout.write(JSON.stringify({expression}));"
    return json.loads(subprocess.run(["node", "-e", code], input=json.dumps(of), capture_output=True, text=True, check=True).stdout)


# What a line or a curve did -----------------------------------------------------------------------

CURVES = [  # drawn by the shared part alone, because a model can have words of its own
    ("pm.trade()", "L_s", "p", (0, 1300)), ("pm.consumption(b_max=0)", "y_today", "c_today", (0, 8)), ("pm.consumption()", "y_today", "c_today", (0, 8)),
    ("pm.production()", "K", "Y*", (0, 4)), ("pm.institutions()", "noise", "OLS", (0, 2)), ("pm.is_curve()", "R", "Y_tilde", (0, 10)), ("pm.okun_law()", "Y_tilde", "u", (-5, 5)),
    ("pm.phillips_curve()", "Y_tilde", "π", (-5, 5)), ("pm.exchange_rate()", "i", "E", (0, 0.12)), ("pm.investment()", "K", "q", (0.2, 3)),
    ("pm.stock_price()", "R", "p_s", (0.03, 0.14)), ("pm.government_debt()", "b", "Δb", (0, 400)), ("pm.dsge(W_bar=0.75)", "P", "L", (0.5, 1.5)),
]  # fmt: skip


def curve(call: str, x: str, y: str, ends: tuple):
    return Drawing(eval(call, {"pm": pm})).curve(x, y, ends=ends)


def drawn(graph, scene) -> dict | None:
    """My own look at the two lines that stand in the picture: the dashed one, and the solid one that follows it."""
    data = graph._picture.data
    n = next(i for i, t in enumerate(data) if t.get("line", {}).get("dash") == "dash" and isinstance(t["x"], dict) and t["x"]["$"] == "sweep")
    old, new = scene.resolve(data[n]), scene.resolve(data[n + 1])
    across, up = ("y", "x") if data[n]["x"]["of"] != data[n]["x"]["x"] else ("x", "y")
    points = [p for p in zip(old[across], old[up], new[up]) if all(map(math.isfinite, p))]
    if len(points) < 5:
        return None
    dust, far = 3e-6 * (1 + max(abs(a) for _, a, _ in points)), [b - a for _, a, b in points]

    def slope(k: int) -> float | None:
        (x0, *first), (x1, *last) = points[0], points[-1]
        a, b = first[k], last[k]
        by = (b - a) / (x1 - x0)
        return by if max(abs(p[k + 1] - a - by * (p[0] - x0)) for p in points) < 1e-6 * (1 + abs(a) + abs(b)) else None

    inner = [q for (x, _, _), q in zip(points, far) if abs(x - points[0][0]) > 0.02 * abs(points[-1][0] - points[0][0])]
    return {"up": max(far) > dust, "down": min(far) < -dust, "still": sum(abs(q) < 1e-9 for q in inner) / len(inner), "slopes": (slope(0), slope(1))}


def is_true(claim: str, line: dict) -> bool:
    moved_ = line["up"] or line["down"]
    if claim == "part":
        return moved_ and line["still"] > 0.02
    if claim == "form":
        return line["up"] and line["down"]
    if claim == "shift":
        return moved_ and not (line["up"] and line["down"]) and line["still"] < 0.05
    return None not in line["slopes"] and line["slopes"][0] != line["slopes"][1]


CLAIMS = {"part": r"[Aa] part of the (?:curve|line) moves", "form": r"gets another form", "shift": r"whole (?:curve|line) shifts", "turn": r"whole (?:curve|line) turns"}


@pytest.mark.parametrize("of", CURVES)
def test_the_words_about_a_curve_fit_the_lines_that_are_drawn(of):
    """It shifts, it turns, it gets another form, or only a part of it moves: the story and the steps use the same true word."""
    graph, checked = curve(*of), 0
    for now in positions_of(graph, 0) + some_positions(graph, 14):
        here = moved(graph, now)
        line = drawn(graph, here._scene)
        for claim, words in CLAIMS.items():
            if line and re.search(words, here.text):
                checked += 1
                assert is_true(claim, line), (claim, now, here.text)
        for one in here._walk()[1:]:
            line, claim = drawn(graph, one["scene"]), one["step"]["kind"]
            if line and claim in CLAIMS:
                assert is_true(claim, line), (now, one["text"])
    assert checked


def test_a_change_of_two_letters_has_one_word_for_the_line():
    for model, name, now in (("is_curve", "diagram", {"R": 6, "b": 3}), ("okun_law", "diagram", {"Y_tilde": -2, "slope": 0.8}), ("phillips_curve", "diagram", {"Y_tilde": -2, "ν": 0.8})):
        graph = moved(getattr(pm, model)().plot(name), now)
        assert "turns too" in graph.text and "shifts" not in graph.text
        assert any(s["name"].startswith("Turn") for s in graph.steps)


def test_only_one_part_of_a_curve_with_a_kink_moves():
    price = curve(*CURVES[0])
    for now in ({"L_n": 150}, {"x_n": 200}, {"z_s": 1}):
        graph = moved(price, now)
        assert "Only a part of the curve moves" in graph.text and graph.steps[1]["name"] == "Shift of a part of the curve"
    poor = moved(curve(*CURVES[1]), {"y_future": 6})  # to the left of the kink, c = y
    assert "Only a part" in poor.text and "stays at 1" in poor.text and "at every" not in poor.steps[1]["text"]
    assert "Only a part" in moved(curve(*CURVES[-1]), {"c": 0.7}).text


def test_a_hyperbola_is_no_line():
    """b* = (1 + g) d / (g − i)"""
    graph = moved(pm.government_debt().plot(x="i", y="b*"), {"i": 0.02})
    assert "curve" in graph.text and not re.search(r"\bline\b", graph.text)
    assert "line" in moved(pm.learn.model("a = 2\nx = 3\ny = a x").plot(x="x", y="y"), {"x": 4}).text


# Two lines that cross ------------------------------------------------------------------------------

ALONG, STAYS, OFF = "The change is a movement along the line", "the point stays where it is", "the point is not on it"


def test_no_movement_along_a_line_when_the_equilibrium_stays():
    graph = pm.is_mp().plot()
    assert STAYS in said(moved(graph, {"b": 3}))["MP"]  # R = r_bar, so output is a for every b
    assert all(STAYS in t for t in said(moved(graph, {"i": 8, "π": 3})).values())
    assert ALONG in said(moved(graph, {"i": 8}))["IS"]
    assert all(STAYS in t for t in said(moved(pm.seigniorage().plot(), {"g_Y": 8})).values()) or "curve" in str(said(moved(pm.seigniorage().plot(), {"g_Y": 8})))


def test_with_a_rigid_wage_the_point_leaves_the_supply_line():
    """My own labor market: demand w = a_d − b_d L, supply w = a_s + b_s L, and the wage is not below w_bar."""
    graph, seen = pm.labor_market(w_bar=55).plot(), set()

    def point(v):
        cross = (v["a_d"] - v["a_s"]) / (v["b_d"] + v["b_s"])
        wage = max(v["w_bar"], v["a_d"] - v["b_d"] * cross)
        return (v["a_d"] - wage) / v["b_d"], wage

    for now in [{"a_d": 80}, {"w_bar": 40}, {"w_bar": 70}, *some_positions(graph, 150)]:
        here = moved(graph, now)
        start, end = here._state.start, here._state.now
        (l0, w0), (l1, w1) = point(start), point(end)
        text = said(here)["Labor supply"]
        if l1 < 0 or "does not move" not in text:
            continue
        went, off = abs(l1 - l0) + abs(w1 - w0) > 1e-3, abs(end["a_s"] + end["b_s"] * l1 - w1)
        if 1e-6 < off < 0.02:
            continue  # too near to call
        seen.add((went, off < 1e-6))
        assert (ALONG in text) == (went and off < 1e-6 and abs(start["a_s"] + start["b_s"] * l0 - w0) < 1e-6), (now, text)
        assert (STAYS in text) == (not went), (now, text)
    assert {(True, False), (False, True)} <= seen


def test_a_new_exponent_does_not_shift_a_demand_curve():
    """α A (L / K)^(1 − α) for α = 1/3 and 0.6: lower at K = 4, and higher at K = 12."""
    old, new = ([a * (64 / k) ** (1 - a) for k in (4, 12)] for a in (1 / 3, 0.6))
    assert new[0] < old[0] and new[1] > old[1]
    graph = moved(pm.production(K=8, L=64).plot("capital market"), {"α": 0.6})
    assert "another form" in said(graph)["Demand for capital"]
    assert not any("whole" in s["text"] for s in graph.steps[1:])


# Two economies ---------------------------------------------------------------------------------------


@pytest.mark.parametrize("call", TWO)
def test_two_economies_have_no_before(call):
    graph = eval(call, {"pm": pm}).plot()
    if not graph._state.named:
        return
    one, two = graph._state.name, graph._state.start_name
    for now in positions_of(graph, 3):
        here = moved(graph, now)
        text = here.text
        if not here._scene.moved("any"):
            continue  # a slider made both economies the same
        shared = [t for t in re.split(r"(?<=\.) ", text) if t.startswith("With ") or " has " in t]
        assert shared and (one in text and two in text or "in both economies" in text), text
        assert not re.search(r"as before|than before|\bbefore\b|without the change", " ".join(shared)), text
        assert all(t.count(name) <= 1 for t in shared for name in (one, two)), text


def test_the_same_result_is_in_both_economies():
    text = pm.solow(k0=1).compare(pm.solow(k0=1, s=0.15, name="Mainland")).plot().text
    assert "output per person in year 0 is 1 in both economies" in text and "1 instead of 1" not in text
    text = pm.bathtub(u0=0.05).compare(pm.bathtub(name="United States")).plot().text
    assert "in both economies" in text
    debt = pm.government_debt().compare(pm.government_debt(i=0.05, name="United States")).plot().text
    assert re.search(r"is 147\.2 percent in Islandia and 338 percent in the United States", debt)


def test_the_key_says_that_a_named_economy_has_other_numbers():
    graph = pm.as_ad(m=2, o=3, name="Strict").compare(pm.as_ad(m=0.1, o=3, name="Patient")).plot()
    assert "solid: Strict" in key(graph)
    assert "solid: Strict, with m = 0.5" in key(moved(graph, {"m": 0.5}))
    assert "solid: Strict, with o = 1 and m = 0.5" in key(moved(graph, {"m": 0.5, "o": 1}))
    assert "solid: Strict, with other numbers" in key(moved(graph, {"m": 0.5, "o": 1, "b": 1}))
    assert "opened" not in page_of(pm.as_ad().plot())["state"]


# Numbers in sentences ----------------------------------------------------------------------------------


def test_nothing_rises_from_a_number_to_the_same_number():
    r = random.Random(8)
    graphs = [eval(calls[1], {"pm": pm}).plot(g) for calls in ECONOMIES.values() for g in list(eval(calls[1], {"pm": pm}).graphs)[:2]]
    near = moved(pm.solow(d=0.08, n=0.02).change(n=0.03).plot("output"), {"s": 0.12, "d": 0.035})
    texts = [near.text]
    for graph in graphs:
        for _ in range(4):
            now = {s["letter"]: r.choice(s["values"]) for s in graph._picture.sliders if r.random() < 0.5}
            here = moved(graph, now)
            texts += [here.text, *(s["text"] for s in here.steps)]
    pairs = [m for t in texts for m in re.findall(rf"(?:rises?|falls?) from ({NUMBER}) to ({NUMBER})", t)]
    assert len(pairs) > 300 and not [p for p in pairs if p[0] == p[1]]
    assert "stays at about" in near.text


def test_one_and_many():
    scene = pm.solow().plot()._scene
    say = lambda x, *names: scene.resolve(several(x, *names))  # noqa: E731
    assert [say(x, "year") for x in (1, 2, 0.5, 1.001)] == ["1 year", "2 years", "0.5 years", "1 year"]
    assert say(1, "person finds", "people find") == "1 person finds" and say(3, "person finds", "people find") == "3 people find"
    assert counted(1, "year") == "1 year" and counted(75, "year") == "75 years"


@needs_node
def test_both_round_half_up():
    """302.49999999999994 is 302.5 with the dust of a computer."""
    scene = pm.solow().plot()._scene
    numbers = [302.49999999999994, 302.4999, 302.5, -2.5, 0.49999999999999994, 1.005 * 100, 2.675 * 100, 1.15 * 10]
    mine = [scene.resolve(calc("round", x)) for x in numbers]
    assert mine == [303, 302, 303, -3, 1, 101, 268, 12]
    page = page_of(pm.solow().plot())
    recipes = [{"$": "calc", "do": "round", "a": x} for x in numbers]
    assert browser("new live.Scene(of.page.model, null, of.page.state).resolve(of.recipes)", {"page": page, "recipes": recipes}) == mine
    assert _live.times(1, 0.35 * 1.0, "income") == "35 percent of the income"


def test_no_sentence_stands_twice():
    graphs = [pm.fisher(pi_e=5).plot(), pm.currency_peg().plot(), pm.exchange_rate().plot(), pm.trade().plot(), pm.growth().plot()]
    for graph in graphs:
        for now in positions_of(graph, 6):
            found = [t for t in re.split(r"(?<=[.?!]) ", moved(graph, now).text) if t]
            assert len(found) == len(set(found)), (now, found)


def test_the_question_of_the_author_stays():
    assert pm.growth().plot("doubling time").text.startswith("Move g from")


# The sliders -----------------------------------------------------------------------------------------------


@needs_node
def test_a_decimal_comma_gets_an_explanation():
    good, bad = ["5.5", "1,000", "12,345.6", "−1,000", "0"], ["5,5", "1,5", "0,05", "−2,25", "1,00,0", "10,00"]
    answers = browser("of.map((x) => live.numberProblem(x, {}))", good + bad)
    assert answers[: len(good)] == [""] * len(good)
    assert all("point" in a for a in answers[len(good) :])
    assert "5.5 and not 5,5" in answers[len(good)]


@needs_node
def test_a_slider_can_wait_for_several_letters():
    d = Drawing(pm.as_ad(years=8).change(f=4))
    d.model.waits = {"years of a": ("a", "f"), "o": "a", "m": ("x",)}
    assert [d._waits(i) for i in ("years of a", "o", "m", "b")] == [["a", "f"], ["a"], None, None]
    of = {"c": {"needs": ["a", "f"]}, "all": [{"letter": "a"}, {"letter": "f"}], "now": [{"a": 0, "f": 0}, {"a": 0, "f": 4}, {"a": -1, "f": 0}]}
    first, *others = browser("of.now.map((now) => live.waits(of.c, of.all, now))", of)
    assert "Set a or f first" in first and others == ["", ""]
    assert "Set a first" in browser("live.waits({ needs: ['a'] }, of.all, { a: 0 })", of)
