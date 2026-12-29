"""Growth and ideas, Chapter 6: the Romer model, and the Solow and the Romer model in one."""

from __future__ import annotations

from pymacro102._draw import Drawing
from pymacro102._facts import Real, Usual, refuse
from pymacro102._live import Graph, calc, if_positive, level, words
from pymacro102._look import GAP
from pymacro102._say import hundredth, minus, percent
from pymacro102._steps import instead, moves
from pymacro102._words import show, the
from pymacro102.models._make import Book, bar, dated
from pymacro102.models.diagram import path_steps
from pymacro102.models.growthdata import constant_growth_graph, ideas_beside_data

CAUSES = {
    "z": ("Each researcher finds more ideas", "Each researcher finds fewer ideas"),
    "l": ("More people do research, so fewer people produce output", "Fewer people do research, so more people produce output"),
    "γ": ("Ideas matter more in production", "Ideas matter less in production"),
    "n": ("The population grows faster", "The population grows more slowly"),
    "s": ("The economy invests a larger share of its output", "The economy invests a smaller share of its output"),
    "d": ("Capital wears out faster", "Capital wears out more slowly"),
    "A": ("The economy starts with more ideas", "The economy starts with fewer ideas"),
    "K": ("The economy starts with more capital", "The economy starts with less capital"),
    "N": ("The population is larger in year 0", "The population is smaller in year 0"),
}  # fmt: skip
LEVEL = "This is a level effect: growth changes only during the transition, and in the long run it returns to the same rate. "
GROWTH = "This is a growth effect: the slope of the balanced growth path is different, so in the long run the two paths move further and further apart. "

START = "Growth returns to the same rate in the long run. The start does not change the balanced growth path, so in the end the level is the same too: this is only transition dynamics."

POPULATION = (
    "This is the level of the path in year 0. The path is also steeper, so it is higher than the old one after some decades.",
    "This is the level of the path in year 0. The path is also flatter, so it is lower than the old one after some decades.",
)


def grows(who: object, rate: object, per: str = "", up: str = "grows", down: str = "falls", still: str = "does not change") -> dict:
    """Output per person grows by 3 percent. A rate below zero is a fall, and nothing grows by −3 percent."""
    seen = calc("-", calc("size", rate), 0.005)
    return words(who, " ", if_positive(seen, words(if_positive(rate, words(up, " by ", rate), words(down, " by ", minus(rate))), " percent" + per), still))


def _fewer(graph: Graph) -> Graph:
    """The population of year 0 has a slider only after a student changed it."""
    changed = graph._scene.moved("any")
    graph._picture.sliders = [s for s in graph._picture.sliders if s["letter"] != "N" or "N" in changed]
    return graph


