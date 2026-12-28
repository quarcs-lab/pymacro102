"""The numbers of the book, for every model except the Solow model, and what the typed form shares with the short one."""

import sys
from pathlib import Path

import numpy as np
import pytest
from economies import ECONOMIES
from helpers import moved

import pymacro102 as pm
from pymacro102._words import show

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from model_pages import LEARNED, PAGES, TRIED  # noqa: E402

NAMES = sorted(ECONOMIES)
CRISIS = pm.as_ad(b=1, m=1, nu=0.5, years=8).change(a=-2, f=4)
BOOM = pm.as_ad(years=9).change(a=2)


def after(model, letter, year):
    return model.simulate(years=max(year, 1)).data[letter].loc[year]


@pytest.mark.parametrize("found, right", [
    # Chapter 3
    (lambda: after(pm.growth(), "y", 100), 43.5), (lambda: pm.growth()["t_double"], 35.0), (lambda: pm.growth()["t_70"], 35),
    # Chapter 4
    (lambda: pm.production(K=8, L=64)["Y*"], 32), (lambda: pm.production(A=4, K=8)["y*"], 8), (lambda: pm.production()["w*"], 2 / 3),
    # Chapter 6
    (lambda: 100 * pm.romer()["g_y*"], 3), (lambda: 100 * pm.romer().change(z=8)["g_y"], 22.37), (lambda: 100 * pm.romer(gamma=0.7)["g_y"], 3.47),
    (lambda: 100 * pm.solow_romer()["g_Y*"], 6.09), (lambda: pm.romer(z=8)["y*"] / pm.romer()["y*"], 3.48),
    # Chapter 7
    (lambda: pm.labor_market()["L*"], 45), (lambda: pm.labor_market()["w*"], 55), (lambda: pm.labor_market(tau=0.25)["L*"], 37.14), (lambda: pm.labor_market(tau=0.25)["w*"], 62.86),
    (lambda: pm.labor_market(a_d=80)["L*"], 35), (lambda: pm.labor_market(a_d=80)["w*"], 45), (lambda: 100 * pm.bathtub()["u*"], 4.76),
    # Chapter 8
    (lambda: pm.quantity_theory()["P*"], 1), (lambda: pm.quantity_theory()["π*"], 2), (lambda: pm.fisher()["R"], 2), (lambda: pm.fisher(pi=8)["R"], -4),
    (lambda: pm.seigniorage(sigma=5)["g_M"], 150), (lambda: pm.seigniorage(sigma=5)["π"], 142.7), (lambda: pm.seigniorage(sigma=2)["g_M"], 31.6), (lambda: pm.seigniorage(sigma=2)["π"], 27.7), (lambda: pm.seigniorage()["ceiling"], 8.3),
    # Chapters 9, 11, and 12
    (lambda: pm.okun_law(Y_tilde=-2)["u"], 6), (lambda: pm.is_curve(R=6)["Y_tilde"], -2), (lambda: pm.is_curve(a=2)["Y_tilde"], 2), (lambda: pm.is_curve(x=1 / 3, R=6)["Y_tilde"], -3),
    (lambda: pm.is_mp(i=8)["R"], 6), (lambda: pm.is_mp(i=8)["Y_tilde"], -2), (lambda: pm.is_mp(a=-2, i=6)["Y_tilde"], 0), (lambda: pm.phillips_curve(o=2)["π"], 4),
    *[(lambda t=t: after(pm.phillips_curve(pi_start=10, Y_tilde=-2), "π", t), 10 - t) for t in range(1, 6)],
    # Chapter 13
    *[(lambda t=t, y=y: after(pm.as_ad().change(o=2), "π", t), y) for t, y in ((1, 3), (2, 2.5), (3, 2.25))],
    *[(lambda t=t: after(pm.as_ad().change(o=2), "Y_tilde", t), -(0.5 ** (t - 1))) for t in (1, 2, 3)],
    *[(lambda t=t, y=y: after(pm.as_ad(pi_bar=4).change(pi_bar=2), "π", t), y) for t, y in ((0, 4), (1, 3), (2, 2.5))],
    (lambda: after(BOOM, "π", 9), 4.0), (lambda: after(BOOM, "π", 10), 3.0), (lambda: after(BOOM, "Y_tilde", 10), -1.0),
    # Chapter 14
    (lambda: pm.is_mp(i=2, pi=2, a=-2, b=1, r_bar=2, f=4)["Y_tilde"], -4),
    *[(lambda t=t, y=y: after(CRISIS, "Y_tilde", t), y) for t, y in ((1, -4), (2, -2.67), (3, -1.78))],
    *[(lambda t=t, y=y: after(CRISIS, "π", t), y) for t, y in ((1, 0), (2, -1.33), (3, -2.22))],
    *[(lambda t=t, y=y: after(pm.deflationary_spiral(i_bar=5, a=-3), "Y_tilde", t), y) for t, y in ((1, -6), (2, -9), (3, -13.5))],
    # Chapter 15
    (lambda: pm.dsge()["L*"], 1), (lambda: pm.dsge()["w*"], 2 / 3), (lambda: pm.dsge(A=0.9)["L*"], 0.92), (lambda: pm.dsge(A=0.9)["w*"], 0.62), (lambda: pm.dsge(A=0.9)["Y*"], 0.85),
    (lambda: pm.dsge(W_bar=0.75)["L"], 0.702), (lambda: pm.dsge(W_bar=0.75, P=1.05)["L"], 0.813),
    # Chapter 16
    (lambda: pm.consumption()["X"], 5.762), (lambda: pm.consumption()["c_today"], 2.881), (lambda: pm.consumption()["c_future"], 3.025), (lambda: pm.consumption(b_max=0)["c_today"], 1),
    # Chapter 17
    (lambda: pm.investment()["uc"], 0.1), (lambda: pm.investment()["K*"], 1), (lambda: pm.investment(tau=0.35)["uc"], 0.154), (lambda: pm.investment(tau=0.35)["K*"], 0.524),
    (lambda: pm.investment(K=0.5)["q"], 3.94), (lambda: pm.stock_price()["p_s"], 60), (lambda: pm.stock_price(g=0.02)["p_s"], 100), (lambda: pm.stock_price(g=0.02)["PE"], 16.7),
    # Chapter 18
    (lambda: pm.government_debt()["b*"], 208), (lambda: after(pm.government_debt(), "b", 60), 147.2), (lambda: after(pm.government_debt(i=0.05), "b", 60), 338), (lambda: pm.government_debt(i=0.05)["stabilizing"], 0.957),
    # Chapter 19
    (lambda: pm.foreign_debt()["f*"], -0.78), (lambda: pm.trade()["p"], 25), (lambda: pm.trade()["w_n"], 400), (lambda: pm.trade()["computers_s"], 2), (lambda: pm.trade()["gain_n"], 58.1), (lambda: pm.trade()["gain_s"], 41.4),
    # Chapter 20
    (lambda: pm.exchange_rate()["E_bar"], 0.92), (lambda: pm.exchange_rate(i=0.06)["E"], 0.9288), (lambda: pm.exchange_rate(i=0.06, n=5)["E"], 0.965),
    (lambda: after(pm.open_economy(R_w=7), "Y_tilde", 1), 1), (lambda: after(pm.open_economy(R_w=7), "π", 1), 3), (lambda: after(pm.open_economy(R_w=7), "NX", 1), 1.5), (lambda: after(pm.open_economy(R_w=7), "Y_tilde", 10), -1.0),
    (lambda: pm.currency_peg()["i"], 0.05), (lambda: pm.currency_peg(fall=0.1)["i"], 0.167), (lambda: pm.currency_peg(i_w=0.03, fall=0.05)["i"], 0.084), (lambda: pm.currency_peg()["P"], 100),
    # Appendices D to G
    (lambda: pm.growth_accounting()["g_A"], 1), (lambda: pm.convergence()["β"], 0.0533), (lambda: pm.convergence()["half_life"], 13.0), (lambda: pm.convergence()["exact_half_life"], 10.5),
    (lambda: pm.convergence(start=0.25)["exact_half_life"], 4.2), (lambda: pm.convergence(alpha=0.75)["half_life"], 34.7), (lambda: pm.augmented_solow()["λ"], 0.02), (lambda: pm.augmented_solow()["λ_S"], 0.04),
    (lambda: pm.augmented_solow()["half_life"], 34.7), (lambda: pm.institutions()["β"], 1), (lambda: pm.institutions()["OLS"], 0.667), (lambda: pm.institutions()["IV"], 1),
])  # fmt: skip
def test_the_numbers_of_the_book(found, right):
    digits = len(str(right).partition(".")[2])
    assert found() == pytest.approx(right, abs=0.51 * 10 ** -min(digits, 6) + 1e-9)


