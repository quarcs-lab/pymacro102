"""True data in the models of the short run. The numbers are calculated a second time from the files, without the library and without pandas."""

from __future__ import annotations

import csv
from collections import defaultdict
from importlib.resources import files
from math import exp, log, sqrt

import pytest

import pymacro102 as pm


def rows(name: str) -> dict[str, dict[int, dict[str, float]]]:
    found: dict = defaultdict(dict)
    with (files("pymacro102") / "datasets" / f"{name}.csv").open(encoding="utf-8", newline="") as file:
        for r in csv.DictReader(file):
            found[r.get("country", "United States")][int(r["year"])] = {k: float(v) for k, v in r.items() if k not in ("country", "code", "year") and v}
    return found


PENN, BANK, IMF, RATES, USA = rows("penn"), rows("world_bank"), rows("imf"), rows("rates"), rows("united_states")["United States"]


def hp(y: list[float], smooth: float = 100) -> list[float]:
    """The trend of Hodrick and Prescott, from its first-order conditions, by plain elimination."""
    n = len(y)
    a = [[0.0] * n + [v] for v in y]
    for i in range(n):
        a[i][i] += 1
    for t in range(n - 2):
        w = {t: 1, t + 1: -2, t + 2: 1}
        for i, p in w.items():
            for j, q in w.items():
                a[i][j] += smooth * p * q
    for i in range(n):
        for k in range(i + 1, min(n, i + 3)):
            f = a[k][i] / a[i][i]
            for j in range(i, n + 1):
                a[k][j] -= f * a[i][j]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (a[i][n] - sum(a[i][j] * x[j] for j in range(i + 1, n))) / a[i][i]
    return x


def real_gdp(country: str) -> dict[int, float]:
    """The growth rates of the IMF, and before them the ones of the Penn World Table."""
    first = min(y for y, r in PENN[country].items() if "real_gdp" in r)
    path = {first: 1.0}
    for y in range(first + 1, 2026):
        g = IMF[country].get(y, {}).get("growth")
        if g is None:
            g = 100 * (PENN[country][y]["real_gdp"] / PENN[country][y - 1]["real_gdp"] - 1)
        path[y] = path[y - 1] * (1 + g / 100)
    return path


def distance(path: dict[int, float]) -> dict[int, float]:
    """Percent from the own trend."""
    years = sorted(path)
    return {y: 100 * (path[y] / exp(t) - 1) for y, t in zip(years, hp([log(path[y]) for y in years]), strict=True)}


def gap(country: str) -> dict[int, float]:
    if country == "United States":
        return {y: r["short_run_output"] for y, r in USA.items() if y >= 1949}
    official = {y: r["output_gap"] for y, r in RATES[country].items() if "output_gap" in r}
    return official or distance(real_gdp(country))


def real_rate(country: str) -> dict[int, float]:
    return {y: r["short_rate"] - BANK[country][y]["inflation"] for y, r in RATES[country].items() if "short_rate" in r and "inflation" in BANK[country].get(y, {})}


def correlation(x: list[float], y: list[float]) -> float:
    a, b = sum(x) / len(x), sum(y) / len(y)
    return sum((i - a) * (j - b) for i, j in zip(x, y, strict=True)) / sqrt(sum((i - a) ** 2 for i in x) * sum((j - b) ** 2 for j in y))


def said(value: float, digits: int = 1) -> str:
    return f"{round(value, digits):g}".replace("-", "−")


THREE = ["Bolivia", "Japan", "United States"]

# The IS curve -------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("country", THREE)
def test_the_points_of_the_is_curve(country):
    g = pm.is_curve().plot("data", country=country)
    r, y = real_rate(country), gap(country)
    years = sorted(set(r) & set(y))
    x, z = [r[t] for t in years], [y[t] for t in years]
    c = correlation(x, z)
    slope = c * sqrt(sum((v - sum(z) / len(z)) ** 2 for v in z) / sum((v - sum(x) / len(x)) ** 2 for v in x))
    for text in (f"one of {len(years)} years", f"between {years[0]} and {years[-1]}", f"{abs(slope):.2f}".rstrip("0") + f" points {'higher' if slope > 0 else 'lower'}", f"describes {round(100 * c * c)} percent"):
        assert text in g.text, (text, g.text)
    assert "not the IS curve" in g.text


