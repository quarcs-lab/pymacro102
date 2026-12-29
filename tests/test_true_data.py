"""True data in the models: the tables, the numbers of a country, the table of a student, and the words. The numbers are calculated a second time from the files, without the library."""

from __future__ import annotations

import csv
import math
from collections import defaultdict
from importlib.resources import files

import pandas as pd
import pytest

import pymacro102 as pm
from pymacro102 import _data, _facts
from pymacro102.models.truedata import breaks


def rows(name: str) -> dict[str, dict[int, dict[str, float]]]:
    """A file of the package, read without pandas: found["Bolivia"][2000]["investment_rate"]."""
    found: dict = defaultdict(dict)
    with (files("pymacro102") / "datasets" / f"{name}.csv").open(encoding="utf-8", newline="") as file:
        for r in csv.DictReader(file):
            found[r["country"]][int(r["year"])] = {k: float(v) for k, v in r.items() if k not in ("country", "code", "year") and v}
    return found


PENN, BANK, IMF = rows("penn"), rows("world_bank"), rows("imf")

# The tables -------------------------------------------------------------------------------------------------


def test_every_variable_has_a_unit_a_source_and_numbers():
    t = pm.data("countries")
    assert list(t.columns) == ["country", "code", "year", *_data.VARIABLES]
    assert not t.duplicated(["country", "year"]).any() and not t.duplicated(["code", "year"]).any()
    assert t.groupby("country").code.nunique().eq(1).all()
    for i, v in _data.VARIABLES.items():
        assert t[i].notna().any() and v.unit and v.source and v.what, i
    assert t.year.min() == 1950 and t.year.max() == 2025
    listed = pd.DataFrame(pm.data("variables")).set_index("variable")
    assert set(listed.index) == set(_data.VARIABLES)
    assert listed.loc["population", "countries"] == 185


def test_no_projection_and_no_estimate_of_the_book_stands_in_the_table_of_the_imf():
    assert max(max(v) for v in IMF.values()) == 2025
    assert 1999 not in {y for y, r in IMF["Bolivia"].items() if "unemployment" in r}  # the book fills these years from another source


def test_the_same_series_agree_between_two_sources():
    """Two agencies measure the same thing in their own way, and the same years have to look alike in the middle country."""
    t = pm.data("countries")
    for a, b, least in (("current_account", "net_exports", 0.7), ("total_investment", "investment", 0.8)):
        both = t.dropna(subset=[a, b]).groupby("country")[[a, b]]
        found = [one[a].corr(one[b]) for _, one in both if len(one) > 10]
        assert pd.Series(found).median() > least, (a, b)
    us = t[t.country == "United States"].set_index("year")
    book = pm.data("united states").set_index("year")
    assert (us.inflation - book.inflation).abs().max() < 0.1  # the World Bank and the statistical agency
    assert (us.output_gap - book.short_run_output).loc[1960:].abs().max() < 1e-9


def test_a_country_has_one_name_in_all_tables():
    t = pm.data("countries").drop_duplicates("country").set_index("code").country
    for name in ("growth", "accounting", "money growth"):
        other = pm.data(name).drop_duplicates("country").set_index("code").country
        assert (other == t.reindex(other.index)).all(), name


# The Solow model: the form that the other models copy ---------------------------------------------------------


@pytest.mark.parametrize("country, start, end", [("Bolivia", 1990, 2023), ("Japan", 1960, 1990), ("United States", 2000, 2010)])
def test_solow_takes_the_averages_of_the_file(country, start, end):
    m = pm.solow(country=country, start=start, end=end)
    years = range(start, end + 1)
    s = sum(PENN[country][y]["investment_rate"] for y in years) / len(years) / 100
    n = (PENN[country][end]["population"] / PENN[country][start]["population"]) ** (1 / (end - start)) - 1
    assert m.s == pytest.approx(s, rel=1e-3) and m.n == pytest.approx(n, rel=1e-3, abs=1e-6)
    assert m["y*"] == pytest.approx((m.s / (m.n + 0.05)) ** 0.5)
    assert m.d == 0.05 and m.A == 1 and m.k == pytest.approx(m["k*"])


def test_the_graph_of_solow_counts_and_compares_correctly():
    g = pm.solow(country="Bolivia").plot("data")
    found = {}
    for c, t in PENN.items():
        if c == "Venezuela" or any("investment_rate" not in t.get(y, {}) or "gdp_per_person" not in t.get(y, {}) for y in range(1990, 2024)) or t[2023]["population"] < 1:
            continue
        s, n = sum(t[y]["investment_rate"] for y in range(1990, 2024)) / 3400, (t[2023]["population"] / t[1990]["population"]) ** (1 / 33) - 1
        found[c] = ((s / (n + 0.05)) ** 0.5, t[2023]["gdp_per_person"])
    us = found["United States"]
    model, true = found["Bolivia"][0] / us[0], found["Bolivia"][1] / us[1]
    above = sum(a / us[0] > b / us[1] * (1 + 1e-9) for a, b in found.values())
    assert f"{len(found)} countries" in g.title
    for text in (f"predicts {model:.3g} times", f"it is {true:.3g} times", f"a factor of {true / model:.3g}", f"For {above} of the {len(found)} countries"):
        assert text in g.text, text


