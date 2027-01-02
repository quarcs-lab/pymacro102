"""The topics of capital, income gaps, institutions, and households against numbers that are calculated here in another way, from the files of the book."""

import sys

import numpy as np
import pandas as pd
import pytest
from test_facts import BOOK, ROOT

import pymacro102 as pm

sys.path.insert(0, str(ROOT / "tools"))
from figures.capital import FIGURES  # noqa: E402

pytestmark = pytest.mark.skipif(not BOOK.exists(), reason="the data folder of the book is not on this computer")
SIX = {"USA": "United States", "MEX": "Mexico", "CHN": "China", "IND": "India", "KOR": "South Korea", "NGA": "Nigeria"}


@pytest.fixture(scope="module")
def penn():
    return pd.read_csv(BOOK / "appD" / "pwt_accounting.csv")


@pytest.mark.parametrize("figure", FIGURES, ids=lambda f: f.number)
def test_the_calls_of_the_figures_work(figure):
    assert eval(figure.call, {"pm": pm}) is not None


@pytest.mark.parametrize("labor", ["workers", "hours", "hours and schooling"])
def test_the_parts_of_growth(penn, labor):
    f = pm.facts.sources_of_growth(list(SIX.values()), measure=labor)
    for code, name in SIX.items():
        if name not in f.data.index:  # Nigeria has no hours for all years
            assert labor != "workers"
            continue
        t = penn[penn.iso3 == code].set_index("year").sort_index()
        work = t.emp * (t.avh if labor != "workers" else 1) * (t.hc if labor == "hours and schooling" else 1)
        g, k, n = (100 * (v.loc[1990:2023].to_numpy() / v.loc[1989:2022].to_numpy() - 1) for v in (t.rgdpna, t.rnna, work))
        mine = f.data.loc[name]
        assert np.allclose([mine.GDP, mine.capital, mine.labor, mine.productivity], [g.mean(), 0.33 * k.mean(), 0.67 * n.mean(), (g - 0.33 * k - 0.67 * n).mean()])
    assert np.allclose(f.data.capital + f.data.labor + f.data.productivity, f.data.GDP)


def test_growth_by_decade_is_the_average_of_the_years():
    years, decades = pm.facts.sources_of_growth("Bolivia", start=1980).data, pm.facts.sources_of_growth("Bolivia", start=1980, by="decade").data
    assert decades.loc[2000, "GDP"] == pytest.approx(years.loc[2000:2009, "GDP"].mean())
    assert list(decades.index) == [1980, 1990, 2000, 2010]  # 2020 to 2023 are only four years


def test_the_terms_of_the_income_gaps(penn):
    t = penn[(penn.year == 2023) & (penn.iso3 != "VEN")].set_index("iso3")
    y, ky, h = t.rgdpo / t.emp, (t.cn / t.cgdpo) ** (0.33 / 0.67), t.hc
    f = pm.facts.sources_of_income_gaps()
    assert len(f.all) == pd.concat([y, ky, h], axis=1).dropna().shape[0] == 143
    for code, name in SIX.items():
        mine, tfp = f.data.loc[name], y / (ky * h)
        assert np.allclose([mine.output, mine.capital, mine.schooling, mine.productivity], [i[code] / i["USA"] for i in (y, ky, h, tfp)])
        if code != "USA":
            one, other = tfp["USA"] / tfp[code], (ky["USA"] * h["USA"]) / (ky[code] * h[code])
            assert mine["share of productivity"] == pytest.approx(one / (one + other))
    shares = f.all[["share of productivity", "share of capital", "share of schooling"]].dropna()
    assert np.allclose(shares.sum(axis=1), 1)
    assert np.allclose(f.all.capital * f.all.schooling * f.all.productivity, f.all.output)


def test_the_medians_of_the_income_gaps(penn):
    f = pm.facts.sources_of_income_gaps()
    t = penn[(penn.year == 1990) & (penn.iso3 != "VEN")].set_index("iso3")
    y, kh = t.rgdpo / (t.emp * t.avh), (t.cn / t.cgdpo) ** (0.33 / 0.67) * t.hc
    a, b = (y / kh)["USA"] / (y / kh), kh["USA"] / kh
    share = (a / (a + b))[y / y["USA"] < 1].dropna()  # a country with more output has no gap
    assert f._by_measure().loc[1990, "hours"] == pytest.approx(share.median())
    assert f._medians().loc[2023, "median share of productivity"] == pytest.approx(f.all["share of productivity"].median())


