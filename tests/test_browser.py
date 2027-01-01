"""Student workflows in a real browser, with Plotly bundled locally for repeatable tests.

Run: uv sync --group browser; uv run playwright install chromium; uv run pytest tests/test_browser.py
"""

import html
import os

import pytest
from economies import ECONOMIES
from helpers import moved
from plotly.offline import get_plotlyjs

import pymacro102 as pm

pw = pytest.importorskip("playwright.sync_api", reason="install the browser dependency group to run browser tests")


@pytest.fixture(scope="module")
def browser():
    with pw.sync_playwright() as playwright:
        options = {"executable_path": os.environ["BROWSER_EXECUTABLE"]} if os.environ.get("BROWSER_EXECUTABLE") else {}
        browser = playwright.chromium.launch(**options)
        yield browser
        browser.close()


@pytest.fixture
def opened(browser):
    pages = []

    def load(graph, width=800):
        page = browser.new_page(viewport={"width": width, "height": 1100})
        page.set_default_timeout(7000)
        pages.append(page)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        content = graph.page().replace("<head>", "<head><script>" + get_plotlyjs() + "</script>", 1)
        page.set_content('<iframe title="Lesson graph" style="width:100%;height:1000px" srcdoc="' + html.escape(content, quote=True) + '"></iframe>')
        graph_frame = page.frame_locator('iframe[title="Lesson graph"]')
        if graph._picture.guide:
            pw.expect(graph_frame.locator("#cards button").first).to_be_visible()
        else:
            pw.expect(graph_frame.locator("#chart .main-svg").first).to_be_visible()
        return graph_frame, errors

    yield load
    for page in pages:
        page.close()


@pytest.mark.parametrize("call, said", [
    ('pm.facts.currency_crises("Mexico", year=1994)', "Open View values to read the points with a keyboard."),
    ("pm.facts.interest_rate_spreads()", "Year on the horizontal axis and Percentage points on the vertical axis. Open View values to read the points with a keyboard."),
])  # fmt: skip
def test_the_text_above_a_graph_names_only_axes_that_have_a_name(opened, call, said):
    graph, errors = opened(eval(call, {"pm": pm}).plot())  # noqa: S307
    pw.expect(graph.locator("#chart-description")).to_have_text(said)
    assert not errors


def test_keyboard_advances_every_step_without_losing_focus(opened):
    graph, errors = opened(pm.solow().change(s=0.6).plot(steps=True))
    next_ = graph.locator('#tell button[data-focus="tell-next"]')
    next_.focus()
    for _ in range(12):
        pw.expect(next_).to_be_focused()
        if next_.inner_text() == "Again":
            break
        next_.press("Enter")
    else:
        pytest.fail("the story did not reach its last step")
    next_.press("Enter")
    pw.expect(next_).to_be_focused()
    pw.expect(graph.locator("#tell .nav span")).to_have_text("1 of " + str(len(pm.solow().change(s=0.6).plot().steps)))
    graph.get_by_role("button", name="Whole graph", exact=True).press("Enter")
    pw.expect(graph.get_by_role("button", name="Step by step", exact=True)).to_be_focused()
    assert not errors


@pytest.mark.parametrize("make, letter, bad, good", [
    (pm.solow, "s", "20", "0.3"),
    (pm.solow, "d", "-0.1", "0.2"),
    (lambda: pm.solow(k0=2.7), "k", "0", "5"),
])
def test_invalid_numbers_are_explained_and_do_not_change_the_experiment(opened, make, letter, bad, good):
    graph, errors = opened(make().plot())
    row = graph.locator(".row").filter(has=graph.locator('[id="s-' + letter + '"]'))
    box = row.locator('input[type="text"]')
    story = graph.locator("#story").inner_text()
    box.fill(bad)
    box.press("Tab")
    pw.expect(box).to_have_attribute("aria-invalid", "true")
    pw.expect(row.locator(".error")).to_be_visible()
    pw.expect(box).to_have_value(bad)
    pw.expect(graph.locator("#story")).to_have_text(story)
    box.fill(good)
    box.press("Tab")
    pw.expect(box).to_have_attribute("aria-invalid", "false")
    pw.expect(row.locator(".error")).to_be_hidden()
    graph.get_by_role("button", name="Back to the start", exact=True).click()
    pw.expect(graph.locator("#story")).to_have_text(story)
    assert not errors


def all_values(graph):
    rows = []
    previous = graph.get_by_role("button", name="Previous values", exact=True)
    while not previous.is_disabled():
        previous.click()
    while True:
        rows.extend(graph.locator("#values tbody tr").all_text_contents())
        button = graph.get_by_role("button", name="Next values", exact=True)
        if button.is_disabled():
            return rows
        button.click()


