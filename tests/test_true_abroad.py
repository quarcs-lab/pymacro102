"""True data in the models of trade, foreign debt, exchange rates, consumption, investment, and shares. The numbers are calculated a second time from the files, without the library."""

from __future__ import annotations

import csv
from collections import defaultdict
from importlib.resources import files
from math import prod

import pytest

import pymacro102 as pm


def rows(name: str) -> dict[str, dict[int, dict[str, float]]]:
    """A file of the package, read without pandas: found["Bolivia"][2000]["exports"]."""
    found: dict = defaultdict(dict)
    with (files("pymacro102") / "datasets" / f"{name}.csv").open(encoding="utf-8", newline="") as file:
        for r in csv.DictReader(file):
            found[r.get("country", "United States")][int(r["year"])] = {k: float(v) for k, v in r.items() if k not in ("country", "code", "year") and v}
    return found


PENN, BANK, IMF, RATES, STATES = (rows(i) for i in ("penn", "world_bank", "imf", "rates", "united_states"))
US = "United States"
THREE = ["Bolivia", "Japan", US]
near = lambda v, **more: pytest.approx(v, **({"rel": 1e-3, "abs": 1e-7} | more))  # noqa: E731


def mean(values) -> float:
    values = list(values)
    return sum(values) / len(values)


def deflator(country: str, year: int) -> float:
    """The accounts of Bolivia have a new base in 2017, so consumer prices stand there."""
    return BANK[country][year]["inflation" if (country, year) == ("Bolivia", 2017) else "deflator_inflation"]


def percent(x: float) -> str:
    return f"{round(x, 1):g} percent".replace("-", "−")


# Foreign debt -------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("country", THREE)
def test_foreign_debt_takes_trade_and_growth_from_the_files(country):
    m = pm.foreign_debt(country=country)
    years = range(2001, 2025)
    g = {y: (1 + IMF[country][y]["growth"] / 100) * (1 + deflator(country, y) / 100) - 1 for y in years}
    nx = {y: BANK[country][y]["net_exports"] for y in years}
    begin = STATES[US][2000]["foreign_assets"] if country == US else 0
    assert (m.nx, m.g, m.r, m["f"]) == (near(mean(nx.values()) / 100), near(prod(1 + v for v in g.values()) ** (1 / len(g)) - 1), 0, near(begin / 100))
    trade = account = begin
    for y in years:
        trade, account = trade / (1 + g[y]) + nx[y], account / (1 + g[y]) + IMF[country][y]["current_account"]
    graph = m.plot("data")
    assert percent(account) in graph.text
    assert percent(STATES[US][2024]["foreign_assets"] if country == US else trade) in graph.text
    line = next(i for i in graph._picture.data if i.get("line", {}).get("dash") == "dot")
    assert line["y"][-1] == pytest.approx(trade, abs=0.006)


def test_only_the_united_states_have_net_foreign_assets():
    assert "f0 = -0.15 is the net foreign assets" in pm.foreign_debt(country=US).plot()._picture.source
    japan = pm.foreign_debt(country="Japan", f0=0.5, r=0.02)  # no data set these two, so the student can
    assert (japan["f"], japan.r) == (0.5, 0.02) and "no net foreign assets" in repr(japan.sources())
    with pytest.raises(ValueError, match="f0 comes from the data"):
        pm.foreign_debt(country=US, f0=0)
    with pytest.raises(ValueError, match="needs a real country"):
        pm.foreign_debt().plot("data")


def test_the_break_in_the_accounts_of_bolivia_is_told():
    """In 2017 the deflator jumps by 30 percent. The two sources of investment differ before this year, and agree after it."""
    ratio = {y: BANK["Bolivia"][y]["investment"] / IMF["Bolivia"][y]["total_investment"] for y in range(2010, 2025)}
    assert max(ratio[y] for y in range(2010, 2017)) < 0.92 and min(ratio[y] for y in range(2017, 2025)) > 0.995
    for m in (pm.foreign_debt(country="Bolivia"), pm.investment(country="Bolivia")):
        assert "In 2017, the deflator of the World Bank jumps by 30 percent" in m.plot()._picture.source
    assert "jumps" not in pm.foreign_debt(country="Bolivia", end=2016).plot()._picture.source


