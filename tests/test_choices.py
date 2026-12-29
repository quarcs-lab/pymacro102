"""The eleven choices after the audit (issue 26): what the library does now, and where it says that it goes further than the book."""

import csv
import math
from pathlib import Path

import numpy as np
import pytest
from helpers import moved, positions_of
from scipy import stats
from scipy.optimize import brentq, minimize_scalar

import pymacro102 as pm
from pymacro102.models.catchup import same_variance

ROOT = Path(__file__).parent.parent


def text_of(*names: str) -> str:
    return "\n".join((ROOT / name).read_text(encoding="utf-8") for name in names)


# 1 to 5: words -------------------------------------------------------------------------------------


def test_the_words_of_the_five_small_choices():
    assert "marginal product of capital, before depreciation" in pm.solow().meaning["r*"]
    assert "For yearly data, this equation is a close approximation" in text_of("tools/build_notebook.py")
    assert "not chosen by chance" in text_of("tools/build_notebook.py") and "not chosen by chance" in text_of("tools/lessons.py")
    assert "not chosen by chance" in pm.solow().plot("convergence")._picture.source
    rate = pm.as_ad().change(a=-2).plot("interest rate")
    assert "inflation of the same year" in rate._picture.source and "inflation of last year" in rate._picture.source
    texts = text_of("tools/chapters.py", "tools/lessons.py", "tools/model_pages.py", "src/pymacro102/models/institutions.py")
    assert "fertile soil" in texts and texts.count("healthy climate") == texts.count("The book uses a healthy climate") + texts.count("because a healthy climate")


def test_the_growth_of_capital_per_person_is_close_to_the_equation():
    """With whole years, the change is smaller by the factor 1/(1 + n), and the steady state is the same."""
    s, n, d, A = 0.2, 0.01, 0.05, 1.0
    exact = lambda k: (k + s * A * k ** (1 / 3) - d * k) / (1 + n) - k  # noqa: E731
    near = lambda k: s * A * k ** (1 / 3) - (n + d) * k  # noqa: E731
    assert all(exact(k) == pytest.approx(near(k) / (1 + n)) for k in (0.5, 2, 9))
    assert brentq(exact, 1, 50) == pytest.approx(brentq(near, 1, 50))


# 6: shares in logs ---------------------------------------------------------------------------------


@pytest.mark.parametrize("numbers", [{}, {"y": 0.29, "KY": 1.15, "h": 0.77}, {"y": 0.9, "h": 1.2, "alpha": 0.5}])
def test_the_log_shares_add_up(numbers):
    m = pm.development_accounting(**numbers)
    assert m["log_TFP"] + m["log_K"] + m["log_h"] == pytest.approx(1)
    assert m["log_TFP"] == pytest.approx(math.log(m["TFP"]) / math.log(m["y"]))
    assert m["share_TFP"] == pytest.approx((1 / m["TFP"]) / (1 / m["TFP"] + 1 / (m["capital"] * m["h"])))  # the measure of the book stays


def test_both_measures_stand_side_by_side():
    text = pm.development_accounting(country="Mexico").plot().text
    assert "In logs, the share of productivity is 86.3 percent" in text and "70.9 percent" in text
    assert "not in the book" in text_of("tools/model_pages.py").split("**shares in logs**")[1][:40]


# 7: a wage that catches up -------------------------------------------------------------------------


def test_the_sticky_wage_catches_up():
    """The same path in a few lines of own code: the shock fades, and 26 percent of the wages move to the level that clears the market."""
    m = pm.dsge(W_bar=0.75, A=0.97, P=1.05)
    A, W, P, work, c, rho = 0.97, 0.75, 1.05, 0.9, 0.6, 0.958
    path = m.simulate(quarters=40).data
    for _, row in path.iterrows():
        demand, supply = (2 / 3 * A / (W / P)) ** 3, work * (W / P) / c
        assert (row["A"], row["W_bar"], row["L"]) == pytest.approx((A, W, min(demand, supply)), rel=1e-9)
        A = 1 + rho * (A - 1)
        W += 0.26 * (P * c / work * (2 / 3 * A * work / c) ** 0.75 - W)  # a new wage clears the market of its own quarter
    assert len(path) == 41 and m["ξ"] == 0.74 and "Smets and Wouters" in text_of("tools/model_pages.py")


