"""The last reading of the audit: places where two corrections did not fit together, and cases that every reader had missed."""

import math

import pytest
from helpers import moved

import pymacro102 as pm


@pytest.mark.parametrize("made", [
    lambda: pm.solow(k0=2.7).compare(pm.solow(A=2, k0=2.7, name="Mainland")),
    lambda: pm.growth(g=0.01, y0=10).compare(pm.growth(g=0.03, y0=5, name="Mainland")),
    lambda: pm.as_ad(m=2, o=3).compare(pm.as_ad(m=0.1, o=3, name="Mainland")),
])  # fmt: skip
def test_two_economies_have_their_names_beside_the_numbers(made):
    text = made().plot().text
    assert "Islandia" in text and "Mainland" in text


def test_the_same_loss_is_told_for_both_economies():
    text = pm.as_ad(m=2, o=3, name="Strict").compare(pm.as_ad(m=0.1, o=3, name="Patient")).plot().text
    assert text.count("loses 3 percent") == 2


def test_a_curve_that_turns_and_shifts_has_no_story_about_the_target():
    steps = pm.open_economy(R_w=7).change(b_nx=2).plot().steps
    assert not any("below the target, it is" in s["text"] for s in steps)


def test_a_prediction_of_a_number_that_does_not_exist():
    assert "no value" in pm.investment().predict(K=2, q="down").text


def test_known_forms_of_the_debt_ratio():
    typed = pm.learn.government_debt("b0 = 99.5\ni = 0.03\ng = 0.04\nd = 2\nΔb = (i - g) b + d\nb* = d / (g - i)")
    assert "≠" not in str(typed.check())
    wrong = pm.learn.government_debt("b0 = 99.5\ni = 0.03\ng = 0.04\nd = 2\nΔb = (g - i) b + d")
    assert "≠" in str(wrong.check())


def test_the_research_share_and_the_growth_rate():
    graph = pm.romer().plot("research share")
    for now in ({"n": 0.03}, {"γ": 0.9, "n": 0.04}, {"z": 0.5, "n": 0.045}, {"z": 10, "n": 0.045}):
        text = moved(graph, now).text
        gamma, n = now.get("γ", 0.6), now["n"]
        assert ("steeper" in text) == ((1 + n) ** gamma > 1.05**0.6)
        assert ("flatter" in text) == ((1 + n) ** gamma < 1.05**0.6)


def test_both_kinds_of_capital_are_compared_with_the_old_path():
    text = pm.augmented_solow(k0=5, h0=2).change(s_K=0.15).plot().steps[-1]["text"]
    assert "than without the change" in text and "become smaller together" not in text


def test_strength_without_any_mistake():
    steps = pm.institutions(noise=0, confound=0).change(strength=0.3).plot().steps
    assert not any("distort the simple regression more" in s["text"] for s in steps)


def test_the_spread_is_rounded_once():
    graph = pm.convergence().plot("dispersion")
    assert "add 0.11." in moved(graph, {}, 40).text  # 0.1148


def test_a_country_without_data_gets_the_reason():
    with pytest.raises(ValueError, match="data since 1960"):
        pm.production().plot("predicted income", country="Poland")


def test_a_table_has_no_play_button():
    assert "Press Play" not in str(pm.solow().change("y = A k^(1/2)").table())


def test_net_foreign_assets_are_a_ratio():
    text = pm.foreign_debt(f0=0.5, nx=0.01, r=0).change(nx=0).plot("dynamics").text  # the assets do not change, and GDP grows
    assert "compared with its GDP" in text and "net foreign assets fall" not in text


def test_the_point_stays_in_the_picture_for_unusual_numbers():
    for graph, x in ((pm.exchange_rate(i=0.2, n=2).plot("interest rate"), 0.2), (pm.currency_peg(fall=0.5).plot("interest rate"), 0.5), (pm.currency_peg(P_w=300).plot("price level"), 300)):
        low, high = graph.figure.layout.xaxis.range
        assert low <= x <= high


def test_a_line_that_only_turns_does_not_shift():
    graph = pm.is_mp(i=8).change(b=3).plot()
    told = " ".join(graph._scene.resolve(m["text"]) for m in graph._picture.moves if m["name"] == "IS")
    assert ("steeper" in told or "flatter" in told) and "shifts" not in told


def test_the_axis_of_a_tax_is_a_share():
    low, high = pm.labor_market().predict(tau=0.25, L="down").figure.layout.xaxis.range
    assert low >= 0 and high <= 1.05


def test_people_with_a_job_are_counted_in_a_comparison():
    bars = pm.labor_market().compare(pm.labor_market(w_bar=70, name="Rigid"), pm.labor_market(tau=0.25, name="Tax")).plot().figure
    heights = [round(float(v), 1) for t in bars.data for v in t.y if v is not None and math.isfinite(v)]
    assert 30 in heights


def test_the_names_of_the_rates_stand_above_the_lines():
    """Three names need more room than two. Before, the nominal rate of a crisis ran through them."""
    layout = pm.as_ad(b=1, m=1, nu=0.5, years=8).change(a=-2, f=4).plot("interest rate").figure
    low, high = layout.layout.yaxis.range
    most = max(float(v) for t in layout.data if len(t.y) > 5 for v in t.y)
    assert (high - most) / (high - low) > 0.2