@pytest.mark.parametrize("name", NAMES)
def test_every_model_has_its_words(name):
    assert name in PAGES and name in TRIED and name in LEARNED and hasattr(pm.learn, name)


@pytest.mark.parametrize("name", NAMES)
def test_the_typed_form_agrees_with_the_short_one(name):
    typed = getattr(pm.learn, name)(LEARNED[name].text)
    assert "≠" not in typed.check().text
    assert "≠" in typed.change(LEARNED[name].wrong).check().text
    assert typed.change(LEARNED[name].change).plot().text
    if LEARNED[name].more:
        assert "≠" not in getattr(pm.learn, name)(LEARNED[name].more[2]).check().text


@pytest.mark.parametrize("name", NAMES)
def test_the_call_with_usual_numbers_is_the_usual_economy(name):
    usual, written = getattr(pm, name)().table().data, eval(f"pm.{name}({TRIED[name].written})").table().data  # noqa: S307
    assert usual.equals(written)


@pytest.mark.parametrize("name", NAMES)
def test_every_graph_with_steps_tells_them(name):
    for call in ECONOMIES[name]:
        model = eval(call, {"pm": pm})  # noqa: S307
        for g in model.graphs:
            if g in model.worlds or not (steps := model.plot(g)).has_steps:
                continue
            for one in steps.steps:
                assert one["text"].strip() and "  " not in one["text"], (call, g, one)


