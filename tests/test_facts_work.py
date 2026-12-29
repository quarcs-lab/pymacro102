"""Jobs, wages, and output in the short run: numbers calculated again from the files of the book."""

import os
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import pymacro102 as pm
from pymacro102.facts import _files

ROOT = Path(__file__).parents[1]
BOOK = Path(os.environ.get("MACRO102_DATA", ROOT.parent / "quarcs-lab" / "macro102-site" / "data"))
if BOOK.exists():
    _files.FOLDER = BOOK.resolve().as_uri() + "/"


def raw(path):
    return _files.raw(path, kept=False)


def test_growth_of_monthly_jobs_is_over_twelve_months():
    t = raw("ch10/fig10-7.csv").set_index("date").nonfarm_emp
    mine = pm.facts.number_of_jobs(form="growth").data["United States"]
    assert mine[pd.Timestamp("2020-04-01")] == pytest.approx(100 * (t["2020-04-01"] / t["2019-04-01"] - 1), abs=1e-3)


def test_growth_of_quarterly_output_is_over_four_quarters():
    t = raw("ch12/fig12-14.csv").set_index("date").real_gdp
    mine = pm.facts.real_output(form="growth", start=2016).data["United States"]
    assert mine[pd.Timestamp("2020-04-01")] == pytest.approx(100 * (t["2020-04-01"] / t["2019-04-01"] - 1), abs=1e-3)


def test_jobs_of_bolivia_are_manufacturing_divided_by_its_share():
    t = raw("ch07/manufacturing_countries.csv")
    one = t[(t.country == "Bolivia") & (t.year == 2019)].iloc[0]
    assert pm.facts.number_of_jobs("Bolivia").data["Bolivia"][2019] == pytest.approx(100 * one.manufacturing_millions / one.manufacturing_share)
    assert pm.facts.number_of_jobs("Bolivia", measure="manufacturing").data["Bolivia"][2019] == pytest.approx(one.manufacturing_millions)


def test_a_monthly_series_becomes_an_average_of_the_year():
    t = raw("ch07/fig7-2.csv")
    year = t[t.date.str.startswith("2009")].unemployment_rate.mean()
    assert pm.facts.unemployment_rate(year=2009).data.loc["United States", "2009"] == pytest.approx(year)


def test_the_file_depends_on_the_countries_and_the_first_year():
    f = pm.facts
    assert isinstance(f.unemployment_rate("Germany").data.index[0], pd.Timestamp)  # months
    assert f.unemployment_rate(["Bolivia", "Germany"]).data.index[0] == 1980  # the only file with both has years
    assert "Europe" in f.unemployment_rate(["United States", "Europe"]).data
    assert f.real_output(["Spain"]).data.index[0] == 1970
    assert isinstance(f.real_output(["Spain"], start="2019 Q4").data.index[0], pd.Timestamp)
    assert f.real_output(["Spain"], start="2019 Q4").unit == "2019 Q4 = 100"
    assert "billions of dollars" in f.real_output(["Spain"]).unit


def test_the_largest_misses_of_the_forecasts():
    t = raw("ch13/fig13-18.csv").set_index("date")
    miss = pm.facts.job_forecasts().misses
    gap = (t.spf_2008q3 - t.employment_actual).dropna()
    assert miss.loc["Forecast of 2008 Q3", "difference"] == pytest.approx(gap.max(), abs=0.05)
    assert len(miss) == 9
    c = raw("ch11/fig11-6.csv").set_index("date")
    gap = (c.cbo_high - c.unemployment_rate).dropna()
    assert pm.facts.unemployment_forecasts().misses.loc["Forecast with a large effect of the program", "difference"] == pytest.approx(gap[gap.abs().idxmax()], abs=0.01)
    with pytest.raises(ValueError, match="base of its own"):
        pm.facts.job_forecasts(form="index")


def test_the_wage_premium_of_other_countries():
    t = raw("ch07/college_premium_countries.csv")
    one = t[(t.country == "Chile") & t.relative_earnings.notna()].iloc[-1]
    assert pm.facts.wages_and_education("Chile").data.loc[one.year, "Wage premium of a college degree"] == pytest.approx(one.relative_earnings - 100)
    b = raw("ch07/bolivia.csv").query("series == 'college_premium'").set_index("date").value
    b.index = b.index.astype(int)
    assert pm.facts.wages_and_education("Bolivia", measure="wage premium").data["Bolivia"][2022] == pytest.approx(100 * (np.exp(b[2022] / 100) - 1))


