"""Writes the notebooks of the lessons and of the chapters, and runs them.

    uv run python tools/build_notebook.py            write them
    uv run python tools/build_notebook.py --check    fail when one of them is old

Change this script and not the notebooks. A saved notebook has no output, so that it stays small. The words follow the
order of the book, and every number in them has a test in tests/test_chapters.py. The lessons stand in lessons.py.
"""

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import chapters
import edition
import lessons
import nbformat
from nbclient import NotebookClient
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook
from shapes import say

FOLDER = Path(__file__).resolve().parents[1] / "notebooks"
INSTALL = f"# Version {edition.VERSION} of the library, always the same one\n%pip install -q {edition.SOURCE}\n\nimport pymacro102 as pm"
BOOK = "https://quarcs-lab.github.io/macro102-site"
OPEN = "<details>\n<summary><b>What happened?</b></summary>"

HOW = (
    "**How to use this notebook.** Press the ▶ button at the left of each gray cell, from top to bottom. Read the question "
    "first, write down your prediction, and only then run the cell and move a slider. After that, open **What happened?**"
)
AGAIN = (
    f"This cell always loads version {edition.VERSION} of the library, so the graphs keep their numbers. If you see an error, "
    "choose **Runtime** and then **Restart session and run all**."
)


def badge(name: str) -> str:
    return (
        "[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)]"
        f"(https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/{name}.ipynb)"
    )


def told(words: str) -> str:
    """An explanation that stays closed until a student opens it."""
    return f"{OPEN}\n\n{words.strip()}\n\n</details>"


def code(source: str) -> tuple[str, str]:
    return ("python", source)


SOLOW_NAME = "ch05-the-solow-growth-model"
TYPED = """mine = pm.learn.solow(\"\"\"
    s = 0.4                  # investment rate
    d = 0.1                  # depreciation rate
    A = 1                    # productivity
    k0 = 2.7                 # capital per person in year 0

    y = A k^(1/3)            # output per person
    Δk = s y - d k           # net investment
    k* = (s A / d)^(3/2)     # capital per person in the steady state
\"\"\")"""