class Growing(Book):
    """What the two models with a balanced growth path share."""

    arguments = {"γ": "gamma", "A": "A0", "N": "N0", "K": "K0"}
    also = {"A0": "A", "N0": "N", "K0": "K", "ell": "l", "ℓ": "l"}
    path_graph = "path"
    main = "y"
    years = 75
    when = 75

    def _long_run(self, d: Drawing) -> dict:
        """The rate of the balanced growth path, exact for whole years, and the short formula of the book beside it."""
        exact, small = hundredth(percent(d.now(self.exact))), hundredth(percent(d.now(self.approximation)))
        apart = calc("-", calc("size", calc("-", exact, small)), 0.001)
        return words(exact, " percent a year", if_positive(apart, words(f" ({self.approximation} = ", small, " percent is the approximation for small rates)"), ""))

    def _paths(self, letters: list[str], what: dict[str, str], still: str) -> Graph:
        """Output per person and its balanced growth path, on a ratio scale."""
        d = Drawing(self)
        n = self.years
        time = list(range(n + 1))
        bgp = d.years(n, "y*")
        d.line(time, bgp, GAP, "year %{x}<br>balanced growth path: %{y:.3~g}", width=1.8, dash="dot")
        rate = words(hundredth(percent(d.now(self.exact))), " percent a year")
        near = calc("-", calc("size", calc("-", calc("/", calc("last", bgp), d.now("y", year=n)), 1)), 0.02)
        ends = if_positive(near, words("After ", n, " years, the economy is still on its way to the balanced growth path. "), "")
        path_steps(d, "y", n, "output per person", [(i, *CAUSES[i], words(words(moves(d, i, *what[i]), LEVEL) if isinstance(what.get(i), tuple) else what.get(i, LEVEL), "On the balanced growth path, output per person grows by ", rate, ". ", ends)) for i in letters],
                   begin=words("On the balanced growth path, it grows by ", rate, "."))  # fmt: skip
        first = calc("-", calc("/", d.now("y", year=1), d.now("y")), 1)
        said = words(grows("From year 0 to year 1, output per person", hundredth(percent(first))), ". On the balanced growth path, it grows by ", self._long_run(d), ".")
        tell = [instead(f"output per person after {n} years", d.start("y", year=n), d.now("y", year=n))]
        made = d.path("y", n, ratio="on", still=still, first=said, tell=tell, title=words("Output per person in ", d.place()), also=[calc("last", bgp)], label="Output per person, y (ratio scale)", more=tuple(letters))
        made._picture.story["outcomes"] = []
        made._picture.legend = [*made._picture.legend, {"mark": "dots", "text": "balanced growth path", "color": GAP, "show": True}]
        made._picture.equations = [row for i in ("ΔA", "ΔK", "y*", "g_y*") for row in d.equation(i)]
        return _fewer(made)

    def _growth(self, letters: list[str], what: dict[str, str]) -> Graph:
        """The growth rate of output per person, year by year."""
        d = Drawing(self)
        rest, was = percent(d.now(self.exact)), percent(d.start(self.exact))
        what = {"A": START, "K": START} | what
        path_steps(d, "100 g_y", self.years, "the growth rate of output per person", [(i, *CAUSES[i], what.get(i, "Growth returns to the same rate in the long run. When growth changes only for some years, only the level of the path is different in the end: this is a level effect.")) for i in letters], rest, was, " percent", goal="the rate of balanced growth")  # fmt: skip
        first = words(grows("From year 0 to year 1, output per person", hundredth(d.now("100 g_y"))), ". On the balanced growth path, it grows by ", self._long_run(d), ".")
        made = d.path("100 g_y", self.years, rest=rest, first=first, label="Growth of output per person (percent)", title=words("The growth rate of output per person in ", d.place()), still="Raise z, and then raise n. Which change raises growth for some years, and which one forever?", tell=[instead(f"the growth rate after {self.years} years", hundredth(d.start("100 g_y", year=self.years)), hundredth(d.now("100 g_y", year=self.years)), " percent")])  # fmt: skip
        made._picture.story["outcomes"] = []
        for note in made._picture.layout["annotations"]:
            if note.get("text") == "steady state":
                note["text"] = "balanced growth"
        for t in made._picture.data:
            text = t.get("hovertemplate")
            for part in (text["parts"] if isinstance(text, dict) else [text]):
                if isinstance(part, dict) and "parts" in part:
                    part["parts"] = [p.replace("100 g_y:", "growth rate, percent:") if isinstance(p, str) else p for p in part["parts"]]
            if isinstance(text, str):
                t["hovertemplate"] = text.replace("100 g_y:", "growth rate, percent:")
        made._picture.equations = d.equation("g_y*")
        return _fewer(made)


