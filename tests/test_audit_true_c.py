"""The points that an independent reader found in the functions for data analysis. Each test has the call of the report."""

import csv
import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import pymacro102 as pm
from pymacro102._groups import group_names, groups, members
from pymacro102._regression import least_squares

FILES = Path(pm.__file__).parent / "datasets"


def raw(file: str, column: str) -> dict[str, dict[int, float]]:
    """A column of a file, read with plain Python."""
    found: dict[str, dict[int, float]] = {}
    with (FILES / f"{file}.csv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r[column]:
                found.setdefault(r["country"], {})[int(r["year"])] = float(r[column])
    return found


def slope(x: list[float], y: list[float]) -> float:
    a, b = sum(x) / len(x), sum(y) / len(y)
    return sum((i - a) * (j - b) for i, j in zip(x, y, strict=True)) / sum((i - a) ** 2 for i in x)


# 1, 4, 6, and 10: the profile ---------------------------------------------------------------------------------


def test_each_country_has_its_own_verb():
    assert "fell by 4.1 percent a year, and in the United States it grew by 1.2 percent" in pm.country_profile("Venezuela").text
    assert "grew by 2.1 percent a year, and in Haiti it fell by 0.2 percent" in pm.country_profile("Bolivia", compare_with="Haiti").text
    assert "and in the United States it also grew by" in pm.country_profile("Bolivia").text


def test_broken_prices_are_no_fact():
    home, beside = pm.country_profile("Venezuela"), pm.country_profile("Bolivia", compare_with="Venezuela")
    for study in (home, beside):
        assert "GDP per person of Venezuela is left out, because hyperinflation" in study.text and "$159" not in study.text and "6,059" not in study.text
    assert "income" not in home.graphs and home.plot().title and "GDP per person" not in home.table().data.index
    assert "In 2023, GDP per person in Bolivia was $9,640." in beside.text and beside.plot("income")


def test_a_country_without_data_beside_it_takes_nothing_away():
    alone, beside = (pm.country_profile("Bolivia", compare_with=i) for i in (None, "Kosovo"))
    row = "growth of GDP per person"
    assert "real GDP per person grew by 2.1 percent a year." in beside.text
    assert beside.table("average").data.loc[row, "Bolivia"] == alone.table("average").data.loc[row, "Bolivia"] == 2.1


def test_the_note_names_only_rows_that_exist():
    assert pm.country_profile("Kosovo").table("average")._note.startswith("The rows are simple averages")
    assert pm.country_profile("Bolivia").table("average")._note.startswith("The first two rows are constant yearly rates")


# 2 and 3: which countries -------------------------------------------------------------------------------------


@pytest.mark.parametrize("x, y, count, line", [("revenue", "spending", 147, 0.982), ("government", "consumption", 139, -0.57), ("exports", "imports", 141, 0.752)])
def test_small_countries_and_the_euro_area_are_no_points(x, y, count, line):
    found = pm.relationship(x, y)
    names = set(found.points.index)
    assert len(names) == count and found.fit.slope == pytest.approx(line, abs=0.006)
    assert not names & {"Nauru", "Tuvalu", "Palau", "San Marino", "Euro area", "Venezuela"} and {"Afghanistan", "Libya"} & names
    big = raw("penn", "population")
    for i in names:
        assert i not in big or big[i][max(big[i])] >= 1, i


def test_a_table_of_the_student_loses_no_country():
    own = {"country": ["Iceland", "Luxembourg", "Malta", "Peru", "Chile", "Japan", "Kenya", "Ghana"], "a": [1, 2, 3, 4, 5, 6, 7, 9], "b": [2, 1, 4, 3, 6, 5, 8, 8]}
    assert pm.relationship("a", "b", data=own).text.startswith("8 countries.")
    found = pm.relationship("a", "gdp_per_person", data=own | {"country": ["Iceland", "Atlantis", "Boliva", *own["country"][3:]]}, log="y")
    assert len(found.points) == 6 and "Without data: Atlantis and Boliva. The library does not know 'Atlantis' and 'Boliva'. Did you mean 'Bolivia'?" in found.text


def test_averages_take_the_same_years():
    """Money growth and inflation, 2000 to 2023, recalculated with plain Python."""
    money, prices, people = raw("world_bank", "money_growth"), raw("world_bank", "inflation"), raw("penn", "population")
    points = {}
    for i in money:
        years = [y for y in range(2000, 2024) if y in money[i] and y in prices.get(i, {})]
        if len(years) >= 0.9 * 24 and i in people and people[i][2023] >= 1 and i != "Venezuela":
            points[i] = [sum(of[i][y] for y in years) / len(years) for of in (money, prices)]
    found = pm.relationship("money_growth", "inflation", start=2000, end=2023)
    assert {i for i in found.points.index if i in people} == set(points)
    for i, both in points.items():
        assert found.points.loc[i].tolist() == pytest.approx(both), i
    if set(found.points.index) == set(points):
        assert found.fit.slope == pytest.approx(slope(*map(list, zip(*points.values(), strict=True))))
    assert "at least 22 of the 24 years, and both averages of a country use the same years" in found.table()._note


# 5 and 7: what the line cannot say ----------------------------------------------------------------------------


def test_the_warning_about_time_has_no_hole():
    both = pm.relationship("growth of population", "growth of human_capital", country="Brazil").text
    assert "Compare  instead" not in both and "Both are growth rates or changes already" in both
    assert 'Compare "growth of population" and "growth of real_gdp" instead.' in pm.relationship("population", "real_gdp", country="Bolivia").text


@pytest.mark.parametrize("points", [{"country": list("abcdef")}, {"year": range(2000, 2006)}])
def test_one_point_that_decides_alone(points):
    found = pm.relationship("x", "y", data=points | {"x": [0, 0, 0, 0, 0, 1], "y": [2, 4, 6, 8, 10, 12.5]})
    assert found.fit.slope == pytest.approx(6.5) and found.fit.alone == 5 and math.isnan(found.fit.error) and math.isnan(found.fit.without[5])
    assert "rests on one point alone" in found.text and "interval" not in found.text and "nan" not in found.text + repr(found.table())
    for name in found.graphs:
        graph = found.plot(name)
        assert "nan" not in graph.text.lower() and "NaN" not in graph.figure.to_json()
    assert not {"standard error", "without one"} & set(found.table().data.index)


def test_neighbors_are_the_year_before():
    years = [2000, 2001, 2002, 2005, 2006, 2010, 2011]
    y = [1.0, 2.0, 2.5, 7.0, 6.0, 11.0, 9.0]
    fit = least_squares(years, y, years)
    miss = fit.miss
    pairs = [(0, 1), (1, 2), (3, 4), (5, 6)]
    assert fit.memory == pytest.approx(sum(miss[a] * miss[b] for a, b in pairs) / sum(miss**2))


def test_only_a_perfect_line_gets_100_percent():
    x = np.arange(1, 9)
    almost = pm.relationship("a", "b", data={"country": list("abcdefgh"), "a": x, "b": 2 * x + np.array([0.01, -0.02, 0.01, 0, 0, 0.01, -0.02, 0.01])})
    assert "describes more than 99 percent" in almost.text and "R² is more than 0.99." in almost.plot().text
    assert "describes 100 percent" in pm.relationship("a", "b", data={"country": list("abcdefgh"), "a": x, "b": 2 * x}).text


# 8 and 9: numbers that cannot be right ------------------------------------------------------------------------


@pytest.mark.parametrize("column, values", [("real_gdp", [100 - 6 * i for i in range(20)]), ("real_gdp", [0] + [100] * 19), ("growth", [2] * 19 + [-100])])
def test_real_gdp_is_above_zero(column, values):
    with pytest.raises(ValueError, match=f"The column {column} (of your table )?has .*(Correct this number|above zero)"):
        pm.business_cycle("X", data={"year": range(2000, 2020), column: values})


def test_tables_with_holes_and_wrong_units():
    one = pm.country_profile("X", compare_with=None, data={"year": [2020], "growth": [2]})
    with pytest.raises(ValueError, match="only one year"):
        one.plot()
    names = ["Iceland", "Malta", "Peru", "Chile", "Japan"]
    with pytest.raises(ValueError, match="Row 2 of your table has no country"):
        pm.relationship("a", "b", data={"country": ["Iceland", None, "Peru", "Chile", "Japan"], "a": range(5), "b": [2, 1, 4, 3, 6]})
    with pytest.raises(ValueError, match="write 25 for a quarter"):
        pm.relationship("investment_rate", "b", data={"country": names, "investment_rate": [0.1, 0.2, 0.3, 0.4, 0.5], "b": range(5)})
    with pytest.raises(ValueError, match="without an end"):
        pm.relationship("a", "b", data={"country": names, "a": [1, 2, 3, 4, math.inf], "b": range(5)})
    text = pm.relationship("unemployment", "b", data={"country": names, "unemployment": [0.1, 0.2, 0.3, 0.4, 0.5], "b": ["2", "1", "4", "3", "6"]}).text
    assert "Check the unit: all your numbers of unemployment are below 1." in text
    assert "Check the unit" in pm.country_profile("X", compare_with=None, data={"year": [2020, 2021, 2022], "growth": [0.02, 0.03, 0.01]}).text
    assert "Check the unit" in pm.business_cycle("X", data={"year": range(2000, 2020), "growth": [0.02, 0.03] * 10}).text


# 10: names and labels -----------------------------------------------------------------------------------------


@pytest.mark.parametrize("name", ["EU", "European Union"])
def test_the_european_union_is_not_the_euro_area(name):
    with pytest.raises(ValueError, match="a smaller group than the European Union"):
        pm.country_profile(name)


def test_the_list_of_variables_names_every_source():
    listed = pd.DataFrame(pm.data("variables")).set_index("variable").source
    assert "for the United States: U.S. Bureau of Labor Statistics" in listed["unemployment"] and "Congressional Budget Office" in listed["output_gap"] and "for Bolivia: Banco Central" in listed["base_money"]
    assert "217 countries and the euro area" in pm.data().loc["countries", "what it holds"] and pm.data("countries").country.nunique() == 218


def test_a_study_names_what_it_has():
    study = pm.country_profile("Bolivia")
    with pytest.raises(AttributeError, match=r"Without brackets, it has \.data, \.text, \.graphs, and \.tables"):
        study.simulate()
    with pytest.raises(AttributeError, match="Did you mean 'text'"):
        study.txt  # noqa: B018


def test_words_on_the_axes():
    growth = pm.data("growth")
    graph = growth[growth.country.isin(["Japan", "Bolivia"])].plot("gdp_per_person")
    assert graph.title == "GDP per person" and graph.figure.layout.yaxis.title.text == "GDP per person (US dollars of 2021)"
    whole = pm.data("countries")
    assert whole[whole.country == "Japan"].plot("gdp_per_person").figure.layout.yaxis.title.text == "GDP per person (US dollars of 2021)"
    assert pm.relationship("investment_rate", "gdp_per_person", year=2019, log="y").plot("misses").figure.layout.yaxis.title.text == "Compared with the line (ratio scale)"


# Groups of countries, and one country among them --------------------------------------------------------------


def test_the_groups():
    g = groups()
    assert len(g) == 217 and set(g.country) == set(pm.data("countries").country) - {"Euro area"}
    assert set(g[g.oecd].country) == set(pd.DataFrame(pm.data("oecd")).country)
    sizes = {i: len(members(i)[0]) for i in group_names()}
    assert (sizes["all"], sizes["G7"], sizes["G20"], sizes["euro area"]) == (217, 7, 19, 21)
    assert sum(sizes[i] for i in ("high income", "upper middle income", "lower middle income", "low income")) == 217 == sum(sizes[i] for i in g.region.unique())
    assert members("sub-saharan africa") == members("Sub-Saharan Africa") and members("Bolivia") is None and members("EU") is None


def test_one_country_among_others():
    found = pm.relationship("money_growth", "inflation", start=2000, countries="Latin America and Caribbean", country="Bolivia")
    assert not found.over_time and found.group == "countries in Latin America and Caribbean" and "In Bolivia, the growth rate of broad money was" in found.text
    assert "Bolivia" in found.plot().text and "Peru" in found.plot(country="Peru").text and "Venezuela" not in found.points.index
    guest = pm.relationship("growth", "debt", countries="OECD", country="Bolivia", year=2019)
    assert guest.text.startswith("38 members of the OECD, and Bolivia, 2019.") and len(guest.points) == 39
    alone = pm.relationship("growth", "debt", country="Bolivia")
    assert alone.over_time and "years" in alone.text.split(".")[0]
    everyone = pm.relationship("growth", "debt", countries="all", year=2019)
    assert "Tuvalu" in everyone.points.index and "Euro area" not in everyone.points.index
    mixed = pm.relationship("growth", "debt", countries=["G7", "Bolivia"], year=2019)
    assert set(mixed.points.index) == {*members("G7")[0], "Bolivia"}


@pytest.mark.parametrize("call, told", [
    ({"countries": "Sout Asia"}, "Did you mean 'South Asia'"), ({"countries": "Bolivia"}, "write country='Bolivia'. The groups are: all, OECD"),
    ({"countries": "low income", "country": "Venezuela", "year": 2019}, "no complete numbers of Venezuela"),
    ({"countries": ["Bolivia", "Venezuela", "Peru", "Chile"], "year": 2019}, "no numbers for Venezuela"),
])  # fmt: skip
def test_a_wrong_group_gets_help(call, told):
    with pytest.raises(ValueError, match=told):
        pm.relationship("growth", "debt", **call)
