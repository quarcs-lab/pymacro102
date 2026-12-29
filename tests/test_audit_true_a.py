"""Corrections of the audit of the models with true data: growth, debt, money, labor, and the table of a student.

Each test has the call in which the audit found the mistake. The numbers of the data come from pm.data and not from the model.
"""

import re

import pytest

import pymacro102 as pm
from pymacro102._facts import OWN, keyed, notes, own_table

US = "United States"
BROKEN = "hyperinflation broke its price data"


def source(graph) -> str:
    return graph._picture.source


def column(country: str, name: str):
    t = pm.data("countries")
    return t[t.country == country].set_index("year")[name].dropna()


# 1. One rule for a country with broken prices --------------------------------------------------------------------


@pytest.mark.parametrize("call", [
    lambda: pm.production(country="Venezuela"), lambda: pm.growth(country="Venezuela"), lambda: pm.exchange_rate(country="Venezuela"), lambda: pm.purchasing_power(country="Venezuela"),
    lambda: pm.solow_romer(country="Venezuela").plot("data"), lambda: pm.solow(country="Venezuela").plot("data"), lambda: pm.augmented_solow(country="Venezuela").plot("data"), lambda: pm.development_accounting(country="Venezuela"),
])  # fmt: skip
def test_no_model_takes_the_dollars_of_venezuela(call):
    with pytest.raises(ValueError, match=BROKEN):
        call()


def test_rates_in_percent_of_venezuela_stay_and_so_does_the_table_of_a_student():
    assert pm.solow(country="Venezuela").true.facts and pm.convergence(country="Venezuela").n > 0
    mine = {"year": [2019], "gdp_per_person": [6000], "capital_per_person": [20000]}
    assert pm.production(data=mine, country="Venezuela").true.facts["K"].source == OWN


# 2. The natural rate of the bathtub before a change, and typed numbers ---------------------------------------------


def test_the_sentence_about_the_natural_rate_is_about_the_first_numbers():
    known = "With s and f of the book, the natural rate of the model is 4.8 percent."
    assert known in pm.bathtub(country="Bolivia").plot("data").text
    assert known in pm.bathtub(country="Bolivia").change(s=0.02).plot("data").text
    typed = pm.bathtub(country="Bolivia", s=0.02, f=0.3).plot("data").text
    assert "With s = 0.02 and f = 0.3, the natural rate of the model is 6.2 percent." in typed and "of the book" not in typed


# 3 and 5. Notes that a change makes false -------------------------------------------------------------------------


@pytest.mark.parametrize("name, told", [("solow", "starts in its steady state"), ("augmented_solow", "starts in its steady state"), ("solow_romer", "starts on its balanced growth path")])
def test_the_note_about_the_start_goes_with_a_change(name, told):
    make = getattr(pm, name)
    m = make(country="Bolivia")
    assert told in source(m.plot()) and told in repr(m.sources())
    changed = m.change(n=0.03)
    assert told not in source(changed.plot()) and told not in repr(changed.sources())
    assert "which follows from the other numbers" not in repr(changed.sources()) and "with the first numbers of this economy" in repr(changed.sources())
    assert told in source(make(country="Bolivia", d=0.08).plot())  # a typed number is there before the start is calculated
    assert told not in source(make(country="Bolivia", k0=1).plot() if name != "solow_romer" else make(country="Bolivia", K0=1, A0=1).plot())


def test_a_note_can_hang_on_letters():
    m = pm.solow(country="Bolivia", d=0.08)
    m.true.note = {"s": "About s.", ("s", "n"): "About both.", "d": "About the d of the book.", "=d": "About any first d.", "k0": "About the start.", "": "Always."}
    assert m.true.said(m) == "About s. About both. About any first d. About the start. Always."  # d is a number of the student
    changed = m.change(n=0.03)
    assert changed.true.said(changed) == "About s. About any first d. About the start. Always."
    back = changed.change(n=m.n)
    assert back.true.said(back) == m.true.said(m)
    assert notes("One.", "", "Two.") == "One. Two." and notes("One.", {"s": "Two."}) == {(): "One.", ("s",): "Two."}
    assert keyed("A text.") == [((), "A text.")]


