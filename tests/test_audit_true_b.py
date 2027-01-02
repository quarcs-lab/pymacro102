"""Corrections of the audit of the models with true data: the short run, the open economy, consumption, and the accounts.

Each test has the exact call in which the audit found the mistake. The numbers of the data come from pm.data and not from the model.
"""

import json
import re
import subprocess

import pytest
from helpers import HERE, moved, page_of, positions_of, same

import pymacro102 as pm

NUMBER = r"−?[\d,]+(?:\.\d+)?"


def number(text: str) -> float:
    return float(text.replace("−", "-").replace(",", ""))


def source(graph) -> str:
    return graph._picture.source


def value(country: str, column: str, year: int) -> float:
    t = pm.data("countries")
    return float(t[(t.country == country) & (t.year == year)][column].iloc[0])


# 1. A fixed exchange rate that nobody had ------------------------------------------------------------------------


@pytest.mark.parametrize("country", ["Japan", "Switzerland", "Argentina", "Türkiye"])
def test_a_currency_that_moved_had_no_peg(country):
    graph = pm.currency_peg(country=country).plot()
    assert graph.text.startswith(f"The exchange rate of {country} was not fixed to the US dollar in ") and "If it were, " in graph.text
    assert "Investors trust the peg" not in graph.text and "that would fix the exchange rate" in graph.title
    for now in positions_of(graph, 4):
        assert "was not fixed" in moved(graph, now).text


def test_a_true_peg_and_an_invented_one_keep_their_sentences():
    assert pm.currency_peg(country="Bolivia", start=2012).plot().text.startswith("In the model, the central bank must pay 2.7 percentage points more")
    assert pm.currency_peg().plot().text.startswith("Investors trust the peg")
    assert "not fixed" not in pm.currency_peg(country="Bolivia", start=2012).change(fall=0).plot().text


# 2. Saving, investment, and a current account that does not fit ---------------------------------------------------


@pytest.mark.parametrize(("country", "year"), [("Japan", 1981), ("Bolivia", 1989), ("Bolivia", 2022)])
def test_the_text_goes_by_the_current_account(country, year):
    account = value(country, "current_account", year)
    rest = value(country, "national_saving", year) - value(country, "total_investment", year)
    assert abs(account - rest) > 2 and account * rest < 0
    graph = pm.saving_and_investment(country=country, year=year).plot()
    assert "abroad." not in graph.text and "The current account is the better measure" in graph.text
    assert f"{country} lent more to them than it borrowed from them" in graph.text
    assert f"the current account is {account:.1f} percent" in graph.text
    assert "In the model: " in moved(graph, {"I": 10.0}).text and "better measure" not in moved(graph, {"I": 10.0}).text


def test_two_numbers_that_agree_keep_the_simple_sentence():
    text = pm.saving_and_investment(country="Japan").plot().text
    assert "percent go abroad" in text and "the two agree" in text


# 3. Predictions far from the data --------------------------------------------------------------------------------


@pytest.mark.parametrize(("country", "far"), [("Argentina", True), ("Japan", False)])
def test_the_is_mp_diagram_says_what_the_data_say(country, far):
    m = pm.is_mp(country=country)
    text = m.plot().text
    assert f"In the model, output is {m.Y_tilde:.2f} percent above potential" in text
    assert re.search(rf"In the data, output of {country} was {NUMBER} percent below potential in {m.true.real.year}\.", text)
    assert ("are no forecast" in text) is far


def test_the_as_ad_model_after_a_hyperinflation():
    m = pm.as_ad(country="Bolivia", start=1986, end=1992)
    assert m.plot().text.startswith("Year 1 of the model: inflation is 5,876 percent, and output is 5,874 percent below potential.")
    assert m.plot("path").text.startswith("In year 1 of the model, ")
    prices = value("Bolivia", "inflation", 1986)
    for graph in (m.plot(), m.plot("path")):
        assert "are no forecast" in graph.text and f"Year 1 is 1986. In the data for this year, inflation of Bolivia was {prices:.1f} percent, and output was 7 percent below" in graph.text
    assert "no forecast" in m.plot("data").text
    assert "no forecast" not in pm.as_ad(country="United States", start=1979, end=1986).plot().text


