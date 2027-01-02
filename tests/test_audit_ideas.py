"""What nine referees found in the models of growth: Romer, convergence, the augmented Solow model, and both accounts.

Every test has its own formulas, so it does not ask the library whether the library is right.
"""

from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import pytest
from helpers import moved

import pymacro102 as pm

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))


def number(text: str) -> float:
    return float(text.replace("−", "-").replace(",", ""))


def at(graph, year=None, **now):
    return moved(graph, now, year)


def told(graph) -> str:
    return " ".join([graph.text, *(s["text"] for s in graph.steps)])


def sentences(module: str, name: str) -> str:
    return "\n".join(r if isinstance(r, str) else r[1] for r in getattr(__import__("build_notebook"), module)[name])


# Convergence ----------------------------------------------------------------------------------------


def exact_path(y0: float, a: float, rate: float, years: int = 300) -> np.ndarray:
    """Small steps of the Solow equation: x = k̂/k̂*, and output is x^α."""
    x, step, found = y0 ** (1 / a), 0.01, [y0]
    for _ in range(years):
        for _ in range(100):
            f = lambda v: rate * (v**a - v)  # noqa: E731
            k1, k2 = f(x), f(x + step / 2 * f(x))
            k3 = f(x + step / 2 * k2)
            x += step / 6 * (k1 + 2 * k2 + 2 * k3 + f(x + step * k3))
        found.append(x**a)
    return np.array(found)


@pytest.mark.parametrize("start, alpha, n", [(0.25, 1 / 3, 0.01), (0.5, 1 / 3, 0.01), (0.75, 0.6, 0.03), (1.4, 1 / 3, 0.02)])
def test_half_of_the_gap_is_half_of_the_log_gap(start, alpha, n):
    """From 0.25, output is 0.5 after 4.2 years, and this is half of the gap in logs only."""
    graph = pm.convergence(start=start, alpha=alpha, n=n).plot()
    assert "difference in logs" in graph.text
    year, output = (number(i) for i in re.search(r"it takes ([\d.]+) years?, and output is then ([\d.]+) times", graph.text).groups())
    path = exact_path(start, alpha, n + 0.07, 80)
    assert output == pytest.approx(math.sqrt(start), abs=0.006)
    assert np.interp(year, range(81), path) == pytest.approx(math.sqrt(start), abs=0.004)
    labels = [a.text for a in graph.figure.layout.annotations]
    assert any("half of the log gap" in t for t in labels) and not any("half of the gap" in t for t in labels)


def test_an_economy_without_a_gap_has_no_half_life_from_its_start():
    for graph in (pm.convergence(start=1).plot(), at(pm.convergence().plot(), y=1.0), pm.convergence(alpha=0.9, n=0, g=0, d=0.01).plot()):
        assert not any("half of the log gap" in str(a.text) for a in graph.figure.layout.annotations)
        assert not any(t.visible is not False and "half of the log gap" in str(t.hovertemplate) for t in graph.figure.data)
    assert "no gap" in pm.convergence(start=1).plot().text and "alpha" not in pm.convergence(start=1).plot().text


def test_the_steady_state_itself_moves_with_n():
    text = told(pm.convergence().change(n=0.03).plot())
    assert "The steady state itself is another one now" in text and "steady state is the same" not in text


@pytest.mark.parametrize("name, more", [("convergence", {}), ("augmented_solow", {})])
def test_no_steady_state_without_dilution(name, more):
    make = getattr(pm, name)
    for call in (lambda: make(n=-0.02, g=0, d=0.02, **more), lambda: make(g=0, d=0.02).change(n=-0.02)):
        with pytest.raises(ValueError, match="there is no steady state"):
            call()
    graph = make(n=-0.02, g=0.01, d=0.03).plot()
    ends = {s["letter"]: s["values"][0] for s in graph._picture.sliders}
    assert ends["n"] + ends["g"] + ends["d"] > 0
    assert "?" not in at(graph, **{i: ends[i] for i in "ngd"}).text.replace("?", "", 1)


