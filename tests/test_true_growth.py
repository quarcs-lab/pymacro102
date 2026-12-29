"""True data in the models of growth. Every number is calculated a second time from the files, with the csv module and without the library."""

from __future__ import annotations

import csv
import math
from collections import defaultdict
from importlib.resources import files

import numpy as np
import pytest
from helpers import moved

import pymacro102 as pm


def rows(name: str, year: str = "year") -> dict[str, dict[int, dict[str, float]]]:
    found: dict = defaultdict(dict)
    with (files("pymacro102") / "datasets" / f"{name}.csv").open(encoding="utf-8", newline="") as file:
        for r in csv.DictReader(file):
            found[r["country"]][int(r[year])] = {k: float(v) for k, v in r.items() if k not in ("country", "code", year, "oil", "small") and v} | {k: r[k] == "True" for k in ("oil", "small") if k in r}
    return found


PENN, WORK, SCHOOL = rows("penn"), rows("accounting"), rows("schooling", "first_year")
US = "United States"
LEAD = ["Bolivia", "Japan", US]


def income(country: str, year: int) -> float:
    one = PENN[country][year]
    return one["real_gdp"] / one["population"] / 1000


def close(value: float) -> object:
    return pytest.approx(value, rel=1e-3, abs=1e-6)


# Growth ---------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("country, start, end", [*((i, 1990, 2023) for i in LEAD), ("Japan", 1970, 1990)])
def test_growth_takes_the_first_income_and_the_compound_rate(country, start, end):
    m = pm.growth(country=country, start=start, end=end)
    g = (income(country, end) / income(country, start)) ** (1 / (end - start)) - 1
    assert m.y == close(income(country, start)) and m.g == close(g)
    graph = m.plot("data")
    line = {t: income(country, start) * (1 + g) ** (t - start) for t in range(start, end + 1)}
    far = max(line, key=lambda t: abs(income(country, t) / line[t] - 1))
    gap = 100 * (income(country, far) / line[far] - 1)
    assert f"farthest from this line in {far}, {abs(gap):.1f}".removesuffix(".0") in graph.text and ("above it" if gap > 0 else "below it") in graph.text
    ends = [list(t.y)[-1] for t in graph.figure.data if t.y is not None and len(t.y) == end - start + 1]
    assert all(v == pytest.approx(income(country, end), rel=3e-3) for v in ends) and len(ends) >= 2


def test_growth_says_a_fall_when_income_fell():
    m = pm.growth(country="Argentina", start=1975, end=1990)
    assert m.g < 0 and "average fall of 1.56 percent a year" in m.plot("data").text and "−" not in m.plot("data").text
    assert "halves every" in m.plot().text


def test_the_graph_beside_the_data_needs_a_country_and_takes_another_one():
    assert "data" not in pm.growth().graphs and "data" in pm.growth(country="Bolivia").graphs
    with pytest.raises(ValueError, match="needs a real country"):
        pm.growth().plot("data")
    assert "GDP per person of Japan, 2000 to 2010" in pm.growth(country="Bolivia", start=2000, end=2010).plot("data", country="Japan").title


def test_the_sentence_beside_the_data_stays_true_when_a_slider_moves():
    for m, moves in ((pm.growth(country="Bolivia"), {"g": 0.04}), (pm.solow_romer(country="Bolivia"), {"n": 0.04})):
        text = moved(m.plot("data"), moves).text
        assert "black line grows" not in text and "with other numbers" in moved(m.plot("data"), moves).title


# Production -----------------------------------------------------------------------------------------------


@pytest.mark.parametrize("country, year", [("Bolivia", 2023), ("Japan", 2023), (US, 2023), ("Bolivia", 1990), ("Cambodia", 1995)])
def test_production_has_capital_from_the_data_and_productivity_as_what_is_left(country, year):
    m, mine, us = pm.production(country=country, year=year), PENN[country][year], PENN[US][year]
    k, y = mine["capital_per_person"] / us["capital_per_person"], mine["gdp_per_person"] / us["gdp_per_person"]
    assert close(k) == m.K and close(y / k ** (1 / 3)) == m.A and m.L == 1
    assert m["Y*"] == m["y*"] == close(y)
    graph = m.plot("data")
    assert f"In {year}," in graph.text and str(year) in graph._picture.source
    if country != US:
        assert f"{100 * y:.1f}".removesuffix(".0") + " percent of the American one" in graph.text and f"give {y / k ** (1 / 3):.3g}." in graph.text


