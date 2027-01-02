"""Income, growth, and productivity: numbers that a second calculation gives too, from the files as they are."""

import math
import os
from pathlib import Path

import numpy as np
import pytest

import pymacro102 as pm
from pymacro102.facts import _files

ROOT = Path(__file__).parents[1]
BOOK = Path(os.environ.get("MACRO102_DATA", ROOT.parent / "quarcs-lab" / "macro102-site" / "data"))
if BOOK.exists():
    _files.FOLDER = BOOK.resolve().as_uri() + "/"
f = pm.facts


def wide(path: str, column: str, countries: str = "iso3"):
    return _files.raw(path).pivot(index="year", columns=countries, values=column)


def test_japan_compared_with_the_united_states():
    w = wide("ch03/maddison_world.csv", "gdppc")
    mine = f.income_per_person("Japan", start=1950, form="relative").data["Japan"]
    assert mine[1950] == pytest.approx(100 * w.JPN[1950] / w.USA[1950])
    assert round(mine[1950]) == 20 and round(mine.max()) == 85 and mine.idxmax() == 1991


def test_the_line_of_two_percent_is_the_one_of_the_book():
    book = _files.raw("ch03/fig3-5.csv", kept=False).set_index("year").line_2pct
    made = f.income_per_person("United States", form="log").beside["growth of 2 percent a year"]
    assert np.allclose(made, book, rtol=0.001)


def test_the_file_fits_the_countries_and_the_first_year():
    assert "through FRED" in f.income_per_person("United States").source
    assert "Maddison (2010)" not in f.income_per_person(["Japan", "China"], start=1900).source
    assert "Maddison (2010)" in f.income_per_person(["Japan", "China"], start=1).source
    assert f.income_per_person(["Italy", "Egypt"], start=1).start == 1


def test_growth_over_ten_years():
    s = _files.raw("ch03/fig3-2.csv").set_index("year").gdppc
    mine = f.income_per_person("United States", start=1960, form="growth", average=10).data["United States"]
    assert mine[2019] == pytest.approx(100 * ((s[2019] / s[2009]) ** 0.1 - 1))
    assert mine.index[0] == 1960


def test_growth_and_income_of_bolivia():
    w = wide("ch03/pwt_income.csv", "gdp_pc")
    d = f.growth_and_income("Latin America and Caribbean", start=1990, end=2010, income="first year").data.loc["Bolivia"]
    assert d.income == w.BOL[1990]
    assert d.growth == pytest.approx(100 * ((w.BOL[2010] / w.BOL[1990]) ** (1 / 20) - 1))
    relative = f.growth_and_income(form="relative").data
    assert relative.income["United States"] == 100
    assert "Venezuela" not in relative.index and len(relative) == 110


@pytest.mark.parametrize(
    ("period", "speed", "low", "high"),
    [("2000 to 2019", 0.3646231, 0.0604801, 0.6874255), ("1960 to 2000", -0.4024024, -0.6572672, -0.1185746)],
)
def test_the_speed_of_convergence(period, speed, low, high):
    """The numbers of statsmodels (OLS, HC1, with the t distribution)."""
    r = f.speed_of_convergence().data.loc[period]
    assert r.countries == 84
    assert [r.speed, r.lower_end, r.upper_end] == pytest.approx([speed, low, high], abs=1e-6)
    if speed > 0:
        assert r.half_life == pytest.approx(100 * math.log(2) / speed, rel=1e-5) and round(r.half_life) == 190


def test_every_period_has_the_same_speed_as_the_regression():
    s = f.speed_of_convergence()
    t = s._every_period.set_index(["first_year", "last_year"]).speed
    assert len(t) == 60 * 59 / 2
    assert t[2000, 2019] == pytest.approx(s.data.speed["2000 to 2019"])
    assert t[1960, 2000] == pytest.approx(s.data.speed["1960 to 2000"])


def test_the_spread_of_incomes():
    logs = np.log(wide("appE/pwt100_convergence.csv", "gdppc", "country"))
    d = f.income_dispersion().data
    assert np.allclose(d.variance, logs.var(axis=1))
    assert d.variance.round(3)[[1960, 2006, 2019]].tolist() == [0.924, 1.927, 1.764]
    assert d.variance.idxmax() == 2006
    assert d.upper_end[2019] == pytest.approx(83 * d.variance[2019] / 59.69175303353, rel=1e-9)  # chi-squared of scipy
    assert d.lower_end[2019] == pytest.approx(83 * d.variance[2019] / 110.0902380749, rel=1e-9)


