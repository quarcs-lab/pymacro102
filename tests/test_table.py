"""Tables: one look on the screen, in print, and as text."""

import pandas as pd
import pytest

import pymacro102 as pm
from pymacro102._table import _aligned, _latex, _letter


def test_table_and_plot_stand_beside_each_other():
    m = pm.solow(k0=2.7)
    path = m.simulate(years=5)
    assert repr(path) == repr(path.table()) == repr(m.table(years=5))
    assert repr(m) == repr(m.table()) and isinstance(path.data, pd.DataFrame)
    assert "<table" in path._repr_html_()


def test_numbers_below_each_other_have_the_same_decimals():
    assert _aligned([1, 1.3, 1.608]) == ["1.00", "1.30", "1.61"]
    assert _aligned([-1, 0.5]) == ["−1.0", "0.5"]
    assert _aligned([1.5, float("nan")]) == ["1.5", ""]


def test_a_change_marks_its_rows():
    table = pm.solow().change(s=0.6).table()
    marked = [i for i, new in zip(table.data.index, table._changed()) if new]
    assert marked == ["s", "c", "Δk", "g_k", "k*", "y*", "c*", "KY*", "r*"]
    assert list(table.data.columns) == ["meaning", "start", "now"] and "rises from 8 to 14.7" in table.text


def test_letters_look_like_the_book():
    assert "Δ<i>k</i>" in _letter("Δk") and "<i>k</i>*" in _letter("k*") and "<i>g</i><sub>k</sub>" in _letter("g_k")
    assert "<i>KY</i>*" in _letter("KY*") and "<i>g</i><sub>Y</sub>*" in _letter("g_Y*")
    assert _latex("Δk") == r"$\Delta k$" and _latex("k*") == "$k^*$" and _latex("g_k") == "$g_{k}$"
    assert _letter("gdp_per_person") == "GDP per person" and _latex("KY*") == r"$\mathit{KY}^*$"


def test_the_table_of_a_printed_book(tmp_path):
    latex = pm.save(pm.solow(), tmp_path / "solow.tex").read_text(encoding="utf-8")
    assert latex.startswith(r"\begin{tabular}") and not set("Δπγ−×") & set(latex)
    assert "<table" in pm.save(pm.solow(), tmp_path / "solow.html").read_text(encoding="utf-8")
    with pytest.raises(ValueError, match="printed book"):
        pm.save(pm.solow().table(), tmp_path / "solow.xlsx")


def test_real_data():
    assert set(pm.data().index) == {"production", "growth", "capital output", "oecd", "money growth", "united states", "accounting", "catching up", "schooling", "countries", "variables", "country list", "groups"}
    growth = pm.data("growth")
    assert growth.country.nunique() == 185 and (growth.year.min(), growth.year.max()) == (1950, 2023)
    assert "The first 12 of" in repr(growth.table()) and "Penn World Table" in growth.attrs["source"]
    some = growth[growth.country.isin(["Japan", "Bolivia"])]
    assert len(some.plot("gdp_per_person").figure.data) == 2
    assert pm.data("oecd").in_figure.sum() == 24 and len(pm.data("oecd")) == 38
    assert len(pm.data("united states").plot("inflation").figure.data) == 1 and len(pm.data("money growth").head(5).plot("money_growth", "inflation").figure.data) == 2
    with pytest.raises(ValueError, match="Did you mean 'growth'"):
        pm.data("grwth")


def test_a_table_of_own_numbers():
    made = pm.table({"Islandia": 2.0, "Mainland": 5.657}, title="Output per person", decimals=2)
    assert str(made).split("\n")[0] == "Output per person" and "5.66" in made.latex()