def regressions() -> list[tuple[int, float, float]]:
    table = pm.data("catching up").pivot(index="country", columns="year", values="gdp_per_person")
    found = []
    for start in range(1960, 2010):
        x = np.log(table[start].to_numpy())
        y = (np.log(table[2019].to_numpy()) - x) / (2019 - start)
        slope, constant = np.polyfit(x, y, 1)
        left, far = y - constant - slope * x, x - x.mean()
        error = math.sqrt((far**2 * left**2).sum() * len(x) / (len(x) - 2)) / (far**2).sum()  # robust, HC1
        found.append((start, slope, slope / error))
    return found


def test_a_slope_that_is_not_significant_shows_nothing():
    """No evidence of convergence is no evidence against it. And 1.99 is the right point for 82 degrees of freedom."""
    graph = pm.convergence().plot("countries", country="Bolivia")
    for k, (_, _slope, t) in enumerate(regressions()):
        text = at(graph, year=k).text
        assert ("poorer countries grew faster on average" in text) == (t < -1.989), k
        assert ("richer countries grew faster on average" in text) == (t > 1.989), k
        assert ("these data do not show that poorer countries grew faster or more slowly" in text) == (abs(t) < 1.989), k
        assert "did not grow faster" not in text
    assert "speed of absolute convergence is 0.36 percent" in at(graph, year=40).text
    assert "Oil producers" in graph._picture.source and "average change of the logarithm" in graph._picture.source


def test_a_country_that_became_poorer():
    text = pm.convergence().plot("countries", country="Democratic Republic of the Congo").text
    assert "fell by 1.7 percent a year" in text and "−" not in text
    table = pm.data("catching up").query("country == 'Bolivia'").set_index("year").gdp_per_person
    exact = 100 * math.log(table[2019] / table[2000]) / 19  # 5.049, and not 5.1 after two roundings
    assert f"grew by {round(exact, 1):g} percent" in at(pm.convergence().plot("countries", country="Bolivia"), year=40).text


def test_the_variance_is_about_countries_and_not_about_people():
    graph = pm.convergence().plot("dispersion")
    table = np.log(pm.data("catching up").pivot(index="year", columns="country", values="gdp_per_person").loc[1960:2019].to_numpy())
    spread = table.var(axis=1, ddof=1)
    assert "average incomes of countries" in graph.title and "Each country counts once" in graph._picture.source
    for k in range(50):
        text = at(graph, year=k).text
        assert "equal" not in text
        assert ("closer together" in text) == (spread[-1] < spread[k]) and ("farther apart" in text) == (spread[-1] > spread[k])
        if "This is a small change" in text:
            low, high = 83 * spread[k] / 110.09, 83 * spread[k] / 59.69
            assert low < spread[-1] < high and abs(spread[-1] / spread[k] - 1) < 0.1
        slope = np.polyfit(table[k], table[-1] - table[k], 1)[0]
        assert ("because poorer countries of this sample" in text) == (slope < 0), k


def test_two_percent_is_conditional_convergence():
    for graph in (pm.convergence().plot("speed"), pm.augmented_solow().plot("speed")):
        page = graph._description()
        assert "usual estimate of conditional convergence" in page and "usual estimate in the data" not in page
    text = sentences("NOTEBOOKS", "appE-growth-and-convergence-across-countries")
    assert "**conditional convergence**" in text and "**absolute convergence**" in text and "they did not" not in text


# Romer, and Solow and Romer ------------------------------------------------------------------------


def romer_path(z=1, l=0.1, gamma=0.6, n=0.05, A0=None, years=400) -> np.ndarray:  # noqa: E741
    A, N, y = z * l / n if A0 is None else A0, 1.0, []
    for _ in range(years):
        y.append((1 - l) * A**gamma)
        A, N = A + z * l * N, N * (1 + n)
    return np.array(y)


@pytest.mark.parametrize("old, new", [(0.375, 0.6), (0.1, 0.75), (0.7, 0.5), (0.6, 0.3), (0.1, 0.3), (0.3, 0.1), (0.05, 0.45)])
def test_a_research_share_above_the_best_one(old, new):
    """Above γ / (1 + γ), more research lowers output in every year, and not only at first."""
    text = told(pm.romer(l=old).change(l=new).plot())
    ahead = romer_path(l=new, A0=old / 0.05) > romer_path(l=old)
    always = ahead.all() or not ahead.any()
    assert ("in every year" in text) == always and ("At first, output per person is" in text) == (not always)


