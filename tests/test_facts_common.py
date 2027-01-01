"""What all functions of pm.facts share: the words of an answer, the choice of a file, the messages, and the graphs of many countries."""

import inspect
import json
import os
import pickle
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import pymacro102 as pm
from pymacro102._groups import members
from pymacro102._words import named, small_start, suggest, the
from pymacro102.facts import _ask, _files
from pymacro102.facts._ask import What, form_of, in_file, no_numbers, of_own, plain_year, year_of, years_of
from pymacro102.facts._core import fine
from pymacro102.facts._files import File, Library
from pymacro102.facts._lines import LARGEST, Lines, short_unit, together
from pymacro102.facts._points import Points
from pymacro102.facts.prices import INFLATION
from pymacro102.models.relationship import _places_of

BOOK = Path(os.environ.get("MACRO102_DATA", Path(__file__).parents[2] / "quarcs-lab" / "macro102-site" / "data"))
if BOOK.exists():
    _files.FOLDER = BOOK.resolve().as_uri() + "/"
F = pm.facts


def wrong(call, *words: str, kind=ValueError) -> str:
    """The message of a call that cannot work."""
    with pytest.raises(kind) as told:
        call()
    text = str(told.value)
    for i in words:
        assert i in text, text
    return text


def traces(f, graph: str | None = None) -> list[dict]:
    return f.plot(graph)._picture.data


# The file and the measure -------------------------------------------------------------------------------------

AB = File("own/a.csv", {"debt": "debt", "balance": "balance"}, "Source A", note={"debt": "Debt is gross.", "balance": "The balance is federal."}, last="The last year is an estimate.")


def test_a_note_for_each_measure_and_a_note_about_the_last_year():
    assert AB.noted(("debt",)) == "Debt is gross."
    assert AB.notes == "Debt is gross. The balance is federal."
    assert Library({"debt": "debt"}, "IMF", note="Estimates.").noted(("debt",)) == "Estimates."


def test_a_file_can_have_its_own_words_for_the_measure():
    what = What("debt", "household debt", "percent of GDP", (AB,))
    mine = File("own/b.csv", {"credit": "debt"}, "Source B", name="credit of households and firms")
    assert in_file(what, mine).name == "credit of households and firms"
    assert in_file(what, AB).name == "household debt"
    labeled = What("debt", "household debt", "percent of GDP", (AB,), label="debt")
    assert in_file(labeled, mine).short == "credit of households and firms"


def test_the_name_of_the_file_goes_into_title_axis_and_sources(monkeypatch):
    from pymacro102.facts import households

    others = households.DEBT.files
    renamed = tuple(File(**{**{k: getattr(f, k) for k in File.__dataclass_fields__}, "name": "private credit"}) if f.country == "Bolivia" else f for f in others)
    monkeypatch.setattr(households, "DEBT", What("debt", "household debt", "percent of GDP", renamed))
    f = F.household_debt("Bolivia")
    assert f.title == "Private credit in Bolivia" and f._axis_name == "Private credit (percent of GDP)"
    assert "private credit" in repr(f.sources())


def test_a_change_has_its_own_note(monkeypatch):
    from dataclasses import replace

    from pymacro102.facts import abroad

    text = "A change above zero is a step towards a surplus."
    monkeypatch.setattr(abroad, "BALANCE", {k: replace(v, note_change=text) for k, v in abroad.BALANCE.items()})
    assert text in F.trade_balance("Bolivia", form="change").text and "below zero is a deficit" not in F.trade_balance("Bolivia", form="change").text
    assert text not in F.trade_balance("Bolivia").text


def test_a_country_needs_numbers_and_not_only_a_name():
    for country in ("Brazil", "China", "South Africa", "Costa Rica"):
        f = F.government_revenue_and_spending(country)
        assert list(f.data) == ["Revenue", "Spending"] and f.data.notna().any().all(), country


@pytest.mark.parametrize("country", ["Spain", "Norway", "Switzerland", "Indonesia", "Brazil"])
def test_the_file_with_all_measures_comes_first(country):
    assert F.investment_and_budget_balance(country).data.shape[1] == 2


def test_a_missing_measure_is_named_and_leaves_the_title():
    f = F.investment_by_type("Bolivia")
    assert "The data have no numbers of" in f.text and "Bolivia" in f.text
    assert "Houses" not in " ".join(f.data)


