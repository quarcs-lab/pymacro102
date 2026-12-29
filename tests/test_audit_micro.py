"""What the audit of dsge, consumption, investment, and stock_price found: each test fails on the version before it."""

import json
import math
import random
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from helpers import HERE, moved, page_of, positions_of, same
from scipy.optimize import minimize_scalar

import pymacro102 as pm
from pymacro102._live import fit

sys.path.insert(0, str(Path(__file__).parent.parent / "tools"))
NUMBER = r"(−?\d[\d,]*(?:\.\d+)?)"


def number(text: str) -> float:
    return float(text.replace("−", "-").replace(",", ""))


def last(graph) -> str:
    return graph.steps[-1]["text"]


def places(graph, some: int = 60, seed: int = 5) -> list[dict]:
    chance = random.Random(seed)
    return [*positions_of(graph, 0), *({s["letter"]: chance.choice(s["values"]) for s in graph._picture.sliders} for _ in range(some))]


# Consumption ---------------------------------------------------------------------------------------


def plan(v: dict) -> float:
    """The best consumption today of a household with a borrowing limit, by numerical optimization."""
    money, back = v["f_today"] + v["y_today"], 1 + v["R"]
    most = min(money + v.get("b_max", math.inf), money + v["y_future"] / back - 1e-12)
    if most <= 1e-9:
        return 0

    def loss(c: float) -> float:
        return -(math.log(c) + v["β"] * math.log(max(1e-300, back * (money - c) + v["y_future"])))

    found = minimize_scalar(loss, bounds=(1e-12, most), method="bounded", options={"xatol": 1e-10}).x
    return min(found, most, key=loss) if "b_max" in v else found


def test_saving_is_a_flow_and_wealth_is_a_stock():
    m = pm.consumption(f_today=4, y_today=1, y_future=1)
    assert m["saving"] == pytest.approx(1 - m["c_today"]) and m["f_future"] == pytest.approx(5 - m["c_today"])
    assert m["f_future"] - 4 == pytest.approx(m["saving"])  # c_today + (f_future − f_today) = y_today, the budget of the book
    assert "It carries a financial wealth of 2.02 into the future. Its saving today, income minus consumption, is −1.98." in m.plot().text
    typed = "y_today = 1, y_future = 5, f_today = 2, R = 0.05, beta = 1\nX = f_today + y_today + y_future / (1 + R)\nc_today = X / (1 + beta)\n"
    assert pm.learn.consumption(typed + "saving = y_today - c_today").check().good
    assert not pm.learn.consumption(typed + "saving = f_today + y_today - c_today").check().good


@pytest.mark.parametrize("model", [pm.consumption(), pm.consumption(b_max=0), pm.consumption(f_today=-1, y_today=3, b_max=0.5)], ids=["free", "tight", "debt"])
def test_the_words_about_the_loan_agree_with_the_best_plan(model):
    graph = model.plot()
    for now in places(graph):
        here = moved(graph, now)
        v, text = here._state.now, here.text
        c = plan(v)
        if c <= 1e-6:
            assert "cannot pay for any consumption today" in text and not here.steps
            continue
        future = v["f_today"] + v["y_today"] - c
        assert number(re.search(f"household consumes {NUMBER} today", text)[1]) == pytest.approx(c, abs=0.006), (now, text)
        told = [(re.search(p, text), sign) for p, sign in ((f"It borrows {NUMBER},", -1), (f"a debt of {NUMBER} into", -1), (f"It saves {NUMBER} for", 1), (f"wealth of {NUMBER} into", 1))]
        told = [sign * number(m[1]) for m, sign in told if m]
        assert told == [pytest.approx(future, abs=0.006)] if told else abs(future) < 1e-5, (now, text)
        flow = re.search(f"income minus consumption, is {NUMBER}\\.", text)
        assert bool(flow) == (v["f_today"] != 0) and (not flow or number(flow[1]) == pytest.approx(v["y_today"] - c, abs=0.006)), (now, text)