def test_the_words_about_debt_use_the_name_of_the_rate():
    assert "higher than the interest rate" in pm.government_debt().plot().text
    assert "higher than the return on foreign assets" in pm.foreign_debt().plot().text


# The exchange rate --------------------------------------------------------------------------------------------


@pytest.mark.parametrize("country", ["Bolivia", "Japan", "Germany"])
def test_exchange_rate_compares_a_country_with_the_united_states(country):
    m = pm.exchange_rate(country=country)
    years = range(2001, 2024)
    index = lambda c: prod(1 + BANK[c][y]["inflation"] / 100 for y in years)  # noqa: E731
    assert (m["π"], m["π_w"]) == (near(index(country) ** (1 / 23) - 1), near(index(US) ** (1 / 23) - 1))
    last = PENN[country][2023]
    assert near(100 * last["price_level"] * last["exchange_rate"]) == m.P and m.P_w == 100
    assert (m.i, m.i_w) == (near(RATES[country][2023]["short_rate"] / 100), near(RATES[US][2023]["short_rate"] / 100))
    assert m["E_bar"] == near(1 / (last["price_level"] * last["exchange_rate"]), rel=2e-3)
    true, told = 100 * PENN[country][2000]["exchange_rate"] / last["exchange_rate"], 100 * index(US) / index(country)
    text = m.plot("data").text
    for value in (true, told):
        assert f"{round(abs(value - 100), 1):g} percent {'more' if value > 100 else 'fewer'}" in text


def test_exchange_rate_without_an_interest_rate_keeps_both_values_of_the_book():
    kenya = pm.exchange_rate(country="Kenya")
    assert kenya.i == kenya.i_w == 0.05 and "From the book: i = 0.05, i_w = 0.05, and n = 1" in kenya.plot()._picture.source
    with pytest.raises(ValueError, match="needs another country"):
        pm.exchange_rate(country=US)
    with pytest.raises(ValueError, match="left out here"):
        pm.exchange_rate(country="Zimbabwe")


def test_a_new_currency_leaves_no_jump_in_the_usual_years():
    """The euro came in 1999, and the exchange rates of the file are in euros before it too."""
    for country in ("Germany", "Italy", "Spain", "Greece"):
        rates = [PENN[country][y]["exchange_rate"] for y in range(1995, 2006)]
        assert all(0.7 < b / a < 1.4 for a, b in zip(rates, rates[1:], strict=False)), country


# A fixed exchange rate ----------------------------------------------------------------------------------------


def test_the_peg_of_bolivia():
    m = pm.currency_peg(country="Bolivia", start=2012)
    years = range(2012, 2024)
    own, theirs = (mean(RATES[c][y]["short_rate"] for y in years) / 100 for c in ("Bolivia", US))
    assert (m.i_w, m.fall, m.E_fix) == (near(theirs), near(1 - (1 + theirs) / (1 + own)), near(1 / PENN["Bolivia"][2023]["exchange_rate"]))
    assert m["i"] == near(own, rel=5e-3)  # with this fall, the model gives the true average
    assert len({round(PENN["Bolivia"][y]["exchange_rate"], 3) for y in years}) == 1
    graph = m.plot("data")
    assert "was fixed: 6.91 units" in graph.text and "do not separate them" in graph.text
    lost = next(i for i in graph._picture.data if i.get("line", {}).get("dash") == "dash" and "loss" in str(i.get("hovertemplate")))
    assert max(abs(v) for v in lost["y"]) < 0.5


