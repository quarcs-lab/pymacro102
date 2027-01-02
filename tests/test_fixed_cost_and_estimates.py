"""The fixed cost of Chapter 6, the estimates of Appendices F and G, and the 1,000 archipelagos, against the functions of the book."""

from __future__ import annotations

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from helpers import moved, page_of

import pymacro102 as pm
from pymacro102.models.institutions import many_archipelagos

# A fixed cost ------------------------------------------------------------------------------------------------


def doses(X, F=0.0):
    """The function of Chapter 6, Figure 1."""
    return 100 * np.maximum(X - F, 0)


def software_economics(F, p):
    """The function of Chapter 6, Figure 7."""
    X = np.linspace(0, 320, 321)
    return X, np.maximum(X - F, 0), F / (p - 1)


@pytest.mark.parametrize("F", [0, 1, 2.5, 3.5, 5])
@pytest.mark.parametrize("X", [5, 7.2, 10])
def test_figure_1_of_chapter_6(F, X):
    firm = pm.fixed_cost(F=F, X=X)
    assert firm["Y"] == pytest.approx(doses(X, F)) and firm["Y_half"] == pytest.approx(doses(X / 2, F))
    assert firm["AP"] == pytest.approx(doses(X, F) / X) and firm["AP_half"] == pytest.approx(doses(X / 2, F) / (X / 2))


def test_the_numbers_of_figure_1():
    firm = pm.fixed_cost()
    assert (firm["Y_half"], firm["Y"], round(firm["AP_half"]), round(firm["AP"])) == pytest.approx((110, 470, 31, 65))
    text = firm.plot().text
    assert "4.27 times as much" in text and "increasing returns to scale" in text
    assert "exactly twice as much" in firm.change(F=0).plot().text and "constant returns to scale" in firm.change(F=0).plot().text
    assert pm.fixed_cost(X=5, p=0.01)["profit"] == pytest.approx(-2.5)  # at the marginal cost, the firm loses its research


@pytest.mark.parametrize("F", [50, 100, 150])
@pytest.mark.parametrize("p", [2, 20, 100])
def test_figure_7_of_chapter_6(F, p):
    X, copies, even = software_economics(F, p)
    program = pm.fixed_cost(F=F, b=1, p=p)
    assert program["Y_even"] == pytest.approx(even)
    assert program.simulate(X=[1, *X[1:].tolist()]).data["Y"].to_numpy()[1:] == pytest.approx(copies[1:])
    assert program["p"] * program["Y_even"] == pytest.approx(F + program["Y_even"])


def test_a_price_at_the_marginal_cost_never_pays_for_the_fixed_cost():
    firm = pm.fixed_cost(p=0.01)
    assert np.isnan(firm["Y_even"]) and "never pays for the fixed cost" in repr(firm.table())
    assert "a loss at every output" in firm.plot("break even").text
    change = pm.fixed_cost().change(p=0.01).plot()  # the graph that has a slider for the price opens by itself
    assert "does not break even any more" in change.text and "does not break even any more" in change.steps[-1]["text"]
    assert "?" not in change.text and "now the firm breaks even, at an output of 250" in firm.change(p=0.02).plot().text
    graph = change.figure
    assert [t.visible for t in graph.data if t.mode == "markers+text"] == [True, False]  # the old point, and no new one


def test_the_graphs_of_a_fixed_cost():
    firm = pm.fixed_cost()
    sliders = {s["letter"]: s["values"] for s in firm.plot()._picture.sliders}
    assert set(sliders) == {"F", "b", "X"} and {0, 1, 2.5, 3.5} <= set(sliders["F"])
    prices = {s["letter"]: s["values"] for s in pm.fixed_cost(F=100, b=1, p=20).plot("break even")._picture.sliders}
    assert set(prices) == {"F", "b", "p"} and {2, 20, 100} <= set(prices["p"]) and {50, 100, 150} <= set(prices["F"])
    for now in ({}, {"F": 0.0}, {"X": 3.0}, {"b": 200.0}):  # the two lines from zero end on the curve
        here = moved(firm.plot(), now)
        half, whole = here.figure.data[:2]
        x = {"X": 7.2, "F": 2.5, "b": 100} | now
        assert (half.x[1], half.y[1]) == pytest.approx((x["X"] / 2, x["b"] * max(0, x["X"] / 2 - x["F"])))
        assert (whole.x[1], whole.y[1]) == pytest.approx((x["X"], x["b"] * max(0, x["X"] - x["F"])))
    assert pm.fixed_cost(F=3.5)["X"] == 7.2 and pm.fixed_cost(F=100)["X"] == 200
    for wrong in ({"F": -1}, {"b": 0}, {"X": -3}, {"p": 0}):
        with pytest.raises(ValueError):
            pm.fixed_cost(**wrong)


