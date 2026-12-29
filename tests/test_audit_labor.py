"""The corrections of the audit: the labor market, the bathtub model, the quantity theory, seigniorage, and the Fisher equation.

The sweeps move the sliders and compare the sentences with formulas that are written here once more.
"""

import random
import re

import pytest
from helpers import ROOT, moved, positions_of

import pymacro102 as pm

L, B, Q, S, F = pm.labor_market, pm.bathtub, pm.quantity_theory, pm.seigniorage, pm.fisher


def at(graph, **now):
    return moved(graph, now)


def told(graph) -> str:
    """Everything that the graph says in words."""
    lines = [graph._scene.resolve(m)["text"] for m in graph._picture.moves or []]
    return " ".join([graph.text, *(s["name"] + ": " + s["text"] for s in graph.steps), *lines]).replace("−", "-")


def places(graph, some: int = 60):
    """The ends of each slider and random positions of all of them."""
    chance = random.Random(5)
    sliders = graph._picture.sliders
    yield from positions_of(graph, 0)
    for _ in range(some):
        yield {s["letter"]: chance.choice(s["values"]) for s in sliders}


def market(n: dict) -> dict:
    """The labor market, solved again: demand, supply after the tax, and a wage that cannot fall below w_bar."""
    keep, floor = 1 - n.get("τ", 0), n.get("w_bar", 0)
    work = (keep * n["a_d"] - n["a_s"]) / (keep * n["b_d"] + n["b_s"])
    flexible = n["a_d"] - n["b_d"] * work
    wage = max(flexible, floor)
    jobs = max(0, (n["a_d"] - wage) / n["b_d"])
    return {"flexible": work, "wage": wage, "jobs": jobs, "jobless": (keep * wage - n["a_s"]) / n["b_s"] - jobs}


# The labor market -----------------------------------------------------------------------------------


@pytest.mark.parametrize("model", [L(), L(tau=0.25), L(w_bar=55).change(a_d=80), L(tau=0.2, w_bar=60), L(a_d=60, a_s=50), L(w_bar=85, a_d=80)])
def test_nobody_counts_fewer_than_zero_workers(model):
    for name in (i for i in model.graphs if i not in model.worlds):
        graph = model.plot(name)
        for now in places(graph, 40):
            here = at(graph, **now)
            text, mine = told(here), market(here._state.now)
            assert mine["flexible"] > 0, now
            assert not re.search(r"-\d[\d.]* (workers|people)|employment[^.]* -\d|(?<![\d.])[01] people", text), text
            shown = here._engine.run(here._state.now)
            assert shown["L*"] == pytest.approx(mine["flexible"])
            if "w_bar" in shown:
                assert (shown["L"], shown["w"]) == (pytest.approx(mine["jobs"]), pytest.approx(mine["wage"]))
                binds = "the rigid wage binds, so employment is not on this line" in text.lower()
                assert not binds or mine["jobless"] > 0


def test_a_wage_at_which_no_firm_wants_a_worker():
    text = told(at(L().plot(), a_d=55))
    assert "no firm wants a worker now" in text and "people want to work, so the wage falls" in text
    text = told(at(L(a_d=80, tau=0.0).plot(), a_d=50, a_s=20))
    assert "firms want -" not in text


def test_a_graph_does_not_change_its_model():
    for model, letter, value in ((L(), "a_d", 45), (S(), "sigma", 7)):
        model.plot()
        assert model.change(**{letter: value})[{"sigma": "σ"}.get(letter, letter)] == value


def test_the_wage_falls_to_the_rigid_wage():
    text = told(L(w_bar=50).change(a_d=80).plot(steps=True))
    assert "the wage falls from 55 to 50" in text and "cannot fall below 50" in text and "stays at 50" not in text


def test_a_rigid_wage_takes_employment_off_the_supply_line():
    def supply(graph):
        return graph._scene.resolve(graph._picture.moves[1])["text"]

    text = supply(L(w_bar=55).change(a_d=80).plot())
    assert "does not move" in text and "not on this line" in text and "45 people" in text and "movement along" not in text
    text = supply(at(L(w_bar=60).plot(), a_d=120))
    assert "Before the change" in text and "Now it is" in text and "movement along" not in text
    assert "movement along the line" in supply(L().change(a_d=80).plot())  # with a flexible wage, the point stays on supply
    assert "movement along the line" in supply(L(w_bar=20).change(a_d=80).plot())


