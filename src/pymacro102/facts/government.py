"""The government: spending, revenue, debt, and health."""

from __future__ import annotations

import pandas as pd

from pymacro102.facts._ask import What
from pymacro102.facts._files import File, Joined, Library, bolivia
from pymacro102.facts._lines import Lines
from pymacro102.facts._sources import BEA, CBO, OECD, OMB, OUTLOOK, WDI, WEO

US = "United States"
BUDGET = OMB.replace(", through FRED", ", Historical Tables")
FEDERAL = "These are fiscal years of the federal government alone, without the states and the cities."
GENERAL = "These numbers are about all levels of government together."
WEO_LAST = "The numbers of the last years can be estimates."
PROJECTION = (2026, "Congressional Budget Office, February 2026")


def _first_of_january(t: pd.DataFrame) -> pd.DataFrame:
    """The file writes a fiscal year as its first of January."""
    return t.assign(year=pd.to_datetime(t["date"]).dt.year).drop(columns="date")


def _japan(t: pd.DataFrame) -> pd.DataFrame:
    """The balance sheets of Japan begin in 2005, and the Economic Outlook has the years before."""
    return t.assign(japan=t.japan.fillna(t.japan_eo))


FINANCES = File("ch18/gov_finance.csv", {"revenue": "revenue", "spending": "spending", "balance": "budget_balance", "private_investment": "investment"}, f"{OECD}, national accounts", note=GENERAL)
FINANCES_WEO = Library({"revenue": "revenue", "spending": "spending", "budget_balance": "budget_balance", "debt": "debt", "total_investment": "investment"}, WEO, note=f"{GENERAL} {WEO_LAST}")
FEDERAL_BUDGET = File("ch18/fig18-1.csv", {"spending_gdp_pct": "spending", "revenue_gdp_pct": "revenue"}, BUDGET, country=US, note=FEDERAL)
FEDERAL_PARTS = File("ch18/fig18-7.csv", {"social_security": "social_security", "medicare_medicaid": "medicare_and_medicaid", "other_ex_interest": "other_spending"}, f"{BUDGET}, and {CBO}", country=US, note=f"{FEDERAL} Social Security pays public pensions, and Medicare and Medicaid are public health insurance. Interest on the debt is left out.")
FEDERAL_LONG = File("ch18/fig18-6.csv", {"revenue": "revenue", "spending_ex_interest": "spending_without_interest", "ss_medicare_medicaid": "pensions_and_health"}, f"{BUDGET}, and {CBO}", country=US, note=FEDERAL)