def test_gains_and_losses_of_a_shock():
    """What the texts of Chapter 13 say about the sum over all years."""
    for m in (0.5, 2):
        assert pm.as_ad(m=m, o=2).simulate(years=200).data["Y_tilde"].sum() == pytest.approx(-2, abs=1e-3)
    assert BOOM.simulate(years=200).data["Y_tilde"].sum() == pytest.approx(0, abs=1e-3)


def test_the_accounts_of_real_countries():
    china = pm.growth_accounting(country="China", alpha=0.33)
    assert (china["g_Y"], china["g_K"], china["g_L"], china["g_A"]) == pytest.approx((8.80, 10.67, 0.53, 4.92), abs=0.01)
    usa = pm.growth_accounting(country="United States", start=2023, end=2023, alpha=0.33)
    assert (usa["g_Y"], usa["from capital"], usa["from labor"], usa["g_A"]) == pytest.approx((2.89, 0.55, 0.79, 1.54), abs=0.011)
    mexico = pm.development_accounting(country="Mexico", alpha=0.33)
    assert mexico["TFP"] * mexico["capital"] * mexico["h"] == pytest.approx(mexico["y"])
    with pytest.raises(ValueError, match="no gap"):
        pm.development_accounting(country="United States")
    with pytest.raises(ValueError, match="labor"):
        pm.growth_accounting(country="Japan", labor="robots")
    with pytest.raises(ValueError, match="years"):
        pm.growth_accounting(country="Japan", start=1950)


def test_convergence_in_the_data():
    """Appendix E: no convergence since 1960, and convergence since 2000."""
    from pymacro102.models.catchup import catching_up

    graph = catching_up("Bolivia")
    assert "not statistically different from zero" in graph.text and "84 countries" in graph.title
    tables = graph._state.tables
    assert abs(tables["t"][0]) < 1.96 and tables["t"][40] < -1.96


def test_the_spread_of_incomes():
    """Section E.9 and E.10: the variance almost doubled since 1960, and it fell a little since 2000."""
    tables = pm.convergence().plot("dispersion")._state.tables
    assert (tables["was"][0], tables["was"][40]) == pytest.approx((0.92, 1.89), abs=0.005)
    assert (tables["alone"][40], tables["new"][40]) == pytest.approx((1.65, 0.11), abs=0.006)
    assert all(a + b == pytest.approx(tables["alone"][0] + tables["new"][0], abs=0.002) for a, b in zip(tables["alone"], tables["new"], strict=True))