def test_alone_a_country_can_have_other_numbers():
    both = F.short_run_output(["Japan", "United States"], start=2000)
    assert "Alone, the United States has other numbers here, from " in both.text
    a, b = F.short_run_output("United States", start=2000).data, both.data
    assert abs(a[a.index.year == 2009].mean().iloc[0] - b.loc[2009, "United States"]) > 0.03
    assert "Alone," not in F.inflation(["Bolivia", "Japan"]).text


def test_a_country_with_another_kind_of_number_is_named():
    f = F.policy_interest_rate(["Bolivia", "United States"])
    assert "Bolivia has only another kind of number for this topic" in f.text and "Without data" not in f.text
    assert "Without data: Peru." in F.health_spending(["Peru", "Japan"]).text


# No data ------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("call", ["household_wealth('Bolivia')", "government_bond_rates('Bolivia')", "health_spending('Peru')", "investment_rate('Tuvalu')", "inflation('Taiwan')", "trade_balance('Taiwan')", "policy_interest_rate('Kosovo')", "short_run_output('Peru')"])
def test_the_message_knows_all_files_of_the_topic(call):
    text = wrong(lambda: eval(f"F.{call}"), "The data have no numbers of", "other countries, such as")
    assert "alone" not in text and "They have only" not in text


def test_a_topic_about_one_country_says_so_first():
    assert "alone" in wrong(lambda: F.share_prices_and_earnings("Japan"), "These numbers are about the United States alone")
    wrong(lambda: F.unemployment_forecasts(["United States", "Japan"]), "about the United States alone", "no comparison with Japan")
    wrong(lambda: F.government_spending_by_type(by="region"), "no groups of countries", "Leave out by=")


def test_a_reason_for_one_country_stands_in_the_message():
    what = What("a", "income", "percent", (), about={"Norway": "Its potential output is the one of the mainland."})
    assert no_numbers(what, ["Norway"]).endswith("Its potential output is the one of the mainland.")
    wrong(lambda: F.income_per_person("Venezuela", start=2015, measure="Penn World Table"), "hyperinflation", "end in 2013")


def test_a_period_without_data_names_the_years_of_the_country():
    wrong(lambda: F.income_per_person("Bolivia", start=1700, end=1750), "They begin in 1890")
    text = wrong(lambda: F.income_per_person("Bolivia", start=2000, average=300), "average=300", "begin in 1890")
    assert "earlier start" not in text


# Words that a student types -----------------------------------------------------------------------------------


def test_a_year_can_be_a_text():
    assert plain_year("1990") == 1990 and plain_year(["1990", 2000.0]) == [1990, 2000] and plain_year(("1990", "2000")) == (1990, 2000) and plain_year("2008-06") == "2008-06"
    assert year_of("start", "2008-06") == 2008 and year_of("start", None) is None and year_of("end", "2008 Q3", True) == 2008
    assert years_of(["2000", (2003, "2007")]) == [(2000, 2000), (2003, 2007)] and years_of(np.array([2000, 2010])) == [(2000, 2000), (2010, 2010)]
    for call in ("sources_of_growth('Bolivia', start='1990')", "data_coverage(start='1990')", "speed_of_convergence(start='1980')", "investment_and_capital(start='1990', end='2010')", "population_by_income(year='2010')", "short_run_output_and_inflation(start='1990')"):
        plain = re.sub(r"'(\d{4})'", r"\1", call)
        assert plain != call and eval(f"F.{call}").data.equals(eval(f"F.{plain}").data)
    assert F.sources_of_growth("Bolivia", start="1990-06").data.equals(F.sources_of_growth("Bolivia", start=1990).data)  # these numbers have no months
    assert F.employment_rate(["Bolivia", "Japan"], year="2010").data.equals(F.employment_rate(["Bolivia", "Japan"], year=2010).data)


def test_a_form_of_none_is_the_usual_form():
    assert F.inflation(form=None).data.equals(F.inflation().data)
    assert F.predicted_and_actual_income(form=None).text == F.predicted_and_actual_income().text
    assert form_of(None, What("a", "a", "percent", ())) == "level"


