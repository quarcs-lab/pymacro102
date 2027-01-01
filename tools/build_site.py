"""Writes the pages of the website that come from the library: lessons, chapters, models, functions, and live graphs.

    uv run python tools/build_site.py
    uv run python tools/build_pictures.py    the small pictures of the gallery
    quarto render docs

It runs all the code of the pages, so a page always shows what the library does today. An error stops the build. The
generated files are not in git: docs/lessons, docs/chapters, docs/models, docs/facts, docs/reference, docs/graphs, docs/_live, and a few more
(.gitignore lists them).
"""

import ast
import contextlib
import hashlib
import html
import inspect
import io
import json
import os
import re
import shutil
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_llms
import facts_site
import plotly.graph_objects as go
from build_notebook import AGAIN, INSTALL, NOTEBOOKS, NUMBERS, linked
from build_notebook import LESSONS as LESSON_NOTEBOOKS
from facts_pages import FACTS
from lessons import GROUPS, LESSONS
from reference_content import COMMANDS as COMMAND_WORDS
from reference_content import TOOLS as TOOL_WORDS
from site_content import CHAPTERS, COLAB, LIVE, MODELS, PARTS, Chapter
from studies import STUDIES
from true_data import TRUE_DATA
from true_data.glance import GLANCE

import pymacro102 as pm
from pymacro102._live import Graph
from pymacro102._model import Check, Code, Maths, Model

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
GRAPHS = DOCS / "graphs"
FOLDERS = ["lessons", "chapters", "models", "facts", "reference", "graphs", "_live", "_pictures"]
TOOLS = list(TOOL_WORDS)  # data, table, save
COMMANDS = list(COMMAND_WORDS)  # plot, table, predict, and the other commands that every model has
QUARTO_MD = "markdown-superscript-subscript-citations+lists_without_preceding_blankline"


# Run the code of a page ----------------------------------------------------------------------------


def raw(text: str) -> str:
    return f"```{{=html}}\n{text}\n```\n"


def code(text: str, kind: str = "python") -> str:
    return f"```{kind}\n{text.strip()}\n```\n"


def frame(page: str, title: str, height: int, root: str) -> str:
    """A graph becomes a page of its own. A browser loads it only when the reader comes near it."""
    name = hashlib.sha1(page.encode()).hexdigest()[:14]
    (GRAPHS / f"{name}.html").write_text(page, encoding="utf-8")
    return raw(
        f'<div class="pm-sheet"><iframe class="pm-graph" src="{root}graphs/{name}.html" title="{html.escape(title)}" '
        f'loading="lazy" style="height:{height}px"></iframe></div>'
    )


def graph(value: Graph, root: str) -> str:
    height = re.search(r"height:(\d+)px", value._repr_html_()[-200:]).group(1)
    return frame(value.page(), value.title, int(height), root)


def picture(value: go.Figure, root: str) -> str:
    """A normal figure of Plotly, without sliders."""
    height = int(value.layout.height or 450)
    page = value.to_html(
        include_plotlyjs="cdn", div_id="figure", default_height=f"{height}px", config={"responsive": True}
    )
    return frame(page, value.layout.title.text or "Graph", height + 20, root)


def shown(value: object, root: str) -> str:
    """What a notebook would show for the last line of a cell."""
    if value is None:
        return ""
    if isinstance(value, Graph):
        return graph(value, root)
    if isinstance(value, go.Figure):
        return picture(value, root)
    if isinstance(value, Check):
        words = "".join(f"<p>{html.escape(row)}</p>" for row in value.text.splitlines())
        return raw(f'<div class="pm-reading">{words}</div>') + (graph(value._graph, root) if value._graph else "")
    if isinstance(value, Maths):
        return "$$\n" + value._repr_latex_().removeprefix(r"$\displaystyle").removesuffix("$").strip() + "\n$$\n"
    if isinstance(value, Code):
        return "::: {.pm-no-colab}\n" + code(value.text) + ":::\n"
    if hasattr(value, "_repr_html_"):
        return raw(f'<div class="pm-table">{value._repr_html_()}</div>')
    return raw(f'<pre class="pm-printed">{html.escape(repr(value))}</pre>')


LAST: list = [None]  # the last value that a cell has shown


def run(source: str, names: dict, root: str) -> str:
    """Run one cell, and return what it shows."""
    source = "\n".join(line for line in source.splitlines() if not line.startswith("%"))
    tree = ast.parse(source)
    last = ast.Expression(tree.body.pop().value) if tree.body and isinstance(tree.body[-1], ast.Expr) else None
    printed = io.StringIO()
    with contextlib.redirect_stdout(printed):
        exec(compile(tree, "cell", "exec"), names)
        value = LAST[0] = eval(compile(last, "cell", "eval"), names) if last else None
        if value is not None and not hasattr(value, "_repr_html_") and not isinstance(value, (Maths, Code)):
            print(value if isinstance(value, str) else repr(value))
            value = None
    text = printed.getvalue().rstrip()
    words = "" if re.search(r"\S {2,}\S", text) else " pm-printed--words"  # a sentence can go to the next line, and a table cannot
    return (raw(f'<pre class="pm-printed{words}">{html.escape(text)}</pre>') if text else "") + shown(value, root)


