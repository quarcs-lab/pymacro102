"""What the audit found in the parts that all models share: checks, predictions, programs, tables, numbers, and words."""

import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from economies import ECONOMIES

import pymacro102 as pm
from pymacro102 import _equations as eq
from pymacro102._table import _aligned, _latex, _letter
from pymacro102._words import many, show, the, typed, with_article

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
L = pm.learn


def example(name: str) -> str:
    """The typed model in the help of a function."""
    return re.search(r"'''\n(.*?)'''", getattr(L, name).__doc__, re.S)[1]


def ran(model, years: int = 50) -> dict:
    space: dict = {}
    exec(str(model.python(years=years)), space)
    return space


# Predictions ----------------------------------------------------------------------------------------


@pytest.mark.parametrize("now, guess, right", [(0.01, "up", False), (0.01, "down", True), (0.03, "up", True), (0.02, "same", True), (0.03, "same", False)])
def test_two_paths_in_the_same_year_are_compared_and_nothing_goes_down(now, guess, right):
    """Income grows by 1 percent and not by 2: it still rises, and it is lower than without the change."""
    text = pm.growth().predict(g=now, y=guess, after=20).text
    assert text.startswith("Your prediction is right") == right
    assert not re.search(r"goes (up|down)", text)
    word = "the same as without the change" if now == 0.02 else "lower than" if now < 0.02 else "higher than"
    assert word in text and show(6 * (1 + now) ** 20) in text


def test_a_prediction_without_a_change_compares_with_this_year():
    text = pm.growth().predict(y="up", after=20).text
    assert text.startswith("Your prediction is right: y goes up from 6 to 8.92")


def test_the_debt_ratio_still_rises():
    text = pm.government_debt().predict(d=1, b="up").text
    assert "goes down" not in text and "101.48" in text and "This is lower than without the change" in text


def test_two_numbers_that_look_the_same_are_not_a_rise():
    text = pm.solow().predict(s=0.401, y="up", after=50).text
    assert "only a little higher" in text and "from 2 to 2" not in text


def test_a_letter_with_a_star_can_belong_to_a_year():
    money = pm.quantity_theory()
    text = money.predict("g_M = 10", "P* = up", after=10).text
    assert text.startswith("Your prediction is right") and "1.93 after 10 years" in text and "1.21" in text
    shock = pm.dsge().predict("A = 0.9", "Y* = down", after=8).text
    assert "0.895 after 8 quarters" in shock
    assert "0.854" in pm.dsge().predict("A = 0.9", "Y* = down").text  # without a moment, the first answer is the one of this quarter
    steady = pm.solow().predict("s = 0.6", "y* = up", after=20).text
    assert "2.45" in steady and "needs no year" in steady
    with pytest.raises(ValueError, match="steady state"):
        pm.solow().predict("s = 0.6", "y* = up", after="nonsense")


def test_a_star_can_be_left_out():
    assert "K* goes down" in pm.investment().predict(R=0.04, K="down").text
    assert "L* goes down" in pm.labor_market().predict(tau=0.25, L="down").text
    assert "π* = 7" in pm.quantity_theory().predict(g_M=10, pi=7).text
    with pytest.raises(ValueError) as problem:
        pm.investment().predict(R=0.04)
    for call in re.findall(r"\.predict\((.*?)\)", str(problem.value)):
        compile(f"f({call})", "message", "eval")  # a student can copy the example


def test_the_prediction_of_the_is_curve_has_the_axes_of_its_graph():
    for graph in (pm.is_curve().plot(), pm.is_curve().predict(R=6, Y_tilde=2), pm.is_curve().plot(x="R", y="Y_tilde")):
        assert graph.figure.layout.yaxis.title.text.startswith("Real interest rate")


# Checks of typed models -----------------------------------------------------------------------------