def test_without_natural_resources(penn):
    r = pd.read_csv(BOOK / "appD" / "nat_res_rents.csv")
    t = penn[penn.year == 2010].merge(r[r.year == 2010][["iso3", "rents_pct"]], on="iso3").set_index("iso3")
    left = 1 - t.rents_pct / 100
    y, ky = t.rgdpo / t.emp * left, (t.cn / (t.cgdpo * left)) ** (0.33 / 0.67)
    f = pm.facts.sources_of_income_gaps("Nigeria", year=2010, measure="without natural resources")
    assert f.data.loc["Nigeria", "output"] == pytest.approx(y["NGA"] / y["USA"])
    assert f.data.loc["Nigeria", "capital"] == pytest.approx(ky["NGA"] / ky["USA"])
    assert "Ireland" not in f.all.index


def test_the_study_of_1992():
    t = pd.read_csv(BOOK / "appF" / "mrw1992.csv")
    t = t[t.non_oil == 1].dropna(subset=["gdp_85", "inv_gdp"])
    f = pm.facts.investment_and_income()
    assert len(f.points) == len(t) == 98
    slope = np.polyfit(np.log(t.inv_gdp), np.log(t.gdp_85), 1)[0]
    assert f.fit.slope == pytest.approx(slope)
    then = pm.facts.investment_and_income(measure="income, then and today").data
    today = pd.read_csv(BOOK / "appF" / "pwt_mrw.csv")
    today = today[today.window == "1960-1985"].set_index("iso3")
    everyone = pd.read_csv(BOOK / "appF" / "mrw1992.csv").dropna(subset=["gdp_85"])
    assert len(then) == everyone.iso3.isin(today.index).sum()
    assert tuple(then.loc["Bolivia"].iloc[:2]) == (everyone.set_index("iso3").gdp_85["BOL"], today.gdppc_end["BOL"])


def test_institutions_and_settlers():
    t = pd.read_csv(BOOK / "appG" / "ajr2001.csv")
    f = pm.facts.institutions_and_income()
    one = t.dropna(subset=["logpgp95", "avexpr"])
    assert len(f.points) == len(one) == 111
    assert f.fit.slope == pytest.approx(np.polyfit(one.avexpr, one.logpgp95, 1)[0])
    base = t[t.base == 1]
    first, reduced = pm.facts.settler_mortality_and_institutions(), pm.facts.settler_mortality_and_income()
    assert len(first.points) == len(reduced.points) == 64
    assert first.fit.slope == pytest.approx(np.polyfit(base.logem4, base.avexpr, 1)[0])
    assert reduced.fit.slope == pytest.approx(np.polyfit(base.logem4, base.logpgp95, 1)[0])
    assert first.fit.slope == pytest.approx(-0.61, abs=0.005)  # the number of the paper
    for x in (first, reduced):
        assert "no proof of a cause" in x.text and "can also act on" not in x.text


def test_investment_and_capital_in_other_years():
    t = pd.read_csv(BOOK / "ch05" / "pwt_panel.csv")
    f = pm.facts.investment_and_capital("all", start=1980, end=2000)
    v = t[(t.iso3 == "BOL") & t.year.between(1980, 2000)].inv_rate.mean()
    assert f.data.loc["Bolivia", "investment_rate"] == pytest.approx(v, rel=1e-4)
    assert "Venezuela" not in f.data.index


def test_data_coverage(penn):
    f = pm.facts.data_coverage()
    assert f.data.loc[2023, "hours of work"] == penn[penn.year == 2023].avh.notna().sum()
    assert f.data.loc[1970, "real GDP"] == penn[penn.year == 1970].rgdpna.notna().sum()
    assert pm.facts.data_coverage(["Bolivia", "Peru"], variable="debt").data.max().max() == 2