def test_growth_by_income_group():
    t = raw("ch07/fig7-12.csv").query("series == 'g-percentile (PSZ 2018)'")
    f = pm.facts.growth_by_income_group()
    assert list(f.data) == ["1946 to 1980", "1980 to 2014"]
    for year, name in ((1980, "1946 to 1980"), (2014, "1980 to 2014")):
        a = t[(t.year == year) & (t.percentile >= 5) & ((year == 2014) | (t.percentile <= 99))].set_index("percentile").growth_pct
        b = f.data[name].dropna()
        assert len(a) == len(b) and np.allclose(a, b)
    w = raw("ch07/percentile_growth_countries.csv")
    one = w[(w.country == "France") & w.period.str.startswith("1990") & (w.percentile == 50)].growth_pct.iloc[0]
    assert pm.facts.growth_by_income_group("France", year=(1990, 2024)).data.loc[50, "1990 to 2024"] == one
    assert pm.facts.growth_by_income_group(["France", "Bolivia"], start=1980, end=2014).data.shape[1] == 2
    own = pm.facts.growth_by_income_group(data={"percentile": [10, 50, 90], "growth": [1, 2, 3]})
    assert own.data.iloc[:, 0].tolist() == [1, 2, 3]
    with pytest.raises(ValueError, match="1990, 2024"):
        pm.facts.growth_by_income_group("France", year=(1990, 2010))


def test_short_run_output_of_bolivia_and_the_others():
    t = raw("ch14/potential_world.csv").query("country == 'Bolivia' and year == 2020").iloc[0]
    f = pm.facts.short_run_output(["Bolivia", "Japan"]).data
    assert f.loc[2020, "Bolivia"] == pytest.approx(100 * (t.gdp / t.potential_gdp - 1))
    o = raw("ch13/output_gaps_oecd.csv").query("country == 'Japan' and year == 2009").output_gap.iloc[0]
    assert f.loc[2009, "Japan"] == o
    with pytest.raises(ValueError, match="numbers of actual real GDP for Norway"):  # the estimate for Norway is about its mainland alone
        pm.facts.actual_and_potential_output("Norway")


def test_the_two_slopes_of_the_book():
    a = pm.facts.short_run_output_and_inflation()
    b = raw("ch09/fig9-7.csv")
    assert a.fit.slope == pytest.approx(np.polyfit(b.short_run_output, b.d_inflation, 1)[0], abs=0.001)
    c = pm.facts.short_run_output_and_unemployment()
    d = raw("ch09/fig9-8.csv")
    assert c.fit.slope == pytest.approx(np.polyfit(d.short_run_output, d.cyclical_unemployment, 1)[0], abs=0.001)


def test_the_change_of_inflation_of_another_country():
    t = raw("ch13/inflation_annual.csv").query("country == 'Japan'").set_index("year").inflation
    f = pm.facts.short_run_output_and_inflation(country="Japan").data
    assert f.loc[2009, "inflation_change"] == pytest.approx(t[2009] - t[2008])


def test_the_pandemic_until_two_dates():
    t = raw("ch10/fig10-5.csv").set_index("country")
    late = pm.facts.pandemic_deaths_and_lost_output(year=2026)
    assert late.data.loc["Japan", "deaths"] == t.deaths_pm_2026_08_30["Japan"]
    b = pm.facts.pandemic_deaths_and_lost_output(country="Bolivia")
    assert len(b.data) == len(late.data) + 1 and "In Bolivia" in b.text
    with pytest.raises(ValueError, match="2023 or 2026"):
        pm.facts.pandemic_deaths_and_lost_output(year=2020)


def test_one_name_is_one_country_in_a_graph_of_two_variables():
    f = pm.facts
    assert f.short_run_output_and_inflation("Japan").text == f.short_run_output_and_inflation(country="Japan").text


@pytest.mark.parametrize("name", [*pm.facts.work.__all__, *pm.facts.shortrun.__all__])
def test_every_example_of_the_help_works(name):
    lines = [i.strip() for i in getattr(pm.facts, name).__doc__.splitlines() if i.strip().startswith("pm.facts.")]
    assert len(lines) >= 2
    for i in lines:
        f = eval(i, {"pm": pm})
        if hasattr(f, "graphs"):
            assert f.plot().page()
