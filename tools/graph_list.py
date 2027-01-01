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
    "gdp_expenditure": ["pm.gdp_expenditure()"],
    "growth": ["pm.growth()", 'pm.growth(country="Japan")'],
    "production": ["pm.production()"],
    "solow": ["pm.solow()"],
    "fixed_cost": ["pm.fixed_cost()"],
    "romer": ["pm.romer()"],
    "solow_romer": ["pm.solow_romer()", 'pm.solow_romer(country="Bolivia")'],
    "labor_market": ["pm.labor_market()"],
    "bathtub": ["pm.bathtub()", 'pm.bathtub(country="Japan")'],
    "quantity_theory": ["pm.quantity_theory()", 'pm.quantity_theory(country="Japan")'],
    "seigniorage": ["pm.seigniorage()", 'pm.seigniorage(country="Japan")'],
    "fisher": ["pm.fisher()", 'pm.fisher(country="Japan")'],
    "okun_law": ["pm.okun_law()", 'pm.okun_law(country="Japan")'],
    "phillips_curve": ["pm.phillips_curve()", 'pm.phillips_curve(country="Japan")'],
    "is_curve": ["pm.is_curve()"],
    "life_cycle": ["pm.life_cycle()"],
    "is_mp": ["pm.is_mp()", 'pm.is_mp(country="United States", year=2007)'],
    "money_market": ["pm.money_market()"],
    "mistaken_recession": ["pm.mistaken_recession()"],
    "as_ad": ["pm.as_ad()", 'pm.as_ad(country="United States", start=1979, end=1986)'],
    "taylor_rule": ["pm.taylor_rule()"],
    "deflationary_spiral": ["pm.deflationary_spiral()", 'pm.deflationary_spiral(country="Japan", start=1998, end=2003)'],
    "dsge": ["pm.dsge()", 'pm.dsge(country="United States", year=2009)'],
    "consumption": ["pm.consumption()"],
    "investment": ["pm.investment()", 'pm.investment(country="Japan")'],
    "stock_price": ["pm.stock_price()", 'pm.stock_price(country="Japan")'],
    "government_debt": ["pm.government_debt()", 'pm.government_debt(country="Japan")'],
    "trade": ["pm.trade()"],
    "saving_and_investment": ["pm.saving_and_investment()"],
    "foreign_debt": ["pm.foreign_debt()", 'pm.foreign_debt(country="United States")'],
    "exchange_rate": ["pm.exchange_rate()", 'pm.exchange_rate(country="Japan")'],
    "purchasing_power": ["pm.purchasing_power()"],
    "currency_peg": ["pm.currency_peg()", 'pm.currency_peg(country="Bolivia", start=2012)'],
    "open_economy": ["pm.open_economy()", 'pm.open_economy(country="Japan", start=1981, end=1986)'],
    "growth_accounting": ["pm.growth_accounting()"],
    "development_accounting": ["pm.development_accounting()"],
    "convergence": ["pm.convergence()"],
    "augmented_solow": ["pm.augmented_solow()"],
    "institutions": ["pm.institutions()"],
    "balance_of_payments": ["pm.balance_of_payments()"],
    "current_account": ["pm.current_account()", 'pm.current_account(country="Mexico")'],
    "debt_run": ["pm.debt_run()", 'pm.debt_run(country="Bolivia")'],
    "currency_market": ["pm.currency_market()"],
    "reserves_and_credit": ["pm.reserves_and_credit()"],
    "exchange_rate_regime": ["pm.exchange_rate_regime()"],
    "is_lm": ["pm.is_lm()"],
    "mundell_fleming": ['pm.mundell_fleming("fixed")', 'pm.mundell_fleming("flexible")'],
    "overshooting": ["pm.overshooting()"],
    "speculative_attack": ["pm.speculative_attack()"],
    "defend_or_quit": ["pm.defend_or_quit()"],
    "sudden_stop": ["pm.sudden_stop()", 'pm.sudden_stop(country="Mexico", year=1995)'],
    "required_depreciation": ["pm.required_depreciation()", 'pm.required_depreciation(country="Chile")'],
    "debt_in_foreign_money": ["pm.debt_in_foreign_money()"],
}


STUDIES = {  # the functions for data analysis
    "country_profile": ["pm.country_profile()"],
    "business_cycle": ["pm.business_cycle()"],
    "relationship": ['pm.relationship("human_capital", "gdp_per_person", log="y")', 'pm.relationship("growth", "change of unemployment", country="United States")'],
    "estimates": ['pm.estimates({"OLS": (0.52, 0.42, 0.62), "IV": (0.94, 0.60, 1.29)})'],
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
