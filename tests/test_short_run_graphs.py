"""The graphs that Chapters 11 to 15 needed: each number against the functions that stood in the book before."""

from __future__ import annotations

import numpy as np
import pytest
from helpers import moved, page_of

import pymacro102 as pm

NU = 1.0  # the slope of the AS curve in Chapter 13


def texts(graph) -> str:
    return " ".join(str(s.get("text")) for s in graph.steps)


def sliders(graph) -> dict[str, list]:
    return {s["letter"]: s["values"] for s in graph._picture.sliders}


# The money market, Chapter 12 ------------------------------------------------------------------------------


@pytest.mark.parametrize("m_0", [8, 9, 10, 11, 12])
@pytest.mark.parametrize("M_s", [3.5, 4, 5, 7])
def test_figures_18_and_19_of_chapter_12(M_s, m_0):
    assert pm.money_market(M_s=M_s, m_0=m_0)["i"] == pytest.approx(m_0 - M_s)  # market_rate of the book
    here = moved(pm.money_market().plot(), {"M_s": M_s, "m_0": m_0}).figure.data
    point = [t for t in here if t.mode == "markers+text"][-1]
    assert (point.x[0], point.y[0]) == pytest.approx((M_s, m_0 - M_s))
    assert here[3].x[0] == here[3].x[-1] == pytest.approx(M_s)  # an upright supply line


@pytest.mark.parametrize("m_0", [8, 9, 10, 11, 12])
@pytest.mark.parametrize("i", [3, 5, 7])
def test_figure_20_of_chapter_12(i, m_0):
    market = pm.money_market(i=i).change(m_0=m_0)
    assert market["M_s"] == pytest.approx(m_0 - i) and market["i"] == i  # policy_outcome of the book, with the rate pegged
    supply = market.plot().figure.data[3]
    assert set(np.round(supply.y, 9)) == {i}  # a flat supply line


def test_the_two_policies_differ_after_the_same_shift():
    fixed, target = pm.money_market().change(m_0=11).plot(), pm.money_market(i=5).change(m_0=11).plot()
    assert "The interest rate rises from 5 to 6 percent" in fixed.text and "amount of money stays at 5" in fixed.text
    assert "The interest rate stays at 5 percent" in target.text and "rises from 5 to 6" in target.text
    assert "With a fixed supply of 5, the interest rate would be 6 percent." in target.text
    assert "only as much" not in texts(target) and "as much money as people want to hold" in texts(target)
    assert "Money is scarce" in texts(pm.money_market().change(M_s=4).plot())


def test_the_central_bank_chooses_one_number():
    with pytest.raises(ValueError, match="give only one of them"):
        pm.money_market(M_s=4, i=5)
    with pytest.raises(ValueError, match=r"pm.money_market\(i=4\)"):
        pm.money_market().change(i=4)
    with pytest.raises(ValueError, match=r"pm.money_market\(M_s=4\)"):
        pm.money_market(i=5).change(M_s=4)
    with pytest.raises(ValueError, match="cannot fall below zero"):
        pm.money_market(M_s=12)
    with pytest.raises(ValueError, match="no money at all"):
        pm.money_market(i=12)


@pytest.mark.parametrize("market", [pm.money_market(), pm.money_market(i=5), pm.money_market(M_s=40, m_0=60), pm.money_market(M_s=8).change(m_0=9)])
def test_no_slider_brings_the_rate_or_the_money_below_zero(market):
    graph = market.plot()
    ends = sliders(graph)
    for a in (0, -1):
        for b in (0, -1):
            first, second = ends
            here = moved(graph, {first: ends[first][a], second: ends[second][b]}).figure.data
            point = [t for t in here if t.mode == "markers+text"][-1]
            assert min(point.x[0], point.y[0]) >= -1e-9


def test_a_student_types_the_money_market():
    for text, letter, number in (("M_s = 4, m_0 = 10\ni = m_0 - M_s", "i", 6), ("i = 5, m_0 = 11\nM_s = m_0 - i", "M_s", 6)):
        typed = pm.learn.money_market(text)
        assert typed[letter] == number and typed.check().good and "money market" in str(typed.plot().title)
    assert pm.learn.money_market("M_s = 4, m_0 = 10\ni = M_s - m_0 + 20").check().good is False


# The life cycle, Chapter 11 --------------------------------------------------------------------------------


def income_profile(age, y_low=1.0, y_high=7.5, retire=65):
    """The function of Chapter 11."""
    return np.interp(age, [0, 20, 50, retire - 5, retire, 200], [y_low, y_low, y_high, y_high, y_low, y_low])