def test_a_country_with_a_lower_rate_and_no_peg():
    japan = pm.currency_peg(country="Japan")
    text = japan.plot("data").text
    assert japan.fall == 0 and "was not fixed" in text and "below the one of the United States" in japan.plot()._picture.source
    with pytest.raises(ValueError, match="nothing about the short-term interest rate"):
        pm.currency_peg(country="Kenya")


# Trade ----------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("country", THREE)
def test_trade_over_the_years(country):
    years = [y for y, r in BANK[country].items() if {"exports", "imports"} <= set(r) and y >= 1960]
    text = pm.trade().plot("data", country=country).text
    for y in (min(years), max(years)):
        both = BANK[country][y]["exports"] + BANK[country][y]["imports"]
        assert f"{round(both, 1):g} percent" in text and str(y) in text
    with pytest.raises(TypeError):
        pm.trade(country=country)


# Consumption -----------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("country, first", [("Bolivia", 1995), ("Japan", 1990), (US, 1990)])
def test_consumption_grows_income_for_ten_years(country, first):
    m = pm.consumption(country=country)
    person = {y: PENN[country][y]["real_gdp"] / PENN[country][y]["population"] for y in (1990, 2023)}
    assert m.y_future == near((person[2023] / person[1990]) ** (10 / 33))
    real = mean((1 + RATES[country][y]["short_rate"] / 100) / (1 + BANK[country][y]["inflation"] / 100) - 1 for y in range(first, 2024))
    assert near((1 + real) ** 10 - 1, abs=1e-6) == m.R
    assert pm.consumption(country=country, y_today=2).y_future == near(2 * m.y_future)


def test_saving_does_not_fall_with_growth_in_the_data():
    points = {}
    for c, r in RATES.items():
        saved = [r[y]["household_saving"] for y in range(2000, 2023) if "household_saving" in r.get(y, {})]
        if len(saved) >= 0.9 * 23 and c in PENN and PENN[c][2022]["population"] >= 1:
            a, b = (PENN[c][y]["real_gdp"] / PENN[c][y]["population"] for y in (2000, 2022))
            points[c] = (100 * ((b / a) ** (1 / 22) - 1), mean(saved))

    def correlation(names) -> float:
        x, y = zip(*(points[i] for i in names), strict=True)
        mx, my = mean(x), mean(y)
        return sum((a - mx) * (b - my) for a, b in zip(x, y, strict=True)) / (sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y)) ** 0.5

    graph = pm.consumption().plot("data", country="Japan")
    assert graph.title == f"Growth of income and saving of households in {len(points)} countries"
    assert f"is {correlation(points):.2f}, but it hangs on one country: without China, it is {correlation(set(points) - {'China'}):.2f}".replace("-", "−") in graph.text
    assert f"grew by {points['Japan'][0]:.1f} percent a year, and its households saved {points['Japan'][1]:.1f} percent" in graph.text
    # the line of the model is the model itself, for two periods of ten years
    g = points["Japan"][0] / 100
    assert f"The model says −{abs(100 * pm.consumption(y_future=(1 + g) ** 10, R=0)['saving']):.1f} percent" in graph.text
    assert "nothing about the saving of households in Bolivia" in pm.consumption(country="Bolivia").plot("data").text
    with pytest.raises(ValueError, match="not complete for Bolivia"):
        pm.consumption().plot("data", country="Bolivia")