def test_a_stand_in_for_bolivia_says_so():
    for name, words in (("household_saving_rate", "whole country"), ("household_debt", "firms"), ("investment_by_type", "public investment")):
        assert words in getattr(pm.facts, name)("Bolivia").text
        assert words not in getattr(pm.facts, name)("Germany").text


def test_a_table_of_the_student():
    mine = {"country": list("ABCDEF"), "protection": [3, 4, 5, 6, 7, 8], "income": [1000, 1500, 2000, 4000, 9000, 12000]}
    assert len(pm.facts.institutions_and_income(data=mine).data) == 6
    own = pm.facts.sources_of_growth(data={"year": [2000, 2001], "real_gdp": [100, 110], "real_capital": [200, 210], "workers": [10, 10.2]}, alpha=0.5)
    assert own.data.loc[2001, "productivity"] == pytest.approx(10 - 0.5 * 5 - 0.5 * 2)


# Countries ahead of the United States, words, and messages ---------------------------------------------------------


def test_a_country_ahead_of_the_united_states_has_no_gap():
    f = pm.facts.sources_of_income_gaps("OECD", country="Norway")
    assert "Norway is ahead of the United States" in f.text and "percent of the gap." in f.text
    ahead = f.all.index[f.all.output >= 1]
    assert {"Norway", "Ireland", "Switzerland", "Qatar"} <= set(ahead)
    assert f.all.loc[ahead, ["share of productivity", "share of capital", "share of schooling"]].isna().all().all()
    assert f.all.loc["Norway", "capital"] * f.all.loc["Norway", "schooling"] * f.all.loc["Norway", "productivity"] == pytest.approx(f.all.loc["Norway", "output"])
    usual = pm.facts.sources_of_income_gaps()
    assert usual._medians().loc[2023, "countries"] == (usual.all.output < 1).sum()
    page = usual.plot("shares")._description()
    assert "have a larger output than the United States" in page
    assert "Capital is above the United States" in usual._line_said("Nigeria")
    assert usual.plot("measures")._picture.legend[0]["text"] == "for each worker"  # short enough for a phone


def test_the_sample_of_the_study_with_and_without_oil():
    f = pm.facts
    assert "live mostly from oil." in f.investment_and_income("Bolivia").text
    assert "but the graph has Kuwait" in f.investment_and_income("Kuwait").text and "but the graph has Kuwait" in f.investment_and_income(country="Kuwait").text
    assert "live mostly from oil" not in f.investment_and_income("OECD").text
    for measure in ("income, then and today", "investment, then and today"):
        assert "can also act on" not in f.investment_and_income(measure=measure).text


def test_sources_of_growth_of_many_countries():
    f = pm.facts.sources_of_growth
    assert f(["Bolivia", "China", "Japan"], start=2000).text.startswith("3 countries, 2000 to 2023.")
    assert f("Bolivia", start="1990").start == 1990
    many = f("Latin America and Caribbean")
    assert "averages" in many.worlds and "number 8 of 32 countries" in many.plot()._description()
    assert "Peru, 1990 to 2023" in many.plot("averages", country="Peru").text
    assert f(["Bolivia", "Peru"]).worlds == ("years",)
    assert "careful with Ireland" in f("OECD").text and "careful with Ireland" not in f("OECD", end=2010).text


def test_prices_of_commodities():
    f = pm.facts.commodity_prices
    assert f("oil").data.equals(f("petroleum").data) and f("oil").typed["measure"] == "oil"
    assert f(["copper", "tin", "gold"]).title.startswith("Real prices of copper, tin, and gold")
    assert f(["copper", "tin"], form="growth").title.startswith("Growth of real prices of copper and tin")
    assert "geometric mean" in f().text and "consumer prices of the United States" in f("tin").text
    t = pd.read_csv(BOOK / "ch06" / "fig6-5.csv").set_index("year")
    six = t[[i for i in t if i.endswith("_real_1900_100")]].loc[2002]
    assert np.exp(np.log(six).mean()) == pytest.approx(t.commodity_index[2002], rel=0.01)


