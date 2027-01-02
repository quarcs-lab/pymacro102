"""What the parts on prices, the short run, the government, and the world economy say beyond the numbers, and which numbers they leave out."""

import inspect
import re

import numpy as np
import pandas as pd
import pytest
from test_facts import BOOK, call

import pymacro102 as pm
from pymacro102.facts import _files

pytestmark = pytest.mark.skipif(not BOOK.exists(), reason="the data folder of the book is not on this computer")
facts = pm.facts
THREE = ["Japan", "Germany", "Mexico"]
RATE, RATIO, INDEX, AMOUNT = ("level", "change"), ("level", "change", "log", "index"), ("level", "growth", "log", "index"), ("level", "growth", "log", "index", "relative")
MINE = {  # function: the countries of a call, more arguments, and the forms that work
    "inflation": (THREE, {}, RATE), "price_level": (THREE, {}, INDEX), "money_growth": (THREE, {}, RATE), "policy_interest_rate": (["Japan", "Mexico"], {}, RATE), "nominal_and_real_interest_rates": (THREE, {"measure": "real"}, RATE),
    "interest_rate_spreads": (["Japan", "Mexico"], {}, RATE), "government_bond_rates": (THREE, {}, RATE), "central_bank_assets": (["Japan", "Mexico"], {}, RATE), "bank_lending": (THREE, {}, RATE), "share_prices": (THREE, {}, INDEX), "house_prices": (THREE, {}, INDEX),
    "real_output": (THREE, {}, AMOUNT), "actual_and_potential_output": (THREE, {"measure": "potential"}, INDEX), "short_run_output": (THREE, {}, RATE), "government_spending": (THREE, {"start": 2008}, RATE), "government_revenue_and_spending": (THREE, {"measure": "revenue"}, RATE),
    "government_debt_ratio": (THREE, {}, RATE), "debt_and_budget_balance": (THREE, {"measure": "debt"}, RATE), "investment_and_budget_balance": (THREE, {"measure": "investment"}, RATE), "health_spending": (THREE, {}, RATE), "exports_and_imports": (THREE, {"measure": "exports"}, RATE),
    "trade_balance": (THREE, {}, RATE), "budget_and_trade_deficits": (THREE, {"measure": "trade deficit"}, RATE), "current_account": (THREE, {}, RATE), "net_foreign_assets": (THREE, {}, RATE), "currency_value": (["Japan", "Mexico"], {}, ("level", "growth", "log", "index")),
    "real_exchange_rate": (THREE, {}, RATIO),
}  # fmt: skip
OTHERS = {"big_mac_index": {}, "government_spending_by_type": {}, "inflation_over_centuries": {}, "countries_with_high_inflation": {}, "share_prices_and_earnings": {}, "policy_interest_rate_forecasts": {}, "interest_rates_by_maturity": {}, "money_growth_and_inflation": {}, "short_run_output_and_inflation": {},
          "short_run_output_and_unemployment": {}, "pandemic_deaths_and_lost_output": {}}  # fmt: skip


def book(path: str) -> pd.DataFrame:
    return _files.raw(path, kept=False)


def line(name: str, word: str) -> str:
    """The line of an argument in the help."""
    found = re.search(rf"^{word}: (.+)$", inspect.getdoc(getattr(facts, name)), re.M)
    assert found, f"{name} has no line {word}:"
    return found[1]


# The help ---------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("name", MINE)
def test_the_help_names_the_forms_that_work(name):
    countries, more, forms = MINE[name]
    said = set(re.findall(r'"([a-z]+)"', re.sub(r'\w+="[^"]*"', "", line(name, "form"))))
    assert said >= set(forms)
    for form in ("level", "growth", "log", "index", "relative", "change"):
        if form in forms:
            f = call(name, countries=countries, form=form, **more)
            assert f.text and f.plot().page() and f.table()
        elif form not in said:
            with pytest.raises(ValueError, match="Try|needs|no form"):
                call(name, countries=countries, form=form, **more)


