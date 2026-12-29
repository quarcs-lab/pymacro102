"""True data in the models of money, unemployment, and the short run. The numbers are calculated a second time from the files, without the library."""

from __future__ import annotations

import csv
from collections import defaultdict
from importlib.resources import files
from statistics import mean

import numpy as np
import pytest

import pymacro102 as pm


def rows(name: str) -> dict[str, dict[int, dict[str, float]]]:
    """A file of the package, read without pandas: found["Bolivia"][2000]["inflation"]."""
    found: dict = defaultdict(dict)
    with (files("pymacro102") / "datasets" / f"{name}.csv").open(encoding="utf-8", newline="") as file:
        for r in csv.DictReader(file):
            found[r.get("country", "United States")][int(r["year"])] = {k: float(v) for k, v in r.items() if k not in ("country", "code", "year") and v}
    return found


PENN, BANK, IMF, RATES, US = rows("penn"), rows("world_bank"), rows("imf"), rows("rates"), rows("united_states")["United States"]


def near(a: float, b: float) -> bool:
    return a == pytest.approx(b, rel=6e-4, abs=1e-3)  # a number of a model has four digits


def years_with(*series: dict[int, float], start: int = 0, end: int = 9999) -> list[int]:
    return [y for y in sorted(set.intersection(*(set(s) for s in series))) if start <= y <= end]


def one(table: dict, country: str, column: str) -> dict[int, float]:
    return {y: r[column] for y, r in table[country].items() if column in r}


def trend(values: list[float], smooth: float = 100) -> np.ndarray:
    """Hodrick and Prescott, written as one large least squares problem, and not as in the library."""
    n = len(values)
    bend = np.zeros((n - 2, n))
    for t in range(n - 2):
        bend[t, t : t + 3] = 1, -2, 1
    return np.linalg.lstsq(np.vstack([np.eye(n), smooth**0.5 * bend]), np.concatenate([values, np.zeros(n - 2)]), rcond=None)[0]


def own_gap(country: str) -> dict[int, float]:
    """Real GDP compared with its trend, from the growth rates of the IMF, and before them the ones of the Penn World Table."""
    real, rates = one(PENN, country, "real_gdp"), one(IMF, country, "growth")
    whole = {y: 100 * (real[y] / real[y - 1] - 1) for y in real if y - 1 in real} | rates
    path = [0.0]
    for y in sorted(whole):
        path.append(path[-1] + np.log(1 + whole[y] / 100))
    return dict(zip([min(whole) - 1, *sorted(whole)], 100 * (np.exp(np.array(path) - trend(path)) - 1), strict=True))


def least_squares(x: list[float], y: list[float]) -> tuple[float, float]:
    """The slope and R², from the sums."""
    mx, my = mean(x), mean(y)
    xy, xx, yy = sum((a - mx) * (b - my) for a, b in zip(x, y, strict=True)), sum((a - mx) ** 2 for a in x), sum((b - my) ** 2 for b in y)
    return xy / xx, xy**2 / (xx * yy)


# Money ----------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("country, start, end", [("Bolivia", 1990, None), ("Japan", 1990, None), ("United States", 1990, None), ("Brazil", 2000, 2019)])
def test_quantity_theory_takes_averages_of_the_same_years(country, start, end):
    m = pm.quantity_theory(country=country, start=None if start == 1990 else start, end=end)
    money, growth, prices = one(BANK, country, "money_growth"), one(IMF, country, "growth"), one(BANK, country, "inflation")
    years = years_with(money, growth, prices, start=start, end=end or 9999)
    assert near(m["g_M"], mean(money[y] for y in years)) and near(m["g_Y"], mean(growth[y] for y in years))
    assert m["g_V"] == 0 and near(m["π*"], m["g_M"] - m["g_Y"])
    assert (m.true.facts["g_M"].years, m.true.facts["g_M"].count) == ((years[0], years[-1]), len(years))
    said = m.plot("data").text
    assert f"{round(mean(prices[y] for y in years), 1):g} percent" in said and f"From {years[0]} to {years[-1]}" in said