def test_a_deficit_above_the_ceiling():
    with pytest.raises(ValueError, match="cannot pay"):
        pm.seigniorage(sigma=10)
    graph = pm.seigniorage(sigma=7.5).plot()  # both sliders at their ends are still below the ceiling
    ends = {s["letter"]: s["values"][-1] for s in graph._picture.sliders}
    assert ends["σ"] * ends["V"] < 100


def test_the_simulated_islands_have_the_slopes_of_the_formulas():
    import numpy as np

    from pymacro102.models.institutions import archipelago

    z = {i: np.array(v) for i, v in archipelago().items()}
    true = -0.6 * z["fever"] + 0.5 * z["other"] + 0.8 * z["own"]
    income, seen = true + 0.5 * z["other"] + 0.5 * z["luck"], true + z["error"]
    model = pm.institutions()
    assert np.cov(seen, income)[0, 1] / np.var(seen, ddof=1) == pytest.approx(model["OLS"], abs=1e-3)
    assert np.cov(z["fever"], income)[0, 1] / np.cov(z["fever"], seen)[0, 1] == pytest.approx(1, abs=1e-3)


def told(graph) -> str:
    return " ".join([graph.text, *(s["text"] for s in (graph.steps if graph.has_steps else []))])


@pytest.mark.parametrize("graph, right, wrong", [
    (lambda: pm.romer().change(z=0.5).plot(), "New ideas arrive more slowly", "arrive faster"),
    (lambda: pm.romer().change(l=0.05).plot(), "At first, output per person is higher", "is lower, because"),
    (lambda: pm.phillips_curve(Y_tilde=2).change(Y_tilde=1).plot(), "than they would have done", "slowly than last year"),
    (lambda: pm.okun_law(g=5).change(g=3).plot("growth"), "or it falls by less", "so unemployment rises."),
    (lambda: pm.production().change(K=2).plot("capital market"), "The supply is fixed at K", "K is not on the axes"),
    (lambda: pm.phillips_curve(years=10).change(Y_tilde=2).plot("path"), "still away from potential", "is back at potential"),
    (lambda: pm.labor_market().change(tau=0.25).plot(), "the wage that firms pay rises from 55 to 62.86", "and the wage rises"),
    (lambda: pm.foreign_debt().change(nx=-0.06).plot(), "a deficit makes them smaller", "lends more"),
    (lambda: pm.open_economy(b_nx=0).change(R_w=7).plot(), "net exports do not react to interest rates", "cancel out"),
    (lambda: pm.open_economy(b_nx=0).change(R_w=7).plot("is curve"), "net exports do not react", "net exports rise"),
    (lambda: pm.open_economy().change(o=1).plot(), "the currency becomes stronger, and net exports fall", "invest less, and output falls"),
    (lambda: pm.consumption(b_max=0).change(y_today=2).plot(), "consumes all of the additional money today", "spreads"),
    (lambda: pm.government_debt().change(i=0.05).plot("dynamics"), "before, it fell, and now it rises", "steeper"),
    (lambda: pm.dsge(W_bar=0.75, P=1.15).change(P=1.3).plot(), "labor supply sets employment", "There is no unemployment"),
    (lambda: pm.trade(L_s=100).change(x_n=200).plot(), "The North makes both goods here", "makes only computers"),
    (lambda: pm.trade(L_s=100).change(x_n=200).plot("price"), "The North makes both goods here", "makes only computers"),
    (lambda: pm.trade(x_s=80, z_s=8).plot(), "Nobody has a comparative advantage", "too small"),
    (lambda: pm.exchange_rate(i=0.06).change(n=0).plot("path"), "lasts for zero years", "Each year, the currency"),
    (lambda: pm.development_accounting().change(y=0.9, h=0.6).plot(), "productivity does not explain the gap", "Productivity explains"),
    (lambda: pm.augmented_solow().change(beta=0).plot("investment rate"), "the two models are the same", "by only"),
    (lambda: pm.investment(tau=0.35).plot("tobin q"), "leaves out the tax", "has its desired capital"),
    (lambda: pm.as_ad().change(m=-0.2, o=1).plot(), "Taylor principle", "cancel out"),
])  # fmt: skip
def test_the_reasons_fit_the_direction_and_the_place_of_the_change(graph, right, wrong):
    """What an economist who read all sentences found: a reason must be true for this change, and not only for the usual one."""
    text = told(graph())
    assert right in text and wrong not in text, text


