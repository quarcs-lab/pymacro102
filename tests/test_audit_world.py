"""What an audit found in the models of Chapters 18 to 20: each sentence is compared with a calculation of its own."""

import json
import math
import random
import re
import shutil
import subprocess
import sys

import pytest
from helpers import HERE, ROOT, moved, page_of, same

import pymacro102 as pm
from pymacro102._live import fit

sys.path.insert(0, str(ROOT / "tools"))
import chapters
import lessons
import model_pages


def spots(graph, n: int, seed: int = 3) -> list[dict]:
    """Random places of all sliders, and each slider alone at both ends."""
    chance, sliders = random.Random(seed), graph._picture.sliders
    ends = [{s["letter"]: s["values"][i]} for s in sliders for i in (0, -1)]
    return ends + [{s["letter"]: chance.choice(s["values"]) for s in chance.sample(sliders, chance.randint(1, len(sliders)))} for _ in range(n)]


def told(graph) -> str:
    return " ".join([graph.text, *(s["text"] for s in graph.steps)])


def values(graph, letter: str) -> list[float]:
    return next(s["values"] for s in graph._picture.sliders if s["letter"] == letter)


# Trade ----------------------------------------------------------------------------------------------


def world(v: dict) -> dict:
    """World demand and supply of computers meet at p. People spend one half of their income on each good."""
    p_n, p_s = v["x_n"] / v["z_n"], v["x_s"] / v["z_s"]
    low, high = p_n * 0.5, p_s * 2
    for _ in range(200):
        p = (low + high) / 2
        income = v["L_n"] * max(v["x_n"], p * v["z_n"]) + v["L_s"] * max(v["x_s"], p * v["z_s"])
        most = sum(v[f"L_{k}"] * v[f"z_{k}"] for k, own in (("n", p_n), ("s", p_s)) if p >= own)
        low, high = (p, high) if income / (2 * p) > most else (low, p)
    gain = {k: 100 * (max(v[f"x_{k}"], p * v[f"z_{k}"]) / 2 / math.sqrt(p) / (math.sqrt(v[f"x_{k}"] * v[f"z_{k}"]) / 2) - 1) for k in "ns"}
    computers = v["L_n"] * v["z_n"]  # when only the North makes them, and all of the North does
    demand = {k: (v["L_n"] * p_k * v["z_n"] + v["L_s"] * v["x_s"]) / (2 * p_k) for k, p_k in (("n", p_n), ("s", p_s))}
    return {"p": p, "p_n": p_n, "p_s": p_s, "gain": gain, "both s": demand["s"] > computers * (1 + 1e-9), "both n": demand["n"] < computers * (1 - 1e-9)}


def test_trade_says_who_makes_what_and_who_gains():
    graph = pm.trade().plot()
    for now in [*spots(graph, 250), {"L_s": 800}, {"L_s": 160}, {"z_s": 4}, {"z_s": 8, "x_n": 200, "x_s": 60, "z_n": 16}]:
        here = moved(graph, now)
        v, text = here._state.now, here.text
        right = world(v)
        if right["p_n"] > right["p_s"] * (1 + 1e-9):
            assert text.startswith("Here the South has the comparative advantage in computers") and "gains" not in text and here.steps == [], now
            assert not math.isfinite(here._scene.resolve(graph._picture.data[2]["x"][0])), now  # no line of another economy
            continue
        if abs(right["p_n"] - right["p_s"]) > 1e-9:
            assert ("the South makes both goods" in text) == right["both s"] and ("the North makes both goods" in text) == right["both n"], (now, text)
            price = float(re.search(r"price of ([\d.]+) apples", text)[1])
            assert price == pytest.approx(right["p"], abs=0.006), now
        for k, name in (("n", "North"), ("s", "South")):
            found = re.search(rf"person in the {name}, (?:trade|it) is as good as ([\d.]+) percent", text)
            assert (found is None) == (right["gain"][k] < 0.05), (now, text)
            assert found is None or float(found[1]) == pytest.approx(right["gain"][k], abs=0.051), (now, text)


def test_trade_explains_why_the_price_moves_and_why_not():
    assert "South makes both goods" not in told(moved(pm.trade().plot(), {"L_s": 800})) + told(moved(pm.trade().plot("price"), {"L_s": 800}))
    back = told(pm.trade(z_s=5).change(z_s=2).plot())
    assert "Before, the South made both goods" in back and "not what it sells" not in back
    back = told(pm.trade(L_s=100).change(x_n=80).plot())
    assert "Before, the North made both goods" in back and "not what it sells" not in back
    graph = pm.trade().plot()
    for now in spots(graph, 150, 5):
        now = dict([next(iter(now.items()))])
        here = moved(graph, now)
        for s in here.steps:
            if "not what it sells" in s["text"]:
                assert "stays at" in s["text"], (now, s)
    assert "1 computer," in told(moved(graph, {"L_s": 800})) and "1 computers" not in told(moved(graph, {"L_s": 800}))