# Investment -------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("country, first", [("Bolivia", 1995), ("Japan", 1990), (US, 1990)])
def test_investment_takes_the_rate_the_tax_and_capital(country, first):
    m = pm.investment(country=country)
    real = {y: (1 + RATES[country][y]["short_rate"] / 100) / (1 + deflator(country, y) / 100) - 1 for y in range(first, 2025)}
    assert near(mean(real[y] for y in range(first, 2024)), abs=1e-6) == m.R
    assert m.g_K == near((PENN[country][2023]["real_capital"] / PENN[country][1990]["real_capital"]) ** (1 / 33) - 1)
    taxes = {y: r["corporate_tax"] / 100 for y, r in RATES[country].items() if "corporate_tax" in r and y <= 2024}
    assert ("τ" in m._numbers) == bool(taxes)
    if taxes:
        assert m["τ"] == near(mean(v for y, v in taxes.items() if y <= 2023))
    assert near(m["K*"]) == m.K and pm.investment(country=country, K=0.5).K == 0.5
    years = range(2000 if taxes else 1995, 2025)
    cost = [100 * (real[y] + 0.08) / (1 - taxes.get(y, 0)) for y in years]
    graph = m.plot("data")
    line = next(i for i in graph._picture.data if "user cost" in str(i.get("hovertemplate")) and i["line"].get("dash") is None)
    scene = [pm._live.Scene(graph._engine, graph._before, graph._state).resolve(v) for v in line["y"]]
    assert scene == [near(v, abs=1e-3) for v in cost]
    assert f"lies between {round(min(cost), 1):g} and {round(max(cost), 1):g} percent".replace("-", "−") in graph.text


def test_a_real_rate_below_zero_stays_out_of_the_model():
    m = pm.investment(country="Russia")
    assert m.R == 0.02 and "This model needs a rate above zero, so R stays at the value of the book" in repr(m.sources())
    assert pm.investment(country="Russia", R=0.03).R == 0.03
    with pytest.raises(ValueError, match="comes? from the data"):
        pm.investment(country="Japan", tau=0.3)


# The price of a share -----------------------------------------------------------------------------------------------


@pytest.mark.parametrize("country, last", [("Bolivia", 2025), ("Japan", 2025), (US, 2024)])
def test_stock_price_takes_the_growth_of_gdp(country, last):
    m = pm.stock_price(country=country)
    g = prod(1 + IMF[country][y]["growth"] / 100 for y in range(1991, last + 1)) ** (1 / (last - 1990)) - 1
    assert m.g == near(g) and m.R == 0.05 and m["p_s"] == near(3 / (0.05 - g), rel=2e-3)
    if country == "Bolivia":
        with pytest.raises(ValueError, match="nothing about the real share price index"):
            m.plot("data")
        return
    prices = {y: RATES[country][y]["share_prices"] for y in (1990, last)}
    rise = 100 * ((prices[last] / prices[1990]) ** (1 / (last - 1990)) - 1)
    assert f"real share prices in {'the ' if country == US else ''}{country} rose by {round(rise, 1):g} percent a year, and real GDP rose by {round(100 * g, 1):g} percent a year" in m.plot("data").text


def test_growth_above_the_return_has_no_price():
    with pytest.raises(ValueError, match=r"Choose a higher R in the same call, such as pm.stock_price\(country='China', R=0.13\)"):
        pm.stock_price(country="China")
    assert pm.stock_price(country="China", R=0.13)["p_s"] > 0


# All of them ----------------------------------------------------------------------------------------------------------

YEARS = list(range(2015, 2024))
OWN = {
    "year": YEARS, "net_exports": [-2.0] * 9, "current_account": [-1.0] * 9, "growth": [2.0] * 9, "deflator_inflation": [2.0] * 9, "inflation": [3.0] * 9,
    "exchange_rate": [10.0] * 9, "price_level": [0.5] * 9, "short_rate": [4.0] * 9, "real_gdp": [100 * 1.02**k for k in range(9)], "population": [10.0] * 9,
    "investment": [20.0 + k % 3 for k in range(9)], "corporate_tax": [25.0] * 9, "real_capital": [300 * 1.03**k for k in range(9)], "share_prices": [100 * 1.05**k for k in range(9)],
}  # fmt: skip


