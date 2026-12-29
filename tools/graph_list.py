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
    "growth": ["pm.growth()"],
    "production": ["pm.production()"],
    "solow": ["pm.solow()"],
    "romer": ["pm.romer()"],
    "solow_romer": ["pm.solow_romer()"],
    "labor_market": ["pm.labor_market()"],
    "bathtub": ["pm.bathtub()"],
    "quantity_theory": ["pm.quantity_theory()"],
    "seigniorage": ["pm.seigniorage()"],
    "fisher": ["pm.fisher()"],
    "okun_law": ["pm.okun_law()"],
    "phillips_curve": ["pm.phillips_curve()"],
    "is_curve": ["pm.is_curve()"],
    "is_mp": ["pm.is_mp()"],
    "as_ad": ["pm.as_ad()"],
    "deflationary_spiral": ["pm.deflationary_spiral()"],
    "dsge": ["pm.dsge()"],
    "consumption": ["pm.consumption()"],
    "investment": ["pm.investment()"],
    "stock_price": ["pm.stock_price()"],
    "government_debt": ["pm.government_debt()", 'pm.government_debt(country="Japan")'],
    "trade": ["pm.trade()"],
    "foreign_debt": ["pm.foreign_debt()"],
    "exchange_rate": ["pm.exchange_rate()"],
    "currency_peg": ["pm.currency_peg()"],
    "open_economy": ["pm.open_economy()"],
    "growth_accounting": ["pm.growth_accounting()"],
    "development_accounting": ["pm.development_accounting()"],
    "convergence": ["pm.convergence()"],
    "augmented_solow": ["pm.augmented_solow()"],
    "institutions": ["pm.institutions()"],
}


STUDIES = {  # the functions for data analysis
    "country_profile": ["pm.country_profile()"],
    "business_cycle": ["pm.business_cycle()"],
    "relationship": ['pm.relationship("human_capital", "gdp_per_person", log="y")', 'pm.relationship("growth", "change of unemployment", country="United States")'],
}
FORMS |= STUDIES


def graphs_of(call: str) -> list[tuple[str, str, bool, bool, str]]:
    """The name, the title, whether it has steps and a guide, and what a student can choose: a country or a year."""
    model, found = eval(call, {"pm": pm}), []  # noqa: S307 (only the calls above)
    for name in model.graphs:
        try:
            graph = model.plot(name)
        except ValueError:  # this form has no letters or no data for it
            continue
        title = html.unescape(re.sub("<[^>]+>", "", graph.title))
        found.append((name, title, graph.has_steps, graph._picture.guide is not None, _named(model, name, graph)))
    return found


def _named(model: object, name: str, graph: object) -> str:
    if name not in model.worlds or not graph._picture.places:
        return ""
    return "year" if "year" in graph._picture.places["label"] else "country"


def written() -> str:
    out = []
    for name, calls in FORMS.items():
        out.append(f"\n### `pm.{name}()` {{#graphs-{name}}}\n")
        for call in calls:
            out.append(f"\n`{call}`\n\n| Name | What it shows | |\n|:---|:---|:---|\n")
            for graph, title, steps, guide, chosen in graphs_of(call):
                more = [w for w, yes in (("steps", steps), ("guide", guide), (chosen, chosen)) if yes]
                out.append(f'| `"{graph}"` | {title} | {", ".join(more)} |\n')
            out.append('\n: {tbl-colwidths="[20,60,20]"}\n')
    return "".join(out) + "\n"


def main() -> None:
    head, rest = PAGE.read_text(encoding="utf-8").split(START)
    PAGE.write_text(head + START + written() + END + rest.split(END)[1], encoding="utf-8")


if __name__ == "__main__":
    main()