def test_only_a_part_of_the_price_curve_moves():
    for start in (pm.trade(), pm.trade(x_s=80, z_s=8), pm.trade(L_s=900, z_s=4)):
        graph = start.plot("price")
        for now in spots(graph, 120):
            here = moved(graph, now)
            a, b, text = here._state.start, here._state.now, here.text
            assert "whole curve shifts" not in told(here) and "whole curve turns" not in told(here)
            old, new = ({"slope": v["x_s"] / v["L_n"] / v["z_n"], "n": v["x_n"] / v["z_n"], "s": v["x_s"] / v["z_s"]} for v in (a, b))
            if new["n"] > new["s"] + 1e-9:
                assert text.startswith("Here the South has the comparative advantage in computers") and here.steps == []
                continue
            if min(new["s"] - new["n"], old["s"] - old["n"]) > 1e-9:
                assert ("becomes steeper" in text, "becomes flatter" in text) == (new["slope"] > old["slope"] * 1.000001, new["slope"] < old["slope"] * 0.999999), (now, text)
                for k, part in (("n", "lower"), ("s", "upper")):
                    for way, sign in (("up", 1), ("down", -1)):
                        assert (f"The {part} flat part of the curve moves {way}" in text) == (sign * (new[k] - old[k]) > 1e-9), (now, text)
            if "The curve does not move" in text:
                height = [[max(v["n"], min(v["s"], v["slope"] * x)) for x in range(0, 1300, 20)] for v in (old, new)]
                assert height[0] == pytest.approx(height[1]), now


def test_the_gains_follow_the_ratio_of_the_prices():
    text = pm.trade().plot("gains").text
    assert "further away" not in text and "larger ratio gains more" in text
    page = next(words for name, words, _ in model_pages.PAGES["trade"].graphs if name == "Who gains more?")
    m = pm.trade()
    assert "ratio" in page and "2.5 times" in page and (m["p"] / m["p_n"], m["p_s"] / m["p"]) == (2.5, 2)


def test_the_world_of_trade_is_not_islandia():
    assert "Islandia" not in pm.trade().plot(y="p").title + pm.trade().table().title + pm.trade().plot(x="L_n", y="p").title
    assert "welfare" in repr(pm.trade().table())
    typed = pm.learn.trade(model_pages.LEARNED["trade"].text)
    assert typed.name == pm.trade().name and typed.plot().text == pm.trade().plot().text


def test_the_lesson_about_trade_can_be_done():
    graph = pm.trade().change(x_s=150).plot("consumption")
    assert 8 in values(graph, "z_s")
    assert "Each person consumes 150 apples and 8 computers, and not" in told(moved(graph, {"z_s": 8}))
    assert pm.trade(x_s=150, z_s=8)["w_n"] < pm.trade()["w_n"]


# Exchange rates -------------------------------------------------------------------------------------


def test_the_currency_moves_as_uncovered_interest_parity_says():
    for start in (pm.exchange_rate(), pm.exchange_rate(i=0.08, n=5), pm.exchange_rate(i_w=0.08, n=5), pm.exchange_rate(n=0)):
        graph = start.plot("path")
        for now in spots(graph, 120):
            here = moved(graph, now)
            v, text = here._state.now, here.text
            gap, n = v["i"] - v["i_w"], v["n"]
            jump = 100 * (((1 + v["i"]) / (1 + v["i_w"])) ** n - 1)
            assert "again" not in told(here)
            if abs(jump) > 0.05:
                year = 100 * abs((1 + v["i_w"]) / (1 + v["i"]) - 1)
                words = ("appreciates", "depreciates") if gap > 0 else ("depreciates", "appreciates")
                found = re.search(r"the currency (\w+) by ([\d.]+) percent\. Then it (\w+) by about ([\d.]+) percent a year", text)
                assert (found[1], found[3]) == words and float(found[4]) == pytest.approx(year, abs=0.051), (now, text)
            for s in here.steps:
                if "than without this change" in s["text"]:
                    assert ", as before" not in s["text"], (now, s)
                    if "almost as before" in s["text"]:
                        continue
                    old, new = (float(x) for x in re.search(r"exchange rate is ([\d.]*\d), and not ([\d.]*\d)", s["text"]).groups()[::-1])
                    assert ("it is stronger" in s["text"]) == (new > old), (now, s)
            last = here.steps[-1]["text"] if len(here.steps) > 1 else ""
            if "Each year, the currency" in last and n:
                assert ("Each year, the currency depreciates" in last) == (gap > 0), (now, last)