def test_the_graph_of_production_is_the_one_of_the_book_without_a_country():
    a, b = pm.production().plot("data", country="Bolivia"), pm.production().plot("predicted income", country="Bolivia")
    assert a.text == b.text and a._picture.source == b._picture.source and "total factor productivity" not in a.text
    assert "always equal to one" in str(pytest.raises(ValueError, pm.production().plot, "data", country=US).value)
    for name in ("predicted income", "capital and income", "productivity"):  # the model puts its country into the other graphs too
        assert "Bolivia" in pm.production(country="Bolivia").plot(name).text


# Ideas ----------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("country, start, end", [("Bolivia", 1990, 2023), (US, 1990, 2023), ("Japan", 1960, 1990)])
def test_solow_romer_takes_investment_and_population_growth(country, start, end):
    m = pm.solow_romer(country=country, start=start, end=end)
    years = range(start, end + 1)
    s = sum(PENN[country][t]["investment_rate"] for t in years) / len(years) / 100
    n = (PENN[country][end]["population"] / PENN[country][start]["population"]) ** (1 / (end - start)) - 1
    assert m.s == close(s) and m.n == close(n) and m.d == 0.05
    assert m["g_y*"] == pytest.approx((1 + m.n) ** 1.0 - 1) and m.y == pytest.approx(m["y*"])


def test_the_model_with_ideas_starts_at_the_income_of_the_data():
    graph = pm.solow_romer(country="Bolivia").plot("data")
    start = [list(t.y)[0] for t in graph.figure.data if t.y is not None and len(t.y) == 34]
    assert all(v == pytest.approx(income("Bolivia", 1990), rel=1e-3) for v in start) and len(start) >= 2
    assert {"N", "A", "K"}.isdisjoint(i["letter"] for i in graph._picture.sliders)
    assert "ideas of the whole world" in graph.text


def test_a_country_without_population_growth_gets_an_explanation():
    with pytest.raises(ValueError, match="hardly grew .0.02 percent a year, 1990 to 2023.*no balanced growth path"):
        pm.solow_romer(country="Japan")
    with pytest.raises(ValueError, match="became smaller"):
        pm.solow_romer(country="Bulgaria")


@pytest.mark.parametrize("country", [*LEAD, "China"])
def test_romer_keeps_its_numbers_and_shows_a_real_country_beside_a_straight_line(country):
    graph = pm.romer().plot("data", country=country)
    years = np.arange(1970, 2024)
    y = np.array([income(country, t) for t in years])
    x = years - years.mean()
    slope = (x * np.log(y)).sum() / (x**2).sum()
    line = np.exp(np.log(y).mean() + slope * x)
    far = int(np.abs(y / line - 1).argmax())
    early, late = (y[27] / y[0]) ** (1 / 27) - 1, (y[-1] / y[27]) ** (1 / 26) - 1
    for text in (f"grew by {100 * (math.exp(slope) - 1):.1f} percent a year on this line", f"farthest from it in {years[far]}, {abs(100 * (y[far] / line[far] - 1)):.1f}".removesuffix(".0"), f"grew by {100 * early:.1f} percent a year, and from 1997", f"it grew by {100 * late:.1f}"):
        assert text.replace(".0 percent", " percent") in graph.text, text
    assert pm.romer().true is None


# Human capital --------------------------------------------------------------------------------------------


@pytest.mark.parametrize("country", LEAD)
def test_the_model_with_human_capital_takes_three_numbers(country):
    m, one = pm.augmented_solow(country=country), SCHOOL[country][1990]
    assert m.s_K == close(one["investment_rate"] / 100) and m.n == pytest.approx(one["population_growth"] / 100, abs=2e-4) and m.s_H == close(one["schooling"] / 100)
    assert m["y*"] == pytest.approx(m.s_K * m.s_H / (m.n + 0.05) ** 2)  # with both shares at one third
    assert m.k == pytest.approx(m["k*"]) and "secondary school, 1990 to 2023" in repr(m.sources())


