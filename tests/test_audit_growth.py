"""Errors that an audit found in the models of Chapters 3, 4, and 5. Each sentence is tested against a calculation of its own."""

import math
import random
import re
import sys

import numpy as np
import pytest
from helpers import ROOT, moved

import pymacro102 as pm

sys.path.insert(0, str(ROOT / "tools"))

from build_notebook import LESSONS, NOTEBOOKS  # noqa: E402
from reference_content import COMMANDS, LEARN  # noqa: E402
from site_content import MODELS  # noqa: E402

NUMBER = r"(−?\d[\d,]*(?:\.\d+)?)"


def number(text: str) -> float:
    return float(text.replace("−", "-").replace(",", ""))


def places(graph, some: int, seed: int = 3):
    """Each slider at its ends, and some moves of all sliders at once."""
    chance, sliders = random.Random(seed), graph._picture.sliders
    ends = [{s["letter"]: s["values"][i]} for s in sliders for i in (0, -1)]
    for now in [{}, *ends, *({s["letter"]: chance.choice(s["values"]) for s in sliders} for _ in range(some))]:
        yield now, moved(graph, now)


def step(graph, name: str) -> str:
    return next((s["text"] for s in graph.steps if name in s["name"]), "")


def words(name: str, notebooks=NOTEBOOKS) -> str:
    return "\n".join(r for r in notebooks[name] if isinstance(r, str))


# The Solow model ------------------------------------------------------------------------------------------


def test_with_population_growth_net_investment_is_not_the_change_of_capital_per_person():
    """In the steady state with n = 0.02, investment is 0.8, and depreciation takes away only 0.64."""
    people = pm.solow(d=0.08, n=0.02)
    assert people.s * people["y*"] - people.d * people["k*"] == pytest.approx(people.n * people["k*"]) == pytest.approx(0.16)
    for model in (people, people.change(n=0.03), people.change(k0=3), people.change(s=0.6, n=0.01)):
        for g in ("diagram", "transition"):
            graph = model.plot(g)
            told = " ".join([graph.text, *(f"{s['name']} {s['text']}" for s in graph.steps), *(str(t.hovertemplate) for t in graph.figure.data), repr(model.table()), repr(model.equations())])
            assert "et investment" not in told
    assert "Net investment is zero: this is the steady state" in pm.solow().plot().text
    assert "change in capital per person" in LEARN["solow"].more[2] and "net investment" not in LEARN["solow"].more[2]


@pytest.mark.parametrize("start", [{}, {"k0": 1}, {"k0": 30}, {"d": 0.08, "n": 0.02}])
def test_the_steps_of_the_diagram_agree_with_the_years(start):
    graph = pm.solow(**start).plot()
    for now, here in places(graph, 40):
        v = here._state.now
        wear, k = v["d"] + v.get("n", 0), [v["k"]]
        for _ in range(21):
            k.append(k[-1] + v["s"] * v["A"] * k[-1] ** (1 / 3) - wear * k[-1])
        rest, gaps = (v["s"] * v["A"] / wear) ** 1.5, np.diff(k)
        way = step(here, "The whole transition")
        if way:  # the lines come closer from the first year on, or only later
            assert ("distance between the two lines becomes larger" in way) == (gaps[1] > gaps[0] > 0), now
            assert ("falls, and" in way) == (gaps[0] < 0), now
        end = here.steps[-1]["text"]
        if "The transition is long" in end:
            assert abs(k[20] - rest) > 0.099 * min(rest, abs(k[0] - rest)), now
        if "close to the steady state" in end:
            assert abs(k[20] / rest - 1) < 0.101 and abs(k[20] - rest) < 0.101 * abs(k[0] - rest), now


def test_an_economy_that_stands_still_is_not_in_transition():
    assert "does not move" in pm.solow().plot().text and "follow the transition" not in pm.solow().plot().text
    assert "does not move" in pm.solow(d=0.08, n=0.02).plot().text
    for year in (0, 60):  # also at the end of the path, where net investment is almost zero
        assert "follow the transition" in moved(pm.solow(k0=2.7).plot(), {}, year).text
    asked = pm.solow().plot("transition").text
    assert "is in its steady state" in asked and "Is output per person" not in asked
    assert "hardly changes" in pm.solow(k0=7.9).plot("transition").text  # it still grows a little


def test_the_golden_rule_and_its_neighbors():
    graph = pm.solow().plot("golden rule")
    best = (2 / 3) * (1 / 3 / 0.1) ** 0.5
    for s in graph._picture.sliders[0]["values"]:
        text = moved(graph, {"s": s}).text
        if s == 0.4:
            continue
        assert "This is the golden rule" not in text, s
        c = (1 - s) * (s / 0.1) ** 0.5
        assert ("almost at its highest" in text) == (c > 0.99 * best), s
        assert ("above" if s > 1 / 3 else "below") + " the golden rule" in text, s
        if "would be" in text:  # two numbers that a reader can tell apart
            assert f"{c:.2f}" != f"{best:.2f}"
    assert "This is the golden rule" in moved(graph, {"s": 1 / 3}).text