def test_no_gain_no_reaction():
    text = told(moved(pm.exchange_rate().plot("path"), {"n": 5}))
    assert "react more strongly" not in text and "does not react" in text
    text = told(moved(pm.exchange_rate(n=0).plot("path"), {"i": 0.06}))
    assert "investors buy" not in text and "lasts for zero years" in text


def test_nothing_is_told_twice():
    for graph in (pm.exchange_rate().plot(), pm.currency_peg().plot()):
        for now in spots(graph, 60):
            parts = [x for x in re.split(r"(?<=\.) ", moved(graph, now).text) if x]
            assert len(parts) == len(set(parts)), (now, parts)


def test_a_peg_needs_the_same_return_and_not_the_same_interest():
    text = told(moved(pm.currency_peg(fall=0.1).plot(), {"i_w": 0.06}))
    assert "must pay the same" not in text and "the same expected return" in text and "11.8 percentage points more" in text


def test_the_quotation_of_the_exchange_rate_is_never_a_secret():
    for m in (pm.exchange_rate(), pm.currency_peg()):
        assert "foreign money for one unit of the own currency" in repr(m.table())
    for g in ("interest rate", "path", "long run"):
        assert "foreign money" in pm.exchange_rate().plot(g).figure.layout.yaxis.title.text
    assert "one unit of the own currency buys" in model_pages.PAGES["exchange_rate"].idea and "one unit of the own currency buys" in model_pages.PAGES["currency_peg"].idea


def test_the_price_levels_cancel_out_in_the_real_exchange_rate():
    first = pm.exchange_rate(n=5).plot(x="i", y="RER").steps[0]["text"]
    assert "A change of i_w or n shifts" in first and "P or P_w does not change" in first


def test_purchasing_power_parity_and_uncovered_interest_parity_have_their_names():
    chapter = next(one for one in chapters.LESSONS if one.name.startswith("ch20"))
    for text in (str(chapter), model_pages.PAGES["exchange_rate"].idea, told(pm.exchange_rate().change(pi=0.04).plot("long run")) + told(pm.exchange_rate(n=5).change(i=0.06).plot("path"))):
        assert "purchasing power parity" in text and "uncovered interest parity" in text
    assert "until both investments" not in model_pages.PAGES["exchange_rate"].idea


# Debts ----------------------------------------------------------------------------------------------


def debts(v: dict, years: int = 60) -> list[float]:
    """Debt and GDP in money, year by year."""
    debt, gdp, found = v["b"], 100.0, [v["b"]]
    for _ in range(years):
        gdp *= 1 + v["g"]
        debt = debt * (1 + v["i"]) + v["d"] * gdp / 100
        found.append(100 * debt / gdp)
    return found


def test_the_words_about_government_debt_fit_its_path():
    for start in (pm.government_debt(), pm.government_debt(d=-4), pm.government_debt(b0=0, i=0.05, d=0), pm.government_debt(g=0.08, d=0)):
        graph = start.plot()
        for now in spots(graph, 120):
            here = moved(graph, now)
            v, old, text = here._state.now, here._state.start, here.text
            path = debts(v)
            assert ("converges to a steady state" in text) == (v["g"] > v["i"] + 1e-6) and ("no stable steady state" in text) == (v["i"] > v["g"] + 1e-6), (now, text)
            below = next((t for t, b in enumerate(path) if b < -1e-9), None)
            found = re.search(r"From year (\d+) on, the ratio is below zero", text)
            assert (int(found[1]) if found else None) == below, (now, text)
            if set(now) == {"i"} and v["i"] != old["i"]:
                other, last = debts(old), here.steps[-1]["text"]
                gaps = [a - b for a, b in zip(path, other, strict=True)][1:]
                if "in every later year" in last:
                    assert min(gaps) > 0 if v["i"] > old["i"] else max(gaps) < 0, (now, last)
                    assert ("raises" in last) == (v["i"] > old["i"])
                elif "changes nothing" in last:
                    assert max(abs(x) for x in gaps) < 1e-6
                else:
                    assert below or min(other) < 0, (now, last)
            assert "effect becomes larger with time" not in told(here)


