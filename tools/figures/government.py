from figures import Figure

SHARES = "The shares come from the World Bank and begin in 1970. There, investment includes the one of the government, so it is about 4 points higher than in the book, and government is about 4 points lower."
FIGURES = [
    Figure("2.1", 'pm.gdp_expenditure(country="United States").plot("data")', "who buys the GDP of the United States", differs=f"{SHARES} The figure of the book begins in 1929."),
    Figure("2.2", 'pm.gdp_expenditure(country="United States").plot("data")', "who buys the GDP of the United States since 1970", differs=SHARES),
    Figure("12.16", 'pm.facts.government_spending(measure="federal")', "spending of the federal government of the United States", "ch12/fig12-16.csv", {"outlays_gdp_pct": "United States"}),
    Figure("18.1", "pm.facts.government_revenue_and_spending()", "revenue and spending of the federal government of the United States", "ch18/fig18-1.csv", {"revenue_gdp_pct": "Revenue", "spending_gdp_pct": "Spending"}),
    Figure("18.2", "pm.facts.debt_and_budget_balance()", "debt and budget balance of the federal government of the United States", "ch18/fig18-2.csv", {"debt_public_gdp_pct": "Debt", "surplus_gdp_pct": "Budget balance"}),
    Figure("18.3", "pm.facts.government_spending()", "government spending in six countries", "ch18/fig18-3.csv", {"gov_spending_2019": "2019", "gov_spending_2024": "2024"}),
    Figure("18.4", "pm.facts.government_debt_ratio()", "net government debt in five countries", "ch18/fig18-4.csv", {"italy": "Italy", "usa": "United States", "uk": "United Kingdom", "germany": "Germany"},
           differs="Japan is one line here. Before 2005, its numbers come from the Economic Outlook of the OECD, which the book draws as a second line."),
    Figure("18.5", "pm.facts.investment_and_budget_balance()", "private investment and the budget balance of the United States", "ch18/fig18-5.csv", {"investment_share": "Investment", "gov_saving_share": "Budget balance"}),
    Figure("18.6", "pm.facts.government_revenue_and_spending(projections=True)", "revenue and spending of the United States, with projections to 2056", "ch18/fig18-6.csv", {"revenue": "Revenue", "spending_ex_interest": "Spending without interest", "ss_medicare_medicaid": "Spending on pensions and health insurance"}),
    Figure("18.7", "pm.facts.government_spending_by_type()", "parts of the federal spending of the United States, with projections to 2056", "ch18/fig18-7.csv",
           {"other_ex_interest": "All other spending", "social_security": "Social Security", "medicare_medicaid": "Medicare and Medicaid"}),
    Figure("18.8", "pm.facts.health_spending()", "health spending in five countries", "ch18/fig18-8.csv", {"usa": "United States", "germany": "Germany", "france": "France", "japan": "Japan", "uk": "United Kingdom"}),
    Figure("20.12", 'pm.facts.government_debt_ratio(measure="gross")', "gross government debt in six countries of the euro area", "ch20/fig20-12.csv", {f"debt_gdp_{y}": str(y) for y in (2007, 2012, 2017, 2025)}),
]  # fmt: skip