def test_the_first_quarter_and_a_fixed_wage_are_the_ones_of_the_book():
    for name in ("L", "w", "U", "Y"):
        assert pm.dsge(W_bar=0.75, A=0.9)[name] == pm.dsge(W_bar=0.75, A=0.9, xi=1)[name]
    fixed = pm.dsge(W_bar=0.75, xi=1).simulate(quarters=20).data
    assert (fixed["W_bar"] == 0.75).all()
    with pytest.raises(ValueError):
        pm.dsge(xi=0.5)


def test_money_is_neutral_in_the_end():
    a, b = (pm.dsge(W_bar=0.75, P=p).simulate(quarters=40).data["L"].to_numpy() for p in (1, 1.05))
    assert b[0] - a[0] == pytest.approx(0.111, abs=1e-3) and 0 < b[8] - a[8] < 0.02 and abs(b[-1] - a[-1]) < 1e-4


# 8 and 9: a tax ------------------------------------------------------------------------------------


@pytest.mark.parametrize("numbers", [{"tau": 0.25}, {"tau": 0.25, "b_d": 2}, {"tau": 0.6, "a_s": 20}, {"tau": 0.0}])
def test_who_pays_the_tax_and_the_revenue(numbers):
    m = pm.labor_market(**numbers)
    v = {"a_d": 100, "b_d": 1, "a_s": 10, "b_s": 1} | numbers
    tax = v["tau"]
    gap = lambda L, t: (1 - t) * (v["a_d"] - v["b_d"] * L) - (v["a_s"] + v["b_s"] * L)  # noqa: E731
    with_tax, without = (brentq(gap, 0, 100, args=(t,)) for t in (tax, 0))
    pays, paid = v["a_d"] - v["b_d"] * with_tax, v["a_d"] - v["b_d"] * without
    assert m["L*"] == pytest.approx(with_tax)
    assert (m["by_firms"], m["by_workers"]) == pytest.approx((pays - paid, paid - (1 - tax) * pays), abs=1e-9)
    assert m["by_firms"] + m["by_workers"] == pytest.approx(tax * pays) and m["revenue"] == pytest.approx(tax * pays * with_tax)


def test_the_highest_revenue():
    best = minimize_scalar(lambda t: -pm.labor_market(tau=t)["revenue"], bounds=(0, 0.9), method="bounded")
    graph = pm.labor_market().change(tau=0.25).plot("tax revenue")
    assert "The highest revenue is 1,012.5, at a tax rate of about 58.1 percent" in graph.text and (best.x, -best.fun) == pytest.approx((0.581, 1012.5), abs=0.05)
    assert "This graph is not in the book" in graph._picture.source
    for now in positions_of(graph, 3):
        here = moved(graph, now)
        v = here._state.now
        rate = [pm.labor_market(**{k: x for k, x in v.items() if k in ("a_d", "b_d", "a_s", "b_s")} | {"tau": v["τ"] + e})["revenue"] for e in (-0.004, 0.004) if 0 <= v["τ"] + e <= 0.95]
        if len(rate) == 2 and "brings more" in here.text:
            assert rate[1] >= rate[0] - 1e-6, (now, here.text)
        if len(rate) == 2 and "brings less" in here.text:
            assert rate[1] <= rate[0] + 1e-6, (now, here.text)


# 10: the paired test -------------------------------------------------------------------------------


def test_the_paired_test_is_the_one_of_scipy():
    gdp = pm.data("catching up").pivot(index="year", columns="country", values="gdp_per_person")
    last = np.log(gdp.loc[2019].to_numpy())
    for year in range(1960, 2010):
        x = np.log(gdp.loc[year].to_numpy())
        assert same_variance(x, last) == pytest.approx(stats.pearsonr(x + last, last - x).pvalue, abs=1e-9)
    graph = pm.convergence().plot("dispersion")
    for year, words in ((1960, "p is below 0.001"), (2000, "not statistically clear: in the paired test, p = 0.21"), (2006, "is statistically clear: in the paired test, p = 0.035")):
        assert words in moved(graph, {}, year=year - 1960).text
    assert "chosen after a look at the data" in graph._picture.source


# 11: the same years --------------------------------------------------------------------------------


