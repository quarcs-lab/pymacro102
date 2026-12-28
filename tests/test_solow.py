"""The Solow model against Chapter 5 of the book: its equations, its numbers, and its figures."""

import re

import numpy as np
import pytest
from helpers import FULL, TYPED

import pymacro102 as pm
from pymacro102._data import _file


def near(value, tol):
    return pytest.approx(value, abs=tol)


def book(s=0.4, d=0.1, A=1.0, n=0.0):
    """The functions steady_state_k and steady_state_y of the book."""
    return (s * A / (n + d)) ** (3 / 2), A ** (3 / 2) * (s / (n + d)) ** (1 / 2)


def simulate(s=0.4, d=0.1, A=1.0, n=0.0, k=8.0, years=100):
    """The loop of the book: equation (2), or (8), once a year."""
    path = []
    for _ in range(years + 1):
        path.append(A * k ** (1 / 3))
        k = k + s * A * k ** (1 / 3) - (n + d) * k
    return path


def growth(model, year=1):
    y = model.simulate(years=year).data["y"]
    return 100 * (y[year] / y[year - 1] - 1)


# The numbers of the text ---------------------------------------------------------------------------------


def test_islandia():
    m = pm.solow()
    assert (m.s, m.d, m.A, m.k0) == (0.4, 0.1, 1, 8)
    assert (m["k*"], m["y*"], m["c*"], m["KY*"]) == pytest.approx((8, 2, 1.2, 4))
    assert m["r*"] == near(0.083, 0.0005) and m["Δk"] == pytest.approx(0)


@pytest.mark.parametrize("s", [0.1, 0.4, 0.75])
@pytest.mark.parametrize("d", [0.05, 0.1, 0.2])
@pytest.mark.parametrize("A", [0.5, 1, 1.5])
@pytest.mark.parametrize("n", [None, 0, 0.03])
def test_the_steady_state_agrees_with_the_functions_of_the_book(s, d, A, n):
    m = pm.solow(s=s, d=d, A=A, n=n)
    k, y = book(s, d, A, n or 0)
    assert (m["k*"], m["y*"], m["k"]) == pytest.approx((k, y, k), rel=1e-9)
    assert m["y"] == pytest.approx(y) and m["KY*"] == pytest.approx(k / y)  # equations (1) and (5)
    assert m["r*"] == pytest.approx(A * k ** (-2 / 3) / 3)  # the marginal product of capital
    assert m["Δk"] == near(0, 1e-9)


def test_check_your_understanding():
    m = pm.solow(s=0.8)
    assert (m["k*"], m["y*"]) == (near(22.6, 0.05), near(2.83, 0.005))
    n = pm.solow().change(n=0.05)
    assert n["y*"] == near(1.63, 0.005) and n["g_Y*"] == 0.05
    assert pm.solow(A=2)["y*"] / pm.solow()["y*"] == near(2.83, 0.005)


@pytest.mark.parametrize("letter, elasticity", [("s", 0.5), ("A", 1.5), ("d", -0.5)])
def test_elasticities(letter, elasticity):
    m = pm.solow()
    more = m.change(**{letter: 1.0001 * m[letter]})
    assert np.log(more["y*"] / m["y*"]) / np.log(1.0001) == near(elasticity, 1e-6)


@pytest.mark.parametrize("share, rate", [(0.5, 5.87), (0.95, 0.35), (1.5, -2.37)])
def test_equation_6(share, rate):
    m = pm.solow(k0=8 * share)
    assert 100 * m["g_k"] == near(rate, 0.006)
    assert m["g_k"] == pytest.approx(0.1 * ((m["k*"] / m["k"]) ** (2 / 3) - 1))


def test_population_growth():
    m = pm.solow(d=0.08, n=0.02)
    assert (m["k*"], m["y*"]) == pytest.approx((8, 2))
    assert 100 * (m.change(n=0.03)["y*"] / m["y*"] - 1) == near(-4.7, 0.05)
    # total GDP grows as fast as the population
    path = m.change(n=0.03).simulate(years=400).data["y"]
    assert (path[400] / path[399]) * 1.03 - 1 == near(0.03, 1e-9)