def test_seigniorage_asks_what_if_new_money_paid_the_deficit():
    for country in ("Bolivia", "United States"):
        m = pm.seigniorage(country=country)
        balance, growth = one(IMF, country, "budget_balance"), one(IMF, country, "growth")
        base = one(RATES, country, "base_money")  # percent of GDP
        years = years_with(balance, growth, base, start=2000)
        assert near(m["σ"], -mean(balance[y] for y in years)) and near(m["g_Y"], mean(growth[y] for y in years)), country
        assert near(m["V"], 100 / mean(base[y] for y in years)), country
        assert "what-if" in m.true.note
    assert pm.seigniorage(country="Japan")["V"] == 12 and "V" not in pm.seigniorage(country="Japan").true.facts
    norway = pm.seigniorage(country="Norway")
    assert norway["σ"] == 3 and "σ" not in norway.true.facts and "no average deficit" in norway.true.note
    assert pm.seigniorage(country="Norway", sigma=5)["σ"] == 5  # the data do not set it, so a student can
    with pytest.raises(ValueError, match="New money cannot pay for the average deficit of Eritrea"):
        pm.seigniorage(country="Eritrea")


def test_the_graph_of_deficits_counts_correctly():
    start, end, found = 2000, 2025, {}
    for country in IMF:
        balance, prices = one(IMF, country, "budget_balance"), one(BANK, country, "inflation")
        b, p = ([s[y] for y in s if start <= y <= end] for s in (balance, prices))
        people = one(PENN, country, "population")
        large = people and people[max(people)] >= 1
        if country != "Venezuela" and large and min(len(b), len(p)) >= 0.9 * 26 and mean(p) > 0.05:
            found[country] = (-mean(b), mean(p))
    below = 0
    for sigma, prices in found.values():
        if sigma > 0:
            fast = 100 * sigma * 12 / (100 - sigma * 12) if sigma * 12 < 100 else 1e9
            below += 100 * ((100 + fast) / 103 - 1) > prices
    graph = pm.seigniorage().plot("data")
    assert graph.title == f"Deficits and inflation in {len(found)} countries"
    assert f"{below} of the {sum(s > 0.05 for s, _ in found.values())} countries with a deficit lie below the line" in graph.text
    assert near(found["Bolivia"][0], pm.seigniorage(country="Bolivia")["σ"])


def test_fisher_takes_both_rates_from_the_same_years():
    for country in ("Bolivia", "Japan", "United States"):
        m = pm.fisher(country=country)
        rate, prices = one(RATES, country, "short_rate"), one(BANK, country, "inflation")
        years = years_with(rate, prices, start=1990)
        assert near(m["i"], mean(rate[y] for y in years)) and near(m["π"], mean(prices[y] for y in years)), country
        said = m.plot("data").text
        below = sum(rate[y] < prices[y] for y in years)
        assert f"It was below zero in {below} of the {len(years)} years" in said, country
    year = pm.fisher(country="Japan", start=2023, end=2023)
    assert near(year["R"], RATES["Japan"][2023]["short_rate"] - BANK["Japan"][2023]["inflation"])
    assert year.true.facts["i"].what == "the short-term interest rate of 2023"
    assert "Bolivia" in pm.fisher().plot("data").title and "Japan" in pm.fisher().plot("data", country="JPN").title


# Unemployment ---------------------------------------------------------------------------------------------


def test_bathtub_starts_at_the_last_unemployment_rate():
    rate = one(IMF, "Bolivia", "unemployment")
    m = pm.bathtub(country="Bolivia")
    assert near(100 * m["u"], rate[max(rate)]) and (m["s"], m["f"]) == (0.01, 0.2)
    assert near(100 * pm.bathtub(country="Bolivia", end=2010)["u"], rate[2010])
    said = m.plot("data").text
    assert f"lowest in {min(rate, key=rate.get)}" in said and f"highest in {max(rate, key=rate.get)}" in said
    assert near(pm.bathtub(country="United States").change(s=0.02)["u*"], 1 / 11)
    with pytest.raises(ValueError, match="u0 comes from the data"):
        pm.bathtub(country="Bolivia", u0=0.1)
    with pytest.raises(ValueError, match="needs a real country"):
        pm.bathtub().plot("data")


def test_the_labor_market_keeps_its_numbers_beside_the_data():
    jobs = one(BANK, "Japan", "employment_rate")
    said = pm.labor_market().plot("data", country="Japan").text
    assert f"In {min(jobs)}, {round(jobs[min(jobs)], 1):g} percent" in said and f"In {max(jobs)}, it was {round(jobs[max(jobs)], 1):g} percent" in said
    assert f"The highest share was in {max(jobs, key=jobs.get)}, and the lowest one in {min(jobs, key=jobs.get)}" in said
    with pytest.raises(TypeError):
        pm.labor_market(country="Japan")


