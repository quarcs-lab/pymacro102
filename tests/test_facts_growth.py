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