def test_the_golden_rule():
    """Consumption in the steady state is highest at s = 1/3, the exponent of capital."""
    rates = np.round(np.arange(0.05, 0.96, 0.01), 2).tolist() + [1 / 3]
    best = max(rates, key=lambda s: pm.solow(s=s)["c*"])
    assert best == 1 / 3 and "golden rule" in pm.solow().change(s=0.6).plot("golden rule").text
    assert pm.solow(s=0.7)["c*"] == near(0.79, 0.005)


def test_a_cut_to_the_golden_rule_as_in_the_problem_of_the_book():
    """From s = 0.42, consumption rises at once and never falls below its old level."""
    old = pm.solow(s=0.42)
    c = old.change(s=1 / 3).simulate(years=200).data["c"]
    assert c.min() > old["c*"] and c[0] == near(1.366, 0.0005) and c[20] == near(1.256, 0.001)
    # the sentence of the graph about higher and lower investment rates
    low = pm.solow(s=0.2)
    c = low.change(s=1 / 3).simulate(years=200).data["c"]
    assert c[0] < low["c*"] < c[200]


# The figures ---------------------------------------------------------------------------------------------


def curve(graph, name):
    return next(t for t in graph.figure.data if name in (t.hovertemplate or "") and not (t.line.dash))


def test_figure_5_1():
    m = pm.solow(k0=2.7)
    assert m["Δk"] == near(0.287, 0.0005)
    text = m.plot().text
    assert "Net investment is 0.287" in text and "k* = 8" in str(m.plot().figure.layout.annotations)
    t = curve(m.plot(), "investment")
    assert np.allclose(t.y, 0.4 * np.array(t.x) ** (1 / 3))
    t = curve(m.plot(), "depreciation")
    assert np.allclose(t.y, 0.1 * np.array(t.x))


def test_figure_5_2():
    text = pm.solow().plot("output").text
    assert "output per person is 2. Investment uses 0.8 of it, and people consume 1.2." in text


@pytest.mark.parametrize("s, k, y, first", [(0.6, 14.70, 2.449, 1.6), (0.8, 22.63, 2.828, 3.2)])
def test_figures_5_4_and_5_5(s, k, y, first):
    m = pm.solow().change(s=s)
    assert (m["k*"], m["y*"], growth(m)) == (near(k, 0.005), near(y, 0.0005), near(first, 0.06))
    assert m.simulate(years=85).data["y"].tolist() == pytest.approx(simulate(s=s, years=85))
    assert f"grows by {first:g} percent" in m.plot("transition").text


@pytest.mark.parametrize("d, k, y", [(0.15, 4.355, 1.633), (0.2, 2.828, 1.414)])
def test_figures_5_6_and_5_7(d, k, y):
    m = pm.solow().change(d=d)
    assert (m["k*"], m["y*"]) == (near(k, 0.0005), near(y, 0.0005))
    assert m.simulate(years=85).data["y"].tolist() == pytest.approx(simulate(d=d, years=85))


def test_figure_5_11():
    graph = pm.solow(d=0.08, n=0.02).plot()
    dotted = next(t for t in graph.figure.data if "depreciation alone" in (t.hovertemplate or ""))
    assert np.allclose(dotted.y, 0.08 * np.array(dotted.x))
    assert np.allclose(curve(graph, "(n̄ + d̄)k").y, 0.1 * np.array(dotted.x))


@pytest.mark.parametrize("left, y0, at35, back", [(0.5, 1.587, 1.966, 43), (0.1, 0.9283, 1.927, 54)])
def test_figures_5_12_and_5_13(left, y0, at35, back):
    """2030 is year 0, so 2065 is year 35. The steady state does not change."""
    m = pm.solow().change(k0=8 * left)
    y = m.simulate(years=85).data["y"]
    assert (y[0], y[35], m["y*"]) == (near(y0, 0.0005), near(at35, 0.0005), pytest.approx(2))
    assert next(t for t in y.index if y[t] >= 0.99 * 2) == back


