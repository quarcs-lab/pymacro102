"""Corrections of the audit for the models of the business cycle: Okun, Phillips, IS, IS/MP, AS/AD, the spiral, and the open economy.

The sweeps compare the sentences with calculations of their own, which do not use the library.
"""

import json
import random
import re
import shutil
import subprocess
import sys

import pytest
from helpers import HERE, ROOT, moved, page_of, positions_of, same

import pymacro102 as pm
from pymacro102._live import fit

N = r"(−?[\d,]+(?:\.\d+)?)"


def at(graph, now=None, year=None, **more):
    return moved(graph, {**(now or {}), **more}, year)


def number(text: str) -> float:
    return float(text.replace("−", "-").replace(",", ""))


def stories(graph) -> str:
    return " ".join([graph.text, *(s["name"] + ": " + s["text"] for s in graph.steps)])


def some(graph, n: int, seed: int = 3):
    chance = random.Random(seed)
    yield from positions_of(graph, 0)
    for _ in range(n):
        yield {s["letter"]: chance.choice(s["values"]) for s in graph._picture.sliders}


# The AS/AD framework ---------------------------------------------------------------------------


def path(v: dict, end: int = 400) -> list[dict]:
    """My own simulation of equations 13.1 to 13.3, 14.2, and 20.10, year by year."""
    b = v["b"] if "b" in v else v["b_i"] + v["b_nx"]
    before, found = v["past π"], []
    for t in range(1, end + 1):
        lasts = t <= v.get("years of a", 1)
        push = (v["a"] - b * v.get("f", 0) + v.get("b_nx", 0) * (v.get("R_w", 0) - v["r_bar"])) if lasts else 0
        o = v["o"] if t == 1 else 0
        p = (before + o + v["ν"] * (push + b * v["m"] * v["π_bar"])) / (1 + b * v["m"] * v["ν"])
        y = push - b * v["m"] * (p - v["π_bar"])
        real = v["r_bar"] + v["m"] * (p - v["π_bar"])
        found.append({"π": p, "Y": y, "i": real + p})
        before = p
    return found


CRISIS = pm.as_ad(b=1, m=1, nu=0.5, years=8).change(a=-2, f=4)


@pytest.mark.parametrize("graph", [pm.as_ad().change(o=2).plot("path"), CRISIS.plot(), pm.as_ad(pi_start=5).change(m=1).plot("loop"), pm.open_economy().change(R_w=7).plot("path")])
def test_the_total_of_all_years_and_the_zero_lower_bound(graph):
    """The sum of all years is (target − past inflation − shock) / ν, and it does not depend on m."""
    seen = set()
    for now in some(graph, 160):
        here, v = at(graph, now), graph._state.now | now
        text = here.text
        if not here._scene.moved("any"):
            continue
        years = path(v)
        total = (v["π_bar"] - v["past π"] - v["o"]) / v["ν"] if v["m"] > 0 else sum(y["Y"] for y in years[:60])
        found = re.search(rf"(?:economy (gains|loses)|would (gain|lose)) {N} percent of the potential output of one year", text)
        if found:
            told = number(found[3]) * (-1 if (found[1] or found[2]).startswith("lose") else 1)
            assert told == pytest.approx(total, abs=0.051), (now, text)
            seen.add("sum")
        elif "add up to zero" in text:
            assert abs(total) < 0.0051 and max(abs(y["Y"]) for y in years[:20]) > 0.0099, (now, text)
            seen.add("zero")
        else:
            assert abs(total) < 0.0051, (now, text)
        low = [y["i"] for y in years[:20]]
        under = re.search(rf"below zero in {N} years?, down to {N} percent", text)
        assert bool(under) == (min(low) < -0.05), (now, text)
        assert ("If the nominal rate could fall below zero" in text) == (bool(under) and ("add up" in text or bool(found))), (now, text)
        if under:
            first_year = v["r_bar"] + v["π_bar"] if v["past π"] == v["π_bar"] else 1  # year 0 counts too
            assert number(under[1]) == sum(i < -0.005 for i in low) + (first_year < -0.005) and number(under[2]) == pytest.approx(min(low), abs=0.051)
            seen.add("zero bound")
    assert len(seen) > 1


