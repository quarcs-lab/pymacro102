"""The government: spending, revenue, debt, and health."""

from __future__ import annotations

from dataclasses import replace

import pandas as pd

from pymacro102.facts._ask import What, years_of
from pymacro102.facts._careful import WEO_LAST, Careful, asked_of, names_of
from pymacro102.facts._files import File, Joined, Library, bolivia, raw
from pymacro102.facts._lines import Lines
from pymacro102.facts._sources import BEA, CBO, OECD, OMB, OUTLOOK, WDI, WEO

US = "United States"
BUDGET = OMB.replace(", through FRED", ", Historical Tables")
FEDERAL = "These are fiscal years of the federal government alone, without the states and the cities."
GENERAL = "These numbers are about all levels of government together."
PROJECTION = (2026, "Congressional Budget Office, February 2026")


def _first_of_january(t: pd.DataFrame) -> pd.DataFrame:
    """The file writes a fiscal year as its first of January."""
    return t.assign(year=pd.to_datetime(t["date"]).dt.year).drop(columns="date")


def _japan(t: pd.DataFrame) -> pd.DataFrame:
    """The balance sheets of Japan begin in 2005, and the Economic Outlook has the years before."""
    return t.assign(japan=t.japan.fillna(t.japan_eo))


def _both(*columns: str):
    """Only the years with all of these columns, so that a country without one of them comes from the next file, which has them."""
    return lambda t: t.dropna(subset=list(columns))


FINANCES = File("ch18/gov_finance.csv", {"revenue": "revenue", "spending": "spending"}, f"{OECD}, national accounts", note=GENERAL, shape=_both("revenue", "spending"))
FINANCES_WEO = Library({"revenue": "revenue", "spending": "spending", "budget_balance": "budget_balance", "debt": "debt"}, WEO, note=f"{GENERAL} {WEO_LAST}")
FEDERAL_BUDGET = File("ch18/fig18-1.csv", {"spending_gdp_pct": "spending", "revenue_gdp_pct": "revenue"}, BUDGET, country=US, note=FEDERAL)
PENSIONS, INSURANCE = "Social Security pays public pensions.", "Medicare is public health insurance for old people, and Medicaid the one for poor people."
FEDERAL_PARTS = File("ch18/fig18-7.csv", {"social_security": "social_security", "medicare_medicaid": "medicare_and_medicaid", "other_ex_interest": "other_spending"}, f"{BUDGET}, and {CBO}", country=US, note={"social_security": f"{FEDERAL} {PENSIONS}", "medicare_and_medicaid": f"{FEDERAL} {INSURANCE}", "other_spending": f"{FEDERAL} All other spending is without the interest on the debt."})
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
GROSS = "Gross debt is all that the government owes, and its financial assets do not count."
NET_OF_ALL = "Net debt is what all levels of government owe minus all financial assets that they own, also shares of companies."
NET_OF_DEBT = "Net debt is what all levels of government owe minus only some of their assets: deposits, bonds, and loans, but not shares of companies. So it is higher than in the statistics of the OECD, which count all financial assets."
DEBT_LONG = "International Monetary Fund, Public Finances in Modern History"
CENTRAL = "Where the numbers of all levels of government are missing, these are the ones of the central government alone, so an old number can be too low."
DEBT = {
    "net": What("net_debt", "net government debt", "percent of GDP", (
        File("ch18/fig18-4.csv", {"": "net_debt"}, f"{OECD}, financial balance sheets, and {OUTLOOK}, for Japan before 2005", note=NET_OF_ALL, wide={"italy": "Italy", "japan": "Japan", "usa": US, "uk": "United Kingdom", "germany": "Germany"}, shape=_japan),
        File("ch18/net_debt.csv", {"net_debt": "net_debt"}, f"{OECD}, financial balance sheets", note=NET_OF_ALL),
        Library({"net_debt": "net_debt"}, WEO, note=f"{NET_OF_DEBT} {WEO_LAST}"),
    )),
    "gross": What("debt", "gross government debt", "percent of GDP", (
        File("ch20/debt.csv", {"debt_oecd": "debt"}, OUTLOOK),
        FINANCES_WEO,
        File("ch18/gross_debt.csv", {"gross_debt": "debt"}, DEBT_LONG, kept=False, note=CENTRAL),
        bolivia("ch18", {"gross_debt_history": "debt"}, DEBT_LONG, note=CENTRAL),
    ), note=GROSS),
}  # fmt: skip
DEBT_US = File("ch18/fig18-2.csv", {"debt_public_gdp_pct": "debt", "surplus_gdp_pct": "budget_balance"}, BUDGET, country=US, note=FEDERAL)
BALANCE_ROSE = "Above zero, the balance rose in this time, and below zero, it fell."
DEBT_AND_BALANCE = {
    "debt": What("debt", "government debt", "percent of GDP", (DEBT_US, FINANCES_WEO), label="debt"),
    "balance": What("budget_balance", "budget balance", "percent of GDP", (DEBT_US, FINANCES_WEO), label="budget balance", note="A budget balance below zero is a deficit.", note_change=BALANCE_ROSE),
}
INVESTMENT_US = File("ch18/fig18-5.csv", {"investment_share": "investment", "gov_saving_share": "budget_balance"}, BEA, country=US)
INVESTMENT_BOTH = File("ch18/gov_finance.csv", {"balance": "budget_balance", "private_investment": "investment"}, FINANCES.source, shape=_both("balance", "private_investment"))
INVESTMENT_ONE = File("ch18/gov_finance.csv", {"balance": "budget_balance", "private_investment": "investment"}, FINANCES.source)
INVESTMENT_WEO = Library({"total_investment": "investment", "budget_balance": "budget_balance"}, WEO, note=WEO_LAST)
WHOSE = {  # file: whose investment, and whose balance
    INVESTMENT_US: ("Investment is the one of companies and households.", "The balance is the net saving of the federal government."),
    INVESTMENT_BOTH: ("Investment is the one of companies and households.", "The balance is about all levels of government."),
    INVESTMENT_ONE: ("Investment is the one of companies and households.", "The balance is about all levels of government."),
    INVESTMENT_WEO: ("Investment is private and public.", "The balance is about all levels of government."),
}


