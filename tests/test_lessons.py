"""The lessons: their files are those of the script, a question comes before each answer, and every number in the words is right."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

import pymacro102 as pm

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from build_notebook import LESSONS as NOTEBOOKS  # noqa: E402
from build_notebook import NOTEBOOKS as CHAPTERS  # noqa: E402
from lessons import GROUPS, LESSONS  # noqa: E402


def words(name: str) -> str:
    return "\n".join(r for r in NOTEBOOKS[name] if isinstance(r, str))


def path(model, letter: str) -> list[float]:
    return model.simulate(years=400).data[letter].tolist()


@pytest.mark.parametrize("name", NOTEBOOKS)
def test_the_file_is_the_one_of_the_script(name):
    cells = json.loads((ROOT / "notebooks" / "lessons" / f"{name}.ipynb").read_text(encoding="utf-8"))["cells"]
    assert ["".join(c["source"]) for c in cells] == [r if isinstance(r, str) else r[1] for r in NOTEBOOKS[name]]
    assert all(not c.get("outputs") for c in cells)


@pytest.mark.parametrize("name", NOTEBOOKS)
def test_the_graphs_come_before_the_equations(name):
    rows, text, one = NOTEBOOKS[name], words(name), LESSONS[name]
    assert f"notebooks/lessons/{name}.ipynb" in rows[0] and "colab-badge" in rows[0]
    assert len(one.parts) >= 5 and all("**Predict:**" in w or "**Your task:**" in w for _, w, _, _ in one.parts)
    assert text.count("<details>") == text.count("</details>") == len(one.parts) + 1
    assert "⟦" not in text and "—" not in text and "nan" not in text.lower().split()
    source = [r if isinstance(r, str) else r[1] for r in rows]
    first = next(i for i, r in enumerate(source) if ".equations()" in r and not r.startswith("#"))
    assert first > next(i for i, r in enumerate(source) if r.startswith(f"## {len(one.parts)}. "))
    assert "$$" not in "".join(w + a for _, w, _, a in one.parts)
    for i, row in enumerate(rows[1:], 1):  # each graph has words before it, except the second model of the equations
        assert isinstance(row, str) or isinstance(rows[i - 1], str) or ".equations()" in row[1]


def test_the_lessons_do_not_repeat_the_chapters():
    """A lesson and a chapter can share a graph, but at most two of its cells are the same."""
    seen = {r[1] for rows in CHAPTERS.values() for r in rows if not isinstance(r, str)}
    for name, one in LESSONS.items():
        same = [c for _, _, c, _ in one.parts if c in seen]
        assert len(same) <= 2, (name, same)


def test_every_lesson_stands_in_one_group():
    listed = [x for g in GROUPS for x in g.lessons]
    assert sorted(listed) == sorted(LESSONS) and listed[0] == "start-here"
    assert {m for one in LESSONS.values() for m in one.models} == {m for m in pm.__all__ if hasattr(pm.learn, m)}


C, OLD, NEW = pm.consumption, "can-investment-keep-growth-going", "one-oil-shock-three-central-banks"
US = pm.data("united states").set_index("year")
STRICT, PATIENT = pm.as_ad(m=2, o=3), pm.as_ad(m=0.1, o=3)


@pytest.mark.parametrize("name, said, found, right", [
    (OLD, "Above one third", lambda: pm.solow(s=1 / 3)["c*"] > max(pm.solow(s=0.32)["c*"], pm.solow(s=0.35)["c*"]), True),
    ("which-disaster-leaves-a-scar", "After about six years", lambda: next(t for t, (a, b) in enumerate(zip(path(pm.solow(k0=2), "y"), path(pm.solow().change(A=0.8), "y"), strict=True)) if a > b), 6),
    ("which-disaster-leaves-a-scar", "from 8 to 12", lambda: 8 / (2 / 3), 12),
    ("why-is-anybody-unemployed", "firms hire 40 people, and 50 people want to work", lambda: (100 - 60, 60 - 10), (40, 50)),
    ("who-pays-when-money-is-printed", "100 coins buy what 56 coins bought before", lambda: round(100 / 1.8), 56),
    ("who-pays-when-money-is-printed", "At 8.3 percent of GDP, the road ends", lambda: round(100 / 12, 1), 8.3),
    ("what-does-a-recession-buy", "All losses together are again 12 percent", lambda: -sum(path(pm.as_ad(pi_bar=8, nu=0.5).change(pi_bar=2), "Y_tilde")), 12),
    ("what-does-a-recession-buy", "it is 2.", lambda: pm.phillips_curve()["sacrifice"], 2),
    ("you-set-the-interest-rate", "A real interest rate of 3.5 percent", lambda: pm.is_curve(a=-3, R=3.5)["Y_tilde"], 0),
    ("you-set-the-interest-rate", "With 9 percent, the real rate is 5 percent", lambda: pm.is_mp(pi=4, i=9)["Y_tilde"], 0),
    (NEW, "All three lose the same: 3 percent", lambda: [-sum(path(pm.as_ad(m=m, o=3), "Y_tilde")) for m in (0.1, 0.5, 2)], [3, 3, 3]),
    (NEW, "it is almost over in year 3", lambda: abs(path(STRICT, "Y_tilde")[3]) <= 0.1, True),
    (NEW, "output is still below potential", lambda: path(PATIENT, "Y_tilde")[5] < -0.2, True),
    (NEW, "more than twice this size", lambda: min(path(pm.as_ad(m=2, a=-6), "i")) > 0 > min(path(pm.as_ad(m=2, a=-7), "i")), True),
    ("what-can-a-bank-do-at-zero", "The bank needs a real rate of −2 percent", lambda: -4 - (-2 - 2), 0),
    ("which-shock-was-it", "output is 1 percent below potential", lambda: (path(pm.as_ad(a=-2), "Y_tilde")[1], path(pm.as_ad(o=2), "Y_tilde")[1]), (-1, -1)),
    ("which-shock-was-it", "In 1982 and in 2009, inflation fell by about 4 points", lambda: [round(US.change_of_inflation[y]) for y in (1982, 2009)], [-4, -4]),
    ("how-far-does-an-interest-rate-reach", "which is 17 percent", lambda: round(100 * (1 - pm.stock_price(R=0.06)["p_s"] / pm.stock_price()["p_s"])), 17),
    ("how-far-does-an-interest-rate-reach", "which is 33 percent", lambda: round(100 * (1 - pm.stock_price(g=0.03, R=0.06)["p_s"] / pm.stock_price(g=0.03)["p_s"])), 33),
    ("how-far-does-an-interest-rate-reach", "dividends grow by 2 percent a year", lambda: pm.stock_price(g=0.02)["p_s"], 100),
    ("would-you-spend-a-tax-rebate", "Its total wealth", lambda: C(y_today=2, y_future=3.95)["X"], C()["X"]),
    ("who-gains-from-trade", "move **z_s** above 4", lambda: pm.trade(z_s=6)["gain_n"] < pm.trade(z_s=4)["gain_n"], True),
    ("who-gains-from-trade", "one quarter of the wage in the North", lambda: pm.trade()["w_s"] / pm.trade()["w_n"], 0.25),
    ("one-crisis-from-start-to-end", "Output is 3.3 percent below potential", lambda: round(path(pm.as_ad(b=1, m=1, nu=0.5, years=3, a=-2, f=3), "Y_tilde")[1], 1), -3.3),
    ("machines-or-schools", "Machines. Each kind", lambda: pm.augmented_solow(s_K=0.15, s_H=0.2)["y*"] > pm.augmented_solow(s_K=0.1, s_H=0.25)["y*"], True),
])  # fmt: skip
def test_the_numbers_in_the_words(name, said, found, right):
    assert said in words(name), said
    assert found() == pytest.approx(right, abs=1e-6)


def test_the_claims_about_the_data():
    money = pm.data("money growth")
    fast = money[money.inflation > 40]
    assert (fast.money_growth > 30).all()  # no very high inflation without fast money growth
    assert money.set_index("country").inflation["Vietnam"] < 7
    best = {c: max((pm.development_accounting(country=c)[k], k) for k in ("h", "TFP"))[1] for c in ("India", "Kenya")}
    assert set(best.values()) == {"h"}  # productivity is the smaller part
    early, late = (pm.growth_accounting(country="Japan", start=a, end=b) for a, b in ((1970, 1990), (1990, 2023)))
    assert early["from capital"] > early["g_A"] > late["g_A"]