class Romer(Growing):
    """The Romer model: people produce output or do research, and ideas never wear out."""

    keywords = ("z", "l", "γ", "n", "N", "A")
    example = "ΔA = z l N"
    positive = ("z", "n", "γ", "N", "A")
    parts = ("l",)
    limits = {
        "l": (0.001, 0.999, "It is the share of people who do research, so it is between 0 and 1."),
        "n": (0.001, 0.2, "It is the growth rate of the population as a fraction, so 5 percent is n=0.05. Without population growth, this model has no balanced growth path."),
    }
    axis_names = {"y*": "Output per person (balanced growth), y*"}
    meaning = {
        "z": "research productivity",
        "l": "research share",
        "γ": "importance of ideas",
        "n": "population growth rate",
        "N": "population",
        "A": "stock of ideas",
        "L_a": "researchers",
        "L_y": "workers who produce output",
        "Y": "output",
        "y": "output per person",
        "ΔA": "new ideas in one year",
        "ΔN": "new people in one year",
        "g_A": "growth rate of ideas",
        "g_y": "growth rate of output per person until the next year",
        "A*": "stock of ideas on the balanced growth path",
        "y*": "output per person on the balanced growth path",
        "g_y*": "growth rate on the balanced growth path",
    }
    shown = {
        "z": bar("z"), "l": (r"\bar{\ell}", "ℓ\u0304"), "γ": (r"\gamma", "γ"), "n": bar("n"), "N": dated("N"), "A": dated("A"), "L_a": ("L_{a,t}", "L<sub>a,t</sub>"),
        "L_y": ("L_{y,t}", "L<sub>y,t</sub>"), "Y": dated("Y"), "y": dated("y"), "ΔA": (r"\Delta A_{t+1}", "ΔA<sub>t+1</sub>"), "ΔN": (r"\Delta N_{t+1}", "ΔN<sub>t+1</sub>"),
        "g_A": ("g_{A,t}", "g<sub>A,t</sub>"), "g_y": ("g_{y,t}", "g<sub>y,t</sub>"), "A*": ("A_t^*", "A<sub>t</sub>*"), "y*": ("y_t^*", "y<sub>t</sub>*"), "g_y*": ("g_y^*", "g<sub>y</sub>*"),
    }  # fmt: skip
    starts = {"A": (r"\bar{A}_0", "Ā<sub>0</sub>"), "N": (r"\bar{N}_0", "N̄<sub>0</sub>")}
    rows = [
        "L_a = l N", "L_y = (1 − l) N", "Y = A^γ L_y", "y = Y / N", "ΔA = z L_a", "ΔN = n N", "g_A = ΔA / A", "g_y = (1 + g_A)^γ − 1",
        "A* = z l N / n", "y* = (1 − l) (z l N / n)^γ", "g_y* = γ n",
    ]  # fmt: skip
    axes = (("l", "y*"), ("z", "y*"), ("n", "g_y*"), ("γ", "g_y*"), ("l", "y"), ("z", "A*"), ("n", "y*"), ("A", "y"))
    reach = {"z": (0.5, 10.0), "l": (0.01, 0.75), "γ": (0.1, 1.0), "n": (0.01, 0.06), "A": 3.0, "N": 3.0}
    graphs = {"path": "_draw_path", "growth": "_draw_growth", "research share": "_draw_share", "data": "_draw_data"}
    worlds = ("data",)
    exact, approximation = "(1 + n)^γ − 1", "γ n"  # one year is not infinitely short, so growth is a little different from γ n

    def _draw_path(self) -> Graph:
        """Output per person over the years: Figures 6.2 to 6.4."""
        d = Drawing(self)
        higher = calc("-", calc("/", d.now("y*"), d.start("y*")), 1)
        return self._paths(["z", "l", "γ", "n", "N", "A"], {
            "l": (
                if_positive(calc("-", minus(higher), 1e-9), "Output per person is lower at once, because fewer people produce it. More researchers find more ideas, but here the research share is too large: the additional ideas never make up for the workers who are missing in production, so output per person is lower in every year. ", "At first, output per person is lower, because fewer people produce it. More researchers then find more ideas, year after year. "),
                if_positive(calc("-", higher, 1e-9), "Output per person is higher at once, because more people produce it. Fewer researchers find fewer ideas, but the research share was too large before, so output per person is higher in every year. ", "At first, output per person is higher, because more people produce it. Fewer researchers then find fewer ideas, year after year. "),
            ),
            "z": ("New ideas arrive faster, so growth is higher than without the change. In the long run, this difference disappears, because the stock of ideas is larger too. ", "New ideas arrive more slowly, so growth is lower than without the change. In the long run, this difference disappears, because the stock of ideas is smaller too. "),
            "n": GROWTH, "γ": GROWTH,
            "A": "The stock of ideas in year 0 does not change the balanced growth path, so both paths come together. ",
            "N": ("More people mean more researchers and more ideas. ", "Fewer people mean fewer researchers and fewer ideas. "),
        }, "Move z, and then n. Which one changes the level of the path, and which one changes its slope?")  # fmt: skip

    def _draw_growth(self) -> Graph:
        """The growth rate of output per person over the years."""
        more = "The growth rate on the balanced growth path is about γ n, so it stays different forever."
        return self._growth(["z", "l", "γ", "n", "N", "A"], {"n": more, "γ": more})

    def _crossing(self, d: Drawing) -> object:
        """The graph shows the level of the path in year 0. With another growth rate, the long run can be different."""
        slope = calc("-", d.now(self.exact), d.start(self.exact))
        apart = calc("*", calc("-", d.now("y*"), d.start("y*")), slope)
        return if_positive(
            calc("-", 1e-9, calc("size", slope)),
            "",
            words(
                "This is the level of the path in year 0. The path is also ", if_positive(slope, "steeper", "flatter"),
                if_positive(apart, " now, so the distance to the old path becomes larger every year.", words(" now, so in the long run it is ", if_positive(slope, "higher", "lower"), " than the old one.")),
            ),
        )  # fmt: skip

    def _draw_share(self) -> Graph:
        """The balanced growth path for every research share. The best share is γ / (1 + γ)."""
        d = Drawing(self)
        best = d.now("γ / (1 + γ)")
        top = d.now("y*", at={"l": best})
        d.line([best, best], [0, top], GAP, "", width=1.6, dash="dot")
        d.dot(best, top, color=GAP, hover=words("highest path: l = ", hundredth(best), "<br>y* = ", top), symbol="diamond")
        d.note(best, 0, words("best share: ", hundredth(best)), GAP, yanchor="bottom", xanchor="left", xshift=5, yshift=3)
        return d.curve("l", "y*", ends=(0.001, 0.999), title=words("The research share and the level of output in ", d.place()),
            height=[0, level(1.25 * d.value_of(d.start("y*", at={"l": d.start("γ / (1 + γ)")})), calc("*", top, 1.1))],
            still="More researchers mean more ideas, but fewer people who produce output. Which research share gives the highest path?",
            reasons={"l": (*CAUSES["l"], "Two effects work against each other: more ideas, and fewer people who produce output."), **{i: (*CAUSES[i], "") for i in ("z", "γ", "N")}, "n": (*CAUSES["n"], *POPULATION)},
            notes=[{"moved": ["n"], "text": self._crossing(d)}],
        )  # fmt: skip

    def _draw_data(self, country: str = "United States") -> Graph:
        """GDP per person of a real country beside a line with constant growth."""
        return constant_growth_graph(country)


