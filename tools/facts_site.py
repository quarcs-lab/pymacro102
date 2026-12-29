"""The part of the website about `pm.facts`: a page for each function, the list of all of them, and the gallery of the data figures of the book.

tools/build_site.py calls it. A graph with numbers that nobody may copy stands on the website as a picture, and not as a live graph:
tools/build_pictures.py takes these pictures, and the small ones of the gallery.
"""

from __future__ import annotations

import ast
import hashlib
import html
import json
import re
from dataclasses import dataclass
from pathlib import Path

from facts_pages import FACTS, TOPIC
from figures import MORE, Figure, figures
from site_content import BOOK, CHAPTERS, COLAB

import pymacro102 as pm
from pymacro102._live import Graph
from pymacro102._table import Table
from pymacro102.facts import _files

DOCS = Path(__file__).resolve().parents[1] / "docs"
WAITING = DOCS / "_pictures"  # the pages of the graphs that need a picture
PICTURES = "images/figures"
TOPICS = {topic: [n for n in names if n in FACTS] for topic, names in pm.facts.TOPICS.items()}
IDS = {topic: re.sub(r"[^a-z]+", "-", topic.lower()) for topic in TOPICS}
NOT_COPIED = "This is a picture, because the owner of some of these numbers does not allow a copy, or does not say so. Run the code, and you get the live graph. The library then reads the numbers from the website of the book."


@dataclass(frozen=True)
class Home:
    """A chapter of the book with data figures."""

    number: str  # 8, or D
    title: str
    file: str  # the name of its page in the book

    @property
    def said(self) -> str:
        return f"{'Chapter' if self.number.isdigit() else 'Appendix'} {self.number}"

    @property
    def place(self) -> str:
        return self.said.lower().replace(" ", "-")

    @property
    def notebook(self) -> str:
        return f"figures/data-figures-{self.place}"

    @property
    def figures(self) -> list[Figure]:
        return [f for f in figures() if f.number.partition(".")[0] == self.number]


ALONE = (  # the chapters without a model
    Home("1", "Introduction to macroeconomics", "ch01-introduction-to-macroeconomics"),
    Home("10", "The Great Recession and the pandemic", "ch10-the-great-recession-and-the-covid-19-pandemic-a-first-look"),
    Home("21", "Parting thoughts", "ch21-parting-thoughts"),
)
HOMES = sorted([*ALONE, *(Home(c.number.split()[1], c.title, c.notebook) for c in CHAPTERS)], key=lambda h: (not h.number.isdigit(), len(h.number), h.number))
HOMES = [h for h in HOMES if h.figures]


def coded(words: str) -> str:
    """An argument inside a sentence looks like code, so its quotation marks stay straight."""
    return re.sub(r'(?<![`\w])(\w+=(?:"[^"]*"|\d+)?)(?![`\w])', r"`\1`", words)


def first_letter(words: str) -> str:
    return words[0].upper() + words[1:]


def drawn(call: str) -> str:
    """The call with its graph, because a call alone shows a table in some places."""
    return call if ".plot(" in call else f"{call}.plot()"


def used_by(name: str) -> list[Figure]:
    """The figures of the book that this function draws."""
    return [f for f in figures() if re.match(rf"pm\.facts\.{name}\(", f.call)]


def wide(source: str, room: int = 88) -> str:
    """A long call on several lines, so nobody has to move the code box to the side."""
    if len(source) <= room or "\n" in source:
        return source
    before, _, rest = source.partition("(")
    depth, parts, part, inside = 0, [], "", False
    for i, c in enumerate(rest):  # the arguments of the function
        inside ^= c == '"'
        if inside:
            part += c
            continue
        depth += c in "([{"
        depth -= c in ")]}"
        if depth < 0:
            if not part.strip() and not parts:  # nothing stands between the parentheses, so there is nothing to put on lines of its own
                return source
            return f"{before}(\n" + "".join(f"    {p.strip()},\n" for p in [*parts, part]) + rest[i:]
        if c == "," and depth == 0:
            parts.append(part)
            part = ""
        else:
            part += c
    return source


# Pictures ------------------------------------------------------------------------------------------


def waiting(graph: Graph, kind: str) -> str:
    """Put a graph into the list of pictures, and return the address of its picture. The same graph always has the same name."""
    page = graph.page()
    name = f"{kind}-{hashlib.sha1(page.encode()).hexdigest()[:14]}"
    WAITING.mkdir(exist_ok=True)
    (WAITING / f"{name}.html").write_text(page, encoding="utf-8")
    return f"{PICTURES}/{name}.webp"