def test_the_stuck_rate_of_japan_stands_beside_the_data():
    text = pm.deflationary_spiral(country="Japan", start=1998, end=2003).plot().text
    assert text.startswith("In year 1 of the model, ") and f"inflation of Japan was {value('Japan', 'inflation', 1998):.1f} percent, and output was" in text


def test_an_invented_economy_has_no_model_beside_data():
    for graph in (pm.is_mp().change(i=9).plot(), pm.as_ad().plot(), pm.deflationary_spiral().plot(), pm.exchange_rate().plot(), pm.exchange_rate().plot("path")):
        assert "In the model" not in graph.text and "of the model" not in graph.text and "In the data" not in graph.text


# 4. The exchange rate --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(("country", "warned"), [("Argentina", True), ("Türkiye", True), ("Japan", False)])
@pytest.mark.parametrize("name", ["interest rate", "path"])
def test_the_exchange_rate_of_the_model_and_of_the_data(country, warned, name):
    m = pm.exchange_rate(country=country)
    text = m.plot(name).text
    assert text.startswith("In the model, the currency ")
    said = re.search(rf"it was worth ({NUMBER}) US dollars in (\d+)", text)
    assert number(said[1]) == pytest.approx(1 / value(country, "exchange_rate", int(said[2])), rel=0.005)
    assert ("inflation that people expect" in text) is warned


# 5. The interest rate abroad and r_bar ----------------------------------------------------------------------------


def test_another_r_bar_needs_another_rate_abroad():
    m = pm.open_economy(country="Japan", start=1981, end=1986)
    other, typed = m.change(r_bar=2), pm.open_economy(country="Japan", start=1981, end=1986, r_bar=2)
    assert other.R_w == m.R_w and typed.R_w == pytest.approx(m.R_w - 3, abs=0.01)
    warning = "R_w was made from the data with r_bar = 5. With another r_bar, move R_w by the same number of points"
    for name in ("data", "path", "diagram", "interest rate"):
        assert warning in other.plot(name).text, name
        assert "R_w was made" not in m.plot(name).text and "R_w was made" not in typed.plot(name).text, name
    assert warning in moved(m.plot("data"), {"r_bar": 2.0}).text
    assert "R_w = 11.58 is 5, the r_bar of the function, plus 6.6 points" in source(other.plot("data"))
    assert "is 2, the r_bar of the function, plus 6.6 points" in source(typed.plot("data"))


# 6. The sentence and the line --------------------------------------------------------------------------------------


def test_the_sentence_takes_its_number_from_the_line():
    graph = pm.is_mp(country="Japan").change(i=5).plot("data")
    year = 2025
    rate = value("Japan", "short_rate", year) - value("Japan", "inflation", year)
    said = re.search(rf"inflation of {year}, the model says that short-run output is ({NUMBER}) percent, and in the data", graph.text)
    assert number(said[1]) == pytest.approx(-2 * (rate - 5), abs=0.06)


# 7. Four shares that do not add to 100 -----------------------------------------------------------------------------


@pytest.mark.parametrize("country", ["Argentina", "Turkmenistan", "Uganda", "Puerto Rico"])
def test_spending_is_compared_with_the_sum(country):
    m = pm.gdp_expenditure(country=country, **({"year": 2025} if country == "Argentina" else {}))
    text = m.plot().text
    assert "than it produces" not in text and f"= {m.Y:g} percent, the sum of the four shares" in text
    way = "less" if m.NX > 0 else "more"
    assert f"It spends {m.used:g} percent, which is {way} than the sum of {m.Y:g} percent." in text and (m.used < m.Y) is (m.NX > 0)
    assert ("have a large error" in text) is (abs(m.Y - 100) > 5)
    assert "and not to 100" in repr(m.sources())


def test_the_sum_of_turkmenistan():
    assert "In the data, the four shares add to 57.5 and not to 100." in pm.gdp_expenditure(country="Turkmenistan").plot().text


# 8. Why a country has no point --------------------------------------------------------------------------------------


@pytest.mark.parametrize("country", ["Chile", "Colombia", "Costa Rica", "Lithuania", "Mexico", "Russia"])
def test_a_saving_rate_with_gaps_is_not_nothing(country):
    t = pm.data("countries")
    assert t[t.country == country].household_saving.notna().any()
    assert pm.consumption(country=country).plot("data").text.startswith(f"The data on the saving of households in {country} are not complete for 2000 to 2022.")