def romer(z: float = 1, l: float = 0.1, gamma: float = 0.6, n: float = 0.05, N0: float = 1, A0: float | None = None, name: str = "Islandia") -> Romer:  # noqa: E741
    """The Romer model of Chapter 6: ideas are nonrival, so they raise output per person without end.

    pm.romer(gamma=0.7).plot()                       the balanced growth path
    pm.romer().change(z=8).plot()                    a rise in research productivity
    pm.romer(l=0.03).change(l=0.35).plot(steps=True)  a rise in the research share, step by step
    pm.romer().change(n=0.03).plot("growth")         slower population growth means slower growth forever
    pm.romer().plot("research share")                the share that gives the highest path
    pm.romer().plot("data", country="Japan")         does a real country grow at a constant rate?

    z: research productivity, the ideas that each researcher finds in one year
    l: research share, the share of people who do research, such as 0.1 for 10 percent
    gamma: importance of ideas, their exponent in production
    n: population growth rate, such as 0.05 for 5 percent a year
    N0: population in year 0
    A0: stock of ideas in year 0. Without it, the economy starts on its balanced growth path.
    name: the name of the economy

    The graphs are "path", "growth", "research share", and "data". The path has a ratio scale: a straight line is constant growth.
    The numbers of the model always come from the book or from you, because no data measure them for one country: ideas cross
    borders. "data" shows GDP per person of a real country since 1970 beside a line with constant growth.
    """
    Romer.make(name, z=z, l=l, γ=gamma, n=n, N=N0, A=1)  # every number is checked first
    return Romer.make(name, z=z, l=l, γ=gamma, n=n, N=N0, A=z * l * N0 / n if A0 is None else A0)