def test_other_names_in_a_change():
    assert after(pm.phillips_curve().change(pi_start=5), "π", 0) == 5
    assert after(pm.as_ad().change(pi_start=5), "π", 0) == 5
    with pytest.raises(ValueError, match="never doubles"):
        pm.growth(g=0)


# Real data ------------------------------------------------------------------------------------------


def test_production_data_have_the_numbers_of_the_book():
    """Figures 4.5 to 4.7: the typical gap of 2.8, the productivity of China, and the split between rich and poor countries."""
    t = pm.data("production").set_index(["country", "year"])
    assert len(t) == 111 * 44 and t.loc["United States"].eq(1).drop(columns="code").all().all()
    china = t.loc[("China", 2023)]
    assert (round(china.income, 2), round(china.capital, 2), round(china.productivity, 2)) == (0.30, 0.35, 0.42)
    now = t.xs(2023, level="year").drop("Venezuela")
    said = now.capital ** (1 / 3)
    assert len(now) == 110 and round((said / now.income).median(), 1) == 2.8
    ranked = now.sort_values("income")
    poor, rich = ranked.head(5), ranked.tail(5)
    ratio, capital = rich.income.mean() / poor.income.mean(), (rich.capital.mean() / poor.capital.mean()) ** (1 / 3)
    assert round(ratio) == 82 and round(capital, 1) == 5.2 and round(ratio / capital) == 16
    assert sorted(now.index[now.productivity > 1]) == ["Ireland", "Luxembourg", "Norway", "Singapore", "Switzerland"]


def test_predicted_income_counts_what_the_table_says():
    graph = pm.production().plot("predicted income", country="Bolivia")
    now = pm.data("production").query("year == 2023 and country != 'Venezuela'")
    for alpha in (1 / 3, 0.6, 1.0):
        said = now.capital**alpha
        text = moved(graph, {"α": alpha}).text
        assert f"{(said > now.income * (1 + 1e-4)).sum()} of the 110 countries" in text
        assert f"the prediction is {(said / now.income).median():.1f} times" in text.replace("1 times", "1.0 times")
    assert "GDP per person of Bolivia was 13.2 percent" in graph.text


@pytest.mark.parametrize("country, year", [("China", 1980), ("Japan", 2000), ("Bolivia", 2023)])
def test_productivity_is_what_is_left(country, year):
    row = pm.data("production").set_index(["country", "year"]).loc[(country, year)]
    assert row.productivity * row.capital ** (1 / 3) == pytest.approx(row.income, rel=2e-3)
    for name in ("capital and income", "productivity"):
        graph = pm.production().plot(name, country=country)
        text = moved(graph, {}, year=year - 1980).text
        assert f"In {year}, " in text and show(round(row.productivity, 3)) in text
        assert ("Press Play" in text) == (year == 2023)


def test_money_growth_data_come_from_the_world_bank():
    """The averages of six countries, calculated from the yearly numbers of the World Bank as they stood on December 28, 2026."""
    t = pm.data("money growth").set_index("country")
    read = {"Bolivia": (14.887, 6.346), "Brazil": (215.952, 238.733), "Japan": (2.130, 0.712), "United States": (5.808, 2.698)}
    for country, (money, prices) in read.items():
        assert (t.money_growth[country], t.inflation[country]) == pytest.approx((money, prices), abs=2e-3)
    assert len(t) == 128 and t.years_of_money.min() >= 20 and t.years_of_inflation.min() >= 20
    assert (t.years_of_money - t.years_of_inflation).abs().max() <= 5
    logs = np.log(t[["money_growth", "inflation"]])
    assert round(logs.corr().iloc[0, 1], 2) == 0.93
    graph = pm.quantity_theory().plot("countries")
    for g in (0.0, 3.0, 5.8):
        assert f"{(t.inflation > t.money_growth - g).sum()} of the 128 countries" in moved(graph, {"g_Y": g}).text
    with pytest.raises(ValueError, match="fewer than 20 years"):
        pm.quantity_theory().plot("countries", country="Argentina")


