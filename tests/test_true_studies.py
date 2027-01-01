"""The functions for data analysis. Every number is calculated a second time from the files, with csv, numpy, and scipy."""

from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy import sparse, stats
from scipy.sparse.linalg import spsolve

import pymacro102 as pm
from pymacro102._regression import critical, least_squares
from pymacro102._study import Study

ROOT = Path(__file__).resolve().parents[1]
FILES = ROOT / "src" / "pymacro102" / "datasets"
sys.path.insert(0, str(ROOT / "tools"))

from studies import STUDIES  # noqa: E402


def column(file: str, name: str, country: str) -> dict[int, float]:
    with (FILES / f"{file}.csv").open(encoding="utf-8") as f:
        return {int(r["year"]): float(r[name]) for r in csv.DictReader(f) if r["country"] == country and r[name]}


def everybody(file: str, name: str, year: int) -> dict[str, float]:
    with (FILES / f"{file}.csv").open(encoding="utf-8") as f:
        return {r["country"]: float(r[name]) for r in csv.DictReader(f) if int(r["year"]) == year and r[name]}


def gdp_of(country: str) -> tuple[list[int], np.ndarray]:
    """Real GDP from the raw files: the growth rates of the IMF from 1980 on, and the ones of the Penn World Table before."""
    penn, imf = column("penn", "real_gdp", country), column("imf", "growth", country)
    years, level = [min(penn)], [100.0]
    for y in range(min(penn) + 1, max(imf) + 1):
        years.append(y)
        level.append(level[-1] * (1 + imf[y] / 100 if y in imf else penn[y] / penn[y - 1]))
    return years, np.array(level)


def second_trend(y: np.ndarray, smooth: float) -> np.ndarray:
    """The trend a second time, as the smallest sum of squares: the distances from the data, and the bends of the trend."""
    n = len(y)
    bends = math.sqrt(smooth) * np.array([[1.0 if j in (i, i + 2) else -2.0 if j == i + 1 else 0.0 for j in range(n)] for i in range(n - 2)])
    return np.linalg.lstsq(np.vstack([np.eye(n), bends]), np.concatenate([y, np.zeros(n - 2)]), rcond=None)[0]


# The business cycle ----------------------------------------------------------------------------------------


@pytest.mark.parametrize("country", ["Bolivia", "Japan", "United States"])
@pytest.mark.parametrize("smooth", [100, 6.25, 1600])
def test_the_trend_and_short_run_output(country, smooth):
    years, level = gdp_of(country)
    found = pm.business_cycle(country, smooth=smooth).data
    assert list(found.index) == years and years[0] == 1970
    assert np.allclose(found.real_gdp, level, rtol=1e-9)
    path = np.exp(second_trend(np.log(level), smooth))
    assert np.allclose(found.trend, path, rtol=1e-8)
    assert np.allclose(found.short_run_output, 100 * (level - path) / path, atol=1e-6)
    d = sparse.diags([1.0, -2.0, 1.0], [0, 1, 2], shape=(len(level) - 2, len(level)))  # and a third way, with the usual matrix
    assert np.allclose(np.exp(spsolve(sparse.eye(len(level), format="csc") + smooth * (d.T @ d).tocsc(), np.log(level))), path, rtol=1e-8)


