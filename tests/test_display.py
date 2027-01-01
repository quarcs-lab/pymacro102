"""How graphs, tables, and equations look: what a reader of the book saw on a screen, and what was wrong there."""

import inspect
import json
import re
import shutil
import subprocess
import sys

import numpy as np
import pytest
from helpers import HERE, page_of

import pymacro102 as pm
from pymacro102._live import ratio_marks
from pymacro102._look import INK
from pymacro102._model import WIDE, _short_lines

needs_node = pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
LIVE = json.dumps(str((HERE / "../src/pymacro102/web/live.js").resolve()))
STEPS = f"""
const live = require({LIVE}), page = JSON.parse(require("fs").readFileSync(0, "utf8")), scene = new live.Scene(page.model, page.before, page.state);
const told = (l) => ({{ type: l.yaxis.type, title: l.yaxis.title.text, range: l.yaxis.range, marks: l.yaxis.tickvals, notes: (l.annotations || []).map((a) => a.y) }});
const steps = live.walk(page, scene).map((one) => {{ const s = live.stepped(page, one); return told(live.ratio(s.layout, s.data, one.scene.also.flatMap((x) => x.resolve(page.data)))); }});
process.stdout.write(JSON.stringify({{ usual: told(live.ratio(scene.resolve(page.layout), scene.resolve(page.data))), steps }}));
"""