def test_a_small_country_and_one_without_data():
    assert pm.consumption(country="Luxembourg").plot("data").text.startswith("Luxembourg has fewer than 1 million people")
    assert pm.consumption(country="Bolivia").plot("data").text.startswith("The data say nothing about the saving of households in Bolivia.")


def test_an_own_table_with_gaps_is_not_nothing():
    years = list(range(2000, 2023))
    mine = {"year": years, "household_saving": [5.0] * 6 + [None] * 8 + [5.0] * 9, "real_gdp": [100 * 1.02**k for k in range(23)], "population": [10.0] * 23}
    text = pm.consumption(data=mine, country="My country").plot("data").text
    assert "say nothing" not in text and "are not complete for 2000 to 2022" in text


# 9. Notes that a new number makes false -----------------------------------------------------------------------------


def test_the_note_of_the_rule_holds_for_every_number():
    graph = pm.taylor_rule(country="Japan", r_bar=0, m=1.5, x=0).plot("data")
    assert "The four numbers of the rule are the ones" not in source(graph)
    assert "John Taylor suggested r_bar = 2, pi_bar = 2, m = 0.5, and x = 0.5." in source(graph)
    assert "Move x to zero" not in graph.text and "With x = 0, this is the simple rule of Chapter 13" in graph.text
    assert "Move x to zero" in pm.taylor_rule(country="Japan").plot("data").text
    assert "Move x to zero" not in pm.taylor_rule(country="United States", x=0).plot("data").text  # the example of the page


def test_no_note_says_that_a_moved_number_stays():
    for made in (
        pm.currency_peg(country="Japan").change(fall=0.02), pm.investment(country="Argentina", R=0.05), pm.gdp_expenditure(country="Bolivia").change(NX=5), pm.foreign_debt(country="Japan", f0=0.3),
    ):  # fmt: skip
        for graph in ("data", None):
            assert "value of the book" not in source(made.plot(graph) if graph else made.plot())
        assert "The four shares add to 100." not in repr(made.sources()) and "stays at" not in repr(made.sources())
    assert "In the data, the four shares add to 100." in repr(pm.gdp_expenditure(country="Bolivia").change(NX=5).sources())


def test_a_first_debt_of_the_student_moves_only_the_black_line():
    graph = pm.foreign_debt(country="Japan", f0=0.3).plot("data")
    assert "Every line begins at zero" not in source(graph) and "The lines of the data begin at zero" in source(graph)
    assert "The black line begins at 30 percent of GDP, your f0" in graph.text
    plain = pm.foreign_debt(country="Japan").plot("data")
    assert "The black line begins" not in plain.text and "begins at −50 percent" in moved(plain, {"f": -0.5}).text


def test_the_range_of_the_user_cost_moves_with_the_sliders():
    graph = pm.investment(country="United States").plot("data")
    pattern = rf"lies between ({NUMBER}) and ({NUMBER}) percent"
    before, after = (re.search(pattern, g.text) for g in (graph, moved(graph, {"d": 0.2})))
    assert all(number(after[i]) > number(before[i]) + 12 for i in (1, 2))
    argentina = pm.investment(country="Argentina").plot("data")
    assert "has no meaning" in argentina.text and "has no meaning" not in graph.text


# 10. Old foreign debts and inflation -----------------------------------------------------------------------------------


def test_inflation_makes_old_balances_small():
    graph = pm.foreign_debt(country="Argentina").plot("data")
    assert "because nominal GDP has grown since then, through production and through prices" in graph.text
    assert "Most foreign debts are in dollars" in source(graph) and "Most foreign debts are in dollars" in source(pm.foreign_debt(country="Argentina").plot())
    for calm in ("Japan", "Bolivia", "China"):  # China: fast growth of production, and not of prices
        assert "in dollars" not in source(pm.foreign_debt(country=calm).plot("data")), calm


# 11. Prices and income in 1955 -------------------------------------------------------------------------------------------


@pytest.mark.parametrize(("year", "said"), [(1955, "about the same"), (2023, "percent higher")])
def test_the_slope_has_a_direction(year, said):
    text = pm.purchasing_power(country="Bolivia", year=year).plot("data").text
    assert re.search(rf"twice the GDP per person had prices that were [^.]*{said}\.", text) and "-" not in re.search(r"slope ([^ :]+)", text)[1]
    assert not re.search(r"about [-−]", text)


# 15. The last year of the policy rate -----------------------------------------------------------------------------------------