def test_a_slider_that_leaves_the_data_says_so():
    m = pm.solow(country="Bolivia")
    assert "with other numbers" not in m.plot().title and "with other numbers" in m.change(s=0.3).plot().title
    assert "The data say 0.141" in repr(m.change(s=0.3).sources())
    moved = m.plot()
    moved._state.now["s"] = 0.3
    assert "with other numbers" in moved.title


def test_the_sources_name_every_number():
    m = pm.solow(country="Bolivia")
    t = m.sources()
    assert list(t.data.index) == ["s", "d", "A", "n", "k0"]
    assert "Penn World Table 11.0" in repr(t) and "The value of the book" in repr(t) and t._repr_html_()
    foot = m.plot()._picture.source
    assert "s = 0.141 is the average investment rate, 1990 to 2023" in foot and "From the book: d = 0.05 and A = 1." in foot
    assert "country=" in repr(pm.solow().sources())


def test_a_typed_number_and_a_country_do_not_go_together():
    with pytest.raises(ValueError, match="change it afterwards"):
        pm.solow(country="Bolivia", s=0.4)
    assert pm.solow(country="Bolivia", d=0.1).d == 0.1  # no data measure d here
    assert pm.solow().d == 0.1 and pm.solow().s == 0.4


@pytest.mark.parametrize("call, words", [
    (dict(country="Bolivar"), "Did you mean 'Bolivia'"), (dict(start=1990), "need a country"), (dict(country="Afghanistan"), "nothing about"), (dict(country="Bolivia", start=2024), "too few years"),
    (dict(country="Bolivia", start=2010, end=2000), "later than"), (dict(country=7), "quotation marks"), (dict(country="Bolivia", start="1990"), "is a year"),
])  # fmt: skip
def test_a_wrong_country_or_year_gets_an_explanation(call, words):
    with pytest.raises(ValueError, match=words):
        pm.solow(**call)


@pytest.mark.parametrize("name", ["BOL", "bolivia", " Bolivia ", "Bolivia"])
def test_a_country_has_several_names(name):
    assert pm.solow(country=name).name == "Bolivia"


# The table of a student ----------------------------------------------------------------------------------------

MINE = {"year": list(range(2000, 2021)), "investment_rate": [20.0] * 21, "population": [2 * 1.01**i for i in range(21)], "gdp_per_person": [5000 * 1.03**i for i in range(21)]}


def test_a_student_brings_a_table(tmp_path):
    m = pm.solow(data=MINE, country="Cochabamba")
    assert (m.s, m.n, m.name) == (pytest.approx(0.2), pytest.approx(0.01, rel=1e-3), "Cochabamba")
    g = m.plot("data")
    us = PENN["United States"][2020]["gdp_per_person"]
    assert f"it is {5000 * 1.03**20 / us:.3g} times" in g.text and "your table for Cochabamba" in g._picture.source
    pd.DataFrame(MINE).rename(columns={"investment_rate": "Investment rate"}).to_csv(tmp_path / "mine.csv", index=False)
    assert pm.solow(data=str(tmp_path / "mine.csv"), country="Cochabamba").s == m.s
    less = pm.solow(data={i: MINE[i] for i in ("year", "investment_rate")})
    assert "n" not in less.inputs and less.name == "My data"


@pytest.mark.parametrize("data, words", [
    ({"year": [2000, 2001], "investment_rate": [0.2, 0.2]}, "write 25 for a quarter"), ({"year": [2000], "invest_rate": [20]}, "investment_rate"), ({"yer": [2000]}, "needs a column year"),
    ({"year": [2000, 2000], "investment_rate": [20, 21]}, "more than once"), ({"year": [2000, 2001], "investment_rate": ["a", "b"]}, "not a number"), ("no-file.csv", "could not be read"),
    ({"year": [2000, 2001], "debt": [50, 51]}, "no column of your table"),
])  # fmt: skip
def test_a_wrong_table_gets_an_explanation(data, words):
    with pytest.raises(ValueError, match=words):
        pm.solow(data=data)


def test_the_newest_table_goes_into_a_model():
    """The same way without the internet: a table of the library with one changed number."""
    t = pm.data("countries")
    t.loc[(t.country == "Bolivia") & (t.year >= 1990), "investment_rate"] = 25.0
    t.attrs["read"] = "January 1, 2030"
    m = pm.solow(country="Bolivia", data=t)
    assert m.s == 0.25 and "read on January 1, 2030" in repr(m.sources())


# The typed form, and two countries --------------------------------------------------------------------------------