def test_the_numbers_of_the_is_curve_stay_the_ones_of_the_book():
    assert pm.is_curve().R == 5 and pm.is_curve().true is None
    with pytest.raises(TypeError):
        pm.is_curve(country="Japan")
    with pytest.raises(ValueError, match="not complete for Kenya"):
        pm.is_curve().plot("data", country="Kenya")
    assert "x" in [s["letter"] for s in pm.is_curve(x=0.3).plot("data")._picture.sliders]


# The IS/MP diagram ---------------------------------------------------------------------------------------------


@pytest.mark.parametrize("country, year", [("Bolivia", 2010), ("Japan", 1990), ("United States", 2007)])
def test_the_diagram_of_one_year(country, year):
    m = pm.is_mp(country=country, year=year)
    i, p = RATES[country][year]["short_rate"], BANK[country][year]["inflation"]
    assert (m.i, m["π"]) == (pytest.approx(i, rel=1e-3), pytest.approx(p, rel=1e-3)) and (m.a, m.b, m.r_bar) == (0, 2, 5)
    assert m.Y_tilde == pytest.approx(-2 * (i - p - 5), abs=0.02)
    g, r, y = m.plot("data"), real_rate(country), gap(country)
    years = sorted(set(r) & set(y))
    c = correlation([-r[t] for t in years], [y[t] for t in years])
    assert f"is {said(c, 2)}, over {len(years)} years" in g.text
    assert f"in the data it is {said(y[year])} percent" in g.text


def test_the_last_year_is_the_usual_one():
    last = max(real_rate("Japan"))
    assert f"of {last}" in repr(pm.is_mp(country="Japan").sources())
    assert f"the inflation of {last}, the model says" in pm.is_mp(country="United States").plot("data", country="Japan").text
    assert "the inflation of 2000, the model says" in pm.is_mp(country="United States", year=2000).plot("data", country="Japan").text


def test_a_rate_a_little_below_zero_is_possible_only_in_the_data():
    m = pm.is_mp(country="Germany", year=2018)
    assert m.i < 0 and m.plot().text and m.change(a=1).i == m.i
    for call in (lambda: pm.is_mp(i=-0.3), lambda: pm.is_mp(country="Japan").change(i=-0.3), lambda: pm.deflationary_spiral(i_bar=-0.3)):
        with pytest.raises(ValueError, match="cannot"):
            call()


# The AS/AD framework ---------------------------------------------------------------------------------------------


@pytest.mark.parametrize("country, start, end", [("Bolivia", 2009, 2015), ("Japan", 1991, 1998), ("United States", 1979, 1986)])
def test_the_loop_of_the_data(country, start, end):
    m = pm.as_ad(country=country, start=start, end=end)
    before = BANK[country][start - 1]["inflation"]
    assert m["past π"] == pytest.approx(before, rel=1e-3) and m["π_bar"] == 2 and m.o == m.a == 0
    y, text = gap(country), m.plot("data").text
    path, inflation, output = [], before, 0.0
    for _ in range(start, end + 1):  # Y = −b m (π − 2) and π = past π + Y, with b m = 1
        output = -(inflation - 2) / 2
        inflation += output
        path.append(output)
    lowest = min(range(start, end + 1), key=y.get)
    for one in (
        f"from {said(before)} percent in {start - 1} to {said(BANK[country][end]['inflation'])} percent in {end}", f"lowest in {lowest}, at {said(y[lowest])} percent",
        f"it was {said(sum(y[t] for t in range(start, end + 1)))} percent", f"is {said(inflation)} percent, and short-run output adds up to {said(sum(path))} percent",
    ):  # fmt: skip
        assert one in text, (one, text)


def test_the_shocks_of_the_student_stay():
    m = pm.as_ad(country="United States", start=1979, end=1986, o=3, name="America")
    assert m.o == 3 and m.name == "America" and m.true.country == "United States"
    assert "until you move" not in m.plot("data").text
    with pytest.raises(ValueError, match="change it afterwards"):
        pm.as_ad(country="Japan", pi_start=3)
    with pytest.raises(ValueError, match="up to 30"):
        pm.as_ad(country="Japan", start=1986, end=2024).plot("data")
    assert "2020 to 2025" in pm.as_ad(country="Japan").plot("data").title