def test_the_numbers_of_the_page():
    """What the page says about three countries."""
    said = {i: pm.business_cycle(i).table().data["value"] for i in ("Bolivia", "Japan", "United States")}
    for country, (rate, down, usual, last, later) in {"Bolivia": (2.89, 8, 3.54, -3.56, 3.47), "Japan": (2.16, 9, 1.90, 0.35, 1.61), "United States": (2.77, 7, 1.82, 0.52, 1.29)}.items():
        years, level = gdp_of(country)
        gap = 100 * (level / np.exp(second_trend(np.log(level), 100)) - 1)
        assert 100 * ((level[-1] / level[0]) ** (1 / (len(level) - 1)) - 1) == pytest.approx(rate, abs=0.005) == said[country]["average growth"]
        assert sum(b < a for a, b in zip(level, level[1:], strict=False)) == down == said[country]["years of falling GDP"]
        assert float(np.std(gap)) == pytest.approx(usual, abs=0.0051) and said[country]["usual distance"] == usual
        assert gap[-1] == pytest.approx(last, abs=0.0051) and said[country]["last year"] == last
        moves = []
        for n in range(15, len(level) - 4):  # each year as the last one, when at least five later years are known today
            then = 100 * (level[n - 1] / np.exp(second_trend(np.log(level[:n]), 100))[-1] - 1)
            moves.append(abs(then - gap[n - 1]))
        assert years[14] == 1984 and years[len(level) - 6] == 2020 and len(moves) == 37
        assert np.mean(moves) == pytest.approx(later, abs=0.0051) and said[country]["later correction"] == later


def test_the_official_estimates():
    japan = pm.business_cycle("Japan")
    official = column("rates", "output_gap", "Japan")
    assert {k: v for k, v in japan.official.items()} == pytest.approx({k: v for k, v in official.items() if k <= 2025})
    both = [k for k in official if k in japan.data.index]
    a, b = np.array([official[k] for k in both]), japan.data.short_run_output[both].to_numpy()
    said = japan.table().data["value"]
    assert said["correlation"] == pytest.approx(np.corrcoef(a, b)[0, 1], abs=0.0051) and said["official and own"] == pytest.approx(np.abs(a - b).mean(), abs=0.0051)
    assert "official estimate" not in pm.business_cycle("Bolivia").table().data.index
    assert "Congressional Budget Office" in pm.business_cycle("United States").text and "OECD" in japan.text


def test_the_recessions_of_bolivia():
    t = pm.business_cycle("Bolivia").table("recessions").data
    assert list(t.index) == ["1982 to 1986", "2020", "2024 to 2025"] and list(t["as_high_again"]) == ["1990", "2023", "not yet"]
    years, level = gdp_of("Bolivia")
    at = dict(zip(years, level, strict=True))
    assert list(t["fall"]) == pytest.approx([100 * (at[1986] / at[1981] - 1), 100 * (at[2020] / at[2019] - 1), 100 * (at[2025] / at[2023] - 1)], abs=0.051)
    assert at[1989] < at[1981] <= at[1990] and at[2022] < at[2019] <= at[2023]


def test_a_slider_lies_between_two_trends():
    """The page has 29 trends, and it draws a line between two of them. It is close to the real one."""
    from helpers import moved

    study = pm.business_cycle("Bolivia")
    graph = study.plot("smoothness")
    for smooth in (100.0, 400.0, 150.0, 6.25, 1.0, 1500.0, 10000.0):
        shown = moved(graph, {"smooth": smooth}).figure.data[2].y
        assert np.allclose(np.array(shown, dtype=float), study._gap("Bolivia", smooth), atol=0.04), smooth
    assert {100.0, 400.0} < set(graph._picture.sliders[0]["values"]) and graph._picture.sliders[0]["least"] == 1


def test_the_graph_of_the_last_years():
    from helpers import moved

    graph = pm.business_cycle("Bolivia").plot("last years")
    _, level = gdp_of("Bolivia")
    for left in (0, 3, 10):
        cut = [v for v in moved(graph, {"left_out": float(left)}).figure.data[1].y if v is not None]
        n = len(level) - left
        assert np.allclose(cut, 100 * (level[:n] / np.exp(second_trend(np.log(level[:n]), 100)) - 1), atol=0.006)