@pytest.mark.parametrize("now", [{}, {"retire": 70}, {"T": 90}, {"y_low": 2.0, "y_high": 10.0}, {"retire": 55, "T": 76}, {"retire": 75, "T": 95, "y_low": 0.5}])
def test_figure_5_of_chapter_11(now):
    n = {"y_low": 1.0, "y_high": 7.5, "retire": 65, "T": 80} | now
    income = income_profile(np.arange(0, n["T"]) + 0.5, n["y_low"], n["y_high"], n["retire"])
    life = pm.life_cycle(**now)
    assert life["C"] == pytest.approx(income.mean()) and life["Y_life"] == pytest.approx(income.sum())
    ages = np.linspace(0, n["T"], 400_001)
    fine = income_profile(ages, n["y_low"], n["y_high"], n["retire"]) - life["C"]
    assert life["saved"] == pytest.approx(np.clip(fine, 0, None).mean() * n["T"], rel=1e-4)
    assert life["saved"] == pytest.approx(-np.clip(fine, None, 0).mean() * n["T"], rel=1e-4)  # all of it is used
    graph = life.plot()
    line = next(t for t in graph.figure.data if t.line.color == "#1d5fb4")
    assert np.array(line.y) == pytest.approx(income_profile(np.array(line.x), n["y_low"], n["y_high"], n["retire"]))
    saver = ages[fine >= 0]
    assert f"from age {saver.min():.0f} to age {saver.max():.0f}" in graph.text


def test_the_words_about_a_life():
    assert "Consumption is 3.23 in every year" in pm.life_cycle().plot().text and "from age 30 to age 63" in pm.life_cycle().plot().text
    assert "Consumption rises from 3.23 to 3.64 in every year" in pm.life_cycle().change(retire=70).plot().text
    assert "never borrows and never saves" in pm.life_cycle(y_low=3, y_high=3).plot().text
    ends = sliders(pm.life_cycle().plot())
    assert ends["y_low"][-1] <= ends["y_high"][0] and ends["retire"][-1] < ends["T"][0]
    for wrong in ({"y_high": 0.5}, {"retire": 50}, {"retire": 66.5}, {"T": 70}, {"y_low": -1}):
        with pytest.raises(ValueError):
            pm.life_cycle(**wrong)
    typed = pm.learn.life_cycle("y_low = 1, y_high = 7.5, retire = 65, T = 80\nY_life = y_low T + (y_high - y_low) (retire - 37.5)\nC = Y_life / T")
    assert typed.check().good and typed.plot().text == pm.life_cycle().plot().text


# A slowdown that looks like a recession, Chapter 12 --------------------------------------------------------


@pytest.mark.parametrize("now", [{}, {"g_new": 3.5}, {"answer": 0.0}, {"answer": 1.0, "nu": 1.0}, {"g_old": 2.0, "g_new": 3.0}])
def test_figure_13_of_chapter_12(now):
    n = {"g_old": 3.5, "g_new": 2.5, "answer": 0.5, "nu": 0.5} | now
    data = pm.mistaken_recession(**now).simulate(years=10).data
    t = np.arange(11)
    mistake = (n["g_old"] - n["g_new"]) * t
    assert data["Y_tilde"].to_numpy() == pytest.approx(n["answer"] * mistake)
    assert data["Y_seen"].to_numpy() == pytest.approx((n["answer"] - 1) * mistake)
    assert data["π"].to_numpy() == pytest.approx(2 + n["nu"] * np.cumsum(n["answer"] * mistake))
    lines = [np.array(x.y) for x in pm.mistaken_recession(**now).plot().figure.data[:6]]
    believed, true, output = lines[1], lines[3], lines[5]
    assert believed[:6] == pytest.approx(true[:6]) and output[:6] == pytest.approx(true[:6]) and true[5] == pytest.approx(100)
    assert 100 * np.log(output[5:] / true[5:]) == pytest.approx(data["Y_tilde"].to_numpy(), abs=1e-9)
    assert 100 * np.log(output[5:] / believed[5:]) == pytest.approx(data["Y_seen"].to_numpy(), abs=1e-9)
    assert np.diff(np.log(true[5:])) == pytest.approx(n["g_new"] / 100) and np.diff(np.log(believed)) == pytest.approx(n["g_old"] / 100)


def test_the_words_about_the_mistake():
    usual = pm.mistaken_recession().plot().text
    assert "3.5 percent below potential, and calls this a recession" in usual and "3.5 percent above potential" in usual and "from 2 to 9 percent" in usual
    assert "the central bank is right about it" in pm.mistaken_recession().change(g_new=3.5).plot().text
    assert "inflation stays at 2 percent" in pm.mistaken_recession(answer=0).plot().text
    other = pm.mistaken_recession(g_old=2.5, g_new=3.5).plot().text
    assert "percent lower than it is" in other and "calls this a boom" in other and "Inflation has fallen" in other
    typed = pm.learn.mistaken_recession("g_old = 3.5, g_new = 2.5, answer = 0.5, nu = 0.5, past pi = 2, mistake0 = 0\nΔmistake = g_old - g_new\nY_tilde = answer mistake\nY_seen = Y_tilde - mistake\npi = past pi + nu Y_tilde")
    assert typed.check().good and typed.plot().text == usual