@pytest.mark.parametrize("A0, z", [(6, 1.5), (None, 8), (0.5, 0.5), (6, 0.5), (20, 3)])
def test_growth_is_compared_with_the_old_path(A0, z):
    text = told(pm.romer(A0=A0).change(z=z).plot())
    rate = [np.diff(np.log(romer_path(z=v, A0=2 if A0 is None else A0))) for v in (1, z)]
    assert ("growth is higher than without the change" in text) == bool((rate[1] > rate[0]).all())
    assert ("growth is lower than without the change" in text) == bool((rate[1] < rate[0]).all())
    assert "high at first" not in text and "low at first" not in text


def test_the_start_is_no_level_effect():
    for graph in (pm.romer().change(A0=6).plot("growth"), pm.solow_romer().change(K0=1).plot("growth"), pm.solow_romer().change(A0=1).plot("growth")):
        assert "level effect" not in told(graph) and "the level is the same too" in told(graph)
    assert "level effect" in told(pm.romer().change(z=2).plot("growth"))


def test_the_approximation_of_growth_has_a_word():
    for g in ("path", "growth"):
        assert "2.97 percent a year (γ n = 3 percent is the approximation for small rates)" in pm.romer().plot(g).text
        assert f"{100 * (1.04**0.9 - 1):.2f} percent a year (3/2 γ n = 3.6 percent" in pm.solow_romer(gamma=0.6, n=0.04).plot(g).text
        assert "approximation" not in pm.solow_romer().plot(g).text  # with γ = 2/3, both are 3 percent


def test_output_falls_and_does_not_grow_by_a_negative_number():
    for g in ("path", "growth"):
        text = pm.solow_romer(s=0.02, d=0.12, K0=4.35).plot(g).text
        assert "output per person falls by 2.65 percent" in text and "grows by −" not in text


def test_the_commands_of_the_book_figures():
    from model_pages import PAGES

    ratio = {}
    for name in ("romer", "solow_romer"):
        for figure, _, call in PAGES[name].figures:
            model = eval(call.removesuffix(".plot()"), {"pm": pm})  # noqa: S307
            ratio[figure] = model["y*"] / (model._before or model)["y*"]
    assert ratio["Figure 6.3"] == pytest.approx(3.48, abs=0.005) and ratio["Figure 6.4"] == pytest.approx(2.93, abs=0.005)
    assert ratio["Figure 6.8"] == pytest.approx(12**0.5)
    text = sentences("NOTEBOOKS", "ch06-growth-and-ideas")
    assert "3.5 times higher" in text and "Already in year 2" in text
    new, old = romer_path(l=0.35, A0=0.6), romer_path(l=0.03)
    assert new[1] < old[1] and new[2] > old[2]


# The augmented Solow model --------------------------------------------------------------------------


def test_the_gray_curve_is_named_only_when_one_rate_moved():
    graph = pm.augmented_solow().plot("investment rate")
    base = pm.augmented_solow()["y*"]
    assert f"the steady state is now {base * 1.5**0.5:.1f}, and not" in at(graph, s_K=0.3).text  # the Solow model: 1.5 to the power 1/2
    assert "the steady state is now" not in at(graph, s_K=0.3, n=0.02).text
    assert "start at the same point" not in at(graph, s_K=0.3).text


def test_less_investment_means_less_output():
    text = told(pm.augmented_solow().change(s_K=0.1).plot())
    assert "lower output pays for less investment" in text and "higher output pays for more investment" not in text


def test_questions_that_fit_an_economy_without_human_capital():
    calm = pm.augmented_solow(beta=0)
    assert "Raise beta" in calm.plot("investment rate").text and "Lower beta" not in calm.plot("investment rate").text
    assert "closer to it" not in calm.plot("speed").text


# Growth accounting ----------------------------------------------------------------------------------


def test_a_share_of_growth_needs_three_positive_parts():
    graph = pm.growth_accounting().plot()
    values = {s["letter"]: s["values"] for s in graph._picture.sliders}
    chance = np.random.default_rng(3)
    for _ in range(400):
        now = {i: float(chance.choice(v)) for i, v in values.items()}
        text, a = at(graph, **now).text, now["α"]
        parts = (a * now["g_K"], (1 - a) * now["g_L"], now["g_Y"] - a * now["g_K"] - (1 - a) * now["g_L"])
        share = re.search(r"([−\d.]+) percent of all growth", text)
        assert not share or (min(parts) > -1e-9 and number(share[1]) == pytest.approx(100 * parts[2] / now["g_Y"], abs=0.06))
        assert ("productivity falls" in text) == (parts[2] < -0.0005), now
        assert "grows by −" not in text and ("Output falls by" in text) == (now["g_Y"] < -0.005)