SOLOW = [
    f"""# The Solow growth model

{badge(SOLOW_NAME)}

*A companion to Chapter 5 of the book [Intermediate Macroeconomics: An Interactive Data Science Approach]({BOOK}/notebooks/ch05-the-solow-growth-model.html), by Carlos Mendez.*

Where does the capital of an economy come from, and can more and more capital make a country rich forever? In this notebook you type the two equations of the Solow model, move an economy with sliders, and trace each change from the old steady state to the new one. At the end, you compare the model with the data of 110 countries.

{HOW}""",
    code(INSTALL),
    AGAIN,
    r"""## 1. The model in two equations

Islandia produces one good. Each year, people consume a part of it and invest the rest. Two equations hold the whole model:

$$y_t = \bar{A}\,k_t^{1/3}$$

$$\Delta k_{t+1} = \bar{s}\,y_t - \bar{d}\,k_t$$

- The first equation is the **production function**: capital per person $k_t$ gives output per person $y_t$, with diminishing returns.
- The second one is **capital accumulation**: investment $\bar{s}\,y_t$ adds to capital, and depreciation $\bar{d}\,k_t$ takes it away. The difference is **net investment**.

A bar marks a parameter, a number that we choose from outside the model. In the code, the parameters have short names: `s`, `d`, and `A`.

Now type the model. A space means "times", ^ means "to the power of", and Δ means "change". The words after # say what a letter means.""",
    code(TYPED + "\n\nmine.equations()"),
    """The next cell puts the numbers into your equations.

**Predict:** capital per person is 2.7 in year 0. Is investment larger than depreciation, or smaller?""",
    code("mine.steps()"),
    told(
        "Output per person is 1.39. Islandia invests 40 percent of it, which is 0.557, and depreciation takes away only 0.27. "
        "So net investment is 0.287, and capital per person grows from 2.7 to 2.99 in one year."
    ),
    """## 2. The Solow diagram and the steady state

This is the graph of your equations. The curve is investment, and the straight line is depreciation. The thick bar between them is net investment.

**Predict:** at which capital per person does the economy stop growing?

**Try this:** press **Play**, and watch the thick bar. Then move **k in year 0** above 8, and press **Play** again.""",
    code("mine.plot()"),
    told(
        r"""The two lines cross at $k^* = 8$. There, investment is equal to depreciation, so net investment is zero. This is the **steady state**, with an output per person of $y^* = 2$.

Below the steady state, investment is larger than depreciation, and capital per person grows. Above it, depreciation is larger, and capital per person falls. So the economy converges to the same steady state from both sides."""
    ),
    """Where does consumption come from? The next graph adds the output curve. Consumption is the gap between output and investment.

**Predict:** you raise the investment rate from 0.4 to 0.6. Does consumption per person rise in the steady state?""",
    code('pm.solow().plot("output")'),
    told(
        r"""Output per person rises from 2 to 2.45, but consumption per person falls from 1.2 to 0.98. People now consume a smaller share, 40 percent, of a larger output. Section 6 comes back to this.

This cell used the second form of the library. `pm.solow()` opens the same model in one line, with $\bar{s} = 0.4$, $\bar{d} = 0.1$, and $\bar{A} = 1$. Without `k0`, the economy begins in its steady state."""
    ),
    """## 3. A rise in the investment rate

Islandia is in its steady state. From this year on, people invest 60 percent of their output, and not 40 percent.

**Predict:** does the investment curve shift, or the depreciation line? Does output per person jump at once, or does it rise year by year? Does it grow forever?

**Try this:** press **Next** below the graph, and read each step aloud.""",
    code("pm.solow().change(s=0.6).plot(steps=True)"),
    told(
        r"""The investment curve shifts up. The depreciation line stays where it is, because $\bar{d}$ did not change. At the old steady state, investment is now larger than depreciation, so capital per person begins to grow.

The rest happens year by year. The economy moves along the new investment curve and along the depreciation line, until the two meet again. The new steady state has $k^* = 14.7$ and $y^* = 2.45$."""
    ),
    """The next graph shows only output per person over the years. The dashed line is Islandia without the change.""",
    code('pm.solow().change(s=0.6).plot("transition")'),
    told(
        """In year 0, output per person is still 2, because the economy has the same capital as before. After 10 years it is 2.23, and after 60 years it is 2.44, close to the new steady state. The growth fades: a higher investment rate raises the **level** of output per person, and not its growth in the long run."""
    ),
    """## 4. A rise in the depreciation rate

Now capital wears out faster: 15 percent each year, and not 10 percent. The investment rate is 0.4 again.

**Predict:** which line moves this time? Is the new steady state richer or poorer?""",
    code("pm.solow().change(d=0.15).plot(steps=True)"),
    told(
        r"""The depreciation line rotates up, and the investment curve stays where it is. At the old capital per person, depreciation is larger than investment, so net investment is negative. Capital per person falls year by year, from 8 to 4.35, and output per person falls from 2 to 1.63."""
    ),
    r"""## 5. Productivity or investment?

The steady state has a formula for output per person:

$$y^* = \left(\frac{\bar{s}}{\bar{d}}\right)^{1/2} \bar{A}^{3/2}$$

The exponents are elasticities. A rise of 1 percent in $\bar{s}$ raises $y^*$ by 0.5 percent, and a rise of 1 percent in $\bar{A}$ raises it by 1.5 percent.

**Predict:** which experiment makes Islandia richer in the long run, twice the investment rate or twice the productivity? How large is the difference?""",
    code(
        'islandia = pm.solow()\ninvest = islandia.change(s=0.8, name="Twice the investment")\n'
        'productive = islandia.change(A=2, name="Twice the productivity")\ninvest.compare(productive).plot()'
    ),
    told(
        r"""Both economies begin with the old capital, 8 per person. With twice the productivity, output per person jumps from 2 to 4 at once, and then it keeps growing for some decades. In the steady state, twice the investment rate gives $y^* = 2.83$, which is 41 percent more than before. Twice the productivity gives $y^* = 5.66$, which is 183 percent more.

Productivity works in two ways. It makes the same capital more productive, and the higher output also pays for more investment. The investment rate has only the second effect. For this reason, differences in investment explain a small part of the income gaps between countries."""
    ),
    """Move **A** in the next graph, and trace the change. Productivity shifts the investment curve, because investment is a share of output.""",
    code("pm.solow().change(A=1.5).plot(steps=True)"),
    """## 6. The golden rule

A higher investment rate raises output per person in the steady state, but less of it is left for consumption.

**Your task:** find the investment rate with the highest consumption per person in the steady state. Is Islandia, with 0.4, above it or below it?""",
    code('pm.solow().plot("golden rule")'),
    told(
        r"""Consumption per person is highest at an investment rate of $1/3$. This is the exponent of capital in the production function. With $\bar{s} = 1/3$, consumption is 1.217, and with $\bar{s} = 0.4$ it is 1.2.

Islandia invests a little more than the golden rule. A lower investment rate would raise consumption at once and also in the steady state. An economy below the golden rule has a trade-off: people have to consume less today, so that people in later years can consume more."""
    ),
    """## 7. An earthquake and transition dynamics

An earthquake destroys half of the capital. All parameters stay the same.

**Predict:** does the steady state change? In which year does Islandia grow fastest?""",
    code("pm.solow().change(k0=4).plot(steps=True)"),
    told(
        r"""No line shifts, so the steady state is still $k^* = 8$. Only the position of the economy changes. Output per person falls from 2 to 1.59 at once, and then it comes back year by year: it is 1.80 after 10 years and 1.95 after 30 years. It grows fastest in the first year, by 1.9 percent, because it is farthest below its steady state then."""
    ),
    r"""How fast is this growth? Divide capital accumulation by $k_t$:

$$g_{k,t} = \frac{\Delta k_{t+1}}{k_t} = \bar{d}\left[\left(\frac{k^*}{k_t}\right)^{2/3} - 1\right]$$

The next graph draws this growth rate against capital per person. It shows the **principle of transition dynamics**: the farther an economy is below its steady state, in percent, the faster it grows.

**Predict:** two economies start with the same capital per person, 1. The first one invests 40 percent of its output, and the second one invests 10 percent. Do they grow at the same rate? Run the cell, and move **s**.""",
    code('pm.solow(k0=1).plot("growth")'),
    told(
        r"""With an investment rate of 0.4, capital per person grows by 30 percent in the first year. With an investment rate of 0.1, it does not grow at all, because $k^* = 1$ and the economy is already there.

So a country does not grow fast because it is poor. It grows fast because it is far below its **own** steady state."""
    ),
    r"""## 8. Population growth

Now the population grows at the rate $\bar{n}$. New people need capital too, so capital accumulation has one more term:

$$\Delta k_{t+1} = \bar{s}\,y_t - (\bar{n} + \bar{d})\,k_t$$

For yearly data, this equation is a close approximation: with whole years, the change is a little smaller, by the factor $1/(1 + \bar{n})$. The steady state is exact.

**Predict:** population growth rises from 2 to 3 percent. What happens to output per person, and what happens to total GDP?""",
    code("pm.solow(d=0.08, n=0.02).change(n=0.03).plot(steps=True)"),
    told(
        r"""The line $(\bar{n} + \bar{d})k$ rotates up. Investment is no longer enough to give every new person the old capital, so capital per person falls. In the new steady state, output per person is 1.91, about 5 percent lower than before.

Total GDP grows in the steady state, because the number of people grows. Its growth rate is $\bar{n}$, so it rises from 2 to 3 percent a year. Growth of total GDP is not growth of output per person."""
    ),
    r"""## 9. Does the model fit the data?

**Capital and investment.** In the steady state, the capital-output ratio is $K^*/Y^* = \bar{s}/\bar{d}$. So countries that invest more should have more capital for each unit of output. Each point is a country, and the line is the model.

**Try this:** move **d** until the line goes through the middle of the points. This capital was calculated with a depreciation rate of 5 percent for every country. Is your d also 0.05? Then choose a country in the list.""",
    code('pm.solow().plot("capital output", country="South Korea")'),
    told(
        """Countries with a higher investment rate have a higher capital-output ratio, as the model predicts. The line goes through the middle of the points at $\\bar{d} = 0.08$, and not at 0.05. The reason is growth. When GDP grows at the rate $g$, capital has to grow at the same rate, and the ratio settles at $\\bar{s}/(\\bar{d} + g)$. So the d of this graph is depreciation plus the growth rate of GDP.

The points do not lie on one line. Depreciation is not the reason, because it is the same number for every country here. But growth differs between countries, and many countries are not in their steady state.

Be careful with one point: this estimate of capital comes from the same investment data, so the graph is not an independent test of the model."""
    ),
    """**The steady state of a real country.** With `country=`, the data set two numbers of the model: the investment rate and the growth rate of the population, as averages since 1990. No data measure productivity here, so it stays at 1 for every country. Each point of the graph is a country, with the prediction of the model on the horizontal axis and the income in the data on the vertical axis.

**Predict:** on the dotted line, the model is right. Is Bolivia on the line, above it, or below it?""",
    code('bolivia = pm.solow(country="Bolivia")\nbolivia.plot("data")'),
    told(
        say(
            """Far below it. From its investment and its population growth alone, the model predicts a much higher income than the data show. The same is true for almost all poor countries. The model gives every country the same productivity, so the distance from the line is what productivity has to explain.

Move **d**: another depreciation rate does not close the gap."""
        )
    ),
    """**Where does each number come from?** This command says which numbers come from the data and which ones stay from the book. Look at it before you interpret a result.""",
    code("bolivia.sources()"),
    told(
        say(
            """The investment rate of ⟦100 * pm.solow(country='Bolivia')['s'] : 0⟧ percent and the population growth of ⟦100 * pm.solow(country='Bolivia')['n'] : 1⟧ percent are from the data. Depreciation and productivity are from the book. The first capital stock follows from the other numbers, because the economy starts in its steady state."""
        )
    ),
    """**Investment in three countries.** In 1960, the GDP per person of the Philippines was higher than that of South Korea. The next graph shows the share of GDP that three countries invested.

**Predict:** what does a rising investment rate do to the steady state of a country, and to its growth?""",
    code('pm.solow().plot("investment")'),
    told(
        """Since 1990, South Korea has invested 37 percent of its GDP on average, the United States 24 percent, and the Philippines 18 percent. In the model, a rise in the investment rate moves the steady state up, so an economy that raises it is far below its new steady state, and it grows fast. This fits the experience of South Korea.

Investment is only one part of the story. In the model, twice the investment rate gives 1.41 times the output per person, so productivity has to explain most of a large gap."""
    ),
    """**Do poor countries catch up?** The orange points are the 24 countries that joined the OECD by 1973, and the gray points are the other countries. Some of them are members today. The horizontal axis shows GDP per person in the first year, and the vertical axis shows growth since then.

**Predict:** did the poorer countries grow faster? Look at the orange points first, and then at all points.""",
    code('pm.solow().plot("convergence", country="Bolivia")'),
    told(
        """Among the 24 early members of the OECD, the poorer countries grew faster. A country with half the GDP per person of another one grew 0.7 percentage points faster each year. Among all 110 countries, this difference is only 0.1 percentage points.

The model gives a reason. Economies converge to their own steady states. The early members of the OECD are similar, so their steady states are close to each other. In the world, investment rates and productivity differ a lot, so a poor country can already be near its own steady state.

Be careful with the first group. Countries joined the OECD because they were rich already, or because they grew fast. So this group was not chosen by chance, and a part of the pattern comes from the choice of the countries."""
    ),
    """## 10. The same results in plain Python

You can skip this part. It shows that the library hides nothing. This command writes the Python program of your model:""",
    code("mine.python(years=60)"),
    """The heart of the program is a loop. Each year, it adds investment to capital and takes depreciation away:""",
    code(
        "s, d, A, k = 0.4, 0.1, 1, 2.7\n\nfor year in range(60):\n    y = A * k ** (1 / 3)       # output per person\n"
        '    k = k + s * y - d * k      # capital per person in the next year\n\nprint("Capital per person after 60 years:", round(k, 2))\n'
        'print("Steady state:", round((s * A / d) ** (3 / 2), 2))'
    ),
    """All three ways give the same number:""",
    code(
        "pm.table(\n    {\n"
        '        "your equations": mine.simulate(years=60).data["k"].iloc[-1],\n'
        '        "one line": pm.solow(k0=2.7).simulate(years=60).data["k"].iloc[-1],\n'
        '        "plain Python": k,\n    },\n    title="Capital per person after 60 years",\n    decimals=4,\n)'
    ),
    r"""## 11. Your turn

1. **The same steady state.** Find another pair of $\bar{s}$ and $\bar{d}$ with $k^* = 8$. Use `pm.solow(s=..., d=...).plot()`, and explain why many pairs work.
2. **Two shocks.** An earthquake destroys half of the capital, and people answer with an investment rate of 0.6. Predict the path of output per person first. Then run `pm.solow().change(k0=4, s=0.6).plot("transition")`.
3. **A temporary rise.** The investment rate is 0.6 for one year only. Is the steady state different? Use `pm.solow().simulate(years=30, s={1: 0.6}).plot("k")`.
4. **More powerful capital.** Replace the production function with `y = A k^(1/2)`, and the steady state with `k* = (s A / d)^2`, in your equations of Section 1. How large is $k^*$ now?
5. **A new case.** Two countries have the same investment rate and the same depreciation rate, but the first one has twice the productivity. How many times richer is it in the steady state?
6. **Your own country.** Run `pm.solow(country="...").plot("data")` with your country, and then `.sources()`. What would the investment rate of South Korea change? Use `.change(s=...)`, and find its value with `pm.solow(country="South Korea").sources()`. `pm.data("country list")` has the names of all countries.""",
    "<details>\n<summary><b>Answers</b></summary>\n\n"
    r"""1. Every pair with $\bar{s}/\bar{d} = 4$ works, such as 0.2 and 0.05, because $k^* = (\bar{s}\bar{A}/\bar{d})^{3/2}$ depends only on the ratio.
2. Output per person falls to 1.59 at once. Then it grows to the higher steady state of 2.45, and not back to 2.
3. No. Capital per person rises above 8 for some time, and then the economy converges back to $k^* = 8$.
4. $k^* = (0.4/0.1)^2 = 16$, and $y^* = 4$. With an exponent of $1/2$, the diminishing returns are weaker.
5. It is $2^{3/2} = 2.83$ times richer: twice from the direct effect of productivity, and 1.41 times more from the additional capital.
6. There is no single answer. A higher investment rate raises the steady state, but by less than most students expect: twice the rate gives 1.41 times the output per person. For a poor country, this closes only a small part of the gap. The rest is productivity."""
    + "\n\n</details>",
    """## Sources

- The model and its notation follow Chapter 5 of *Intermediate Macroeconomics: An Interactive Data Science Approach* by Carlos Mendez (CC BY-NC 4.0). The chapter follows the structure of C. I. Jones, *Macroeconomics*, 6th edition (2024).
- The original model: R. M. Solow, "A Contribution to the Theory of Economic Growth", Quarterly Journal of Economics 70, 1956.
- The data: Penn World Table 11.0 (R. C. Feenstra, R. Inklaar, and M. P. Timmer, "The Next Generation of the Penn World Table", American Economic Review 105, 2015), CC BY 4.0. The capital stock is an estimate of the book, with a depreciation rate of 5 percent.""",
]


