"""The notebooks of the chapters: their files are those of the script, and every number in their answers is right."""

import json
import re
import sys
from pathlib import Path

import pytest

import pymacro102 as pm

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import build_notebook  # noqa: E402
from build_notebook import NOTEBOOKS, SOLOW  # noqa: E402

WORDS = "\n".join(r for r in SOLOW if isinstance(r, str))
base = pm.solow()


def after(model, letter, year):
    return model.simulate(years=max(year, 1)).data[letter].iloc[year]


@pytest.mark.parametrize("name", NOTEBOOKS)
def test_the_file_is_the_one_of_the_script(name):
    cells = json.loads((ROOT / "notebooks" / f"{name}.ipynb").read_text(encoding="utf-8"))["cells"]
    assert ["".join(c["source"]) for c in cells] == [r if isinstance(r, str) else r[1] for r in NOTEBOOKS[name]]
    assert all(not c.get("outputs") for c in cells)


@pytest.mark.parametrize("name", NOTEBOOKS)
def test_questions_come_before_closed_answers(name):
    rows = [r for r in NOTEBOOKS[name] if isinstance(r, str)]
    text = "\n".join(rows)
    answers, tasks = (10, 10) if name.startswith("ch05") else (4, 3)
    assert text.count("<details>") == text.count("</details>") == text.count("<summary>") >= answers
    assert text.count("**Predict") + text.count("**Your task") >= tasks and "—" not in text
    assert f"notebooks/{name}.ipynb" in rows[0] and "colab-badge" in rows[0]
    for i, row in enumerate(NOTEBOOKS[name][1:], 1):  # each graph has words before it
        assert isinstance(row, str) or isinstance(NOTEBOOKS[name][i - 1], str), row


@pytest.mark.parametrize("words, found, right", [
    ("Output per person is 1.39", lambda: pm.solow(k0=2.7)["y"], 1.39),
    ("which is 0.557", lambda: 0.4 * pm.solow(k0=2.7)["y"], 0.557),
    ("net investment is 0.287", lambda: pm.solow(k0=2.7)["Δk"], 0.287),
    ("from 2.7 to 2.99", lambda: after(pm.solow(k0=2.7), "k", 1), 2.99),
    ("from 2 to 2.45, but consumption per person falls from 1.2 to 0.98", lambda: base.change(s=0.6)["c*"], 0.98),
    ("$k^* = 14.7$ and $y^* = 2.45$", lambda: base.change(s=0.6)["k*"], 14.7),
    ("After 10 years it is 2.23", lambda: after(base.change(s=0.6), "y", 10), 2.23),
    ("after 60 years it is 2.44", lambda: after(base.change(s=0.6), "y", 60), 2.44),
    ("from 8 to 4.35", lambda: base.change(d=0.15)["k*"], 4.35),
    ("falls from 2 to 1.63", lambda: base.change(d=0.15)["y*"], 1.63),
    ("$y^* = 2.83$, which is 41 percent more", lambda: base.change(s=0.8)["y*"], 2.83),
    ("$y^* = 5.66$, which is 183 percent more", lambda: base.change(A=2)["y*"], 5.66),
    ("jumps from 2 to 4 at once", lambda: base.change(A=2)["y"], 4),
    ("consumption is 1.217", lambda: pm.solow(s=1 / 3)["c*"], 1.217),
    ("falls from 2 to 1.59 at once", lambda: base.change(k0=4)["y"], 1.59),
    ("it is 1.80 after 10 years", lambda: after(base.change(k0=4), "y", 10), 1.80),
    ("1.95 after 30 years", lambda: after(base.change(k0=4), "y", 30), 1.95),
    ("grows by 30 percent in the first year", lambda: pm.solow(k0=1)["g_k"], 0.30),
    ("because $k^* = 1$", lambda: pm.solow(s=0.1)["k*"], 1),
    ("output per person is 1.91", lambda: pm.solow(d=0.08, n=0.03)["y*"], 1.91),
    ("$k^* = (0.4/0.1)^2 = 16$, and $y^* = 4$", lambda: pm.learn.solow("s = 0.4, d = 0.1, A = 1, k0 = 16 \n y = A k^(1/2) \n Δk = s y - d k")["y"], 4),
    ("$2^{3/2} = 2.83$ times richer", lambda: pm.solow(A=2)["y*"] / base["y*"], 2.83),
])  # fmt: skip
def test_the_numbers_of_the_solow_chapter(words, found, right):
    assert words in WORDS, words
    digits = len(str(right).partition(".")[2])
    assert found() == pytest.approx(right, abs=0.5 * 10**-digits + 1e-9)


def test_the_claims_of_the_solow_chapter():
    for s in (0.1, 0.2, 0.3, 0.32, 0.35, 0.4, 0.6):
        assert pm.solow(s=s)["c*"] < pm.solow(s=1 / 3)["c*"]
    lower = base.change(s=1 / 3)  # above the golden rule, a lower investment rate gives more consumption in every year
    assert all(lower.simulate(years=200).data["c"] > base["c"])
    assert pm.solow(s=0.2, d=0.05)["k*"] == pytest.approx(8)
    brief = base.simulate(years=400, s={1: 0.6}).data["k"]
    assert brief.max() == pytest.approx(8.4) and brief.iloc[-1] == pytest.approx(8, abs=1e-6)
    people = pm.solow(d=0.08, n=0.02)
    assert people.change(n=0.03)["g_Y*"] == 0.03 and people["y*"] == pytest.approx(2)


def test_the_data_of_the_solow_chapter():
    told = pm.solow().plot("investment").text
    assert all(i in told for i in ("37.1 percent", "18.3 percent", "23.8 percent"))
    assert re.search(r"37 percent .* 24 percent, and the Philippines 18 percent", WORDS)
    growth = pm.data("growth").set_index(["country", "year"]).gdp_per_person
    assert growth["Philippines", 1960] > growth["South Korea", 1960]
    from pymacro102.models.solowdata import convergence_graph

    graph = convergence_graph("Bolivia")
    first = str(graph._picture.story["first"])
    slopes = [json.loads(i) for i in re.findall(r"\[0\.6672[^\]]*\]|\[0\.1016[^\]]*\]", first)]
    assert round(slopes[0][0], 1) == 0.7 and round(slopes[-1][0], 1) == 0.1  # positive: the poorer country grew faster
    assert "110 countries" in graph.title


def test_the_name_of_the_notebook_tells_its_chapter():
    assert all(re.fullmatch(r"(ch\d\d|app[A-I])-[a-z-]+", name) for name in build_notebook.NOTEBOOKS)
