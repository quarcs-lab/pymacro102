"""Writes the list of all graphs into docs/graphs-and-tables.qmd. The names, the titles, and the steps come from the code.

    uv run python tools/graph_list.py
"""

from __future__ import annotations

import html
import re
from pathlib import Path

import pymacro102 as pm

PAGE = Path(__file__).resolve().parents[1] / "docs" / "graphs-and-tables.qmd"
START, END = "<!-- graphs: written by tools/graph_list.py -->\n", "<!-- end of graphs -->"

# Each model, and its forms with other graphs. A graph that needs more letters stands with the form that has them.
FORMS = {
    "solow": ["pm.solow()"],
}


def graphs_of(call: str) -> list[tuple[str, str, bool, bool, bool]]:
    """The name, the title, and whether it has steps, a guide, and a country to choose."""
    model, found = eval(call, {"pm": pm}), []  # noqa: S307 (only the calls above)
    for name in model.graphs:
        try:
            graph = model.plot(name)
        except ValueError:  # this form has no letters or no data for it
            continue
        title = html.unescape(re.sub("<[^>]+>", "", graph.title))
        found.append((name, title, graph.has_steps, graph._picture.guide is not None, _named(model, name)))
    return found


def _named(model: object, name: str) -> bool:
    if name not in model.worlds:
        return False
    try:
        model.plot(name, country="Japan")
    except (ValueError, TypeError):
        return False
    return True


def written() -> str:
    out = []
    for name, calls in FORMS.items():
        out.append(f"\n### `pm.{name}()` {{#graphs-{name}}}\n")
        for call in calls:
            out.append(f"\n`{call}`\n\n| Name | What it shows | |\n|:---|:---|:---|\n")
            for graph, title, steps, guide, country in graphs_of(call):
                more = [w for w, yes in (("steps", steps), ("guide", guide), ("country", country)) if yes]
                out.append(f'| `"{graph}"` | {title} | {", ".join(more)} |\n')
            out.append('\n: {tbl-colwidths="[20,60,20]"}\n')
    return "".join(out) + "\n"


def main() -> None:
    head, rest = PAGE.read_text(encoding="utf-8").split(START)
    PAGE.write_text(head + START + written() + END + rest.split(END)[1], encoding="utf-8")


if __name__ == "__main__":
    main()