def test_the_share_of_all_years_counts_every_year_once():
    """The two commands for one country give the same share, and each year counts once."""
    graph = pm.growth_accounting().plot("countries", country="Bolivia")
    t = pm.data("accounting").query("country == 'Bolivia'").sort_values("year")
    rate = {i: 100 * t[i].pct_change().mean() for i in ("gdp", "capital", "workers")}
    share = 100 * (rate["gdp"] - 0.33 * rate["capital"] - 0.67 * rate["workers"]) / rate["gdp"]
    assert f"From 1971 to 2023, productivity gave {share:.1f} percent of growth" in graph.text
    assert f"{share:.1f} percent of all growth" in pm.growth_accounting(country="Bolivia", start=1971).plot().text


def test_the_words_of_every_country_and_every_bar_in_the_picture():
    graph = pm.growth_accounting().plot("countries", country="China")
    counted = pm.data("accounting").dropna(subset=["gdp", "capital", "workers"]).groupby("country").year.nunique()
    listed = graph._picture.places["list"]
    assert all(counted[one["name"]] == 54 for one in listed) and "Mauritania" not in [one["name"] for one in listed]
    for one in listed:
        text = at(graph, **one["numbers"]).text
        assert "by −" not in text and "gave −" not in text, text
        for a in (0.2, 0.5):
            figure = at(graph, **one["numbers"], α=a).figure
            bars, (low, high) = np.array([figure.data[i].y for i in range(3)]), figure.layout.yaxis.range
            assert np.where(bars > 0, bars, 0).sum(axis=0).max() <= high and np.where(bars < 0, bars, 0).sum(axis=0).min() >= low
    assert "productivity fell by 0.3 percent a year" in pm.growth_accounting().plot("countries", country="Mexico").text


def test_one_share_of_capital_for_real_countries():
    assert pm.growth_accounting(country="China")["α"] == pm.development_accounting(country="Japan")["α"] == 0.33
    assert pm.growth_accounting()["α"] == pytest.approx(1 / 3) and pm.growth_accounting()["g_A"] == pytest.approx(1)
    one = pm.development_accounting(country="Japan").plot().text
    assert "0.438" in one and "a factor of 0.438" in pm.development_accounting().plot("countries", country="Japan").text
    text = pm.growth_accounting(alpha=0.5).plot("countries", country="China").text
    mean = pm.growth_accounting(country="China", start=1990, end=1999)["g_K"]
    assert f"The contribution of capital was {0.5 * mean:.1f}" in text
    assert "share of capital is 0.5." in pm.development_accounting(alpha=0.5).plot("countries")._picture.source


def test_missing_years_and_lost_numbers_have_a_message():
    for call, words in (
        (lambda: pm.growth_accounting(country="South Africa", labor="hours", start=2002, end=2023), "without 2015 and 2016"),
        (lambda: pm.growth_accounting(country="China", start=1970, end=1970), "The first growth rate"),
        (lambda: pm.growth_accounting(country="Bolivia", g_Y=5), r"\.change\(g_Y=5\)"),
        (lambda: pm.growth_accounting(start=1970, end=1980), "a real country"),
        (lambda: pm.development_accounting(country="Bolivia", y=0.5), r"\.change\(y=0.5\)"),
        (lambda: pm.development_accounting(year=1990), "a real country"),
        (lambda: pm.growth_accounting().plot("countries", country="Mauritania"), "no complete data"),
    ):
        with pytest.raises(ValueError, match=words):
            call()


def test_a_country_with_other_numbers_is_no_data():
    for graph, moves in ((pm.growth_accounting(country="China").plot(), {"g_K": 2.0}), (pm.development_accounting(country="Mexico").plot(), {"h": 1.0})):
        assert "with other numbers" not in graph.title and "with other numbers" in at(graph, **moves).title
        assert "with other numbers" not in at(graph, α=0.4).title  # the share of capital is no number of the country
        assert re.search(r"= [\d.]+ is the .* Data: Penn World Table", graph._picture.source)
    twice = pm.growth_accounting(country="China").change(g_K=2).change(alpha=0.4).plot()
    assert "with other numbers" in twice.title and "g_K = 10.67" in twice._picture.source