def test_two_economies_have_two_names_and_two_stories():
    """asad-2, engine-18"""
    demand, oil = pm.as_ad(a=-2, name="Lower demand"), pm.as_ad(o=2, name="Dearer oil")
    text = demand.compare(oil).plot().text
    first, second = text.split("Dearer oil: ")
    assert first.startswith("Lower demand: in year 1, inflation is 1 percent") and "add up to zero" in first
    assert "inflation is 3 percent" in second and "loses 2 percent" in second
    assert "without the change" not in text and "change" not in pm.open_economy(R_w=7).compare(pm.open_economy(R_w=7, b_nx=0, name="Mainland")).plot().text
    text = pm.as_ad(o=2).change(pi_bar=4, a=1).plot("path").text
    assert "add up to zero" in text and "without the change" not in text
    spiral = pm.deflationary_spiral(a=-1, name="North").compare(pm.deflationary_spiral(a=1, name="South")).plot().text
    assert "North: in year 1" in spiral and "South: in year 1" in spiral and "boom becomes larger" in spiral
    slow = pm.phillips_curve(pi_start=8, Y_tilde=-6, years=2, name="Short").compare(pm.phillips_curve(pi_start=8, Y_tilde=-1.5, years=8, name="Long")).plot().text
    assert "Short: inflation goes from 8 to 5 percent in year 1" in slow and "Long: inflation goes from 8 to 7.3 percent in year 1" in slow and slow.count("loses 12 percent") == 2


OPEN = """R_w = 7
a = {a}, o = 0, b_nx = 1, b_i = 1, pi_bar = 2, m = 0.5, nu = 1, r_bar = 5, past pi = 2
Y_tilde = a + b_nx (R_w - r_bar) - (b_i + b_nx) m (pi - pi_bar)
pi = past pi + nu Y_tilde + o
R = r_bar + m (pi - pi_bar)"""


@pytest.mark.parametrize(("line", "years", "a"), [("", 9, 0), ("", 9, 2), ("years = 3\n", 3, 0), ("years of a = 12\n", 12, -1)])
def test_a_typed_open_economy_has_one_shock(line, years, a):
    """asad-1: the graph, the table, the program, and a prediction agree."""
    typed, short = pm.learn.open_economy(line + OPEN.format(a=a)), pm.open_economy(R_w=7, a=a, years=years)
    mine = [y["π"] for y in path({"R_w": 7, "a": a, "o": 0, "b_nx": 1, "b_i": 1, "π_bar": 2, "m": 0.5, "ν": 1, "r_bar": 5, "past π": 2, "years of a": years}, 20)]
    for found in (typed.simulate(years=20).data["π"], short.simulate(years=20).data["π"], typed.plot("path").figure.data[1].y):
        assert list(found)[1:] == pytest.approx(mine)
    run = subprocess.run([sys.executable, "-c", str(typed.python(years=14)) + "\nprint('last', pi)"], capture_output=True, text=True, check=True)
    assert float(run.stdout.split("last")[-1]) == pytest.approx(mine[13], abs=1e-6)
    assert typed.plot().text == short.plot().text and typed.plot().steps == short.plot().steps
    assert "is 2 in the steady state" in typed.predict(o=0, after="steady state", π="same").text
    assert typed.change("years = 4")["years of a"] == 4 if line else True


def test_a_typed_shock_starts_from_the_calm_economy():
    """engine-7: both forms have the same graph, with the dashed lines and the steps."""
    typed = pm.learn.as_ad("o=2, a=0, pi_bar=2, m=0.5, nu=1, b=2, r_bar=2, past pi=2\nY_tilde = a - b m (pi - pi_bar)\npi = past pi + nu Y_tilde + o")
    assert typed.plot().text == pm.as_ad(o=2).plot().text and "move o" not in typed.plot().text
    assert [s["text"] for s in typed.plot().steps] == [s["text"] for s in pm.as_ad(o=2).plot().steps]


