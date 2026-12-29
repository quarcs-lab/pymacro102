from figures import Figure

SIX = '["United States", "Mexico", "China", "India", "South Korea", "Nigeria"]'
FIGURES = [
    Figure("5.3", "pm.facts.investment_and_capital()", "investment rates and capital-output ratios of 110 countries", "ch05/fig5-3.csv", {"inv_rate_avg_1990_2023": "investment_rate", "ky_2023": "capital_output_ratio"},
           differs="The line here is the line of least squares. The book draws the line of the Solow model, which pm.solow() has."),
    Figure("5.10", "pm.facts.investment_rate()", "investment rates of South Korea, the United States, and the Philippines", "ch05/fig5-10.csv", {"inv_rate_kor": "South Korea", "inv_rate_usa": "United States", "inv_rate_phl": "Philippines"}),
    Figure("6.5", "pm.facts.commodity_prices()", "the real price of six industrial commodities since 1900", "ch06/fig6-5.csv", {"commodity_index": "the world market"}),
    Figure("D.1", "pm.facts.data_coverage()", "how many countries have data in each year"),
    Figure("D.3", 'pm.facts.sources_of_growth("United States")', "growth of the United States from capital, labor, and productivity"),
    Figure("D.4", f'pm.facts.sources_of_growth({SIX}).plot("years")', "the same parts for six countries", differs="The graph shows one country at a time, from a list, and not six pictures."),
    Figure("D.5", f"pm.facts.sources_of_growth({SIX})", "the averages of the parts for six countries", differs="The fastest growing country stands first here, and last in the book."),
    Figure("D.6", "pm.facts.sources_of_income_gaps()", "output of a worker, compared with the United States, and its three terms"),
    Figure("D.7", 'pm.facts.sources_of_income_gaps().plot("shares")', "the part of productivity in the income gap of each country", differs="The library leaves out the countries with more output than the United States, because they have no gap."),
    Figure("D.8", 'pm.facts.sources_of_income_gaps().plot("over time")', "the median parts of income gaps since 1970", differs="Countries with more output than the United States have no gap, so the library leaves them out, and the medians are up to 1.3 points different than in the book."),
    Figure("D.9", 'pm.facts.sources_of_income_gaps().plot("measures")', "the median part of productivity, with four ways to measure", differs="Countries with more output than the United States have no gap, so the library leaves them out, and the medians are up to 1.3 points different than in the book."),
    Figure("F.1", "pm.facts.investment_and_income()", "investment rates and income in the study of Mankiw, Romer, and Weil"),
    Figure("F.8", 'pm.facts.investment_and_income(measure="investment, then and today")', "the data of 1992 and the data of today for the same countries", differs='The book has two pictures side by side. The second one is measure="income, then and today".'),
    Figure("G.2", "pm.facts.institutions_and_income()", "protection of property and income per person"),
    Figure("G.3", "pm.facts.settler_mortality_and_institutions()", "mortality of settlers and protection of property"),
    Figure("G.4", "pm.facts.settler_mortality_and_income()", "mortality of settlers and income per person"),
]  # fmt: skip
