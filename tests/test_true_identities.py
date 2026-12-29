"""The expenditure on GDP, saving and investment, the policy rule, and purchasing power: the numbers of the book, and the ones of the data, calculated a second time from the files without the library."""

from __future__ import annotations

import csv
import math
from collections import defaultdict
from importlib.resources import files

import numpy as np
import pandas as pd
import pytest

import pymacro102 as pm
from pymacro102.models.taylor import _banks

COUNTRIES = ("Bolivia", "Japan", "United States")


def rows(name: str) -> dict[str, dict[int, dict[str, float]]]:
    """A file of the package, read without pandas."""
    found: dict = defaultdict(dict)
    with (files("pymacro102") / "datasets" / f"{name}.csv").open(encoding="utf-8", newline="") as file:
        for r in csv.DictReader(file):
            found[r["country"]][int(r["year"])] = {k: float(v) for k, v in r.items() if k not in ("country", "code", "year") and v}
    return found


@pytest.fixture(scope="module")
def penn():
    return rows("penn")


@pytest.fixture(scope="module")
def bank():
    return rows("world_bank")


@pytest.fixture(scope="module")
def imf():
    return rows("imf")


# The expenditure on GDP --------------------------------------------------------------------------------------


def test_the_expenditure_of_the_book():
    m = pm.gdp_expenditure()
    assert (m["Y"], m["used"], m["share_NX"]) == (100, 105, -5)
    assert m.change(I=25, NX=-10)["Y"] == 100
    with pytest.raises(ValueError, match="divides by zero|larger than zero"):
        pm.gdp_expenditure(C=1, I=0, G=0, NX=-5)


@pytest.mark.parametrize("country", COUNTRIES)
def test_the_four_shares_of_a_country(country, bank):
    m = pm.gdp_expenditure(country=country)
    names = {"C": "consumption", "I": "investment", "G": "government", "NX": "net_exports"}
    year = max(y for y, r in bank[country].items() if set(names.values()) <= r.keys())
    for i, column in names.items():
        assert m[i] == pytest.approx(bank[country][year][column], rel=5e-4)
    assert m["Y"] == pytest.approx(sum(bank[country][year][c] for c in names.values()), abs=0.02)
    assert str(year) in repr(m.sources()) and "add to 100." in repr(m.sources())


def test_shares_that_do_not_add_to_one_hundred_are_named(bank):
    whole = sum(bank["Zambia"][2024][c] for c in ("consumption", "investment", "government", "net_exports"))
    m = pm.gdp_expenditure(country="Zambia", year=2024)
    assert m["Y"] == pytest.approx(whole, abs=0.02) and abs(whole - 100) > 5
    assert f"add to {whole:.1f} and not to 100" in repr(m.sources())
    assert "do not always add to 100" in m.plot("data").text
    assert "add to 100 in every year" in pm.gdp_expenditure().plot("data", country="Bolivia").text


def test_the_years_of_a_country_are_the_ones_with_all_four_shares():
    with pytest.raises(ValueError, match="from 1970 to 2024"):
        pm.gdp_expenditure(country="Bolivia", year=1950)
    with pytest.raises(ValueError, match="needs a country"):
        pm.gdp_expenditure(year=2000)
    with pytest.raises(ValueError, match="come"):
        pm.gdp_expenditure(country="Bolivia", C=60)
    with pytest.raises(ValueError, match="net_exports"):
        pm.gdp_expenditure(country="My land", data={"year": [2020], "consumption": [60], "investment": [20], "government": [20]})


# Saving and investment ---------------------------------------------------------------------------------------


def test_saving_and_investment_of_the_book():
    m = pm.saving_and_investment()
    assert [m[i] for i in ("S_private", "S_government", "S", "NX", "S_foreign")] == [18, -3, 15, -5, 5]
    assert m["NX"] == m["Y"] - m["C"] - m["I"] - m["G"] == pm.gdp_expenditure()["NX"]  # equation (1) and equation (4)
    assert m.change(T=17)["NX"] == -5 and m.change(G=20)["NX"] == -10
    parts = pm.saving_and_investment(S_private=18, S_government=-3)
    assert parts["NX"] == -5 and "Y" not in parts._numbers