def cell(source: str, names: dict, root: str) -> str:
    try:
        return code(source) + "\n" + run(source, names, root) + "\n"
    except Exception as problem:
        raise RuntimeError(f"This code of the website does not run:\n{source}\n{problem}") from problem


# Read the help of a function -----------------------------------------------------------------------


def find(name: str):
    if name.startswith("facts."):
        return getattr(pm.facts, name.removeprefix("facts."))
    return getattr(pm.learn, name.removeprefix("learn.")) if name.startswith("learn.") else getattr(pm, name)


def help_of(name: str) -> dict:
    """The help of a function in parts: the first sentence, examples, numbers, and other words."""
    first, _, rest = inspect.getdoc(find(name)).partition("\n")
    known = set(inspect.signature(find(name)).parameters)  # a sentence such as "Rates are fractions: 0.05 is 5 percent." is no parameter
    examples: list[tuple[str, str]] = []
    if ": pm." in first:
        first, _, start = first.partition(": pm.")
        examples.append(("pm." + start, ""))
    numbers: list[list[str]] = []
    other: list[str] = []
    lines = rest.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("pm.learn.") and line.endswith("('''"):
            end = next(j for j in range(i, len(lines)) if lines[j].startswith("''')"))
            examples.append(("\n".join(lines[i : end + 1]).replace("'''", '"""'), ""))
            i = end
        elif re.match(r"(\w+ = )?pm\.[\w.]+\(", line):  # and not a sentence that has the name of a function
            parts = re.split(r"\s{2,}", line.strip(), maxsplit=1)
            examples.append((parts[0], parts[1] if len(parts) > 1 else ""))
        elif line.startswith("  ") and numbers and lines[i - 1].strip():
            before, more = numbers[-1][1], line.strip()
            stop = "." if before[-1] not in ".,;:?!" and (more[0].isupper() or more[0] == ".") else ""
            numbers[-1][1] = f"{before}{stop} {more}"
        elif (found := re.match(r"([\w, ]+?): (.+)", line)) and {i.strip() for i in found[1].split(",")} <= known:
            numbers.append([found[1], found[2]])
        else:
            other.append(line)
        i += 1
    if first[-1] not in ".?!":
        first += "."
    text = "\n".join(other).strip()
    notes = [p for p in re.split(r"\n\s*\n", text) if any(re.match(r"[\w, ]+?: .", line) for line in p.splitlines())]  # Rates are fractions: 0.05 is 5 percent.
    return {"first": first, "examples": examples, "numbers": numbers, "other": text, "notes": "".join(p + "\n\n" for p in notes)}


def signature(name: str) -> str:
    text = f"pm.{name}" + re.sub(r"(: |-> )'([^']*)'", r"\1\2", str(inspect.signature(find(name))))
    if len(text) < 90:
        return text
    inside, _, back = text.partition("(")[2].rpartition(")")
    parts = re.split(r", (?=\w+:|\w+[,)]|\*)", inside)
    return f"pm.{name}(\n" + "".join(f"    {p},\n" for p in parts) + ")" + back


def numbers_table(numbers: list[list[str]]) -> str:
    if not numbers:
        return ""
    rows = "".join(
        "| " + ", ".join(f"`{n.strip()}`" for n in names.split(",")) + f" | {words.replace('|', chr(92) + '|')} |\n"
        for names, words in numbers
    )
    return "| Parameter | What it means |\n|:---|:---|\n" + rows + '\n: {tbl-colwidths="[25,75]"}\n\n'


# Pieces of pages -----------------------------------------------------------------------------------


def front(title: str, **more: object) -> str:
    if "description" in more:  # for search engines, and not on the page
        more["description-meta"] = more.pop("description")
    rows = {"title": title, "from": QUARTO_MD, **more}
    return "---\n" + "".join(f"{k}: {json.dumps(v, ensure_ascii=False)}\n" for k, v in rows.items()) + "---\n\n"


def button(words: str, address: str, kind: str = "ghost", more: str = "") -> str:
    out = ' target="_blank" rel="noopener"' if address.startswith("http") else ""
    return f"[{words}]({address}){{.pm-btn .pm-btn--{kind} .pm-btn--sm{more}{out}}}"


def colab(notebook: str) -> str:
    return button("Open in Colab", f"{COLAB}/{notebook}.ipynb", "colab", f' data-pm-notebook="{notebook}"')


def chapter_of(name: str) -> Chapter:
    return next(c for c in CHAPTERS if name in c.models)


def chapter_card(c: Chapter, root: str) -> str:
    return f"""::: {{.g-col-12 .g-col-md-6 .pm-card}}
### [{c.number}: {c.title}]({root}chapters/{c.notebook}.qmd)
{c.question}

{c.words}

::: {{.pm-card__links}}
{button("Read", f"{root}chapters/{c.notebook}.qmd")}
{button("Colab", f"{COLAB}/{c.notebook}.ipynb", "colab")}
{button("The chapter in the book", c.book)}
:::
:::
"""


