"""Small points that writers of the chapters found: titles, names, and the order of the steps."""

import json
import re

import pandas as pd
import pytest

import pymacro102 as pm


@pytest.mark.parametrize("name, more, end", [
    ("number_of_jobs", {"measure": "monthly change"}, ""),
    ("number_of_jobs", {"measure": "monthly change", "end": "2020-02"}, ", 1980 to February 2020"),
    ("short_run_output_and_inflation", {"inflation": "level", "start": 1960, "end": 1985}, ", 1960 to 1985"),
    ("investment_and_capital", {"start": 1995, "end": 2005}, ", 1995 to 2005"),
    ("inflation", {"countries": "Bolivia", "start": 1960, "by": "decade"}, ", 1960s to 2020s"),
    ("inflation", {"countries": "Bolivia", "start": 1990, "end": 2000}, ", 1990 to 2000"),
])  # fmt: skip
def test_the_years_stand_in_the_title_when_the_reader_chose_them(name, more, end):
    made = getattr(pm.facts, name)(**more)
    assert made.plot().title.endswith(end) and made.table().title.endswith(end)
    assert bool(end) == bool(re.search(r"\d{4}", made.plot().title))


def test_the_years_stand_there_only_once():
    assert pm.facts.growth_and_income(start=1990).plot().title == "Growth from 1990 to 2023 and income per person in 2023 in 110 countries"
    assert pm.facts.inflation("Bolivia", year=1985).plot().title == "Inflation in Bolivia, 1985"


def test_a_relationship_over_the_years_has_its_years_and_its_title():
    one = pm.relationship("inflation", "unemployment", country="Japan", start=1990, end=2020)
    assert [one.plot(g).title[-14:] for g in one.graphs] == [", 1990 to 2020"] * 3
    assert one.plot(country="Spain").title == "Unemployment rate and inflation in Spain, 1990 to 2020"
    mine = pm.relationship("inflation", "unemployment", country="Japan", title="Mine")
    assert [mine.plot(g).title for g in mine.graphs] == ["Mine", "Mine", "What the line leaves open: Mine"]


def test_a_long_title_gets_a_second_line_in_print():
    figure = pm.facts.number_of_jobs(measure="monthly change", end="2020-02").plot().figure
    assert figure.layout.title.text.count("<br>") == 1 and "<br>" not in pm.solow().plot().figure.layout.title.text


def test_a_graph_of_the_united_states_opens_with_the_typed_number():
    assert pm.phillips_curve(nu=0.2).plot("united states")._state.now["ν"] == 0.2
    assert pm.okun_law(slope=0.3).plot("united states")._state.now["slope"] == 0.3
    assert pm.phillips_curve().plot("united states")._state.now["ν"] == 0.5
    assert "falls by 0.9 points" in pm.phillips_curve(nu=0.2).plot("united states").text


def test_two_measures_need_the_euro_area_as_one_economy():
    two = ["consumer prices", "core"]
    made = pm.facts.inflation("Euro area", measure=two)
    assert made.text == pm.facts.inflation(country="Euro area", measure=two).text
    assert "in the euro area" in made.title
    assert "members" in pm.facts.inflation("Euro area", measure="core").text  # one measure: the group, as before
    assert "members" in pm.facts.inflation("Euro area", measure=two, year=2024).text


def test_a_number_that_changes_nothing_still_has_a_table():
    assert "Change R first" in repr(pm.is_curve().simulate(b=[1, 2, 3])) and "Change R first" in pm.is_curve().simulate(b=[1, 2, 3]).plot()._picture.source
    made = pm.is_curve().table(b=[0.5, 1, 2])
    assert list(made.data["Y_tilde"]) == [0, 0, 0] and "Change R first" in made._repr_html_()


def test_the_simple_rule_has_no_number_of_an_equation():
    for x in (0, 0.5):
        text = pm.taylor_rule(x=x).plot().text
        assert "equation (" not in text


def test_a_column_keeps_its_capital_letters():
    own = pd.DataFrame({"country": ["Bolivia", "Peru", "Chile", "Japan", "Brazil", "Mexico"], "TFP": [1, 2, 3, 4, 5, 6.5], "y": [1, 3, 2, 4, 5, 7]})
    made = pm.relationship("TFP", "y", data=own)
    assert made.title == "Y and TFP in 6 countries" and "Where TFP is 1 higher, y is" in made.text and "TFP" in repr(made.table("points"))
    assert pm.relationship("y", "tfp", data=own).plot("misses").title == "What the line leaves open: TFP and y in 6 countries"


@pytest.mark.parametrize("letters", [{"i": 5, "a": -3, "pi": -3}, {"pi": -3, "a": -3, "i": 5}])
def test_the_steps_follow_the_order_of_the_change(letters):
    told = [s["text"] for s in pm.is_mp().change(**letters).plot(steps=True).steps if s["name"].startswith("Shift")]
    assert [next(i for i in letters if f": {i} goes from" in t) for t in told] == list(letters)
    assert "Now the next change" not in told[0] and all(t.startswith("Now the next change") for t in told[1:])


def test_two_tables_of_one_notebook_have_two_names():
    """A whole notebook: six tables, and each one has its own id. Only the same table twice has the same one."""
    nbformat, nbclient = pytest.importorskip("nbformat"), pytest.importorskip("nbclient")
    calls = ["pm.solow().table()", "pm.solow(s=0.3).table()", "pm.solow().table(years=5)", 'pm.facts.inflation("Bolivia").table()', 'pm.facts.inflation("Peru").table()', "pm.is_curve().table(b=[0.5, 1])"]
    book = nbformat.v4.new_notebook(cells=[nbformat.v4.new_code_cell(f"import pymacro102 as pm\n{i}") for i in calls])
    nbclient.NotebookClient(book, timeout=120, kernel_name="python3").execute()
    pages = [c.outputs[0]["data"]["text/html"] for c in book.cells]
    names = [re.search(r'<div id="([^"]+)"', p)[1] for p in pages]
    assert len(set(names)) == len(calls), json.dumps(names)
    assert all(f"#{n} " in p for n, p in zip(names, pages))