def test_the_tax_and_a_rigid_wage():
    model = L(w_bar=70).change(tau=0.25)
    assert "employment stays at 30" in model.plot("tax").text and "employment stays at 30" in model.plot().text
    graph = L(w_bar=60).plot("tax")
    line = next(t for t in graph.figure.data if t.mode == "lines" and t.visible is not False and len(t.x) > 50)
    for tax, jobs in zip(line.x, line.y):
        assert jobs == pytest.approx(market(L(w_bar=60)._numbers | {"τ": tax})["jobs"])
    for now in places(graph, 80):
        here = at(graph, **now)
        n = here._state.now
        flat = abs(market(n)["jobs"] - market(n | {"τ": n["τ"] + 1e-6})["jobs"]) < 1e-9
        if "instead of" in here.text:  # something moved
            assert ("does not change employment" in here.text) == (market(n)["jobless"] > 1e-6), now
            assert flat or market(n)["jobless"] < 1e-3
    assert "in equilibrium falls from 45 to 37.14" in L().change(tau=0.25).plot("tax").text  # a flexible wage as before


def test_the_step_in_which_the_rigid_wage_stops_to_bind():
    step = next(s for s in at(L(w_bar=60).plot(), a_d=120).steps if "does not bind any more" in s["name"])
    assert "firms now want 60 workers" in step["text"] and "only 50 people want to work" in step["text"]
    assert not any("any more" in s["name"] for s in at(L(w_bar=60).plot(), a_d=105).steps)


def test_one_person():
    assert "so 1 person finds no job" in told(L(w_bar=55).change(a_d=99).plot())
    assert "tax wedge" not in at(L(tau=0.2).plot(), **{"τ": 0.0}).text


# The bathtub model ----------------------------------------------------------------------------------


def test_the_question_of_the_bathtub_fits_its_start():
    assert "Unemployment rises fast at first" in B(u0=0).plot().text
    assert "stays the same, although people lose and find jobs" in B(u0=None).plot().text and "slow down" not in B(u0=None).plot().text
    assert "Unemployment falls fast at first" in B().plot().text
    assert "does it jump" in B(s=0.5, f=0.6).plot().text


def test_the_speed_of_the_bathtub():
    def last(u, s, f, months=400):
        path = [u]
        for _ in range(months):
            path.append(path[-1] + s * (1 - path[-1]) - f * path[-1])
        return path

    for s, f, u in ((0.01, 0.2, 0.1), (1, 1, 0.1), (0.5, 0.5, 0.1), (0.5, 0.7, 0.4), (0.9, 0.9, 0.2), (0.3, 0.7, 0.3), (0.01, 0.2, 1 / 21)):
        text, path = B(s=s, f=f, u0=u).plot("path").text, last(u, s, f)
        rest = s / (s + f)
        assert ("converges to" in text and "never" not in text) == (abs(path[-1] - rest) < 1e-6 < abs(path[1] - rest)), text
        assert ("jump" in text) == ((path[1] - rest) * (path[2] - rest) < -1e-12), text
        assert ("after one month" in text) == (abs(path[1] - rest) < 1e-9 < abs(u - rest)), text
        assert ("the path is flat" in text) == (abs(u - rest) < 1e-9), text
    assert "between 10 and 90 percent" in B(s=1, f=1).plot("path").text
    assert not B(s=0.5, f=0.5).change(f=0.6).plot("path").has_steps or len(B(s=0.5, f=0.5).change(f=0.6).plot("path").steps) == 0
    assert "faster" in told(B().change(f=0.3).plot("path")) and "more slowly" in told(B().change(f=0.1).plot("path"))


def test_the_words_of_the_bathtub():
    assert "1 loses a job, and nobody finds one. So unemployment rises by 1 point." in B(u0=0).plot().text
    assert "1 people" not in told(at(B().plot(), u=0)) and "nobody finds one" in told(at(B().plot(), u=0))
    graph = B().change(s=0.02).plot("natural rate")
    assert "from 4.76 to 9.09 percent" in graph.text and "from 4.76 to 9.09 percent" in told(graph)
    assert graph.figure.layout.xaxis.tickformat == "~%" and "(percent)" in graph.figure.layout.yaxis.title.text
    assert graph.figure.data[-1].y[0] == pytest.approx(100 * 0.02 / 0.22) and "100 u*" not in graph.figure.to_json()


# Money and prices -----------------------------------------------------------------------------------


@pytest.mark.parametrize("model", [Q(), Q(g_M=20), Q(g_M=90), Q(g_V=-1, g_Y=-1)])
def test_exact_inflation_stands_beside_the_rule(model):
    graph = model.plot("price level")
    for now in places(graph, 40):
        text, n = at(graph, **now).text.replace("−", "-"), graph._state.now | now
        exact = 100 * ((1 + n["g_M"] / 100) * (1 + n["g_V"] / 100) / (1 + n["g_Y"] / 100) - 1)
        rule = n["g_M"] + n["g_V"] - n["g_Y"]
        found = re.search(r"exactly (-?[\d.]+) percent", text)
        assert bool(found) == ("is about" in text) == (abs(exact - rule) > 0.005), text
        if found:
            assert float(found[1]) == pytest.approx(exact, abs=0.51 if abs(exact) >= 100 else 0.051)
        assert float(re.search(r"= (-?[\d.]+) percent a year", text)[1]) == pytest.approx(rule, abs=0.051)
    assert "approximation" in at(Q().plot(), g_M=20).text