def test_the_questions_fit_the_economy():
    """asad-3, shortrun-10, engine-7"""
    assert "lower a" not in pm.deflationary_spiral(i_bar=0, a=-4, pi_start=1).plot().text
    assert "Can a lower i_bar alone stop this" in pm.deflationary_spiral(i_bar=0, a=-4, pi_start=1).plot().text
    assert "Which value of i_bar would stop this" in pm.deflationary_spiral(i_bar=4, a=-1).plot().text
    assert "Raise i_bar by 3 points" in pm.deflationary_spiral().plot().text
    assert "disinflation" in pm.as_ad(pi_start=5).plot().text and "disinflation" not in pm.as_ad(pi_start=1).plot().text
    assert "R_w up by 2 points" in pm.open_economy(r_bar=7).plot().text and "Oil" not in pm.open_economy().plot().text
    assert "down by 2 points" in pm.is_mp(a=-4).plot().text and "Can a cut" in pm.is_mp(i=1, pi=1, r_bar=2, b=1).plot().text
    assert "to −2" not in pm.okun_law(Y_tilde=-2).plot().text
    assert "move pi_start to 10" not in pm.phillips_curve(pi_start=10, Y_tilde=-2).plot("path").text
    assert "Move Y_tilde to −3" not in pm.okun_law(Y_tilde=-3).plot("cycle").text and "slope of zero" in pm.okun_law(slope=0).plot("cycle").text


def test_every_year_in_which_the_demand_curve_shifts_has_a_step():
    """asad-4, asad-10"""
    graph = pm.as_ad(years=9).change(a=2).plot()
    for years in range(1, 13):
        names = [s["name"] for s in at(graph, {"years of a": float(years)}).steps]
        assert any(n.startswith(f"Year {years + 1}: ") and ("AD" in n or "both" in n) for n in names), (years, names)
    assert "Year 20: the AD curve shifts" in [s["name"] for s in pm.as_ad(years=19).change(a=2).plot().steps]
    steps = pm.as_ad(a=2).change(years=9).plot().steps
    assert steps[1]["name"] == "Year 1 stays" and "years goes from 1 to 9" in steps[1]["text"] and "Year 10: the AD curve shifts" in [s["name"] for s in steps]
    assert "nothing changes" in pm.as_ad().change(years=9).plot().steps[1]["text"]


def test_a_central_bank_that_answers_with_the_wrong_sign():
    """asad-6"""
    for m in (-2, -0.5):
        with pytest.raises(ValueError, match="no sensible equilibrium"):
            pm.as_ad(m=m)
    assert "Any small shock would now move" in pm.as_ad().change(m=-0.2).plot("path").text
    graph = pm.as_ad().change(m=-0.2, o=1).plot("path")
    for now in some(graph, 200):
        v = graph._state.now | now
        text, stable = at(graph, now).text, 1 + v["b"] * v["m"] * v["ν"]
        assert ("no sensible equilibrium" in text) == (stable < -1e-9), (now, text)
        if stable > 1e-9 and v["m"] < -1e-9 and at(graph, now)._scene.moved("any"):
            years = path(v, 60)
            away = abs(years[-1]["π"] - v["π_bar"]) > abs(years[19]["π"] - v["π_bar"]) + 1e-9
            assert ("so inflation moves away" in text) == away and ("Any small shock" in text) != away, (now, text)


def test_two_real_rates_in_a_financial_crisis():
    """asad-7, asad-13, asad-16, shortrun-1: R is the rate that firms pay, in all three models."""
    crisis, year_1 = CRISIS.simulate(years=2).data, pm.is_mp(i=0, pi=0, a=-2, b=1, r_bar=2, f=4)
    assert (crisis["R"][1], crisis["R_ff"][1], crisis["i"][1]) == pytest.approx((4, 0, 0))
    assert (year_1["R"], year_1["R_ff"], year_1["Y_tilde"]) == pytest.approx((4, 0, crisis["Y_tilde"][1]))
    assert list(crisis["R"] - crisis["R_ff"]) == pytest.approx([0, 4, 4])
    typed = pm.learn.as_ad("o=0, a=-2, f=4, pi_bar=2, m=1, nu=0.5, b=1, r_bar=2, past pi=2\nY_tilde = a - b f - b m (pi - pi_bar)\npi = past pi + nu Y_tilde + o\nR = r_bar + m (pi - pi_bar) + f")
    assert typed.check().good
    for model in (CRISIS, year_1, pm.deflationary_spiral(f=1)):
        assert "firms pay" in model.meaning["R"]
    for model in (pm.as_ad(), pm.is_mp(), pm.deflationary_spiral()):
        assert "R_ff" not in model._values and "firms pay" not in model.meaning["R"]
    rates = CRISIS.plot("interest rate")
    assert "firms pay a real rate of 4 percent" in rates.text and '.plot("' not in rates.text and '.plot("interest rate")' in CRISIS.plot("path").text
    assert not any(s.get("needs") for s in CRISIS.plot("path")._picture.sliders)
    text = pm.is_mp(i=2, pi=2, a=-2, b=1, r_bar=2, f=4).plot().text
    assert "firms have to pay a real interest rate of 0 percent" in text and "of the central bank has to be −4 percent" in text and "alone is not enough" in text


