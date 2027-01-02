"""Writes docs/llms.txt and docs/llms-full.txt, which explain the library to AI assistants.

tools/build_site.py calls it, so there is no need to run it alone.
"""

import inspect
import re
from pathlib import Path

from facts_pages import FACTS
from lessons import GROUPS, LESSONS
from site_content import CHAPTERS, MODELS, REPO, SITE
from studies import STUDIES

import pymacro102 as pm
from pymacro102._model import Model

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"

INSTALL = f"pip install git+{REPO}"
RULES = f"""# pymacro102

> Models of intermediate macroeconomics, in Python: the companion of the book Intermediate Macroeconomics: An Interactive Python Approach
> (Macro 102). Every graph has a slider for each parameter. Library version {pm.__version__}.

Install: {INSTALL}
The library is not on PyPI. Import: import pymacro102 as pm. It needs Python 3.11 or newer.

Every model has two forms with the same numbers and the same graphs:

- Simulate, in one line: pm.solow(k0=2.7).plot()
- Learn, with equations in normal mathematics: pm.learn.solow(\"\"\"s = 0.4, d = 0.1, A = 1, k0 = 2.7
  y = A k^(1/3)
  Δk = s y - d k\"\"\").plot()

Rules:

- Begin with .plot(), a graph with sliders. .table() shows numbers, and .data holds them for pandas.
- Named graphs are words, such as pm.solow().plot("golden rule"). Use only the names in the help of a model.
- .plot() takes graph, x, y, sliders, country, steps, and guide. A name, or x and y, but not both.
- .table() takes letters, years, every, and one letter with several values: .table("y", years=60, every=10).
- Comparative statics are a copy: pm.solow().change(s=0.6).plot() keeps the start in the graph.
- pm.solow().change(s=0.6).plot(steps=True) traces the change in small steps. .steps() is another command: it shows each
  equation with its numbers.
- A Solow economy without k0 starts in its steady state. Other models have a usual start: read their help.
- pm.solow().predict(s=0.6, y=3, after="steady state") shows a prediction beside the answer. "up" and "down"
  compare the economy with the change and without it, in the same year.
- Units differ between models, so read the help first. In most models, rates are fractions: s=0.4 is 40 percent, and n=0.02
  is 2 percent a year. In the short-run models (is_curve, is_mp, phillips_curve, okun_law, as_ad, deflationary_spiral,
  open_economy, money_market, mistaken_recession) and in quantity_theory, seigniorage, fisher, taylor_rule, and growth_accounting, rates are in percent: i=4
  is 4 percent. In government_debt, i and g are fractions, and d and b0 are percent of GDP. Tax rates are always fractions.
  Other shares are fractions too, with three exceptions in percent of GDP: sigma in seigniorage, and d and b0 in
  government_debt. gdp_expenditure and saving_and_investment take amounts in any unit, and with country= percent of GDP.
- Most parameters have no bar in the code: s is s-bar of the book. Seven names keep it, because the short letter means
  something else: r_bar, pi_bar, u_bar, i_bar, g_bar, w_bar, and W_bar. Displayed equations show the bars.
- years= counts the periods of a model: months in bathtub, and quarters in dsge.
- In equations, a space means "times", and AK is one name. Powers need parentheses: k^(1/3).
- A wrong name gives a message that lists the right ones. Read it, and do not guess again.
- country= puts real data into most models: pm.solow(country="Bolivia"). The data set some letters, and the others keep the value of
  the book. .sources() says where each number comes from, and .plot("data") draws the model beside the data.
- Years: start= and end=, or year= in a model of one moment. pm.convergence has period=. A letter that comes from the data cannot
  stand in the same call: write pm.solow(country="Bolivia").change(s=0.3).
- data= takes the table of a user: a dictionary, a DataFrame, or a CSV file, with the names and units of pm.data("variables").
  pm.data("country list") has the names of the countries. pm.data("countries", latest=True) reads newer data from the internet.
- pm.facts has a function for each topic with data, and no model: pm.facts.inflation(["Bolivia", "Japan"], start=1990).plot(). Without
  arguments, it draws the figure of the book. The first argument is a country, a list, a group such as "OECD", "South Asia", or
  "low income", or "all". country= marks one country in a group. start=, end=, and year= choose the years: year=(2003, 2007) is an average, and
  year=[2000, 2020] has two bars. form= is "level", "growth", "log", "index", "relative" (United States = 100), or "change". by= is "region",
  "income", or "decade". Not every function has every argument, so read its help.
- pm.estimates({{"short": a, "long": b}}, "investment").plot() compares a coefficient of fitted regressions (statsmodels, linearmodels, or pyfixest).
  Without a letter, it is the table of the regressions. It does not fit anything itself.
- Do not invent data for a country. Name the source that the graph names. A correlation is not a cause.
- For students: ask for a prediction before you show a result.
"""