def test_figure_5_3():
    t = pm.data("capital output").set_index("country")
    assert len(t) == 110 and "Venezuela" not in t.index
    graph = pm.solow().plot("capital output", country="Singapore")
    assert "Singapore invested 38.7 percent" in graph.text and graph._state.now["d"] == 0.07
    line = next(i for i in graph.figure.data if i.mode == "lines" and i.line.dash is None)
    assert line.y[1] / line.x[1] == pytest.approx(0.01 / 0.07)


def original(number):
    """Growth from 1960 to 2023 of the countries, calculated again from the panel."""
    gdp = _file("growth.csv").pivot(index="year", columns="country", values="gdp_per_person")
    return gdp, 100 * ((gdp.loc[2023] / gdp.loc[1960]) ** (1 / 63) - 1), number


def test_figures_5_8_and_5_9():
    _, rate, _ = original(8)
    assert (rate["Ireland"], rate["Japan"], rate["Argentina"]) == (near(4.663, 0.001), near(3.198, 0.001), near(3.274, 0.001))
    graph = pm.solow().plot("convergence", country="Ireland")
    assert "110 countries" in graph.title and "4.7 percent a year" in graph.text
    dots = next(t for t in graph.figure.data if t.mode == "markers")
    shown = dict(zip(dots.text, dots.y))
    assert len(shown) == 110 and shown["South Korea"] == near(rate["South Korea"], 0.006)
    orange = [c for c, color in zip(dots.text, dots.marker.color) if color == "#d95f02"]
    assert len(orange) == 24 and {"Japan", "Ireland", "United States"} <= set(orange) and "South Korea" not in orange
    # the line of the OECD group is steeper than the line of the world
    lines = [t for t in graph.figure.data if t.mode == "lines"]
    slopes = [(t.y[1] - t.y[0]) / (t.x[1] - t.x[0]) for t in lines]
    assert slopes[1] < slopes[0] < 0


def test_figure_5_10():
    text = pm.solow().plot("investment").text
    t = pm.data("growth")
    recent = t[(t.year >= 1990)].groupby("country").investment_rate.mean()
    assert f"{recent['South Korea']:.1f} percent of GDP in South Korea" in text
    assert f"{recent['Philippines']:.1f} percent in the Philippines" in text
    assert f"{recent['United States']:.1f} percent in the United States" in text
    two = pm.solow().plot("investment", country=["Singapore", "Botswana"])
    assert two.title == "Investment in Singapore, Botswana, and the United States"


def test_equation_7_in_a_comparison():
    islandia, mainland = pm.solow(), pm.solow(A=2, s=0.2, name="Mainland")
    found = mainland.compare(islandia)
    assert "is 2 times that of Islandia: 2.83 from productivity × 0.707 from the investment rate." in found.table().text
    assert found.data.loc["y*", "Mainland"] / found.data.loc["y*", "Islandia"] == pytest.approx(2)
    with_n = pm.solow(n=0.02, name="Mainland").compare(islandia)
    assert "from depreciation and population growth" in with_n.table().text and "n" in with_n.data.index


# Both forms ----------------------------------------------------------------------------------------------


def test_the_typed_model_is_the_model_of_the_library():
    typed, short = pm.learn.solow(FULL), pm.solow(k0=2.7)
    assert typed.plot().text == short.plot().text
    for letter in ("y", "c", "Δk", "k*", "y*", "c*"):
        assert typed[letter] == pytest.approx(short[letter])
    assert "≠" not in typed.check().text and typed.check().text.count("✓") == 6
    people = pm.learn.solow("s = 0.4, d = 0.08, n = 0.02, A = 1, k0 = 4 \n y = A k^(1/3) \n Δk = s y - (n + d) k \n k* = (s A / (n + d))^(3/2)")
    assert "≠" not in people.check().text and people.plot()._picture.sliders[-1]["shown"] == "k0"


