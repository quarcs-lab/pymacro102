"""Make the yearly tables of countries from the public data files of the book.

`tools/build_data.py` writes the copies inside the package with these functions, and `pm.data("countries", latest=True)`
reads the newest files from GitHub with the same ones. So both have the same columns, units, and names of countries.
"""

from __future__ import annotations

from collections.abc import Callable

import pandas as pd

ONLINE = "https://raw.githubusercontent.com/quarcs-lab/macro102-site/main/data/"
KEYS = ["country", "code", "year"]
LAST = 2025  # the last whole year
DIGITS = 5  # significant digits that stay in each number
NAMES = {  # short names for countries that are not in the Penn World Table
    "Puerto Rico (US)": "Puerto Rico",
    "Naoero": "Nauru",
    "Netherlands Antilles (former)": "Netherlands Antilles",
    "Virgin Islands (U.S.)": "U.S. Virgin Islands",
}
CODES = {"UVK": "XKX", "KOS": "XKX", "WBG": "PSE"}  # the codes of the IMF that differ from the ones of the World Bank
FORMER = {"CSK", "YUG", "ANT", "CHI"}  # no yearly data of today
IMF = {  # the variables of the World Economic Outlook that the library uses
    "growth": "growth", "unemp": "unemployment", "balance": "budget_balance", "primary": "primary_balance", "revenue": "revenue", "spending": "spending",
    "debt": "debt", "net_debt": "net_debt", "ca": "current_account", "saving": "national_saving", "investment": "total_investment",
}  # fmt: skip


def online(path: str) -> pd.DataFrame:
    """One file of the data folder of the book, as it is on GitHub now."""
    try:
        return pd.read_csv(ONLINE + path, low_memory=False)
    except Exception as wrong:
        raise ConnectionError(f"The newest data could not be read from GitHub ({wrong}). Without latest=True, the library uses its own copy.") from None


def rounded(t: pd.DataFrame) -> pd.DataFrame:
    """Five significant digits: 12,244,200 people and 0.38363 are exact enough, and the files stay small."""
    out = t.copy()
    for c in out.columns.difference(KEYS):
        out[c] = out[c].map(lambda v: float(f"{v:.{DIGITS}g}"), na_action="ignore")
    return out


def _put(frames: list[pd.DataFrame], names: dict[str, str]) -> pd.DataFrame:
    """One row for each country and year, from tables with the columns iso3 and year."""
    whole = None
    for t in frames:
        t = t.assign(code=t.iso3.replace(CODES)).drop(columns=[c for c in ("iso3", "country") if c in t])
        whole = t if whole is None else whole.merge(t, on=["code", "year"], how="outer", validate="one_to_one")
    whole = whole[whole.code.isin(names) & ~whole.code.isin(FORMER)]
    whole.insert(0, "country", whole.code.map(names))
    whole = whole.dropna(how="all", subset=whole.columns.difference(KEYS))
    return rounded(whole[[*KEYS, *whole.columns.difference(KEYS, sort=False)]]).sort_values(["country", "year"], ignore_index=True)


def names_of(read: Callable[[str], pd.DataFrame], usual: dict[str, str]) -> dict[str, str]:
    """The name of each country: the one that the library already uses, or the one of the World Bank."""
    others = read("ch20/countries.csv").set_index("iso3").country.replace(NAMES)
    return {code: usual.get(code, name) for code, name in others.items()} | usual


def penn(read: Callable[[str], pd.DataFrame], names: dict[str, str]) -> pd.DataFrame:
    """The Penn World Table 11.0."""
    t = read("snapshots/country_snapshots.csv")
    t = t[t.iso3 != "WLD"]
    here = t[t.iso3 == "USA"].set_index("year").price
    levels = pd.DataFrame({
        "iso3": t.iso3, "year": t.year, "population": t["pop"], "gdp_per_person": t.gdp_pc, "investment_rate": t.inv, "human_capital": t.hc,
        "price_level": t.price / t.year.map(here), "exchange_rate": t.xr, "productivity": t.tfp_index, "productivity_level": t.tfp, "labor_share": t.labsh,
    })  # fmt: skip
    a = read("appD/pwt_accounting.csv")
    amounts = pd.DataFrame({"iso3": a.iso3, "year": a.year, "real_gdp": a.rgdpna, "real_capital": a.rnna, "workers": a.emp})
    own = read("ch04/pwt_production.csv")  # the capital of Chapter 4, by perpetual inventory with 5 percent depreciation
    stock = pd.DataFrame({"iso3": own.iso3, "year": own.year, "capital_per_person": own.k_pc})
    return _put([levels, amounts, stock], names)


def world_bank(read: Callable[[str], pd.DataFrame], names: dict[str, str], money: pd.DataFrame) -> pd.DataFrame:
    """The World Development Indicators. `money` is the yearly growth of broad money, which the data folder does not hold."""
    prices = read("ch20/inflation_wdi.csv")[["iso3", "year", "inflation"]]
    deflator = read("ch02/deflator_world.csv")[["iso3", "year", "inflation"]].dropna().rename(columns={"inflation": "deflator_inflation"})
    uses = read("ch02/expenditure_world.csv")[["iso3", "year", "consumption", "investment", "government", "net_exports"]]
    trade = read("ch19/wdi_trade.csv")[["iso3", "year", "exports", "imports"]]
    jobs = read("ch07/emp_pop_countries.csv")[["iso3", "year", "emp_pop_ratio"]].rename(columns={"emp_pop_ratio": "employment_rate"})
    return _put([prices, deflator, money[["iso3", "year", "money_growth"]], uses, trade, jobs], names)