def test_a_wrong_law_of_motion_is_found():
    wrong = L.bathtub("s = 0.01, f = 0.2, u0 = 0.1\n next u = u + s\n u* = s / (s + f)")
    right = L.bathtub("s = 0.01, f = 0.2, u0 = 0.1\n next u = u + s (1 - u) - f u\n u* = s / (s + f)")
    assert wrong.check().good is False and right.check().good is True
    assert "converges" not in wrong.plot().text and "converges to its natural rate" in right.plot("path").text
    assert wrong.plot().figure.data[-1].y[-1] == pytest.approx(wrong.simulate(months=24).data.u.iloc[-1])
    assert L.growth("g = 0.02, y0 = 6\n next y = (1 + g) y").check().good is True
    with pytest.raises(eq.EquationError, match="Keep one"):
        L.solow("s = 0.4, d = 0.1, A = 1, k0 = 2.7\n y = A k^(1/3)\n Δk = s y - d k\n next k = k")


def test_a_line_that_the_library_does_not_have_is_named():
    alone = L.consumption("y_today = 1, y_future = 5, f_today = 0, R = 0.05, beta = 1\n X = f_today + y_today + y_future / (1 + R)\n c = X / 5")
    check = alone.check()
    assert check.good is None and "has no letter c," in check.text and "consumes 2.88" not in alone.plot().text
    added = L.bathtub(example("bathtub") + "\n gap = u - u*")
    assert added.check().good is None and added.check().text.count("✓") == 2
    text = added.plot().text  # the graph of the library stays, and it says what it leaves out
    assert "Month 0" in text and "does not show your line gap = u − u*" in text and added.plot(y="gap").figure.data
    helps = L.solow("s = 0.4, d = 0.1, A = 1, k0 = 2.7\n y = A k^(1/3)\n I = s y\n Δk = I - d k")
    assert helps.check().good is True  # I is part of a compared line, so it needs no words of its own


def test_a_number_in_the_place_of_an_equation():
    text = "s = 0.4, d = 0.1, A = 1, k0 = 2.7\n y = A k^(1/3)\n Δk = s y - d k\n k* = "
    assert "only for these numbers" in L.solow(text + "8").check().text and "You typed k* = 5" in L.solow(text + "5").check().text


def test_the_check_works_for_a_model_in_one_line():
    assert pm.solow().check().good is True
    found = pm.solow(k0=2.7).change("y = A k^(1/2)").check()
    assert found.good is False and "≠ Your equation y = A k^(1/2)" in found.text and found.plot().figure.data
    for calls in ECONOMIES.values():
        assert eval(calls[0], {"pm": pm}).check().good is True  # noqa: S307
    with pytest.raises(ValueError, match="own model"):
        L.model("a = 2\n b = a").check()


def test_the_graph_of_a_check_uses_the_numbers_of_now():
    wrong = L.solow("s = 0.4, d = 0.1, A = 1, k0 = 8\n y = A k^(1/2)\n Δk = s y - d k").change(k0=4)
    assert "With k = 4, your equation gives y = 2" in wrong.check().plot().text


def test_a_check_with_a_missing_number_still_has_its_graph():
    check = L.phillips_curve("Y_tilde = 2, nu = 0.5, past pi = 2\n pi = past pi - nu Y_tilde").check()
    assert check.good is False and "your equation gives π = 1, and the library gives π = 3" in check.plot().text


def test_numbers_that_look_the_same_get_more_decimals():
    text = L.solow("s = 0.4, d = 0.1, A = 1, k0 = 2.7\n y = A k^0.333\n Δk = s y - d k").check().text
    assert "almost right here" in text and "Write 1/3" in text
    for a, b in re.findall(r"gives ([\d.]+), and .*? gives ([\d.]+)\.", text):
        assert a != b
    spoiled = L.consumption("y_today = 1, y_future = 5, f_today = 0, R = 0.05, beta = 1\n X = f_today + y_today + y_future\n c_today = X / (1 + beta)").check().text
    assert "With your X, it gives c_today = 3, and not 2.88" in spoiled