SPENDING = {
    "general": What("spending", "government spending", "percent of GDP", (
        File("ch18/gov_spending.csv", {"gov_spending": "spending"}, f"{OECD}, Government at a Glance", note=GENERAL),
        File("ch12/government_spending.csv", {"spending_gdp": "spending"}, "International Monetary Fund, Fiscal Monitor", note=f"{GENERAL} {WEO_LAST}"),
        FINANCES_WEO,
    )),
    "federal": What("spending", "federal government spending", "percent of GDP", (
        File("ch12/fig12-16.csv", {"outlays_gdp_pct": "spending"}, OMB, country=US, shape=_first_of_january, note=FEDERAL),
        FEDERAL_BUDGET,
    )),
}  # fmt: skip
PARTS = {
    "social security": What("social_security", "spending on Social Security", "percent of GDP", (FEDERAL_PARTS,), label="Social Security"),
    "medicare and medicaid": What("medicare_and_medicaid", "spending on Medicare and Medicaid", "percent of GDP", (FEDERAL_PARTS,), label="Medicare and Medicaid"),
    "other": What("other_spending", "other federal spending", "percent of GDP", (FEDERAL_PARTS,), label="all other spending"),
}
BUDGET_NOW = {
    "revenue": What("revenue", "government revenue", "percent of GDP", (FEDERAL_BUDGET, FINANCES, FINANCES_WEO), label="revenue"),
    "spending": What("spending", "government spending", "percent of GDP", (FEDERAL_BUDGET, FINANCES, FINANCES_WEO), label="spending"),
}
BUDGET_LATER = {
    "revenue": What("revenue", "federal revenue", "percent of GDP", (FEDERAL_LONG,), label="revenue"),
    "spending": What("spending_without_interest", "federal spending without interest", "percent of GDP", (FEDERAL_LONG,), label="spending without interest"),
    "pensions and health": What("pensions_and_health", "federal spending on pensions and health", "percent of GDP", (FEDERAL_LONG,), label="spending on pensions and health insurance"),
}
DEBT = {
    "net": What("net_debt", "net government debt", "percent of GDP", (
        File("ch18/fig18-4.csv", {"": "net_debt"}, f"{OECD}, financial balance sheets, and {OUTLOOK}, for Japan before 2005", wide={"italy": "Italy", "japan": "Japan", "usa": US, "uk": "United Kingdom", "germany": "Germany"}, shape=_japan),
        File("ch18/net_debt.csv", {"net_debt": "net_debt"}, f"{OECD}, financial balance sheets"),
        Library({"net_debt": "net_debt"}, WEO, note=WEO_LAST),
    ), note="Net debt is what all levels of government owe minus the financial assets that they own."),
    "gross": What("debt", "gross government debt", "percent of GDP", (
        File("ch20/debt.csv", {"debt_oecd": "debt"}, OUTLOOK),
        FINANCES_WEO,
        File("ch18/gross_debt.csv", {"gross_debt": "debt"}, "International Monetary Fund, Public Finances in Modern History", kept=False),
    ), note="Gross debt is all that the government owes, and its financial assets do not count."),
}  # fmt: skip
DEBT_US = File("ch18/fig18-2.csv", {"debt_public_gdp_pct": "debt", "surplus_gdp_pct": "budget_balance"}, BUDGET, country=US, note=f"{FEDERAL} The debt is the one that the public holds at the end of the year.")
DEBT_AND_BALANCE = {
    "debt": What("debt", "government debt", "percent of GDP", (DEBT_US, FINANCES_WEO), label="debt"),
    "balance": What("budget_balance", "budget balance", "percent of GDP", (DEBT_US, FINANCES_WEO), label="budget balance", note="A budget balance below zero is a deficit."),
}
INVESTMENT_US = File("ch18/fig18-5.csv", {"investment_share": "investment", "gov_saving_share": "budget_balance"}, BEA, country=US, note="Investment is private, and the balance is the net saving of the federal government.")
INVESTMENT_AND_BALANCE = {
    "investment": What("investment", "investment", "percent of GDP", (
        INVESTMENT_US,
        File(FINANCES.path, FINANCES.columns, FINANCES.source, note="Investment is private, and the balance is about all levels of government."),
        Library({"total_investment": "investment", "budget_balance": "budget_balance"}, WEO, note=f"Investment is private and public, and the balance is about all levels of government. {WEO_LAST}"),
    )),
}  # fmt: skip
INVESTMENT_AND_BALANCE["balance"] = What("budget_balance", "budget balance", "percent of GDP", INVESTMENT_AND_BALANCE["investment"].files, note="A budget balance below zero is a deficit.")
HEALTH_LAST = "The last year is an early estimate."
HEALTH_WORLD = File("ch18/health_spending.csv", {"health_share": "health_spending"}, f"{OECD}, health statistics", note=HEALTH_LAST)
HEALTH_BOLIVIA = bolivia("ch18", {"health": "health_spending"}, f"World Health Organization, through the {WDI}")
HEALTH = What("health_spending", "health spending", "percent of GDP", (
    File("ch18/fig18-8.csv", {"": "health_spending"}, f"{OECD}, health statistics", wide={"usa": US, "germany": "Germany", "france": "France", "japan": "Japan", "uk": "United Kingdom"}, note=HEALTH_LAST),
    HEALTH_WORLD, HEALTH_BOLIVIA, Joined(HEALTH_WORLD, HEALTH_BOLIVIA),
), note="This is the spending of the government, of insurance companies, and of families together.")  # fmt: skip


def government_spending(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, data=None) -> Lines:
    """Government spending in percent of GDP.

    measure: "general" has all levels of government, and "federal" the federal government of the United States, by fiscal year.

    pm.facts.government_spending(["Bolivia", "Peru", "Chile"], start=2000)
    pm.facts.government_spending("OECD", country="Japan", year=2024)
    pm.facts.government_spending(measure="federal", start=1950)
    """
    typed = locals()
    if str(measure).lower() == "federal":
        return Lines("government_spending", typed, SPENDING, [US], 2007, model='government_debt(country="United States")', story="In which years did spending rise fast, and how fast did it come back?", shade=False)
    return Lines("government_spending", typed, SPENDING, ["South Korea", "Japan", US, "United Kingdom", "Sweden", "France"], year=[2019, 2024], model='government_debt(country="Bolivia")', story="How different are rich countries in the size of their governments?")