def test_a_typed_model_keeps_the_notes_that_are_still_true():
    text = "s = 0.3, d = 0.1, A = 1, n = 0.01, k0 = 2\ny = A k^(1/3)\nΔk = s y − (n + d) k"
    assert "steady state" not in repr(pm.learn.solow(text, country="Bolivia").sources())  # k0 is typed
    shown = repr(pm.learn.fisher("i = 5, π = 3\nR = i − π", country="Bolivia").sources())
    assert "with the inflation that happened" in shown and "The other numbers are yours" not in shown  # there are no others
    assert "R² of 0.22" in repr(pm.learn.okun_law("Ỹ = -2, ū = 5, slope = 0.5\nu = ū − slope Ỹ", country="Bolivia").sources())


# 4. A gap of incomes is not a gap of productivity -----------------------------------------------------------------


def test_the_productivity_behind_a_gap_of_incomes_has_the_right_power():
    text = pm.solow(country="Bolivia").plot("data").text
    gap, needed = (float(i) for i in re.search(r"The rest is a factor of ([\d.]+)\. In the model, the productivity A of this country would have to be ([\d.]+) times", text).groups())
    assert needed == pytest.approx(gap ** (2 / 3), rel=5e-3)
    a, b = pm.solow(s=0.2, d=0.05, A=needed), pm.solow(s=0.2, d=0.05, A=1)
    assert a["y*"] / b["y*"] == pytest.approx(gap, rel=5e-3)


# 6. The tax of the graph "after tax" ------------------------------------------------------------------------------


def test_a_tax_of_the_graph_is_not_a_number_of_the_student():
    told = source(pm.fisher(country="Bolivia").plot("after tax"))
    assert told.startswith("This graph uses a tax of 25 percent as an example.") and "Your number" not in told
    assert "Your number: tau = 0.3" in source(pm.fisher(country="Bolivia", tau=0.3).plot("after tax"))
    assert source(pm.fisher().plot("after tax")) == ""


# 7. A trend that a crisis bends -----------------------------------------------------------------------------------


@pytest.mark.parametrize("country, warned", [("Venezuela", True), ("Yemen", True), ("Bolivia", False), ("Japan", False)])
def test_a_very_large_distance_from_the_own_trend_has_a_warning(country, warned):
    told = repr(pm.phillips_curve(country=country).sources())
    assert ("do not trust this number" in told) == warned
    assert ("even the sign of short-run output can be wrong" in told) == (country != "Japan")  # an official estimate


# 8. Messages about missing data -----------------------------------------------------------------------------------


@pytest.mark.parametrize("call, words", [
    (lambda: pm.government_debt(country="Bolivia", start=2020, end=2023), "at least 6 years of Bolivia .* 2020 to 2023 are only 4"),
    (lambda: pm.government_debt(country="Bolivia", start=2021), "needs at least 6"),
    (lambda: pm.foreign_debt(country="Japan", start=2020, end=2023), "at least 6 years of Japan"),
    (lambda: pm.exchange_rate(country="Bolivia", start=2020, end=2022), "at least 6 years of Bolivia"),
    (lambda: pm.investment(country="Bolivia", start=2020, end=2023).plot("data"), "at least 6 years of Bolivia"),
    (lambda: pm.growth_accounting(country="Cuba"), "no data for Cuba"),
    (lambda: pm.solow().plot("data", country="Cuba"), "The data are not complete for Cuba"),
    (lambda: pm.quantity_theory(country="Venezuela"), "nothing about the growth rate of broad money of Venezuela"),
    (lambda: pm.phillips_curve(country="Bolivia", start=2018).plot("data"), "at least 10 years. For Bolivia, there are 8"),
])  # fmt: skip
def test_a_message_says_how_many_years_and_which_column(call, words):
    with pytest.raises(ValueError, match=words) as told:
        call()
    assert "Did you mean" not in str(told.value)


def test_the_message_names_the_column_that_is_missing_and_not_the_first_one():
    lost = {"year": [2000, 2001], "money_growth": [5, 6], "growth": [2, 3], "inflation": [None, None]}
    with pytest.raises(ValueError, match="nothing about the inflation rate|nothing about inflation"):
        pm.quantity_theory(data=lost)