@pytest.mark.parametrize("country", COUNTRIES)
def test_saving_comes_from_one_source(country, imf):
    needs = {"national_saving", "total_investment", "current_account", "budget_balance"}
    year = max(y for y, r in imf[country].items() if needs <= r.keys())
    r, m = imf[country][year], pm.saving_and_investment(country=country)
    assert m["S"] == pytest.approx(r["national_saving"], abs=0.02)
    assert m["I"] == pytest.approx(r["total_investment"], abs=0.01)
    assert m["S_government"] == pytest.approx(r["budget_balance"], abs=0.01)
    assert m["NX"] == pytest.approx(r["national_saving"] - r["total_investment"], abs=0.03)
    sources = repr(m.sources())
    assert "International Monetary Fund" in sources and "World Bank" not in sources and "public investment" in sources
    assert f"{r['current_account']:.1f}".replace("-", "") in m.plot().text


def test_the_graph_of_saving_shows_averages_and_the_gap(imf):
    r = [v for v in imf["Japan"].values() if {"national_saving", "total_investment", "current_account"} <= v.keys()]
    means = [sum(v[c] for v in r) / len(r) for c in ("national_saving", "total_investment", "current_account")]
    gap = sum(abs(v["national_saving"] - v["total_investment"] - v["current_account"]) for v in r) / len(r)
    text = pm.saving_and_investment(country="Japan").plot("data").text
    for number in (*means, gap):
        assert f"{number:.1f}" in text, (number, text)
    budget = {y: (v["budget_balance"], v["current_account"]) for y, v in imf["Japan"].items() if {"budget_balance", "current_account"} <= v.keys()}
    pairs = [(b[0] - budget[y - 1][0]) * (b[1] - budget[y - 1][1]) for y, b in budget.items() if y - 1 in budget]
    assert f"in {sum(p > 0 for p in pairs)} of {len(pairs)} years" in text


def test_a_difference_in_the_statistics_is_said():
    text = pm.saving_and_investment(country="Bolivia", year=2022).plot().text
    assert "come from abroad" not in text and "4.3 points unexplained" in text and "the current account is 2.2 percent" in text
    assert "the two agree" in pm.saving_and_investment(country="Japan").plot().text


def test_the_two_forms_do_not_mix():
    for wrong in ({"S_private": 3}, {"S_private": 3, "S_government": 1, "C": 60}):
        with pytest.raises(ValueError):
            pm.saving_and_investment(**wrong)
    whole = "Y = 100, C = 70, I = 20, G = 15, T = 12\nNX = Y - C - G - I"
    assert pm.learn.saving_and_investment(whole)["NX"] == -5
    with pytest.raises(ValueError, match="leave out Y"):
        pm.learn.saving_and_investment(whole, country="Japan")


# The policy rule ---------------------------------------------------------------------------------------------


def test_the_rule_of_the_book():
    for pi in (-1, 2, 4, 6):
        assert pm.taylor_rule(pi=pi, x=0)["i"] == 1 + 1.5 * pi  # equation (10) with the numbers of Taylor
    assert pm.taylor_rule(Y_tilde=-4)["i"] == 5
    assert pm.taylor_rule(m=0, pi=9)["R"] == pm.taylor_rule(m=0, pi=1)["R"] == 2
    assert "below zero" in pm.taylor_rule(pi=-1, Y_tilde=-4).plot().text
    same = pm.as_ad(o=2)  # the short-run model follows the same rule
    year = same.simulate(years=1).data
    assert year["i"].loc[1] == pytest.approx(pm.taylor_rule(pi=float(year["π"].loc[1]), x=0)["i"])