def short() -> str:
    out = [RULES, "\n## Models\n"]
    for c in CHAPTERS:
        out += [f"- [pm.{m}]({SITE}/models/{m}.html): {MODELS[m].title}, {c.number}. {MODELS[m].question}" for m in c.models]
    out.append("\n## Data analysis\n\nThese functions have no equations. They have .plot(), .table(), .sources(), .data, and .text, and no .change(), .predict(), or .steps().\n")
    out += [f"- [pm.{x}]({SITE}/models/{x}.html): {one.title}. {one.question}" for x, one in STUDIES.items()]
    out.append("\n## Facts: figures with real data\n\nThey have .plot(), .table(), .change(), .compare(), .sources(), .python(), .data, and .text.\n")
    out += [f"- [pm.facts.{x}]({SITE}/facts/{x}.html): {one.title}. {one.question}" for x, one in FACTS.items()]
    out.append("\n## Lessons\n\nEach one begins with a question. The graphs come first, and the equations second.\n")
    out += [f"- [{LESSONS[x].title}]({SITE}/lessons/{x}.html): {LESSONS[x].card}" for g in GROUPS for x in g.lessons]
    out.append("\n## Chapters\n")
    out += [f"- [{c.number}, {c.title}]({SITE}/chapters/{c.notebook}.html): {c.words}" for c in CHAPTERS]
    out += [
        "\n## Other pages\n",
        f"- [Reference]({SITE}/reference/index.html): every function",
        f"- [Commands]({SITE}/reference/commands.html): .plot(), .table(), .predict(), .change(), and the others",
        f"- [Graphs and tables]({SITE}/graphs-and-tables.html): every argument of .plot() and .table(), and all graphs",
        f"- [How to write an equation]({SITE}/equations.html)",
        f"- [Real data in the models]({SITE}/data.html): countries, years, variables, your own table, sources, and licenses",
        f"- [Models with real data]({SITE}/models-with-data.html): what the data set in each model, and what the graph \"data\" shows",
        f"- [Gallery of data figures]({SITE}/facts/gallery.html): every data figure of the book, by chapter, with the code",
        f"- [Countries, years, and forms]({SITE}/choose-data.html): how to choose the data in pm.facts",
        f"- [Changelog]({SITE}/changelog.html)",
        f"- [The help of every function in one file]({SITE}/llms-full.txt)",
        f"- [Source code]({REPO})",
    ]
    return "\n".join(out) + "\n"


def entry(name: str, thing: object) -> str:
    return f"\n### {name}\n\n{name}{inspect.signature(thing)}\n\n{inspect.getdoc(thing)}\n"


def full() -> str:
    models = [m for c in CHAPTERS for m in c.models]
    out = [short(), "\n## Commands of every model\n"]
    commands = ["plot", "table", "predict", "change", "compare", "simulate", "steps", "equations", "check", "python", "sources"]
    out += [entry(f".{c}", getattr(Model, c)) for c in commands]
    guide = (DOCS / "graphs-and-tables.qmd").read_text(encoding="utf-8").split("---\n", 2)[2]
    guide = re.sub(r"\]\(([\w/-]+)\.qmd", rf"]({SITE}/\1.html", guide)
    out.append("\n## Graphs and tables: the guide\n")
    out.append(re.sub(r"^#", "##", re.sub(r"^: \{tbl.*\}\n|<!--.*-->\n| \{#[\w-]+\}", "", guide, flags=re.M), flags=re.M))
    out.append("\n## Simulate\n")
    out += [entry(f"pm.{m}", getattr(pm, m)) for m in models]
    out.append("\n## Learn\n")
    out += [entry(f"pm.learn.{m}", getattr(pm.learn, m)) for m in [*models, "model"] if hasattr(pm.learn, m)]
    out.append("\n## Data analysis\n")
    out += [entry(f"pm.{x}", getattr(pm, x)) for x in STUDIES]
    out.append("\n## Facts: figures with real data\n")
    out += [entry(f"pm.facts.{x}", getattr(pm.facts, x)) for x in FACTS]
    out.append("\n## Data, tables, and files\n")
    out += [entry(f"pm.{m}", getattr(pm, m)) for m in ["data", "table", "save"]]
    tables = pm.data()
    out.append("\nThe tables of pm.data():\n")
    out += [f"- {name}: {words}" for name, words in tables[tables.columns[0]].items()]
    return "\n".join(out) + "\n"


def main() -> None:
    (DOCS / "llms.txt").write_text(short(), encoding="utf-8")
    (DOCS / "llms-full.txt").write_text(full(), encoding="utf-8")