def test_no_steady_state_when_the_interest_rate_is_not_below_growth():
    for m, rest in ((pm.government_debt(i=0.05), "b*"), (pm.foreign_debt(r=0.05), "f*"), (pm.government_debt(i=0.04), "b*")):
        assert math.isnan(m[rest]) and "no steady state to which the ratio converges" in repr(m.table())
        assert "does not converge to this number" in repr(m.steps())
    calm = pm.government_debt()
    assert calm["b*"] == pytest.approx(208) and "no steady state" not in repr(calm.table())
    assert "no steady state to which" in repr(calm.compare(pm.government_debt(b0=60, i=0.05, g=0.03, d=1)).table())
    found = calm.simulate(i=[0.03, 0.04, 0.05]).data["b*"]
    assert found[0.03] == pytest.approx(208) and found.isna().sum() == 2
    assert calm.simulate(d=[1, 2]).data["b*"].tolist() == pytest.approx([104, 208])
    assert calm.simulate(years=3, i={1: 0.05}).data["b*"].isna().tolist() == [False, True, False, False]
    typed = pm.learn.government_debt(model_pages.LEARNED["government_debt"].text).change(i=0.05)
    assert "≠" not in typed.check().text and "b* has no value here" in typed.check().text


def test_the_steady_state_against_the_interest_rate_is_a_curve_that_ends():
    graph = pm.government_debt().plot(x="i", y="b*")
    for now in spots(graph, 80):
        here = moved(graph, now)
        v, text = here._state.now, told(here)
        if v == here._state.start:
            continue
        assert "same line" not in text and "?" not in text, (now, text)
        if v["i"] > v["g"] - 1e-9:
            assert "it has no steady state here" in text and here.steps == [], (now, text)
        elif v["i"] != 0.03 or v["g"] != 0.04 or v["d"] != 2:
            right = (1 + v["g"]) * v["d"] / (v["g"] - v["i"])
            if found := re.search(r"in the steady state (?:rises|falls) from 208 to (−?[\d,.]+) percent\.", here.text):
                assert float(found[1].replace("−", "-").replace(",", "")) == pytest.approx(right, abs=0.01), now
    again = moved(pm.government_debt(i=0.05).plot(x="i", y="b*"), {"i": 0.03}).text
    assert "the ratio converges again" in again and "208 percent" in again and "−208" not in again


def test_a_surplus_is_not_a_smaller_deficit():
    graph = pm.government_debt(d=-3).plot()
    for d, right in ((-5, "surplus is larger"), (-1, "surplus is smaller"), (0, "surplus is smaller"), (2, "surplus becomes a deficit")):
        assert right in told(moved(graph, {"d": d})), d
    for d, right in ((4, "deficit is larger"), (0, "deficit is smaller"), (-2, "deficit becomes a surplus")):
        assert right in told(moved(pm.government_debt().plot(), {"d": d})), d


def test_the_dynamics_have_no_words_about_time():
    for m in (pm.government_debt(), pm.foreign_debt(f0=-0.5)):
        for now in spots(m.plot("dynamics"), 40):
            assert not re.search(r"with time|later year|every year", told(moved(m.plot("dynamics"), now))), now
    assert "Where does the line cross zero" not in pm.government_debt(i=0.05).plot("dynamics").text
    text = moved(pm.foreign_debt().plot("dynamics"), {"nx": -0.05}).text
    assert "the ratio falls: compared with its GDP, the country owes more" in text


def test_both_rates_are_nominal():
    assert "nominal interest rate" in repr(pm.government_debt().table()) and "growth rate of nominal GDP" in repr(pm.government_debt().table())
    for name in ("government_debt", "foreign_debt"):
        assert "growth rate of nominal GDP" in model_pages.LEARNED[name].text
    assert "both nominal" in model_pages.PAGES["government_debt"].idea


# Questions and texts --------------------------------------------------------------------------------