def test_the_rate_that_brings_output_back():
    """shortrun-1: the rate for firms in the sentence gives an output of zero on the IS curve."""
    graph = pm.is_mp(i=2, pi=2, a=-2, b=1, r_bar=2).change(f=4).plot()
    for now in some(graph, 150):
        v, text = graph._state.now | now, at(graph, now).text
        if "To bring output back" not in text:
            continue
        asked = re.search(rf"firms have to pay a real interest rate of {N} percent", text)
        assert bool(asked) == (v["f"] > 0), (now, text)
        bank = re.search(rf"central bank (?:has to be|needs a real interest rate of) {N} percent", text)
        need = v["r_bar"] + v["a"] / v["b"]
        assert number(bank[1]) == pytest.approx(need - v["f"], rel=6e-3, abs=6e-3), (now, text)
        if asked:
            assert number(asked[1]) == pytest.approx(need, rel=6e-3, abs=6e-3)
        assert ("cannot fall below zero" in text) == (need - v["f"] + v["π"] < -5e-4), (now, text)


def test_the_words_of_as_ad():
    """asad-15, 17, 19, 8"""
    text = stories(at(pm.as_ad(f=0, years=8).plot(), {"π_bar": 1.0}, a=-2.0, f=2.0))
    assert "All changes together: the whole AD curve" in text and "Both changes together" not in text and "the government" in text
    assert "Both changes together: the whole AD curve" in stories(CRISIS.plot())
    assert "loses 3 percent" in pm.as_ad().change(pi_start=5).plot("path").text
    assert "would not come back in this way" in CRISIS.plot().steps[-1]["text"] and "would not come back" not in pm.as_ad().change(o=2).plot().steps[-1]["text"]


def test_a_spiral_is_no_forecast():
    """asad-9"""
    graph = pm.deflationary_spiral().plot()
    for now in some(graph, 200):
        v = graph._state.now | now
        p, numbers = v["past π"], []
        for _ in range(4):
            y = v["a"] - v["b"] * (v["i_bar"] - p - v["r_bar"])
            p += v["ν"] * y
            numbers += [abs(y), abs(p)]
        assert ("are no forecast" in at(graph, now).text) == (max(numbers) > 30), now
    assert "no forecast" in str(pm.deflationary_spiral(i_bar=5, a=-3).table(years=10)) and "no forecast" not in str(pm.deflationary_spiral(i_bar=5, a=-3).table(years=3))


def test_the_open_economy_and_its_year_0():
    """asad-11, asad-12"""
    graph = pm.open_economy(R_w=7).change(m=1).plot("net exports")
    assert "1.3 percent of potential output higher than in year 0" in graph.text
    for now in some(graph, 150):
        text = at(graph, now).text
        assert not re.search(r"\b0 percent of potential output", text), (now, text)
    rates = pm.open_economy().change(R_w=7).plot("interest rate")
    abroad = [t for t in rates.figure.data if t.name is None and "abroad" in str(t.hovertemplate) and t.line.dash != "dash"]
    assert list(abroad[0].y) == [5] + [7] * 9 + [5] * 11 and "real rate abroad is 7 percent" in rates.text


# Okun, Phillips, IS ----------------------------------------------------------------------------