def test_one_name_is_one_country_in_every_way_to_write_it():
    for name in ("short_run_output_and_inflation", "short_run_output_and_unemployment", "productivity_and_income", "money_growth_and_inflation", "growth_and_income", "predicted_and_actual_income", "investment_and_income", "institutions_and_income", "population_by_income", "pandemic_deaths_and_lost_output"):
        f = getattr(F, name)
        texts = {f(**k).text for k in ({"countries": "Bolivia"}, {"countries": ["Bolivia"]}, {"country": "Bolivia"}, {"country": ["Bolivia"]})}
        assert len(texts) == 1, name
    assert F.productivity_and_income("Bolivia").over_time and not F.growth_and_income("Bolivia").over_time
    assert F.growth_and_income("Bolivia").marked == "Bolivia"
    wrong(lambda: F.inflation(country=["Bolivia", "Japan"]), "country is one name", "['Bolivia', 'Japan']")


def test_points_take_one_year_or_a_period():
    f = F.short_run_output_and_inflation("OECD", year=(2005, 2009))
    assert (f.start, f.end) == (2005, 2009) and f.text == F.short_run_output_and_inflation("OECD", start=2005, end=2009).text
    assert F.short_run_output_and_inflation("OECD", year=["2009"]).year == 2009
    wrong(lambda: F.short_run_output_and_inflation("OECD", year=[2005, 2009]), "one year", "year=(2005, 2009)")


def test_only_forms_that_work_here():
    for form in ("growth", "change", "index", "relative"):
        text = wrong(lambda form=form: F.institutions_and_income(form=form), "Here you can choose: level, log.")
        assert "Try form" not in text
    wrong(lambda: F.settler_mortality_and_institutions(form="change"), "level, log.")
    wrong(lambda: F.predicted_and_actual_income(form="relative"), "Here you can choose")
    for good in ("level", "log"):
        assert good in F.predicted_and_actual_income(form=good).good
    wrong(lambda: form_of("growth", What("a", "a", "percent", ()), ("level",)), 'Try form="level"')


def test_regions_and_places():
    assert members("Latin America")[1] == "countries in Latin America and Caribbean"
    assert F.inflation("Latin America", year=2020).data.equals(F.inflation("Latin America and Caribbean", year=2020).data)
    for word, good in {"Africa": "Sub-Saharan Africa", "Asia": "South Asia", "Europe": "Europe and Central Asia", "England": "United Kingdom", "Boliva": "Bolivia"}.items():
        text = wrong(lambda word=word: F.inflation(word), good)
        assert "The groups are" not in text
    wrong(lambda: F.inflation(country="Asia"), "It is a region", 'countries="East Asia and Pacific"')
    wrong(lambda: F.short_run_output_and_inflation("japn"), "Did you mean 'Japan'?")
    assert "euro area" in suggest("EU", ["Euro area"])


def test_groups_need_no_list_of_countries():
    f = F.income_per_person(by="region", start=1990)
    assert f.path.shape[1] >= 5 and f.data.equals(F.income_per_person("all", by="region", start=1990).data)
    assert F.labor_share(by="income", year=2010).data.shape[0] == 4


# The door -----------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("name", F.__all__)
def test_every_function_keeps_its_name_its_arguments_and_its_help(name):
    f = getattr(F, name)
    assert f.__name__ == f.__qualname__ == name and f.__module__ == "pymacro102.facts"
    assert pickle.loads(pickle.dumps(f)) is f
    known = inspect.signature(f).parameters
    told = inspect.getdoc(f)
    for i in ("countries", "country", "start", "year", "by"):
        assert (i not in known) or re.search(rf"^(\w+, )*{i}(, \w+)*: ", told, re.M), f"{name}: {i}"
    assert len(re.findall(r"^year: ", told, re.M)) <= 1


@pytest.mark.parametrize("name", F.__all__)
def test_every_example_of_the_help_works(name):
    calls = [i for i in inspect.getdoc(getattr(F, name)).splitlines() if i.startswith("pm.facts.")]
    assert calls
    for i in calls:
        assert eval(i)._repr_html_()


def test_wrong_calls_get_a_sentence():
    wrong(lambda: F.inflation("Bolivia", "Japan"), "square brackets", "['Bolivia', 'Japan']", kind=TypeError)
    wrong(lambda: F.inflation("Bolivia", 1990), "start=1990", kind=TypeError)
    wrong(lambda: F.inflation(years=1990), "no argument 'years'", "Did you mean 'year'?", kind=TypeError)
    wrong(lambda: F.growth_and_income(by="region"), "no argument 'by'", kind=TypeError)
    wrong(lambda: F.inflation("Bolivia", countries="Japan"), "only once", kind=TypeError)