def test_the_rule_with_the_data_of_the_united_states():
    t = pm.data("countries")
    us = t[t.country == "United States"].set_index("year").loc[2022]
    m = pm.taylor_rule(country="United States", year=2022)
    assert m["i"] == pytest.approx(2 + us.core_inflation + 0.5 * (us.core_inflation - 2) + 0.5 * us.output_gap, abs=0.01)
    assert float(m.actual) == pytest.approx(us.policy_rate, abs=0.001)
    assert "core inflation" in repr(m.sources()).lower() and "official" in repr(m.sources())
    head = pm.taylor_rule(country="United States", year=2022, inflation="headline")
    assert head["π"] == pytest.approx(us.inflation, abs=0.001) and "Headline" in repr(head.sources())


def test_bolivia_has_an_interbank_rate_and_an_own_estimate(imf, penn, bank):
    """Short-run output of Bolivia, calculated again: growth rates, a level, and the trend of Hodrick and Prescott."""
    rates, year = {}, 1 + min(y for y, r in penn["Bolivia"].items() if "real_gdp" in r)
    while year <= 2025:
        if "growth" in imf["Bolivia"].get(year, {}):
            rates[year] = imf["Bolivia"][year]["growth"]
        else:
            rates[year] = 100 * (penn["Bolivia"][year]["real_gdp"] / penn["Bolivia"][year - 1]["real_gdp"] - 1)
        year += 1
    logs = np.concatenate([[0.0], np.cumsum(np.log1p(np.array(list(rates.values())) / 100))])
    n = len(logs)
    k = np.zeros((n - 2, n))
    for i in range(n - 2):
        k[i, i : i + 3] = 1, -2, 1
    smooth = np.linalg.inv(np.eye(n) + 100 * k.T @ k) @ logs
    gap = 100 * (math.exp(logs[list(rates).index(2023) + 1] - smooth[list(rates).index(2023) + 1]) - 1)
    m = pm.taylor_rule(country="Bolivia", year=2023)
    assert m["Y_tilde"] == pytest.approx(gap, abs=0.005)
    assert m["π"] == pytest.approx(bank["Bolivia"][2023]["inflation"], abs=0.001)
    told = repr(m.sources())
    assert "an estimate of this library" in told and "between banks" in told and "interbank rate" in m.plot().text


def test_the_graph_of_the_rule_measures_the_distance():
    """The text says how far the central bank was from the rule, and only the years with a rate count."""
    t = pm.data("countries")
    for country, price in (("United States", "core_inflation"), ("Japan", "inflation")):
        one = t[(t.country == country)].set_index("year")[[price, "output_gap", "policy_rate"]]
        one = one.loc[one.policy_rate.first_valid_index() :].dropna(subset=[price, "output_gap"])
        rule = 2 + one[price] + 0.5 * (one[price] - 2) + 0.5 * one.output_gap
        off = (one.policy_rate - rule).dropna()
        text = pm.taylor_rule(country=country).plot("data").text
        assert f"{abs(off.mean()):.1f} points below" in text and f"is {off.abs().mean():.1f} points" in text, text
    assert "has a gap in the years without a policy rate" in text  # Japan, 1999 to 2006 and 2013 to 2016


def test_who_stands_in_the_graph_of_the_rule():
    banks = _banks(None)
    assert set(COUNTRIES) <= banks.keys() and "Germany" not in banks and "Euro area" not in banks
    assert banks["France"].table.index[-1] == 1998  # after that, the euro
    for name, b in banks.items():
        years = list(b.table.index)
        assert years == list(range(years[0], years[-1] + 1)) and len(years) >= 10, name
        assert not b.table[["pi", "gap"]].isna().any().any(), name
    assert banks["Brazil"].table.pi.max() < 50 and banks["Brazil"].table.index[0] == 1996
    with pytest.raises(ValueError, match="euro"):
        pm.taylor_rule(country="Greece").plot("data")