def test_the_reason_knows_when_the_constraint_starts_and_stops_to_bind():
    early = pm.consumption(b_max=0, y_today=3, y_future=1)
    assert "so the borrowing constraint binds" in last(early.change(y_future=5).plot())
    tight = pm.consumption(b_max=0).plot()
    text = last(moved(tight, {"y_today": 6.0}))
    assert "does not bind any more" in text and "spreads" not in text
    text = last(moved(pm.consumption(b_max=1).plot(), {"R": 0.5}))
    assert "The loan costs more" in text and "log utility" not in text


def test_the_reason_of_the_interest_rate_has_a_direction():
    down, up = (last(moved(pm.consumption().plot(), {"R": r})) for r in (0.0, 0.5))
    assert "income rises, so total wealth rises" in down and "income falls, so total wealth falls" in up
    assert "saving pays more" not in down + up
    assert "There is no future income" in last(moved(pm.consumption(y_today=5, y_future=0).plot(), {"R": 0.5}))


def test_no_plan_without_any_money_today():
    with pytest.raises(ValueError, match="cannot pay for any consumption"):
        pm.consumption(f_today=-2, b_max=0)
    here = moved(pm.consumption(b_max=0).plot(), {"y_today": 0.0})
    assert "cannot pay" in here.text and "The household consumes" not in here.text and not here.steps


def test_a_bar_on_the_axis_shows_the_loan():
    graph = pm.consumption().plot()
    x0, x1 = next(t.x for t in graph.figure.data if t.mode == "lines" and list(t.y) == [0, 0])
    assert (x0, x1) == pytest.approx((1, 2.881), abs=1e-3)
    assert any(a.text == "loan: 1.88" for a in graph.figure.layout.annotations)


# Investment and the price of a share ---------------------------------------------------------------


@pytest.mark.parametrize("tax", [0, 0.35])
def test_the_user_cost_is_the_choice_of_a_firm(tax):
    """The firm keeps (1 − τ) of its product and pays interest, depreciation, and the loss of value of its capital."""
    m = pm.investment(tau=tax, gpk=0.01)
    best = minimize_scalar(lambda k: -((1 - tax) * 0.3 * k ** (1 / 3) - (0.02 + 0.08 - 0.01) * k), bounds=(1e-3, 9), method="bounded", options={"xatol": 1e-9}).x
    assert m["K*"] == pytest.approx(best, rel=1e-5)


@pytest.mark.parametrize("model", [pm.investment(), pm.investment(K=2), pm.investment(L=3, d=0.05)], ids=["start", "too much", "large"])
def test_no_q_below_zero_in_a_graph(model):
    graph = model.plot("tobin q")
    for now in places(graph, 40):
        here = moved(graph, now)
        v = here._state.now
        q = (v["A"] / 3 * (v["L"] / v["K"]) ** (2 / 3) - v["d"]) / v["R"]
        assert ("earns less than its depreciation" in here.text) == (q < 0), (now, here.text)
        assert all(y >= 0 for t in here.figure.data for y in t.y if y is not None and math.isfinite(y))
        assert "?" not in here.text.replace("equal to one?", "").replace("tell the firm?", ""), here.text


def test_the_slider_of_capital_ends_before_q_is_zero():
    slider = next(s for s in pm.investment().plot("tobin q")._picture.sliders if s["letter"] == "K")
    assert slider["values"][-1] < (0.3 / (3 * 0.08)) ** 1.5 and {0.5, 1, 1.2} <= set(slider["values"])
    assert "no meaning" in str(pm.investment(K=2).table()) and "no meaning" not in str(pm.investment().table())
    assert moved(pm.investment(K=2).plot("tobin q"), {"K": 1.0}).text.startswith("With K = 1 instead of 2, Tobin's q is 1.")