def test_years_and_own_tables_of_the_cycle():
    short = pm.business_cycle("Bolivia", start=1990, end=2019).data
    assert short.index[0] == 1990 and short.index[-1] == 2019 and short.real_gdp.iloc[0] == 100
    years, level = gdp_of("Bolivia")
    part = level[years.index(1990) : years.index(2019) + 1]
    assert np.allclose(short.trend, 100 * np.exp(second_trend(np.log(part), 100)) / part[0])
    mine = pm.business_cycle(data={"year": range(2000, 2020), "real_gdp": [100 * 1.03**i for i in range(20)]}, country="My region")
    assert np.allclose(mine.data.short_run_output, 0, atol=1e-6)  # constant growth has no cycle
    assert set(mine.sources().data["source"]) == {"your table"} and "your table" in mine.plot()._picture.source
    for wrong, told in (({"smooth": 0}, "from 1 to 10,000"), ({"start": 2015}, "at least 15 years"), ({"country": "Narnia"}, "no country")):
        with pytest.raises(ValueError, match=told):
            pm.business_cycle(**({"country": "Bolivia"} | wrong))


# The profile ----------------------------------------------------------------------------------------------


@pytest.mark.parametrize("country", ["Bolivia", "Japan", "United States"])
def test_the_key_numbers(country):
    t = pm.country_profile(country, compare_with=None).table().data
    files = {
        "population": ("penn", "population"), "GDP per person": ("penn", "gdp_per_person"), "growth of real GDP": ("imf", "growth"), "inflation": ("world_bank", "inflation"),
        "consumption": ("world_bank", "consumption"), "investment": ("world_bank", "investment"), "government consumption": ("world_bank", "government"),
        "net exports": ("world_bank", "net_exports"), "budget balance": ("imf", "budget_balance"), "government debt": ("imf", "debt"), "current account": ("imf", "current_account"),
    }  # fmt: skip
    if country != "United States":
        files["unemployment"] = ("imf", "unemployment")
    for row, (file, name) in files.items():
        raw = column(file, name, country)
        last = max(raw)
        assert t.loc[row, country] == pytest.approx(raw[last], abs=0.51 if row == "GDP per person" else 0.0501), row
        assert t.loc[row, "meaning"].endswith(str(last))


def test_the_newest_numbers_that_the_page_names():
    """Bolivia, Japan, and the United States, as they stand in the report of this function."""
    t = pm.country_profile("Bolivia").table().data
    assert list(t.loc["GDP per person", ["Bolivia", "United States"]]) == [9640, 72887] and list(t.loc["government debt", ["Bolivia", "United States"]]) == [83.3, 124.4]
    assert t.loc["inflation", "Bolivia"] == 19.5 and "2025 (the United States: 2024)" in t.loc["inflation", "meaning"]
    assert pm.country_profile("Japan").table().data.loc["government debt", "Japan"] == 213.6


def test_the_averages_and_the_growth_rates():
    t = pm.country_profile("Bolivia").table("average").data
    gdp, people = column("penn", "real_gdp", "Bolivia"), column("penn", "population", "Bolivia")
    rate = 100 * (((gdp[2023] / people[2023]) / (gdp[2000] / people[2000])) ** (1 / 23) - 1)
    assert t.loc["growth of GDP per person", "Bolivia"] == pytest.approx(rate, abs=0.051) and rate == pytest.approx(2.1, abs=0.05)
    a, b = column("world_bank", "inflation", "Bolivia"), column("world_bank", "inflation", "United States")
    same = [y for y in a if y in b and y >= 2000]  # the same years for both
    assert t.loc["inflation", "Bolivia"] == pytest.approx(np.mean([a[y] for y in same]), abs=0.051)
    assert t.loc["inflation", "United States"] == pytest.approx(np.mean([b[y] for y in same]), abs=0.051)


def test_the_four_shares_add_up():
    t = pm.country_profile("Bolivia", start=1990).data
    for country in ("Bolivia", "United States"):
        one = t[t.country == country].dropna(subset=["consumption", "net_exports"])
        assert (one[["consumption", "investment", "government", "net_exports"]].sum(axis=1) - 100).abs().max() < 0.5


def test_a_profile_of_an_own_table():
    mine = pm.country_profile("My city", compare_with="Bolivia", data={"year": [2021, 2022, 2023], "unemployment": [9, 8, 7.5]})
    assert list(mine.graphs) == ["unemployment"] and mine.table().data.loc["unemployment", "My city"] == 7.5
    assert "your table for My city" in mine.plot()._picture.source and mine.sources().data.iloc[0]["source"] == "your table"
    with pytest.raises(ValueError, match="no graph 'debt'"):
        mine.plot("debt")
    assert pm.country_profile("United States").other is None