FORMS = [
    ("romer", "", "g_y* = (1 + n)^gamma - 1", "exact form", "g_y* = (1 + n)^(3/2 gamma) - 1"),
    ("solow_romer", "", "g_y* = 3/2 gamma n", "an approximation", "g_y* = gamma n"),
    ("fisher", "i = 4, pi = 2", "R = 100 ((1 + i / 100) / (1 + pi / 100) - 1)", "exact form", "R = 100 (1 + i / 100) / (1 + pi / 100) - 1"),
    ("quantity_theory", "M = 100, V = 2, Y = 200, g_M = 5, g_Y = 3, g_V = 0\nP* = M V / Y", "pi* = 100 ((1 + g_M / 100) (1 + g_V / 100) / (1 + g_Y / 100) - 1)", "exact form", "pi* = 100 ((1 + g_M / 100) / (1 + g_V / 100) / (1 + g_Y / 100) - 1)"),
    ("growth", "g = 0.02, y0 = 6\nΔy = g y", "t_double = 70 / (100 g)", "an approximation", "t_double = 72 / (100 g)"),
    ("government_debt", "b0 = 99.5, i = 0.03, g = 0.04, d = 2", "Δb = (i - g) b + d", "an approximation", "Δb = (i - g) b - d"),
    ("currency_peg", "i_w = 0.05, fall = 0.1, P_w = 92, E_fix = 0.92", "i = i_w + fall", "an approximation", "i = i_w - fall"),
]


@pytest.mark.parametrize("name, start, form, words, wrong", FORMS)
def test_an_exact_and_an_approximate_form_are_both_right(name, start, form, words, wrong):
    model = lambda line: getattr(L, name)((start or example(name)) + "\n" + line)  # noqa: E731
    good, bad = model(form).check(), model(wrong).check()
    assert good.good is True and "≈" in good.text and words in good.text and "≠" not in good.text
    assert bad.good is False and "≈" not in bad.text


# Typed graphs ---------------------------------------------------------------------------------------


@pytest.mark.parametrize("line", ["s y - d k - n k", "s y - n k - d k", "-(d + n) k + s y", "s y - (n + d) k", "s y - (d k + n k)", "-d k - n k + s y"])
def test_investment_and_depreciation_in_every_order(line):
    model = L.solow(f"s = 0.4, d = 0.1, A = 1, k0 = 2.7, n = 0.02\n y = A k^(1/3)\n Δk = {line}")
    assert "investment adds 0.557" in model.plot().text and "take away 0.324" in model.plot().text


def test_the_boom_of_a_typed_phillips_curve_has_no_end():
    model = L.phillips_curve("Y_tilde = 2\nnu = 0.5\no = 0\npast pi = 2\npi = past pi + nu Y_tilde + o")
    assert model.simulate(years=10).data["π"].iloc[-1] == 12 and "12 percent in year 10" in model.plot("path").text
    steps = model.change(nu=1).plot("path").steps
    assert not any("back at potential" in s["text"] for s in steps)


@pytest.mark.parametrize("name", ["as_ad", "open_economy"])
def test_a_typed_economy_with_a_shock_starts_calm_as_the_short_form_does(name):
    model = getattr(L, name)(example(name))
    short = model._fast(model._numbers)
    for g in model.graphs:
        assert model.plot(g).text == short.plot(g).text and [s["text"] for s in model.plot(g).steps] == [s["text"] for s in short.plot(g).steps]


# Programs -------------------------------------------------------------------------------------------


@pytest.mark.parametrize("a", [-3.3, -0.7, 0.3, 1.4, 2.9])
def test_the_program_solves_straight_lines(a):
    for model in (pm.as_ad().change(a=a), pm.open_economy().change(R_w=5 + a)):
        last = model.simulate(years=50).data.iloc[-1]
        assert ran(model)["Y_tilde"] == pytest.approx(last["Y_tilde"], abs=1e-7)


def test_the_program_counts_the_years_of_the_table():
    model = pm.deflationary_spiral().change(i_bar=5, a=-3)
    assert "range(1, 51)" in str(model.python())
    for year, gap in ((1, -6), (2, -9), (3, -13.5)):
        assert ran(model, year)["Y_tilde"] == pytest.approx(gap) and ran(model, year)["year"] == year


