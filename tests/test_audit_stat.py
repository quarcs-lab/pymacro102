"""The corrections of the audit: institutions, and the words about real data. All numbers are calculated here again, without the library."""

import random
import re
import sys
from pathlib import Path

import numpy as np
import pytest
from helpers import moved, positions_of

import pymacro102 as pm
from pymacro102._data import find_country
from pymacro102.models.institutions import archipelago

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

USUAL = {"φ": 0.5, "ψ": 0.5, "confound": 0.5, "noise": 1.0, "strength": 0.6}


def positions(graph, start: dict, count: int = 120) -> list[dict]:
    """All sliders at both ends, and random positions."""
    rng = random.Random(7)
    spots = [{}, *positions_of(graph, 0)]
    spots += [{s["letter"]: rng.choice(s["values"]) for s in graph._picture.sliders} for _ in range(count)]
    return [start | spot for spot in spots]


def number(text: str) -> float:
    return float(text.replace("−", "-"))


def truth(p: dict) -> dict:
    """The slopes of the 64 points, estimated with numpy, and the F statistic of the first stage."""
    z = {i: np.array(v) for i, v in archipelago().items()}
    beta = 1.5 * p["φ"] + 0.5 * p["ψ"]
    real = -p["strength"] * z["fever"] + p["confound"] * z["other"] + 0.8 * z["own"]
    seen, income = real + p["noise"] * z["error"], beta * real + 0.5 * z["other"] + 0.5 * z["luck"]
    first, reduced = (np.polyfit(z["fever"], y, 1)[0] for y in (seen, income))
    rest = seen - seen.mean() - first * z["fever"]
    f = first**2 * (z["fever"] ** 2).sum() / ((rest**2).sum() / 62)
    return {"β": beta, "OLS": np.polyfit(seen, income, 1)[0], "π": first, "ρ": reduced, "F": f, "far": np.abs(seen).max()}


@pytest.mark.parametrize("start", [{}, {"φ": -0.5, "ψ": -0.5}])
def test_the_words_about_the_simple_regression_are_true_everywhere(start):
    start = USUAL | start
    graph = pm.institutions(phi=start["φ"], psi=start["ψ"]).plot()
    for p in positions(graph, start):
        t, text = truth(p), moved(graph, p).text
        found = number(re.search(r"simple regression finds ([−\d.]+), which", text)[1].rstrip("."))
        beta = number(re.search(r"true effect is ([−\d.]+):", text)[1])
        assert found == pytest.approx(t["OLS"], abs=0.0055) and beta == pytest.approx(t["β"], abs=0.0055)
        assert ("raises log income" in text, "lowers log income" in text, "do not change log income" in text) == (beta > 0, beta < 0, beta == 0)
        said = re.search(r"which is (.*?)\. The instrument finds", text)[1]
        if found == beta:
            assert said == ("the true effect, but only by chance: the two mistakes cancel here" if p["confound"] > 0 and p["noise"] > 0 else "the true effect")
        elif beta < 0:
            assert said == ("above zero, although the true effect is below zero" if found > 0 else "too close to zero")
        else:
            assert said == ("too large" if found > beta else "too small")
        assert ("weak instrument" in text) == (round(t["F"], 1) < 10) or abs(t["F"] - 9.95) < 0.01


@pytest.mark.parametrize("start", [{}, {"φ": -0.5, "ψ": -0.5}])
def test_the_words_about_the_instrument_are_true_everywhere(start):
    start = USUAL | start
    graph = pm.institutions(phi=start["φ"], psi=start["ψ"]).plot("instrument")
    for p in positions(graph, start):
        t, text = truth(p), moved(graph, p).text
        assert ("They lowered income" in text, "They raised income" in text, "did not change income" in text) == (t["β"] > 0.004, t["β"] < -0.004, abs(t["β"]) < 0.004)
        if weak := re.search(r"F statistic of the first stage is only ([\d.]+)\. ", text):
            assert number(weak[1]) == pytest.approx(t["F"], abs=0.055) and t["F"] < 9.96
        else:
            assert t["F"] > 9.94


def test_an_effect_of_zero_is_no_lower_income():
    text = pm.institutions(phi=0, psi=0, confound=1).plot("instrument").text
    assert "They did not change income: the second slope is 0. The ratio, 0," in text and "lowered income" not in text


def test_the_steps_of_the_instrument_tell_the_two_slopes():
    graph = pm.institutions().plot("instrument")
    told = lambda **now: " ".join(s["text"] for s in moved(graph, now).steps)  # noqa: E731
    assert "simple regression" not in told(strength=1.0, noise=2.0, confound=1.0)
    assert "first stage falls from −0.6 to −1, and the slope of the reduced form falls from −0.6 to −1. Their ratio stays at 1." in told(strength=1.0)
    assert "first stage stays at −0.6, and the slope of the reduced form stays at −0.6" in told(noise=2.0)
    assert "first stage stays at −0.6, and the slope of the reduced form rises from −0.6 to −0.15. Their ratio falls from 1 to 0.25" in told(φ=0.0)


def test_the_reasons_of_the_simple_regression():
    graph = pm.institutions().plot()
    told = lambda **now: " ".join(s["text"] for s in moved(graph, now).steps)  # noqa: E731
    assert "distort the simple regression less" in told(strength=1.0) and "distort the simple regression more" in told(strength=0.2)
    assert "gives the credit" in told(confound=1.0) and "gives the credit" not in told(confound=0.0)
    for p in positions(graph, USUAL, 60):  # more differences between the islands bring the slope closer to the true effect
        low, high = truth(p), truth(p | {"strength": p["strength"] + 0.1})
        assert abs(high["OLS"] - high["β"]) <= abs(low["OLS"] - low["β"]) + 1e-4