def test_people_at_each_level_of_income():
    t = _files.raw("ch03/pwt_income.csv")
    t = t[t.in_sample & (t.year == 1960)].sort_values("gdp_pc")
    below = t[t.gdp_pc <= t.gdp_pc[t.iso3 == "BOL"].iloc[0]]
    mine = f.population_by_income(year=1960).data
    assert len(mine) == 111 and mine["share 1960"].max() == pytest.approx(100)
    assert mine.loc["Bolivia", "share 1960"] == pytest.approx(100 * below.pop_millions.sum() / t.pop_millions.sum())


def test_growth_of_gdp_is_the_sum():
    d = f.output_and_population("Bolivia", start=1950, form="growth").data / 100
    assert np.allclose((1 + d["GDP"]), (1 + d["Population"]) * (1 + d["GDP per person"]))
    i = f.output_and_population("Bolivia").data
    assert (i.iloc[0] == 100).all()
    assert np.allclose(i["GDP"].dropna() * 100, (i["Population"] * i["GDP per person"]).dropna())


def test_output_per_worker():
    t = _files.raw("appD/pwt_accounting.csv").set_index(["iso3", "year"])
    d = f.output_per_worker().data
    assert d["China"][2023] == pytest.approx(t.rgdpo["CHN", 2023] / t.emp["CHN", 2023])
    assert 26 < d["China"][2023] / d["China"][1970] < 28 and 11.5 < d["South Korea"][2023] / d["South Korea"][1970] < 12.5


def test_the_prediction_of_the_regression():
    """Bolivia, from the regression with schooling in statsmodels."""
    d = f.predicted_and_actual_income(model="augmented Solow").data
    assert len(d) == 98
    assert d.predicted["Bolivia"] == pytest.approx(3008.3488, rel=1e-6)
    assert d.income["Bolivia"] == pytest.approx(2055)


def test_productivity_of_other_countries():
    w = wide("ch20/tfp_pwt.csv", "rtfpna")
    mine = f.productivity("Bolivia").data["Bolivia"]
    assert mine[2000] == 100 and mine[2019] == pytest.approx(100 * w.BOL[2019] / w.BOL[2000])
    assert list(f.productivity().data) == ["Private business", "Manufacturing"]
    assert list(f.productivity("United States").data) == ["Private business", "Manufacturing"]


@pytest.mark.parametrize(
    ("call", "words"),
    [
        (lambda: f.speed_of_convergence(["Bolivia", "Peru"]), "at least 10 countries"),
        (lambda: f.speed_of_convergence(start=2015), "at least 9 years"),
        (lambda: f.growth_and_income(income="middle"), "first year"),
        (lambda: f.growth_and_income(start=1900), "outside the data"),
        (lambda: f.predicted_and_actual_income(model="Romer"), "augmented Solow"),
        (lambda: f.predicted_and_actual_income(model="Solow", year=2000), "1985"),
        (lambda: f.income_per_person("Bolivia", measure="potential"), "potential income per person for Bolivia"),
        (lambda: f.output_and_population(form="level"), "different units"),
        (lambda: f.income_dispersion(measure="Gini"), "standard deviation"),
        (lambda: f.population_by_income(year=(1990, 2000)), "not a period"),
        (lambda: f.population_by_income(country="Venezuela"), "no complete numbers"),
    ],
)
def test_a_wrong_choice_gets_an_explanation(call, words):
    with pytest.raises(ValueError, match=words):
        call()


def test_a_table_of_the_student():
    own = {"country": [f"Country {i}" for i in range(12) for _ in range(20)], "year": [*range(2000, 2020)] * 12, "income": [1000 * (i + 1) * 1.01 ** (t * (1 + (12 - i) / 12)) for i in range(12) for t in range(20)]}
    assert f.speed_of_convergence(data=own).data.speed.iloc[0] > 0
    assert len(f.growth_and_income(data=own).data) == 12
    assert f.income_dispersion(data=own).data.variance.iloc[-1] < f.income_dispersion(data=own).data.variance.iloc[0]
    assert "Venezuela" not in f.growth_and_income(data=own).text


# Which prices, which countries, and which words -----------------------------------------------------------------


