"""Writes one notebook for each function and for each command, for the button "Open in Colab" in the reference.

    uv run python tools/build_reference_notebooks.py            write them
    uv run python tools/build_reference_notebooks.py --check    fail when one of them is old
    uv run python tools/build_reference_notebooks.py --run      also run each one, as a student does

A notebook shows one function alone. The words and examples come from reference_content.py, from site_content.py, and from
the help of the function. The notebooks have no output, so they stay small.
"""

import os
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import nbformat

sys.path.insert(0, str(Path(__file__).resolve().parent))

import edition
from build_notebook import FOLDER, INSTALL, badge, build
from build_notebook import run as run_rows
from build_site import COMMANDS, functions, help_of, slug
from facts_pages import FACTS
from facts_site import HOMES, Home, coded, drawn, first_letter, used_by, wide
from figures import MORE
from reference_content import COMMANDS as COMMAND_WORDS
from reference_content import LEARN, OWN, TOOLS, TRY, Guide, Learn
from site_content import BOOK, COLAB, MODELS, SITE
from studies import STUDIES
from true_data import TRUE_DATA

import pymacro102 as pm

HERE, FIGURES = FOLDER / "reference", FOLDER / "figures"
PRESS = (
    "**How to use this notebook:** press the ▶ button at the left of each gray cell, from top to bottom. Then change a number, "
    "and run the cell again."
)
WRITE = f"""**How to write an equation:**

- A space means "times": `A k` is A times k.
- `^` means "to the power of", and the power stands in parentheses: `k^(1/3)`.
- `Δ` means "change from this year to the next one".
- A parameter has a short name in the code: `s` is s̄ in the book.
- `?` is a number that the computer has to find.
- The words after `#` say what a letter means.

[Equations]({SITE}/equations.html) has all the rules."""


def names() -> list[str]:
    """All functions, then the commands that every model has, and then the functions for the data figures."""
    return functions() + [f"command.{c}" for c in COMMANDS] + [f"facts.{n}" for n in FACTS]


def python(source: str) -> tuple[str, str]:
    return ("python", source)


def answer(words: str) -> str:
    return (
        f"<details>\n<summary><b>Tap here for the answer, after you have looked</b></summary>\n\n{words}\n\n</details>"
    )


def top(title: str, name: str, *words: str) -> list:
    return ["\n\n".join([f"# {title}", badge(f"reference/{slug(name)}"), *words, PRESS]), python(INSTALL)]


def every_command() -> str:
    links = ", ".join(f"[`.{c}()`]({COLAB}/reference/command-{c}.ipynb)" for c in COMMANDS)
    return f"{len(COMMANDS)} commands work with every model, and each one has its own notebook: {links}."


def listed(rows: list) -> str:
    return "\n".join(f"- **{letters}**: {words}" for letters, words in rows)