@pytest.mark.parametrize("name", MINE)
def test_groups_and_averages_work_everywhere(name):
    _, more, _ = MINE[name]
    given = inspect.signature(getattr(facts, name)).parameters
    assert {"by", "average"} <= set(given)
    more = more | ({"form": "growth"} if name in ("currency_value", "share_prices", "house_prices") else {})
    more = more if "start" in more else more | {"start": 2005}
    assert "median" in call(name, countries="OECD", by="income", **more).text
    f = call(name, countries="Japan", average=3, **more)
    assert "3 years that end there" in f.text and f.plot().page()


@pytest.mark.parametrize("name", [*MINE, *OTHERS])
def test_the_help_names_the_columns_of_an_own_table(name):
    said = line(name, "data")
    assert "column" in said
    words = [i for i in re.findall(r"\b[a-z]+(?:_[a-z]+)+\b|\b(?:inflation|companies|assets|lending|actual|potential|spending|revenue|debt|exports|imports|investment|price|deaths|rate|months|date)\b", said.split("With measure")[0]) if i]
    if name == "interest_rates_by_maturity":
        assert facts.interest_rates_by_maturity(data={"months": [3, 120], "rate": [1.0, 2.0], "date": ["2020", "2020"]}).text
        return
    rows = [{"country": c, "year": y, **{w: 2 + n + k + (y % 4) * (1 + k) + 0.3 * (y % 3) for k, w in enumerate(dict.fromkeys(words))}} for n, c in enumerate(["Bolivia", "Japan", "Peru", "Chile", "Kenya"]) for y in range(2000, 2011)]
    t = pd.DataFrame(rows)
    if "country" not in said:
        t = t[t.country == "Bolivia"].drop(columns="country")
    elif "year" not in said.split("percent of the GDP of one year")[0]:
        t = t[t.year == 2000].drop(columns="year")
    elif len(set(words)) > 1 and not name.startswith(("money_growth_and", "short_run_output_and")):  # these have one point for each country
        t = t[t.country == "Bolivia"]
    f = call(name, data=t)
    assert f.text and f.plot().page() and f.table()


# Prices -----------------------------------------------------------------------------------------------------


def test_zimbabwe_begins_after_its_hyperinflation():
    f = facts.inflation(["Zimbabwe"])
    assert f.data["Zimbabwe"].dropna().index[0] == 2009 and "hyperinflation" in f.text
    assert "hyperinflation" not in facts.inflation(["Kenya"]).text
    both = facts.money_growth_and_inflation()
    assert "Be careful with Zimbabwe" in both.text and "Zimbabwe" in both.data.index  # the figure of the book has it
    assert "Zimbabwe" not in facts.money_growth_and_inflation(start=2010).text
    assert facts.money_growth_and_inflation(country="Zimbabwe").data.index[0] >= 2009


def test_a_start_before_the_data_is_said():
    f = facts.inflation("Bolivia", start="2008-06")
    b = book("ch10/bolivia.csv").query("series == 'inflation_log'").set_index("date").value
    assert f.data["Bolivia"].iloc[0] == pytest.approx(100 * np.expm1(b.iloc[0] / 100)) and "begin in January 2015" in f.text
    assert "These data begin in January 1990" in facts.money_growth(measure="M2", start=1960).text
    assert "These data begin" not in facts.money_growth(measure="M2", start=1990).text and "These data begin" not in facts.real_output("Bolivia", start=1970, form="growth").text
    assert facts.real_output(start="2008-06").data.index[0] == pd.Timestamp("2008-04-01")  # the quarter with June
    with pytest.raises(ValueError, match="end before January 2020"):
        facts.policy_interest_rate_forecasts(dates=2009, start=2020)


def test_one_year_decides_the_average_of_twenty():
    f = facts.inflation_over_centuries("Germany")
    assert "decided by one year: 1923" in f.text and "billion percent" in f.text
    p = f.plot().figure
    assert p.layout.yaxis.range[1] < 100 and max(p.data[0].customdata) > 1e9
    assert "far beyond the picture" in f.plot()._description() and "up to 5.29 billion" in f.plot()._description()
    assert "decided" not in facts.inflation_over_centuries().text and facts.inflation_over_centuries().plot().figure.layout.yaxis.range[1] < 10


def test_one_period_is_said_once():
    f = facts.inflation_over_centuries(start=1995, end=2010)
    assert f.text.count("1995 to 2010") == 1 and "average of 16 years" in f.text and "20 years" not in f.title