def test_growth_has_national_prices_and_levels_have_international_ones():
    t = _files.raw("appD/pwt_accounting.csv").set_index(["iso3", "year"])
    level, growth = f.output_per_worker("Nigeria"), f.output_per_worker("Nigeria", form="growth", start=1990, by="decade")
    assert level.data["Nigeria"][2019] == pytest.approx(t.rgdpo["NGA", 2019] / t.emp["NGA", 2019])
    w = t.loc["NGA"].rgdpna / t.loc["NGA"].emp
    assert growth.data["Nigeria"][2000] == pytest.approx(100 * ((w[2010] / w[2000]) ** 0.1 - 1))
    assert growth.data["Nigeria"][2000] < 6  # 17 percent with the prices that compare countries
    assert "international prices" in level.text and "national prices" in growth.text
    n, p = wide("ch06/gdp_pc_countries.csv", "gdp_pc"), wide("ch05/pwt_panel.csv", "gdp_pc")
    call = {"countries": ["Bolivia", "Peru"], "measure": "Penn World Table", "start": 1990}
    assert f.income_per_person(**call, form="growth").data["Bolivia"][2000] == pytest.approx(100 * (n.BOL[2000] / n.BOL[1999] - 1))
    assert f.income_per_person(**call, form="index").data["Bolivia"][2019] == pytest.approx(100 * n.BOL[2019] / n.BOL[1990])
    assert f.income_per_person(**call).data["Bolivia"][2019] == p.BOL[2019]
    assert f.income_per_person(**call, form="relative").data["Bolivia"][2019] == pytest.approx(100 * p.BOL[2019] / p.USA[2019])
    assert f.income_per_person(**call).change(form="growth").sources().data.unit.iloc[0].endswith("national prices")


def test_groups_that_a_country_joins_when_it_is_rich_get_a_warning():
    assert "members of today, and countries that stayed poor" in f.speed_of_convergence("OECD").text
    assert "stayed poor" in f.income_dispersion("euro area").text
    assert "stayed poor" in f.growth_and_income("OECD", income="first year").text
    for made in (f.speed_of_convergence(), f.income_dispersion("Sub-Saharan Africa"), f.growth_and_income("OECD"), f.growth_and_income("Latin America and Caribbean", income="first year")):
        assert "stayed poor" not in made.text
    assert "alike at the end by construction" in f.income_dispersion("all", by="income", start=1990).text
    assert "by construction" not in f.income_dispersion("all", by="region", start=1990).text


def test_the_official_numbers_of_the_united_states_have_other_prices():
    for made in (f.income_per_person("United States"), f.output_and_population(measure="output", form="level"), f.income_per_person(measure="potential")):
        assert "corrects for prices in another way" in made.text
    assert "corrects for prices in another way" not in f.income_per_person().text


def test_growth_does_not_act_on_the_income_of_an_earlier_year():
    text = f.growth_and_income(income="first year").text
    assert "can also act on" not in text and "An error in the income of the first year" in text
    assert "can also act on" in f.growth_and_income().text


def test_one_text_has_one_unit_for_the_slope():
    text = f.growth_and_income().text
    assert "0.0000" not in text and "this difference would be" in text


def test_ireland_and_venezuela_get_a_warning_when_they_matter():
    assert "careful with Ireland" in f.income_per_person("all", year=2022, measure="Penn World Table").text  # the largest number, and not in the call
    assert "careful with Ireland" in f.income_per_person(["Ireland", "Japan"], measure="Penn World Table").text
    assert "careful with Ireland" not in f.income_per_person(["Ireland", "Japan"], measure="Penn World Table", end=2010).text
    assert "careful with Ireland" not in f.income_per_person(["Bolivia", "Japan"], measure="Penn World Table").text
    assert "almost three times" in f.income_per_person("Venezuela", measure="Penn World Table").text
    p, n = wide("ch05/pwt_panel.csv", "gdp_pc").VEN, wide("ch06/gdp_pc_countries.csv", "gdp_pc").VEN
    assert 2.7 < p[2012] / p[2003] < 3 and 1.4 < n[2012] / n[2003] < 1.6


def test_a_model_and_its_prediction_have_no_line_of_least_squares():
    made = f.predicted_and_actual_income(model="Solow")
    assert "The model describes 60 percent of the differences" in made.text and "is on average" not in made.text
    t = _files.raw("appF/mrw1992.csv", kept=False)
    t = t[t.non_oil == 1]
    x = np.column_stack([np.ones(len(t)), np.log(t.inv_gdp), np.log(t.pop_growth + 5)])
    y = np.log(t.gdp_85.to_numpy())
    miss = y - x @ np.linalg.lstsq(x, y, rcond=None)[0]
    assert made.fit.r2 == pytest.approx(1 - (miss**2).sum() / ((y - y.mean()) ** 2).sum())
    assert "line" not in made.tables and list(made.data) == ["income", "predicted", "percent_of_prediction"]
    assert "79 percent" in f.predicted_and_actual_income(model="augmented Solow").text
    usual = f.predicted_and_actual_income(country="Bolivia")
    assert "percent of the United States" in usual.text and usual.data.income["United States"] == pytest.approx(100)
    assert f"{(usual.data.income < usual.data.predicted).sum()} of them are poorer than the model predicts" in usual.text
    assert repr(usual.compare(f.predicted_and_actual_income(year=1980)))