def model_card(name: str, root: str) -> str:
    page = MODELS[name]
    return f"""::: {{.g-col-12 .g-col-md-6 .pm-card}}
### [{page.title}]({root}models/{name}.qmd)
{page.question}

[`pm.{name}()`]{{.pm-call}}
:::
"""


def study_card(name: str, root: str) -> str:
    page = STUDIES[name]
    return f"""::: {{.g-col-12 .g-col-md-6 .pm-card}}
### [{page.title}]({root}models/{name}.qmd)
{page.question}

[`pm.{name}()`]{{.pm-call}}
:::
"""


def lesson_card(name: str, root: str) -> str:
    one = LESSONS[name]
    chip = f"[{one.data}]{{.pm-chip}}" if one.data else ""
    return f"""::: {{.g-col-12 .g-col-md-6 .pm-card}}
### [{one.title}]({root}lessons/{name}.qmd)
{one.card}

::: {{.pm-card__links}}
{button("Read", f"{root}lessons/{name}.qmd")}
{button("Colab", f"{COLAB}/lessons/{name}.ipynb", "colab")}
{chip}
:::
:::
"""


def lessons_with(models: list[str]) -> list[str]:
    """The lessons in which these models appear. A lesson that begins with one of them stands first."""
    found = [x for x, one in LESSONS.items() if set(models) & set(one.models)]
    return sorted(found, key=lambda x: (x == "start-here", LESSONS[x].models[0] not in models))


def chapter_words(one, root: str) -> str:
    """The chapters behind a lesson, as links to the pages of this website."""
    return linked([f"[{'Chapter' if n.isdigit() else 'Appendix'} {n}]({root}chapters/{NUMBERS[n]}.qmd)" for n in one.chapters])


def icon(name: str) -> str:
    return f'`<i class="bi bi-{name} pm-icon" aria-hidden="true"></i>`{{=html}} '


def grid(cards: list[str]) -> str:
    return "::: {.grid .pm-grid}\n" + "\n".join(cards) + ":::\n\n"


# The pages -----------------------------------------------------------------------------------------

NOTE = """::: {.pm-note}
**How to use this page.** Read the question, write down your prediction, and then move a slider. After that, open the box *What happened?*. To change the code, open the notebook in Google Colab. You need nothing on your computer.
:::

"""


def boxes(text: str) -> str:
    """The closed answers of a notebook, as raw parts of the page."""
    text = text.replace("<details>\n<summary>", '<details class="pm-answer"><summary>')
    return re.sub(r'^<details class="pm-answer"><summary>.*?</summary>$|^</details>$', lambda m: raw(m[0]).strip(), text, flags=re.M)


def lesson_page(name: str) -> str:
    one, rows, names = LESSONS[name], LESSON_NOTEBOOKS[name][1:], {}
    links = " ".join(button(f"pm.{m}()", f"../models/{m}.qmd") for m in one.models)
    page = [
        front(one.title, description=one.card),
        f"::: {{.pm-actions}}\n{colab('lessons/' + name)} {links}\n:::\n\n",
        one.intro + "\n\n",
        NOTE,
    ]
    for row in rows:
        if isinstance(row, str):
            if row != AGAIN and not row.startswith("**Where to go next:**"):
                page.append(boxes(row) + "\n\n")
        elif row[1] == INSTALL:
            run(row[1], names, "../")
        else:
            page.append(cell(row[1], names, "../"))
    page.append(f"## Where to go next\n\nThe full models of this lesson are in {chapter_words(one, '../')}. There you type them yourself.\n\n")
    page.append(grid([model_card(m, "../") for m in one.models]))
    return "".join(page)


def chapter_page(name: str) -> str:
    c = next(x for x in CHAPTERS if x.notebook == name)
    rows, names = NOTEBOOKS[name], {}
    title, *parts = rows[0].split("\n\n")
    intro = "\n\n".join(p for p in parts if not p.startswith(("[![Open In Colab]", "**How to use this notebook")))
    links = " ".join(button(f"pm.{m}()", f"../models/{m}.qmd") for m in c.models)
    page = [
        front(title.removeprefix("# "), subtitle=c.question, description=c.words),
        f"::: {{.pm-actions}}\n{colab(name)} {links} {button('The chapter in the book', c.book)}\n:::\n\n",
        intro + "\n\n",
        NOTE,
    ]
    for row in rows[1:]:
        if isinstance(row, str):
            page += [] if row == AGAIN else [boxes(row) + "\n\n"]
        elif row[1] == INSTALL:
            run(row[1], names, "../")
        else:
            page.append(cell(row[1], names, "../"))
    page.append(facts_site.in_chapter(name))
    page.append("## Lessons with these models\n\n" + grid([lesson_card(x, "../") for x in lessons_with(c.models)]))
    return "".join(page)