def test_growth_rates_below_zero():
    text = told(Q(g_V=-3).change(g_V=-1).plot())
    assert "Velocity falls more slowly" in text and "more and more often" not in text
    text = told(Q(g_Y=-2).change(g_Y=-1).plot())
    assert "Real GDP falls more slowly" in text and "additional goods" not in text
    for letter, what in (("g_V", "Velocity"), ("g_Y", "Real GDP")):
        for old in (-3, 0, 2):
            for new in (-4, -1, 0, 1, 4):
                if new == old:
                    continue
                verb = "is constant" if new == 0 else "grows" if new > 0 else "falls"
                how = "" if new == 0 or old * new <= 0 and (new > old) == (new > 0) else " faster" if abs(new) > abs(old) else " more slowly"
                assert f"{what} {verb}{how}: " in told(Q(**{letter: old}).change(**{letter: new}).plot()), (letter, old, new)
    with pytest.raises(ValueError, match="Nothing can shrink"):
        Q(g_M=-150)
    with pytest.raises(ValueError, match="Nothing can shrink"):
        S(g_Y=-100)


def test_all_commands_work_with_seigniorage():
    assert "Growth of the money supply" in S().predict(sigma=6, g_M="up").title
    for graph in (S().plot(x="sigma", y="pi"), S().plot(y="g_M"), S().simulate(sigma=[3, 5]).plot()):
        assert graph.figure.data
    assert "g_{M} &=" in S().equations()._repr_latex_() and r"\bar{g}_{M}" not in S().equations()._repr_latex_()


def test_why_the_seigniorage_curve_bends():
    text = told(S().change(sigma=6).plot("inflation"))
    assert "share of new money in all money" in text and "tax base" not in text


def test_the_growth_of_real_gdp_and_seigniorage():
    for start in (3, -2):
        graph = S(g_Y=start).plot()
        for new in (-3, 0, 1, 8):
            text = told(at(graph, g_Y=new))
            assert "Neither line depends on g_Y, so money growth stays the same" in text
            assert ("causes less inflation" in text) == (new > start) and ("causes more inflation" in text) == (new < start)
    assert "move sigma to 6" in S().plot().text and "move sigma to 6" not in S(sigma=7.5).plot().text


# The Fisher equation --------------------------------------------------------------------------------


@pytest.mark.parametrize("model", [F(), F(tau=0), F(tau=0.25), F().change(pi=8), F(i=0)])
def test_the_real_return_after_the_tax(model):
    graph = model.plot("after tax")
    for now in places(graph, 40):
        text, n = at(graph, **now).text.replace("−", "-"), graph._state.now | now
        before, after = n["i"] - n["π"], (1 - n["τ"]) * n["i"] - n["π"]
        if abs(before - after) < 1e-9:
            assert "before and after the tax" in text and ("tax rate is zero" in text or "no interest to tax" in text), text
        else:
            found = re.search(r"real return is (-?[\d.]+) percent before the tax and (-?[\d.]+) percent after it", text)
            assert float(found[1]) == pytest.approx(before, abs=0.051) and float(found[2]) == pytest.approx(after, abs=0.0051)
            assert ("percent of the real return" in text) == (before > 1e-6)
    assert "tax of 25 percent" in F().change(pi=8).plot("after tax").text and "tax rate is zero" in F(tau=0).plot("after tax").text


def test_a_surprise_is_told_once():
    graph = F(pi_e=5).plot()
    for now in places(graph, 40):
        assert len(re.findall("Inflation (was|is as expected)", at(graph, **now).text)) == 1


def test_the_fisher_equation_is_an_approximation():
    assert "Exactly, the real rate is −21.4 percent" in F(i=10, pi_e=5).change(pi=40).plot().text
    assert "approximation" in F(i=0, pi=80).plot().text and "approximation" not in F().plot().text
    assert "approximation" in pm.fisher.__doc__ and "approximation" in pm.quantity_theory.__doc__


def test_small_words():
    assert "is not above the wage of the market" in told(L(w_bar=40).change(w_bar=55).plot())
    assert "At both wages, no firm wants a worker" in told(L(w_bar=85, a_d=80).change(w_bar=90).plot())
    text = told(Q(g_V=-2, g_Y=-1).change(g_M=2).plot("price level"))
    assert "2 + (-2) - (-1) = 1 percent" in text and "the distance between the two paths becomes larger" in text
    lessons = (ROOT / "tools" / "lessons.py").read_text(encoding="utf-8")
    assert "for every rate of money growth" in lessons and "Did all of them lose a job" in lessons and "exactly it is" in lessons