# The AD curve alone and a target that people trust, Chapter 13 ---------------------------------------------


@pytest.mark.parametrize("now", [{}, {"π": 3.0}, {"m": 2.0, "π": 4.0}, {"a": 1.0, "b": 1.0}, {"π_bar": 3.0, "π": 3.0}])
def test_figures_1_and_2_of_chapter_13(now):
    n = {"π": 2.0, "a": 0.0, "π_bar": 2.0, "m": 0.5, "b": 2.0} | now
    graph = moved(pm.as_ad().plot("aggregate demand"), now)
    output = lambda pi: n["a"] - n["b"] * n["m"] * (pi - n["π_bar"])  # noqa: E731
    line = graph.figure.data[1]
    assert np.array(line.x) == pytest.approx(output(np.array(line.y)))
    point = [t for t in graph.figure.data if t.mode == "markers+text"][-1]
    assert (point.x[0], point.y[0]) == pytest.approx((output(n["π"]), n["π"]))


def test_higher_inflation_is_a_movement_along_the_ad_curve():
    graph = pm.as_ad().change(o=2).plot("aggregate demand")
    assert "from 0 to −1" in graph.text and "moves along the curve" in graph.text and "0.5 points above" in graph.text
    assert [s["kind"] for s in graph._picture.steps["rounds"][0]["steps"]] == ["along"]
    assert set(sliders(graph)) == {"π", "a", "π_bar", "m", "b"}
    crisis = pm.as_ad(b=1, m=1, nu=0.5).change(f=2)
    assert crisis.plot("aggregate demand").figure.data[1].x[0] == pytest.approx(-1 * 2 - 1 * (-1 - 2))


def credible_point(credibility, pi_new=2.0, m=0.5, nu=NU, b=2.0):
    """The function of Chapter 13, Figure 20."""
    expected = credibility * pi_new + (1 - credibility) * 4
    pi = (expected + nu * b * m * pi_new) / (1 + nu * b * m)
    return expected, -b * m * (pi - pi_new), pi


@pytest.mark.parametrize("credibility", [0, 0.25, 0.5, 0.75, 1])
@pytest.mark.parametrize("more", [{}, {"m": 2, "nu": 0.5}])
def test_figure_20_of_chapter_13(credibility, more):
    expected, output, inflation = credible_point(credibility, **more)
    path = pm.as_ad(pi_bar=4, credibility=credibility, **more).change(pi_bar=2).simulate(years=5).data
    assert (path["π_e"][1], path["Y_tilde"][1], path["π"][1]) == pytest.approx((expected, output, inflation))
    for year in range(2, 6):  # in every later year, people expect in the same way
        assert path["π_e"][year] == pytest.approx(credibility * 2 + (1 - credibility) * path["π"][year - 1])
    gap = path["π"] - 2
    assert np.array(gap[2:]) == pytest.approx(pm.as_ad(credibility=credibility, **more)["share"] * np.array(gap[1:-1]))


def test_without_credibility_nothing_is_new():
    plain, zero = pm.as_ad(pi_bar=4).change(pi_bar=2), pm.as_ad(pi_bar=4, credibility=0).change(pi_bar=2)
    assert "credibility" not in plain.table().data.index and "π_e" not in plain.table().data.index
    assert plain.simulate(years=8).data["π"].to_numpy() == pytest.approx(zero.simulate(years=8).data["π"].to_numpy())
    assert plain.plot().text == zero.plot().text
    with pytest.raises(ValueError):
        pm.as_ad(credibility=1.5)