def test_a_share_of_countries_needs_countries():
    with pytest.raises(ValueError, match="Choose a group"):
        facts.countries_with_high_inflation("Bolivia")
    with pytest.raises(ValueError, match="your table has one country"):
        facts.countries_with_high_inflation(data={"year": [2000, 2001], "inflation": [3, 30]})


def test_the_price_level_of_its_base_year_says_nothing():
    with pytest.raises(ValueError, match="100 in 2012"):
        facts.price_level(["Bolivia", "Japan"], year=2012)
    assert facts.price_level(["Bolivia", "Japan"], year=2020).data.shape == (2, 1)
    assert "ratio scale" not in facts.price_level().plot().figure.layout.yaxis.title.text and "On a ratio scale" not in facts.price_level().story
    assert "On a ratio scale" in facts.price_level(form="log").story


def test_the_last_decade_is_said_only_when_it_is_short():
    assert "last decade" not in facts.money_growth_and_inflation(by="decade", country="Germany").text
    f = facts.money_growth_and_inflation(by="decade")
    assert "The last decade has only the years until 2025" in f.text
    t = f.table("line").data
    assert t.loc["points", "meaning"] == "decades" and not any("neighboring years" in i for i in t.meaning)


def test_what_money_is_and_what_a_month_is_compared_with():
    text = facts.money_growth().text
    assert "banknotes and coins" in text and "savings deposits" in text and text.count("same month one year before") == 1
    assert "Broad money is cash" in facts.money_growth("Bolivia").text
    assert "same quarter one year before" in facts.real_output(form="growth").text and "same quarter" not in facts.real_output().text


# Interest rates and assets ----------------------------------------------------------------------------------


def test_the_euro_area_has_one_rate():
    for name in ("policy_interest_rate", "interest_rate_spreads", "central_bank_assets"):
        assert list(call(name, countries="euro area", start=2010).data) == ["Euro area"], name
        assert list(call(name, countries="Euro area", year=2020).data.index) == ["Euro area"], name
    assert facts.government_bond_rates("euro area").data.shape[1] > 15  # each government has its own
    with pytest.raises(ValueError, match="Each government"):
        facts.government_bond_rates(["Euro area"])


def test_the_companies_are_the_ones_of_the_file():
    """The book changed the series of Figure 14.1 in January 2027: bonds rated A or better, and not the grade Baa."""
    f = facts.interest_rate_spreads()
    assert "High Quality Market" in f.sources().data.to_string() and "A or better" in f.text and "risky" not in f.story
    t = book("ch14/fig14-1.csv")
    assert list(t) == ["date", "corporate_yield", "treasury_10y", "spread"]
    assert (t.corporate_yield - t.treasury_10y - t.spread).abs().max() < 1e-6
    assert f"{t.spread.max():.1f} points in October 2008" in f.text
    for word in ("Moody", "Baa"):
        assert word not in f.sources().data.to_string() + f.text + facts.interest_rate_spreads.__doc__


def test_rates_of_central_banks_are_not_all_the_same_thing():
    f = facts.policy_interest_rate(["United States", "Euro area"], start=2020).text
    assert "average of each month" in f and "September 2024" in f
    peru = facts.policy_interest_rate(["Peru", "Brazil"]).text
    assert "euro" not in peru and "last day of each month" in peru
    assert "Germany has the rate of the euro area" in facts.policy_interest_rate("Germany").text


def test_the_forecasts_accept_a_table_with_many_countries():
    t = pd.DataFrame([{"country": c, "year": y, "policy_rate": n + y % 5} for n, c in enumerate(["Japan", "Peru", "Chile", "Bolivia", "Spain", "Italy", "France", "Kenya", "Brazil", "India", "China", "Ghana"]) for y in range(2000, 2010)])
    for mine in (t, t[t.country == "Japan"]):
        f = facts.policy_interest_rate_forecasts(data=mine)
        assert f.plot().page() and all(repr(f.table(i)) for i in f.tables) and "misses" not in f.tables


