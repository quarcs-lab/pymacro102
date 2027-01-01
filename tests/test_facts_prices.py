"""Prices, money, interest rates, and assets in pm.facts: numbers calculated a second time from the files of the book."""

import numpy as np
import pandas as pd
import pytest
from test_facts import BOOK

import pymacro102 as pm
from pymacro102.facts import _files

facts = pm.facts
pytestmark = pytest.mark.skipif(not BOOK.exists(), reason="the data folder of the book is not on this computer")


def book(path: str) -> pd.DataFrame:
    return pd.read_csv(BOOK / path)


def test_monthly_inflation_is_in_percent_and_not_in_logarithms():
    t = book("ch10/fig10-10.csv")
    f = facts.inflation(["United States", "United Kingdom", "Euro area"], start="2015-01")
    for theirs, mine in (("inflation_us", "United States"), ("inflation_uk", "United Kingdom"), ("inflation_euro_area", "Euro area")):
        a, b = t.set_index(pd.to_datetime(t.date))[theirs].dropna(), f.data[mine].dropna()
        assert np.allclose(100 * np.log(1 + b / 100), a[b.index], atol=0.002) and len(a) == len(b)
    c = book("ch10/fig10-11.csv")
    core = facts.inflation("United Kingdom", start="2015-01", measure="core").data["United Kingdom"].dropna()
    assert np.allclose(100 * np.log(1 + core / 100), c.set_index(pd.to_datetime(c.date)).core_inflation_uk.dropna(), atol=0.002)
    assert facts.inflation("United States", start="2022-01", end="2022-12").data["United States"].max() == pytest.approx(9.06, abs=0.01)  # the peak that everybody knows


def test_a_month_gives_months_and_a_year_gives_years():
    assert facts.inflation(start=2020).data.index.name == "year"
    assert facts.inflation(start="2020-01").data.index.name == "month"
    assert facts.inflation(start="2020").data.index.name == "year"
    assert facts.inflation("OECD", measure="core").data.index.name == "year"  # a group has the averages of the years


def test_the_euro_area_is_a_group_alone_and_an_average_in_a_list():
    assert facts.inflation("euro area", start=2000).data.shape[1] > 15
    assert list(facts.inflation(["Euro area"], start=2000).data) == ["Euro area"]


def test_countries_with_many_missing_years_come_from_the_longer_file():
    assert facts.inflation("Argentina").data["Argentina"][1989] == pytest.approx(3079.81, abs=0.01)
    assert facts.inflation(["Bolivia", "Peru"]).file.kept  # no internet needed
    assert facts.inflation("Latin America and Caribbean").file.kept
    assert 2007 not in facts.inflation(["Zimbabwe"]).data["Zimbabwe"].dropna().index


def test_periods_of_twenty_years():
    t = book("ch13/inflation_long_annual.csv")
    uk = t[t.country == "United Kingdom"].set_index("year").inflation
    f = facts.inflation_over_centuries()
    assert f.data["United Kingdom"][1957] == pytest.approx(uk.loc[1957:1976].mean())
    assert f.data["United Kingdom"][2017] == pytest.approx(uk.loc[2017:2025].mean())
    ten = facts.inflation_over_centuries("Japan", start=1950, average=10)
    japan = t[t.country == "Japan"].set_index("year").inflation
    assert ten.data["Japan"][1970] == pytest.approx(japan.loc[1970:1979].mean())
    assert ten.table().data.index[0] == "1950 to 1959"
    with pytest.raises(ValueError, match="number of years"):
        facts.inflation_over_centuries(average=1)


def test_the_share_of_countries_with_high_inflation():
    t = book("ch12/inflation_annual.csv")
    t = t[t.country != "Euro area"]
    w = t[t.year == 1994].inflation
    f = facts.countries_with_high_inflation(above=10)
    assert f.data["share of countries"][1994] == pytest.approx(100 * (w > 10).sum() / w.notna().sum())
    assert f.data["share of countries, number of countries"][1994] == w.notna().sum()
    by = facts.countries_with_high_inflation(by="income")
    numbers = [i for i in by.data if i.endswith("number of countries")]
    assert (by.data[numbers].sum(axis=1) <= facts.countries_with_high_inflation().data.iloc[:, 1]).all()
    with pytest.raises(ValueError, match="decade"):
        facts.countries_with_high_inflation(by="decade")
    with pytest.raises(ValueError, match="percent"):
        facts.countries_with_high_inflation(above="much")


def test_inflation_of_the_deflator_is_the_growth_of_the_price_level():
    level, growth = facts.price_level(form="growth").data["United States"].dropna(), facts.inflation(measure="GDP deflator").data["United States"].dropna()
    assert np.allclose(level[growth.index], growth, atol=0.003)


def test_money_growth_and_inflation_of_the_countries():
    m, p = book("ch14/money_world.csv"), book("ch08/inflation_panel.csv")
    f = facts.money_growth_and_inflation("Latin America and Caribbean", country="Bolivia", start=2000)
    mine = m[(m.iso3 == "BOL") & m.year.between(2000, 2025) & (m.year != 2020)].broad_money_growth.mean()
    assert f.data.loc["Bolivia", "money_growth"] == pytest.approx(mine)
    assert f.data.loc["Bolivia", "inflation"] == pytest.approx(p[(p.iso3 == "BOL") & (p.year >= 2000)].inflation.mean())
    whole = facts.money_growth_and_inflation()
    x, y = np.log(whole.data.money_growth), np.log(whole.data.inflation)
    assert whole.fit.slope == pytest.approx(np.polyfit(x, y, 1)[0])
    assert len(whole.data) == 165
    assert facts.money_growth_and_inflation(country="Bolivia").data.shape[0] == 35  # 1990 to 2025 without 2020