# Two variables -----------------------------------------------------------------------------------------------


def by_hand(x: np.ndarray, y: np.ndarray) -> tuple[float, float, float, float]:
    """The line and its robust interval with matrices: HC3."""
    big = np.column_stack([np.ones(len(x)), x])
    inverse = np.linalg.inv(big.T @ big)
    b = inverse @ big.T @ y
    hat = big @ inverse @ big.T
    miss = (y - big @ b) / (1 - np.diag(hat))
    v = inverse @ big.T @ np.diag(miss**2) @ big @ inverse
    wide = stats.t.ppf(0.975, len(x) - 2) * math.sqrt(v[1, 1])
    return b[1], math.sqrt(v[1, 1]), b[1] - wide, b[1] + wide


def test_countries_in_one_year():
    found = pm.relationship("investment_rate", "gdp_per_person", year=2019, log="y")
    x, y, people = (everybody("penn", i, 2019) for i in ("investment_rate", "gdp_per_person", "population"))
    names = sorted(i for i in x if i in y and people[i] >= 1 and i != "Venezuela")
    assert names == list(found.points.index) and len(names) == found.fit.count == 150
    a, b = np.array([x[i] for i in names]), np.log([y[i] for i in names])
    line, fit = stats.linregress(a, b), found.fit
    assert (fit.slope, fit.constant, fit.r2, fit.plain) == pytest.approx((line.slope, line.intercept, line.rvalue**2, line.stderr))
    assert (fit.slope, fit.error, fit.low, fit.high) == pytest.approx(by_hand(a, b))
    assert "6.9 percent higher (95 percent interval: 4.8 to 9.1)" in found.text  # exp(b) − 1
    assert [round(100 * math.expm1(v), 1) for v in (fit.slope, fit.low, fit.high)] == [6.9, 4.8, 9.1]
    k = names.index("Yemen")
    rest = [i for i in range(len(names)) if i != k]
    alone = stats.linregress(a[rest], b[rest])
    assert fit.without[k] == pytest.approx(alone.slope)
    spread = math.sqrt(((b[rest] - alone.intercept - alone.slope * a[rest]) ** 2).sum() / (len(rest) - 2))
    far = (b[k] - alone.intercept - alone.slope * a[k]) / (spread * math.sqrt(1 + 1 / len(rest) + (a[k] - a[rest].mean()) ** 2 / ((a[rest] - a[rest].mean()) ** 2).sum()))
    assert fit.far[k] == pytest.approx(far) and list(found.table("outliers").data.index) == ["Yemen", "Mozambique"]


def test_the_interval_of_the_line():
    found = pm.relationship("investment_rate", "gdp_per_person", year=2019, log="y")
    x, y = found.points.x.to_numpy(), np.log(found.points.y.to_numpy())
    for place in (5.0, 21.0, 50.0):  # the slope and the constant of x − place: the constant is the line at this place
        big = np.column_stack([np.ones(len(x)), x - place])
        inverse = np.linalg.inv(big.T @ big)
        b = inverse @ big.T @ y
        miss = (y - big @ b) / (1 - np.diag(big @ inverse @ big.T))
        v = inverse @ big.T @ np.diag(miss**2) @ big @ inverse
        assert found.fit.line([place])[0] == pytest.approx(b[0])
        assert found.fit.band([place])[0] == pytest.approx(stats.t.ppf(0.975, len(x) - 2) * math.sqrt(v[0, 0]))