class SolowRomer(Growing):
    """Capital accumulation and ideas in one model."""

    function = "solow_romer"
    book_for_real = {"d": 0.05}
    keywords = ("s", "d", "z", "l", "γ", "n", "N", "A", "K")
    example = "ΔK = s Y − d K"
    positive = ("s", "d", "z", "n", "γ", "N", "A", "K")
    parts = ("s", "d", "l")
    limits = Romer.limits
    meaning = Romer.meaning | {
        "s": "investment rate",
        "d": "depreciation rate",
        "K": "capital",
        "ΔK": "net investment",
        "KY": "capital-output ratio",
        "g_Y*": "growth rate of total output on the balanced growth path",
        "KY*": "capital-output ratio on the balanced growth path",
        "g_y*": "growth rate on the balanced growth path",
    }
    shown = Romer.shown | {
        "s": bar("s"), "d": bar("d"), "K": dated("K"), "ΔK": (r"\Delta K_{t+1}", "ΔK<sub>t+1</sub>"), "KY": (r"\text{capital-output ratio}", "capital-output ratio"),
        "KY*": (r"\frac{K^*}{Y^*}", "K*/Y*"), "g_Y*": ("g_Y^*", "g<sub>Y</sub>*"),
    }  # fmt: skip
    starts = Romer.starts | {"K": (r"\bar{K}_0", "K̄<sub>0</sub>")}
    rows = [
        "L_a = l N", "L_y = (1 − l) N", "Y = A^γ K^(1/3) L_y^(2/3)", "y = Y / N", "KY = K / Y", "ΔK = s Y − d K", "ΔA = z L_a", "ΔN = n N", "g_A = ΔA / A",
        "g_y = (1 + g_A)^γ × ((1 + ΔK / K) / (1 + n))^(1/3) − 1", "g_y* = (1 + n)^(3/2 × γ) − 1", "g_Y* = (1 + g_y*) (1 + n) − 1", "KY* = s / (g_Y* + d)", "A* = z l N / n",
        "y* = (KY*)^(1/2) × (A*)^(3/2 × γ) × (1 − l)",
    ]  # fmt: skip
    axes = (("s", "y*"), ("s", "KY*"), ("l", "y*"), ("z", "y*"), ("n", "g_y*"), ("γ", "g_y*"), ("d", "KY*"), ("d", "y*"), ("n", "KY*"), ("K", "y"))
    reach = {"s": (0.02, 0.6), "d": (0.01, 0.12), "z": (0.5, 10.0), "l": (0.01, 0.75), "γ": (0.1, 1.0), "n": (0.01, 0.05), "A": 3.0, "N": 3.0, "K": 3.0}
    graphs = {"path": "_draw_path", "growth": "_draw_growth", "capital output": "_draw_ratio"}
    exact, approximation = "g_y*", "3/2 γ n"
    worlds = ()
    called = "solow_romer"
    real_letters = ("s", "n")

    def _draw_path(self) -> Graph:
        """Output per person over the years, Figure 6.8."""
        return self._paths(["s", "z", "l", "d", "γ", "n", "N", "A", "K"], {
            "s": "Investment changes the capital stock year by year, as in the Solow model. " + LEVEL,
            "l": "The research share changes output at once, and the stock of ideas year by year. " + LEVEL,
            "n": GROWTH, "γ": GROWTH,
            "A": "The start does not change the balanced growth path, so both paths come together. ",
            "K": "The start does not change the balanced growth path, so both paths come together. ",
        }, "Raise s, the investment rate. For how long does the economy grow faster?")  # fmt: skip

    def _draw_growth(self) -> Graph:
        """The growth rate of output per person over the years: transition dynamics around the balanced growth path."""
        more = "The growth rate on the balanced growth path depends on γ and n, so it stays different forever."
        return self._growth(["s", "z", "l", "d", "γ", "n", "N", "A", "K"], {"n": more, "γ": more})

    def _draw_data(self) -> Graph:
        """The model from the income of a real country on, beside this income."""
        return ideas_beside_data(self)

    def _draw_ratio(self) -> Graph:
        """The capital-output ratio over the years, equation (8)."""
        d = Drawing(self)
        letters = ["s", "z", "l", "d", "γ", "n", "N", "A", "K"]
        rest, was = d.now("KY*"), d.start("KY*")
        lasting = "The capital-output ratio converges to s / (g_Y* + d)."
        path_steps(d, "KY", self.years, "the capital-output ratio", [(i, *CAUSES[i], lasting if i in "sdnγ" else ("The capital-output ratio returns to the same value: the capital of year 0 is not part of it." if i == "K" else "The capital-output ratio returns to the same value: ideas change capital and output in the same proportion in the long run.")) for i in letters], rest, was, goal="its value on the balanced growth path")  # fmt: skip
        made = d.path("KY", self.years, rest=rest, title=words("The capital-output ratio of ", d.place()), first=words("Capital is worth ", hundredth(d.now("KY")), if_positive(calc("-", 5e-3, calc("size", calc("-", d.now("KY"), 1))), " year", " years"), " of output in year 0, and ", hundredth(rest), " on the balanced growth path."), still="Raise s, and then raise z. Which one changes the capital-output ratio forever?", label="Capital-output ratio, K/Y", tell=[instead(f"the capital-output ratio after {self.years} years", hundredth(d.start("KY", year=self.years)), hundredth(d.now("KY", year=self.years)))])  # fmt: skip
        made._picture.story["outcomes"] = []
        for note in made._picture.layout["annotations"]:
            if note.get("text") == "steady state":
                note["text"] = "balanced growth"
        made._picture.equations = d.equation("KY*")
        return _fewer(made)