def test_money_growth_and_inflation_of_the_decades():
    t = book("ch08/money_prices_panel.csv")
    j = t[t.country == "Japan"].set_index("year")
    f = facts.money_growth_and_inflation(country="Japan", by="decade")
    assert f.data.loc[1970, "money_growth"] == pytest.approx(100 * ((j.money[1980] / j.money[1970]) ** 0.1 - 1))
    assert f.data.loc[1970, "inflation"] == pytest.approx(100 * ((j.cpi[1980] / j.cpi[1970]) ** 0.1 - 1))
    assert "decades" in f.text and "In years" not in f.text
    with pytest.raises(ValueError, match="They have Australia"):
        facts.money_growth_and_inflation(country="Bolivia", by="decade")


def test_other_countries_have_broad_money():
    f = facts.money_growth(["Bolivia", "Japan"])
    m = book("ch14/money_world.csv")
    assert f.data["Japan"][2020] == m[(m.iso3 == "JPN") & (m.year == 2020)].broad_money_growth.iloc[0]
    assert pd.isna(f.data["Bolivia"][2020])
    assert facts.money_growth(measure="M1").data["United States"]["2020-05-01":"2021-04-01"].dropna().empty


def test_the_real_rate_is_the_nominal_one_minus_inflation():
    for country in ("United States", "Japan", "Bolivia"):
        f = facts.nominal_and_real_interest_rates(country, measure=["nominal", "real", "inflation"]).data.dropna()
        assert np.allclose(f["Nominal interest rate"] - f["Inflation"], f["Real interest rate"], atol=0.02), country


def test_interest_rates_on_one_day():
    f = facts.interest_rates_by_maturity(dates=["2022-01", "2023-04"])
    t = book("ch12/fig12-6.csv").set_index("date")
    assert f.data.loc[120, "2022-01-03"] == t.loc["2022-01-03", "yield_120m"]
    assert f.data.loc[3, "2023-04-03"] == t.loc["2023-04-03", "yield_3m"]
    assert "short loans have the higher rate" in f.text
    assert list(facts.interest_rates_by_maturity().data) == list(t.index)
    with pytest.raises(ValueError, match="2022, 2023, and 2026"):
        facts.interest_rates_by_maturity(dates="2024-05")
    with pytest.raises(ValueError, match="government_bond_rates"):
        facts.interest_rates_by_maturity("Japan")
    with pytest.raises(ValueError, match="months"):
        facts.interest_rates_by_maturity(data={"year": [1], "rate": [2]})


def test_forecasts_and_what_happened():
    f = facts.policy_interest_rate_forecasts(dates=[2021])
    t = book("ch14/fig14-10.csv").set_index("date")
    last = t.expected_2021_06.dropna()
    row = f.table("forecasts").data.iloc[0]
    assert row["for"] == last.index[-1][:7] and row["expected"] == pytest.approx(last.iloc[-1])
    assert row["what happened"] == t.fed_funds[last.index[-1][:7] + "-01"]
    with pytest.raises(ValueError, match="2008 to 2026"):
        facts.policy_interest_rate_forecasts(dates=[1999])


def test_the_parts_of_the_central_bank_add_up():
    f = facts.central_bank_assets()
    total = facts.central_bank_assets(measure="total").data["United States"]
    assert np.allclose(f.data.sum(axis=1), total, atol=0.02)
    assert facts.central_bank_assets("Bolivia").what.unit == "percent of GDP"
    assert "billion" in f.text


def test_the_index_of_a_country_depends_on_the_measure():
    assert facts.share_prices().what.unit.startswith("index, in prices of September 2026")
    assert facts.share_prices(["United States", "Japan"]).what.unit == "index, average of 2015 = 100"
    assert facts.house_prices().data.index.name == "month" and facts.house_prices("Japan").data.index.name == "quarter"
    f = facts.share_prices(["United States", "Japan"], start=1985, form="index")
    assert np.allclose(f.data.iloc[0], 100)


def test_bank_lending_of_chosen_years():
    t = book("ch20/credit_wdi.csv")
    f = facts.bank_lending(["Bolivia", "Chile"], year=[2007, (2010, 2019)])
    b = t[t.iso3 == "BOL"].set_index("year").bank_credit
    assert f.data.loc["Bolivia", "2007"] == b[2007] and f.data.loc["Bolivia", "2010 to 2019"] == pytest.approx(b.loc[2010:2019].mean())


def test_without_internet_the_copies_work_and_the_rest_explains_itself(monkeypatch):
    monkeypatch.setattr(_files, "FOLDER", "file:///no/such/folder/")
    _files._read.cache_clear()
    _files._shaped.cache_clear()
    for name in ("inflation", "countries_with_high_inflation", "price_level", "money_growth", "policy_interest_rate", "policy_interest_rate_forecasts", "nominal_and_real_interest_rates", "interest_rates_by_maturity", "interest_rate_spreads", "government_bond_rates", "central_bank_assets", "bank_lending"):
        assert getattr(facts, name)().text
    assert facts.inflation("all").text and facts.share_prices(["Japan", "Germany"]).text and facts.house_prices("OECD").text
    for name in ("share_prices", "house_prices", "share_prices_and_earnings", "money_growth_and_inflation", "inflation_over_centuries"):
        with pytest.raises(ConnectionError, match="internet"):
            getattr(facts, name)()
    with pytest.raises(ConnectionError, match="internet"):  # the numbers for banks have no copy
        facts.interest_rate_spreads(measure="banks")
    _files._read.cache_clear()
    _files._shaped.cache_clear()
