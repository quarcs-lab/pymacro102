"""Appendices J and K: the models give the numbers of the book, and the data functions have its data."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
import pytest
from test_facts import BOOK

import pymacro102 as pm
from pymacro102.models.externaldata import accounts

MF = pm.mundell_fleming
FEAR = pm.debt_in_foreign_money


@pytest.mark.parametrize("words, found, right", [
    ("Appendix J: a budget deficit of 3 percent of GDP", lambda: pm.current_account(deficit=3)["CA"], -4),
    ("the real exchange rate after it", lambda: pm.current_account(deficit=3)["RER"], 112),
    ("a risk premium of 2 points", lambda: pm.current_account(f=2)["CA"], 4),
    ("a debt of 40 percent, 7 percent of interest, 2 percent of growth", lambda: 100 * 0.05 / 1.02 * 0.4, 1.96),
    ("reserves of 15 and debts of 30", lambda: pm.debt_run()["x_min"], 0.5),
    ("demand for dollars falls by 20 million a day", lambda: pm.currency_market()["E_float"], 0.82),
    ("the euros that the central bank pays each day", lambda: pm.currency_market()["lost"], 18.4),
    ("reserves end with credit that grows by 15 percent", lambda: pm.reserves_and_credit()["years_left"], math.log(100 / 40) / 0.15),
    ("the size of shocks at which both regimes are equal", lambda: pm.exchange_rate_regime()["equal"], 4),
    ("Appendix K: demand of 4 percent with a given interest rate", lambda: pm.is_lm(a=4, bank="fixed rate")["Y_tilde"], 3.2),
    ("a tax cut with a fixed rate", lambda: MF("fixed", a=4)["Y_tilde"], 3.2),
    ("a devaluation of 10 percent", lambda: MF("fixed", e=-10)["Y_tilde"], 10 / 3 / 1.25),
    ("a tax cut with a flexible rate", lambda: MF("flexible", a=4)["Y_tilde"], 0),
    ("the exchange rate after it", lambda: MF("flexible", a=4)["e"], 12),
    ("money with a flexible rate", lambda: MF("flexible", m=4)["Y_tilde"], 4),
    ("the exchange rate after it", lambda: MF("flexible", m=4)["e"], -15),
    ("a higher interest rate abroad with a flexible rate", lambda: MF("flexible", i_w=2)["Y_tilde"], 4),
    ("the first day of overshooting", lambda: pm.overshooting()["e_today"], -10),
    ("the day of the attack", lambda: pm.speculative_attack()["T"], math.log(100 / 40) / 0.15 - 2),
    ("reserves on this day", lambda: pm.speculative_attack()["lost"], 100 * (1 - math.exp(-0.3))),
    ("output with fear", lambda: pm.defend_or_quit()["Y_fear"], -6.4),
    ("the border of the safe zone", lambda: pm.defend_or_quit()["safe"], -1.25),
    ("the border of the doomed zone", lambda: pm.defend_or_quit()["doomed"], -6.25),
    ("a stop of 3 percent with a fixed rate", lambda: pm.sudden_stop()["Y_fixed"], -12),
    ("a stop of 3 percent with a flexible rate", lambda: pm.sudden_stop()["Y_money"], 2),
    ("the debt above which a small fall hurts", lambda: FEAR()["critical"], 4 / 9),
])
def test_the_numbers_of_the_book(words, found, right):
    assert found() == pytest.approx(right, abs=0.006), words


@pytest.mark.parametrize("country, omega, published", [("Argentina", 0.66, 46.2), ("Brazil", 0.56, 52.5), ("Chile", 0.81, 32.4), ("Colombia", 0.70, 43.0), ("Ecuador", 0.66, 46.1)])
def test_the_required_depreciation_is_close_to_the_published_one(country, omega, published):
    one = pm.required_depreciation(country=country)
    assert one["ω"] == pytest.approx(omega, abs=0.006) and one["fall"] == pytest.approx(published, abs=0.6)


@pytest.mark.parametrize("mobility", [0.2, 1, 5, 50])
@pytest.mark.parametrize("shock", [{"a": 4}, {"u": 4}, {"i_w": 2}, {"f": 2}])
def test_the_three_markets_are_in_balance(mobility, shock):
    """With any mobility of capital, the solution of each regime satisfies IS, LM, and BP."""
    b_i, b_e, b_y, psi = 1, 1 / 3, 0.25, 2
    for regime, given in (("fixed", {"e": 0}), ("flexible", {"m": 0})):
        x = MF(regime, b_k=mobility, **shock, **given)
        z = {i: shock.get(i, 0) for i in ("a", "u", "i_w", "f")}
        assert x["Y_tilde"] == pytest.approx((z["a"] - b_i * x["i"] - b_e * x["e"]) / (1 + b_y), abs=1e-9)
        assert x["i"] == pytest.approx((x["Y_tilde"] - x["m"] + z["u"]) / psi, abs=1e-9)
        assert -b_e * x["e"] - b_y * x["Y_tilde"] + mobility * (x["i"] - z["i_w"] - z["f"]) == pytest.approx(0, abs=1e-9)


@pytest.mark.parametrize("d", [0, 0.1, 0.2, 0.4, 0.6, 0.9])
@pytest.mark.parametrize("z", [2, 4.5, 10])
def test_the_outcomes_are_the_ends_of_the_circle_of_fear(d, z):
    """A loop finds the same outcomes: it starts once with no fall, and once with a very large one."""
    one = FEAR(d=d, z=z)

    def end(e: float) -> float:
        for _ in range(4000):
            e = 3 * (0 - min(8, max(0, 0.75 * (-d * e - 3)))) - z
        return e

    calm, crisis = end(0), end(-100)
    if abs(calm - crisis) > 1e-6:
        assert one["e_calm"] == pytest.approx(calm, abs=1e-5) and one["e_crisis"] == pytest.approx(crisis, abs=1e-5)
        assert one["e_crisis"] < one["e_middle"] < one["e_calm"]
    else:
        there = [one[i] for i in ("e_calm", "e_middle", "e_crisis") if not math.isnan(one[i])]
        assert there and all(i == pytest.approx(calm, abs=1e-5) for i in there)


def test_a_random_economy_agrees_with_the_loss_of_each_regime():
    """The loss with a flexible rate is an average over many shocks."""
    k, w, nu, s = 4, 0.25, 0.5, 3
    shocks = np.random.default_rng(0).normal(0, s, 200_000)
    bias = w * k / nu
    y = shocks * nu**2 / (nu**2 + w)  # what is left of a shock when the central bank answers it
    pi = bias - shocks * w * nu / (nu**2 + w)
    loss = np.mean(pi**2 + w * (y - k) ** 2)
    assert pm.exchange_rate_regime(shock=s, k=k, w=w, nu=nu)["loss_flexible"] == pytest.approx(loss, rel=0.02)


# The data --------------------------------------------------------------------------------------------


def test_the_accounts_of_the_countries_add_up():
    t = accounts()
    gap = (t.current_account + t.capital_account.fillna(0) + t.errors - t.financial_account).abs() / t.gdp
    assert gap.notna().sum() > 6000 and (gap.dropna() < 0.01).mean() > 0.97
    parts = (t.goods + t.services + t.primary_income + t.secondary_income - t.current_account).abs() / t.gdp
    assert (parts.dropna() < 0.01).mean() > 0.97
    assert not (t.reserves_with_gold < t.reserves - 1e-6).any()
    assert not t.duplicated(["code", "year"]).any()


@pytest.mark.skipif(not BOOK.exists(), reason="the data folder of the book is not here")
def test_the_data_functions_have_the_numbers_of_the_book():
    mine = pm.facts.balance_of_payments().data.iloc[:, 0]
    book = pd.read_csv(BOOK / "appJ" / "mexico_1982.csv").set_index("item").value_bn
    book.index = [{"Primary (earned) income": "Income", "Secondary (transfer) income": "Transfers", "Other lending and borrowing": "Other lending", "Reserves and related items": "Reserves"}.get(i, i) for i in book.index]
    both = mine.index.intersection(book.index)
    assert len(both) == len(book) == 8 and np.allclose(mine[both], book[both], atol=0.002)

    book = pd.read_csv(BOOK / "appJ" / "reserves.csv")
    for country in ("Mexico", "Thailand", "Argentina", "Bolivia"):
        there = book[book.country == country].set_index("year")
        here = pm.facts.international_reserves(country, start=int(there.index.min())).data
        for a, b in (("reserves_bn", "Without gold"), ("with_gold_bn", "With gold")):
            both = here[b].dropna().index.intersection(there[a].dropna().index)
            assert len(both) > 20 and np.allclose(here[b][both], there[a][both], atol=0.002), (country, b)

    book = pd.read_csv(BOOK / "appJ" / "short_term_debt.csv")
    here = pm.facts.short_term_debt_and_reserves().data
    assert len(here) == len(book) == 9
    for t in book.itertuples():
        row = here.loc[f"{t.country} {t.year}"]
        assert row["without gold"] == pytest.approx(t.debt_to_reserves) and row["with gold"] == pytest.approx(t.debt_to_with_gold)

    book = pd.read_csv(BOOK / "appJ" / "regimes_fx.csv").pivot(index="year", columns="country", values="E")
    here = pm.facts.currency_value(["Japan", "Hong Kong", "Bolivia", "Ecuador"], measure="value", form="index", start=1990, scale="ratio").data
    assert np.allclose(here[book.columns], 100 * book / book.loc[1990], rtol=1e-4)

    table = pm.facts.currency_crises().table().data
    assert len(table) == 10 and table.loc["Chile 1982", "worst growth"] == pytest.approx(-11.5, abs=0.06)
    assert table.loc["Argentina 2001", "fall of the currency"] == pytest.approx(69.6, abs=0.06)


def test_the_forecast_of_bolivia():
    text = pm.facts.international_reserves("Bolivia", start=2011, trend=(2014, 2019)).text
    assert "late 2022" in text and "early 2024" in text


def test_ecuador_keeps_its_old_currency_after_the_dollar():
    f = pm.facts.currency_value("Ecuador", measure="value", form="index", start=1990)
    s = f.data.iloc[:, 0]
    assert s.loc[2001:].nunique() == 1 and s.loc[2001] < 5


def test_a_wrong_crisis_gets_a_sentence():
    with pytest.raises(ValueError, match="year"):
        pm.facts.currency_crises("Japan")
    with pytest.raises(ValueError, match="one crisis"):
        pm.facts.currency_crises(["Mexico", "Chile"])
    with pytest.raises(ValueError, match="five|Argentina"):
        pm.required_depreciation(country="Japan")