def rows_of(one: chapters.Lesson) -> list:
    """The notebook of a chapter: the parts of its lesson, the same in plain Python, tasks, and sources."""
    number = one.number.removeprefix("Chapter ").removeprefix("Appendix ")
    rows = [
        f"# {one.title}\n\n{badge(one.name)}\n\n*A companion to {one.number} of the book [Intermediate Macroeconomics: An Interactive Data Science Approach]({one.book}), by Carlos Mendez.*"
        f"\n\n{one.intro}\n\n{HOW}",
        code(INSTALL),
        AGAIN,
    ]
    section = 0
    for head, words, source, answer in one.parts:
        if head:
            section += 1
            words = f"## {section}. {head}\n\n{words}"
        rows += [words, code(source), told(answer)]
    words, source = one.plain
    rows += [f"## {section + 1}. The same results in plain Python\n\nYou can skip this part. It shows that the library hides nothing. {words}", code(source)]
    tasks = "\n".join(f"{k}. {task}" for k, (task, _) in enumerate(one.tasks, 1))
    answers = "\n".join(f"{k}. {answer}" for k, (_, answer) in enumerate(one.tasks, 1))
    book = f"- The model and its notation follow {one.number} of *Intermediate Macroeconomics: An Interactive Data Science Approach* by Carlos Mendez (CC BY-NC 4.0)."
    if number.isdigit():
        book += " The chapter follows the structure of C. I. Jones, *Macroeconomics*, 6th edition (2024)."
    return [
        *rows,
        f"## {section + 2}. Your turn\n\n{tasks}",
        f"<details>\n<summary><b>Answers</b></summary>\n\n{answers}\n\n</details>",
        "## Sources\n\n" + "\n".join([book, *(f"- {i}" for i in one.sources)]),
    ]