@pytest.mark.parametrize("model", [lambda: pm.government_debt(b0=250, i=0.01, g=0.01, d=3), lambda: pm.foreign_debt(r=0.04)])
def test_a_steady_state_that_does_not_exist_does_not_stop_the_program(model):
    model = model()
    stock = model.main
    space = ran(model, 20)
    assert space[stock] == pytest.approx(model.simulate(years=20).data[stock].iloc[-1]) and space[f"{stock}_star"] != space[f"{stock}_star"]
    assert "does not exist" in str(model.python())


# Numbers --------------------------------------------------------------------------------------------


@pytest.mark.parametrize("value, text", [(2.1e13, "21000000000000"), (5e-5, "0.00005"), (2.65685e20, "265685000000000000000"), (1 / 3, "1/3"), (400, "400")])
def test_numbers_are_typed_without_an_e(value, text):
    assert typed(value) == text


def test_the_real_numbers_of_the_united_states():
    assert pm.quantity_theory(M0=2.1e13, V0=1.3, Y0=2.3e13)["P*"] == pytest.approx(1.187, abs=1e-3)
    assert pm.production(K=5e13, L=1.6e8, A=300).plot().text and pm.solow().change(d=0.00005).plot().text and pm.foreign_debt(nx=0.00005).plot().text
    assert "× 10^20" in repr(pm.augmented_solow(alpha=0.6, beta=0.38).table()) and pm.romer(N0=8e12).plot().text and repr(pm.romer(gamma=100))
    assert L.model("M = 2.1e13\n x = 1e-3 M").x == pytest.approx(2.1e10)
    with pytest.raises(eq.EquationError, match="two things"):
        L.model("e = 2\n x = 2e-3")


def test_half_a_cent_goes_up():
    assert (show(2.025), show(4.075), show(1.125), show(0.0125)) == ("2.03", "4.08", "1.13", "0.0125") and _aligned([2.025, 4.075]) == ["2.03", "4.08"]


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_the_browser_writes_the_same_numbers():
    import json
    import random

    chance = random.Random(3)
    numbers = [k / 1000 for k in range(-6000, 6000, 5)] + [chance.uniform(-1, 1) * 10 ** chance.randint(-8, 25) for _ in range(5000)] + [1e15, 9.99999e15]
    source = (ROOT / "src/pymacro102/web/live.js").read_text(encoding="utf-8")
    part = source[source.index("  function clean(x)") : source.index("  // One equation")]
    code = part + "console.log(JSON.stringify(JSON.parse(require('fs').readFileSync(0)).map((x) => [show(x), show(x, 2)])))"
    done = subprocess.run(["node", "-e", code], input=json.dumps(numbers), capture_output=True, text=True, check=True)
    assert json.loads(done.stdout) == [[show(x).replace("-", "−"), show(x, 2)] for x in numbers]


# Tables ---------------------------------------------------------------------------------------------


def test_small_numbers_stay_when_a_column_becomes_large():
    growth, romer = str(pm.growth(g=0.08).table(years=100, every=20)), str(pm.romer().table(years=100, every=50))
    assert "0.48" in growth and "1,055.89" in growth and romer.splitlines()[2].split()[5:7] == ["1.36", "1.36"]
    assert _aligned([1200, 3300.4]) == ["1,200", "3,300"]


def test_latex_knows_every_letter():
    """The usual LaTeX stops at a raw Greek letter."""
    for calls in ECONOMIES.values():
        latex = eval(calls[0], {"pm": pm}).table().latex()  # noqa: S307
        assert latex.isascii(), latex
    assert _latex("ν") == r"$\nu$" and _latex("Y_tilde") == r"$\tilde{Y}$" and _latex("E_fix") == r"$E_{\mathrm{fix}}$" and _latex("g_k") == "$g_{k}$"
    assert "<i>Y\u0303</i>" in _letter("Y_tilde", head=False) and "<i>y</i><sub>today</sub>" in _letter("y_today") and "apples<sub>n</sub>" in _letter("apples_n")