def example_rows(examples: list[tuple[str, str]]) -> str:
    return "\n".join((f"# {words}\n" if words else "") + text + "\n" for text, words in examples)


def model_page(name: str) -> str:
    page, told = MODELS[name], help_of(name)
    names = {"pm": pm}
    chapter = chapter_of(name)
    out = [
        front(page.title, subtitle=page.question, description=f"{page.question} The model pm.{name}() of pymacro102."),
        f"::: {{.pm-actions}}\n[`pm.{name}()`]{{.pm-call}} {colab('reference/' + name)} "
        f"{button(chapter.number, f'../chapters/{chapter.notebook}.qmd')} {button('Reference', f'../reference/{name}.qmd')}\n:::\n\n",
        page.idea + "\n\n",
    ]
    for i, (head, words, source) in enumerate(page.graphs):
        out.append(f"## {head}\n\n{words}\n\n" + cell(source, names, "../"))
        if i == 0:
            out.append("## The equations\n\n" + run(f"pm.{name}().equations()", names, "../") + "\n")
            out.append(f"`pm.{name}().steps()` shows the same equations with their numbers.\n\n")
    if one := TRUE_DATA.get(name):
        out.append(f"## With true data\n\n{one.sets}\n\n" + cell(f"{one.call}\n{one.name}.sources()", names, "../"))
        out += [f"### {head}\n\n{words}\n\n" + cell(source, names, "../") for head, words, source in one.graphs]
        if one.own:
            out.append("### Your own table\n\nWith `data=`, the numbers come from your own table. It has one row for each year, and the names and the units of the [table of variables](../data.qmd#variables).\n\n" + cell(one.own, names, "../") + f"{one.own_words}\n\n")
        if one.care:
            out.append(f"::: {{.callout-note}}\n## What the data cannot say\n\n{one.care}\n:::\n\n")
        out.append("[All about true data in the library](../data.qmd): the countries, the variables, the sources, and the newest data.\n\n")
    if page.real:
        out.append("## More real data\n\n" if name in TRUE_DATA else "## Data\n\n")
        out += [f"### {head}\n\n{words}\n\n" + cell(source, names, "../") for head, words, source in page.real]
    out.append("## The parameters\n\n" + numbers_table(told["numbers"]) + told["notes"])
    out.append(f"`help(pm.{name})` shows the same list in a notebook.\n\n")
    if hasattr(pm.learn, name):
        learn = help_of("learn." + name)
        start = learn["examples"][0][0]
        out.append(
            "## Write the model yourself\n\n"
            "You can also type the equations in normal mathematics. The numbers and the graphs are the same.\n\n"
            + cell(start, names, "../")
            + f"[All about `pm.learn.{name}`](../reference/learn-{name}.qmd), and [how to write an equation]"
            "(../equations.qmd).\n\n"
        )
    if page.figures:
        rows = "".join(f"- **{figure}**, {words}: `{source}`\n" for figure, words, source in page.figures)
        out.append(f"## The figures of the book\n\nThese commands draw the figures of [{chapter.number}]({chapter.book}) with sliders.\n\n{rows}\n")
    out.append("## The chapter and the lessons with this model\n\n" + grid([chapter_card(chapter, "../"), *(lesson_card(x, "../") for x in lessons_with([name]))]))
    return "".join(out)


def study_page(name: str) -> str:
    """A function for data analysis: it has no equations, no sliders of a model, and no form to type."""
    page, told, names = STUDIES[name], help_of(name), {"pm": pm}
    out = [
        front(page.title, subtitle=page.question, description=f"{page.question} The function pm.{name}() of pymacro102."),
        f"::: {{.pm-actions}}\n[`pm.{name}()`]{{.pm-call}} {colab('reference/' + name)} {button('Reference', f'../reference/{name}.qmd')}\n:::\n\n",
        page.idea + "\n\n",
        "## The main numbers\n\n" + cell(page.call, names, "../"),
    ]
    out += [f"## {head}\n\n{words + chr(10) * 2 if words else ''}" + cell(source, names, "../") for head, words, source in page.graphs]
    if page.own:
        out.append(f"## Your own table\n\n{page.own_words}\n\n" + cell(page.own, names, "../"))
    out.append("::: {.callout-note}\n## What the data cannot say\n\n" + "".join(f"- {one}\n" for one in page.care) + ":::\n\n")
    if page.from_library:
        out.append("[All about true data in the library](../data.qmd): the tables, their sources, and their licenses.\n\n")
    out.append("## What it takes\n\n" + numbers_table(told["numbers"]) + told["notes"] + f"`help(pm.{name})` shows the same list in a notebook. [The names of all its graphs](../graphs-and-tables.qmd#graphs-{name}).\n\n")
    out.append(f"## Your turn\n\n{page.yours}\n\n")
    out.append("## More data analysis\n\n" + grid([study_card(x, "../") for x in STUDIES if x != name]))
    return "".join(out)


def slug(name: str) -> str:
    return name.replace(".", "-")