def test_true_data_replace_the_numbers_of_a_typed_model():
    text = "s = 0.4, d = 0.1, A = 1, n = 0.02, k0 = 2\ny = A k^(1/3)\nΔk = s y - (n + d) k"
    m, fast = pm.learn.solow(text, country="Bolivia"), pm.solow(country="Bolivia")
    assert (m.s, m.n, m.d, m.k, m.name) == (fast.s, fast.n, 0.1, 2, "Bolivia")
    assert "Your number" in repr(m.sources()) and "149 countries" in m.plot("data").title
    with pytest.raises(ValueError, match="Type a line such as"):
        pm.learn.solow("a = 1, k0 = 2\ny = a k^(1/3)\nΔk = 0.1 y - 0.1 k", country="Bolivia")


def test_two_real_countries():
    both = pm.solow(country="Bolivia").compare(pm.solow(country="Japan")).plot()
    source = both._picture.source
    assert source.count("From the book") == 1 and source.count("Penn World Table") == 1 and "Bolivia: s = " in source and "Japan: s = " in source


# Government debt: the path of a model beside the data ----------------------------------------------------------------


@pytest.mark.parametrize("country", ["Bolivia", "Japan", "Greece"])
def test_government_debt_takes_the_budget_of_the_file(country):
    m = pm.government_debt(country=country)
    fiscal, prices = IMF[country], BANK[country]
    needs = ("debt", "budget_balance", "primary_balance", "growth")
    years = [y for y in range(2000, 2026) if all(i in fiscal.get(y, {}) for i in needs) and "deflator_inflation" in prices.get(y, {})]
    assert years == list(range(years[0], years[-1] + 1))
    b, g, i, d = [fiscal[years[0]]["debt"]], [], [], []
    for y in years[1:]:
        new_base = (country, y) == ("Bolivia", 2017)  # the deflator jumps by 30 percent, and consumer prices rose by 3 percent
        nominal = (1 + fiscal[y]["growth"] / 100) * (1 + prices[y]["inflation" if new_base else "deflator_inflation"] / 100)
        interest = fiscal[y]["primary_balance"] - fiscal[y]["budget_balance"]
        g.append(nominal - 1), i.append(interest * nominal / fiscal[y - 1]["debt"]), d.append(-fiscal[y]["primary_balance"])
        b.append(b[-1] * (1 + i[-1]) / nominal + d[-1])
    k = len(years) - 1
    assert (m.b, m.g, m.i, m.d) == tuple(pytest.approx(v, rel=1e-3) for v in (b[0], math.prod(1 + v for v in g) ** (1 / k) - 1, sum(i) / k, sum(d) / k))
    text = m.plot("data").text
    assert f"the equation of the model gives {round(b[-1] + 1e-9, 1):g} percent" in text and f"to {round(fiscal[years[-1]]['debt'] + 1e-9, 1):g} percent of GDP" in text


def test_a_new_base_of_the_national_accounts_is_found_and_said():
    """Bangladesh 2016 and Vietnam 2010 are known cases. Norway in 2022 is the price of gas, so its numbers stay, and the graph says it."""
    for country, year in {"Bangladesh": 2016, "Vietnam": 2010, "Colombia": 2000, "Pakistan": 2000, "Bolivia": 2017}.items():
        rows = _facts.world()[_facts.world().country == country].set_index("year")
        assert breaks(rows).get(year) == "base", country
        one = rows.loc[year]
        assert one.deflator_inflation - one.inflation > 20
    assert breaks(_facts.world()[_facts.world().country == "Norway"].set_index("year")) == {2021: "unclear", 2022: "unclear", 2023: "unclear"}
    assert "In 2017, the deflator of the World Bank jumps by 30 percent" in pm.government_debt(country="Bolivia").plot()._picture.source
    assert "In 2021, 2022, and 2023, the prices of GDP and consumer prices moved very differently" in pm.foreign_debt(country="Norway").plot()._picture.source
    assert "jumps by" not in pm.government_debt(country="Bolivia", start=2017).plot()._picture.source
    for country in ("Japan", "United States", "Greece"):
        assert "moved very differently" not in pm.government_debt(country=country).plot()._picture.source


def test_a_country_that_a_model_cannot_take_gets_an_explanation():
    with pytest.raises(ValueError, match="government of Norway received more interest than it paid"):
        pm.government_debt(country="Norway")
    for call in ('pm.foreign_debt(country="Lesotho")', 'pm.solow(country="Bermuda")', 'pm.convergence(country="Montserrat")'):
        with pytest.raises(ValueError, match="The model does not fit .* in these years. The data say"):
            eval(call, {"pm": pm})


def test_the_graph_data_of_another_country():
    m = pm.government_debt(country="Bolivia", start=2005)
    assert m.plot("data", country="Japan").title == "The government debt of Japan, 2005 to 2024"
    with pytest.raises(ValueError, match="needs a real country"):
        pm.government_debt().plot("data")
    assert pm.government_debt().plot("data", country="Japan").text == pm.government_debt(country="Japan").plot("data").text


def test_the_value_of_the_book_knows_itself():
    assert repr(_facts.Usual(0.4)) == "0.4" and _facts.given(a=_facts.Usual(1), b=1.0, c=None) == ["b"]