# The short run --------------------------------------------------------------------------------------------


def test_okun_law_with_a_trend_of_the_library():
    rate, gap = one(IMF, "Bolivia", "unemployment"), own_gap("Bolivia")
    years = sorted(rate)
    natural = dict(zip(years, trend([rate[y] for y in years]), strict=True))
    slope, share = least_squares([gap[y] for y in years], [rate[y] - natural[y] for y in years])
    m = pm.okun_law(country="Bolivia")
    last = years[-1]
    assert near(m["slope"], -slope) and near(m["Y_tilde"], gap[last]) and near(m["u_bar"], natural[last])
    assert f"R² of {share:.2f}" in m.true.facts["slope"].what and f"{len(years)} years" in m.true.facts["slope"].what
    assert "own trend" in m.true.facts["Y_tilde"].what and "least reliable" in m.true.note
    growth = one(IMF, "Bolivia", "growth")[last]
    assert near(m["g"], growth) and near(m["g_bar"], 100 * ((1 + growth / 100) * (1 + gap[last - 1] / 100) / (1 + gap[last] / 100) - 1))
    said = m.plot("data").text
    assert f"one of {len(years)} years in Bolivia" in said and f"{-slope:.2f} points lower" in said and f"{100 * share:.0f} percent of the variation" in said


def test_okun_law_with_official_estimates():
    t = {y: r for y, r in US.items() if y >= 1949 and "unemployment" in r and "natural_unemployment" in r and "short_run_output" in r}
    slope, share = least_squares([r["short_run_output"] for r in t.values()], [r["unemployment"] - r["natural_unemployment"] for r in t.values()])
    m = pm.okun_law(country="United States")
    assert near(m["slope"], -slope) and near(m["Y_tilde"], t[max(t)]["short_run_output"]) and near(m["u_bar"], t[max(t)]["natural_unemployment"])
    assert f"R² of {share:.2f}" in m.true.facts["slope"].what and not m.true.note
    gap, rate = one(RATES, "Japan", "output_gap"), one(IMF, "Japan", "unemployment")
    natural = dict(zip(sorted(rate), trend([rate[y] for y in sorted(rate)]), strict=True))
    years = years_with(gap, rate)
    assert near(pm.okun_law(country="Japan")["slope"], -least_squares([gap[y] for y in years], [rate[y] - natural[y] for y in years])[0])


def test_a_slope_with_the_wrong_sign_stays_the_one_of_the_book():
    m = pm.okun_law(country="Sudan")
    assert m["slope"] == 0.5 and "slope" not in m.true.facts and "slope does not come from the data" in m.true.note
    assert pm.okun_law(country="Sudan", slope=0.3)["slope"] == 0.3
    with pytest.raises(ValueError, match="slope comes from the data"):
        pm.okun_law(country="Bolivia", slope=0.3)


@pytest.mark.parametrize("country", ["Bolivia", "Japan", "United States"])
def test_phillips_curve_starts_where_the_country_is(country):
    prices = one(BANK, country, "inflation")
    gap = {"Bolivia": lambda: own_gap("Bolivia"), "Japan": lambda: one(RATES, "Japan", "output_gap"), "United States": lambda: {y: r["short_run_output"] for y, r in US.items() if y >= 1949 and "short_run_output" in r}}[country]()
    whole = [y for y in sorted(prices) if y - 1 in prices and y in gap]
    calm = [y for y in whole if max(prices[y], prices[y - 1]) <= 25]
    slope, share = least_squares([gap[y] for y in calm], [prices[y] - prices[y - 1] for y in calm])
    m = pm.phillips_curve(country=country)
    assert near(m["past π"], prices[whole[-1]]) and near(m["Y_tilde"], gap[whole[-1]]) and m["ν"] == 0.5
    assert f"over {len(calm)} years, {calm[0]} to {calm[-1]}, is {round(slope, 2):g}, with an R² of {share:.2f}" in m.true.note
    said = m.plot("data").text
    assert f"one of {len(calm)} years" in said and f"{round(abs(slope), 2):g} points {'higher' if slope > 0 else 'lower'}" in said
    assert (f"leaves out {len(whole) - len(calm)} years" in said) == (len(whole) > len(calm))
    if country == "Bolivia":
        assert 1985 not in calm and "above 25 percent" in m.true.note