def test_a_gap_names_its_column():
    t = pm.data("countries")
    one = t[t.country == "Japan"][["year", "debt", "budget_balance", "primary_balance", "growth", "deflator_inflation"]].dropna().tail(12)
    one.loc[one.year == one.year.max() - 3, "debt"] = float("nan")
    with pytest.raises(ValueError, match="gaps for the government debt in these years. This needs at least 6 years without a gap, and the last ones are 3"):
        pm.government_debt(data=one, country="A country")


def test_a_surplus_has_no_deficit_to_pay():
    with pytest.raises(ValueError, match="no average deficit here: the budget balance is 1.5 percent of GDP"):
        pm.seigniorage(data={"year": [2020, 2021], "budget_balance": [1, 2]})
    told = repr(pm.seigniorage(data={"year": [2020, 2021], "budget_balance": [1, 2], "growth": [2, 3]}).sources())
    assert "So sigma does not come from the data" in told


# 10. A graph of the data that does not use a number ---------------------------------------------------------------


@pytest.mark.parametrize("name, change, told", [
    ("solow", {"s": 0.3}, "s = 0.3"), ("solow", {"A": 2}, "A = 2"), ("production", {"K": 1}, "K = 1"), ("seigniorage", {"sigma": 2}, "sigma = 2"), ("fisher", {"pi": 10}, "pi = 10"),
    ("okun_law", {"Y_tilde": -6}, "Y_tilde = -6"), ("augmented_solow", {"s_H": 0.05}, "s_H = 0.05"), ("convergence", {"n": 0.02}, "n = 0.02"), ("growth_accounting", {"g_Y": 5}, "g_Y = 5"), ("development_accounting", {"h": 1}, "h = 1"),
])  # fmt: skip
def test_a_graph_says_which_change_it_does_not_use(name, change, told):
    m = getattr(pm, name)(country="Bolivia")
    assert "does not use" not in source(m.plot("data"))
    assert f"It does not use your number {told}." in source(m.change(**change).plot("data"))


@pytest.mark.parametrize("name, change", [("solow", {"d": 0.03}), ("production", {"alpha": 0.5}), ("seigniorage", {"V": 10}), ("okun_law", {"slope": 0.5}), ("phillips_curve", {"nu": 0.2})])
def test_a_graph_that_uses_the_number_says_nothing(name, change):
    assert "does not use" not in source(getattr(pm, name)(country="Bolivia").change(**change).plot("data"))


def test_the_graph_of_solow_begins_with_the_depreciation_rate_of_the_model():
    def begins(m):
        return m.plot("data")._state.now["d"]

    assert begins(pm.solow(country="Bolivia")) == 0.05 and begins(pm.solow(country="Bolivia", d=0.08)) == 0.08 and begins(pm.solow()) == 0.05
    text = "s = 0.3, d = 0.1, n = 0.01\nk* = (s / (n + d))^(3/2)"
    typed = pm.learn.solow(text, country="Bolivia")
    assert begins(typed) == 0.1 and "d begins with your number" in source(typed.plot("data"))


# 11. The table of a student ---------------------------------------------------------------------------------------


@pytest.mark.parametrize("table, words", [
    ({"year": [], "investment_rate": [], "population": []}, "no rows"),
    ({"year": [2000, 2001], "investment_rate": [None, None]}, "no number in investment_rate"),
    ({"year": [2000, 2001], "investment_rate": [20, float("inf")], "population": [1, 2]}, r"infinity"),
    ({"year": [2000, 2001], "investment_rate": [20, 21], "population": [1, 0]}, "population has 0 in 2001, and the population is always above zero"),
    ({"year": [2000, 2001], "investment_rate": [20, 21], "population": [1, -2]}, "always above zero"),
    ({"year": [2000, 2001], "investment_rate": [0.2, 0.21], "population": [1, 1.1]}, "write 25 for a quarter"),
    ({"year": [2000, 2001], "investment_rate": [20, 21], "population": [12_000_000, 12_100_000]}, "in millions of people"),
    ({"year": [2000, 2001], "investment_rate": [20, 21], "population": [1, 1.1], "country": ["Here", None]}, "country of your table has an empty cell"),
    ({"year": [2000, 2001], "investment_rte": [20, 21], "population": [1, 1.1]}, "Did you mean 'investment_rate'"),
])  # fmt: skip
def test_a_wrong_table_gets_an_explanation(table, words):
    with pytest.raises(ValueError, match=words):
        pm.solow(data=table)


