"""Tests the website after `quarto render docs`.

    uv run python tools/check_site.py

Is every model, function, named graph, lesson, and chapter there? Does every link lead somewhere? Does an answer stay closed?
"""

import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))

from build_notebook import LESSONS as LESSON_NOTEBOOKS
from build_notebook import NOTEBOOKS, NUMBERS
from build_site import COMMANDS, TOOLS, functions, slug
from facts_pages import FACTS
from facts_site import HOMES, PICTURES
from figures import MORE, figures
from lessons import GROUPS, LESSONS
from site_content import CHAPTERS, COLAB, MODELS, SITE
from studies import STUDIES
from true_data import TRUE_DATA

import pymacro102 as pm

ROOT = Path(__file__).resolve().parents[1]
DOCS, SITE_FOLDER = ROOT / "docs", ROOT / "docs" / "_site"


class Page(HTMLParser):
    def __init__(self, text: str):
        super().__init__()
        self.links: list[str] = []
        self.names: set[str] = set()
        self.answers = self.graphs = 0
        self.feed(text)

    def handle_starttag(self, tag: str, attrs: list) -> None:
        a = dict(attrs)
        if a.get("id"):
            self.names.add(a["id"])
        self.links += [a[k] for k in ("href", "src") if a.get(k)]
        self.answers += tag == "details" and "pm-answer" in (a.get("class") or "")
        self.graphs += tag == "iframe" and "pm-graph" in (a.get("class") or "")


def graph_names(model: object) -> list[str]:
    try:
        model.plot("no such graph")
    except ValueError as problem:
        return str(problem).split("You can draw: ")[1].rstrip(".").split(", ")
    raise AssertionError("A wrong name should give a list of the graphs.")


def everything_is_there() -> list[str]:
    bad = []
    listed = [m for c in CHAPTERS for m in c.models]
    if sorted(listed + list(STUDIES) + TOOLS + ["learn", "facts"]) != sorted(pm.__all__) or sorted(listed) != sorted(MODELS):
        bad.append("The chapters do not hold every function of the library exactly once.")
    chapters = [c.notebook for c in CHAPTERS]
    files = [f.stem for f in (ROOT / "notebooks").glob("*.ipynb")]
    if sorted(chapters) != sorted(files) or sorted(chapters) != sorted(NOTEBOOKS):
        bad.append("The chapters do not hold every notebook exactly once.")
    if sorted(x for g in GROUPS for x in g.lessons) != sorted(LESSONS) or sorted(LESSONS) != sorted(f.stem for f in (ROOT / "notebooks/lessons").glob("*.ipynb")):
        bad.append("The groups do not hold every lesson exactly once, or a lesson has no notebook.")
    bad += [f"No lesson uses pm.{m}()" for m in MODELS if not any(m in one.models for one in LESSONS.values())]
    for name, one in LESSONS.items():
        code = "\n".join(source for _, _, source, _ in one.parts)
        bad += [f"lessons/{name}: the code never uses pm.{m}()" for m in one.models if f"pm.{m}(" not in code]
        bad += [f"lessons/{name}: pm.{m}() is not in its list of models" for m in re.findall(r"pm\.(\w+)\(", code) if m in MODELS and m not in one.models]
        homes = {next(c.number.split()[1] for c in CHAPTERS if m in c.models) for m in one.models}
        bad += [f"lessons/{name}: chapter {n} is missing in its list" for n in homes - set(one.chapters)]
        bad += [f"lessons/{name}: there is no chapter {n}" for n in one.chapters if n not in NUMBERS]
    for name, page in MODELS.items():
        code = "\n".join(source for _, _, source in page.graphs + page.real + (TRUE_DATA[name].graphs if name in TRUE_DATA else []))
        made = [getattr(pm, name)()]
        if country := re.search(rf'pm\.{name}\(country="([^"]+)"', code):
            made.append(getattr(pm, name)(country=country[1]))
        for model in made:
            main, *others = graph_names(model)
            bad += [f'models/{name}: the graph "{g}" is missing' for g in others if f'plot("{g}"' not in code]
            if not re.search(r"\.plot\((steps=True)?\)", code) and f'plot("{main}"' not in code:
                bad.append(f"models/{name}: the main graph is missing")
    return bad