def test_the_graph_with_human_capital_predicts_and_describes_correctly():
    found = {}
    for c, one in SCHOOL.items():
        t = PENN[c]
        if 1990 not in one or "schooling" not in one[1990] or one[1990]["oil"] or c == "Venezuela" or t[2023]["population"] < 1:
            continue
        if any("investment_rate" not in t.get(y, {}) for y in range(1990, 2024)):
            continue
        s, n = sum(t[y]["investment_rate"] for y in range(1990, 2024)) / 34, (t[2023]["population"] / t[1990]["population"]) ** (1 / 33) - 1
        found[c] = (math.log(s), math.log(n + 0.05), math.log(one[1990]["schooling"]), math.log(t[2023]["gdp_per_person"]))
    k, n, h, y = np.array(list(found.values())).T

    def fit(*x) -> float:
        X = np.column_stack([np.ones(len(y)), *x])
        return 100 * (1 - ((y - X @ np.linalg.solve(X.T @ X, X.T @ y)) ** 2).sum() / ((y - y.mean()) ** 2).sum())

    graph = pm.augmented_solow(country="Bolivia").plot("data")
    me, us = found["Bolivia"], found[US]
    said = {b: math.exp(((me[0] - us[0]) / 3 + b * (me[2] - us[2]) - (1 / 3 + b) * (me[1] - us[1])) / (2 / 3 - b)) for b in (0, 1 / 3)}
    for text in (f"predicts {said[1 / 3]:.3g} times", f"it is {math.exp(me[3] - us[3]):.3g} times", f"these {len(found)} countries", f"go with {fit(k, n):.0f} percent", f"With schooling, it is {fit(k, n, h):.0f} percent", "This is a correlation"):
        assert text in graph.text, text
    assert f"predicts {said[0]:.3g} times" in moved(graph, {"β": 0}).text
    solow = pm.solow(country="Bolivia").plot("data").text  # without human capital, it is the Solow model
    assert f"predicts {said[0]:.3g} times" in solow
    assert "Every other country" in pm.augmented_solow(country=US).plot("data").text


def test_the_period_of_schooling_follows_the_years_and_a_gap_is_told():
    assert pm.augmented_solow(country="Bolivia", start=1960, end=1985).s_H == close(SCHOOL["Bolivia"][1960]["schooling"] / 100)
    japan = pm.augmented_solow(country="Japan", start=1960, end=1985)
    assert japan.s_H == 0.1 and "no schooling of Japan for 1960 to 1985" in repr(japan.sources())
    assert pm.augmented_solow(country="Japan", start=1960, end=1985, s_H=0.12).s_H == 0.12  # no data, so the student can write it
    with pytest.raises(ValueError, match="s_H comes from the data"):
        pm.augmented_solow(country="Bolivia", s_H=0.2)
    with pytest.raises(ValueError, match="oil in the ground"):
        pm.augmented_solow(country="Saudi Arabia").plot("data")


# Convergence ----------------------------------------------------------------------------------------------


@pytest.mark.parametrize("country", LEAD)
def test_convergence_takes_population_growth_and_finds_its_country(country):
    m = pm.convergence(country=country)
    n = (PENN[country][2023]["population"] / PENN[country][1990]["population"]) ** (1 / 33) - 1
    assert m.n == close(n) and m["β"] == pytest.approx(2 / 3 * (m.n + 0.07)) and m["half_life"] == pytest.approx(math.log(2) / m["β"])
    assert m.plot("data").text == m.plot("countries").text and country in m.plot("data").text


def test_the_years_of_convergence_have_another_name():
    assert pm.convergence(country="Japan", period=(1960, 1990)).n == pm.solow(country="Japan", start=1960, end=1990).n
    for call, words in ((dict(country="Japan", start=1960), r"period=\(1960, 2023\)"), (dict(period=(1960, 1990)), "a real country"), (dict(country="Japan", period=1960), "two years"), (dict(country="Japan", n=0.02), "change it afterwards")):
        with pytest.raises(ValueError, match=words):
            pm.convergence(**call)


