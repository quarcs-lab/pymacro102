from figures import Figure

FIGURES = [
    Figure("12.17", "pm.facts.household_income_and_consumption()", "real income and consumption of households in the United States", "ch12/fig12-17.csv", {"real_disp_income": "Income after taxes and transfers", "real_consumption": "Consumption"}),
    Figure("16.3", "pm.facts.household_debt()", "debt of households in the United States, in percent of GDP", "ch16/fig16-3.csv", {"debt_gdp_pct": "United States"}),
    Figure("16.4", "pm.facts.household_saving_rate()", "the saving rate of households in the United States", "ch16/fig16-4.csv", {"saving_rate": "United States"}),
    Figure("16.5", "pm.facts.household_wealth()", "wealth of households in the United States, compared with their income", "ch16/fig16-5.csv", {"networth_dpi_ratio": "United States"}),
    Figure("17.4", "pm.facts.investment_by_type()", "private investment in the United States by type", "ch17/fig17-4.csv", {"total": "All parts together", "nonres_fixed": "Buildings and machines", "residential": "Houses", "inventories": "Changes of stocks"}),
]  # fmt: skip