class Cells:
    """The cells of one page. It knows which of them have numbers that are read from the internet, also when a later cell only uses their name."""

    def __init__(self, site) -> None:
        self.site, self.names, self.online = site, {"pm": pm}, set()

    def __call__(self, source: str) -> str:
        _files.ONLINE.clear()
        tree = ast.parse(source)
        try:
            shown, value = self.site.run(source, self.names, "../"), self.site.LAST[0]
        except Exception as problem:
            raise RuntimeError(f"This code of the website does not run:\n{source}\n{problem}") from problem
        asked = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        if _files.ONLINE or asked & self.online:
            self.online |= {t.id for n in tree.body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)}
            if isinstance(value, Graph):
                shown = picture(value)
            elif isinstance(value, Table) and ".sources()" not in source:
                shown = "::: {.pm-small}\nRun the code to see this table. The owner of some of its numbers does not allow a copy, or does not say so.\n:::\n"
        return self.site.code(wide(source)) + "\n" + shown + "\n"


def picture(value: Graph) -> str:
    alt = html.escape(f"{value.title}. {value._picture.about if hasattr(value._picture, 'about') else ''}".strip())
    return f'```{{=html}}\n<div class="pm-sheet"><img class="pm-graph" src="../{waiting(value, "graph")}" alt="{alt}" loading="lazy"></div>\n```\n\n::: {{.pm-small}}\n{NOT_COPIED}\n:::\n'


# The page of a function ----------------------------------------------------------------------------


def names_of(name: str) -> str:
    """The other graphs and tables of the answer, by their names."""
    answer = eval(FACTS[name].call.split(".plot(")[0].split(" = ")[-1], {"pm": pm})  # noqa: S307
    out = []
    for word, known in (("graph", answer.graphs), ("table", answer.tables)):
        if len(known) > 1:
            command = {"graph": "plot", "table": "table"}[word]
            out.append(f"- **{first_letter(word)}s:** " + ", ".join(f'`.{command}("{i}")`' for i in known) + ". Without a name, you get the first one.\n")
    return "## Its graphs and tables\n\n" + "".join(out) + "\n" if out else ""


def book_figures(name: str) -> str:
    found = used_by(name)
    if not found:
        return ""
    rows = "".join(
        f"- **[Figure {f.number}](gallery.qmd#figure-{f.number.replace('.', '-').lower()}):** {f.shows}.{' ' + coded(first_letter(f.differs.rstrip('.'))) + '.' if f.differs else ''}\n" for f in found
    )
    return f"## Figures of the book\n\nThe numbers of the figures are the ones of the current edition.\n\n{rows}\n"


def page(site, name: str) -> str:
    one, told, cell = FACTS[name], site.help_of(f"facts.{name}"), Cells(site)
    more = [x for x in TOPICS[TOPIC[name]] if x != name]
    return "".join(
        [
            site.front(one.title, subtitle=one.question, description=f"{one.question} The function pm.facts.{name}() of pymacro102."),
            f"::: {{.pm-actions}}\n[`pm.facts.{name}()`]{{.pm-call}} {site.colab('reference/facts-' + name)} {site.button('Gallery of figures', 'gallery.qmd')}\n:::\n\n",
            one.idea + "\n\n",
            "## The graph\n\n" + cell(one.call),
            *(f"## {head}\n\n{words + chr(10) * 2 if words else ''}" + cell(source) for head, words, source in one.graphs),
            f"## Your own table\n\n{one.own_words}\n\n" + cell(one.own) if one.own else "",
            "## Where the numbers come from\n\n" + cell(one.call.split(".plot(")[0].split(" = ")[-1] + ".sources()"),
            "::: {.callout-note}\n## What the data cannot say\n\n" + "".join(f"- {i}\n" for i in one.care) + ":::\n\n",
            "## What stands between the parentheses\n\n```{.python .pm-signature}\n" + site.signature(f"facts.{name}") + "\n```\n\n" + site.numbers_table(told["numbers"]),
            (told["other"] + "\n\n") if told["other"] else "",
            f"[Countries, years, and forms](../choose-data.qmd) explains the words that all functions share. `help(pm.facts.{name})` shows this list in a notebook.\n\n",
            names_of(name),
            book_figures(name),
            f"## Your turn\n\n{one.yours}\n\n",
            f"## More about {TOPIC[name][0].lower()}{TOPIC[name][1:]}\n\n" + site.grid([card(site, x) for x in more]) if more else "",
        ]
    )


def card(site, name: str) -> str:
    one = FACTS[name]
    return f"""::: {{.g-col-12 .g-col-md-6 .pm-card}}
### [{one.title}](../facts/{name}.qmd)
{one.question}

[`pm.facts.{name}()`]{{.pm-call}}
:::
"""


# The lists -----------------------------------------------------------------------------------------