def test_the_years_of_one_country():
    found = pm.relationship("growth", "change of unemployment", country="United States")
    growth = column("imf", "growth", "United States")
    with (FILES / "united_states.csv").open(encoding="utf-8") as f:
        rate = {int(r["year"]): float(r["unemployment"]) for r in csv.DictReader(f) if r["unemployment"]}
    years = [y for y in growth if y in rate and y - 1 in rate]
    assert years == list(found.points.index) and (years[0], years[-1], len(years)) == (1980, 2025, 46)
    x, y = np.array([growth[k] for k in years]), np.array([rate[k] - rate[k - 1] for k in years])
    line = stats.linregress(x, y)
    fit, n = found.fit, len(years)
    assert (fit.slope, fit.r2, fit.plain) == pytest.approx((line.slope, line.rvalue**2, line.stderr))
    big = np.column_stack([np.ones(n), x])
    miss = y - line.intercept - line.slope * x
    lags = round(0.75 * n ** (1 / 3))
    meat = np.zeros((2, 2))
    for t in range(n):  # Newey and West, one pair of years after the other
        for s in range(n):
            if abs(t - s) <= lags:
                meat += (1 - abs(t - s) / (lags + 1)) * miss[t] * miss[s] * np.outer(big[t], big[s])
    inverse = np.linalg.inv(big.T @ big)
    error = math.sqrt((n / (n - 2) * inverse @ meat @ inverse)[1, 1])
    assert fit.lags == lags == 3 and fit.error == pytest.approx(error)
    assert fit.high - fit.slope == pytest.approx(stats.t.ppf(0.975, n - 2) * error)
    assert fit.slope == pytest.approx(-0.525, abs=0.0005) and fit.error == pytest.approx(0.085, abs=0.0005)


def test_a_gap_in_the_years_counts():
    """Two years with a long gap between them are not neighbors, although they stand beside each other in the table."""
    x, y = np.arange(12.0) % 5, np.array([1, 3, 2, 5, 4, 2, 6, 3, 5, 7, 2, 4.0])
    close, far = least_squares(x, y, range(12)), least_squares(x, y, [100 * k for k in range(12)])
    assert close.slope == far.slope and close.error != far.error
    big = np.column_stack([np.ones(12), x])
    inverse = np.linalg.inv(big.T @ big)
    v = 12 / 10 * inverse @ big.T @ np.diag(far.miss**2) @ big @ inverse  # without neighbors, only the own square of each year stays
    assert far.error == pytest.approx(math.sqrt(v[1, 1]))


@pytest.mark.parametrize("df", [1, 2, 3, 8, 27, 28, 144, 1000])
def test_the_t_distribution(df):
    assert critical(df) == pytest.approx(stats.t.ppf(0.975, df), rel=1e-9)


def test_averages_growth_and_groups():
    money = pm.relationship("money_growth", "inflation", start=2000, end=2023)
    a, b = column("world_bank", "money_growth", "Bolivia"), column("world_bank", "inflation", "Bolivia")
    assert money.points.loc["Bolivia"].tolist() == pytest.approx([np.mean([v[y] for y in range(2000, 2024)]) for v in (a, b)])
    club = pm.relationship("growth of population", "growth of real_gdp", countries="OECD", start=1990, end=2019)
    gdp = column("penn", "real_gdp", "Japan")
    assert len(club.points) == 38 and club.points.loc["Japan", "y"] == pytest.approx(100 * ((gdp[2019] / gdp[1990]) ** (1 / 29) - 1))
    few = pm.relationship("debt", "growth", countries=["Bolivia", "PER", "Chile", "Brazil", "Colombia", "Luxembourg"], year=2019)
    assert list(few.points.index) == ["Bolivia", "Brazil", "Chile", "Colombia", "Luxembourg", "Peru"]  # a small country stays when somebody names it


def test_the_newest_year_has_most_countries():
    assert pm.relationship("human_capital", "gdp_per_person").year == 2023
    assert pm.relationship("unemployment", "inflation").year == 2024  # many countries have no number for 2025 yet


def test_two_series_that_follow_time_get_a_warning():
    trap = pm.relationship("population", "real_gdp", country="Bolivia", log="both")
    assert "Be careful: both variables move in one direction" in trap.text and trap.fit.r2 > 0.9
    rates = pm.relationship("growth of population", "growth of real_gdp", country="Bolivia")
    assert "move in one direction" not in rates.text and rates.fit.r2 < 0.05 and "The interval includes zero" in rates.text
    assert "move in one direction" not in pm.relationship("growth", "change of unemployment", country="United States").text