NUMBERS = {name.split("-")[0].removeprefix("ch0").removeprefix("ch").removeprefix("app"): name for name in (SOLOW_NAME, *(one.name for one in chapters.LESSONS))}  # "5" or "D"


def linked(words: list[str]) -> str:
    return words[0] if len(words) == 1 else ", ".join(words[:-1]) + (", and " if len(words) > 2 else " and ") + words[-1]


def chapter_links(one: lessons.Story) -> str:
    """The chapters of the book behind a lesson, as links to the book."""
    return linked([f"[{'Chapter' if n.isdigit() else 'Appendix'} {n}]({BOOK}/notebooks/{NUMBERS[n]}.html)" for n in one.chapters])


FIRST = (
    "This is a **notebook**: a page with text and with gray boxes, which are called cells. Each cell holds a short program in "
    "the language Python. Google may say that it did not write this notebook. Choose **Run anyway**."
)


def lesson_rows(one: lessons.Story) -> list:
    """The notebook of a lesson: the story first, then the equations, what you found, and a new case."""
    first = f"\n\n{FIRST}" if one.name == "start-here" else ""
    rows = [
        f"# {one.title}\n\n{badge('lessons/' + one.name)}\n\n*A lesson for {chapter_links(one)} of the book [Intermediate Macroeconomics: An Interactive Data Science Approach]({BOOK}/), by Carlos Mendez.*"
        f"\n\n{one.intro}{first}\n\n{HOW}",
        code(INSTALL),
        AGAIN,
    ]
    for i, (head, words, source, answer) in enumerate(one.parts, 1):
        rows += [f"## {i}. {head}\n\n{words}", code(source), told(say(answer))]
    number = len(one.parts) + 1
    words, models = one.equations
    rows += [f"## {number}. The equations behind the graphs\n\n{words}", *(code(f"{m}.equations()") for m in models)]
    rows += [
        f"## {number + 1}. What you found\n\n" + "\n".join(f"- {i}" for i in one.found),
        f"## {number + 2}. Explain a new case\n\n{one.case[0]}\n\nWrite down your explanation first. Then compare it with this one.",
        told(one.case[1]).replace("What happened?", "One possible answer"),
        f"**Where to go next:** {chapter_links(one)} of the book hold{'s' if len(one.chapters) == 1 else ''} the full models, and the [chapter notebooks](https://quarcs-lab.github.io/pymacro102/chapters/) let you type them yourself.",
    ]
    if one.sources:
        rows.append("## Sources\n\n" + "\n".join(f"- {i}" for i in one.sources))
    return rows