def index(site) -> str:
    n = len(FACTS)
    out = [
        site.front("Figures with real data", subtitle=f"{n} functions, one for each topic. You choose the countries, the years, and the form of the numbers.", toc=True, **{"toc-depth": 2}),
        "Each function of `pm.facts` draws one topic: inflation, investment rates, government debt, and many more. Without an argument, almost every function draws a figure of the book. "
        "With arguments, it draws your countries and your years.\n\n",
        site.code('import pymacro102 as pm\n\npm.facts.inflation().plot()                                   # the figure of the book\npm.facts.inflation(["Bolivia", "Japan"], start=1990).plot()   # your countries and your years'),
        "\n[Countries, years, and forms](../choose-data.qmd) shows how to choose. [The gallery](gallery.qmd) has the data figures of the book, chapter by chapter, with its code.\n\n",
    ]
    for topic, names in TOPICS.items():
        rows = "".join(f"- [**{FACTS[x].title}**]({x}.qmd): {FACTS[x].question} [`pm.facts.{x}()`]{{.pm-call}}\n" for x in names)
        out.append(f"## {topic} {{#{IDS[topic]}}}\n\n::: {{.pm-topics}}\n{rows}:::\n\n")
    return "".join(out)


def gallery_card(site, f: Figure) -> str:
    """A figure of the book: a small picture, the code, and the page with the live graph."""
    source = drawn(f.call)
    try:
        graph = eval(source, {"pm": pm})  # noqa: S307
    except Exception as problem:
        raise RuntimeError(f"Figure {f.number} does not run: {source}\n{problem}") from problem
    name = re.match(r"pm\.(facts\.)?(\w+)\(", source)
    to, words = (f"{name[2]}.qmd", "Live graph and more examples") if name[1] else (f"../models/{name[2]}.qmd", "The model with this graph")
    differs = f"\n**Not the same as in the book:** {coded(first_letter(f.differs.rstrip('.')))}.\n" if f.differs else ""
    place = f.number.replace(".", "-").lower() or name[2].replace("_", "-") + ("-adjusted" if "adjusted" in f.call else "")
    book = f"Figure {f.number} of the book." if f.number else "This figure is not in the book."
    return f"""::: {{.g-col-12 .g-col-lg-6 .pm-card .pm-figure #figure-{place}}}
### [{first_letter(f.shows)}]({to})

```{{=html}}
<a class="pm-figure__picture" href="{to.replace('.qmd', '.html')}" tabindex="-1" aria-hidden="true"><img src="../{waiting(graph, 'small')}" alt="" loading="lazy"></a>
```

{site.code(wide(source, 48))}
{differs}
[{words}]({to}). {book}
:::
"""


def gallery(site) -> str:
    out = [
        site.front("Gallery of data figures", subtitle=f"{len(figures())} figures of the book with real data, and the line of code for each one.", toc=True, **{"toc-depth": 2}),
        "Write `import pymacro102 as pm` once at the top of a notebook. Then copy a line, and you have the figure. Then change the countries or the years. The functions have the names of their topics, so a line stays the same when a figure gets another number. "
        "[Countries, years, and forms](../choose-data.qmd) shows what you can change.\n\n"
        "Two figures of the book are not here: Figures F.9 and G.5 show results of regressions, and not data. Figure F.6 has only its first picture here, because the other two need a regression.\n\n::: {.pm-no-colab}\n\n",
    ]
    chapters = {c.number.split()[1]: c.notebook for c in CHAPTERS}
    for h in HOMES:
        links = [site.to_colab(h.notebook), site.button("In the book", f"{BOOK}/notebooks/{h.file}.html")]
        if h.number in chapters:
            links.insert(1, site.button("The models of this chapter", f"../chapters/{chapters[h.number]}.qmd"))
        out.append(f"## {h.said}: {h.title} {{#{h.place}}}\n\n::: {{.pm-actions}}\n{' '.join(links)}\n:::\n\n" + site.grid([gallery_card(site, f) for f in [*h.figures, *MORE.get(h.number, [])]]))
    return "".join(out) + ":::\n"


def in_chapter(notebook: str) -> str:
    """The lines about the data figures at the end of the page of a chapter."""
    home = next((h for h in HOMES if h.file == notebook), None)
    if home is None:
        return ""
    rows = "".join(f"- {first_letter(f.shows)}: `{f.call}`\n" for f in home.figures)
    return (
        f"## Data figures of this chapter\n\nEach line draws a figure of the book with real data. [The gallery](../facts/gallery.qmd#{home.place}) shows them, and "
        f"[a notebook]({COLAB}/{home.notebook}.ipynb) has them all.\n\n{rows}\n"
    )


def rows(site) -> str:
    """The list for the reference: function, first sentence, and notebook, under each topic."""
    out = []
    for topic, names in TOPICS.items():
        lines = "".join(f"| [`pm.facts.{n}`](../facts/{n}.qmd) | {site.help_of('facts.' + n)['first']} | {site.to_colab('reference/facts-' + n)} |\n" for n in names)
        out.append(f"### {topic}\n\n| Function | What it draws | Notebook |\n|:---|:---|:---|\n{lines}" + '\n: {tbl-colwidths="[34,42,24]"}\n\n')
    return "".join(out)


def as_json() -> str:
    """The calls of the gallery, for the tools and for anybody who wants to use them."""
    return json.dumps([{"figure": f.number, "call": f.call, "shows": f.shows} for f in figures()], ensure_ascii=False, indent=1)