def test_the_years_of_one_country_begin_when_the_capital_stock_is_sure():
    made = f.productivity_and_income("Bolivia")
    assert f.productivity_and_income("Bolivia").data.index[0] == 1980
    early = f.productivity_and_income("Bolivia", start=1960)
    assert early.data.index[0] == 1960 and "guess of its first year" in early.text
    assert repr(made.change()) == repr(made) and "start" not in str(f.productivity_and_income("Bolivia").python())


def test_an_index_does_not_compare_the_countries_of_one_year():
    with pytest.raises(ValueError, match=r"year=\[2000, 2023\]"):
        f.productivity("OECD", year=2023)
    assert len(f.productivity("OECD", year=(2000, 2023), form="growth").data) == 38
    assert len(f.productivity("Bolivia", year=2019).data) == 1


def test_very_old_numbers():
    assert "rough estimates" in f.income_per_person("Italy", start=1).text
    assert "rough estimates" not in f.income_per_person("Italy").text
    with pytest.raises(ValueError, match="years in a row"):
        f.income_per_person(["Italy", "Egypt"], start=1, average=10)


def test_an_interval_without_an_upper_end():
    made = f.speed_of_convergence("euro area")
    assert np.isnan(made.data.upper_end.iloc[0])
    assert "or more, with no upper end" in made.text and "to )" not in made.text
    assert "triangle-up" in made.plot()._description() and "triangle-up" not in f.speed_of_convergence().plot()._description()
    assert "no upper end" in made.plot("first years")._description()
    for name in ("growth_and_income", "speed_of_convergence"):
        with pytest.raises(ValueError, match="Choose an earlier start") as told:
            getattr(f, name)(start=2005, end=2005)
        assert "year=" not in str(told.value)


def test_one_name_marks_a_country_in_the_graph_of_people():
    a, b = f.population_by_income("Bolivia"), f.population_by_income(country="Bolivia")
    assert a.text == b.text and len(a.data) == 110


def test_one_name_marks_a_country_and_the_years_of_an_own_table_are_points():
    assert f.predicted_and_actual_income("Bolivia").text == f.predicted_and_actual_income(country="Bolivia").text
    mine = f.predicted_and_actual_income(country="Bolivia", data={"year": range(2000, 2010), "income": range(10, 20), "predicted": range(20, 40, 2)})
    assert mine.over_time and "Income was 50 percent of the prediction in 2000" in mine.text and "years above the dashed line" in mine.plot()._description()


def test_the_number_of_people_has_a_source():
    assert "Maddison database" in f.output_and_population(["Peru", "Bolivia"], measure="population", form="level").text
    with pytest.raises(ValueError, match="ratio scale"):
        f.predicted_and_actual_income(form="index")


def test_the_speed_of_an_own_table_with_only_a_few_years():
    places = [f"P{k}" for k in range(12)]
    income = [2.1, 2.9, 3.8, 5.0, 6.2, 8.1, 9.9, 12.5, 15.0, 19.8, 21.0, 24.0]
    made = pm.facts.speed_of_convergence(data={"country": places * 2, "year": [1990] * 12 + [2020] * 12, "income": [*income, *(3 * v**0.8 for v in income)]})
    assert list(made.data.index) == ["1990 to 2020"] and made.data.speed.iloc[0] > 0
    assert len(made.table("first years").data) == 1 and all(made.plot(g) for g in made.graphs)


def test_the_axis_of_decades_names_only_decades():
    axis = pm.facts.sources_of_growth("Bolivia", by="decade").plot().figure.layout.xaxis
    assert axis.ticktext == ("1990s", "2000s", "2010s")


# What a fresh reading of the pages found ----------------------------------------------------------------------


def test_two_sources_for_the_united_states_only_where_levels_matter():
    said = "A graph with several countries has the ones of the Maddison database"
    assert said in f.income_per_person("United States").text and said in f.income_per_person("United States", form="log", start=1900).text
    assert said in f.output_and_population(measure="income", form="level").text
    for other in (f.income_per_person("United States", start=1960), f.income_per_person("United States", start=1900, form="growth"), f.output_and_population(), f.output_and_population(measure="population", form="level")):
        assert "Maddison" not in other.text
    alone, among = f.income_per_person("United States").data, f.income_per_person(["United States", "Japan"]).data
    assert (round(alone.loc[1900, "United States"]), round(among.loc[1900, "United States"])) == (7756, 10370)  # the two numbers of the sentence


def test_one_percent_of_a_percentage_has_an_example():
    assert "is 1 percent higher, such as 20.2 and not 20 percent," in f.investment_and_income().text
    assert "20.2" not in f.settler_mortality_and_income().text  # deaths are no percentage
