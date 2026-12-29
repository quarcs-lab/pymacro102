"""Jobs, wages, and output in the short run: numbers calculated again from the files of the book."""

import os
from importlib import import_module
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
    quarter = c.unemployment_rate[::-1].rolling(3).mean()[::-1]  # October to December
    gap = (c.cbo_high - quarter).dropna()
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
    with pytest.raises(ValueError, match="mainland"):  # the estimate for Norway is about its mainland alone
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


# Repeated numbers, sources, and words -------------------------------------------------------------------------------


def test_repeated_numbers_at_both_ends_are_left_out():
    t = raw("ch02/labor_share_world.csv").query("country == 'Bolivia'").set_index("year").labor_share
    mine = pm.facts.labor_share("Bolivia").data["Bolivia"].dropna()
    assert (mine.index[0], mine.index[-1]) == (1970, 2015)
    assert t.loc[:1970].nunique() == 1 and t.loc[2015:].nunique() == 1 and t[1970] != t[1971] and t[2014] != t[2015]
    assert np.allclose(mine, 100 * t.loc[1970:2015])
    assert "repeats one number" in pm.facts.labor_share("Bolivia").text
    many = pm.facts.labor_share("all", by="income")
    assert (many.start, many.end) == (1995, 2019) and sum(many.count.values()) > 60
    assert "end=" not in str(many.python()) and repr(many.change()) == repr(many)


def test_single_years_of_the_top_share_are_points():
    f = pm.facts.top_income_share
    chile, morocco = (f(["Chile", "Morocco"]).data[i].dropna() for i in ("Chile", "Morocco"))
    assert 1979 in chile.index and 2000 in chile.index and not chile.index.isin(range(1980, 2000)).any()
    assert morocco.index[-1] == 1980  # 1981 to 2024 repeat the number of 1980
    assert f("Bolivia").data.index[0] == 2000
    g = f(["Chile", "Morocco"]).plot()._picture.data
    assert any(i["mode"] == "markers" and 1850 in i["x"] for i in g)
    assert not any("lines" in i["mode"] and 1850 in i["x"] for i in g)
    assert "single years" in f(["Chile", "Morocco"]).text and "single years" not in f(["Bolivia", "Chile"], start=2000).text
    assert f("all", by="region").data.shape[1] >= 3


def test_a_forecast_for_a_quarter_is_compared_with_its_three_months():
    c = raw("ch11/fig11-6.csv").set_index("date")
    real = c.unemployment_rate[["2013-10-01", "2013-11-01", "2013-12-01"]].mean()
    miss = pm.facts.unemployment_forecasts(start=2013, end=2014).misses.loc["Forecast without the program"]
    assert miss["for"] == "2013 Q4" and miss["what happened"] == pytest.approx(real, abs=0.001)
    assert miss.difference == pytest.approx(5.5 - real, abs=0.001)
    assert "2010 Q4" in pm.facts.unemployment_forecasts().text and "October 2010" not in pm.facts.unemployment_forecasts().text
    text = pm.facts.job_forecasts().text
    assert "begins one quarter earlier" in text and "revision" in text


def test_the_number_of_jobs_says_where_it_comes_from():
    f = pm.facts.number_of_jobs
    early = f(start=1950)
    assert "another one than for the usual graph" in early.text and "begin in 1960" in early.text
    assert "usual graph" not in f().text and "usual graph" not in f("Germany").text
    with pytest.raises(ValueError, match="changes already"):
        f(measure="monthly change", form="change")
    assert "counts in millions" in f(data={"year": [2000, 2001], "jobs": [5_200_000, 5_300_000]}).text
    assert "counts in millions" not in f(data={"year": [2000, 2001], "jobs": [5.2, 5.3]}).text


def test_notes_about_wages_belong_to_the_graph():
    f = pm.facts.wages_and_education
    assert "premium" not in f("Japan").story and "premium" in f().story and "premium" not in f(["Bolivia", "Chile"], measure="college share").story
    assert "no wage premium" in f("Japan").text and "wage premium compares" not in f("Japan").text
    assert "The share counts" not in f(measure="wage premium").text and "wage premium compares" in f(measure="wage premium").text
    assert "wage premium compares" not in f(measure="college share").text
    assert f(by="decade").data.index.name == "decade" and f(["Bolivia", "Chile"], measure="wage premium", average=2).data.shape[1] == 2