def test_the_table_of_a_student():
    debt = pm.foreign_debt(data=OWN, country="My country")
    assert (debt.nx, debt.g) == (near(-0.02), near(1.02**2 - 1))
    money = pm.exchange_rate(data=OWN, country="My country")
    assert (money.P, money["π"], money.i) == (near(500), near(0.03), near(0.04))
    peg = pm.currency_peg(data=OWN, country="My country")
    assert peg.E_fix == near(0.1) and peg["i"] == near(0.04, rel=5e-3)
    home = pm.consumption(data=OWN, country="My country")
    assert (home.y_future, home.R) == (near(1.02**10), near((1.04 / 1.03) ** 10 - 1))
    firm = pm.investment(data=OWN, country="My country")
    assert (firm.R, firm["τ"], firm.g_K) == (near(1.04 / 1.02 - 1), near(0.25), near(0.03))
    share = pm.stock_price(data=OWN, country="My country")
    assert share.g == near(0.02)
    for m in (debt, money, peg, firm, share):
        assert "your table" in m.plot("data")._picture.source and "nan" not in m.plot("data").text
    with pytest.raises(ValueError, match="It has no"):
        pm.currency_peg(data={"year": [2020, 2021], "short_rate": [1, 2]})


@pytest.mark.parametrize("text, country, letters", [
    ("y_today = 1, y_future = 5, f_today = 0, R = 0.05, beta = 1\nX = f_today + y_today + y_future / (1 + R)\nc_today = X / (1 + beta)", "Japan", ("y_future", "R")),
    ("R = 0.02, d = 0.08, gpk = 0, tau = 0.2, A = 0.3, L = 1\nuc = (R + d - gpk) / (1 - tau)\nK* = L (A / (3 uc))^(3/2)", "Japan", ("R", "τ")),
    ("dividend = 3, R = 0.05, g = 0\np_s = dividend / (R - g)", "Japan", ("g",)),
    ("f0 = 0, nx = -0.03, g = 0.04, r = 0\nΔf = (r - g) / (1 + g) × f + nx", US, ("nx", "g", "f")),
    ("P = 100, P_w = 100, i = 0.06, i_w = 0.05, n = 1\nE_bar = P_w / P\nE = E_bar ((1 + i) / (1 + i_w))^n", "Japan", ("P", "i", "i_w")),
    ("i_w = 0.05, fall = 0.1, P_w = 92, E_fix = 0.92\nE_e = E_fix (1 - fall)\ni = (1 + i_w) E_fix / E_e - 1", "Bolivia", ("i_w", "fall", "E_fix")),
])  # fmt: skip
def test_the_typed_forms(text, country, letters):
    name = ("consumption", "investment", "stock_price", "foreign_debt", "exchange_rate", "currency_peg")[[t in text for t in ("beta", "gpk", "dividend", "f0", "E_bar", "E_fix")].index(True)]
    typed, fast = getattr(pm.learn, name)(text, country=country), getattr(pm, name)(country=country)
    assert {i: typed[i] for i in letters} == {i: fast[i] for i in letters}
    assert "where it comes from" in repr(typed.sources()) and typed.name == country
    assert typed.plot("data").text == fast.plot("data").text  # a number that nobody typed comes from the data there


@pytest.mark.parametrize("name", ["foreign_debt", "exchange_rate", "currency_peg", "investment", "stock_price"])
def test_the_same_graph_from_both_calls(name):
    make = getattr(pm, name)
    assert make().plot("data", country="Japan").text == make(country="Japan").plot("data").text
    title = make(country="Bolivia" if name == "foreign_debt" else "Germany", start=2005).plot("data", country="Japan").title
    assert "2005" in title and "Japan" in title


def test_no_word_of_cause_and_no_dash():
    for call in ('foreign_debt(country="Japan")', 'exchange_rate(country="Japan")', 'currency_peg(country="Bolivia", start=2012)', 'consumption(country="Japan")', 'investment(country="Japan")', 'stock_price(country="Japan")', "trade()"):
        graph = eval(f"pm.{call}").plot("data")
        words = f"{graph.text} {graph._picture.source}"
        assert "—" not in words and "'" not in words and "caused" not in words and "leads to" not in words, call