# The deflationary spiral -----------------------------------------------------------------------------------------


def test_the_stuck_rate_of_japan():
    m = pm.deflationary_spiral(country="Japan", start=1998, end=2003)
    rate, inflation = RATES["Japan"][1998]["short_rate"], BANK["Japan"][1997]["inflation"]
    assert m.i_bar == pytest.approx(rate, rel=1e-3) and m["past π"] == pytest.approx(inflation, rel=1e-3)
    y = gap("Japan")
    for _ in range(1998, 2004):
        output = -(rate - inflation - 2)
        inflation += output / 2
    text = m.plot("data").text
    assert f"to {said(inflation)} percent in 2003, and short-run output is {said(output)} percent" in text
    assert f"inflation of Japan is {said(BANK['Japan'][2003]['inflation'])} percent in 2003, and short-run output is {said(y[2003])} percent" in text
    need = y[1998] + rate - BANK["Japan"][1997]["inflation"] - 2
    assert f"Move a to about {said(need)}" in text
    assert m.change(a=round(need, 2)).Y_tilde == pytest.approx(y[1998], abs=0.02)


def test_the_first_year_near_zero():
    for country in ("Bolivia", "Japan", "United States"):
        first = min(y for y, r in RATES[country].items() if y >= 1990 and r.get("short_rate", 9) < 1)
        assert f"of {first}, the first year" in repr(pm.deflationary_spiral(country=country).sources())
    with pytest.raises(ValueError, match="choose the first year yourself"):
        pm.deflationary_spiral(country="Mexico")


def test_the_great_depression_uses_the_deflator_and_says_that_output_is_a_rough_estimate():
    m = pm.deflationary_spiral(country="United States", start=1931, end=1933)
    assert m["past π"] == pytest.approx(USA[1930]["deflator_inflation"], rel=1e-3) and m.i_bar == 2
    assert pm.deflationary_spiral(country="United States", start=1931, end=1933, i_bar=5).i_bar == 5  # no data measure it here
    g = m.plot("data")
    assert "rough estimate of the book" in g._picture.source and "GDP deflator" in g._picture.source and "Congressional" not in g._picture.source
    assert f"short-run output is {said(USA[1933]['short_run_output'])} percent" in g.text
    with pytest.raises(ValueError, match="from 1931"):
        pm.deflationary_spiral(country="United States", start=1929)


# The open economy -------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("country, partner, start, end", [("Japan", "United States", 1981, 1986), ("Bolivia", "United States", 2022, 2024), ("Bolivia", "Brazil", 2016, 2019), ("United States", "Germany", 2011, 2015)])
def test_the_interest_rate_abroad(country, partner, start, end):
    m = pm.open_economy(country=country, partner=None if partner in ("United States", "Germany") else partner, start=start, end=end)
    r, n = real_rate(partner), end - start + 1
    change = sum(r[t] for t in range(start, end + 1)) / n - r[start - 1]
    before = BANK[country][start - 1]["inflation"]
    assert m.R_w == pytest.approx(5 + change, rel=1e-3) and m["years of a"] == n and m["past π"] == pytest.approx(before, rel=1e-3) and m.r_bar == 5
    inflation = before
    for _ in range(n):  # b = 2, m = 0.5, nu = 1
        inflation = (inflation + change + 2) / 2
    net = change - 0.5 * (inflation - 2)
    nx = {t: BANK[country][t]["net_exports"] for t in (start - 1, end)}
    text = m.plot("data").text
    assert f"from {said(nx[start - 1])} to {said(nx[end])} percent of GDP" in text
    assert f"they are {said(abs(net))} percent of potential output {'higher' if net > 0 else 'lower'} in {end}" in text


def test_the_country_abroad_is_another_one():
    with pytest.raises(ValueError, match="another one"):
        pm.open_economy(country="Japan", partner="Japan")
    with pytest.raises(ValueError, match="no real interest rate of Kenya"):
        pm.open_economy(country="Japan", partner="Kenya")
    with pytest.raises(ValueError, match="change them afterwards"):
        pm.open_economy(country="Japan", R_w=7, years=4)
    assert "Brazil" in repr(pm.open_economy(country="Bolivia", partner="Brazil").plot("data", country="Peru")._picture.source)