def test_the_exact_real_rate_when_inflation_is_high():
    f = facts.nominal_and_real_interest_rates("Argentina")
    r = book("ch08/interest_rates_panel.csv").query("country == 'Argentina' and year == 2024").iloc[0]
    exact = 100 * ((1 + r.short_rate / 100) / (1 + r.inflation / 100) - 1)
    assert f"the exact rate is −{abs(exact):.1f} percent" in f.text
    assert "exact" not in facts.nominal_and_real_interest_rates().text and "exact" not in facts.nominal_and_real_interest_rates("Argentina", measure="inflation").text


def test_no_change_goes_from_one_database_to_the_other():
    f = facts.bank_lending("Bolivia", form="change")
    assert 2022 not in f.data["Bolivia"].dropna().index and {2021, 2023} <= set(f.data["Bolivia"].dropna().index)
    line = f.plot().figure.data[0]
    assert not line.connectgaps and line.y[list(line.x).index(2022)] is None
    assert "the first one has 76 percent for Bolivia, and the second one has 63" in f.text
    assert "Bolivia" not in facts.bank_lending(["Chile", "Japan"]).text
    assert "two databases" not in facts.bank_lending("Bolivia", end=2015).text and "database" not in facts.bank_lending("Bolivia", end=2015).text
    assert re.search(r"more than 5 points in \d+ of the \d+ countries", facts.bank_lending("OECD", year=2023).text)
    for years in (2022, (2019, 2023)):
        with pytest.raises(ValueError, match="two databases"):
            facts.bank_lending("Bolivia", form="change", year=years)
    assert facts.bank_lending("Bolivia", form="change", year=(2010, 2020)).text


def test_two_indexes_of_shares_or_houses_are_two_graphs():
    for name, both in (("share_prices", ["S&P 500", "all shares"]), ("house_prices", ["Case-Shiller", "BIS"])):
        with pytest.raises(ValueError, match="come from different sources"):
            call(name, measure=both)
    f = facts.share_prices()
    assert repr(f.compare(f.change(measure="all shares")))
    assert "New York Stock Exchange" in facts.share_prices("United States", measure="all shares").text and "Before 1957" in f.text


def test_points_and_percent():
    assert re.search(r"from [\d.]+ points to [\d.]+ point", facts.interest_rate_spreads().text)
    assert "−1 point in 2022" in facts.health_spending("Bolivia", form="change").text


def test_every_layer_has_its_own_color():
    p = facts.central_bank_assets().plot().figure
    colors = [t.line.color for t in p.data]
    assert len(set(colors)) == len(colors) == 6


# The short run ----------------------------------------------------------------------------------------------


def test_both_lines_have_one_base():
    f = facts.actual_and_potential_output(form="index", start=2007)
    t = book("ch09/fig9-2.csv").set_index("year")
    assert f.data.loc[2007, "Actual GDP"] == 100
    assert f.data.loc[2007, "Potential GDP"] == pytest.approx(100 * t.gdp_potential[2007] / t.gdp_actual[2007])
    assert f.unit == "actual GDP of 2007 = 100"
    bars = facts.actual_and_potential_output(form="index", year=[2007, 2009]).data
    assert bars.loc["Potential GDP", "2009"] == pytest.approx(f.data.loc[2009, "Potential GDP"])
    assert facts.actual_and_potential_output(["Japan", "Spain"], measure="potential", form="index", start=2000).data.iloc[0].tolist() == [100, 100]


def test_norway_has_its_own_reason():
    with pytest.raises(ValueError, match="mainland"):
        facts.actual_and_potential_output("Norway")
    f = facts.actual_and_potential_output(["Norway", "Japan"], measure="potential")
    assert "mainland" in f.text and "Norway" not in f.data and "Bolivia" not in f.text


def test_the_first_years_of_the_trend_are_no_measure():
    assert "Do not trust the first years" in facts.actual_and_potential_output().text and "Try start=2000" in facts.actual_and_potential_output().text
    text = facts.actual_and_potential_output(start=2000).text
    assert "trust" not in text and "1949" not in text and "Try start" not in text


def test_dollars_at_purchasing_power_and_yearly_rates_are_said():
    assert "purchasing power (PPP)" in facts.real_output("Bolivia").text and "PPP" in facts.real_output("Bolivia").unit
    assert "PPP" not in facts.real_output("Bolivia", form="growth").text
    assert facts.real_output().text.count("yearly rate") == 1 and "yearly rate, as if" not in facts.real_output(form="growth").text  # once, and not in two ways