@pytest.mark.parametrize("call, words", [
    (lambda: pm.bathtub(data={"year": [2020, 2021], "unemployment": [0.05, 0.06]}), "write 5 for 5 percent"),
    (lambda: pm.bathtub(data={"year": [2020, 2021], "unemployment": [5, 106]}), "cannot be above 100"),
    (lambda: pm.production(data={"year": [2019], "gdp_per_person": [9.8], "capital_per_person": [21]}), "not in thousands"),
    (lambda: pm.seigniorage(data={"year": [2020, 2021], "growth": [2, 3], "base_money": [9, 0]}), "always above zero"),
    (lambda: pm.solow(country="Bolivia", data={"year": [2020, 2021], "investment_rate": [20, 21], "population": [11800, 11900]}), "in millions of people"),
])  # fmt: skip
def test_a_number_in_another_unit_gets_an_explanation(call, words):
    with pytest.raises(ValueError, match=words):
        call()


def test_small_rates_get_a_question_and_true_small_rates_do_not():
    asks = "Check the unit: all your numbers of money_growth, growth, and inflation are below 1"
    m = pm.quantity_theory(data={"year": [2020, 2021, 2022], "money_growth": [0.08, 0.1, 0.07], "growth": [0.02, 0.03, 0.01], "inflation": [0.03, 0.05, 0.04]})
    assert asks in repr(m.sources()) and asks in source(m.plot())
    normal = pm.quantity_theory(data={"year": [2020, 2021, 2022], "money_growth": [8, 10, 7], "growth": [2, 3, 1], "inflation": [3, 5, 4]})
    assert "Check the unit" not in repr(normal.sources())


@pytest.mark.parametrize("country, name, make", [("Thailand", "unemployment", pm.bathtub), ("Hong Kong", "debt", None), ("China", "population", None), ("Burundi", "gdp_per_person", None)])
def test_a_part_of_the_table_of_the_library_always_has_the_right_unit(country, name, make):
    t = pm.data("countries")
    t = t[(t.country == country) & t.year.between(2011, 2015)][["country", "year", name]]
    if make:
        assert make(data=t, country=country).u == pytest.approx(t[name].iloc[-1] / 100)
    else:
        assert list(own_table(t, country)[name]) == list(t[name])


# 12. The years behind the share of schooling ----------------------------------------------------------------------


def test_the_years_of_schooling_are_the_ones_with_data():
    t = pm.data("schooling")
    one = t[(t.country == "Zambia") & (t.first_year == 1990)].iloc[0]
    fact = pm.augmented_solow(country="Zambia").true.facts["s_H"]
    assert one.schooling_years == 2 and fact.count == 2 and fact.what.endswith("(2 years with data)")
    assert not t[t.schooling.notna()].schooling_years.eq(0).any() and t[t.schooling.isna()].schooling_years.eq(0).all()


# 13. Countries that cannot print money ----------------------------------------------------------------------------


@pytest.mark.parametrize("country, told", [("France", "has used the euro since 1999"), ("Ecuador", "has used the US dollar since 2000"), ("Panama", "has used the US dollar for a long time"), ("Senegal", "shares its money and its central bank"), ("Bolivia", "")])
def test_a_country_without_its_own_money_is_a_what_if(country, told):
    for make in (pm.seigniorage, *([pm.quantity_theory] if country in ("Senegal", "Bolivia") else [])):  # the other countries have no money supply of their own in the data
        shown = repr(make(country=country, start=2001).sources())
        assert (told in shown) if told else "cannot decide alone" not in shown
    assert "euro" not in repr(pm.seigniorage(country="Croatia", end=2020).sources())


# 14. The words for a trend ----------------------------------------------------------------------------------------


def test_the_dashed_line_of_the_romer_graph_is_a_trend():
    keys = [i["text"] for i in pm.romer().plot("data", country="Japan")._picture.legend]
    assert "a trend with one growth rate" in keys and not any("average growth in every year" in str(i) for i in keys)


# 15. Small points --------------------------------------------------------------------------------------------------