def imf(read: Callable[[str], pd.DataFrame], names: dict[str, str]) -> pd.DataFrame:
    """The World Economic Outlook, without the projections, the groups of countries, and the estimates that the book adds for Bolivia."""
    t = read("snapshots/weo_snapshots.csv")
    own = t[(t.status == "actual") & t.source.isna() & t.variable.isin(IMF) & ~t.iso3.str.fullmatch(r"GX?\d+")]
    wide = own.pivot(index=["iso3", "year"], columns="variable", values="value").rename(columns=IMF)[list(IMF.values())]
    return _put([wide.reset_index()], names)


def _base_money(read: Callable[[str], pd.DataFrame]) -> pd.DataFrame:
    """The money that a central bank makes, in percent of GDP: currency in the United States, and base money at the end of the year in Bolivia."""
    us = read("ch08/us_money_annual.csv")
    m, a = read("bolivia/bolivia_monthly.csv"), read("bolivia/bolivia_annual.csv")
    base = m[(m.series == "base_money") & (m.date.str[5:7] == "12")]
    base = pd.Series(base.value.to_numpy(), index=base.date.str[:4].astype(int))
    gdp = a[a.series == "gdp_nominal"].set_index("year").value
    both = (100 * base / gdp).dropna()
    return pd.concat([
        pd.DataFrame({"iso3": "USA", "year": us.year, "base_money": 100 * us.currency / us.nominal_gdp}),
        pd.DataFrame({"iso3": "BOL", "year": both.index, "base_money": both.to_numpy()}),
    ])  # fmt: skip


def rates(read: Callable[[str], pd.DataFrame], names: dict[str, str]) -> pd.DataFrame:
    """Output gaps, interest rates, saving rates, and tax rates of the OECD, the BIS, and the central banks."""
    gap = read("ch09/short_run_panel.csv")[["iso3", "year", "output_gap"]].dropna()
    short = read("ch08/interest_rates_panel.csv")[["iso3", "year", "short_rate"]]
    bolivia = read("ch08/bolivia.csv")
    bank = bolivia[bolivia.series == "interbank_rate"]
    short = pd.concat([short, pd.DataFrame({"iso3": "BOL", "year": bank.date.astype(int), "short_rate": bank.value.astype(float)})])
    policy = read("ch12/policy_rates_monthly.csv")
    policy = policy.assign(year=policy.date.str[:4].astype(int)).groupby(["iso3", "year"]).policy_rate.agg(["mean", "count"])
    policy = policy[policy["count"] == 12]["mean"].rename("policy_rate").reset_index()  # only whole years
    core = read("ch13/taylor_rule_countries.csv").dropna(subset=["core_inflation"])
    core = core.assign(year=core.date.str[:4].astype(int)).groupby(["iso3", "year"]).core_inflation.agg(["mean", "count"])
    core = core[core["count"] == 4]["mean"].rename("core_inflation").reset_index()
    saving = read("ch16/saving_rates.csv")[["iso3", "year", "saving_rate"]].rename(columns={"saving_rate": "household_saving"})
    tax = read("ch17/corporate_tax.csv")[["iso3", "year", "cit_rate"]].rename(columns={"cit_rate": "corporate_tax"})
    shares = read("ch04/share_prices.csv")
    shares = shares.assign(year=shares.date.str[:4].astype(int)).groupby(["iso3", "year"]).real_index.agg(["mean", "count"])
    shares = shares[shares["count"] == 12]["mean"].rename("share_prices").reset_index()
    whole = _put([gap, short, policy, core, saving, tax, shares, _base_money(read)], names)
    return whole[whole.year <= LAST].reset_index(drop=True)


def united_states(read: Callable[[str], pd.DataFrame]) -> pd.DataFrame:
    """Actual and potential GDP since 1929, and output, inflation, and unemployment since 1960: Figures 9.2, 9.7, and 9.8."""
    levels = read("ch09/fig9-2.csv").set_index("year")
    jobs, prices = (read(f"ch09/{i}.csv").set_index("year") for i in ("fig9-8", "fig9-7"))
    gap = (100 * (levels.gdp_actual - levels.gdp_potential) / levels.gdp_potential).round(3)
    nipa, abroad, money = (read(i).set_index("year") for i in ("ch02/nipa_annual.csv", "ch19/us_trade.csv", "ch08/us_money_annual.csv"))
    deflator = nipa.gdp / nipa.real_gdp
    return pd.DataFrame({
        "country": "United States", "gdp": levels.gdp_actual, "potential_gdp": levels.gdp_potential, "short_run_output": jobs.short_run_output.reindex(gap.index).fillna(gap),
        "inflation": read("ch09/fig9-5.csv").set_index("year").inflation_cpi, "change_of_inflation": prices.d_inflation, "unemployment": jobs.unrate, "natural_unemployment": jobs.nrou_short_term,
        "nominal_gdp": nipa.gdp.round(1), "deflator_inflation": (100 * deflator.pct_change()).round(3), "foreign_assets": (100 * abroad.niip / abroad.gdp).round(3), "currency": money.currency.round(1), "broad_money": money.m2.round(1),
    }).rename_axis("year").reset_index()  # fmt: skip