@pytest.mark.parametrize("graph, right, wrong", [
    (lambda: pm.government_debt(i=0.05).plot(), "Move i below g", "Move i above g"),
    (lambda: pm.government_debt(i=0.04).plot(), "and then below it", "still converge"),
    (lambda: pm.exchange_rate(i=0.06, n=5).plot("path"), "Why does the currency depreciate after its jump", "Raise i"),
    (lambda: pm.exchange_rate(i=0.05, i_w=0.06).plot("path"), "Why does the currency appreciate after its fall", "Raise i"),
    (lambda: pm.exchange_rate(i=0.08, i_w=0.08).plot("path"), "Move i above i_w", "0.06"),
    (lambda: pm.exchange_rate(pi=0.04).plot("long run"), "Move pi to 0.02", "Move pi to 0.04"),
    (lambda: pm.trade(L_s=800).plot(), "When do both countries gain", "move L_s to 600"),
    (lambda: pm.trade(L_s=700).plot(), "move L_s up", "move L_s to 600"),
    (lambda: pm.trade(L_s=800).plot("gains"), "When does the North gain more", "then to 800"),
    (lambda: pm.trade(x_s=80, z_s=8).plot(), "Move z_s down", "L_s"),
    (lambda: pm.trade(z_s=1).plot("price"), "What happens to the price", "When is the South so large"),
    (lambda: pm.currency_peg(P_w=100).plot("price level"), "Move P_w up", "from 92"),
    (lambda: pm.foreign_debt(nx=0.05).plot(), "a trade deficit", "a trade surplus"),
    (lambda: pm.foreign_debt(r=0.05).plot(), "Move r below g", "steady state?"),
])  # fmt: skip
def test_the_question_fits_the_numbers_of_the_economy(graph, right, wrong):
    text = graph().text
    assert right in text and wrong not in text, text


def test_a_slider_can_do_what_the_question_asks():
    graph = pm.currency_peg().plot("price level")
    assert "from 92 to 115" in graph.text and 115 in values(graph, "P_w") and pm.currency_peg(P_w=115)["P"] == pytest.approx(125)


def test_the_words_of_chapters_and_lessons():
    ch18, ch19 = (str(next(one for one in chapters.LESSONS if one.name.startswith(k))) for k in ("ch18", "ch19"))
    assert "debt now grows by itself" not in ch18 and "**ratio** now grows by itself" in ch18 and "just as much as the deficit adds" not in ch18
    assert "moves away from the steady state" not in ch18 and "above zero at every ratio" in ch18
    assert "percent more of both goods without trade" in ch19
    stories = {one.name: str(one) for one in lessons.STORIES}
    assert "n=10" not in stories["should-a-country-fix-its-exchange-rate"] and "Each person in the North gains" not in stories["who-gains-from-trade"]
    start, end = (moved(pm.exchange_rate(pi=0.2).plot("long run"), {}).figure.data[1].y[t] for t in (0, 10))
    assert round(100 * end / start) == round(100 * (1.02 / 1.2) ** 10) == 20


# The browser ----------------------------------------------------------------------------------------


def graphs() -> dict:
    found = {f"{k} {g}": m.plot(g) for k, m in {"trade": pm.trade(), "equal": pm.trade(x_s=80, z_s=8), "exchange": pm.exchange_rate(i=0.08, n=3), "peg": pm.currency_peg(), "debt": pm.government_debt(), "surplus": pm.government_debt(d=-3), "foreign": pm.foreign_debt()}.items() for g in m.graphs if g not in m.worlds}
    return found | {"b* and i": pm.government_debt().plot(x="i", y="b*"), "b* and d": pm.government_debt().plot(x="d", y="b*"), "f* and nx": pm.foreign_debt().plot(y="f*"), "RER": pm.exchange_rate(n=5).plot(x="i", y="RER")}


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_the_browser_shows_the_same():
    jobs, mine, pages, walks, steps = [], [], [], [], []
    for n, (name, graph) in enumerate(graphs().items()):
        p = graph._picture
        pages.append(page_of(graph))
        for now in spots(graph, 6, 11):
            here = moved(graph, now)
            jobs.append({"page": pages[-1], "now": now, "year": None})
            data, layout = here._scene.resolve(p.data), here._scene.resolve(p.layout)
            mine.append((f"{name} {now}", {"title": here.title, "story": here.text, "data": data, "layout": layout, "legend": fit(data, layout, here._scene.resolve(p.legend or [])), "moves": here._scene.resolve(p.moves or [])}))
            if graph.has_steps:
                walks.append({"page": n, "now": now})
                steps.append([(s["name"], s["text"]) for s in here.steps])
    done = subprocess.run(["node", HERE / "live.js"], input=json.dumps(jobs), capture_output=True, text=True, check=True)
    for (name, a), b in zip(mine, json.loads(done.stdout), strict=True):
        same(a, b, name)
    done = subprocess.run(["node", HERE / "steps.js"], input=json.dumps({"pages": pages, "jobs": walks}), capture_output=True, text=True, check=True)
    for job, a, b in zip(walks, steps, json.loads(done.stdout), strict=True):
        assert a == [(s["name"], s["text"]) for s in b], job