def in_browser(graph) -> dict:
    done = subprocess.run(["node", "-e", STEPS], input=json.dumps(page_of(graph)), capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


# The ratio scale ----------------------------------------------------------------------------------------------


@needs_node
@pytest.mark.parametrize("graph", [pm.romer().change(z=6).plot(steps=True), pm.growth().change(g=0.03).plot(steps=True)], ids=["romer", "growth"])
def test_step_by_step_keeps_the_ratio_scale(graph):
    found = in_browser(graph)["steps"]
    assert len(found) > 2 and {s["type"] for s in found} == {"log"}
    assert len({tuple(s["range"]) for s in found}) == 1  # the picture keeps its size in all steps
    assert all(s["range"][0] < y < s["range"][1] for s in found for y in s["notes"])


@needs_node
@pytest.mark.parametrize("graph", [pm.romer().plot(), pm.growth().plot(), pm.solow().plot("transition"), pm.quantity_theory().plot("price level")], ids=["romer", "growth", "solow", "money"])
def test_the_picture_and_the_browser_have_the_same_ratio_scale(graph):
    title = graph._scene.resolve(graph._picture.layout)["yaxis"]["title"]["text"]
    assert "ratio scale" not in title  # the switch can be off
    graph._picture.ratio = "on"
    axis, browser = graph.figure.layout.yaxis, in_browser(graph)["usual"]
    assert axis.title.text == browser["title"] and "ratio scale" in axis.title.text
    assert list(axis.tickvals or []) == pytest.approx(browser.get("marks") or [])


def test_a_ratio_axis_has_enough_marks():
    assert ratio_marks(5, 30) == [5, 6, 8, 10, 20, 30]
    assert ratio_marks(1, 1000) == [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000]
    assert ratio_marks(12, 14) == []  # the drawing library chooses


def test_an_axis_with_a_ratio_scale_says_so():
    f = pm.facts
    assert f.settler_mortality_and_income().plot()._picture.layout["xaxis"]["title"]["text"] == "Mortality of settlers (deaths per 1000 settlers a year, ratio scale)"
    for found in (f.predicted_and_actual_income(), f.productivity_and_income()):
        title = found.plot()._picture.layout["yaxis"]["title"]["text"]
        assert title.endswith("<br>(United States = 100, ratio scale)")


# Equations ----------------------------------------------------------------------------------------------------


def test_equations_fit_in_a_column():
    for model in (pm.solow(), pm.romer(), pm.taylor_rule(), pm.institutions()):
        for shown in (model.equations(), model.steps()):
            latex = shown._repr_latex_()
            assert "&&" not in latex and latex.count("{") == latex.count("}")
            assert all(len(name) <= WIDE + 4 for name in re.findall(r"\\small \\text\{([^}]*)\}", latex))
    assert "investment rate" in pm.solow().equations()._repr_latex_() and "&= 0.4 \\quad" in pm.solow().equations()._repr_latex_()
    assert "# investment rate" in repr(pm.solow().equations())


def test_a_long_chain_of_numbers_gets_several_lines():
    assert _short_lines("Y = A K = 2 \\times 3 = 6") == ["Y = A K = 2 \\times 3 = 6"]
    long = pm.taylor_rule().steps()._repr_latex_()
    assert r"\\ &= 2 + 0.5 \times" in long and r"\\ &= 3 \\" in long


def test_the_bar_over_the_research_share_is_a_line():
    for graph in (pm.romer().plot(), pm.dsge().plot()):
        text = " ".join(graph._picture.equations)
        assert "ℓ\u0304" not in text and 'text-decoration:overline">ℓ</span>' in text


def test_long_equations_get_two_lines_on_the_page():
    page = pm.romer().plot().page()
    assert "white-space: nowrap" not in page[page.index("#equations {") :].partition("}")[0]


# Tables -------------------------------------------------------------------------------------------------------


def test_the_look_of_a_table_stays_in_the_table():
    style = pm.solow().table()._repr_html_().partition("<table")[0]
    assert ".gt_table .small {" in style and not re.search(r"^(th )?\.(small|letter) ", style, re.M)


def test_each_table_has_its_own_name_and_keeps_it():
    def name(table) -> str:
        return re.search(r'<div id="([^"]+)"', table._repr_html_())[1]

    assert name(pm.solow().table()) == name(pm.solow().table()) != name(pm.romer().table())
    assert name(pm.data("growth").head(3).table()) != name(pm.data("growth").head(4).table())


def test_new_numbers_lose_their_units():
    d = pm.data("growth")
    one = d[d.country == "Japan"].set_index("year")[["gdp_per_person", "investment_rate"]]
    for same in (one, one.loc[2000:], one.sort_values("investment_rate"), one.query("investment_rate > 25"), one.head(), one.reset_index()):
        assert same.attrs["columns"] and same.attrs["title"]
    for new in (100 * one, one.pct_change(), 100 * one.pct_change(), one / one.iloc[0], np.log(one), one.mul(2), one.apply(np.log)):
        assert not {"columns", "title"} & set(new.attrs) and new.attrs["source"]
    assert one.attrs["columns"]


# Words --------------------------------------------------------------------------------------------------------


def test_growth_of_something_else():
    people = pm.growth(y0=6, g=0.02, what="world population (billions)")
    graph = people.plot()
    assert graph._scene.resolve(graph._picture.layout)["yaxis"]["title"]["text"].startswith("World population (billions)")
    assert graph.text.startswith("World population grows by 2 percent a year")
    told = people.change(g=0.03).plot(steps=True)
    assert "income" not in (told.text + " ".join(s["text"] for s in told.steps) + people.change(g=0.03).plot("doubling time").text).lower()
    assert "Income grows by 2 percent" in pm.growth().plot().text
    with pytest.raises(ValueError, match="GDP per person"):
        pm.growth(country="Japan", what="population")


def test_the_words_of_bars_with_growth():
    found = pm.facts.output_and_population("United States", form="growth", year=(1870, 2025))
    assert "GDP: 3.3 percent a year from 1870 to 2025" in found.text
    assert found.plot()._picture.layout["xaxis"]["title"]["text"] == "Variable"
    assert "percent a year" not in pm.facts.income_per_person(["Japan", "Bolivia"], form="growth", year=2020).text
    assert pm.facts.government_spending_by_type(year=2020).plot()._picture.layout["xaxis"]["title"]["text"] == "Type"


def test_years_and_countries_are_two_sentences():
    text = pm.solow().plot("capital output").text
    assert re.search(r"years of GDP\. Of the \d+ countries, \d+ lies? above the line\.", text)


def test_no_output_stands_above_its_axis():
    def side(x: float) -> str:
        graph = pm.fixed_cost(X=x).plot()
        return next(t["textposition"] for t in graph._scene.resolve(graph._picture.data) if "text" in t and str(t["text"][0]).startswith("Y = "))

    assert side(4) == "top right" and side(7.2) == "bottom right"


def test_the_true_effect_has_its_own_color():
    data = pm.institutions().plot("bias")._picture.data
    colors = [t["line"]["color"] for t in data if t.get("mode") == "lines" and t["line"].get("dash") is None]
    assert INK in colors and len(set(colors)) == len(colors)


# Estimates ----------------------------------------------------------------------------------------------------


def test_the_rows_of_estimates_keep_the_order_of_the_student():
    groups = {"old": {"early": 1}, "new": {"early": 2, "late": 3}, "other": {"early": 1, "middle": 2, "late": 4}}
    assert list(pm.estimates(groups).plot()._picture.layout["yaxis"]["ticktext"]) == ["early", "middle", "late"]


def test_titles_and_names_of_estimates():
    smf = pytest.importorskip("statsmodels.formula.api")
    data = pm.data("growth").query("year == 2019").dropna()
    models = {n: smf.ols("gdp_per_person ~ investment_rate", data=data.head(k)).fit() for n, k in (("few", 30), ("many", 90))}
    assert pm.estimates(models).table().title == "2 regressions of gdp_per_person"
    names = {"gdp_per_person": "GDP per person", "investment_rate": "investment"}
    found = pm.estimates(models, names=names)
    assert found.table().title == "2 regressions of GDP per person" and "investment_rate" not in repr(found.table()) and "investment" in repr(found.table())
    one = pm.estimates(models, "investment_rate", names=names)
    assert one.title == "Estimates of investment" and one.plot()._picture.layout["xaxis"]["title"]["text"] == "Estimate of investment"
    assert pm.estimates(models, title="Rich and poor").table().title == "Rich and poor"
    with pytest.raises(ValueError, match="names= is a dictionary"):
        pm.estimates(models, names="investment")


def test_a_relationship_with_its_own_title():
    found = pm.relationship("human_capital", "gdp_per_person", log="y", title="Without controls")
    assert found.plot().title == "Without controls" and found.plot("misses").title == "What the line leaves open: Without controls"


def test_the_site_reads_only_true_parameters():
    sys.path.insert(0, str(HERE.parent / "tools"))
    from build_site import find, help_of

    for name in pm.__all__:
        if callable(getattr(pm, name)) and not inspect.isclass(getattr(pm, name)):
            known = set(inspect.signature(find(name)).parameters)
            assert all({i.strip() for i in names.split(",")} <= known for names, _ in help_of(name)["numbers"]), name