def test_values_follow_sliders_and_reset(opened):
    graph, errors = opened(pm.solow().plot("transition"), width=390)
    graph.get_by_text("View values", exact=True).press("Enter")
    pw.expect(graph.locator("#values table")).to_be_visible()
    story = graph.locator("#story").inner_text()
    box = graph.locator("#s-s").locator("..").locator('input[type="text"]')
    assert not any("2.44" in r for r in all_values(graph))
    box.fill("0.6")
    box.press("Tab")
    pw.expect(graph.locator("#story")).not_to_have_text(story)
    assert any("2.44" in r for r in all_values(graph))
    graph.get_by_role("button", name="Back to the start", exact=True).click()
    pw.expect(graph.locator("#story")).to_have_text(story)
    assert not any("2.44" in r for r in all_values(graph))
    assert not errors


def test_values_follow_the_country(opened):
    world, errors = opened(pm.solow().plot("convergence"))
    world.get_by_text("View values", exact=True).press("Enter")
    before = all_values(world)
    world.get_by_label("Find a country", exact=True).select_option(label="Japan")
    after = all_values(world)
    assert before != after and any("Japan" in r for r in after)
    assert not errors


@pytest.mark.parametrize("width", [390, 800])
@pytest.mark.parametrize("typed", [False, True])
def test_the_sliders_move_every_graph_of_the_model(opened, typed, width):
    """Both forms, on a phone and on a computer. The typed model has only three lines."""
    text = "s = 0.4, d = 0.1, A = 1, k0 = 2.7 \n y = A k^(1/3) \n Δk = s y - d k \n k* = (s A / d)^(3/2)"
    model = pm.learn.solow(text) if typed else pm.solow(k0=2.7)
    names = ["diagram", "transition"] if typed else [g for g in model.graphs if g not in model.worlds]
    for name in names:
        graph, errors = opened(model.plot(name), width=width)
        pw.expect(graph.locator("#equations")).to_contain_text("s̄")
        story = graph.locator("#story").inner_text()
        box = graph.locator("#s-s").locator("..").locator('input[type="text"]')
        box.fill("0.6")
        box.press("Tab")
        pw.expect(graph.locator("#story")).not_to_have_text(story)
        told = graph.locator("#story").inner_text()
        assert "undefined" not in told and "NaN" not in told
        assert told.split() == model.change(s=0.6).plot(name).text.split()  # the browser says what Python says
        assert graph.locator("body").evaluate("e => e.scrollWidth <= e.clientWidth + 1"), "the page is too wide"
        assert not errors


# The names of the axes that leave the picture at the top, at the bottom, or at a side.
CUT = """chart => {
  const all = chart.querySelector(".main-svg").getBoundingClientRect();
  return [...chart.querySelectorAll("[class*=ytitle], [class*=xtitle]")].filter(e => {
    const one = e.getBoundingClientRect();
    return one.top < all.top - 1 || one.bottom > all.bottom + 1 || one.left < all.left - 1 || one.right > all.right + 1;
  }).map(e => e.textContent).join("; ");
}"""


@pytest.mark.parametrize("width", [390, 800])
@pytest.mark.parametrize("name", ECONOMIES)
def test_every_model_opens_on_a_phone_and_on_a_computer(opened, name, width):
    """Each graph of each model: the page fits, a slider moves it, and the browser says what Python says."""
    model = eval(ECONOMIES[name][0], {"pm": pm})  # noqa: S307
    for one in model.graphs:
        made = model.plot(one)
        graph, errors = opened(made, width=width)
        assert graph.locator("body").evaluate("e => e.scrollWidth <= e.clientWidth + 1"), (one, "the page is too wide")
        assert not graph.locator("#chart").evaluate(CUT), (one, "the name of an axis does not fit")
        if made._picture.sliders:
            slider = made._picture.sliders[0]
            value = slider["values"][3 * len(slider["values"]) // 4]
            box = graph.locator(f'[id="s-{slider["letter"]}"]').locator("..").locator('input[type="text"]')
            box.fill(str(value))
            box.press("Tab")
            told = moved(made, {slider["letter"]: value}).text
            pw.expect(graph.locator("#story")).to_have_text(told, use_inner_text=True)
        assert graph.locator("body").evaluate("e => e.scrollWidth <= e.clientWidth + 1"), (one, "the page is too wide")
        assert not errors, (one, errors)