def test_the_year_of_the_rule_is_in_the_first_sentence():
    m = pm.taylor_rule(country="Germany")
    graph = m.plot()
    assert "the numbers of 1998" in graph.text.split(". ")[0] and "After 1998, the data have no such rate for Germany alone." in repr(m.sources())
    assert "the numbers of 1998" not in moved(graph, {"π": 5.0}).text
    assert "the last year that also has the interest rate" in pm.taylor_rule.__doc__


# 16, 19, 22. Productivity -------------------------------------------------------------------------------------------------------


def test_a_productivity_close_to_one_has_four_decimals():
    for country, year in (("United States", 2023), ("Japan", None), ("Bolivia", 2020)):
        m = pm.dsge(country=country, year=year)
        exact = f"{m.A:.4f}"
        assert exact in repr(m.table()) and exact in repr(m.sources()) and exact in m.plot().text


def test_the_fourth_root_is_an_approximation():
    assert "The fourth root is an approximation" in repr(pm.dsge(country="Japan").sources())


def test_productivity_leaves_out_education():
    text = pm.dsge(country="United States", year=2009).plot("data").text
    assert "when capital, hours of work, and years of education are taken into account" in text
    mine = {"year": list(range(2000, 2020)), "productivity": [100 + k % 3 for k in range(20)], "real_gdp": [100 + 2 * k for k in range(20)]}
    assert "years of education" not in pm.dsge(data=mine, country="My country").plot("data").text


# 21. Euros before the euro -----------------------------------------------------------------------------------------------------------


def test_the_data_count_in_euros_before_the_euro():
    assert 0.9 < value("Germany", "exchange_rate", 1980) < 1  # 1.82 marks for one dollar are 0.93 euros
    told = "The data count in euros in all years. People in Germany used another money before 1999"
    assert told in repr(pm.purchasing_power(country="Germany", year=1980).sources())
    assert told in source(pm.purchasing_power(country="Germany", year=1980).plot())
    for country, year in (("Germany", 1999), ("Germany", 2020), ("Japan", 1980), ("Bolivia", 1960)):
        assert "count in euros" not in repr(pm.purchasing_power(country=country, year=year).sources())
    assert "before 2023" in repr(pm.purchasing_power(country="Croatia", year=2010).sources())


# The browser ----------------------------------------------------------------------------------------------------------------------------


def changed_graphs() -> list:
    return [
        pm.currency_peg(country="Japan").plot(), pm.currency_peg(country="Argentina").plot(), pm.saving_and_investment(country="Japan", year=1981).plot(), pm.is_mp(country="Argentina").plot(),
        pm.as_ad(country="Bolivia", start=1986, end=1992).plot(), pm.as_ad(country="Bolivia", start=1986, end=1992).plot("path"), pm.deflationary_spiral(country="Japan", start=1998, end=2003).plot(),
        pm.exchange_rate(country="Argentina").plot(), pm.exchange_rate(country="Türkiye").plot("path"), pm.open_economy(country="Japan", start=1981, end=1986).plot("data"),
        pm.open_economy(country="Japan", start=1981, end=1986).plot("path"), pm.is_mp(country="Japan").change(i=5).plot("data"), pm.gdp_expenditure(country="Turkmenistan").plot(),
        pm.taylor_rule(country="Japan", r_bar=0, m=1.5, x=0).plot("data"), pm.taylor_rule(country="Germany").plot(), pm.foreign_debt(country="Japan", f0=0.3).plot("data"), pm.foreign_debt(country="Japan").plot("data"),
        pm.investment(country="Argentina").plot("data"),
    ]  # fmt: skip


def test_the_browser_says_the_same():
    graphs, jobs, expected = changed_graphs(), [], []
    for graph in graphs:
        some = positions_of(graph, 6)
        page = page_of(graph)
        jobs += [{"page": page, "now": now, "year": None} for now in some]
        expected += [moved(graph, now) for now in some]
    done = subprocess.run(["node", HERE / "live.js"], input=json.dumps(jobs), capture_output=True, text=True, check=True)
    for mine, theirs in zip(expected, json.loads(done.stdout), strict=True):
        same({"title": mine.title, "story": mine.text}, {i: theirs[i] for i in ("title", "story")}, mine.title)
        assert not re.search(r"None|\bnan\b|\binf\b|  |\.\.", mine.text), mine.text