def test_money_and_inflation_use_the_same_years():
    t = pm.data("money growth")
    with open(ROOT / "tools/data/broad_money_growth.csv", encoding="utf-8") as f:
        yearly = {}
        for row in csv.DictReader(f):
            yearly.setdefault(row["iso3"], {})[int(row["year"])] = float(row["money_growth"])
    for row in t.itertuples():
        here = [y for y in yearly[row.code] if row.first_year <= y <= row.last_year]
        assert 20 <= row.years <= len(here)
        if row.years == len(here):
            assert row.money_growth == pytest.approx(np.mean([yearly[row.code][y] for y in here]), abs=2e-3), row.country
    angola = t.set_index("country").loc["Angola"]
    assert angola.inflation == pytest.approx(193.8, abs=0.1) and angola.first_year >= 1995


# What a fresh reading of these changes found -------------------------------------------------------


def test_a_wage_that_changes_in_every_quarter_is_a_flexible_wage():
    sticky, free = (m.simulate(quarters=6).data for m in (pm.dsge(W_bar=0.75, A=0.7, rho=0.5, xi=0), pm.dsge(A=0.7, rho=0.5)))
    assert sticky["L"].to_numpy()[1:] == pytest.approx(free["L*"].to_numpy()[1:])


def test_the_words_about_the_wage_at_unusual_places():
    text = pm.dsge(W_bar=0.75, A=1.13).plot("impulse response").text
    assert "Only a part" not in text and "The shock is not the only reason" in text
    graph = pm.dsge(W_bar=0.75).change(P=1.05).plot("impulse response")
    here = moved(graph, {"ξ": 1.0})
    assert "Now no wage changes" in " ".join(s["text"] for s in here.steps) and "never changes here" in here.text
    assert "a wage lasts 1 quarter on average" in moved(graph, {"ξ": 0.01}).text
    calm = moved(pm.dsge(W_bar=pm.dsge()["w*"]).plot("impulse response"), {"A": 1.0}).text
    assert "stay in their steady state" in calm and "comes back" not in calm
    two = pm.dsge(W_bar=0.75, xi=1).compare(pm.dsge(W_bar=0.75, xi=0.9, name="Mainland")).plot().text
    assert "in Islandia never changes" in two and "in Mainland change to the level that clears the market, so a wage lasts 10 quarters" in two


def test_the_revenue_at_unusual_places():
    graph = pm.labor_market(w_bar=65).plot("tax revenue")
    assert "no tax revenue at any tax rate" in moved(graph, {"a_d": 60.0, "τ": 0.5}).text
    steps = pm.labor_market(w_bar=65, tau=0.6).change(tau=0.8).plot("tax revenue").steps
    assert "but fewer people work" in " ".join(s["text"] for s in steps)
    steps = pm.labor_market(w_bar=65, tau=0.05).change(tau=0.15).plot("tax revenue").steps
    assert "fewer people work" not in " ".join(s["text"] for s in steps)
    wide = moved(pm.labor_market(a_s=0).change(tau=0.25).plot("tax revenue"), {"b_s": 0.2, "b_d": 3.0}).text
    assert "rises up to the highest tax rate of this graph" in wide and "highest revenue is" not in wide


def test_no_gap_has_no_shares():
    m = pm.development_accounting(y=1)
    assert math.isnan(m["log_TFP"]) and "no gap to explain" in m.plot().text and "no gap to explain" in m.change(h=0.5).plot().text
    assert "In logs" not in pm.development_accounting(y=0.9, h=0.6).plot().text


def test_the_tax_slider_of_q_ends_where_q_is_zero():
    graph = pm.investment(tau=0).change(tau=0.1).plot("tobin q")
    taxes = next(s["values"] for s in graph._picture.sliders if s["letter"] == "τ")
    assert max(taxes) < 0.2 and all("no answer" not in moved(graph, {"τ": t}).text for t in taxes)
    assert "earns less than its depreciation after the tax" in str(pm.investment(tau=0.35).table())
    assert "After the tax, a machine earns less than its depreciation here" in pm.investment(tau=0.35).plot("tobin q").text


def test_a_p_value_beside_the_limit():
    assert "p = 0.0496" in moved(pm.convergence().plot("dispersion"), {}, year=29).text