def test_a_topic_that_does_not_exist():
    wrong(lambda: F.inflations, "Try pm.facts.inflation().", kind=AttributeError)
    wrong(lambda: F.gdp, "pm.facts.real_output()", "income_per_person()", kind=AttributeError)
    wrong(lambda: F.growth, "growth_and_income()", kind=AttributeError)
    wrong(lambda: F.xyz, "There is no topic", kind=AttributeError)
    assert not hasattr(F, "__path_of_nothing__")


def test_advice_has_only_arguments_of_the_function():
    assert "year=" not in wrong(lambda: F.growth_and_income(start=2020, end=2010), "needs to be earlier")
    assert "year=" in wrong(lambda: F.inflation(start=2020, end=2010), "For one year, write year=2010")


def test_save_says_what_to_save(tmp_path):
    wrong(lambda: pm.save(F.inflation(), tmp_path / "a.png"), ".plot()")
    wrong(lambda: pm.save(F.inflation(), tmp_path / "a.csv"), ".data.to_csv(")
    assert pm.save(F.inflation(), tmp_path / "a.html").exists()


# Measures from different sources ------------------------------------------------------------------------------


@pytest.mark.parametrize("call", ["interest_rate_spreads(measure=['companies', 'banks'])", "inflation(measure=['consumer prices', 'GDP deflator'])", "share_prices(measure=['S&P 500', 'all shares'])", "house_prices(measure=['Case-Shiller', 'BIS'])"])
def test_two_sources_need_two_graphs(call):
    wrong(lambda: eval(f"F.{call}"), "come from different sources", "Choose one measure")


def test_too_many_lines():
    names = ["copper", "tin", "zinc", "lead", "coal", "gold", "silver", "coffee", "tea", "cotton", "wheat"]
    wrong(lambda: F.commodity_prices(names, form="index"), "at most 10 measures")
    assert F.commodity_prices(names[:10], form="index").plot().page()
    assert F.commodity_prices(["copper", "copper"], form="index").path.shape[1] == 1


def test_a_long_list_of_measures_is_cut():
    text = wrong(lambda: F.investment_by_type(["Japan", "Germany"]), "For one country", "For 2 countries, choose one of them")
    assert " together" not in text.replace("all parts together", "")


# Words of an answer -------------------------------------------------------------------------------------------


def test_small_letters_inside_a_sentence():
    assert [small_start(i) for i in ("GDP and people", "Exports", "M1", "S&P 500", "U.S. shares")] == ["GDP and people", "exports", "M1", "S&P 500", "U.S. shares"]
    assert F.output_and_population("Bolivia", form="growth").title.startswith("Growth of GDP,")
    assert "gDP" not in F.output_and_population(["Bolivia", "Peru"], year=2000, form="growth").text


def test_a_variable_has_its_article():
    assert [named(i) for i in ("trade balance", "health spending", "exports", "the wage premium", "income per person", "real GDP", "core inflation")] == ["the trade balance", "health spending", "exports", "the wage premium", "income per person", "real GDP", "core inflation"]
    assert F.policy_interest_rate(form="change").title.startswith("Change of the policy interest rate")


def test_the_largest_and_the_smallest():
    f = F.labor_share("OECD", year=2019)
    s = f.data.iloc[:, 0]
    text = f"In 2019, {the(s.idxmax())} has the largest number, {f._number(s.max())}, and {the(s.idxmin())} the smallest, {f._number(s.min())}."
    assert text in f.text and "the one of" not in f.text


def test_points_and_percent():
    f = F.interest_rate_spreads(measure="companies")
    assert " points" in f.text and " percent" not in f.text.split("Gray")[0]
    g = Lines.__new__(Lines)
    g.form, g.what = "level", What("a", "a", "percentage points", ())
    assert [g._number(v) for v in (1, -1, 2)] == ["1 point", "−1 point", "2 points"]


def test_small_numbers_are_not_zero():
    assert [fine(v) for v in (0, 0.04, -0.004, 0.00001, 12.34, 0.5)] == ["0", "0.04", "−0.004", "almost 0", "12.3", "0.5"]
    text = F.real_exchange_rate("all", by="income", form="change").text
    assert "number, 0," not in text and "smallest, 0." not in text


def test_an_index_names_its_years():
    f = F.output_and_population("Bolivia")
    assert re.search(r"GDP: from 100 in \d{4} to [\d,.]+ in \d{4}\.", f.text)
    assert "with 2012 = 100" in F.price_level().text and "2012 = 100" in F.price_level()._axis_name
    assert [short_unit(i) for i in ("index, 2012 = 100", "US dollars of 2022, international prices", "index, average of 2015 = 100")] == ["2012 = 100", "US dollars of 2022", "average of 2015 = 100"]