def test_old_lines_for_the_steady_state_get_a_warning():
    lines = ["y = A k^(1/2)", "k* = (s A / d)^2", "y* = s A^2 / d", "r* = 1/2 × d / s"]
    m = pm.solow()
    assert "r* still belongs" in m.change(*lines[:3]).plot().text and "y* and r* still belong " in m.change(*lines[:2]).plot().text
    assert "k*, y*, and r*" in m.change(lines[0]).plot().text
    right = m.change(*lines)
    assert "belong" not in right.plot().text and right["r*"] == pytest.approx(0.5 * right["y*"] / right["k*"])
    assert "r* = 1/2" in next(c for name, _, c in COMMANDS["change"].cells if name == "Another equation")
    assert "belong" not in pm.solow().change(s=0.6).plot().text + pm.solow(n=0.02).plot().text


def test_two_economies_have_a_name_in_every_sentence():
    text = pm.solow(k0=1).compare(pm.solow(k0=1, s=0.15, name="Mainland")).plot().text
    assert "output per person of Islandia grows by 9.1 percent, and output per person of Mainland grows by 1.6 percent" in text
    text = pm.growth(g=0.01, y0=10).compare(pm.growth(g=-0.03, y0=5, name="Mainland")).plot().text
    assert "Income of Islandia grows by 1 percent a year, so it doubles every 69.7 years. Income of Mainland falls by 3 percent a year" in text


# Constant growth ------------------------------------------------------------------------------------------


@pytest.mark.parametrize("g", [0.02, 0.08, 0.002, -0.01])
def test_no_doubling_time_for_an_income_that_falls(g):
    model = pm.growth(g=g)
    path, curve = model.plot("path"), model.plot("doubling time")
    for now in (-0.06, -0.01, 0, 0.002, 0.01, 0.03, 0.1, 0.12):
        years = math.inf if now == 0 else abs(math.log(2) / math.log(1 + now))
        for graph in (path, curve):
            here = moved(graph, {"g": now})
            told = [here.text, *(s["text"] for s in here.steps)]
            assert not any("−" in t.split(" to ")[-1] for t in re.findall(r"doubling time [^.]*? from [−\d.]+ to [−\d.]+", " ".join(told)))
            if now < 0:
                assert "halve" in here.text and f"{years:.1f}".removesuffix(".0") in here.text and "grows more slowly" not in " ".join(told)
            elif now == 0:
                assert "does not change" in here.text
            elif graph is path or now != g:
                assert "halve" not in here.text and f"{years:.1f}".removesuffix(".0") in here.text
        late = number(re.search(rf"After 100 years, it is {NUMBER}", moved(path, {"g": now}).text)[1])
        assert late == pytest.approx(6 * (1 + now) ** 100, rel=0.02) and late > 0
        inside = 0.005 <= now <= 0.1
        assert now == g or ("moves along the curve" in moved(curve, {"g": now}).text) == (inside and 0.005 <= g <= 0.1)
    assert min(curve._picture.sliders[0]["values"]) >= min(0.005, g)


def test_the_words_for_a_growth_rate_below_zero():
    for old, new, said in [(0.02, -0.01, "Income falls now"), (-0.01, -0.03, "Income falls faster"), (-0.03, -0.01, "Income falls more slowly"), (-0.01, 0.02, "Income grows now, and it fell before"), (0.03, 0.02, "Income grows more slowly")]:  # fmt: skip
        for g in ("path", "doubling time"):
            assert said in " ".join(s["text"] for s in pm.growth(g=old).change(g=new).plot(g).steps)
    assert "time until income halves" in repr(pm.growth(g=-0.01).table()) and "halves" not in repr(pm.growth().table())
    assert "time until income halves" in repr(pm.growth().change(g=-0.01).table())
    assert "Move g from 0.02 to 0.04" in pm.growth().plot("doubling time").text


# The production model -------------------------------------------------------------------------------------


def test_the_same_capital_per_person_with_another_productivity():
    graph = pm.production().plot("per person")
    text = moved(graph, {"K": 2, "L": 2, "A": 2}).text
    assert "rises from 1 to 2" in text and "GDP per person is the same" not in text and "K and L together change nothing" in text
    assert "so GDP per person is the same" in moved(graph, {"K": 2, "L": 2}).text