# 1,000 archipelagos ----------------------------------------------------------------------------------------


def simulate_islands(n, beta=1.0, confound=0.5, noise=1.0, strength=0.6, seed=0):
    """The function of Appendix G."""
    rng = np.random.default_rng(seed)
    fever = rng.normal(size=n)
    other = rng.normal(size=n)
    R = 5 - strength * fever + confound * other + rng.normal(scale=0.8, size=n)
    ln_y = 2 + beta * R + 0.5 * other + rng.normal(scale=0.5, size=n)
    return fever, R + rng.normal(scale=noise, size=n), ln_y


def sampling_estimates(**numbers):
    ols, iv = [], []
    for seed in range(1000):
        z, x, y = simulate_islands(64, seed=seed, **numbers)
        ols.append(np.cov(x, y)[0, 1] / np.var(x, ddof=1))
        iv.append(np.cov(z, y)[0, 1] / np.cov(z, x)[0, 1])
    return np.array(ols), np.array(iv)


@pytest.mark.parametrize("now", [{}, {"confound": 0.5, "noise": 0.0}, {"confound": 0.0}, {"strength": 0.15}])
def test_the_samples_are_the_ones_of_the_book(now):
    """Figure 1 of Appendix G: the same random numbers, the same bars. The slider and the function give the same picture."""
    graph = pm.institutions(**now).plot("samples")
    bars = [np.array(t.y) for t in graph.figure.data if t.type == "bar"]
    assert [list(t.y) for t in moved(pm.institutions().plot("samples"), now).figure.data if t.type == "bar"] == [b.tolist() for b in bars]
    for mine, theirs in zip(bars, sampling_estimates(**now), strict=True):
        book = np.histogram(theirs, bins=np.linspace(-1, 3, 81))[0]
        assert abs(mine - book).sum() <= 2  # an estimate at the end of a bar can fall on the other side
    for found in sampling_estimates(**now):
        assert pm._words.show(round(float(np.median(found)), 2)) in graph.text


def test_the_words_about_the_samples():
    weak = pm.institutions(strength=0.15).plot("samples")
    assert "leaves out 20 percent" in weak.text and "leaves out" not in pm.institutions().plot("samples").text
    assert len(many_archipelagos()) == 15 and all(len(v) == 1000 for v in many_archipelagos().values())
    change = pm.institutions().change(noise=0).plot("samples").text
    assert "the middle estimate of the simple regression rises from 0.67 to 1.2" in change
    assert len(pm.institutions().plot("samples")._repr_html_()) < 250_000
    other = pm.institutions(phi=1, psi=1).plot("samples")  # the picture follows the true effect
    assert other.figure.layout.xaxis.range == pytest.approx((0, 4)) and "The true effect is 2." in other.text


# Estimates --------------------------------------------------------------------------------------------------

GROUPS = {"OLS": {"none": (0.52, 0.42, 0.62), "latitude": (0.47, 0.34, 0.59)}, "IV": {"none": (0.94, 0.60, 1.29), "both": (1.11, -0.12, 2.09)}}


def test_estimates_that_a_student_types():
    found = pm.estimates(GROUPS, "avexpr")
    assert found.text.startswith("OLS: from 0.47 (latitude) to 0.52 (none). IV: from 0.94 (none) to 1.11 (both).")
    assert "interval of both (IV) includes zero" in found.text and "avexpr" in found.title
    assert list(found.data.columns) == ["group", "model", "coefficient", "estimate", "low", "high"] and len(found.data) == 4
    assert list(found.table().data.index) == ["OLS: none", "OLS: latitude", "IV: none", "IV: both"]
    graph = found.plot()
    page = page_of(graph)
    lines = [t for t in page["data"] if t["mode"] == "lines"]
    assert lines[0]["x"] == [0.42, 0.62, None, 0.34, 0.59, None] and lines[1]["x"] == [0.6, 1.29, None, -0.12, 2.09, None]
    assert graph.figure.layout.yaxis.ticktext == ("none", "latitude", "both") and not page["sliders"]
    low, high = graph.figure.layout.xaxis.range
    assert low < -0.12 and high > 2.09
    with pytest.raises(AttributeError, match="study"):
        found.change(s=1)
    assert found.sources().data["source"].tolist() == ["your own number"] * 4


def test_numbers_alone():
    found = pm.estimates({"then": 0.31, "now": 0.47}, "alpha")
    assert found.text == "The estimates go from 0.31 (then) to 0.47 (now)." and list(found.table().data) == ["estimate"]
    assert "Without an interval" in found.plot()._picture.source and found.plot().figure.layout.xaxis.range[0] == 0
    assert pm.estimates(pd.Series({"a": 2.0})).text == "The estimate is 2.00 (a)."
    assert pm.estimates({"a": 2, "b": 2}).text == "All estimates are 2.00."