def test_an_own_table_stands_in_the_graph_of_the_rule():
    mine = {"year": [2021, 2022, 2023], "inflation": [2.0, 8.0, 4.0], "output_gap": [0.0, 2.0, 0.0], "policy_rate": [1.0, 3.0, 5.0]}
    m = pm.taylor_rule(country="My land", data=mine)
    assert m["i"] == 7 and float(m.actual) == 5
    text = m.plot("data").text  # the rule: 4, 14, and 7
    assert "6 points in" not in text and f"{(3 + 11 + 2) / 3:.1f} points below" in text and "from your table" in text
    with pytest.raises(ValueError, match='"core" or "headline"'):
        pm.taylor_rule(inflation="4")


# Purchasing power --------------------------------------------------------------------------------------------


def test_purchasing_power_of_the_book():
    assert pm.purchasing_power()["E_bar"] == pm.exchange_rate()["E_bar"] == 0.92
    assert pm.purchasing_power(E=0.92)["RER"] == 1 and pm.purchasing_power(E=0.92)["gap"] == pytest.approx(0)
    assert pm.purchasing_power(a=2)["RER_bar"] == pytest.approx(1.41, abs=0.005)  # equation (6) with one half
    assert pm.purchasing_power(a=2, theta=1)["E_bar"] == pytest.approx(0.92)
    assert pm.purchasing_power().change(a=4)["RER_bar"] == 2
    with pytest.raises(ValueError, match="Give a too"):
        pm.purchasing_power(theta=0.5)


@pytest.mark.parametrize("country", COUNTRIES)
def test_the_basket_in_a_real_country(country, penn):
    r, m = penn[country][2023], pm.purchasing_power(country=country)
    assert m["RER"] == pytest.approx(r["price_level"], rel=2e-3)
    assert m["P"] == pytest.approx(100 * r["price_level"] * r["exchange_rate"], rel=1e-3)
    assert 1 / m["E"] == pytest.approx(r["exchange_rate"], rel=1e-3)  # national currency for one dollar in the data
    assert 1 / m["E_bar"] == pytest.approx(r["price_level"] * r["exchange_rate"], rel=1e-3)  # the PPP of the source


def test_the_line_of_prices_and_income(penn):
    points = [(math.log(r[2023]["gdp_per_person"]), math.log(r[2023]["price_level"])) for c, r in penn.items() if c != "Venezuela" and {"gdp_per_person", "price_level"} <= r.get(2023, {}).keys() and r[2023]["population"] >= 1]
    n, mx, my = len(points), *(sum(v) / len(points) for v in zip(*points, strict=True))
    slope = sum((x - mx) * (y - my) for x, y in points) / sum((x - mx) ** 2 for x, _ in points)
    graph = pm.purchasing_power(country="Bolivia").plot("data")
    assert f"{n} countries" in graph.title and f"slope {slope:.2f}" in graph.text
    assert f"about {100 * (2**slope - 1):.0f} percent higher" in graph.text
    here = penn["Bolivia"][2023]
    off = 100 * (here["price_level"] / math.exp(my + slope * (math.log(here["gdp_per_person"]) - mx)) - 1)
    assert f"{abs(off):.1f}".removesuffix(".0") + " percent below the line" in graph.text
    assert "does not show what causes it" in graph._picture.source


def test_the_words_claim_no_cause():
    for m in (pm.purchasing_power(country="Bolivia"), pm.saving_and_investment(country="Japan"), pm.taylor_rule(country="Japan"), pm.gdp_expenditure(country="Japan")):
        text = m.plot("data").text
        assert not any(w in text for w in ("because of", "leads to", "caused", "the effect")), text


def test_a_newer_table_and_another_country_work():
    table = pm.data("countries")
    assert isinstance(table, pd.DataFrame)
    assert pm.gdp_expenditure(country="Chile", data=table)["C"] == pm.gdp_expenditure(country="Chile")["C"]
    for m in (pm.gdp_expenditure(), pm.saving_and_investment(), pm.taylor_rule(), pm.purchasing_power()):
        assert "Chile" in m.plot("data", country="Chile").title or "Chile" in m.plot("data", country="Chile").text