@pytest.mark.parametrize("model", [pm.is_curve(x=1 / 3), pm.is_curve().change(b=4), pm.is_curve().change(R=13), pm.phillips_curve(Y_tilde=-10), pm.okun_law(Y_tilde=9), pm.open_economy(), pm.okun_law().change(g=-9)])
def test_the_economy_stands_inside_the_picture(model):
    """shortrun-2: the point, now and before, is between the ends of both axes."""
    graph = model.plot("is curve") if "is curve" in model.graphs else model.plot("growth") if model.inputs and model._numbers.get("g") == -9 else model.plot()
    for now in some(graph, 120):
        figure = at(graph, now).figure
        (left, right), (low, high) = figure.layout.xaxis.range, figure.layout.yaxis.range
        for t in figure.data:
            if t.mode == "markers+text" and t.visible is not False and t.x[0] is not None:
                assert left <= t.x[0] <= right and low <= t.y[0] <= high, (now, t.x, t.y)


def test_the_multiplier_of_an_economy_without_x():
    """shortrun-5: a slider and a change give the same story, and the graph says that it adds x."""
    moved_, changed = at(pm.is_curve().plot("multiplier"), R=6), pm.is_curve().change(R=6).plot("multiplier")
    assert moved_.text == changed.text and moved_.text.startswith("This economy has no x") and "−3 percent" in moved_.text
    assert [b.y for b in moved_.figure.data if b.type == "bar"] == [b.y for b in changed.figure.data if b.type == "bar"]
    assert "no x" not in pm.is_curve(x=0.5).plot("multiplier").text
    steps = at(pm.is_curve(x=1 / 3, R=6).plot("multiplier"), x=0).steps  # shortrun-17
    assert "only one" in steps[-1]["text"] and "smaller than" not in steps[-1]["text"]
    assert "Raise x" not in pm.is_curve(x=1 / 3).plot("multiplier").text
    with pytest.raises(ValueError, match="from 0 to 0.95"):
        pm.is_curve(x=0.97)


def test_the_path_of_inflation():
    """shortrun-6, shortrun-8"""
    typed = pm.learn.phillips_curve("Y_tilde = 2\nnu = 0.5\no = 0\npast pi = 2\npi = past pi + nu Y_tilde + o")
    for found in (typed.simulate(years=10).data["π"], typed.plot("path").figure.data[1].y):
        assert list(found) == pytest.approx([2 + t for t in range(11)])
    three = pm.learn.phillips_curve("Y_tilde = 2, years = 3\nnu = 0.5\no = 0\npast pi = 2\npi = past pi + nu Y_tilde + o")
    assert three.simulate(years=10).data["π"].iloc[-1] == three.plot("path").figure.data[1].y[-1] == 5
    assert "In the 10 years of this graph, the economy loses 20 percent" in pm.phillips_curve(Y_tilde=-2, pi_start=10, years=15).plot("path").text
    graph = pm.phillips_curve().plot("path")
    for now in some(graph, 250):
        v, text = graph._state.now | now, stories(at(graph, now))
        assert ("because output is at potential" in text) == (abs(v["Y_tilde"]) < 1e-9 and abs(v["o"]) < 1e-9), (now, text)
        assert not ("When output is back" in text and abs(v["Y_tilde"]) < 1e-9 and at(graph, now)._scene.moved(["Y_tilde"]) == []), (now, text)
    assert "cancel out" in at(graph, {"Y_tilde": 2, "o": -1, "years of Y_tilde": 1}).text
    longer = at(pm.phillips_curve(Y_tilde=2).plot("path"), {"years of Y_tilde": 8}).steps[1]["text"]
    assert longer.startswith("Output stays away from potential for more years")  # shortrun-16


def test_the_words_of_a_deflation_and_of_the_two_curves():
    """shortrun-15, shortrun-18"""
    text = stories(pm.phillips_curve(pi_start=1).change(Y_tilde=-4).plot())
    assert "raise prices more slowly" not in text and "This is deflation" in text
    for graph in (pm.is_curve().change(b=3).plot(), pm.phillips_curve().change(nu=0.8).plot(), pm.open_economy().change(b_nx=2).plot("is curve")):
        assert "Turn of the curve" in [s["name"] for s in graph.steps] and " line" not in stories(graph)
    assert "deflation" not in stories(pm.phillips_curve().change(Y_tilde=-2).plot())


