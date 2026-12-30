"""Make src/pymacro102/datasets/external.csv: the external accounts of all countries, from the file of tools/fetch_world_bank.py.

python tools/build_external.py external_raw.csv

Two corrections, the same as in the data of Appendix J (macro102-site, data/appJ/README.md):

- Bolivia in 2025: the World Bank has no gold in the total yet, so the total is the one of the Central Bank of Bolivia, 3.713 billion.
- Years in which the total with gold is equal to the one without it, although the years around have much gold: the gold is missing, so the total is left empty.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parents[1] / "src" / "pymacro102" / "datasets"
MUCH = 0.05  # gold as a share of all reserves in the years around
BILLIONS = ("reserves", "reserves_with_gold", "short_term_debt", "goods", "services", "primary_income", "secondary_income", "current_account", "capital_account", "direct_investment", "other_lending", "reserves_and_related", "financial_account", "errors", "gdp")


def without_gold(t: pd.DataFrame) -> pd.Series:
    """True where the World Bank forgot the gold of a year."""
    share = 1 - t.reserves / t.reserves_with_gold
    true = share.where(share.abs() > 1e-6)
    around = pd.concat([true.groupby(t.code).ffill(), true.groupby(t.code).bfill()], axis=1).max(axis=1)
    return (share.abs() <= 1e-6) & (around > MUCH) & true.groupby(t.code).ffill().notna()


def main(raw: str) -> None:
    t = pd.read_csv(raw).rename(columns={"iso3": "code", "with_gold": "reserves_with_gold", "short_debt": "short_term_debt", "income": "primary_income", "transfers": "secondary_income", "capital": "capital_account", "direct": "direct_investment", "financial": "financial_account"})
    names = pd.read_csv(HERE / "groups.csv").set_index("code").country
    t = t[t.code.isin(names.index)].copy()
    t["country"] = t.code.map(names)
    t["services"] = t.goods_services - t.goods
    t["other_lending"] = t.financial_account - t.direct_investment - t.reserves_and_related
    for c in ("reserves", "reserves_with_gold", "short_term_debt", "gdp"):
        t[c] = t[c].where(t[c] > 0)
    t = t.sort_values(["code", "year"])
    lost = without_gold(t)
    print("Years without their gold:", t[lost].groupby("country").year.apply(list).to_dict())
    t.loc[lost, "reserves_with_gold"] = None
    bolivia = (t.code == "BOL") & (t.year == 2025)
    if bolivia.any():
        t.loc[bolivia, "reserves_with_gold"] = 3.713e9
    for c in BILLIONS:
        t[c] = (t[c] / 1e9).map(lambda v: float(f"{v:.6g}") if pd.notna(v) else v)
    t["current_account_gdp"] = t.current_account_gdp.round(2)
    t["growth"] = t.growth.round(2)
    columns = ["country", "code", "year", *BILLIONS, "current_account_gdp", "growth"]
    t = t[columns].dropna(how="all", subset=columns[3:-3]).sort_values(["country", "year"])
    t.to_csv(HERE / "external.csv", index=False)
    print(len(t), "rows,", t.country.nunique(), "countries,", round((HERE / "external.csv").stat().st_size / 1e6, 2), "MB")


if __name__ == "__main__":
    main(sys.argv[1])