# Tables of a student, and typed models ----------------------------------------------------------------------

MINE = {
    "year": [2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023],
    "inflation": [3.0, 4.0, 5.0, 4.0, 2.0, 6.0, 9.0, 5.0],
    "money_growth": [8.0, 9.0, 10.0, 7.0, 12.0, 11.0, 6.0, 5.0],
    "growth": [3.0, 3.0, 2.0, 2.0, -5.0, 6.0, 3.0, 2.0],
    "short_rate": [4.0, 5.0, 5.0, 4.0, 2.0, 3.0, 7.0, 8.0],
    "unemployment": [6.0, 6.0, 5.5, 5.5, 9.0, 8.0, 6.5, 6.0],
    "budget_balance": [-2.0, -2.0, -1.0, -1.0, -8.0, -5.0, -3.0, -2.0],
    "base_money": [10.0] * 8,
    "output_gap": [0.0, 0.5, 1.0, 1.0, -5.0, -1.0, 1.0, 0.5],
}


def test_a_student_brings_a_table():
    quantity = pm.quantity_theory(data=MINE, country="My country")
    assert (quantity["g_M"], quantity["g_Y"]) == (8.5, 2.0) and quantity.true.facts["g_M"].source == "your table"
    fisher = pm.fisher(data=MINE)
    assert (fisher["i"], fisher["π"]) == (4.75, 4.75)
    seigniorage = pm.seigniorage(data=MINE)
    assert (seigniorage["σ"], seigniorage["V"], seigniorage["g_Y"]) == (3, 10, 2)
    assert pm.bathtub(data=MINE)["u"] == 0.06
    phillips = pm.phillips_curve(data=MINE)
    assert (phillips["Y_tilde"], phillips["past π"]) == (0.5, 5)
    for m in (quantity, fisher, seigniorage, pm.bathtub(data=MINE), phillips):
        assert "My" in m.name and m.plot("data").title
    with pytest.raises(ValueError, match="A trend needs at least 15 years"):
        pm.okun_law(data=MINE)
    with pytest.raises(ValueError, match="needs the columns money_growth, growth, and inflation"):
        pm.quantity_theory(data={i: MINE[i] for i in ("year", "money_growth", "growth")}).plot("data")
    part = pm.data("countries").query("country == 'Chile'")[["year", "unemployment", "growth"]]  # a part of the table of the library is a table of the student
    assert "Data: your table" in repr(pm.okun_law(data=part, country="My country").sources())


@pytest.mark.parametrize(
    "name, lines",
    [
        ("quantity_theory", "g_M = 5, g_Y = 3, g_V = 0\npi* = g_M + g_V - g_Y"),
        ("seigniorage", "sigma = 3, V = 12, g_Y = 3\ng_M = 100 sigma V / (100 - sigma V)"),
        ("fisher", "i = 4, pi = 2\nR = i - pi"),
        ("bathtub", "s = 0.01, f = 0.2, u0 = 0.1\nΔu = s (1 - u) - f u\nu* = s / (s + f)"),
        ("phillips_curve", "Y_tilde = 2, nu = 0.5, o = 0, past pi = 2\npi = past pi + nu Y_tilde + o"),
        ("okun_law", "Y_tilde = -2, u_bar = 5, slope = 0.5\nu = u_bar - slope × Y_tilde"),
    ],
)
def test_true_data_replace_the_numbers_of_a_typed_model(name, lines):
    typed, usual = getattr(pm.learn, name)(lines, country="Bolivia"), getattr(pm, name)(country="Bolivia")
    for letter in typed.true.facts:
        assert typed[letter] == usual[letter]
    assert typed.name == "Bolivia" and typed.plot("data").title == usual.plot("data").title and typed.plot().title == usual.plot().title


def test_a_number_beside_a_country_belongs_to_the_student():
    text = repr(pm.phillips_curve(country="Japan", nu=0.3).sources())
    assert "Your number" in text and "From the book: o = 0 and years = 5." in pm.phillips_curve(country="Japan", nu=0.3).plot()._picture.source