def test_a_yearly_rate_is_said():
    assert "at a yearly rate" in F.real_output().text and "at a yearly rate" in F.household_income_and_consumption().text
    assert "at a yearly rate" not in F.real_output(form="growth").text and "at a yearly rate" not in F.real_output("Bolivia").text


def test_measures_with_the_same_first_words():
    assert together(["real price of copper", "real price of tin", "real price of coal"]) == "real price of copper, tin, and coal"
    assert together(["exports", "imports"]) == "exports and imports"
    assert F.commodity_prices(["copper", "tin"]).title.startswith("Real prices of copper and tin")
    assert F.money_growth(measure=["M1", "M2"]).title == "Money growth in the United States: M1 and M2"


def test_forecasts_keep_the_name_of_one_measure():
    f = F.unemployment_forecasts(measure="forecast without the program")
    assert f.title.endswith("forecast without the program") and "Forecast without the program: from" in f.text and list(f.data) == ["Forecast without the program"]
    wrong(lambda: f.table("misses"), "needs both")
    assert F.unemployment_forecasts().table("misses") and "2010 Q4" in F.unemployment_forecasts().text and "2010-10" not in F.unemployment_forecasts().text
    turned = F.job_forecasts(measure=["forecast of 2008 Q3", "what happened"])
    assert list(turned.data)[0] == "What happened" and turned.table("misses")


# Years and periods --------------------------------------------------------------------------------------------


def test_growth_and_change_of_single_years_are_from_the_year_before():
    f = F.inflation(["Bolivia", "Japan"], year=[2000, 2010], form="change")
    every = F.inflation(["Bolivia", "Japan"]).data
    assert f.data.loc["Bolivia", "2010"] == pytest.approx(every.Bolivia[2010] - every.Bolivia[2009])
    assert "the change from the year before" in f.text and "year=(2000, 2010)" in f.text
    g = F.inflation(["Bolivia", "Japan"], year=(2000, 2010), form="change")
    assert g.data.loc["Bolivia"].iloc[0] == pytest.approx(every.Bolivia[2010] - every.Bolivia[2000]) and "From 2000 to 2010" in g.text and "year before" not in g.text


def test_a_period_is_an_average():
    assert "In the average of 2003 to 2007, " in F.current_account("G7", year=(2003, 2007)).text


def test_decades_are_averages_and_short_ones_are_named():
    f = F.employment_rate(["Bolivia", "Japan"], by="decade")
    assert "Each number is the average of ten years." in f.text and "the 1990s (1991 to 1999)" in f.text
    g = F.income_per_person("Bolivia", by="decade", start=1950)
    assert "The 2020s are left out" in g.text and 2020 not in g.data.index
    one = F.employment_rate("Bolivia", by="decade", start=2000, end=2009)
    assert "in the 2000s" in one.text and "in 2000." not in one.text
    by_type = F.government_spending_by_type(by="decade").text
    assert by_type.count("the 1950s to the 2050s") == 1


def test_an_average_beside_another_average():
    wrong(lambda: F.income_per_person("Bolivia", average=10, by="decade"), "Leave out average=")
    wrong(lambda: F.income_per_person("Bolivia", average=10, year=(1990, 2000)), "Leave out average=")
    f = F.income_per_person("Bolivia", average=10, form="index", start=1960)
    levels = F.income_per_person("Bolivia").data.Bolivia.rolling(10).mean()
    assert f.data.Bolivia[1960] == pytest.approx(100) and f.data.Bolivia[2000] == pytest.approx(100 * levels[2000] / levels[1960])


def test_an_index_begins_when_all_countries_have_data():
    f = F.income_per_person(["Bolivia", "Japan", "United States"], form="index")
    assert (f.data.loc[1890] == 100).all() and "The index is 100 in 1890, the first year with data for all of them." in f.text
    assert f.unit == "1890 = 100" and f.data.Japan[1870] < 100


def test_months_become_years_for_many_countries():
    assert "yearly averages, because there are more than 8 countries" in F.unemployment_rate("OECD", start=2000).text
    wrong(lambda: F.unemployment_rate("OECD", start="2008-06"), "Write start=2008")
    assert "average of its months" in F.unemployment_rate(["Japan", "Germany"], year=2009).text