def test_another_exponent_gives_the_curve_another_form():
    text = step(moved(pm.production().plot("per person"), {"α": 0.6}), "Another form")
    assert "higher than before above k = 1, and lower below k = 1" in text and "shift" not in text
    for economy in ({}, {"K": 8, "L": 64}):
        m = pm.production(**economy)
        for g, x, other in (("capital market", "K", "L"), ("labor market", "L", "K")):
            graph = m.plot(g)

            def product(q, v, x=x, other=other):
                return v["α"] * v["A"] * (v[other] / q) ** (1 - v["α"]) if x == "K" else (1 - v["α"]) * v["A"] * (v[other] / q) ** v["α"]

            for now, here in places(graph, 25):
                v, start = here._state.now, here._state.start
                old = {**v, "α": start["α"]}
                right = here.figure.layout.xaxis.range[1]
                low, high = (product(q, v) - product(q, old) for q in (0.04 * right, right))
                text = step(here, "Another form")
                assert bool(text) == (abs(v["α"] - start["α"]) > 1e-9), now
                if text:
                    assert ("in one part of the picture" in text) == (low * high < 0), now
                    more = product(start[x], v) > product(start[x], old)
                    assert ("is higher than before. The supply" in text) == more, now
                for one in here.steps:  # the two numbers of a gap are never the same
                    if found := re.search(rf"the demand for \w+ is {NUMBER}(?: now)?, and the supply is {NUMBER}(?: now)?\. (Some|Firms)", one["text"]):
                        assert (number(found[1]) > number(found[2])) == (found[3] == "Firms") and found[1] != found[2], (now, one)


# Real countries -------------------------------------------------------------------------------------------


def test_the_capital_output_ratio_holds_the_growth_of_gdp():
    t = pm.data("capital output")
    assert (t.investment_rate / 100 / t.capital_output).median() == pytest.approx(0.08, abs=0.002)
    graph = pm.solow().plot("capital output")
    assert "0.05" in graph.text and "about d = 0.08" not in graph.text  # the question comes before the answer
    assert "about d = 0.08" in moved(graph, {"d": 0.08}).text and "growth rate of GDP" in graph._picture.sliders[0]["words"]
    told = words("ch05-the-solow-growth-model")
    assert "Depreciation differs between countries" not in told and "depreciation plus the growth rate of GDP" in told


def test_investment_rates_that_are_not_plausible_are_left_out():
    t = pm.data("growth").pivot(index="year", columns="country", values="investment_rate")
    assert t.Bermuda.max() > 9000  # the table keeps the number of the source
    for country in ("Bermuda", "Turks and Caicos Islands", "Nicaragua", "Azerbaijan", "Anguilla"):
        graph = pm.solow().plot("investment", country=country)
        seen = [v for line in graph.figure.data for v in line.y if v is not None]
        good = t[country][(t[country] > 0) & (t[country] <= 100)].loc[1990:].mean()
        assert min(seen) > 0 and max(seen) <= 100 and f"{good:.1f}".removesuffix(".0") + " percent of GDP in" in graph.text
        assert "not plausible" in graph._picture.source
    two = pm.solow().plot("investment", country="USA")
    assert two.title == "Investment in the United States and the Philippines" and "in the United States and 18.3 percent in the Philippines." in two.text


def test_catching_up_has_units_and_room_for_every_country():
    gdp = pm.data("growth").pivot(index="year", columns="country", values="gdp_per_person")
    graph = pm.solow().plot("convergence", country="Nigeria")
    low, high = graph.figure.layout.yaxis.range
    for year in range(0, 44, 3):
        here = moved(graph, {}, year)
        dots = next(t for t in here.figure.data if t.mode == "markers")
        assert low < min(dots.y) and max(dots.y) < high
        own = 100 * ((gdp.Nigeria[2023] / gdp.Nigeria[1960 + year]) ** (1 / (63 - year)) - 1)
        said = re.search(rf"(grew|fell) by {NUMBER} percent a year", here.text)
        assert number(said[2]) * (1 if said[1] == "grew" else -1) == pytest.approx(own, abs=0.0501)
        assert year == 0 or "percentage points a year" in here.text
    falls = pm.solow().plot("convergence", country="Central African Republic").text
    assert "fell by" in falls and "by −" not in falls
    assert "US dollars of 2021" in graph.figure.layout.xaxis.title.text
    joined = pm.data("oecd")
    assert joined[joined.in_figure].joined.max() == 1973 < joined[~joined.in_figure].joined.min()


# The words of the notebooks and of the website ------------------------------------------------------------


def test_the_words_of_the_lessons_and_of_the_website():
    assert "by 1.9 percent" in words("ch05-the-solow-growth-model")
    y = pm.solow().change(k0=4).simulate(years=60).data["y"].pct_change()
    assert 100 * y[1] == pytest.approx(1.9, abs=0.05) and y.idxmax() == 1
    lesson = words("can-investment-keep-growth-going", LESSONS)
    assert "growth is a success" not in lesson and "it is only 0.8 percent" in lesson
    assert "almost exactly the growth rate" in words("ch03-an-overview-of-long-run-economic-growth")
    assert "almost exactly the growth rate" in str(MODELS["growth"])