# Accounting ------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("country, labor", [*((i, None) for i in LEAD), ("Japan", "quality"), (US, "hours")])
def test_growth_accounting_keeps_its_averages_of_yearly_rates(country, labor):
    m, t = pm.growth_accounting(country=country, labor=labor), WORK[country]

    def work(y: int) -> float:
        return t[y]["workers"] * (t[y]["hours"] if labor else 1) * (t[y]["human_capital"] if labor == "quality" else 1)

    years = range(1990, 2024)
    rates = [100 * sum(f(y) / f(y - 1) - 1 for y in years) / 34 for f in (lambda y: t[y]["gdp"], lambda y: t[y]["capital"], work)]
    assert [m.g_Y, m.g_K, m.g_L] == [pytest.approx(v, abs=6e-4) for v in rates]
    assert m["g_A"] == pytest.approx(rates[0] - 0.33 * rates[1] - 0.67 * rates[2], abs=2e-3)
    assert m.plot("data").text == m.plot("countries").text and "yearly growth rates" in repr(m.sources())


@pytest.mark.parametrize("country, year", [("Bolivia", 2023), ("Japan", 2023), ("Bolivia", 1990)])
def test_development_accounting_keeps_its_three_numbers(country, year):
    m, mine, us = pm.development_accounting(country=country, year=year), WORK[country][year], WORK[US][year]
    y, ratio, h = ((f(mine) / f(us)) for f in (lambda t: t["output"] / t["workers"], lambda t: t["capital_now"] / t["output_now"], lambda t: t["human_capital"]))
    assert [m.y, m.KY, m.h] == [pytest.approx(v, abs=6e-5) for v in (y, ratio, h)]
    assert m["TFP"] == pytest.approx(y / (ratio ** (0.33 / 0.67) * h), rel=1e-3)
    graph = m.plot("data")
    assert f"In {year}," in graph.text and graph.text == m.plot("countries").text and f"was {m.y:.3g} times" in graph.text.replace("0.07 times", f"{m.y:.3g} times")


# The table of a student, and the typed form ------------------------------------------------------------------

YEARS = list(range(2000, 2021))
REGION = {
    "year": YEARS, "real_gdp": [6000 * 1.04**i for i in range(21)], "population": [1.5 * 1.01**i for i in range(21)], "real_capital": [15000 * 1.05**i for i in range(21)], "workers": [0.7 * 1.02**i for i in range(21)],
    "investment_rate": [22.0] * 21, "gdp_per_person": [4000 * 1.03**i for i in range(21)], "capital_per_person": [10000 * 1.03**i for i in range(21)], "human_capital": [2.4] * 21,
}  # fmt: skip


def test_a_student_brings_a_table():
    mine = dict(data=REGION, country="My region")
    g = pm.growth(**mine)
    assert g.y == close(4) and g.g == close(1.04 / 1.01 - 1) and "of 2021" not in g.plot("data")._picture.source
    assert pm.growth(data={i: REGION[i] for i in ("year", "gdp_per_person")}).g == close(0.03)
    us = PENN[US][2020]
    p = pm.production(**mine)
    assert close(10000 * 1.03**20 / us["capital_per_person"]) == p.K and p["Y*"] == close(4000 * 1.03**20 / us["gdp_per_person"])
    assert "your table for My region" in p.plot("data")._picture.source and "In 2020, GDP per person of My region" in p.plot("data").text
    r = pm.solow_romer(**mine)
    assert r.s == 0.22 and r.n == close(0.01) and "My region" in r.plot("data").title
    a = pm.augmented_solow(**mine, s_H=0.12)
    assert (a.s_K, a.s_H) == (0.22, 0.12) and pm.convergence(**mine).n == close(0.01)
    w = pm.growth_accounting(**mine)
    assert [w.g_Y, w.g_K, w.g_L] == [close(4), close(5), close(2)] and "2001 to 2020" in repr(w.sources())
    d = pm.development_accounting(**mine)
    people = REGION["population"][-1] / REGION["workers"][-1]
    assert d.y == close(REGION["gdp_per_person"][-1] * people / (us["gdp_per_person"] * us["population"] / us["workers"]))
    assert d.h == close(2.4 / us["human_capital"]) and "My region" in d.plot("data").text