# Productivity -----------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("country, year", [("Bolivia", 2020), ("Japan", 2023), ("United States", 2009)])
def test_the_shock_of_the_dsge_model(country, year):
    output = real_gdp(country)
    level = {y: r["productivity"] for y, r in PENN[country].items() if "productivity" in r and y in output}
    a, y = distance(level), distance({t: output[t] for t in level})
    years = sorted(a)
    left = sum(a[t] * a[t - 1] for t in years[1:]) / sum(a[t] ** 2 for t in years[:-1])
    m = pm.dsge(country=country, year=year)
    assert pytest.approx(1 + a[year] / 100, abs=1e-5) == m.A and m["ρ"] == pytest.approx(left**0.25, abs=1e-4) and m.K == 1
    assert f"{said(abs(a[year]))} percent {'above' if a[year] > 0 else 'below'} its own trend" in repr(m.sources())
    text = m.plot("data").text
    c = correlation([a[t] for t in years], [y[t] for t in years])
    assert f"The correlation of the two is {said(c, 2)}, over {len(years)} years" in text and "does not say" in text
    assert m["Y*"] / pm.dsge()["Y*"] == pytest.approx(m.A**1.5)  # the dotted line of the graph


def test_the_same_with_a_year_that_the_data_do_not_have():
    with pytest.raises(ValueError, match="not for 2030"):
        pm.dsge(country="Japan", year=2030)
    with pytest.raises(ValueError, match="needs at least 15 years"):
        pm.dsge(country="Nepal")
    with pytest.raises(ValueError, match="do not have both"):
        pm.is_mp(country="Bolivia", year=1980)
    with pytest.raises(ValueError, match="no short-term interest rate"):
        pm.is_mp(country="Kenya")


# The table of a student, and the typed models ------------------------------------------------------------------------

MINE = {"year": [2019, 2020, 2021, 2022, 2023], "short_rate": [2.0, 0.5, 0.5, 3.0, 5.5], "inflation": [1.8, 0.9, 3.5, 7.9, 4.2], "output_gap": [0.5, -4.8, -0.5, 1.2, 0.6], "net_exports": [1.0, 2.0, 1.0, 0.0, -1.0]}


def test_the_table_of_a_student():
    m = pm.is_mp(data=MINE, country="My country", year=2021)
    assert (m.i, m["π"]) == (0.5, 3.5) and "Data: your table" in m.plot("data")._picture.source
    m = pm.as_ad(data=MINE)
    assert m["past π"] == 1.8 and "from 1.8 percent in 2019 to 4.2 percent in 2023" in m.plot("data").text
    m = pm.deflationary_spiral(data=MINE)
    assert m.i_bar == 0.5 and m["past π"] == 1.8 and m.plot("data").text
    m = pm.open_economy(data=MINE)
    assert m["past π"] == 1.8 and "from 1 to −1 percent of GDP" in m.plot("data", sliders=["b_nx"]).text
    years = list(range(2000, 2020))
    m = pm.dsge(data={"year": years, "productivity": [100 + i + (3 if i == 10 else 0) for i in range(20)]}, year=2010)
    assert m.A > 1.01
    with pytest.raises(ValueError, match="real_gdp"):
        m.plot("data")
    with pytest.raises(ValueError, match="has no short_rate"):
        pm.is_mp(data={"year": [2020], "inflation": [2]})


def test_a_typed_model_takes_the_same_numbers():
    typed = pm.learn.is_mp("i = 7, pi = 2, a = 0, b = 2, r_bar = 5\nR = i - pi\nY_tilde = a - b (R - r_bar)", country="Germany", year=2018)
    short = pm.is_mp(country="Germany", year=2018)
    assert typed.Y_tilde == pytest.approx(short.Y_tilde) and typed.plot("data").title == short.plot("data").title and typed.plot().text
    typed = pm.learn.as_ad("o = 0, a = 0, pi_bar = 2, m = 0.5, nu = 1, b = 2, r_bar = 2, past pi = 2\nY_tilde = a - b m (pi - pi_bar)\npi = past pi + nu Y_tilde + o", country="Japan", start=1998)
    assert typed["past π"] == pytest.approx(BANK["Japan"][1997]["inflation"], rel=1e-3) and "1997 to 2005" in typed.plot("data").title
    with pytest.raises(ValueError, match="needs a real country"):
        pm.as_ad().plot("data")