def test_united_states_data_are_the_ones_of_the_agencies():
    """Numbers read at FRED on December 28, 2026: GDPC1 and GDPPOT by quarter, GDPCA by year, and UNRATE and CPIAUCSL by month."""
    t = pm.data("united states").set_index("year")
    quarters = {
        1961: ((3493.703, 3553.021, 3621.252, 3692.289), (3623.226, 3656.718, 3691.179, 3725.697)),
        1982: ((7295.631, 7328.912, 7300.896, 7303.817), (7708.282, 7763.630, 7820.190, 7878.160)),
        2009: ((16298.262, 16269.145, 16326.281, 16502.754), (17063.794, 17122.683, 17177.410, 17230.327)),
        2020: ((20709.212, 19077.992, 20558.879, 20791.917), (20825.890, 20925.856, 21020.539, 21116.617)),
        2025: ((23650.213, 23884.563, 24112.966, 24125.479), (23414.656, 23548.518, 23680.152, 23811.224)),
    }
    for year, (actual, potential) in quarters.items():
        gap = np.mean([100 * (y / p - 1) for y, p in zip(actual, potential, strict=True)])
        assert t.short_run_output[year] == pytest.approx(gap, abs=2e-3)
    level = {1929: 1191.124, 1933: 877.431, 1944: 2524.752, 1982: 7307.314, 2009: 16349.110, 2025: 23943.305}
    for year, billions in level.items():  # from dollars of 2017 to dollars of 2022
        assert t.gdp[year] / billions * 1000 == pytest.approx(1.18026, rel=2e-5)
    jobs = (7.8, 8.3, 8.7, 9.0, 9.4, 9.5, 9.5, 9.6, 9.8, 10.0, 9.9, 9.9)
    assert t.unemployment[2009] == pytest.approx(np.mean(jobs), abs=2e-3)
    natural = (5.21229, 5.28311, 5.39525, 5.50390)
    assert t.natural_unemployment[2009] == pytest.approx(np.mean(natural), abs=2e-3)
    before = (212.174, 212.687, 213.448, 213.942, 215.208, 217.463, 219.016, 218.690, 218.877, 216.995, 213.153, 211.398)
    after_ = (211.933, 212.705, 212.495, 212.709, 213.022, 214.790, 214.726, 215.445, 215.861, 216.509, 217.234, 217.347)
    assert t.inflation[2009] == pytest.approx(100 * (np.mean(after_) / np.mean(before) - 1), abs=2e-3)
    since = t.loc[1961:]
    assert since.change_of_inflation.iloc[1:].to_numpy() == pytest.approx(since.inflation.diff().iloc[1:].to_numpy(), abs=2e-3)


def test_the_lines_that_fit_the_united_states_best():
    """The slopes that the notebook of Chapter 9 names, and the least squares of the book (0.35, and −0.62)."""
    t = pm.data("united states").set_index("year")
    x, y = t.short_run_output.loc[1961:], t.change_of_inflation.loc[1961:]
    u, v = t.short_run_output.loc[1960:], (t.unemployment - t.natural_unemployment).loc[1960:]
    assert round((x * y).sum() / (x * x).sum(), 2) == 0.35 and round((u * v).sum() / (u * u).sum(), 2) == -0.63
    assert round(np.polyfit(x, y, 1)[0], 2) == 0.35 and round(np.polyfit(u, v, 1)[0], 2) == -0.62
    phillips, okun = pm.phillips_curve().plot("united states"), pm.okun_law().plot("united states")
    for graph, letter, best, sign, a, b in ((phillips, "ν", 0.35, 1, x, y), (okun, "slope", 0.63, -1, u, v)):
        misses = {k: ((b - sign * k * a) ** 2).sum() for k in (best - 0.05, best, best + 0.05)}
        assert misses[best] == min(misses.values())
        for k, total in misses.items():
            assert f"add up to {show(round(total, 1))}." in moved(graph, {letter: k}).text
    assert "output was 4.7 percent below potential, and inflation fell by 4.1 points" in phillips.text


def test_only_a_graph_with_countries_takes_a_country():
    for call in (lambda: pm.okun_law().plot("united states", country="Japan"), lambda: pm.convergence().plot("dispersion", country="Japan")):
        with pytest.raises(ValueError, match="country"):
            call()
    with pytest.raises(ValueError, match="country of comparison"):
        pm.production().plot("productivity", country="USA")
