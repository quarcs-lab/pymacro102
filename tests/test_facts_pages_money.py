"""Corrections after a second reading of the pages on prices, money, assets, and the short run."""

import pandas as pd
import pytest
from test_facts import BOOK

import pymacro102 as pm

facts = pm.facts


def test_the_table_of_countries_names_the_countries_with_high_inflation():
    f = facts.countries_with_high_inflation(start=2010)
    t = f.table("countries").data
    w = pd.read_csv(BOOK / "ch12/inflation_annual.csv").query("2010 <= year <= 2025 and inflation > 25")
    years = w[~w.country.str.contains("Euro area|Zimbabwe")].groupby("country").year
    assert t["years with high inflation"].is_monotonic_decreasing and t.index[0] == "Iran"
    assert t.loc["Argentina", "years with high inflation"] == years.count()["Argentina"] and t.loc["Argentina", "first"] == str(years.min()["Argentina"])
    assert t.loc["Venezuela", ["last", "in"]].tolist() == ["2016", "2016"] and t.loc["Venezuela", "highest inflation"] == pytest.approx(254.9, abs=0.1)
    assert "of 192 countries" in repr(f.table("countries")) and f.table("years").data.shape[0] == 16
    own = facts.countries_with_high_inflation(data={"country": ["A", "B", "C"] * 2, "year": [2000] * 3 + [2001] * 3, "inflation": [30, 1, 2, 40, 26, 3]})
    assert own.table("countries").data["years with high inflation"].to_dict() == {"A": 2, "B": 1} and "Venezuela" not in own.text
    with pytest.raises(ValueError, match="nothing to list"):
        facts.countries_with_high_inflation("G7", start=2000).table("countries")


def test_a_group_says_that_venezuela_is_missing():
    words = "Venezuela has no numbers after 2016"
    assert words in facts.inflation("Latin America and Caribbean", year=2022).text
    assert words in facts.countries_with_high_inflation().text
    for f in (facts.inflation("OECD", year=2022), facts.inflation("Latin America and Caribbean", year=2010), facts.inflation("all", by="income", start=1990), facts.inflation(["Bolivia", "Peru"])):
        assert words not in f.text


def test_years_with_a_new_definition_of_money_are_left_out():
    f = facts.money_growth(["Japan", "Canada", "Bolivia"])
    assert f.data["Japan"].min() > -1 and f.data["Canada"].dropna().max() < 20 and 2007 not in f.data["Canada"].dropna().index
    assert f.data["Bolivia"][2016] == pytest.approx(0, abs=0.01)  # the central bank reports the same number
    line = facts.money_growth("Bolivia", start=2015).plot().figure.data[0]
    assert not line.connectgaps and line.y[list(line.x).index(2020)] is None
    assert facts.money_growth_and_inflation().data.loc["Canada", "money_growth"] == pytest.approx(5.78, abs=0.01)  # 10.4 with the two breaks


def test_a_part_that_begins_and_ends_at_zero_has_its_largest_number_in_the_text():
    text = facts.central_bank_assets(measure=["short-term bonds", "credit programs"], start=2007, end=2010).text
    assert "Credit programs in a crisis: almost nothing at the start and at the end, and at most $349.9 billion on January 21, 2009." in text
    assert "from $0 billion to $0 billion" not in facts.central_bank_assets().text


def test_the_end_of_the_output_of_bolivia_belongs_to_the_newer_date():
    assert "2024 Q4" not in facts.pandemic_deaths_and_lost_output(country="Bolivia").text
    assert "The output of Bolivia ends in 2024 Q4." in facts.pandemic_deaths_and_lost_output(country="Bolivia", year=2026).text
    assert "Bolivia" not in facts.pandemic_deaths_and_lost_output("OECD", year=2026).text