def reference_page(name: str) -> str:
    told, names = help_of(name), {"pm": pm}
    plain = name.removeprefix("learn.")
    links = [colab("reference/" + slug(name))]
    if name in STUDIES:
        links.append(button("Page with examples", f"../models/{name}.qmd"))
    if plain in MODELS:
        links.append(button("Model page", f"../models/{plain}.qmd"))
        if name.startswith("learn."):
            links.append(button(f"pm.{plain}()", f"{plain}.qmd"))
        elif hasattr(pm.learn, plain):
            links.append(button(f"pm.learn.{plain}()", f"learn-{plain}.qmd"))
    out = [
        front(f"pm.{name}", description=told["first"]),
        told["first"] + "\n\n",
        f"::: {{.pm-actions}}\n{' '.join(links)}\n:::\n\n",
        "```{.python .pm-signature}\n" + signature(name) + "\n```\n\n",
    ]
    if told["numbers"]:
        head = "The parameters it takes" if plain in MODELS else "What it takes"
        out.append(f"## {head}\n\n" + numbers_table(told["numbers"]).replace("| Parameter |", "| Name |"))
    if told["other"]:
        out.append(told["other"] + "\n\n")
    if name in MODELS:
        out.append(
            f"**Its graphs:** `.plot()` draws the main one. [All {len(find(name)().graphs)} graphs of `pm.{name}()`]"
            f"(../graphs-and-tables.qmd#graphs-{name}) have a name. [The {len(COMMANDS)} commands](commands.qmd) work here too.\n\n"
        )
    if name in STUDIES:
        out.append(
            f"**Its commands:** `.plot()`, `.table()`, and `.sources()`. `.data` is a table of pandas, and `.text` has the sentences. [All graphs of `pm.{name}()`]"
            f"(../graphs-and-tables.qmd#graphs-{name}) have a name.\n\n"
        )
    out.append("## Examples\n\n::: {.pm-examples}\n")
    for i, (source, words) in enumerate(told["examples"]):
        text = f"{words[0].upper()}{words[1:]}" if words else ""
        text = text + ":" if text and text[-1] not in ".?!" else text
        result = run(source, names, "../")  # every example has to run, also when the page shows only its code
        keep = i == 0 or name.startswith("learn.") or name in TOOLS
        out.append((text + "\n\n" if text else "") + code(source) + "\n" + (result if keep else "") + "\n")
    out.append(":::\n")
    return "".join(out)


def command_page(name: str) -> str:
    """One command of every model: what it takes, and what it shows."""
    guide, names = COMMAND_WORDS[name], {"pm": pm}
    call = f".{name}" + re.sub(r"(: |-> )'([^']*)'", r"\1\2", str(inspect.signature(getattr(Model, name)))).replace("(self, ", "(").replace("(self)", "()")
    if len(call) > 90:
        inside, _, back = call.partition("(")[2].rpartition(")")
        call = f".{name}(\n" + "".join(f"    {p},\n" for p in re.split(r", (?=\w+:|\*)", inside)) + ")" + back
    links = [colab(f"reference/command-{name}"), button("All commands", "commands.qmd")]
    if name in ("plot", "table"):
        links.append(button("Every argument", f"../graphs-and-tables.qmd#{name}"))
    out = [
        front(f".{name}()", description=f"The command .{name}() of every model in pymacro102, with examples."),
        guide.words + "\n\n",
        f"::: {{.pm-actions}}\n{' '.join(links)}\n:::\n\n",
        "```{.python .pm-signature}\n" + call + "\n```\n\n",
        "It works with every model. In the examples, a model stands before the point.\n\n",
    ]
    if guide.takes:
        rows = "".join(f"| **{letters}** | {words} |\n" for letters, words in guide.takes)
        out.append("## What it takes\n\n| Name | What it means |\n|:---|:---|\n" + rows + '\n: {tbl-colwidths="[25,75]"}\n\n')
    out.append("## Examples\n\n")
    for head, words, source in guide.cells:
        out.append(f"### {head}\n\n{words}\n\n" + cell(source, names, "../"))
    out.append("## Good to know\n\n" + "".join(f"- {k}\n" for k in guide.know))
    return "".join(out)