def test_a_sum_without_a_limit_has_no_price():
    cases = [
        (pm.stock_price(R=0.02).plot(), {"g": 0.03}, "dividend grows as fast"), (pm.stock_price(g=0.045).plot("price earnings"), {"R": 0.03}, "dividend grows as fast"),
        (pm.investment(d=0.02).plot("investment rate"), {"g_pk": 0.05}, "without any limit"), (pm.investment(d=0.02).plot(), {"g_pk": 0.05}, "without any limit"),
        (pm.stock_price(R=0.02).plot(x="g", y="p_s"), {"g": 0.03}, "dividend grows as fast"),
    ]  # fmt: skip
    for graph, now, why in cases:
        here = moved(graph, now)
        assert why in here.text and "no answer" in here.text and not re.search(r"falls|rises from|\?", here.text), here.text
        assert not here.steps and here.figure
    for y in ("p_s", "PE"):
        layout = pm.stock_price().plot(x="g", y=y).figure.layout
        assert layout.xaxis.range[1] < 0.05 and layout.yaxis.range[0] == 0
    for make, why in ((lambda: pm.stock_price(R=0.05, g=0.05), "no limit"), (lambda: pm.investment(gpk=0.1), "costs nothing")):
        with pytest.raises(ValueError, match=why):
            make()


def test_the_curve_of_a_share_holds_its_point():
    here = moved(pm.stock_price(g=0.03).plot(), {"R": 0.035})
    assert here.figure.data[1].x[0] < 0.035


def test_a_negative_rate_of_growth_is_a_fall():
    says = {"stay the same": lambda a, b: b == 0, "fall more slowly": lambda a, b: a < b < 0, "fall faster": lambda a, b: b < a < 0, "fall,": lambda a, b: b < 0 <= a,
            "rise faster": lambda a, b: b > a > 0, "rise more slowly": lambda a, b: 0 < b < a, "rise,": lambda a, b: b > 0 >= a}  # fmt: skip
    for start in (-0.04, 0, 0.03):
        graph = pm.investment(gpk=start).plot()
        for now in (-0.05, -0.02, 0.0, 0.01, 0.04):
            if now == start:
                continue
            text = moved(graph, {"g_pk": now}).steps[1]["text"]
            told = re.search(r"expected to ([^:]*):", text)[1]
            word = next(w for w in says if told.startswith(w))
            assert says[word](start, now), (start, now, text)
    text = moved(pm.stock_price().plot(), {"g": -0.02}).steps[1]["text"]
    assert "expected to shrink:" in text and "grow more slowly" not in text


def test_q_with_a_tax():
    """The firm keeps the share 1 − τ of what its machines earn. So q is one at the desired capital, with a tax too."""
    for tax in (0, 0.1, 0.35, 0.6):
        m = pm.investment(tau=tax)
        assert m.change(K=m["K*"])["q"] == pytest.approx(1, abs=1e-9) and m["q"] == pytest.approx(((1 - tax) * m["MPK"] - 0.08) / 0.02)
    graph = pm.investment(tau=0.1).plot("tobin q")
    assert "The book writes q without a tax" in graph._picture.source and "leaves out" not in graph.text
    both = pm.investment(tau=0.1, gpk=0.01).plot("tobin q")
    assert "leaves out the change of the price of capital" in both.text and "so q is one" not in both._picture.source


# DSGE ----------------------------------------------------------------------------------------------


def test_the_labor_market_is_the_choice_of_firms_and_households():
    """Firms pay the tax on sales, so it moves labor demand. Households compare the wage with their free time."""
    m, w = pm.dsge(W_bar=0.7, tau=0.1, A=0.9, K=1.3), 0.7
    firm = minimize_scalar(lambda x: -(0.9 * 0.9 * 1.3 ** (1 / 3) * math.exp(x * 2 / 3) - w * math.exp(x)), bounds=(-9, 5), method="bounded", options={"xatol": 1e-9}).x
    home = minimize_scalar(lambda x: -(w / 0.6 * math.exp(x) - math.exp(2 * x) / (2 * 0.9)), bounds=(-9, 5), method="bounded", options={"xatol": 1e-9}).x
    assert (m["L_d"], m["L_s"]) == pytest.approx((math.exp(firm), math.exp(home)), rel=1e-5)
    assert "labor income" not in m.meaning["τ"] and "labor income" not in pm.dsge.__doc__