def test_the_slope_of_least_squares_is_rounded_once():
    from pymacro102.models.truedata import fitted
    from pymacro102.models.yearsdata import points

    for kind, make in (("okun", pm.okun_law), ("phillips", pm.phillips_curve)):
        of = points(kind, None)[1]
        for country in list(of)[::6]:
            slope = abs(fitted(of[country].x, of[country].y)[0])
            assert f"was {f'{slope:.2f}'.rstrip('0').rstrip('.')} points" in make().plot("data", country=country).text, (kind, country)


def test_one_year_is_not_an_average():
    m = pm.seigniorage(country="Bolivia", start=2020, end=2020)
    assert m.true.facts["σ"].what == "the budget deficit of 2020" and m.true.facts["g_Y"].what == "the growth rate of real GDP of 2020"


@pytest.mark.parametrize("make", [pm.government_debt, pm.foreign_debt])
def test_the_growth_of_nominal_gdp_leads_to_the_last_year(make):
    m = make(country="Japan")
    years = range(2001, m.true.facts["g"].years[1] + 1)
    real, prices = column("Japan", "growth"), column("Japan", "deflator_inflation")
    whole = 1.0
    for y in years:
        whole *= (1 + real[y] / 100) * (1 + prices[y] / 100)
    assert (1 + m.g) ** len(years) == pytest.approx(whole, rel=1e-4) and "(compound)" in m.true.facts["g"].what


def test_growth_accounting_begins_with_the_data_of_a_young_country():
    m = pm.growth_accounting(country="Kazakhstan")
    assert m.true.facts["g_Y"].years == (1991, 2023) and pm.growth_accounting(country="China").true.facts["g_Y"].years == (1990, 2023)
    with pytest.raises(ValueError, match="no complete data for these years"):
        pm.growth_accounting(country="Kazakhstan", start=1980)


# Shared points of the second audit ---------------------------------------------------------------------------------


@pytest.mark.parametrize("name", ["solow", "government_debt", "growth", "fisher", "exchange_rate"])
def test_only_an_end_before_the_usual_start_is_explained(name):
    with pytest.raises(ValueError, match=r"Without start=, the years begin in \d+, and end=1975 is before that. Choose the first year too"):
        getattr(pm, name)(country="Japan", end=1975)


@pytest.mark.parametrize("make", [lambda: pm.stock_price(country="Bolivia", start=1970), lambda: pm.taylor_rule(country="Bolivia"), lambda: pm.okun_law(country="Bolivia"), lambda: pm.is_curve().plot("data", country="Bolivia")])
def test_the_years_before_1980_name_their_source(make):
    made = make()
    assert "Penn World Table" in (source(made) if hasattr(made, "_picture") else repr(made.sources()))


def test_later_years_name_only_the_source_that_they_use():
    assert "Penn World Table" not in repr(pm.stock_price(country="Bolivia").sources())


@pytest.mark.parametrize("country", ["Norway", "Estonia", "Kazakhstan", "Luxembourg"])
def test_every_net_interest_rate_below_zero_is_the_same_case(country):
    with pytest.raises(ValueError, match="received more interest than it paid"):
        pm.government_debt(country=country)


def test_the_jump_of_chad_has_two_possible_reasons():
    assert "but it may also be the oil that Chad began to export" in repr(pm.government_debt(country="Chad").sources())


def test_a_typed_exchange_rate_needs_the_basket_of_the_data():
    text = "P = 100, P_w = 92, i = 0.05, i_w = 0.05, n = 1\nE_bar = P_w / P\nE = E_bar ((1 + i) / (1 + i_w))^n"
    with pytest.raises(ValueError, match="type P_w = 100"):
        pm.learn.exchange_rate(text, country="Japan")
    assert pm.learn.exchange_rate(text.replace("92", "100"), country="Japan").true.facts


def test_a_typed_open_economy_builds_the_rate_abroad_on_its_own_r_bar():
    text = "R_w = 7, a = 0, o = 0, b_nx = 1, b_i = 1, pi_bar = 2, m = 0.5, nu = 1, r_bar = 2, past pi = 2\nY_tilde = a + b_nx (R_w - r_bar) - (b_i + b_nx) m (pi - pi_bar)\npi = past pi + nu Y_tilde + o\nR = r_bar + m (pi - pi_bar)"
    typed = pm.learn.open_economy(text, country="Japan", start=1981, end=1986)
    assert typed.R_w == pytest.approx(pm.open_economy(country="Japan", start=1981, end=1986, r_bar=2).R_w)