def test_the_slope_of_the_pandemic_has_one_unit():
    f = facts.pandemic_deaths_and_lost_output()
    assert "Covid-19" in f.text and "confirmed" in f.text and "tested few" in f.text
    assert "0.000" not in f.text and f"would be {1000 * f.fit.without[f._heaviest(f.fit)[0]]:.2f} points and not {1000 * f.fit.slope:.2f} points" in f.text


def test_a_list_with_one_country_is_no_choice():
    assert "Find a country" not in facts.short_run_output_and_inflation().plot()._description()
    assert "Find a country" in facts.short_run_output_and_inflation(country="Japan").plot()._description()


# The government ---------------------------------------------------------------------------------------------


def test_net_debt_has_two_definitions():
    assert "all financial assets" in facts.government_debt_ratio().text
    f = facts.government_debt_ratio(["Bolivia", "Japan"]).text
    assert "only some of their assets" in f and "statistics of the OECD" in f


def test_the_source_of_japan_changes_in_2005():
    t = book("ch18/fig18-4.csv").set_index("year")
    f = facts.government_debt_ratio("Japan", form="change").text
    assert f"change of −{abs(t.japan[2005] - t.japan_eo[2004]):.1f} points" in f and f"it is −{abs(t.japan_eo[2005] - t.japan_eo[2004]):.1f} points" in f
    assert "2005" not in facts.government_debt_ratio("Japan", start=2010).text


def test_old_debt_of_bolivia_and_of_central_governments():
    f = facts.government_debt_ratio("Bolivia", measure="gross", start=1950)
    t = book("ch18/bolivia.csv").query("series == 'gross_debt_history'").set_index("date").value
    assert f.data["Bolivia"][1985] == pytest.approx(t[1985]) and "central government alone" in f.text
    assert "central government" not in facts.government_debt_ratio("Bolivia", measure="gross").text


def test_revenue_and_spending_of_countries_with_gaps_in_the_first_file():
    for i in ("Brazil", "China", "Costa Rica", "South Africa"):
        assert facts.government_revenue_and_spending(i).data.dropna().shape[0] >= 20, i
    for i in ("Spain", "Norway", "Switzerland", "Indonesia", "Brazil", "Costa Rica"):
        assert facts.investment_and_budget_balance(i).data.dropna().shape[0] >= 20, i
    assert facts.investment_and_budget_balance("Spain", measure="balance").file.path == "ch18/gov_finance.csv"


def test_notes_are_only_about_what_is_in_the_graph():
    assert "Investment" not in facts.budget_and_trade_deficits().text and "investment" not in facts.budget_and_trade_deficits().text
    assert "nvestment" in facts.budget_and_trade_deficits(measure=["investment", "trade deficit"]).text
    assert "nvestment" not in facts.investment_and_budget_balance("Spain", measure="balance").text
    assert "The debt is gross" in facts.debt_and_budget_balance("Bolivia").text and "gross" not in facts.debt_and_budget_balance("Bolivia", measure="balance").text
    assert "early estimates" in facts.health_spending().text and "early estimates" not in facts.health_spending("OECD", year=2023).text
    assert "can be estimates" in facts.debt_and_budget_balance("Bolivia").text and "can be estimates" not in facts.debt_and_budget_balance("Bolivia", end=2010).text


def test_federal_spending_of_every_year_comes_from_one_table():
    t = book("ch18/fig18-1.csv").set_index("year").spending_gdp_pct
    f = facts.government_spending(measure="federal", year=[2000, 2021]).data
    assert f.loc["United States"].tolist() == [t[2000], t[2021]]
    assert facts.government_spending(measure="federal", start=2007).data["United States"][2025] == t[2025]


# The world economy ------------------------------------------------------------------------------------------


def test_the_two_big_mac_indexes_have_two_meanings():
    for more, words in (({}, "costs more than in the United States"), ({"measure": "adjusted"}, "costs more than one expects from the GDP per person of the country")):
        assert words in facts.big_mac_index("Argentina", **more).text
        assert words in facts.big_mac_index("all", **more).plot()._description()
    assert "than in the United States" not in facts.big_mac_index("Argentina", measure="adjusted").text
    assert "percentage points" in facts.big_mac_index("OECD", form="change").plot().figure.layout.yaxis.title.text