def commands_page() -> str:
    names = {"pm": pm, "islandia": pm.solow(k0=2.7), "mainland": pm.solow(A=2, k0=2.7, name="Mainland")}
    live = {
        "plot": "islandia.plot()",
        "table": "islandia.table(years=5)",
        "predict": 'islandia.predict(s=0.6, y=3, after="steady state")',
        "change": "islandia.change(s=0.6).plot()",
        "compare": "islandia.compare(mainland).plot()",
        "simulate": "islandia.simulate(s=[0.2, 0.4, 0.6])",
        "steps": "islandia.steps()",
        "equations": "islandia.equations()",
        "check": 'mine = pm.learn.solow("""\n    s = 0.4, d = 0.1, A = 1, k0 = 2.7\n    y = A k^(1/2)\n    Δk = s y - d k\n""")\nmine.check()',
        "python": "islandia.python()",
        "sources": 'pm.solow(country="Bolivia").sources()',
    }
    out = [
        front("The commands of every model", description=f"{len(COMMANDS)} commands that work with every model of pymacro102."),
        "Every model has the same commands. Learn them once, and use them everywhere. [Graphs and tables]"
        "(../graphs-and-tables.qmd) explains every argument of `.plot()` and `.table()`.\n\n",
        command_rows(),
        "This page has one example of each. The examples begin with two economies:\n\n::: {.pm-no-colab}\n",
        code('islandia = pm.solow(k0=2.7)\nmainland = pm.solow(A=2, k0=2.7, name="Mainland")'),
        "\n",
    ]
    for name in COMMANDS:
        first, _, rest = inspect.getdoc(getattr(Model, name)).partition("\n")
        out.append(f"## .{name}()\n\n{first}\n\n")
        out.append(f"{button('More about .' + name + '()', f'command-{name}.qmd')} {to_colab(f'reference/command-{name}')}\n\n")
        if rest.strip():
            out.append(code(rest, "text") + "\n")
        out.append(cell(live[name], names, "../"))
    return "".join(out) + ":::\n"


def to_colab(notebook: str) -> str:
    """A button in a table or a list. Only the button of a page itself is the one that the code boxes use."""
    return button("Open in Colab", f"{COLAB}/{notebook}.ipynb", "colab")


def command_rows() -> str:
    head = "| Command | What it does | Notebook |\n|:---|:---|:---|\n"
    rows = "".join(
        f"| [`.{c}()`](command-{c}.qmd) | {inspect.getdoc(getattr(Model, c)).partition(chr(10))[0]} | {to_colab(f'reference/command-{c}')} |\n"
        for c in COMMANDS
    )
    return head + rows + '\n: {tbl-colwidths="[24,52,24]"}\n\n'


def functions() -> list[str]:
    models = [m for c in CHAPTERS for m in c.models]
    return models + list(STUDIES) + TOOLS + ["learn." + m for m in [*models, "model"] if hasattr(pm.learn, m)]


def glance_list() -> str:
    """Every model with real data under the parts of the book: what the data set, and what the graph "data" shows."""
    out = []
    for name, _, numbers in PARTS:
        rows = []
        for c in CHAPTERS:
            for m in c.models if c.number.split()[1] in numbers else []:
                if m not in GLANCE:
                    continue
                sets, shows = GLANCE[m]
                there, home = "#with-true-data" if m in TRUE_DATA else "", c.number.replace(" ", "\u00a0")
                rows.append(
                    f"::: {{.pm-glance}}\n[**{MODELS[m].title}**](models/{m}.qmd{there}) [`pm.{m}()`]{{.pm-call}}, [{home}](chapters/{c.notebook}.qmd)\n\n"
                    f"- **Numbers from the data:** {sets}.\n- **Graph \"data\":** {shows}.\n:::\n"
                )
        if rows:
            out.append(f"### {name}\n\n" + "\n".join(rows) + "\n")
    return "".join(out)


SHORT = {  # the headings of the list of variables
    "Penn World Table": "Income, capital, and prices",
    "World Bank": "Inflation, money, and the parts of GDP",
    "International Monetary Fund": "The government, unemployment, and the current account",
}


def variables_list() -> str:
    """The variables of the table of countries, under their sources. A list, because a table of six columns is too wide for a phone."""
    table, groups = pm.data("variables"), {}
    for row in table.itertuples():
        owner = next((x for x in SHORT if row.source.startswith(x)), "")
        groups.setdefault(owner, []).append(row)
    out = []
    for owner in [*SHORT, ""]:
        rows = groups[owner]
        source = "" if not owner else re.sub(r", https://\S+$", "", rows[0].source)
        out.append(f"### {SHORT.get(owner, 'Short-run output, interest rates, and other series')}\n\n" + (f"Source: {source}.\n\n" if source else "Each one has its own source.\n\n"))
        for r in rows:
            where = f"{r.countries} countries" if r.countries > 1 else "United States"
            usual, *others = r.source.split("; for ")
            end = "".join(f" For {o}." for o in others) if source else f" Source: {'; for '.join([usual, *others])}."
            out.append(f"- **`{r.variable}`:** {r[2]}. Unit: {r.unit}. {where}, {r.first_year} to {r.last_year}.{end}\n")
        out.append("\n")
    return "".join(out)