def test_a_table_without_a_column_says_what_is_missing():
    few = {"year": YEARS, "investment_rate": [22.0] * 21, "population": REGION["population"]}
    for call, words in (
        (lambda: pm.growth(data=few), "real_gdp"), (lambda: pm.production(data=few), "capital_per_person"), (lambda: pm.growth_accounting(data=few), "real_capital"), (lambda: pm.development_accounting(data=few), "human_capital"),
        (lambda: pm.solow_romer(data=few).plot("data"), "real_gdp"), (lambda: pm.augmented_solow(data=few).plot("data"), "gdp_per_person"), (lambda: pm.growth_accounting(data=REGION).plot("data"), "contributions"),
        (lambda: pm.growth_accounting(data=REGION, labor="hours"), "no hours"), (lambda: pm.production(country="Bolivia", year=1950), "from 1980 to 2023"), (lambda: pm.production(year=1990), "a real country"),
    ):  # fmt: skip
        with pytest.raises(ValueError, match=words):
            call()


TYPED = {
    "growth": ("g = 0.01, y0 = 1\nΔy = g y", dict(country="Japan")),
    "production": ("A = 1, K = 8, L = 64\nY* = A K^(1/3) L^(2/3)", dict(country="Bolivia", year=2000)),
    "solow_romer": ("s = 0.05, d = 0.05, z = 1, l = 0.1, gamma = 2/3, n = 0.03, N0 = 1, A0 = 3.33, K0 = 3\nY = A^gamma K^(1/3) ((1 - l) N)^(2/3)\ny = Y / N\nΔK = s Y - d K\nΔA = z l N\nΔN = n N", dict(country="Bolivia")),
    "convergence": ("alpha = 1/3, n = 0.01, g = 0.02, d = 0.05\nbeta = (1 - alpha) (n + g + d)", dict(country="Japan", period=(1960, 1990))),
    "augmented_solow": ("s_K = 0.2, s_H = 0.1, n = 0.01, g = 0.02, d = 0.03, alpha = 1/3, beta = 1/3, k0 = 10, h0 = 5\ny = k^alpha h^beta\nΔk = s_K y - (n + g + d) k\nΔh = s_H y - (n + g + d) h", dict(country="Bolivia")),
    "growth_accounting": ("g_Y = 3, g_K = 3, g_L = 1.5, alpha = 1/3\ng_A = g_Y - alpha g_K - (1 - alpha) g_L", dict(country="China", labor="hours")),
    "development_accounting": ("y = 0.25, KY = 0.8, h = 0.7, alpha = 1/3\nTFP = y / (KY^(alpha / (1 - alpha)) h)", dict(country="Mexico", year=2000)),
}  # fmt: skip


@pytest.mark.parametrize("name", TYPED)
def test_a_typed_model_takes_the_same_data(name):
    text, real = TYPED[name]
    mine, short = getattr(pm.learn, name)(text, **real), getattr(pm, name)(**real)
    for letter in short.of_data:
        if letter in mine._numbers:
            assert mine[letter] == short[letter], letter
    assert mine.name == real["country"] and "Data: Penn World Table" in mine.plot()._picture.source
    assert mine.plot("data").title == short.plot("data").title and mine.check().good is not False


@pytest.mark.parametrize("name, typed", [("growth", "g"), ("production", "K"), ("solow_romer", "s"), ("augmented_solow", "s_K"), ("growth_accounting", "g_Y"), ("development_accounting", "y")])
def test_a_typed_number_and_a_country_do_not_go_together(name, typed):
    with pytest.raises(ValueError, match="change it afterwards"):
        getattr(pm, name)(country="Bolivia", **{typed: 0.3})