@pytest.mark.parametrize("options", [{}, {"noise": 5, "confound": 4}])
@pytest.mark.parametrize("name", ["islands", "instrument"])
def test_every_island_is_inside_the_picture(name, options):
    graph = pm.institutions(**options).plot(name)
    for p in positions(graph, USUAL | options, 40):
        figure = moved(graph, p).figure
        for t in (t for t in figure.data if t.mode == "markers" and len(t.x) == 64):
            for values, axis in ((t.x, "xaxis"), (t.y, "yaxis")):
                low, high = figure.layout[axis + ("2" if getattr(t, axis) in ("x2", "y2") else "")].range
                assert low <= min(values) and max(values) <= high


@pytest.mark.parametrize("options, name, words", [
    ({}, "islands", "Set noise to zero, and then confound to zero"), ({"noise": 0}, "islands", "Set confound to zero"), ({"confound": 0}, "islands", "Set noise to zero. "),
    ({"noise": 0, "confound": 0}, "islands", "Raise noise or confound"), ({"phi": 0, "psi": 0, "confound": 0}, "islands", "Raise confound"),
    ({}, "bias", "by chance?"), ({"confound": 0}, "bias", "Move noise. For which"), ({"phi": 0, "psi": 0}, "bias", "anywhere?"), ({"phi": 0, "psi": 0, "confound": 0}, "bias", "Raise confound"),
])  # fmt: skip
def test_the_question_fits_the_islands(options, name, words):
    assert words in pm.institutions(**options).plot(name).text


def test_the_curve_of_the_bias_ends_after_the_point():
    figure = pm.institutions(noise=4).plot("bias").figure
    assert figure.layout.xaxis.range[1] >= 4


def test_a_weak_instrument_with_random_islands():
    """The numbers in the chapter: 20,000 samples of 64 islands with the seed 2026."""
    from chapters import LESSONS

    fever, other, own, luck, error = np.random.default_rng(2026).normal(size=(5, 20_000, 64))
    real = -0.1 * fever + 0.5 * other + 0.8 * own
    seen, income = real + error, real + 0.5 * other + 0.5 * luck
    fever, seen, income = (v - v.mean(axis=1, keepdims=True) for v in (fever, seen, income))
    low, high = np.percentile((fever * income).sum(axis=1) / (fever * seen).sum(axis=1), [2.5, 97.5])
    r2 = (fever * seen).sum(axis=1) ** 2 / (fever**2).sum(axis=1) / (seen**2).sum(axis=1)
    assert -8.8 < low < -7.4 and 8.5 < high < 9.8 and np.median(62 * r2 / (1 - r2)) == pytest.approx(0.6, abs=0.05)
    said = " ".join(answer for *_, answer in next(one for one in LESSONS if "institutions" in one.models).parts)
    assert "between about −8 and 10" in said and "typically about 0.6" in said and "reverse causality" in said


def test_an_instrument_is_not_related_to_the_omitted_factor():
    from model_pages import PAGES

    assert "is not related to the omitted factor" in str(vars(PAGES["institutions"]))


def test_money_growth_is_a_simple_average():
    graph = pm.quantity_theory().plot("countries", country="Peru")
    assert "the yearly growth rate of the money supply of Peru was 217.9 percent on average, and yearly inflation was 226.6 percent" in graph.text
    assert "Simple averages of the yearly rates" in graph._picture.source and "not always the same years" in graph._picture.source
    t = pm.data("money growth")
    assert (t.years_of_money != t.years_of_inflation).sum() == 71  # as datasets/README.md says
    assert tuple(t.set_index("country").loc["Angola", ["years_of_money", "years_of_inflation"]]) == (30, 35)


def test_the_units_of_the_penn_world_table():
    units = pm.data("accounting").attrs["columns"]
    for name in ("gdp", "capital", "output", "output_now", "capital_now"):
        assert units[name].startswith("millions of US dollars of 2021")
    assert "productivity per person" not in pm.data()["what it holds"]["production"]


@pytest.mark.parametrize("name, table, found", [
    ("Czech Republic", "growth", "Czechia"), ("Ivory Coast", "growth", "Côte d'Ivoire"), ("cote d'ivoire", "production", "Côte d'Ivoire"), ("Burma", "money growth", "Myanmar"),
    ("Holland", "catching up", "Netherlands"), ("The Netherlands", "growth", "Netherlands"), ("the Gambia", "growth", "Gambia"), ("Turkey", "growth", "Türkiye"), ("USA", "growth", "United States"), ("jpn", "growth", "Japan"),
])  # fmt: skip
def test_other_names_of_a_country(name, table, found):
    assert find_country(name, list(pm.data(table).country), table) == found


def test_a_country_outside_of_the_sample_gets_the_reason():
    with pytest.raises(ValueError, match="oil producers"):
        pm.convergence().plot("countries", country="Ecuador")


def test_short_names_belong_to_real_countries():
    from pymacro102._data import SHORT, TABLES, _plain

    every = {_plain(c) for t in TABLES if "country" in pm.data(t) for c in pm.data(t).country}
    assert set(SHORT.values()) <= every and not set(SHORT) & every


def test_words_about_the_united_states():
    from chapters import LESSONS

    said = " ".join(answer for one in LESSONS if "okun_law" in one.models for *_, answer in one.parts)
    assert "the price of oil raised inflation" not in said and "8.8 percent below potential" in said
    t = pm.data("united states").set_index("year").short_run_output
    assert t.loc[1951:].idxmin() == 1982 and round(t[2020], 1) == -3.3