def model_rows(name: str) -> list:
    """A model in one line: the graph, the equations, a change with a question first, all graphs, and all numbers."""
    page, told, one = MODELS[name], help_of(name), TRY[name]
    call = f"pm.{name}({one.start})"
    main = page.graphs[0][2]
    out = top(
        f"pm.{name}(): {page.title[0].lower()}{page.title[1:]}",
        name,
        f"**{page.question}**",
        page.idea,
    )
    out += [
        f"## The graph\n\n{page.graphs[0][1]}"
        + ("" if "sentence above" in page.graphs[0][1] else " The sentence above the graph follows each slider."),
        python(main),
        "## The equations\n\nThe graph comes from these lines.",
        python(f"{call}.equations()"),
        "Here are the same equations with their numbers. Calculate one line on paper, and compare.",
        python(f"{call}.steps()"),
        f"## Change one number\n\n**Predict:** {one.ask}",
    ]
    changed = eval(f"{call}.change({one.change})", {"pm": pm})  # noqa: S307
    if changed.plot().has_steps:
        out += [
            "The graph traces the change from before to after, in small steps. Press **Next** below it.",
            python(f"{call}.change({one.change}).plot(steps=True)"),
        ]
    else:
        out += ["The graph shows before and now.", python(f"{call}.change({one.change}).plot()")]
    out += [answer(one.answer), "The table shows the exact numbers.", python(f"{call}.change({one.change}).table()")]
    seen = {main, f"{call}.change({one.change}).plot()"}
    graphs = [g for g in page.graphs if g[2] not in seen]
    if graphs:
        out.append("## More graphs of this model\n\nEach graph asks another question.")
        for head, words, source in graphs:
            out += [f"### {head}\n\n{words}", python(source)]
    if true := TRUE_DATA.get(name):
        out += [f"## With true data\n\n{true.sets}", python(f"{true.call}\n{true.name}.sources()")]
        for head, words, source in true.graphs:
            out += [f"### {head}\n\n{words}", python(source)]
        if true.own:
            out += [f"### Your own table\n\nWith `data=`, the numbers come from your own table, with one row for each year. The units stand in the comments. {true.own_words}", python(true.own)]
        if true.care:
            out.append(f"**What the data cannot say:** {true.care}\n\n[All about true data]({SITE}/data.html): the countries, the variables, and the sources.")
    if page.real:
        out.append(
            "## Real data\n\nThe same function also opens the data of the book. Where a call names a country, you can put your own one there."
        )
        for head, words, source in page.real:
            out += [f"### {head}\n\n{words}", python(source)]
    out += [
        f"## What stands between the parentheses\n\n{listed(told['numbers'])}\n\n{told['other'] + chr(10) * 2 if told['other'] else ''}**Your turn:** here is the call with its "
        "usual numbers. Change one of them, say what you expect, and run the cell.",
        python(f"pm.{name}({one.written}).plot()"),
        "## Where to go next\n\n"
        + every_command()
        + (
            f" With [`pm.learn.{name}`]({COLAB}/reference/learn-{name}.ipynb), you type the equations yourself."
            if hasattr(pm.learn, name)
            else ""
        )
        + f" [The page of the model]({SITE}/models/{name}.html) shows the figures of the book that you can draw with it.\n\nThe help of the library "
        "says the same in short, and it lists the names of all graphs:",
        python(f"help(pm.{name})"),
    ]
    return out


def typed(name: str, text: str) -> str:
    inside = "\n".join("    " + line for line in text.splitlines())
    return f'pm.{name}("""\n{inside}\n""")'


def learn_rows(name: str) -> list:
    """A model that the student types."""
    plain = name.removeprefix("learn.")
    told = help_of(name)
    one: Learn = LEARN.get(plain, OWN)
    own = plain == "model"
    draw = 'mine.plot(x="k", y=["s y", "d k"])' if own else "mine.plot()"
    question = "Can you write a model of growth yourself?" if own else MODELS[plain].question
    out = top(
        f"pm.{name}(): "
        + ("your own model" if own else f"write {MODELS[plain].title[0].lower()}{MODELS[plain].title[1:]} yourself"),
        name,
        f"**{question}**",
        told["first"]
        + (
            " You can use any letters, and the library makes the sliders from your numbers."
            if own
            else f" You type the equations in normal mathematics, and you get the same graphs as with `pm.{plain}()`."
        ),
    )
    out += [
        WRITE,
        "## Type the model\n\nRead each line before you run the cell. Then type one of the lines again by yourself.",
        python(f"mine = {typed(name, one.text)}\n{draw}"),
        "## See your equations\n\nAs in a book:",
        python("mine.equations()"),
        "And with their numbers:",
        python("mine.steps()"),
    ]
    if own:
        out += [
            "## Many years\n\nA line with Δ gives the model its years. **Predict:** does the growth of output per person fade, as in the Solow model?",
            python('mine.simulate(years=50).plot("y")'),
        ]
    else:
        out += [
            "## Is it right?\n\nThe library compares each line with its own, also with other numbers.",
            python("mine.check()"),
        ]
    after = 'mine.change("' + one.change + '")'
    out += [
        f"## Change a line\n\n**Predict:** {one.ask}",
        python(after + ('.simulate(years=50).plot("y")' if own else ".plot()")),
        answer(one.answer),
    ]
    if one.wrong:
        out.append(
            "## Find the mistake\n\nSomebody wrote one line in another way. Find it, and say what is wrong. Then run the cell."
        )
        if " => " in one.wrong:
            right, wrong = one.wrong.split(" => ")
            out.append(python(typed(name, one.text.replace(right, wrong)) + ".check()"))
        else:
            out.append(python(f'mine.change("{one.wrong}").check()'))
        out.append(answer(one.mistake))
    if one.more:
        head, words, text = one.more
        out += [f"## {head}\n\n{words}", python(typed(name, text) + ".plot()")]
    if own:
        out += [
            "## A number to find\n\nWrite `?` for a number that you do not know. The computer finds it with your equations. Here it is the steady state, where investment is equal to depreciation.",
            python(
                typed(
                    name,
                    "s = 0.4               # investment rate\nd = 0.1               # depreciation rate\nk = ?                 # capital per person in the steady state\n"
                    "s k^(1/3) = d k",
                )
                + ".steps()"
            ),
        ]
    out += [
        "## The same in plain Python\n\nThe library hides nothing. This is the program of your model:",
        python("mine.python()"),
        "## Your turn\n\nGo back to the cell in which you typed the model. Change a number or a line, say what you expect, and "
        "run it again.\n\n"
        + every_command()
        + (
            ""
            if own
            else f" [`pm.{plain}()`]({COLAB}/reference/{plain}.ipynb) opens the same model in one line, and it also shows real "
            "countries."
            if MODELS[plain].real
            else f" [`pm.{plain}()`]({COLAB}/reference/{plain}.ipynb) opens the same model in one line."
        )
        + "\n\nThe help of the library:",
        python(f"help(pm.{name})"),
    ]
    return out