def indexes() -> dict[str, str]:
    """The pages that list lessons, chapters, models, and functions."""
    models = [m for c in CHAPTERS for m in c.models]
    lessons = [
        front("Lessons", subtitle=f"{len(LESSONS)} questions about the economy. The graphs come first, and the equations second.", toc=True),
        "Begin with [Start here](start-here.qmd). After that, follow the order of this page, or take the question that interests you. "
        "Each lesson is a page to read and a notebook for Google Colab, and you need no Python to begin.\n\n"
        "A lesson follows one question through several models. A [chapter notebook](../chapters/index.qmd) follows one chapter of the "
        "book, with its equations and its figures. So take the lesson before the chapter, to discover the economics, or after it, to use the models.\n\n",
    ]
    topics = []
    for g in GROUPS:
        lessons.append(f"## {icon(g.icon)}{g.name}\n\n{g.words}\n\n" + grid([lesson_card(x, "../") for x in g.lessons]))
        links = "".join(f"- [{LESSONS[x].title}](lessons/{x}.qmd)\n" for x in g.lessons)
        wide = "" if len(g.lessons) == 1 else " .g-col-md-6"
        topics.append(f"::: {{.g-col-12{wide} .pm-card}}\n### {icon(g.icon)}{g.name}\n{g.words}\n\n{links}:::\n")
    order, n = [], 0
    for g in GROUPS:
        order.append(f"### {g.name}\n\n| Order | Lesson | Models | Chapter |\n|:---:|:---|:---|:---|\n")
        for x in g.lessons:
            n += 1
            used = ", ".join(f"[`{m}`](models/{m}.qmd)" for m in LESSONS[x].models)
            homes = ", ".join(f"[{c}](chapters/{NUMBERS[c]}.qmd)" for c in LESSONS[x].chapters)
            order.append(f"| {n} | [{LESSONS[x].title}](lessons/{x}.qmd) | {used} | {homes} |\n")
        order.append('\n: {tbl-colwidths="[10,38,37,15]"}\n\n')

    def by_part(cards) -> str:
        """The cards of the chapters or of their models, under the parts of the book."""
        out = []
        for name, words, numbers in PARTS:
            mine = [c for c in CHAPTERS if c.number.split()[1] in numbers]
            out.append(f"## {name}\n\n{words}\n\n" + grid([card for c in mine for card in cards(c)]))
        return "".join(out)

    chapters = [
        front("Chapters", subtitle="One notebook for each chapter of the book that has a model.", toc=True),
        "Each chapter is a page to read and a notebook for Google Colab. They follow the order of the book. "
        "Chapters 1, 10, and 21 have no model of their own.\n\n",
        by_part(lambda c: [chapter_card(c, "../")]),
    ]
    pages = [
        front("Models", subtitle="Each model opens with one line of code.", toc=True),
        "All models share the same commands. `.plot()` draws a graph with sliders, `.table()` shows the numbers, and "
        "[more commands](../reference/commands.qmd) let you predict, change, and compare.\n\n"
        "Most models accept a real country, such as `pm.solow(country=\"Bolivia\")`. [Models with real data](../models-with-data.qmd) says what the data do in each of them.\n\n",
        by_part(lambda c: [model_card(m, "../") for m in c.models]),
        "## Data analysis\n\nThese functions have no equations. They show what the data say, for any country, with the same graphs and tables.\n\n" + grid([study_card(x, "../") for x in STUDIES]),
    ]
    widths = '\n: {tbl-colwidths="[26,50,24]"}\n\n'

    def rows(names: list[str]) -> str:
        head = "| Function | What it does | Notebook |\n|:---|:---|:---|\n"
        return head + "".join(f"| [`pm.{n}`]({slug(n)}.qmd) | {help_of(n)['first']} | {to_colab('reference/' + slug(n))} |\n" for n in names) + widths

    reference = [
        front("Reference", subtitle="Every function of the library.", toc=True),
        "`import pymacro102 as pm` loads the library. Each function has a page and a notebook of its own. The notebook shows this "
        "function alone: open it in Google Colab, press the ▶ buttons, and change the numbers.\n\n::: {.pm-index}\n\n",
        "## Simulate: models in one line\n\n",
        rows(models),
        "## Learn: models that you type\n\n",
        rows([n for n in functions() if n.startswith("learn.")]),
        "## Data analysis: what the data say\n\n",
        rows(list(STUDIES)),
        "## Facts: figures with real data\n\nEach function draws one topic, for the countries and the years that you choose. [All of them with their questions](../facts/index.qmd), and [the gallery](../facts/gallery.qmd).\n\n",
        facts_site.rows(sys.modules[__name__]),
        f"## Every model: {len(COMMANDS)} commands\n\nAll models share them, so learn them once. [All of them on one page](commands.qmd).\n\n",
        command_rows(),
        "## Data, tables, and files\n\n",
        rows(TOOLS),
        ":::\n",
    ]
    return {
        "lessons/index.qmd": "".join(lessons),
        "chapters/index.qmd": "".join(chapters),
        "models/index.qmd": "".join(pages),
        "facts/index.qmd": facts_site.index(sys.modules[__name__]),
        "reference/index.qmd": "".join(reference),
        "_live/topics.md": grid(topics),
        "_live/order.md": "".join(order),
        "_live/variables.md": variables_list(),
        "_live/glance.md": glance_list(),
        "_live/studies.md": grid([study_card(x, "") for x in STUDIES]),
    }


def changelog_page() -> str:
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8").partition("\n")[2]
    return front("Changelog", subtitle="What is new in each version.", **{"toc-depth": 2}) + text