def test_the_quarter_of_the_first_month_is_there():
    assert F.real_output(start="2008-06").data.index[0] == pd.Timestamp("2008-04-01")


def test_a_start_before_the_data_is_told():
    assert "These data begin in January 2015." in F.inflation("Bolivia", start="2008-06").text
    assert "These data begin in January 1990." in F.money_growth(start=1960).text
    assert "These data end in" in F.employment_rate("Bolivia", end=2040).text
    assert "These data" not in F.inflation("Bolivia", start=1990).text


def test_a_few_years_that_hide_all_others():
    text = F.inflation("Bolivia").text
    start = int(re.search(r"The number of 1985 hides the other years\. Try start=(\d{4})\.", text)[1])
    assert start > 1985 and "hides" not in F.inflation("Bolivia", start=start).text
    assert "The number of Bolivia in 1985" in F.inflation(["Bolivia", "Japan"]).text
    assert 'Try form="log".' in F.currency_value("Argentina").text and "hide" not in F.currency_value("Argentina", form="log").text
    assert "hide" not in F.inflation().text


def test_an_index_in_its_own_base_year():
    wrong(lambda: F.price_level(["Bolivia", "Japan"], year=2012), "because this is its base")


def test_groups_name_their_countries():
    f = F.inflation("all", by="region", start=1990)
    assert "Countries in each group: " in f.text and all(str(n) in f.text for n in f.count.values())
    assert "Countries in each group" not in f._front and "Countries in each group" in f.plot()._picture.source  # below the graph, because a phone has little room
    assert "Which group" in F.labor_share(by="income", year=2010).story
    assert "Too few countries with data: North America." in F.number_of_jobs("all", by="region", measure="manufacturing share").text


def test_one_year_needs_no_almost_all_years():
    assert "almost all of these years" not in F.labor_share("all", by="income", year=2019).text


# Questions ----------------------------------------------------------------------------------------------------


def lines(**more) -> Lines:
    what = What("inflation", "inflation", "percent a year", INFLATION.files)
    typed = {"countries": None, "country": None, "start": None, "end": None, "year": None, "form": "level", "by": None, "data": None} | more.pop("typed", {})
    return Lines("inflation", typed, what, ["United States"], **more)


def test_the_question_fits_the_graph():
    assert lines(story="When?", story_year="Which countries?").story == "When?"
    assert lines(story="When?", story_year="Which countries?", typed={"countries": "OECD", "year": 2000}).story == "Which countries?"
    assert lines(story="When?", typed={"countries": "OECD", "year": 2000}).story == LARGEST
    assert 'form="log"' in F.income_per_person("Bolivia").story
    assert 'form="log"' not in F.income_per_person("Bolivia", form="growth").story
    assert "a straight line is constant growth" in F.income_per_person("Bolivia", form="log").story.lower() and 'form="log"' not in F.income_per_person("Bolivia", form="log").story


def test_the_question_for_points():
    years, countries = F.short_run_output_and_inflation("Bolivia"), F.short_run_output_and_inflation("OECD", year=2009)
    assert "years" in years.story and countries.story.startswith("Which countries lie far")
    assert "story_year" in inspect.signature(Points.__init__).parameters
    assert F.productivity_and_income("Bolivia").story.startswith("Which years")


# Tables -------------------------------------------------------------------------------------------------------


def test_a_table_of_months_has_the_same_month_of_each_year():
    t = F.inflation(start="2015-03").table()
    assert [i[5:] for i in t._rows.index[:-1]] == ["03"] * (len(t._rows) - 1) and "one month of each year" in repr(t)
    q = F.real_output().table()
    assert {i[5:] for i in q._rows.index[:-1]} == {"Q1"}
    assert len(F.inflation(start="2020-01").table(every=1)._rows) == len(F.inflation(start="2020-01").data)


def test_comparisons_have_names_and_units():
    a, b = F.growth_and_income("OECD"), F.growth_and_income("Latin America")
    t = a.compare(b)
    assert t.data["OECD"]["slope"] == pytest.approx(1e4 * a.fit.slope, rel=1e-3) and "$10,000 higher" in repr(t)
    assert list(F.inflation("Bolivia").compare(F.inflation("Bolivia", start=1990)).data)[0].endswith("(all years)")
    assert "as in the book" in " ".join(F.inflation().compare(F.inflation("Japan")).data) and "countries=" not in repr(F.inflation().compare(F.inflation("Japan")))
    assert "as in the book" not in repr(F.inflation(start=1980).compare(F.inflation("Japan", start=1980)))