def government_spending_by_type(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, data=None) -> Lines:
    """Federal spending of the United States by type, with projections: pensions, health, and all other spending.

    measure: one type alone, "social security", "medicare and medicaid", or "other".

    pm.facts.government_spending_by_type(start=1980, end=2025)
    pm.facts.government_spending_by_type(year=[2000, 2025, 2050])
    pm.facts.government_spending_by_type(measure="medicare and medicaid", form="change")
    """
    return Lines("government_spending_by_type", locals(), PARTS, [US], several=list(PARTS), topic="federal spending by type", model='government_debt(country="United States")', story="Which part grows, and which one shrinks?", shade=False, projected=PROJECTION)


def government_revenue_and_spending(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, projections=False, data=None) -> Lines:
    """Revenue and spending of the government, in percent of GDP.

    measure: "revenue" or "spending" alone, to compare countries.
    projections: with True, the United States with the projections of its budget office, and spending without interest.

    pm.facts.government_revenue_and_spending("Bolivia")
    pm.facts.government_revenue_and_spending(["Bolivia", "Peru"], start=2000, measure="revenue")
    pm.facts.government_revenue_and_spending(projections=True)
    """
    typed = locals()
    if not isinstance(projections, bool):
        raise ValueError(f"projections is True or False, and not {projections!r}.")
    whats = BUDGET_LATER if projections else BUDGET_NOW
    return Lines("government_revenue_and_spending", typed, whats, [US], several=list(whats), topic="government revenue and spending", model='government_debt(country="Bolivia")', story="In which years is spending above revenue? The distance is the deficit." if not projections else "When does spending without interest pass revenue?", shade=False, projected=PROJECTION if projections else None)


def government_debt_ratio(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure="net", data=None) -> Lines:
    """The debt of the government in percent of GDP.

    measure: "net" is debt minus financial assets, and "gross" is all debt.

    pm.facts.government_debt_ratio(["Bolivia", "Peru", "Chile"], measure="gross", start=2000)
    pm.facts.government_debt_ratio("OECD", country="Japan", year=2024, measure="gross")
    pm.facts.government_debt_ratio(["United Kingdom", "Chile"], measure="gross", start=1830)
    """
    typed = locals()
    if str(measure).lower() == "gross":
        return Lines("government_debt_ratio", typed, DEBT, ["France", "Germany", "Greece", "Ireland", "Italy", "Spain"], year=[2007, 2012, 2017, 2025], model='government_debt(country="Bolivia")', story="Where did the debt rise most after 2007, and where did it come back?" if countries is None and country is None else "When did the debt grow faster than GDP?")
    return Lines("government_debt_ratio", typed, DEBT, ["Italy", "Japan", US, "United Kingdom", "Germany"], model='government_debt(country="Bolivia")', story="When did the debt grow faster than GDP?")


def debt_and_budget_balance(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, data=None) -> Lines:
    """The debt and the budget balance of the government, in percent of GDP.

    measure: "debt" or "balance" alone, to compare countries.

    pm.facts.debt_and_budget_balance("Bolivia")
    pm.facts.debt_and_budget_balance(["Bolivia", "Japan"], measure="balance", start=2000)
    """
    return Lines("debt_and_budget_balance", locals(), DEBT_AND_BALANCE, [US], several=list(DEBT_AND_BALANCE), topic="government debt and budget balance", model='government_debt(country="Bolivia")', story="Does the debt rise in every year with a deficit? GDP grows too, so it can fall.", shade=False)


def investment_and_budget_balance(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, data=None) -> Lines:
    """Investment and the budget balance of the government, in percent of GDP.

    measure: "investment" or "balance" alone, to compare countries.

    pm.facts.investment_and_budget_balance("Bolivia")
    pm.facts.investment_and_budget_balance("OECD", country="Japan", measure="investment")
    """
    return Lines("investment_and_budget_balance", locals(), INVESTMENT_AND_BALANCE, [US], several=list(INVESTMENT_AND_BALANCE), topic="investment and budget balance", model='saving_and_investment(country="Bolivia")', story="Do the two lines fall in the same years? Both often fall in a recession, so this alone shows no cause.")


def health_spending(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, data=None) -> Lines:
    """Spending on health in percent of GDP, public and private.

    pm.facts.health_spending(["Bolivia"])
    pm.facts.health_spending("OECD", country="United States", start=2000)
    pm.facts.health_spending("OECD", year=2023)
    """
    return Lines("health_spending", locals(), HEALTH, [US, "Germany", "France", "Japan", "United Kingdom"], story="In which country did the share rise most, and since when?" if year is None else "Where is the share high, and is it high in all rich countries?")


__all__ = ["government_spending", "government_spending_by_type", "government_revenue_and_spending", "government_debt_ratio", "debt_and_budget_balance", "investment_and_budget_balance", "health_spending"]