@pytest.mark.parametrize("right, wrong, letter", [("d k", "s k", "Δk"), ("(3/2)", "(2/3)", "k*"), ("(1 - s) × y*", "s × y*", "c*")])
def test_check_finds_a_mistake(right, wrong, letter):
    text = pm.learn.solow(FULL.replace(right, wrong, 1)).check().text
    assert "≠" in text and letter in text.split("≠")[1]


def test_k0_is_the_start_of_k():
    m = pm.solow(k0=2.7)
    assert m.k0 == m.k == m["k"] == 2.7
    assert m.change(k0=4).k == m.change(k=4).k == m.change("k0 = 4").k == 4
    assert "k0 = 2.7" in repr(m.equations()) and pm.learn.solow(repr(m.equations())).k0 == 2.7
    assert "k0 = 4 instead of 8" in pm.solow().change(k0=4).plot().text
    assert pm.learn.solow(TYPED.replace("k0", "k")).k == 2.7


def test_the_economy_keeps_its_capital_when_a_parameter_changes():
    m = pm.solow().change(s=0.6)
    assert m.k == 8 and m["k*"] == near(14.70, 0.005) and m["y"] == pytest.approx(2)


def test_the_equations_have_bars_and_time():
    latex = pm.solow().equations()._repr_latex_()
    for part in (r"\bar{s} &= 0.4", r"\bar{k}_0 &= 8", r"y_t &= \bar{A}\, k_t^{1/3}", r"\Delta k_{t+1} &= \bar{s}\, y_t - \bar{d}\, k_t",
                 r"k^* &= \left(\frac{\bar{s}\, \bar{A}}{\bar{d}}\right)^{3/2}", r"\frac{K^*}{Y^*} &= \frac{\bar{s}}{\bar{d}}"):  # fmt: skip
        assert part in latex, part
    assert r"\left(\bar{n} + \bar{d}\right)\, k_t" in pm.solow(n=0.02).equations()._repr_latex_()
    assert r"\Delta k_{t+1} = \bar{s}\, y_t - \bar{d}\, k_t = 0.4 \times 2 - 0.1 \times 8" in pm.solow().steps()._repr_latex_().replace("&=", "=")
    assert "s̄" in pm.solow().plot()._picture.equations[0]


def test_the_python_program_gives_the_same_numbers():
    m = pm.solow().change(s=0.6)
    space: dict = {}
    exec(repr(m.python(years=30)), space)  # the program of the library
    assert space["y"] == pytest.approx(m.simulate(years=30).data["y"][30])
    assert space["y_star"] == pytest.approx(m["y*"]) and space["g_k"] == pytest.approx(m.simulate(years=30).data["g_k"][30])


def test_predictions():
    m = pm.solow()
    assert m.predict(s=0.6, y="up").text.startswith("Your prediction is right")
    assert m.predict(s=0.6, y=2.45, after="steady state").text.startswith("Your prediction is right")
    assert "after 20 years" in m.predict(s=0.6, y=3, after=20).text
    assert m.predict(k0=4, y="same").text.startswith("Your prediction is right")
    assert "The model finds" in m.predict(s=0.8, **{"y*": 4}).text


def test_a_temporary_and_a_permanent_change():
    m = pm.solow()
    short = m.simulate(years=300, s=dict.fromkeys(range(1, 6), 0.6)).data["y"]
    assert short.max() > 2.05 and short[300] == pytest.approx(2, abs=1e-6)
    assert m.change(s=0.6).simulate(years=300).data["y"][300] == near(2.449, 0.0005)


def test_a_table_of_years():
    t = pm.solow(k0=2.7).simulate(years=50)
    assert {"k", "y", "c", "Δk", "g_k"} == set(t.data) and len(t.data) == 51
    assert "every fifth year" in repr(t) and t.plot().title == "Output per person in Islandia"