def test_a_country_against_itself_is_no_line():
    for name, more in (("currency_value", {"countries": "Japan", "against": "yen"}), ("currency_value", {"countries": "euro area", "against": "euro"}), ("big_mac_index", {"countries": "Japan", "against": "yen"}), ("big_mac_index", {"countries": "United States"}), ("real_exchange_rate", {"countries": "United States"})):
        with pytest.raises(ValueError, match="nothing to follow|zero at every date|1 in every year"):
            call(name, **more)
    assert facts.big_mac_index("United States", measure="price").text


def test_prices_without_a_meaning_are_left_out():
    for more in ({}, {"measure": "value"}):
        with pytest.raises(ValueError, match="several currencies"):
            facts.currency_value("Zimbabwe", **more)
    f = facts.currency_value(["Zimbabwe", "Kenya"])
    assert list(f.data) == ["Kenya"] and "Zimbabwe had several currencies" in f.text and "Without data" not in f.text
    with pytest.raises(ValueError, match="in every year"):
        facts.currency_value("Ecuador")
    for i in ("Bermuda", "Venezuela"):
        with pytest.raises(ValueError, match=f"{i} is left out"):
            facts.real_exchange_rate(i)
    f = facts.real_exchange_rate("all", year=2000)
    assert not {"Bermuda", "Venezuela"} & set(f.data.index) and "Bermuda is left out" in f.text and f.data.max().max() < 5
    assert "left out" not in facts.real_exchange_rate(["Bolivia", "Japan"]).text


def test_the_money_of_the_years_before_the_euro_is_said():
    assert "German marks" in facts.currency_value("Germany").text
    f = facts.currency_value("Germany", start=1950)
    assert "Germany has euros in all years" in f.text and f.data["Germany"][1998] < 1
    assert "euros in all years" not in facts.currency_value("Germany", start=1950, form="growth").text
    assert "Croatia has euros" in facts.currency_value("Croatia").text and "euros" not in facts.currency_value("Kenya").text


def test_the_rate_of_bolivia_is_the_official_one():
    text = facts.currency_value("Bolivia").text
    assert "official rate" in text and "one million of the old pesos" in text and "average of a month" in text and 'form="log"' in text
    assert "average of a year" in facts.currency_value("United Kingdom", start=1791).text
    assert "flat line" not in facts.currency_value("Bolivia", start=1990).text


def test_titles_of_own_tables_and_of_two_shares():
    f = facts.currency_value(data={"year": [2000, 2001, 2002], "price": [1, 2, 3]})
    assert f.title == "The price of one US dollar in your data"
    t = facts.trade_balance(["China", "Germany"], year=2023, measure=["international prices", "GDP of the United States"])
    assert t.title.startswith("Trade balance") and "GDP, of" not in repr(t.sources())


def test_the_sign_of_a_change_is_not_the_sign_of_a_balance():
    for name, more in (("trade_balance", {}), ("current_account", {}), ("net_foreign_assets", {}), ("debt_and_budget_balance", {"measure": "balance"}), ("investment_and_budget_balance", {"measure": "balance"}), ("budget_and_trade_deficits", {"measure": "trade deficit"})):
        level, change = (call(name, countries=["Japan", "Germany"], form=i, start=2000, **more).text for i in ("level", "change"))
        assert "deficit" in level or "owes more" in level, name
        assert "below zero is a deficit" not in change and "owes more" not in change and "Above zero, " in change, name
    for measure in ("raw", "adjusted"):
        assert "overvalued" not in facts.big_mac_index("OECD", measure=measure, form="change").text


def test_the_rate_of_bolivia_has_its_own_name():
    assert facts.policy_interest_rate("Bolivia").title == "Interest rate for one day between banks in Bolivia"


def test_bars_have_a_question_of_their_own():
    assert facts.health_spending("OECD", year=2020).story.startswith("Where is the share high")
    assert facts.current_account(["Japan", "Germany"], year=2020).story.startswith("Which countries lend")


def test_federal_spending_explains_only_what_it_shows():
    text = facts.government_spending_by_type(measure="medicare and medicaid", end=2025).text
    assert "health insurance" in text and "pensions" not in text and "interest" not in text
    assert facts.government_spending_by_type().text.count("fiscal years") == 1 and "without the interest" in facts.government_spending_by_type().text
    assert "projections" not in facts.government_spending_by_type(end=2025, by="decade").text
    assert "projections" in facts.government_spending_by_type(by="decade").text