@pytest.mark.parametrize("rho", [0, 0.5, 0.958, 0.99, 0.999])
def test_the_first_effect_of_a_shock_does_not_depend_on_its_persistence(rho):
    graph = pm.dsge(A=0.97, rho=rho).plot("impulse response")
    assert "output is 4.5 percent below" in graph.text and "employment is 2.3 percent below" in graph.text
    assert graph.figure.data[1].y[0] == pytest.approx(-3) and graph.figure.data[3].y[0] == pytest.approx(100 * (0.97**1.5 - 1))


def test_a_smaller_negative_shock_is_no_jump_up():
    calm = pm.dsge().plot("impulse response")
    assert "The negative shock of quarter 0 is smaller" in moved(calm, {"A": 0.99}).steps[1]["text"]
    assert "The negative shock of quarter 0 is larger" in moved(calm, {"A": 0.9}).steps[1]["text"]
    assert "positive now, and not negative" in moved(calm, {"A": 1.05}).steps[1]["text"]
    assert "There is no shock now" in moved(calm, {"A": 1.0}).steps[1]["text"]
    assert "The positive shock of quarter 0 is smaller" in moved(pm.dsge(A=1.05).plot("impulse response"), {"A": 1.02}).steps[1]["text"]


def test_the_words_of_the_impulse_response():
    assert "as an example" in pm.dsge().plot("impulse response").text and "as an example" not in pm.dsge(A=0.97).plot("impulse response").text
    assert "Move A away from 1" in pm.dsge().change(tau=0.1).plot("impulse response").text
    assert "In the next quarter, the shock is gone." in pm.dsge(A=0.97, rho=0).plot("impulse response").text
    sticky = pm.dsge(W_bar=0.75, A=0.97).plot("impulse response").text
    assert "a wage lasts 3.8 quarters on average" in sticky and "output is 27.9 percent below its steady state" in sticky
    assert "The shock is not the only reason" in sticky and "employment would then be 29.8 percent below its steady state in quarter 0" in sticky
    fixed = pm.dsge(W_bar=0.75, A=0.97, xi=1).plot("impulse response").text
    assert "The nominal wage never changes here" in fixed and "catches up" not in fixed
    clears = pm.dsge()["w*"]
    assert "The shock is not the only reason" not in pm.dsge(W_bar=clears, A=0.97).plot("impulse response").text


def test_the_short_side_of_the_market():
    """Below the market-clearing wage, a lower real wage lowers employment along labor supply."""
    for start, now, word, not_word in (
        (0.6, 1.05, "employment falls along labor supply", "firms want more"), (0.6, 0.95, "employment rises along labor supply", "fewer"),
        (0.75, 1.05, "firms want more of them", "households"), (0.75, 1.3, "Below this wage, households are the short side", "nothing"), (0.6, 0.8, "Above this wage, firms are the short side", "nothing"),
    ):  # fmt: skip
        graph = moved(pm.dsge(W_bar=start).plot(), {"P": now})
        step = next(s for s in graph._walk() if s["name"].startswith("Movement along"))
        assert word in step["text"] and not_word not in step["text"], step["text"]
        arrow = graph._step_picture(step)[0][-1]
        wage = [start + (start / now - start) * i / 20 for i in range(21)]
        assert arrow["y"] == pytest.approx(wage) and arrow["x"] == pytest.approx([min((2 / 3 / w) ** 3, 1.5 * w) for w in wage])


def test_two_economies_get_words_for_both():
    text = pm.dsge(name="Calm").compare(pm.dsge(A=0.9, name="Shock")).plot().text
    assert "In Calm, there is no shock" in text and "In Shock, productivity is 10 percent below" in text
    text = pm.dsge(name="Before").compare(pm.dsge(tau=0.05, name="Tax")).plot().text
    assert "There is no shock in Before, and none in Tax" in text and "does not show that these levels can differ" in text