@pytest.mark.parametrize("graph", ["diagram", "cycle"])
def test_unemployment_is_never_below_zero_without_a_word(graph):
    """shortrun-11"""
    drawn = pm.okun_law().plot(graph)
    for now in some(drawn, 200):
        v = drawn._state.now | now
        gap = v["Y_tilde"] if graph == "diagram" else abs(v["Y_tilde"])
        low = v["u_bar"] - v["slope"] * gap
        assert ("below zero is not possible" in at(drawn, now).text) == (low < -1e-9), now
    assert "not possible" in str(pm.okun_law(Y_tilde=20).table()) and "not possible" in str(pm.okun_law().table(Y_tilde=[0, 20])) and "not possible" not in str(pm.okun_law().table())


@pytest.mark.parametrize(("old", "new", "right"), [(2, -1, "Output shrinks:"), (-4, -1, "Output shrinks more slowly:"), (-1, 2, "Output grows again:"), (2, 0, "Output does not grow any more:"), (-1, -3, "Output shrinks faster:"), (1, 3, "Output grows faster:"), (3, 1, "Output grows more slowly:")])
def test_output_with_a_growth_rate_below_zero_shrinks(old, new, right):
    """shortrun-12"""
    text = pm.okun_law(g=old).change(g=new).plot("growth").steps[1]["text"]
    assert text.startswith(right) and not re.search(r"(?<![\d.])1 points", text)


def test_a_typed_law_in_growth_rates_opens_the_graph_of_growth():
    """shortrun-12"""
    growth = "g = 0\ng_bar = 2\nslope = 0.5\nchange of u = {}slope (g - g_bar)"
    assert "Growth and unemployment" in pm.learn.okun_law(growth.format("-")).plot().title
    assert "Growth and unemployment" not in pm.learn.okun_law(growth.format("")).plot().title


# The texts -------------------------------------------------------------------------------------


def test_the_texts_for_students():
    """shortrun-3, shortrun-13, asad-18, asad-21"""
    chapters, lessons, pages = ((ROOT / "tools" / f"{i}.py").read_text(encoding="utf-8") for i in ("chapters", "lessons", "model_pages"))
    for text in (chapters, lessons):
        assert "output returns to zero" not in text.replace("short-run output returns to zero", "") and "output back to zero" not in text and "output is at zero" not in text
    assert "Against the clock" not in chapters and "In 1929, demand fell by 3 percent" not in chapters
    assert "more than twice this size" not in lessons.replace("a little more than twice this size", "") and "sensitive.change" not in lessons
    assert "for five years. Is inflation higher once" not in pages


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node")
def test_the_browser_tells_the_new_stories():
    """The comparisons, the typed models, and the additional rate are the same picture in the browser."""
    graphs = [
        pm.as_ad(m=2, o=3, name="Strict").compare(pm.as_ad(m=0.1, o=3, name="Patient")).plot(), pm.as_ad().change(m=-0.2, o=1).plot("path"), CRISIS.plot("interest rate"),
        pm.phillips_curve(Y_tilde=-2, name="A").compare(pm.phillips_curve(name="B")).plot(), pm.deflationary_spiral(a=-1, f=1, name="A").compare(pm.deflationary_spiral(name="B")).plot(),
        pm.learn.open_economy(OPEN.format(a=0)).plot(), pm.open_economy().plot("interest rate"), pm.is_curve().plot("multiplier"), pm.is_curve().change(R=13).plot(), pm.okun_law(Y_tilde=9).plot("cycle"),
    ]  # fmt: skip
    jobs, mine = [], []
    for graph in graphs:
        for now in positions_of(graph, 3)[-4:]:
            jobs.append({"page": page_of(graph), "now": now, "year": None})
            p, scene = graph._picture, moved(graph, now)._scene
            data, layout = scene.resolve(p.data), scene.resolve(p.layout)
            legend = fit(data, layout, scene.resolve(p.legend or []))
            mine.append({"title": scene.resolve(p.title), "story": scene.story(p.story), "data": data, "layout": layout, "legend": legend, "moves": scene.resolve(p.moves or [])})
    done = subprocess.run(["node", HERE / "live.js"], input=json.dumps(jobs), capture_output=True, text=True, check=True)
    for a, b in zip(mine, json.loads(done.stdout), strict=True):
        same(a, b, a["title"])
