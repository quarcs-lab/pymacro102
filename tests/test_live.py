"""The graph in the browser and the graph in Python are the same picture, wherever the sliders stand."""

import base64
import html
import json
import re
import shutil
import subprocess
import zlib

import pytest
from helpers import HERE, all_graphs, moved, page_of, positions_of, same

import pymacro102 as pm
from pymacro102._live import fit

GRAPHS = all_graphs()


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
@pytest.mark.parametrize("part", range(4))
def test_the_browser_draws_the_same_picture(part):
    jobs, mine = [], []
    for name, graph in list(GRAPHS.items())[part::4]:
        page, p = page_of(graph), graph._picture
        for n, now in enumerate(positions_of(graph, 4)[::2]):
            year = [0, 1, 5, 40][n % 4] if p.clock else None
            if p.places:
                now = now | p.places["list"][7 * n % len(p.places["list"])]["numbers"]
            jobs.append({"page": page, "now": now, "year": year})
            scene = moved(graph, now, year)._scene
            data, layout = scene.resolve(p.data), scene.resolve(p.layout)
            legend = fit(data, layout, scene.resolve(p.legend or []))
            mine.append((f"{name} {now}", {"title": scene.resolve(p.title), "story": scene.story(p.story), "data": data, "layout": layout, "legend": legend, "moves": scene.resolve(p.moves or [])}))  # fmt: skip
    done = subprocess.run(["node", HERE / "live.js"], input=json.dumps(jobs), capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    for (name, a), b in zip(mine, json.loads(done.stdout), strict=True):
        same(a, b, name)


@pytest.mark.parametrize("name", GRAPHS)
def test_every_slider_works_in_every_graph(name):
    graph = GRAPHS[name]
    for now in positions_of(graph, 3):
        here = moved(graph, now)
        figure = here.figure
        assert len(figure.data) > 0
        assert "?" not in here.text.replace("?", "", here.text.count("? ") + here.text.endswith("?")), (now, here.text)
        assert not re.search(r"None|\bnan\b|\binf\b|  |\.\.", here.text), (now, here.text)
        for axis in ("xaxis", "yaxis"):
            low, high = getattr(figure.layout, axis).range or (0, 1)
            assert low < high


@pytest.mark.parametrize("name", GRAPHS)
def test_words_of_the_book(name):
    """The words of a first course have no place here."""
    graph = GRAPHS[name]
    text = graph.text + graph._description()
    found = re.findall(r"\btools?\b|\bisland\b|resting point|\bat rest\b|saving rate|wears? out|worn", text)
    allowed = ("wears out", "wear out", *(["island"] if name.startswith("institutions") else []))  # Appendix G has islands
    assert not [i for i in found if i not in allowed]


def test_the_axis_stays_when_a_slider_moves():
    """Two pictures of the same graph, before and after a move, have the same scale."""
    calm = pm.solow().plot("transition")
    ranges = [moved(calm, now).figure.layout.yaxis.range for now in ({}, {"s": 0.6}, {"k": 4})]
    assert ranges[0] == ranges[1] == ranges[2]


def test_a_slider_stops_at_the_numbers_of_the_book():
    sliders = {s["letter"]: s["values"] for s in pm.solow(d=0.08, n=0.02).plot()._picture.sliders}
    assert {0.1, 0.3, 0.4, 0.6, 0.8} <= set(sliders["s"]) and {0.08, 0.1, 0.15, 0.2} <= set(sliders["d"])
    assert {0, 0.02, 0.03, 0.05} <= set(sliders["n"]) and {0.5, 1, 1.5} <= set(sliders["A"])
    assert min(sliders["k"]) > 0


def test_equations_stand_before_the_sliders():
    page = pm.solow().plot().page()
    assert page.index('id="equations"') < page.index('id="sliders"')
    for g in ("diagram", "output", "transition", "growth", "golden rule"):
        rows = pm.solow().plot(g)._picture.equations
        assert rows and "d̄" in "".join(rows), g


def test_the_page_is_safe_and_stands_alone(tmp_path):
    bad = "</script><script>alert(1)</script>"
    graph = pm.learn.model(f"A = 2 # {bad}\nk = 8\ny = A k # {bad}", name=bad).plot(x="k", y="y")
    page = graph.page()
    assert "alert(1)</script>" not in page and page.count("<script") == 2
    assert "&lt;/script&gt;" in graph._repr_html_()
    file = pm.save(graph, tmp_path / "page.html")
    assert file.read_text(encoding="utf-8") == page
    assert "@PAGE@" not in page


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_the_browser_opens_what_python_packs():
    """Every graph, and texts that need each kind of piece: not packed, packed with the usual code, and packed with a code of its own."""
    packed = [json.loads(re.search(r'id="page">(.*?)</script>', g.page(), re.S)[1]) for g in GRAPHS.values()]
    whole = [page_of(g) for g in GRAPHS.values()]
    for text in ("k̄ → 1", "β" * 90_000, "".join(map(chr, range(192, 9000))) * 9, json.dumps([x**0.5 for x in range(9000)])):
        for level in (0, 1, 9):
            data = json.dumps(text, ensure_ascii=False).encode()
            packed.append({"packed": base64.b64encode(zlib.compress(data, level)).decode(), "size": len(data)})
            whole.append(text)
    code = f"const live = require({json.dumps(str(HERE.parent / 'src/pymacro102/web/live.js'))}); process.stdout.write(JSON.stringify(JSON.parse(require('fs').readFileSync(0, 'utf8')).map(live.unpack)));"
    done = subprocess.run(["node", "-e", code], input=json.dumps(packed), capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    assert json.loads(done.stdout) == whole


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
@pytest.mark.parametrize("graph", [pm.solow().plot(), pm.as_ad().change(o=2).plot(), pm.romer().plot("data"), pm.facts.inflation(["Japan", "Peru"]).plot()], ids=lambda g: g.title)
def test_the_page_of_a_notebook_opens_and_draws(graph):
    """The whole way: the frame of the notebook, its page, its packed text, and the first picture."""
    page = html.unescape(re.search(r'srcdoc="(.*?)"', graph._repr_html_(), re.S)[1])
    done = subprocess.run(["node", HERE / "opens.js"], input=page, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    assert json.loads(done.stdout) == {"title": graph.title, "story": graph.text, "lines": len(graph._picture.data)}


@pytest.mark.parametrize("name", GRAPHS)
def test_no_graph_makes_a_notebook_heavy(name):
    assert len(json.dumps(GRAPHS[name]._repr_html_())) < 250_000


def test_a_long_name_with_a_sign_is_only_text():
    model = pm.solow(name="<b>Islandia</b>")
    assert "&lt;b&gt;" in model.table()._repr_html_() and "<title>The Solow diagram of &lt;b&gt;" in model.plot().page()