def guide_rows(name: str) -> list:
    """A command of every model, or a function for data, tables, and files."""
    command = name.startswith("command.")
    plain = name.removeprefix("command.")
    guide: Guide = COMMAND_WORDS[plain] if command else TOOLS[plain]
    out = top(f".{plain}()" if command else f"pm.{plain}()", name, guide.words, *(["It works with every model of the library."] if command else []))  # fmt: skip
    for head, words, source in guide.cells:
        out += [f"## {head}\n\n{words}", python(source)]
    if guide.takes:
        out.append(f"## What stands between the parentheses\n\n{listed(guide.takes)}")
    out += [
        "## Good to know\n\n" + "\n".join(f"- {k}" for k in guide.know),
        f"## Your turn\n\n{guide.yours}",
        python("# Write your line here, and run the cell.\n"),
    ]
    more = f"[Graphs and tables]({SITE}/graphs-and-tables.html) explains every argument of `.plot()` and `.table()`."
    shown = f"help(pm.solow().{plain})" if command else f"help(pm.{plain})"
    out += [f"## Where to go next\n\n{every_command() if command else more}\n\nThe help of the library:", python(shown)]
    return out


def study_rows(name: str) -> list:
    """A function for data analysis: its numbers, its graphs, the table of the student, and what the data cannot say."""
    page, told = STUDIES[name], help_of(name)
    out = top(f"pm.{name}(): {page.title[0].lower()}{page.title[1:]}", name, f"**{page.question}**", page.idea)
    out += ["## The main numbers\n\nThe table, and below it the same in sentences.", python(page.call)]
    for head, words, source in page.graphs:
        out += [f"## {head}" + (f"\n\n{words}" if words else ""), python(source)]
    if page.own:
        out += [f"## Your own table\n\n{page.own_words}", python(page.own)]
    out += [
        "## What the data cannot say\n\n" + "\n".join(f"- {one}" for one in page.care),
        f"## What stands between the parentheses\n\n{listed(told['numbers'])}\n\n{told['other']}",
        f"## Your turn\n\n{page.yours}",
        python("# Write your line here, and run the cell.\n"),
        f"## Where to go next\n\n[The page of the function]({SITE}/models/{name}.html) shows the same with live graphs{f', and [Data]({SITE}/data.html) has all sources' if page.from_library else ''}.\n\nThe help of the library:",
        python(f"help(pm.{name})"),
    ]
    return out


SHARED = f"The words for countries, years, and forms are the same in all functions of `pm.facts`: [Countries, years, and forms]({SITE}/choose-data.html) shows them with examples."


