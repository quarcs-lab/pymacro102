"""The government and the world economy in pm.facts: numbers calculated here again from the files of the book."""

import pandas as pd
import pytest
from test_facts import BOOK, call

from pymacro102.facts import _files

pytestmark = pytest.mark.skipif(not BOOK.exists(), reason="the data folder of the book is not on this computer")


def book(path: str) -> pd.DataFrame:
    return _files.raw(path, kept=False)


def test_the_trade_balance_at_international_prices_is_what_is_left_of_gdp():
    t = book("ch19/pwt_trade_world.csv").set_index(["country", "year"])
    f = call("trade_balance", countries=["Bolivia", "China"], year=2019, measure=["international prices", "GDP of the United States"]).data
    for i in ("Bolivia", "China"):
        r = t.loc[(i, 2019)]
        own = 100 * (1 - r.csh_c - r.csh_i - r.csh_g)
        assert f.loc[i, "Share of its own GDP"] == pytest.approx(own)
        us = t.loc[("U.S." if ("U.S.", 2019) in t.index else "United States", 2019)].cgdpo
        assert f.loc[i, "Share of the GDP of the United States"] == pytest.approx(own * r.cgdpo / us)


def test_a_period_is_the_average_of_its_years():
    t = book("ch20/current_account_imf.csv")
    mine = t[(t.country == "Bolivia") & t.year.between(2003, 2007)].ca_gdp.mean()
    assert call("current_account", countries="Bolivia", year=(2003, 2007)).data.iloc[0, 0] == pytest.approx(mine)


def test_a_deficit_has_the_other_sign_of_a_balance():
    deficit = call("budget_and_trade_deficits", measure="budget deficit").data["United States"]
    balance = call("investment_and_budget_balance", measure="balance").data["United States"]
    assert (deficit + balance).abs().max() < 0.001
    trade = call("trade_balance").data["United States"]
    assert (call("budget_and_trade_deficits", measure="trade deficit").data["United States"] + trade).dropna().abs().max() < 0.001


def test_the_deficit_is_revenue_minus_spending():
    f = call("government_revenue_and_spending").data
    b = call("debt_and_budget_balance").data["Budget balance"]
    assert (f.Revenue - f.Spending - b).abs().max() <= 0.11  # the file has one decimal


def test_japan_is_one_line_of_net_debt():
    t = book("ch18/fig18-4.csv").set_index("year")
    f = call("government_debt_ratio").data["Japan"]
    assert f[2000] == t.japan_eo[2000] and f[2010] == t.japan[2010] and f.loc[1995:2024].notna().all()


def test_projections_are_dashed_and_have_a_sentence():
    for more in ({}, {"start": 2000}):
        f = call("government_spending_by_type", **more)
        assert "From 2026 on" in f.text
        dashed = [t for t in f.plot().figure.data if t.line.dash == "dash"]
        assert len(dashed) == 3
        assert all(min(x for x, y in zip(t.x, t.y, strict=True) if y is not None) == 2025 for t in dashed)
    assert "rojection" not in call("government_spending_by_type", end=2025).text
    assert "projections" in call("government_spending_by_type", year=2050).text
    assert "rojection" not in call("government_revenue_and_spending").text


def test_a_currency_against_another_one_goes_through_the_dollar():
    t = book("ch20/fx_monthly.csv").pivot(index="date", columns="country", values="per_usd")
    f = call("currency_value", countries="Japan", against="euro").data["Japan"]
    assert f[pd.Timestamp("2010-06-01")] == pytest.approx(t.Japan["2010-06"] / t["Euro area"]["2010-06"])
    dollar = call("currency_value", countries="United States", against="euro").data["United States"]
    assert dollar[pd.Timestamp("2010-06-01")] == pytest.approx(1 / t["Euro area"]["2010-06"])


def test_price_and_value_of_a_currency_are_two_sides():
    t = book("ch20/fx_crises.csv")
    end = t[(t.country == "Mexico") & (t.year == 1995)].per_usd_eop.iloc[0]
    assert call("currency_value", countries="Mexico", measure="value").data.loc[1995, "Mexico"] == pytest.approx(1 / end)
    assert "weaker" in call("currency_value").text


def test_currencies_of_a_group_have_no_common_level():
    with pytest.raises(ValueError, match="index"):
        call("currency_value", countries="OECD")
    with pytest.raises(ValueError, match="One US dollar"):
        call("currency_value", countries="United States")
    with pytest.raises(ValueError, match="index"):
        call("currency_value", form="relative")
    assert call("currency_value", countries="OECD", form="index", start=2000, country="Japan").plot().page()


def test_two_currencies_of_different_size_get_two_axes():
    assert call("currency_value").plot().figure.layout.yaxis2.side == "right"
    assert "yaxis2" not in call("currency_value", form="index").plot().figure.layout


def test_an_early_start_finds_the_file_with_early_years():
    assert call("government_spending", measure="federal").data.index[0] == 2007
    assert call("government_spending", measure="federal", start=1950).data.index[0] == 1950
    assert call("currency_value", countries="United Kingdom", start=1791).data.index[0] == 1791


def test_the_euro_area_is_a_group_or_one_economy():
    assert len(call("current_account", countries="euro area", year=2019).data) > 15
    assert list(call("current_account", countries=["Euro area", "Japan"], year=2019).data.index).count("Euro area") == 1


def test_bolivia_stands_beside_the_members_of_the_oecd():
    f = call("health_spending", countries="OECD", country="Bolivia", start=2005)
    t = book("ch18/bolivia.csv")
    assert f.data.loc[2019, "Bolivia"] == pytest.approx(float(t[(t.series == "health") & (t.date.astype(str) == "2019")].value.iloc[0]))
    assert "OECD" in f.source and "World Health Organization" in f.source


def test_federal_numbers_are_about_the_united_states_alone():
    for name, more in (("government_spending_by_type", {}), ("government_revenue_and_spending", {"projections": True}), ("government_spending", {"measure": "federal"})):
        with pytest.raises(ValueError, match="United States alone|no federal"):
            call(name, countries="Bolivia", **more)