def _investment_and_balance(files: tuple) -> dict[str, What]:
    return {
        "investment": What("investment", "investment", "percent of GDP", files),
        "balance": What("budget_balance", "budget balance", "percent of GDP", files, note="A budget balance below zero is a deficit.", note_change=BALANCE_ROSE),
    }


INVESTMENT_AND_BALANCE = _investment_and_balance((INVESTMENT_US, INVESTMENT_BOTH, INVESTMENT_WEO))
INVESTMENT_OR_BALANCE = _investment_and_balance((INVESTMENT_US, INVESTMENT_ONE, INVESTMENT_WEO))
HEALTH_WORLD = File("ch18/health_spending.csv", {"health_share": "health_spending"}, f"{OECD}, health statistics")
HEALTH_BOLIVIA = bolivia("ch18", {"health": "health_spending"}, f"World Health Organization, through the {WDI}")
HEALTH = What("health_spending", "health spending", "percent of GDP", (
    File("ch18/fig18-8.csv", {"": "health_spending"}, f"{OECD}, health statistics", wide={"usa": US, "germany": "Germany", "france": "France", "japan": "Japan", "uk": "United Kingdom"}),
    HEALTH_WORLD, HEALTH_BOLIVIA, Joined(HEALTH_WORLD, HEALTH_BOLIVIA),
), note="This is the spending of the government, of insurance companies, and of families together.")  # fmt: skip


BEGINS = 2007  # the first year of all countries of the figure of the book