def facts_rows(name: str) -> list:
    """A function for a data figure: the figure of the book, other countries and years, the table of the student, and what the data cannot say."""
    plain = name.removeprefix("facts.")
    page, told = FACTS[plain], help_of(name)
    out = top(f"pm.{name}(): {page.title[0].lower()}{page.title[1:]}", name, f"**{page.question}**", page.idea)
    out += ["## The graph\n\nThe text below the graph says what the numbers show.", python(page.call)]
    for head, words, source in page.graphs:
        out += [f"## {head}" + (f"\n\n{words}" if words else ""), python(wide(source))]
    if page.own:
        out += [f"## Your own table\n\n{page.own_words}", python(page.own)]
    out += ["## Where the numbers come from", python(page.call.split(".plot(")[0].split(" = ")[-1] + ".sources()")]
    if found := used_by(plain):
        out.append("## The figures of the book with this function\n\n" + "\n".join(f"- {first_letter(f.shows)} (Figure {f.number} of the current edition): `{f.call}`" for f in found))
    out += [
        "## What the data cannot say\n\n" + "\n".join(f"- {one}" for one in page.care),
        f"## What stands between the parentheses\n\n{listed(told['numbers'])}\n\n{told['notes']}{SHARED}",
        f"## Your turn\n\n{page.yours}",
        python("# Write your line here, and run the cell.\n"),
        f"## Where to go next\n\n[The page of the function]({SITE}/facts/{plain}.html) shows the same with live graphs, and [the gallery]({SITE}/facts/gallery.html) has all data figures of the book.\n\nThe help of the library:",
        python(f"help(pm.{name})"),
    ]
    return out


def figures_rows(home: Home) -> list:
    """The data figures of one chapter of the book, one cell for each."""
    title = f"The data figures of {home.said}"
    out = ["\n\n".join([f"# {title}: {home.title[0].lower()}{home.title[1:]}", badge(home.notebook), f"*A companion to {home.said} of the book [Intermediate Macroeconomics: An Interactive Python Approach]({BOOK}/notebooks/{home.file}.html), by Carlos Mendez.*", "Each cell draws a figure of the book with real data. Then you change the countries or the years, and the question becomes your own.", PRESS]), python(INSTALL)]
    for i, f in enumerate([*home.figures, *MORE.get(home.number, [])], 1):
        differs = f"\n\nNot the same as in the book: {coded(f.differs.rstrip('.'))}." if f.differs else ""
        out += [f"## {i}. {first_letter(f.shows)}\n\n{f'Figure {f.number} of the current edition.' if f.number else 'This figure is not in the book.'}{differs}", python(wide(drawn(f.call)))]
    first = next((f.call for f in home.figures if f.call.startswith("pm.facts.")), "pm.facts.inflation()")
    function = first.split("(")[0]
    out += [
        f"## Your turn\n\nChoose one figure of this page. Write its line again with your own country, or with other years. Say what you expect before you run the cell.\n\n{SHARED}",
        python(f"# For example: {function}(...)\n"),
        f"## Where to go next\n\n[The gallery]({SITE}/facts/gallery.html#{home.place}) shows all data figures of the book. The help says what you can change:",
        python(f"help({function})"),
    ]
    return out


def rows(name: str) -> list:
    if name.startswith("facts."):
        return facts_rows(name)
    if name.startswith("figures."):
        return figures_rows(next(h for h in HOMES if h.place == name.removeprefix("figures.")))
    if name in STUDIES:
        return study_rows(name)
    if name.startswith("learn."):
        return learn_rows(name)
    return model_rows(name) if name in MODELS else guide_rows(name)


def run(name: str) -> str:
    with tempfile.TemporaryDirectory() as folder:
        run_rows(rows(name), folder)
    return name


def main() -> None:
    if "--check" not in sys.argv:
        edition.check()
    HERE.mkdir(exist_ok=True)
    FIGURES.mkdir(exist_ok=True)
    files = {HERE / f"{slug(n)}.ipynb": nbformat.writes(build(rows(n))) + "\n" for n in names()}
    files |= {FOLDER / f"{h.notebook}.ipynb": nbformat.writes(build(figures_rows(h))) + "\n" for h in HOMES}
    if "--check" in sys.argv:
        old = [f.name for f, text in files.items() if not f.exists() or f.read_text(encoding="utf-8") != text]
        old += [f.name for folder in (HERE, FIGURES) for f in folder.glob("*.ipynb") if f not in files]
        if old:
            sys.exit(f"Run tools/build_reference_notebooks.py, because these notebooks are old: {', '.join(old)}")
    else:
        for file, text in files.items():
            file.write_text(text, encoding="utf-8")
    if "--run" in sys.argv:
        with ThreadPoolExecutor(max_workers=min(6, os.cpu_count() or 1)) as pool:
            print(len(list(pool.map(run, [*names(), *(f"figures.{h.place}" for h in HOMES)]))), "notebooks run without an error")
    print(len(files), "notebooks")


if __name__ == "__main__":
    main()