def test_the_steps_when_people_trust_the_target():
    full = pm.as_ad(pi_bar=4, credibility=1).change(pi_bar=2).plot()
    assert "output is at potential" in full.text and "loses" not in full.text
    assert "Both lines move, so this is no movement along one line" in texts(full) and "The AS curve stays" not in texts(full)
    half = texts(pm.as_ad(pi_bar=4, credibility=0.5).change(pi_bar=2).plot())
    assert "goes from 4 to 3 percent" in half and "Firms now expect an inflation of 2.25 percent and not 3" in half
    none = texts(pm.as_ad(pi_bar=4, credibility=0).change(pi_bar=2).plot())
    assert "Nobody trusts the new target" in none and "the AS curve stays" in none
    later = texts(pm.as_ad(pi_start=5).change(credibility=1).plot())
    assert "People trust the target of the central bank more" in later
    still = texts(pm.as_ad().change(credibility=1).plot())
    assert "people expect the same as before, so the AS curve does not move" in still
    assert "because people trust the target" in texts(pm.as_ad(credibility=1).change(o=2).plot())
    lost = pm.as_ad(pi_bar=4, credibility=0.5).change(pi_bar=2)
    assert "loses 0.7 percent" in lost.plot().text and lost.simulate(years=60).data["Y_tilde"].sum() == pytest.approx(-2 / 3)
    calm = pm.as_ad(credibility=0.5, m=0).change(a=2).plot()  # a bank that does not react, and a target that people trust
    assert "closer and closer to the target" in texts(calm) and "still" not in calm.text


# Sticky prices, Chapter 15 ---------------------------------------------------------------------------------


def sticky_price_point(Y_new, c_new=0.6, A=1.0):
    """The function of Chapter 15, Figures 8 and 10."""
    work = (Y_new / A) ** 1.5
    return work, c_new * work / 0.9


@pytest.mark.parametrize("Y_d, c, A", [(1.15, 0.6, 1), (1.1, 0.7, 1), (0.95, 0.65, 1), (0.8, 0.6, 1), (1, 0.6, 1.1)])
def test_figures_8_and_10_of_chapter_15(Y_d, c, A):
    after = pm.dsge(Y_d=1).change(Y_d=Y_d, c=c, A=A)
    work, wage = sticky_price_point(Y_d, c, A)
    assert (after["L"], after["w"], after["Y"]) == pytest.approx((work, wage, Y_d))
    here = after.plot().figure.data
    assert here[1].x[0] == here[1].x[-1] == pytest.approx(work)  # an upright demand line
    point = [t for t in here if t.mode == "markers+text"][-1]
    assert (point.x[0], point.y[0]) == pytest.approx((work, wage))


def test_the_same_news_with_flexible_and_with_sticky_prices():
    flexible, sticky = pm.dsge().change(c=0.7).plot(), pm.dsge(Y_d=1).change(Y_d=1.1, c=0.7).plot()
    assert "Employment falls from 1 to 0.89" in flexible.text and "Employment rises from 1 to 1.15" in sticky.text and "only 0.89" in sticky.text
    assert "fewer workers for the same output" in texts(pm.dsge(Y_d=1).change(A=1.1).plot())
    assert pm.dsge().change(Y_d=1.1)["L"] == pytest.approx(1.1**1.5) and pm.dsge(c=0.7).change(Y_d=1)._before["Y_d"] == pytest.approx(pm.dsge(c=0.7)["Y*"])


def test_sticky_prices_and_the_other_numbers():
    for wrong in (lambda: pm.dsge(Y_d=1, W_bar=0.75), lambda: pm.dsge(Y_d=1).change(P=1.1), lambda: pm.dsge(W_bar=0.75).change(Y_d=1)):
        with pytest.raises(ValueError, match="Choose one friction"):
            wrong()
    for wrong in (lambda: pm.dsge(country="Japan", Y_d=1), lambda: pm.dsge(country="Japan").change(Y_d=1)):
        with pytest.raises(ValueError, match="without a country"):
            wrong()
    with pytest.raises(ValueError, match="one quarter"):
        pm.dsge(Y_d=1).plot("impulse response")
    both = pm.dsge(W_bar=0.75, name="A").compare(pm.dsge(Y_d=1, name="B"))
    assert both.data.loc["L", "B"] == pytest.approx(1)
    with pytest.raises(ValueError, match="different equations"):
        both.plot()
    assert "Prices are flexible in A" in repr(pm.dsge(name="A").compare(pm.dsge(Y_d=1.1, name="B")).table())
    typed = pm.learn.dsge("A = 1, K = 1, l = 0.9, c = 0.6, Y_d = 1.15\nL = (Y_d / (A K^(1/3)))^(3/2)\nw = c L / l")
    assert typed.check().good and typed.plot().text == pm.dsge(Y_d=1.15).plot().text


@pytest.mark.parametrize("graph", [pm.money_market().change(M_s=4).plot(), pm.life_cycle().change(T=90).plot(), pm.mistaken_recession().plot(), pm.as_ad().change(o=2).plot("aggregate demand"), pm.dsge(Y_d=1).change(Y_d=1.15).plot()])
def test_the_page_of_each_graph(graph):
    page = page_of(graph)
    assert page["steps"] and page["sliders"] and len(graph._repr_html_()) < 200_000
    for word in ("?", "nan", "None", "—"):
        assert word not in graph.text.replace("?", "", 3)