def government_spending(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines:
    """Government spending in percent of GDP.

    measure: "general" has all levels of government, and "federal" the federal government of the United States, by fiscal year.
    form: "level", or "change" for the change in percentage points from one year to the next
    data: your own table with the columns country, year, and spending, in percent of GDP

    pm.facts.government_spending(["Bolivia", "Peru", "Chile"], start=2000)
    pm.facts.government_spending("OECD", country="Japan", year=2024)
    pm.facts.government_spending(measure="federal", start=1950)
    """
    typed = locals()
    whats = SPENDING
    if str(measure).lower() == "federal":
        if any(typed[i] is not None for i in ("start", "end", "year", "by", "average")):  # the Historical Tables of the budget begin in 1934
            whats = SPENDING | {"federal": replace(SPENDING["federal"], files=(FEDERAL_BUDGET,))}
        return Careful("government_spending", typed, whats, [US], 2007, model='government_debt(country="United States")', story="In which years did spending rise fast, and how fast did it come back?", shade=False)
    usual = countries is None and country is None and data is None and by is None
    if usual and year is not None and min(a for a, _ in years_of(year)) < BEGINS:
        raise ValueError(f'For the six countries of the book, these numbers begin in {BEGINS}. Other countries have earlier years. Name them, such as pm.facts.government_spending(["Bolivia", "Japan"], year={years_of(year)[0][0]}), or write "OECD".')
    story = "How did the size of the government change over the years?" if year is None and (names_of(typed)[0] or by is not None or data is not None or start is not None or end is not None) else "How different are these countries in the size of their governments?"
    return Careful("government_spending", typed, whats, ["South Korea", "Japan", US, "United Kingdom", "Sweden", "France"], year=[2019, 2024], model='government_debt(country="Bolivia")', story=story)


def government_spending_by_type(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines:
    """Federal spending of the United States by type, with projections: pensions, health, and all other spending.

    measure: one type alone, "social security", "medicare and medicaid", or "other", or a list of them
    form: "level", or "change" for the change in percentage points from one year to the next
    data: your own table with the columns year, social_security, medicare_and_medicaid, and other_spending, in percent of GDP

    pm.facts.government_spending_by_type(start=1980, end=2025)
    pm.facts.government_spending_by_type(year=[2000, 2025, 2050])
    pm.facts.government_spending_by_type(measure="medicare and medicaid", form="change")
    """
    typed = locals()
    story = "In which years does it grow fast?" if isinstance(measure, str) else "Which part grows, and which one shrinks?"
    return Careful("government_spending_by_type", typed, PARTS, [US], several=list(PARTS), topic="federal spending by type" if data is None else "government spending by type", model='government_debt(country="United States")', story=story, shade=False, projected=PROJECTION)


def government_revenue_and_spending(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, projections=False, data=None) -> Lines:
    """Revenue and spending of the government, in percent of GDP. Revenue is mostly taxes.

    measure: "revenue" or "spending" alone, to compare countries
    projections: with True, the United States with the projections of its budget office, and spending without interest
    form: "level", or "change" for the change in percentage points from one year to the next
    data: your own table with the columns country, year, revenue, and spending, in percent of GDP

    pm.facts.government_revenue_and_spending("Bolivia")
    pm.facts.government_revenue_and_spending(["Bolivia", "Peru"], start=2000, measure="revenue")
    pm.facts.government_revenue_and_spending(projections=True)
    """
    typed = locals()
    if not isinstance(projections, bool):
        raise ValueError(f"projections is True or False, and not {projections!r}.")
    whats = BUDGET_LATER if projections else BUDGET_NOW
    story = "When does spending without interest pass revenue?" if projections else "In which years is spending above revenue? The distance is the deficit." if measure is None else "How large is it compared with the one of other countries, and does it grow?"
    return Careful("government_revenue_and_spending", typed, whats, [US], several=list(whats), topic="government revenue and spending", model='government_debt(country="Bolivia")', story=asked_of(story, typed), shade=False, projected=PROJECTION if projections else None)


def _source_of_japan(f: Lines) -> str:
    """The balance sheets of Japan begin in 2005, and the numbers of the years before come from another source."""
    if f.file is not DEBT["net"].files[0] or f.by or "Japan" not in f.levels_of or f.years or not f.start <= 2005 <= f.end:
        return ""
    t = raw(f.file.path).set_index("year")
    if f.form == "change":
        one, two = (t.japan_eo[2005] - t.japan_eo[2004], t.japan[2005] - t.japan_eo[2004])
        return f"In 2005, the source for Japan changes, and this is a part of the change of {f._number(two)} in that year. In the first source alone, it is {f._number(one)}."
    return f"In 2005, the source for Japan changes. In that year, the second one is {t.japan_eo[2005] - t.japan[2005]:.1f} points lower." if f.start < 2005 else ""


def government_debt_ratio(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure="net", average=None, data=None) -> Lines:
    """The debt of the government in percent of GDP.

    measure: "net" is debt minus financial assets, and "gross" is all debt.
    form: "level", or "change" for the change in percentage points from one year to the next
    data: your own table with the columns country, year, and net_debt, in percent of GDP

    pm.facts.government_debt_ratio(["Bolivia", "Peru", "Chile"], measure="gross", start=2000)
    pm.facts.government_debt_ratio("OECD", country="Japan", year=2024, measure="gross")
    pm.facts.government_debt_ratio(["United Kingdom", "Chile"], measure="gross", start=1830)
    """
    typed = locals()
    usual = all(typed[i] is None for i in ("countries", "country", "start", "end", "year", "by", "average", "data"))
    gross = str(measure).lower() == "gross"
    story = "Where did the debt rise most after 2007, and where did it come back?" if usual and gross else "When did the debt grow faster than GDP?" if year is None else "Which governments owe much, compared with the size of the economy?"
    if gross:
        return Careful("government_debt_ratio", typed, DEBT, ["France", "Germany", "Greece", "Ireland", "Italy", "Spain"], year=[2007, 2012, 2017, 2025], model='government_debt(country="Bolivia")', story=story)
    return Careful("government_debt_ratio", typed, DEBT, ["Italy", "Japan", US, "United Kingdom", "Germany"], model='government_debt(country="Bolivia")', story=story, tell=_source_of_japan)


def _which_debt(f: Lines) -> str:
    if "debt" not in [w.column for w in f.whats]:
        return ""
    return "The debt is the one that the public holds at the end of the year, without what one part of the government owes to another one." if f.file is DEBT_US else "The debt is gross: it is all that the government owes, and its financial assets do not count."


def debt_and_budget_balance(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines:
    """The debt and the budget balance of the government, in percent of GDP. The balance is revenue minus spending.

    measure: "debt" or "balance" alone, to compare countries
    form: "level", or "change" for the change in percentage points from one year to the next
    data: your own table with the columns country, year, debt, and budget_balance, in percent of GDP

    pm.facts.debt_and_budget_balance("Bolivia")
    pm.facts.debt_and_budget_balance(["Bolivia", "Japan"], measure="balance", start=2000)
    """
    typed = locals()
    story = "Does the debt rise in every year with a deficit? GDP grows too, so it can fall." if measure is None else "Which governments have a deficit in most years?" if "balance" in str(measure).lower() else "When did the debt grow faster than GDP?" if year is None else "Which governments owe much, compared with the size of the economy?"
    return Careful("debt_and_budget_balance", typed, DEBT_AND_BALANCE, [US], several=list(DEBT_AND_BALANCE), topic="government debt and budget balance", model='government_debt(country="Bolivia")', story=asked_of(story, typed), shade=False, tell=_which_debt)


def _whose(f: Lines) -> str:
    """Whose investment and whose balance it is, and which of the two is missing."""
    found = [w.column for w in f.whats]
    parts = [text for column, text in zip(("investment", "budget_balance"), WHOSE.get(f.file, ("", "")), strict=True) if column in found]
    if f.lines_of == "variables" and f.typed.get("measure") is None and f.path.shape[1] < 2:
        missing = "budget balance" if "Investment" in f.path else "investment"
        parts.append(f"The data have no {missing} here.")
    return " ".join(parts)


def investment_and_budget_balance(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines:
    """Investment and the budget balance of the government, in percent of GDP. The balance is revenue minus spending, and below zero it is a deficit.

    measure: "investment" or "balance" alone, to compare countries
    form: "level", or "change" for the change in percentage points from one year to the next
    data: your own table with the columns country, year, investment, and budget_balance, in percent of GDP

    pm.facts.investment_and_budget_balance("Bolivia")
    pm.facts.investment_and_budget_balance("OECD", country="Japan", measure="investment")
    """
    typed = locals()
    one = isinstance(measure, str)
    story = "Do the two lines fall in the same years? Both often fall in a recession, so this alone shows no cause." if not one else "In which countries is it high, and when does it fall?"
    return Careful("investment_and_budget_balance", typed, INVESTMENT_OR_BALANCE if one else INVESTMENT_AND_BALANCE, [US], several=list(INVESTMENT_AND_BALANCE), topic="investment and budget balance", model='saving_and_investment(country="Bolivia")', story=story, tell=_whose)


def _early(f: Lines) -> str:
    """The OECD writes the last year before all countries have sent their numbers."""
    last = int(HEALTH_WORLD.table().time.max())  # and not the last year of a decade that is not over
    return "" if f.file in (HEALTH_BOLIVIA,) or f._last_year < last else f"The numbers of {last} are early estimates."


def _health_said(f: Lines) -> str:
    """Since 2011, the accounts of Japan follow a new system, SHA 2011, which counts more of the care for old people (Japan Medical Association Research Institute, Working Paper 370)."""
    named = "Japan" in f.levels_of and len(f.levels_of) <= 8 or f.people.marked == "Japan"
    if f.years:
        seen = min(a for a, _ in f.years) < 2011 <= max(b for _, b in f.years) or f.form == "change" and any(a <= 2011 <= b for a, b in f.years)
    else:
        seen = f.start < 2011 <= f.end
    note = "Since 2011, the numbers of Japan count more of the care for old people, so a part of the jump in that year is a new definition." if named and seen and not f.by else ""
    return " ".join(i for i in (note, _early(f)) if i)


def health_spending(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """Spending on health in percent of GDP, public and private.

    form: "level", or "change" for the change in percentage points from one year to the next
    data: your own table with the columns country, year, and health_spending, in percent of GDP

    pm.facts.health_spending(["Bolivia"])
    pm.facts.health_spending("OECD", country="United States", start=2000)
    pm.facts.health_spending("OECD", year=2023)
    """
    typed = locals()
    story = "In which country did the share rise most, and since when?" if year is None else "Where is the share high, and is it high in all rich countries?"
    return Careful("health_spending", typed, HEALTH, [US, "Germany", "France", "Japan", "United Kingdom"], story=story, tell=_health_said)


__all__ = ["government_spending", "government_spending_by_type", "government_revenue_and_spending", "government_debt_ratio", "debt_and_budget_balance", "investment_and_budget_balance", "health_spending"]