class Names:
    """A model with the parts of linearmodels: the ends of the intervals have names, and the errors are std_errors."""

    params = pd.Series({"const": 1.0, "x": 0.94})
    std_errors = pd.Series({"const": 0.2, "x": 0.176})
    nobs, rsquared, rsquared_adj = 64.0, 0.19, 0.18
    model = SimpleNamespace(dependent=SimpleNamespace(cols=["income"]))

    def conf_int(self, level=0.95):
        return pd.DataFrame({"lower": [0.6, 0.6], "upper": [1.4, 1.29]}, index=["const", "x"])


class Methods:
    """A model with the parts of pyfixest: methods in the place of numbers."""

    _N, _r2, _adj_r2, _depvar = 64, 0.54, 0.53, "income"

    def coef(self):
        return pd.Series({"Intercept": 4.66, "x": 0.522})

    def se(self):
        return pd.Series({"Intercept": 0.4, "x": 0.05})

    def confint(self, alpha=0.05):
        return pd.DataFrame({"2.5%": [3.9, 0.42], "97.5%": [5.4, 0.62]}, index=["Intercept", "x"])


def test_models_of_other_packages():
    found = pm.estimates({"OLS": Methods(), "IV": Names()})
    table = found.table()
    assert table.data.loc["x"].tolist() == ["0.522 (0.050)", "0.940 (0.176)"]
    assert table.data.index.tolist() == ["constant", "x", "observations", "R²", "adjusted R²"] and "income" in repr(table)
    assert table.data.loc["observations"].tolist() == ["64", "64"] and table.data.loc["R²"].tolist() == ["0.54", "0.19"]
    one = pm.estimates({"OLS": Methods(), "IV": Names()}, "x")
    assert one.data[["estimate", "standard_error", "low", "high"]].to_numpy().tolist() == [[0.522, 0.05, 0.42, 0.62], [0.94, 0.176, 0.6, 1.29]]
    assert found.plot().text == one.plot().text  # only one coefficient is no constant, so the graph finds it
    assert "\\toprule" in table.latex() and table._repr_html_()


def test_regressions_of_statsmodels():
    smf = pytest.importorskip("statsmodels.formula.api")
    sm = pytest.importorskip("statsmodels.api")
    rng = np.random.default_rng(1)
    d = pd.DataFrame({"x": rng.normal(size=80), "z": rng.normal(size=80)})
    d["y"] = 1 + 0.5 * d.x - 0.2 * d.z + rng.normal(size=80)
    models = {"short": smf.ols("y ~ x", d).fit(), "long": smf.ols("y ~ x + z", d).fit(cov_type="HC1")}
    table = pm.estimates(models).table().data
    for name, model in models.items():  # the table of Appendix F
        for term in model.params.index:
            row = "constant" if term == "Intercept" else term
            assert table.loc[row, name] == f"{model.params[term]:.3f} ({model.bse[term]:.3f})".replace("-", "−")
        assert table.loc["adjusted R²", name] == f"{model.rsquared_adj:.2f}" and table.loc["observations", name] == "80"
    assert table.loc["z", "short"] == ""
    one = pm.estimates(models, "z")
    assert "There is no coefficient z in short." in one.text and one.data.low.iloc[0] == pytest.approx(models["long"].conf_int().loc["z", 0])
    with pytest.raises(ValueError, match="name the one to compare"):
        pm.estimates(models).plot()
    arrays = sm.OLS(d.y.to_numpy(), sm.add_constant(d[["x"]].to_numpy())).fit()
    assert pm.estimates({"arrays": arrays}).data.estimate.tolist() == pytest.approx(models["short"].params.tolist())


@pytest.mark.parametrize("call, told", [
    ("{}", "a dictionary with names and models"), ("[1, 2]", "a dictionary with names and models"), ("{'a': 'text'}", "a needs a fitted model"),
    ("{'a': (3, 1, 2)}", "in this order"), ("{'a': 1, 'b': {'c': 2}}", "Some of these names are groups"), ("{'a': {}}", "is empty"), ("Names()", "Give each model a name"),
    ("{'a': Names()}, 'X'", "Did you mean 'x'"), ("{'a': 1}, 3", "in quotation marks"),
])  # fmt: skip
def test_a_wrong_call_of_estimates_gets_help(call, told):
    with pytest.raises(ValueError, match=told):
        eval(f"pm.estimates({call})", {"pm": pm, "Names": Names})  # noqa: S307