# Development accounting -----------------------------------------------------------------------------


def test_the_words_about_the_gap_fit_every_position():
    graph = pm.development_accounting().plot()
    values = {s["letter"]: s["values"] for s in graph._picture.sliders}
    chance = np.random.default_rng(5)
    for _ in range(500):
        now = {i: float(chance.choice(v)) for i, v in values.items()}
        a = now["α"]
        capital = now["KY"] ** (a / (1 - a))
        inputs, text = capital * now["h"], at(graph, **now).text
        rest = now["y"] / inputs
        assert ("no gap to explain" in text) == (now["y"] >= 0.9995), now
        if now["y"] < 0.9995:
            assert ("does not explain the gap. The gap comes from the other parts" in text) == (rest >= 0.9995), now
            assert ("more than the whole gap" in text) == (rest < 0.9995 and inputs > 1.0005), now
        assert not re.search(r"percent of the gap", text) or (rest < 1 and inputs < 1 and now["y"] < 1), now


def test_no_question_about_a_gap_that_stays_or_does_not_exist():
    for country in ("Mexico", "Norway", "India", "Japan"):
        text = pm.development_accounting(country=country).plot().text
        assert "How much of the gap is left" not in text and "not as rich" not in pm.development_accounting(country=country).plot().title
    assert "Which parts are above one?" in pm.development_accounting(country="Norway").plot().text


def test_no_share_without_a_gap():
    table = pm.development_accounting(country="Norway")
    assert all(math.isnan(table[i]) for i in ("share_TFP", "share_K", "share_h")) and "no shares" in repr(table.table())
    assert "no shares" not in repr(pm.development_accounting(country="Mexico").table())
    with pytest.raises(ValueError, match="no gap to explain"):
        table.plot(x="alpha", y="share_TFP")
    mexico = pm.development_accounting(country="Mexico")  # the measure of the book, equation (8)
    gap, inputs = 1 / mexico["TFP"], 1 / (mexico["capital"] * mexico["h"])
    assert mexico["share_TFP"] == pytest.approx(gap / (gap + inputs))


def test_what_appendix_d_says_about_poor_countries():
    from pymacro102.models.accounts import relative_to_us

    t = relative_to_us(2023)
    poor = t[t.y < 0.1]
    capital = poor.KY ** (0.33 / 0.67)
    assert abs(capital.median() - 1) < 0.03 and 0.45 < poor.h.median() < 0.55 and (capital * poor.h > 1).sum() == 1
    assert (poor.y / capital / poor.h < np.minimum(capital, poor.h)).all()  # productivity is the smallest part in all of them
    text = sentences("NOTEBOOKS", "appD-growth-and-development-accounting")
    assert "Almost all of them are above it" in text and "also have less capital" not in text


def test_equations_say_something():
    for model in (pm.growth_accounting(), pm.development_accounting(), pm.solow_romer()):
        for _, latex, _ in model.equations().rows:
            left, right = (re.sub(r"[\\, ()]|left|right", "", i) for i in latex.split(" = ", 1))
            assert left != right and not left.startswith("fracKY^"), latex


def test_the_lessons_measure_the_gap_in_the_right_way():
    path = exact_path(0.5, 1 / 3, 0.08, 10)
    text = sentences("NOTEBOOKS", "appE-growth-and-convergence-across-countries")
    assert "half of the log gap" in text
    from build_notebook import LESSONS

    scar, slow = ("\n".join(r for r in LESSONS[i] if isinstance(r, str)) for i in ("which-disaster-leaves-a-scar", "do-poor-countries-catch-up"))
    assert f"After about 10 years: output is then {100 * path[10]:.0f} percent" in scar and "stands at 7.6 years" in scar
    late = exact_path(0.25, 0.75, 0.08, 150)
    assert "about 120 years" in slow and abs(int(np.argmax(late >= 0.9)) - 120) <= 5
    assert "start=1991, end=2023" in json.dumps([r[1] for r in LESSONS["capital-or-productivity"] if not isinstance(r, str)])