def solow_romer(
    s: float = Usual(0.05), d: float = Usual(0.02), z: float = 1, l: float = 0.1, gamma: float = 2 / 3, n: float = Usual(0.03), N0: float = 1, A0: float | None = None, K0: float | None = None, name: str | None = None,  # noqa: E741
    country: str | None = None, start: int | None = None, end: int | None = None, data: object = None,
) -> SolowRomer:  # fmt: skip
    """The Solow and the Romer model in one, Chapter 6: ideas give growth in the long run, and capital gives transition dynamics.

    pm.solow_romer().plot()                              the balanced growth path
    pm.solow_romer().change(s=0.15).plot()               a rise in the investment rate
    pm.solow_romer().change(s=0.15).plot("growth")       growth is higher only during the transition
    pm.solow_romer().change(s=0.15).plot("capital output")

    With true data:

    bolivia = pm.solow_romer(country="Bolivia")          investment and population growth of Bolivia, 1990 to 2023
    bolivia.plot("data")                                 GDP per person beside the long-run growth of the model
    bolivia.sources()                                    where each number comes from

    s: investment rate, the share of output that is invested
    d: depreciation rate, the share of capital that wears out each year. Without it: 0.02, and 0.05 for a real country,
        the rate with which the book estimates the capital of real countries.
    z: research productivity, the ideas that each researcher finds in one year
    l: research share, the share of people who do research
    gamma: importance of ideas, their exponent in production
    n: population growth rate
    N0: population in year 0
    A0: stock of ideas in year 0. Without it, it is the one of the balanced growth path.
    K0: capital in year 0. Without it, it is the one of the balanced growth path.
    name: the name of the economy
    country: a real country, such as "Bolivia" or "BOL". Then the data set s and n. In this model, a country uses only its own ideas.
        A real country uses the ideas of the whole world, so read the growth rate of the model with care.
    start, end: the first and the last year of the data. Without them, all years since 1990.
    data: your own table, with the columns year, investment_rate (percent of GDP), and population (millions of people). The graph
        "data" also needs real_gdp (millions, without inflation), or gdp_per_person.

    The graphs are "path", "growth", "capital output", and with a country also "data". The path has a ratio scale: a straight
    line is constant growth.
    """
    if country is not None or data is not None or start is not None or end is not None:
        refuse(country, data, s=s, n=n)
        real = Real(country, start, end, data)
        facts = {"s": real.mean("investment_rate", 0.01), "n": real.growth("population", 0.01)}
        if facts["n"] is not None and facts["n"] < SolowRomer.limits["n"][0]:
            raise ValueError(
                f"The population of {the(real.country)} {'hardly grew' if facts['n'] > -0.001 else 'became smaller'} ({show(round(100 * facts['n'], 2))} percent a year, {facts['n'].years[0]} to {facts['n'].years[1]}). "
                "In this model, ideas come only from the researchers of the country itself, so without population growth it has no balanced growth path. A real country also uses the ideas of the rest of the world. "
                "Choose other years with start= and end=, or another country."
            )
        real.fits(SolowRomer, facts)
        d = 0.05 if isinstance(d, Usual) else d
        made = solow_romer(facts["s"] or s, d, z, l, gamma, facts["n"] or n, N0, A0, K0, name or real.country)
        derived = {i: "the balanced growth path with the first numbers of this economy" for i, v in (("A", A0), ("K", K0)) if v is None}
        return real.tell(made, facts, {tuple(f"={i}" for i in made._numbers): "The economy starts on its balanced growth path."} if len(derived) == 2 else "", derived)
    name = name or "Islandia"
    first = SolowRomer.make(name, s=s, d=d, z=z, l=l, γ=gamma, n=n, N=N0, A=1, K=1)
    A = z * l * N0 / n if A0 is None else A0
    K = first["KY*"] ** 1.5 * A ** (1.5 * gamma) * (1 - l) * N0 if K0 is None else K0
    return SolowRomer.make(name, s=s, d=d, z=z, l=l, γ=gamma, n=n, N=N0, A=A, K=K)


__all__ = ["Romer", "SolowRomer", "romer", "solow_romer"]