def test_a_flexible_wage_stays_flexible_beside_a_sticky_one():
    graph = pm.dsge(W_bar=0.75, A=0.97, name="Sticky").compare(pm.dsge(A=0.97, name="Flexible")).plot()
    assert graph.figure.data[4].y[0] == pytest.approx(100 * (0.97**0.75 - 1), rel=1e-6) and "of the nominal wages in Sticky change to the level that clears the market" in graph.text


def test_a_prediction_is_about_the_quarter_of_the_shock():
    m = pm.dsge(W_bar=0.75)
    assert "Your prediction is right" in m.predict(A=0.9, L=0.51).text
    assert "after 40 quarters" in m.predict(A=0.9, L=0.66, after=40).text
    text = pm.dsge().predict("A = 0.9", "L* = 0.92").text
    assert "How the economy gets there" not in text and "moves along the curve" in text


# Questions, texts, and the browser -----------------------------------------------------------------


@pytest.mark.parametrize("make, wrong", [
    (lambda: pm.dsge(W_bar=0.6).plot(), "Why does employment rise"), (lambda: pm.dsge(A=0.8).plot(), "Move A to 0.9"), (lambda: pm.dsge(rho=0.5).plot("impulse response"), "smaller"),
    (lambda: pm.stock_price(g=0.03).plot(), "Move g to 0.02"), (lambda: pm.investment(tau=0.5).plot("investment rate"), "Move tau to 0.35"), (lambda: pm.stock_price(g=0.04).plot(), "Raise g"),
])  # fmt: skip
def test_a_question_does_not_state_a_result(make, wrong):
    assert wrong not in make().text


def test_the_texts_of_the_chapters():
    import chapters
    import lessons
    import model_pages

    page = str(vars(model_pages.PAGES["dsge"]) if hasattr(model_pages.PAGES["dsge"], "__dict__") else model_pages.PAGES["dsge"])
    assert "pm.dsge().change(A=0.8).plot()" in page and "Output, employment, and the wage follow it" not in page
    every = " ".join(Path(m.__file__).read_text() for m in (chapters, lessons, model_pages))
    for wrong in ("machines stand still", "of the same size", "workers are as productive as before", "would change nothing. So a sticky", "puts the coin in the bank"):
        assert wrong not in every, wrong


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_the_browser_agrees_where_a_model_has_no_answer():
    graphs = [
        pm.investment(K=2).plot("tobin q"), pm.investment(d=0.02).plot(), pm.investment(d=0.02).plot("investment rate"), pm.stock_price(R=0.02).plot(), pm.stock_price().plot(x="g", y="p_s"),
        pm.consumption(b_max=0).plot(), pm.consumption(f_today=-1, y_today=3, b_max=0.5).plot("consumption function"), pm.dsge(W_bar=0.6).plot(),
        pm.dsge(W_bar=0.75, A=0.95, name="Sticky").compare(pm.dsge(A=1.02, name="Flexible")).plot(),
    ]  # fmt: skip
    jobs, mine = [], []
    for graph in graphs:
        page, p = page_of(graph), graph._picture
        for now in places(graph, 4):
            scene = moved(graph, now)._scene
            data, layout = scene.resolve(p.data), scene.resolve(p.layout)
            jobs.append({"page": page, "now": now, "year": None})
            mine.append({"title": scene.resolve(p.title), "story": scene.story(p.story), "data": data, "layout": layout, "legend": fit(data, layout, scene.resolve(p.legend or [])), "moves": scene.resolve(p.moves or [])})
    done = subprocess.run(["node", HERE / "live.js"], input=json.dumps(jobs), capture_output=True, text=True, check=True)
    for job, a, b in zip(jobs, mine, json.loads(done.stdout), strict=True):
        same(a, b, str(job["now"]))