LESSONS = {one.name: lesson_rows(one) for one in lessons.STORIES}
NOTEBOOKS = dict(sorted({SOLOW_NAME: SOLOW, **{one.name: rows_of(one) for one in chapters.LESSONS}}.items(), key=lambda n: (n[0][:3] == "app", n[0])))


def build(rows: list) -> nbformat.NotebookNode:
    cells = [new_markdown_cell(c) if isinstance(c, str) else new_code_cell(c[1]) for c in rows]
    for i, cell in enumerate(cells):
        cell["id"] = f"cell-{i:02d}"
    book = new_notebook(cells=cells)
    book.metadata = {
        "kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
        "language_info": {"name": "python"},
    }
    return book


def run(rows: list, folder: str | None = None) -> None:
    """Run a notebook as a student does, with the code of this folder in the place of the published one."""
    test = build(rows)
    for cell in test.cells:
        if cell.source == INSTALL:
            cell.source = "import pymacro102 as pm"
    where = {"metadata": {"path": folder}} if folder else {}
    NotebookClient(test, timeout=120, kernel_name="python3", resources=where).execute()


def main() -> None:
    check = "--check" in sys.argv
    if not check:
        edition.check()
    (FOLDER / "lessons").mkdir(parents=True, exist_ok=True)
    everything = NOTEBOOKS | {f"lessons/{name}": rows for name, rows in LESSONS.items()}
    with ThreadPoolExecutor(4) as pool:  # each notebook has a computer program of its own
        list(pool.map(run, everything.values()))
    for name, rows in everything.items():
        file, text = FOLDER / f"{name}.ipynb", nbformat.writes(build(rows)) + "\n"
        if not check:
            file.write_text(text, encoding="utf-8")
        elif not file.exists() or file.read_text(encoding="utf-8") != text:
            sys.exit(f"Run tools/build_notebook.py, because {file.name} is old.")
        print(name, "runs without an error,", len(rows), "cells")


if __name__ == "__main__":
    main()