def test_equations_put_parentheses_and_bars_into_powers():
    latex = pm.development_accounting().equations()._repr_latex_()
    assert r"\left(\frac{K}{Y}\right)^{\alpha / (1 - \alpha)}" in latex and r"\frac{K}{Y}^" not in latex
    assert r"\left(\frac{\hat{y}_t}{\hat{y}^*}\right)^" in pm.convergence().equations()._repr_latex_()
    assert r"\bar{K}^{\bar{\alpha}}\, \bar{L}^{1 - \bar{\alpha}}" in pm.production().equations()._repr_latex_()


# Calls that did something else than the student wanted ----------------------------------------------


@pytest.mark.parametrize("call, words", [
    (lambda: pm.solow().table(years=5, s={20: 0.6}), "after the last year"),
    (lambda: pm.solow().table(years=5, s={1.5: 0.6}), "whole number"),
    (lambda: pm.deflationary_spiral().table(years=5, a={0: 1}), "first year of this table is 1"),
    (lambda: pm.is_curve().simulate(b=[1, 2, 3]), "Change R first"),
    (lambda: pm.solow().plot(sliders=["q"]), "s, d, A, k0"),
    (lambda: pm.solow().plot(x="k", y=[]), "each axis"),
    (lambda: pm.solow(name=5), "quotation marks"),
])  # fmt: skip
def test_calls_get_an_answer_and_no_silence(call, words):
    with pytest.raises(ValueError, match=words):
        call()


def test_sliders_and_quarters_have_the_names_of_the_page():
    assert [s["letter"] for s in pm.solow().plot(sliders=["k0"])._picture.sliders] == ["k"]
    assert [s["letter"] for s in pm.phillips_curve().plot(sliders=["pi_start"])._picture.sliders] == ["past π"]
    assert pm.dsge().table(quarters=4).data.equals(pm.dsge().table(years=4).data)
    assert str(pm.solow().table(years=1)).startswith("Islandia, 1 year\n")


# Words ----------------------------------------------------------------------------------------------


def test_articles_and_plurals():
    assert many("workers who produce output") and many("new people in one year") and many("net foreign assets as a share of GDP")
    assert not many("number of people") and not many("consumption") and not many("gross domestic product as a whole")
    for name in ("net investment", "income per person", "total factor productivity", "human capital per effective worker", "labor", "y", "Δk", "g_k", "k*"):
        assert with_article(name) == name
    assert with_article("wage") == "the wage" and with_article("human capital of a worker") == "the human capital of a worker"
    assert the("Cayman Islands") == "the Cayman Islands" and the("Comoros") == "the Comoros" and the("Japan") == "Japan"
    text = pm.romer().simulate(years=12).plot("L_y").text
    assert text.startswith("Do workers who produce output keep changing, or do they")


def test_the_page_for_assistants_tells_the_units():
    import build_llms

    for text in (build_llms.RULES, (ROOT / "docs/use-with-llms.qmd").read_text(encoding="utf-8")):
        assert "rates are in percent" in text and "Rates and shares are fractions, so" not in text
        percent = re.search(r"short-run models \((.*?)\)", re.sub(r"[`\s]+", " ", text).replace("( ", "(").replace(" )", ")"))[1]
        for name in re.split(r"\s*,\s*", percent.replace(" ", "")):
            assert "percent" in getattr(pm, name).__doc__


def test_a_letter_that_the_library_takes_as_a_number_and_a_table_of_quarters():
    check = L.is_curve("i = 7, pi = 2, a = 0, b = 2, r_bar = 5\n R = i - pi\n Y_tilde = a - b (R - r_bar)").check()
    assert check.good is None and "takes R as a number" in check.text and "≠" not in check.text
    assert "may need a change too" in pm.solow().change("y = A k^(1/2)", "k* = (s A / d)^2").check().text
    assert len(str(pm.dsge().table(quarters=40)).splitlines()) < 16