def test_another_equation_warns_about_k_star():
    m = pm.solow().change("y = A k^(1/2)")
    assert "net investment is not zero at this k*" in m.plot().text and "net investment is not zero" in m.table().text


@pytest.mark.parametrize("call, words", [
    (lambda: pm.solow(s=40), "s=0.4"), (lambda: pm.solow(s=0), "larger than zero"), (lambda: pm.solow(d=-0.1), "larger than zero"),
    (lambda: pm.solow(k0=0), "larger than zero"), (lambda: pm.solow(n=2), "n=0.02"), (lambda: pm.solow(d=0.02, n=-0.03), "n \\+ d"),
    (lambda: pm.solow("0.4"), "without quotation marks"), (lambda: pm.solow().change(z=1), "You can change: s, d, A, k0"),
    (lambda: pm.solow().plot("diagramm"), "Did you mean 'diagram'"), (lambda: pm.solow().plot("convergence", country="Atlantis"), "no country"),
    (lambda: pm.solow().plot("convergence", country="Venezuela"), "hyperinflation"), (lambda: pm.solow().plot("diagram", country="Peru"), "name a country"),
    (lambda: pm.learn.solow("s = 0.4, d = 0.1"), "no equation yet"), (lambda: pm.solow().predict(s=0.6), "one result"),
    (lambda: pm.learn.solow(TYPED).plot("output"), "one more line"), (lambda: pm.solow().compare(), "at least one other"),
])  # fmt: skip
def test_mistakes_get_a_clear_message(call, words):
    with pytest.raises((ValueError, AttributeError), match=words):
        call()


def test_names_of_graphs_can_have_a_line():
    assert pm.solow().plot("golden_rule").title == pm.solow().plot("golden rule").title
    assert re.search("Did you mean 'solow'", str(pytest.raises(AttributeError, lambda: pm.solwo).value))


@pytest.mark.parametrize("more", [
    "", "k* = (s A / d)^(3/2)", "y* = (s / d)^(1/2) × A^(3/2)", "c = (1 - s) × y \n g_k = Δk / k",
    "k* = (s A / d)^(3/2) \n y* = (s / d)^(1/2) × A^(3/2) \n c* = (1 - s) × y*",
])  # fmt: skip
@pytest.mark.parametrize("change", [{}, {"s": 0.6}, {"d": 0.05}, {"k0": 4}])
def test_a_short_typed_model_has_the_same_graphs_and_steps(more, change):
    """The student can leave out lines. The graphs of the typed lines are those of pm.solow, with the same steps."""
    typed, short = pm.learn.solow(f"s = 0.4, d = 0.1, A = 1, k0 = 2.7 \n y = A k^(1/3) \n Δk = s y - d k \n {more}"), pm.solow(k0=2.7)
    typed, short = (m.change(**change) if change else m for m in (typed, short))
    drawn = 0
    for name in typed.graphs:
        try:
            graph = typed.plot(name)
        except ValueError as problem:
            assert "one more line" in str(problem)
            continue
        same = short.plot(name)
        assert repr(graph) == repr(same) and graph.has_steps == same.has_steps
        assert [s["text"] for s in graph.steps or []] == [s["text"] for s in same.steps or []]
        drawn += 1
    assert drawn >= 5


def test_another_equation_keeps_its_own_graph():
    other = pm.learn.solow("s = 0.4, d = 0.1, A = 1, k0 = 2.7 \n y = A k^(1/2) \n Δk = s y - d k")
    assert not other.plot().has_steps and "rises from 16 to 25" in other.change(s=0.5).plot().text


def test_the_words_for_the_start_of_capital_are_not_those_of_every_year():
    typed = pm.learn.solow("s = 0.4, d = 0.1, A = 1 \n k0 = 2.7   # capital per person in year 0 \n y = A k^(1/3) \n Δk = s y - d k")
    assert typed.plot()._picture.layout["xaxis"]["title"]["text"] == "Capital per person, k"
    assert repr(typed.equations()).count("in year 0") == 1