def sidebars() -> str:
    """The menus at the left side. JSON is also YAML."""

    def menu(name: str, title: str, first: str, groups: list[tuple[str, list[str]]]) -> dict:
        contents = [{"text": first, "href": f"{name}/index.qmd"}]
        contents += [{"section": s, "contents": [f"{name}/{x}.qmd" for x in pages]} for s, pages in groups]
        return {"id": name, "title": title, "style": "docked", "collapse-level": 2, "contents": contents}

    models = [m for c in CHAPTERS for m in c.models]
    learn = [slug(n) for n in functions() if n.startswith("learn.")]
    bars = [
        menu("lessons", "Lessons", "All lessons", [(g.name, g.lessons) for g in GROUPS]),
        menu("chapters", "Chapters", "All chapters", [(c.number, [c.notebook]) for c in CHAPTERS]),
        menu("models", "Models", "All models", [*((c.number, c.models) for c in CHAPTERS), ("Data analysis", list(STUDIES))]),
        menu("facts", "Figures with real data", "All functions", [("The figures of the book", ["gallery"]), *((topic, names) for topic, names in facts_site.TOPICS.items() if names)]),
        menu(
            "reference",
            "Reference",
            "All functions",
            [
                ("Simulate", models),
                ("Learn", learn),
                ("Data analysis", list(STUDIES)),
                ("Every model", ["commands", *(f"command-{c}" for c in COMMANDS)]),
                ("Data, tables, and files", TOOLS),
            ],
        ),
    ]
    return json.dumps({"website": {"sidebar": bars}}, ensure_ascii=False, indent=1)


def live(name: str) -> str:
    return cell(LIVE[name], {"pm": pm}, "")


def ink(text: str) -> str:
    """The dark theme shows black lines in white. So the word "black" in the words of a page follows the theme too.

    The code of the page, its front matter, and the notebooks keep their "black".
    """
    parts = re.split(r"(\A---\n.*?\n---\n|^```.*?^```$|`[^`\n]+`)", text, flags=re.M | re.S)
    parts[::2] = [re.sub(r"\bblack\b", "[[black]{.pm-ink__word}]{.pm-ink}", words) for words in parts[::2]]
    return "".join(parts)


def write(job: tuple[str, str, str]) -> str:
    """One page. The pages do not depend on each other, so several of them can run at the same time."""
    file, kind, name = job
    makers = {"lesson": lesson_page, "chapter": chapter_page, "model": model_page, "study": study_page, "reference": reference_page, "command": command_page, "live": live}
    makers["commands"] = lambda _: commands_page()
    makers["facts"] = lambda x: facts_site.page(sys.modules[__name__], x)
    makers["gallery"] = lambda _: facts_site.gallery(sys.modules[__name__])
    with tempfile.TemporaryDirectory() as folder, contextlib.chdir(folder):  # pm.save writes files
        text = ink(makers[kind](name))
    (DOCS / file).write_text(text, encoding="utf-8")
    return file


def main() -> None:
    only = [i for i in sys.argv[1:] if not i.startswith("-")]  # only the pages whose names begin so, to look at them: facts/inflation
    for folder in FOLDERS:
        if not only:
            shutil.rmtree(DOCS / folder, ignore_errors=True)
        (DOCS / folder).mkdir(parents=True, exist_ok=True)
    jobs = [(f"lessons/{x}.qmd", "lesson", x) for x in LESSONS]
    jobs += [(f"chapters/{c.notebook}.qmd", "chapter", c.notebook) for c in CHAPTERS]
    jobs += [(f"models/{x}.qmd", "model", x) for x in MODELS]
    jobs += [(f"models/{x}.qmd", "study", x) for x in STUDIES]
    jobs += [(f"reference/{slug(x)}.qmd", "reference", x) for x in functions()]
    jobs += [(f"reference/command-{x}.qmd", "command", x) for x in COMMANDS]
    jobs += [(f"_live/{x}.md", "live", x) for x in LIVE]
    jobs += [("reference/commands.qmd", "commands", ""), ("facts/gallery.qmd", "gallery", "")]
    jobs += [(f"facts/{x}.qmd", "facts", x) for x in FACTS]
    jobs = [j for j in jobs if not only or any(j[0].startswith(i) for i in only)]
    with ProcessPoolExecutor(max_workers=min(6, os.cpu_count() or 1)) as pool:
        done = list(pool.map(write, jobs))
    for file, text in indexes().items():
        (DOCS / file).write_text(text, encoding="utf-8")
    (DOCS / "changelog.qmd").write_text(changelog_page(), encoding="utf-8")
    (DOCS / "_sidebars.yml").write_text(sidebars(), encoding="utf-8")
    build_llms.main()
    graphs = list(GRAPHS.iterdir())
    size = sum(g.stat().st_size for g in graphs) / 1e6
    print(f"{len(done)} pages and parts, {len(graphs)} graphs ({size:.0f} MB)")


if __name__ == "__main__":
    main()