def test_every_text_says_that_a_line_is_no_cause():
    for more in ({"year": 2019}, {"country": "Japan"}, {"countries": "OECD"}):
        found = pm.relationship("growth", "debt", **more)
        assert "no proof of a cause" in found.text and "no proof of a cause" in found.plot().text


def test_levels_that_do_not_compare_are_named():
    assert "does not compare countries well" in pm.relationship("productivity", "gdp_per_person", log="y").text
    assert "does not compare the years of a country well" in pm.relationship("gdp_per_person", "inflation", country="Japan").text
    assert "not the best measure of growth" in pm.relationship("inflation", "growth of gdp_per_person", start=1990, end=2019).text


def test_a_table_of_the_student():
    survey = pd.DataFrame({"Country": ["Bolivia", "PER", "Chile", "Japan", "Norway", "Brazil"], "Trust in others": [10, 12, 15, 40, 70, 7]})
    found = pm.relationship("Trust in others", "gdp_per_person", data=survey, year=2019, log="y")
    assert len(found.points) == 6 and found.points.loc["Peru", "x"] == 12 and set(found.sources().data["source"]) > {"your table"}
    years = pm.relationship("study", "grade", data={"year": range(1, 9), "study": [1, 4, 2, 6, 3, 5, 8, 2], "grade": [2, 5, 3, 6, 4, 4, 9, 3]})
    assert years.over_time and years.fit.count == 8


@pytest.mark.parametrize("call, told", [
    ('"inflaton", "growth"', "Did you mean 'inflation'"), ('"growth", "growth"', "same variable"), ('"growth", "debt", countries="Bolivia"', "needs a list"),
    ('"growth", "debt", year=2019, start=2000', "not both"), ('"growth", "debt", log="x"', "above zero"), ('"growth", "debt", end=2019', "first year too"),
    ('"growth", "debt", countries=["Bolivia", "Peru"]', "at least 5"), ('"growth", "debt", country="Bolivia", year=2019', "every year is one point"), ('"growth", "debt", log="z"', 'log is "x"'),
])  # fmt: skip
def test_a_wrong_call_gets_help(call, told):
    with pytest.raises(ValueError, match=told):
        eval(f"pm.relationship({call})", {"pm": pm})  # noqa: S307


# What all of them share ---------------------------------------------------------------------------------------


@pytest.mark.parametrize("name", [i for i, one in STUDIES.items() if one.from_library])
def test_the_commands_of_a_study(name):
    study = pm.relationship("growth", "inflation", country="Japan") if name == "relationship" else getattr(pm, name)("Japan")
    assert isinstance(study, Study) and study._repr_html_() and repr(study).startswith(study.title)
    for g in study.graphs:
        graph = study.plot(g)
        assert "Data: " in graph._picture.source and "—" not in graph.text + graph._picture.source
        assert study.plot(g.replace(" ", "_")).title == graph.title
    for t in study.tables:
        assert study.table(t)._repr_html_()
    assert len(study.data) and study.sources().data["source"].str.len().min() > 0
    for wrong in (lambda: study.plot("no such graph"), lambda: study.table("no such table")):
        with pytest.raises(ValueError, match="It has: "):
            wrong()
    with pytest.raises(AttributeError, match="study"):
        study.change(s=1)
    for g in study.worlds:
        assert "Bolivia" in study.plot(g, country="Bolivia").title + study.plot(g, country="Bolivia").text


def test_the_pages_show_every_graph():
    """Each named graph stands in the help, and the pages show nearly all of them."""
    for page in STUDIES.values():
        code = "\n".join(source for _, _, source in page.graphs)
        assert ".plot(" in code and page.own and page.care and page.yours and ".sources()" in code
        assert "—" not in "".join([page.idea, page.own_words, *page.care, *(w for _, w, _ in page.graphs)])
