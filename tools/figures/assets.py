from figures import Figure

RULE = "The model `taylor_rule()` draws this figure, with one number for each year. The book has quarters, and its measure of inflation is the one of the prices of consumption."

FIGURES = [
    Figure("4.3", "pm.facts.share_prices()", "real share prices in the United States since 1920", "ch04/fig4-3.csv", {"sp500_real": "United States"}),
    Figure("8.5", "pm.facts.nominal_and_real_interest_rates()", "the interest rate in the United States before and after inflation", "ch08/fig8-5.csv", {"nominal_tbill_3m": "Nominal interest rate", "real_rate": "Real interest rate"}),
    Figure("10.1", "pm.facts.house_prices()", "real house prices in the United States since 1953", "ch10/fig10-1.csv", {"real_home_price_index": "United States"}),
    Figure("10.2", "pm.facts.policy_interest_rate(start=2000)", "the policy rate of the United States since 2000", "ch10/fig10-2.csv", {"fed_funds": "United States"}),
    Figure("10.3", 'pm.facts.interest_rate_spreads(measure="banks")', "the extra interest that banks paid", "ch10/fig10-3.csv", {"ted_spread": "Loans between banks (LIBOR)", "cp_tbill_spread": "Commercial paper of banks"}),
    Figure("10.4", "pm.facts.share_prices(start=1990)", "real share prices in the United States since 1990", "ch10/fig10-4.csv", {"sp500_real": "United States"}, near=0.015,
           differs="October 2025 has no number here, because the government did not measure consumer prices in that month."),
    Figure("12.2", "pm.facts.policy_interest_rate()", "the policy rate of the United States since 1960", "ch12/fig12-2.csv", {"fedfunds": "United States"}),
    Figure("12.6", "pm.facts.interest_rates_by_maturity()", "interest rates of loans from one month to thirty years, on three days"),
    Figure("13.16", 'pm.taylor_rule(country="United States", x=0).plot("data")', "the policy rate and the one of the policy rule", differs=f"{RULE} With x=0, the rule looks only at inflation, as in the chapter."),
    Figure("14.1", "pm.facts.interest_rate_spreads()", "the extra interest that companies pay", "ch14/fig14-1.csv", {"spread": "United States"}),
    Figure("14.4", 'pm.taylor_rule(country="United States").plot("data")', "the policy rate and the one of the rule with short-run output", differs=f"{RULE} The rule here has a real interest rate of 2 percent. With r_bar=1, it is the second line of the book."),
    Figure("14.7", "pm.facts.share_prices_and_earnings()", "share prices compared with profits since 1881", "ch14/fig14-7.csv", {"cape": "United States"}),
    Figure("14.8", "pm.facts.house_prices()", "real house prices in the United States since 1953", "ch14/fig14-8.csv", {"real_home_price_1953_100": "United States"}),
    Figure("14.9", "pm.facts.central_bank_assets()", "what the central bank of the United States owns", "ch14/fig14-9.csv",
           {"long_term_treasuries": "Long-term government bonds", "mbs_agency_debt": "Mortgage bonds", "short_term_treasuries": "Short-term government bonds", "credit_market_facilities": "Credit programs in a crisis", "lending_and_other": "Loans to banks and other assets"}),
    Figure("14.10", "pm.facts.policy_interest_rate_forecasts()", "what the market expected for the policy rate, and what happened", "ch14/fig14-10.csv", {"fed_funds": "What happened"} | {f"expected_{y}_06": f"June {y}" for y in range(2008, 2027)}),
    Figure("17.3", "pm.facts.share_prices_and_earnings()", "share prices compared with profits since 1881", "ch17/fig17-3.csv", {"cape": "United States"}),
    Figure("20.9", "pm.facts.government_bond_rates()", "interest rates of government bonds in Germany, Spain, and Italy", "ch20/fig20-9.csv", {"yield_de": "Germany", "yield_es": "Spain", "yield_it": "Italy"}),
    Figure("20.10", "pm.facts.bank_lending()", "bank loans in percent of GDP in six countries", "ch20/fig20-10.csv", {"credit_gdp_1998": "1998", "credit_gdp_2002": "2002", "credit_gdp_2007": "2007", "credit_gdp_2023": "2023"}, index="country"),
]