def pages_are_good() -> list[str]:
    bad = []
    pages = {f: Page(f.read_text(encoding="utf-8")) for f in SITE_FOLDER.rglob("*.html") if "site_libs" not in f.parts}
    wanted = [f"lessons/{x}" for x in LESSONS] + ["lessons/index", "teachers"]
    wanted += [f"chapters/{c.notebook}" for c in CHAPTERS] + [f"models/{x}" for x in [*MODELS, *STUDIES]]
    alone = [slug(x) for x in functions()] + [f"command-{x}" for x in COMMANDS]
    wanted += [f"reference/{x}" for x in alone]
    wanted += [f"facts/{x}" for x in FACTS] + ["facts/index", "facts/gallery", "choose-data"]
    wanted += ["index", "data", "models-with-data", "equations", "graphs-and-tables", "use-with-llms", "changelog", "reference/commands"]
    bad += [f"The page {w} is missing." for w in wanted if SITE_FOLDER / f"{w}.html" not in pages]
    for name in alone:  # each function has a notebook of its own, on its page and in the list of all functions
        button = f"{COLAB}/reference/{name}.ipynb"
        for place in (f"reference/{name}", "reference/index"):
            page = pages.get(SITE_FOLDER / f"{place}.html")
            if page and button not in page.links:
                bad.append(f"{place} has no button for the notebook of {name}")
    if set(FACTS) != set(pm.facts.__all__):
        bad.append("A function of pm.facts has no page.")
    for name in FACTS:
        button = f"{COLAB}/reference/facts-{name}.ipynb"
        bad += [f"{place} has no button for the notebook of facts-{name}" for place in (f"facts/{name}", "reference/index") if (page := pages.get(SITE_FOLDER / f"{place}.html")) and button not in page.links]
    if gallery := pages.get(SITE_FOLDER / "facts/gallery.html"):
        bad += [f"The gallery has no Figure {f.number}" for f in figures() if f"figure-{f.number.replace('.', '-').lower()}" not in gallery.names]
        bad += [f"The gallery has no notebook for {h.said}" for h in HOMES if f"{COLAB}/{h.notebook}.ipynb" not in gallery.links]
        if sum(PICTURES in i for i in gallery.links) != len(figures()) + sum(map(len, MORE.values())):
            bad.append("The gallery has another number of pictures than of figures.")
    count = 0
    for file, page in pages.items():
        short = file.relative_to(SITE_FOLDER)
        text = file.read_text(encoding="utf-8")
        bad += [f"{short} holds {w}" for w in ("/Users/", "/home/runner", "http://localhost") if w in text]
        if short.parts[0] == "graphs":
            continue
        for link in page.links:
            if link.startswith(COLAB):
                if not (ROOT / "notebooks" / link.removeprefix(COLAB + "/")).exists():
                    bad.append(f"{short}: no notebook for {link}")
                continue
            if link.startswith(SITE):
                link = "/" + link.removeprefix(SITE).lstrip("/")
            parts = urlsplit(link)
            if parts.scheme or link.startswith("//"):
                continue
            count += 1
            path = unquote(parts.path)
            goal = SITE_FOLDER / path.lstrip("/") if path.startswith("/") else file.parent / path if path else file
            goal = goal.resolve()
            goal = goal / "index.html" if goal.is_dir() else goal
            if not goal.exists():
                bad.append(f"{short}: {link} leads nowhere")
            elif parts.fragment and goal in pages and unquote(parts.fragment) not in pages[goal].names:
                bad.append(f"{short}: {link} has no such place")
    for name, rows in [*((f"chapters/{x}", r) for x, r in NOTEBOOKS.items()), *((f"lessons/{x}", r) for x, r in LESSON_NOTEBOOKS.items())]:
        answers = sum(r.count("<details>") for r in rows if isinstance(r, str))
        page = pages.get(SITE_FOLDER / f"{name}.html")
        if page and page.answers != answers:
            bad.append(f"{name} has {page.answers} closed answers and not {answers}")
    graphs = sum(p.graphs for p in pages.values())
    print(f"{len(pages)} files, {count} links inside the site, {graphs} live graphs")
    return bad


def words_are_plain() -> list[str]:
    files = [*DOCS.glob("*.qmd"), *(ROOT / "tools" / f for f in ("site_content.py", "lessons.py"))]
    files = [f for f in files if f.name != "changelog.qmd"]
    return [f"{f.name} has an em dash" for f in files if "—" in f.read_text(encoding="utf-8")]


def code_can_be_copied() -> list[str]:
    """Every code box of every page is correct Python, so a student can copy it."""
    bad, count = [], 0
    for file in DOCS.rglob("*.qmd"):
        for box in re.findall(r"^```python\n(.*?)^```", file.read_text(encoding="utf-8"), re.M | re.S):
            count += 1
            try:
                compile("\n".join(line for line in box.splitlines() if not line.startswith("%")), file.name, "exec")
            except SyntaxError as problem:
                bad.append(f"{file.relative_to(DOCS)}: this code has a mistake ({problem.msg}):\n{box}")
    print(f"{count} code boxes")
    return bad


if __name__ == "__main__":
    problems = everything_is_there() + pages_are_good() + words_are_plain() + code_can_be_copied()
    print("\n".join(problems) or "The website is complete, and every link works.")
    sys.exit(bool(problems))
