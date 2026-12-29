from figures import Figure

FIVE = '["United States", "Japan", "China", "France", "Germany"]'
FAST = '["China", "India", "Singapore", "Ireland", "South Korea"]'
YEARS = "The printed figure has older years. This is the newest version of the Penn World Table, as in the notebook of the book."
FIGURES = [
    Figure("1.5", "pm.facts.budget_and_trade_deficits()", "budget deficit and trade deficit of the United States", "ch01/fig1-5.csv", {"budget_deficit_pct_gdp": "Budget deficit", "trade_deficit_pct_gdp": "Trade deficit"}),
    Figure("19.1", "pm.facts.exports_and_imports()", "exports and imports of the United States", "ch19/fig19-1.csv", {"exports_share": "Exports", "imports_share": "Imports"}),
    Figure("19.2", "pm.facts.trade_balance()", "trade balance of the United States", "ch19/fig19-2.csv", {"trade_balance_pct_gdp": "United States"}),
    Figure("19.3", f'pm.facts.trade_balance({FIVE}, year=2023, measure=["international prices", "GDP of the United States"])', "trade balance of five countries, in percent of two different GDPs", "ch19/fig19-3.csv",
           {"tb_own_2023": "Share of its own GDP", "tb_us_2023": "Share of the GDP of the United States"}, differs=YEARS),
    Figure("19.4", f'pm.facts.trade_balance({FAST}, year=(2000, 2023), measure="international prices")', "average trade balance of five countries with fast growth", "ch19/fig19-4.csv", {"tb_avg_2000_2023": "2000 to 2023"}, differs=YEARS),
    Figure("19.5", 'pm.facts.budget_and_trade_deficits(measure=["investment", "budget deficit", "trade deficit"])', "investment, budget deficit, and trade deficit of the United States", "ch19/fig19-5.csv",
           {"investment_pct_gdp": "Investment", "budget_deficit_pct_gdp": "Budget deficit", "trade_deficit_pct_gdp": "Trade deficit"}),
    Figure("19.6", "pm.facts.net_foreign_assets()", "net foreign assets of the United States", "ch19/fig19-6.csv", {"niip_pct_gdp": "United States"}),
    Figure("20.1", "pm.facts.currency_value()", "price of one US dollar in yen and in euros", "ch20/fig20-1.csv", {"yen_per_usd": "Japan", "eur_per_usd": "Euro area"}),
    Figure("20.3", "pm.facts.real_exchange_rate()", "real exchange rate of Japan", "ch20/fig20-3.csv", {"rer_jpn": "Japan"}),
    Figure("20.6", 'pm.facts.currency_value("United Kingdom", start=1791)', "price of one US dollar in pounds since 1791", "ch20/fig20-6.csv", {"gbp_per_usd": "United Kingdom"}),
    Figure("20.8", 'pm.facts.currency_value(["Argentina", "South Korea", "Mexico", "Indonesia"], measure="value", form="index", start=1991)', "value of four currencies in dollars, before and after a crisis", "ch20/fig20-8.csv",
           {"argentina": "Argentina", "korea": "South Korea", "mexico": "Mexico", "indonesia": "Indonesia"}),
    Figure("20.11", "pm.facts.current_account()", "current account of six countries of the euro area, averages of four periods", "ch20/fig20-11.csv",
           {"ca_gdp_1993_1997": "1993 to 1997", "ca_gdp_2003_2007": "2003 to 2007", "ca_gdp_2008_2011": "2008 to 2011", "ca_gdp_2021_2025": "2021 to 2025"}),
]  # fmt: skip