def test_words_of_the_growth_of_income_groups():
    f = pm.facts.growth_by_income_group
    with pytest.raises(ValueError, match="no growth of income for Tuvalu"):
        f("Tuvalu")
    assert "1946" not in f(year=(1980, 2014)).text and "1946" in f().text
    assert "99.999" in repr(f("United States").table()) and "\n100 " not in repr(f("United States").table())


def test_unit_labor_costs_of_one_year_do_not_compare_countries():
    with pytest.raises(ValueError, match="100 in 2020"):
        pm.facts.unit_labor_costs(["Germany", "Japan"], form="level", year=2024)
    assert pm.facts.unit_labor_costs(["Germany", "Japan"], year=[2010, 2024]).data.shape == (2, 2)


@pytest.mark.parametrize("name", [i for part in ("growth", "capital", "work", "households") for i in import_module(f"pymacro102.facts.{part}").__all__])
def test_the_help_names_the_forms_and_the_columns_of_an_own_table(name):
    """Every form in the help works, and every other one gets an answer. The columns are the ones that the function asks for."""
    import inspect
    import re

    call = getattr(pm.facts, name)
    known, text = inspect.signature(call).parameters, inspect.getdoc(call)
    lines = {i.split(":")[0]: i for i in text.splitlines() if re.match(r"\w+: ", i)}
    assert set(lines) <= set(known), lines
    assert "data" in lines and all(i in lines for i in ("form", "by", "measure", "average") if i in known)
    assert "—" not in text and not re.search(r"\w'(s|t)\b", text)
    if "form" in known:
        two = {"measure": "population"} if name == "output_and_population" else {}
        usual = {} if name in ("unemployment_forecasts", "job_forecasts", "commodity_prices") or "_and_income" in name or "_actual_income" in name or "_and_capital" in name or "_and_institutions" in name else {"countries": ["Bolivia", "Japan"]}
        usual = {"countries": "Germany"} if name in ("household_income_and_consumption", "investment_by_type", "wages_and_education") else usual
        first = lines["form"].split(". ")[0] if name != "output_and_population" else lines["form"].split('for one measure')[0]
        for form in re.findall(r'"(\w+)"', first):
            assert len(call(**usual, **two, form=form).data), form
    asked = lines["data"]
    if "income_group" not in name and name != "data_coverage":
        with pytest.raises(ValueError) as told:
            call(data={"country": ["A"], "year": [2000], "x_1": [1.0], "x_2": [2.0]})
        column = re.search(r"needs a column (\w+)", str(told.value))
        assert column and column[1] in asked, told.value


@pytest.mark.parametrize("name", [i for part in ("growth", "capital", "households") for i in import_module(f"pymacro102.facts.{part}").__all__])
def test_every_example_of_the_other_help_texts_works(name):
    for i in [i.strip() for i in getattr(pm.facts, name).__doc__.splitlines() if i.strip().startswith("pm.facts.")]:
        assert eval(i, {"pm": pm}) is not None, i


def test_unit_labor_costs_leave_out_years_on_another_base():
    t = pm.facts.unit_labor_costs(["United States", "Canada", "Iceland"], form="level").data
    assert t["United States"].first_valid_index() == 1998 and t["Canada"].first_valid_index() == 1997 and t["Iceland"].first_valid_index() == 1995
    assert t.pct_change(fill_method=None).min().min() > -0.12  # the source has a fall of 32 percent in one year in the United States


def test_growth_of_groups_in_bolivia_rests_on_an_assumption():
    f = pm.facts.growth_by_income_group
    said = "For Bolivia, the database has no estimate before 2000."
    assert said in f("Bolivia").text and said in f(["Bolivia", "Chile"], year=(1990, 2024)).text
    assert said not in f("all", by="income", year=(1990, 2024)).text and said not in f().text
    own = f(country="My country", data={"percentile": [10, 50, 99], "growth": [1.2, 1.5, 2.8]}).text
    assert "0 to 1" not in own and own.startswith("My country. 1.2 percent a year")