def test_tables_of_points_have_words_and_units():
    f = F.growth_and_income()
    for name in ("outliers", "points"):
        t = f.table(name)
        assert "standard errors" in t.data and not [c for c in t.data if "_" in c] and "percent a year" in repr(t) and "US dollars" in repr(t)
    line = f.table("line").data
    assert line.value["slope"] == pytest.approx(1e4 * f.fit.slope) and "$10,000 more" in line.meaning["slope"]


def test_the_weight_of_one_point_has_the_unit_of_the_slope():
    f = F.growth_and_income("OECD")
    now = re.search(r"on average ([\d.]+) points higher", f.text)[1]
    assert re.search(rf"this difference would be [−\d.]+ points and not {now} points", f.text)


# A table of the student ---------------------------------------------------------------------------------------


def test_own_numbers_have_no_unit_that_nobody_typed():
    mine = {"year": list(range(2000, 2012)), "x": [100 * 1.03**k for k in range(12)]}
    for name in ("real_output", "income_per_person", "number_of_jobs"):
        f = getattr(F, name)(data=mine)
        assert not re.search(r"\$|million|billion|trillion|yearly rate", f.text) and "the unit of your table" in f._axis_name.lower() + f.unit
    assert "= 100" not in F.price_level(data=mine).text and of_own(What("a", "a", "percent", ())).unit == "percent"
    assert "percent" in F.inflation(data=mine).text


# Graphs -------------------------------------------------------------------------------------------------------


def test_many_countries_with_two_measures_or_two_years_show_both():
    f = F.exports_and_imports("OECD", year=2010)
    assert len(traces(f)) == 3 and {t["name"] for t in traces(f)[:2]} == {"Exports", "Imports"} and "imports" in json.dumps(f.plot().page())
    g = F.bank_lending("all", year=[2000, 2010])
    assert [t["name"] for t in traces(g)[:2]] == ["2000", "2010"] and g.plot(country="Bolivia").page()


def test_a_country_without_one_measure_breaks_nothing():
    f = F.debt_and_budget_balance("all", year=2010)
    assert f.data.isna().any().any() and f.plot().page()


def test_a_ratio_scale_has_points_and_no_bars():
    f = F.income_per_person("all", year=2022, form="log")
    assert {t["type"] for t in traces(f)} == {"scatter"} and "ratio scale" in f.plot()._picture.layout["yaxis"]["title"]["text"]
    few = F.income_per_person(["Bolivia", "Japan"], year=2020, form="log")
    assert traces(few)[0]["y"] == pytest.approx(list(np.log2(few.data.iloc[:, 0])), rel=1e-3)


def test_every_name_below_the_bars():
    axis = F.current_account("euro area", year=(2003, 2007)).plot()._picture.layout["xaxis"]
    assert axis["dtick"] == 1 and axis["tickangle"] == -90


def test_names_of_points_do_not_overlap():
    x, y = np.array([0.0, 5.0, 5.05, 10.0]), np.array([0.0, 5.0, 5.05, 10.0])
    places = _places_of(["North Macedonia", "Russia"], [1, 2], x, y)
    assert places["North Macedonia"] != places["Russia"]
    close = np.array([0.0, 10.0, *(5 + np.arange(9) / 1e3)])
    assert len(_places_of([f"Country {i}" for i in range(9)], list(range(2, 11)), close, close)) < 9  # and not one name on the other


def test_an_axis_fits_beside_the_graph():
    for f in (F.predicted_and_actual_income(), F.growth_and_income(), F.pandemic_deaths_and_lost_output(), F.short_run_output_and_unemployment()):
        assert len(f.x.axis) <= 84 and max(map(len, f.plot()._picture.layout["yaxis"]["title"]["text"].split("<br>"))) <= 52
    assert F.predicted_and_actual_income().y.axis.count("(") == F.predicted_and_actual_income().y.axis.count(")")


def test_a_list_with_one_country_is_no_list():
    alone = F.short_run_output_and_inflation(start=1990)
    assert len(alone.every) == 1 and not alone.plot()._picture.places
    assert F.productivity_and_income("Bolivia").plot()._picture.places


def test_no_common_file_names_an_argument_that_is_gone():
    assert _ask.FITS["rate"] == ("level", "change")