def test_several_countries_have_several_currencies():
    assert "in the currencies of Bolivia, Peru, and Japan" in facts.currency_value(["Bolivia", "Peru", "Japan"], form="index", start=2000).title
    assert facts.currency_value("Bolivia").title.endswith("in the currency of Bolivia")


@pytest.mark.parametrize(
    "call_, word",
    [
        ('real_output(["Bolivia", "Peru"], start=1990, form="index")', "grow fast"), ('real_output(["United States", "Spain"], start="2019 Q4")', "recession"), ('actual_and_potential_output(["Japan", "Spain"], measure="actual")', "real GDP fall"),
        ('actual_and_potential_output(["Japan", "Spain"], measure="potential", form="growth")', "potential GDP grow"), ('investment_by_type(["Ireland", "United States"], measure="houses")', "did it fall"), ('government_spending("all", by="income", start=2000)', "over the years"),
        ('government_spending_by_type(measure="other")', "grow fast"), ('debt_and_budget_balance("Latin America and Caribbean", measure="debt", year=2019)', "owe much"), ('currency_value("OECD", form="growth", year=2022)', "weaker, and which"),
    ],
)  # fmt: skip
def test_the_question_below_a_graph_fits_what_it_shows(call_, word):
    assert word in eval(f"facts.{call_}", {"facts": facts}).plot()._description()  # noqa: S307


def test_early_estimates_have_the_last_year_with_data():
    text = facts.health_spending(["United States", "Japan"], by="decade").text
    assert "2029" not in text and "are early estimates" in text
    assert "Government spending by type in My country" in facts.government_spending_by_type(country="My country", data={"year": [2000, 2010], "social_security": [3.0, 4.0], "medicare_and_medicaid": [2.0, 3.0], "other_spending": [14.0, 15.0]}).title


def test_the_new_definition_of_health_spending_in_japan():
    words, t = "the numbers of Japan count more of the care for old people", facts.health_spending("Japan").data["Japan"]
    assert t[2011] - t[2010] > 1.4 > 4 * abs(t[2012] - t[2011])
    for more in ({"start": 2000}, {"start": 2005, "form": "change"}, {"year": [2010, 2020]}, {"year": 2011, "form": "change"}):
        assert words in facts.health_spending(["Bolivia", "Japan"], **more).text, more
    for more in ({"start": 2011}, {"year": 2019}, {"by": "decade"}):
        assert words not in facts.health_spending(["Bolivia", "Japan"], **more).text, more
    assert words not in facts.health_spending(["Bolivia", "Chile"]).text and words in facts.health_spending("OECD", country="Japan").text


def test_early_years_of_government_spending_have_a_way_to_them():
    for year in (2000, [2000, 2019], (2001, 2005)):
        with pytest.raises(ValueError, match="For the six countries of the book, these numbers begin in 2007. Other countries have earlier years"):
            facts.government_spending(year=year)
    assert facts.government_spending(year=2007).data.shape[0] == 6
    assert facts.government_spending(["Bolivia", "Japan"], year=2000).data.notna().all().all() and len(facts.government_spending("OECD", year=2000).data) > 30


@pytest.mark.parametrize("name", ["current_account", "trade_balance", "net_foreign_assets", "exports_and_imports", "government_revenue_and_spending", "debt_and_budget_balance"])
def test_a_graph_of_changes_asks_about_changes(name):
    f = getattr(facts, name)("Japan", form="change", start=1990)
    assert f.story == "In which years did it move the most, and in which direction?"
    assert getattr(facts, name)("Japan", start=1990).story != f.story


def test_the_two_kinds_of_net_debt_of_japan():
    """The page of the government debt has these two numbers."""
    alone, beside = facts.government_debt_ratio("Japan", start=2023), facts.government_debt_ratio(["Japan", "Bolivia"], start=2023)
    assert (round(alone.data["Japan"][2024]), round(beside.data["Japan"][2024])) == (84, 141)
    assert "minus all financial assets" in alone.text and "not shares of companies" in beside.text