def test_institutions_have_one_number_for_each_country():
    f = pm.facts
    for name in ("institutions_and_income", "settler_mortality_and_institutions", "settler_mortality_and_income"):
        for form in ("growth", "change", "index"):
            with pytest.raises(ValueError, match="Here you can choose: level, log") as told:
                getattr(f, name)(form=form)
            assert "Try form" not in str(told.value)
        assert "today" not in getattr(f, name)().story and "today" not in getattr(f, name).__doc__
    assert "71 deaths per 1,000 settlers a year" in f.settler_mortality_and_institutions(country="Bolivia").text


def test_words_of_the_coverage():
    f = pm.facts.data_coverage
    assert f(start="1990").start == 1990
    assert "all variables have a number for each of them" in f("euro area").text
    text = f(variable=["real_gdp", "inflation"]).text
    line = f(variable=["real_gdp", "inflation"]).plot()._picture.data[0]
    assert line["y"][line["x"].index(1969)] is None and line["y"][line["x"].index(1970)] > 100
    assert "in 1970, the first year with numbers" in text and "in 2023, the last year with numbers" in text and "0 in 1950" not in text


def test_households_and_firms():
    f = pm.facts
    for made in (f.household_debt(), f.household_wealth()):
        assert "nonprofit organizations" in made.text
    assert "nonprofit" not in f.household_debt("Germany").text
    assert "careful with Ireland" in f.investment_by_type("OECD", year=2020).text and "careful with Ireland" in f.household_debt(["Ireland", "Japan"]).text
    with pytest.raises(ValueError, match="total private investment for Tuvalu. They have .*countries, such as"):
        f.investment_by_type("Tuvalu")
    with pytest.raises(ValueError, match="choose one of them") as told:
        f.investment_by_type(["Bolivia", "Japan"])
    assert "changes of stocks together" not in str(told.value)
    with pytest.raises(ValueError, match="first quarter of 2007"):
        f.household_income_and_consumption("OECD", measure="income", year=2023)


# What a fresh reading of the pages found ----------------------------------------------------------------------


def test_the_averages_say_which_years_have_no_bar():
    said = "These averages also count 2020 to 2023, and there is no bar for the 2020s"
    assert said in pm.facts.sources_of_growth("Bolivia", by="decade").text
    assert "no bar" not in pm.facts.sources_of_growth("Bolivia", by="decade", end=2019).text and "no bar" not in pm.facts.sources_of_growth("Bolivia").text


def test_the_term_of_capital_is_no_capital_per_worker():
    gaps = pm.facts.sources_of_income_gaps
    assert "for capital for each unit of output" in gaps().text and "compares capital with output, and not with workers" in gaps().text
    assert "not with workers" not in gaps("Bolivia").text  # its term is below 1
    three = gaps(["Bolivia", "Chile", "Peru"]).text
    assert all(f"{i}: output is" in three for i in ("Bolivia", "Chile", "Peru"))
    assert "Be careful with Ireland" not in three and "Be careful with Ireland" in gaps(["Ireland", "Peru"]).text and "Be careful with Ireland" in gaps("OECD", country="Ireland").text


@pytest.mark.parametrize(
    "name, columns, gone",
    [
        ("investment_and_capital", {"investment_rate": [12, 16, 19, 23, 27, 31], "capital_output_ratio": [1.6, 2.1, 2.2, 2.9, 3.1, 3.8]}, "Capital is the estimate of the book"),
        ("investment_and_income", {"investment_rate": [9, 13, 17, 21, 26, 30], "income": [1500, 4200, 6000, 14500, 21000, 38000]}, "international prices"),
        ("institutions_and_income", {"protection": [3.5, 4.8, 5.9, 6.7, 8.1, 9.4], "income": [900, 2100, 3000, 6800, 11500, 24000]}, "1995"),
        ("settler_mortality_and_institutions", {"mortality": [15, 40, 70, 130, 280, 480], "protection": [8.9, 7.4, 6.9, 6.0, 5.6, 4.7]}, "soldiers"),
        ("settler_mortality_and_income", {"mortality": [15, 40, 70, 130, 280, 480], "income": [21000, 9000, 5200, 4100, 2300, 1100]}, "soldiers"),
    ],
)
def test_a_table_of_the_student_gets_no_notes_about_other_data(name, columns, gone):
    assert gone not in getattr(pm.facts, name)(data={"country": list("ABCDEF")} | columns).text
