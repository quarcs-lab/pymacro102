# Data in pymacro102

The files come from public databases. `tools/build_data.py` writes them from the data of the book *Data Science and Macroeconomic Models* (Macro 102), with short English names of the countries.

There are two kinds of files:

- **The table behind `country=`:** `penn.csv`, `world_bank.csv`, `imf.csv`, `rates.csv`, and the columns of `united_states.csv`. The library puts them together as `pm.data("countries")`, with one row for each country and year. `pm.data("variables")` lists the 43 variables with their units and sources.
- **Tables for one figure or one model:** all other files.

`src/pymacro102/_sources.py` makes the first kind, and `pm.data("countries", latest=True)` uses the same code with the newest files of the book. All numbers of these four files have five significant digits. The last whole year is 2025, and forecasts are left out. A year without a number stays empty.

## penn.csv

- **What it holds:** 13 variables for 185 countries, from 1950 to 2023: population, GDP per person, the investment rate, human capital, the price level, the exchange rate, productivity over the years (`productivity`), productivity compared with the United States (`productivity_level`), the labor share, real GDP, the capital stock, workers, and capital per person.
- **Which prices:** `real_gdp`, `real_capital`, and `productivity` are in national prices, for the growth of one country. `gdp_per_person`, `capital_per_person`, and `productivity_level` are in purchasing power parities (PPPs), for comparing countries. Amounts are in US dollars of 2021.
- **Used in:** `pm.growth()`, `pm.production()`, `pm.solow()`, `pm.romer()`, `pm.solow_romer()`, `pm.dsge()`, `pm.consumption()`, `pm.investment()`, `pm.exchange_rate()`, `pm.purchasing_power()`, `pm.currency_peg()`, `pm.convergence()`, `pm.augmented_solow()`, the three functions for data analysis, and others.
- **Source:** Penn World Table 11.0, as below.
- **License:** CC BY 4.0, as below.
- **What was calculated:** the price level of each country is divided by the one of the United States in the same year. `capital_per_person` is an estimate of the book, by perpetual inventory with a depreciation rate of 5 percent, and not the capital stock of the Penn World Table.

## world_bank.csv

- **What it holds:** inflation of consumer prices, inflation of the GDP deflator, the growth of broad money, the shares of consumption, investment, government consumption, net exports, exports, and imports in GDP, and the employment rate, for up to 213 countries, from 1960 to 2025. Money growth begins in 1990, and the employment rate in 1991.
- **Used in:** `pm.gdp_expenditure()`, `pm.quantity_theory()`, `pm.fisher()`, `pm.phillips_curve()`, `pm.as_ad()`, `pm.labor_market()`, `pm.trade()`, `pm.open_economy()`, `pm.government_debt()`, `pm.foreign_debt()`, and others.
- **Source:** World Bank, World Development Indicators. https://datacatalog.worldbank.org/search/dataset/0037712 . The employment rate is an estimate of the International Labour Organization in the same database.
- **License:** CC BY 4.0, as below.
- **What was calculated:** nothing but the rounding. The yearly money growth is the series of `money.csv`, with the same values left out. When the deflator of a country jumps because of a new base of its national accounts, the models use consumer prices in that year, and `.sources()` says so. The file keeps the number of the source.

## imf.csv

- **What it holds:** the growth of real GDP, the unemployment rate, the budget balance, the primary balance, revenue, spending, gross and net debt of the general government, the current account, national saving, and total investment, for up to 197 countries, from 1980 to 2025. All of them are in percent, and most of them in percent of GDP.
- **Used in:** `pm.bathtub()`, `pm.okun_law()`, `pm.seigniorage()`, `pm.government_debt()`, `pm.saving_and_investment()`, `pm.foreign_debt()`, `pm.country_profile()`, and others.
- **Source:** International Monetary Fund, World Economic Outlook Database, October 2026. https://data.imf.org/en/datasets/IMF.RES:WEO
- **License:** the terms of the IMF. When you use these data, write "Source: International Monetary Fund, World Economic Outlook Database, October 2026". **Commercial reuse needs the permission of the IMF.** The MIT license of the code does not change this.
- **What was calculated:** nothing but the rounding. Forecasts, groups of countries, and estimates that the book adds for Bolivia are left out.

## rates.csv

- **What it holds:** short-run output (`output_gap`), the short-term interest rate, the policy rate, core inflation, the saving rate of households, the corporate tax rate, real share prices, and base money. Few countries have them: 51 have a short-term rate, 39 have short-run output, and two have base money.
- **Used in:** `pm.taylor_rule()`, `pm.is_curve()`, `pm.is_mp()`, `pm.fisher()`, `pm.consumption()`, `pm.investment()`, `pm.stock_price()`, `pm.seigniorage()`, `pm.deflationary_spiral()`, `pm.open_economy()`, and others.
- **Sources:** OECD, Economic Outlook 119 (June 2026), for short-run output and short-term rates. Bank for International Settlements, central bank policy rates, for the policy rate. OECD, consumer prices without food and energy, for core inflation. OECD, National Accounts at a Glance, for the saving of households. OECD, Corporate Tax Statistics, for the tax rate of the central government. OECD, Main Economic Indicators, for share prices, divided by the consumer prices of the BIS. Board of Governors of the Federal Reserve System, through FRED, for the currency of the United States. Banco Central de Bolivia, through the International Monetary Fund, for the interest rate between banks and the base money of Bolivia.
- **License:** the OECD and the BIS allow the use of their data with a citation. The data of the Federal Reserve are in the public domain. The ones of Bolivia follow the terms of the IMF, as above.
- **What was calculated:** averages of months or quarters, and only for whole years. Base money is in percent of GDP: currency in the United States, as the average of the year, and base money at the end of the year in Bolivia.
- **The United States:** `pm.data("countries")` takes short-run output, unemployment, and the natural rate of unemployment from `united_states.csv`, because these series are longer. Its interest rates come from the Federal Reserve, and its core inflation from the Bureau of Economic Analysis.

## external.csv

- **What it holds:** the external accounts of 202 countries, from 1970 to 2025, in billions of US dollars: reserves without gold (`reserves`) and with gold, short-term foreign debt, the items of the current account, the capital account, the items of the financial account, errors and omissions, and GDP. Also the current account in percent of GDP, and the growth of real GDP.
- **Used in:** `pm.debt_run()`, `pm.facts.international_reserves()`, `pm.facts.balance_of_payments()`, `pm.facts.short_term_debt_and_reserves()`, and `pm.facts.currency_crises()`.
- **Source:** World Bank, World Development Indicators, December 2026. https://datacatalog.worldbank.org/search/dataset/0037712
- **License:** CC BY 4.0, as below.
- **What was calculated:** the amounts are divided by one billion. `tools/fetch_world_bank.py` reads the series, and `tools/build_external.py` writes the file.
- **What was corrected:** the World Bank has no gold in the reserves of Bolivia for 2025 yet, so the total is the one of the Central Bank of Bolivia, 3.713 billion dollars. When the total with gold is equal to the one without it, although the country has much gold in the years before and after, the total is left empty. An example is Chile from 1983 to 1985.

## big_mac.csv

- **What it holds:** the price of a Big Mac in the currency of each country, the exchange rate, and GDP per person in dollars, for 55 countries and the euro area, from April 2000 to July 2026, once or twice a year.
- **Used in:** `pm.facts.big_mac_index()`.
- **Source:** The Economist, Big Mac index. https://github.com/TheEconomist/big-mac-data
- **License:** CC BY 4.0, as below.
- **What was calculated:** nothing in the file. The library calculates the index itself. The adjusted index is the one of The Economist.

## book

The folder `book` has copies of files from [the data folder of the book](https://github.com/quarcs-lab/macro102-site/tree/main/data), for the functions of `pm.facts`. `tools/build_facts.py` makes the copies, and nothing in them is changed. The README of each chapter in that folder says how the file was made. The sources:

- Bank for International Settlements, central bank policy rates; for the United States, Board of Governors of the Federal Reserve System, through FRED: `ch12/policy_rates_monthly.csv`
- Bank for International Settlements, central bank total assets; for Bolivia, Banco Central de Bolivia, through the International Monetary Fund, and World Bank, World Development Indicators, CC BY 4.0: `ch14/cb_assets_world.csv`
- Bank for International Settlements, consumer prices; OECD Data Explorer; Eurostat; International Monetary Fund, Consumer Price Index; and U.S. Bureau of Labor Statistics, through FRED: `ch12/cpi_monthly.csv`
- Bank for International Settlements, residential property prices: `ch10/house_prices_panel.csv`
- Bank for International Settlements, total credit statistics: `ch16/household_debt.csv`
- Board of Governors of the Federal Reserve System, through FRED: `ch12/fig12-2.csv`, `ch14/fig14-6.csv`, `ch14/fig14-9.csv`, `ch16/fig16-5.csv`, `ch20/fx_monthly.csv`
- Board of Governors of the Federal Reserve System, through FRED, and U.S. Bureau of Economic Analysis: `ch16/fig16-3.csv`
- Board of Governors of the Federal Reserve System, through FRED, three-month Treasury bills; and U.S. Bureau of Labor Statistics, through FRED, consumer prices: `ch08/fig8-5.csv`
- Board of Governors of the Federal Reserve System, through FRED; the forecasts are calculated from the interest rates of U.S. Treasury bonds: `ch14/fig14-10.csv`
- Eurostat; OECD Data Explorer; International Monetary Fund, Consumer Price Index; and U.S. Bureau of Labor Statistics, through FRED: `ch10/inflation_panel.csv`
- International Labour Organization, modelled estimates, through the World Bank, World Development Indicators, CC BY 4.0: `ch01/employment_world.csv`
- International Monetary Fund, Fiscal Monitor: `ch12/government_spending.csv`
- International Monetary Fund, World Economic Outlook: `ch20/current_account_imf.csv`
- International Monetary Fund, World Economic Outlook; World Bank, World Development Indicators, CC BY 4.0: `ch19/twin_deficits_world.csv`
- Maddison Project Database 2023 (Bolt and van Zanden 2024), CC BY 4.0: `ch03/maddison_longrun.csv`, `ch03/maddison_world.csv`
- OECD Data Explorer, Government at a Glance: `ch18/gov_spending.csv`
- OECD Data Explorer, financial balance sheets: `ch18/net_debt.csv`
- OECD Data Explorer, financial balance sheets, and OECD, Economic Outlook, for Japan before 2005: `ch18/fig18-4.csv`
- OECD Data Explorer, financial market statistics: `ch10/interbank_spreads_panel.csv`
- OECD Data Explorer, harmonised unemployment rates, through FRED: `ch07/unemployment_countries_monthly.csv`
- OECD Data Explorer, health statistics: `ch18/fig18-8.csv`, `ch18/health_spending.csv`
- OECD Data Explorer, household dashboard: `ch12/household_quarterly.csv`
- OECD Data Explorer, national accounts: `ch16/household_wealth.csv`, `ch16/saving_rates.csv`, `ch17/investment_components.csv`, `ch18/gov_finance.csv`
- OECD Data Explorer, share prices; and International Monetary Fund, consumer prices: `ch10/share_prices_panel.csv`
- OECD, Economic Outlook: `ch09/employment_quarterly.csv`, `ch13/output_gaps_oecd.csv`, `ch20/debt.csv`
- OECD, Economic Outlook; for Bolivia World Bank, World Development Indicators, CC BY 4.0: `ch14/potential_world.csv`
- OECD, Education at a Glance: `ch07/college_premium_countries.csv`
- OECD, Main Economic Indicators, share prices, through FRED; and Bank for International Settlements, consumer prices: `ch04/share_prices.csv`
- OECD, Main Economic Indicators, through FRED: `ch20/fig20-9.csv`
- OECD, Main Economic Indicators, through FRED; and Eurostat: `ch20/yields_monthly.csv`
- OECD, Productivity Database: `ch20/ulc_oecd.csv`
- OECD, Quarterly National Accounts: `ch10/gdp_quarterly_panel.csv`
- Our World in Data, from the World Health Organization, CC BY 4.0; OECD, Quarterly National Accounts: `ch10/fig10-5.csv`
- Penn World Table 10.0 (Feenstra, Inklaar, and Timmer 2015), CC BY 4.0: `appE/pwt100_convergence.csv`
- Penn World Table 11.0 (Feenstra, Inklaar, and Timmer 2015), CC BY 4.0: `appD/pwt_accounting.csv`, `ch02/labor_share_world.csv`, `ch03/pwt_income.csv`, `ch05/fig5-10.csv`, `ch05/fig5-3.csv`, `ch05/pwt_panel.csv`, `ch06/gdp_pc_countries.csv`, `ch19/pwt_trade_world.csv`, `ch20/rer_pwt.csv`, `ch20/tfp_pwt.csv`
- Penn World Table 11.0 (Feenstra, Inklaar, and Timmer 2015), CC BY 4.0, with the capital stock of the book: `ch04/pwt_production.csv`
- U.S. Bureau of Economic Analysis, through FRED: `ch02/fig2-3.csv`, `ch02/fig2-4.csv`, `ch02/fig2-5.csv`, `ch11/spending_quarterly.csv`, `ch12/fig12-17.csv`, `ch16/fig16-4.csv`, `ch17/fig17-4.csv`, `ch18/fig18-5.csv`, `ch19/fig19-1.csv`, `ch19/fig19-2.csv`, `ch19/fig19-5.csv`, `ch19/fig19-6.csv`
- U.S. Bureau of Economic Analysis, through FRED, and before 1929 Maddison Project Database 2023 (Bolt and van Zanden 2024), CC BY 4.0: `ch03/fig3-2.csv`, `ch03/fig3-9.csv`
- U.S. Bureau of Economic Analysis, through FRED, and before 1929 Maddison Project Database 2023 (Bolt and van Zanden 2024), CC BY 4.0. Potential income: U.S. Congressional Budget Office, and before 1949 a trend: `ch01/fig1-7.csv`
- U.S. Bureau of Economic Analysis, through FRED; U.S. Congressional Budget Office: `ch09/fig9-2.csv`, `ch09/fig9-3.csv`, `ch14/fig14-5.csv`
- U.S. Bureau of Economic Analysis, through FRED; U.S. Congressional Budget Office; U.S. Bureau of Labor Statistics, through FRED: `ch09/fig9-8.csv`, `ch13/fig13-17.csv`
- U.S. Bureau of Labor Statistics, through FRED: `ch07/fig7-1.csv`, `ch07/fig7-10.csv`, `ch07/fig7-2.csv`, `ch08/fig8-1.csv`, `ch09/fig9-4.csv`, `ch09/payroll_employment.csv`, `ch14/fig14-11.csv`
- U.S. Bureau of Labor Statistics, through FRED; U.S. Congressional Budget Office, letter of February 11, 2009: `ch11/fig11-6.csv`
- U.S. Department of the Treasury, High Quality Market corporate bond yield curve; and Board of Governors of the Federal Reserve System, through FRED: `ch14/fig14-1.csv`. FRED labels both series as public domain and asks for a citation
- U.S. Department of the Treasury, daily par yield curve rates: `ch12/fig12-6.csv`, `ch12/yield_curves_monthly.csv`
- U.S. Office of Management and Budget, Historical Tables: `ch18/fig18-1.csv`, `ch18/fig18-2.csv`
- U.S. Office of Management and Budget, Historical Tables, and U.S. Congressional Budget Office: `ch18/fig18-6.csv`, `ch18/fig18-7.csv`
- U.S. Office of Management and Budget, through FRED: `ch12/fig12-16.csv`
- World Bank, World Development Indicators, CC BY 4.0; and Corsetti, Pesenti, and Roubini, "What Caused the Asian Currency and Financial Crisis?" (1998), Table 36: `appJ/short_term_debt.csv`, `appK/short_term_debt.csv`
- World Bank, Global Financial Development Database, CC BY 4.0; and World Bank, World Development Indicators, CC BY 4.0: `ch20/credit_wdi.csv`
- World Bank, World Development Indicators, CC BY 4.0: `appD/nat_res_rents.csv`, `ch02/deflator_world.csv`, `ch13/inflation_annual.csv`, `ch14/money_world.csv`, `ch14/potential_world.csv`, `ch16/bolivia.csv`, `ch17/investment_components.csv`, `ch19/wdi_trade.csv`
- World Bank, World Development Indicators, CC BY 4.0; for the United States, U.S. Bureau of Labor Statistics, through FRED: `ch12/inflation_annual.csv`

These files have no copy here, because we found no permission for one. `pm.facts` reads them from the data folder of the book when a function needs them:

- Acemoglu, Johnson, and Robinson (2001): `appG/ajr2001.csv`
- Banco Central de Bolivia, through the IMF: `ch20/bolivia.csv`
- Banco Central de Bolivia, through the International Monetary Fund: `ch12/bolivia.csv`
- Banco Central de Bolivia, through the International Monetary Fund; and World Bank, World Development Indicators, CC BY 4.0: `ch08/bolivia.csv`
- Bank of England, A Millennium of Macroeconomic Data; UK Office for National Statistics; Jordà, Schularick, and Taylor, Macrohistory Database; and World Bank, World Development Indicators: `ch13/inflation_long_annual.csv`
- Economic Policy Institute, State of Working America Data Library: `ch07/fig7-8.csv`
- External Wealth of Nations (Lane and Milesi-Ferretti): `ch19/niip_world.csv`
- Federal Reserve Bank of Philadelphia, Survey of Professional Forecasters; U.S. Bureau of Labor Statistics, through FRED: `ch13/fig13-18.csv`
- Federal Reserve Bank of St. Louis, TED spread; and Board of Governors of the Federal Reserve System, commercial paper, through FRED: `ch10/fig10-3.csv`
- Instituto Nacional de Estadistica of Bolivia: `ch10/bolivia.csv`
- Instituto Nacional de Estadistica of Bolivia, through ILOSTAT: `ch07/bolivia.csv`
- International Labour Organization, ILOSTAT, modelled estimates: `ch07/manufacturing_countries.csv`
- International Monetary Fund, Public Finances in Modern History: `ch18/bolivia.csv`, `ch18/gross_debt.csv`
- International Monetary Fund, exchange rates: `ch20/fx_crises.csv`
- Jacks (2019), and World Bank, commodity prices, since 2021: `ch06/commodity_prices.csv`, `ch06/fig6-5.csv`
- John Fernald, Federal Reserve Bank of San Francisco: `ch15/fig15-1.csv`
- Jordà, Schularick, and Taylor, Macrohistory Database; MeasuringWorth, U.S. consumer prices; and Federal Reserve, M2, through FRED: `ch08/money_prices_panel.csv`
- Macrohistory Database (Jordà, Schularick, and Taylor): `ch20/fx_history.csv`
- Maddison Project Database 2023 (Bolt and van Zanden 2024), and for the first centuries Maddison (2010): `ch03/fig3-1.csv`
- Mankiw, Romer, and Weil (1992), data of their appendix: `appF/mrw1992.csv`
- Mankiw, Romer, and Weil (1992), table of their appendix, from the Penn World Table 4.0: `appF/mrw1992.csv`
- MeasuringWorth, dollar-pound exchange rate: `ch20/fig20-6.csv`
- National Statistics Institute of Bolivia, through the International Monetary Fund, Consumer Price Index: `ch10/bolivia.csv`
- Numbers of 1960 to 1985 from the Penn World Table 11.0 (Feenstra, Inklaar, and Timmer 2015), CC BY 4.0: `appF/pwt_mrw.csv`
- OECD, Economic Outlook and financial market statistics; World Bank, World Development Indicators, CC BY 4.0; and World Bank, Global Database of Inflation: `ch08/interest_rates_panel.csv`
- Piketty, Saez, and Zucman (2018), Distributional National Accounts: `ch07/fig7-12.csv`
- Robert Shiller, home price data, and S&P CoreLogic Case-Shiller index: `ch10/fig10-1.csv`
- Robert Shiller, stock market data: `ch14/fig14-7.csv`
- S&P 500 index: Robert Shiller, stock market data, and FRED; consumer prices: U.S. Bureau of Labor Statistics, through FRED: `ch04/fig4-3.csv`
- U.S. Bureau of Labor Statistics, through FRED; OECD Data Explorer; European Commission, AMECO database: `ch07/fig7-7.csv`
- World Bank, World Development Indicators, CC BY 4.0; earlier years: World Bank, Global Database of Inflation (Ha, Kose, and Ohnsorge): `ch08/inflation_panel.csv`
- World Health Organization, through the World Bank, World Development Indicators, CC BY 4.0: `ch18/bolivia.csv`
- World Inequality Database: `ch07/bolivia.csv`, `ch07/fig7-11.csv`, `ch07/percentile_growth_countries.csv`, `ch07/top01_share_countries.csv`

## schooling.csv

- **What it holds:** the investment rate, the growth of the population, the share of the people of working age who are in secondary school, and GDP per person in the first and the last year, for two periods: 1960 to 1985 and 1990 to 2023. Two columns mark oil producers and countries with fewer than 1 million people.
- **Used in:** the graph "data" of `pm.augmented_solow()`, and its investment rate in human capital, Appendix F of the book.
- **Sources:** Penn World Table 11.0, as below, and the World Development Indicators for the students in secondary schools.
- **License:** CC BY 4.0, as below.
- **What was calculated:** averages over each period. The column schooling_years counts the years with data on schooling, because many countries have gaps. The measure of schooling follows N. G. Mankiw, D. Romer, and D. N. Weil (1992).

## production.csv

- **What it holds:** GDP per person (`income`) and capital per person (`capital`), both relative to the United States in the same year, for the 111 countries with data since 1960, from 1980 to 2023. `pm.data("production")` adds `productivity`, which is income / capital^(1/3).
- **Used in:** the graphs "predicted income", "capital and income", and "productivity" of `pm.production()`, Figures 4.4 to 4.7 of the book.
- **Source:** Penn World Table 11.0, as below. The capital stock is an estimate of the book, by perpetual inventory with a depreciation rate of 5 percent. The first years of a country depend on a guess for its first stock, so the file starts in 1980.
- **License:** CC BY 4.0, as below.

## money.csv

- **What it holds:** the average growth of broad money and the average inflation of consumer prices, in percent a year, from 1990 to 2025, for 147 countries, with the number of years, the first year, and the last year behind both averages.
- **Which average:** the simple average of the yearly rates, as in the book. A few years of very high inflation count a lot in it. For Peru, the simple average of inflation is 247 percent, and the constant (compound) rate that gives the same rise of prices is 28 percent. Without very high inflation, the two are almost the same.
- **Used in:** the graph "countries" of `pm.quantity_theory()`, Figure 8.4 of the book.
- **Source:** World Bank, World Development Indicators, series FM.LBL.BMNY.ZG and FP.CPI.TOTL.ZG. https://datacatalog.worldbank.org/search/dataset/0037712
- **License:** CC BY 4.0, as below.
- **Difference from the book:** the book fills missing inflation rates from the Global Database of Inflation, and it shows 165 countries. That database states no license, so this file uses the World Development Indicators alone. The book also averages each series over all of its own years. Here, both averages of a country use the same years, the ones with a value for money growth and for inflation, and a country needs at least 20 of them. For Angola, the money series begins in 1996, after the very high inflation of the early 1990s, so inflation is 194 percent here and 320 percent with all years. Argentina, Venezuela, and Zimbabwe have fewer than 20 such years.
- **Yearly money growth:** series `FM.LBL.BMNY.ZG` of the World Bank, read on December 29, 2026, in `tools/data/broad_money_growth.csv`. For 146 of its 150 countries, the average and the number of years agree with the file of the book. The other four changed later at the World Bank. The four new values (Guinea-Bissau 1990, Grenada 2024 and 2025, Liberia 2025) are left out, so the data stay as old as the ones of the book. Three older values are left out too, because the statistics changed their definition of money in these years: the United Kingdom in 1992, Switzerland in 2000, and Japan in 2001. Japan has −17 percent here in 2001, and +3 percent in the Macrohistory Database. The two values for Grenada, −91 and +1,169 percent, are a break in the series and no real growth.

## united_states.csv

- **What it holds:** actual and potential GDP in trillions of US dollars of 2022, short-run output, inflation and its change, the unemployment rate, and the natural rate of unemployment, by year, from 1929 to 2025. The rates of prices and unemployment start in 1960. More columns hold nominal GDP and currency in billions of US dollars, inflation of the GDP deflator, broad money (M2) in billions of US dollars, and net foreign assets in percent of GDP at the end of the year.
- **Used in:** the graphs "united states" and "actual and potential" of `pm.okun_law()`, and the graph "united states" of `pm.phillips_curve()`, Figures 9.2, 9.3, 9.7, and 9.8 of the book. Also in all models with `country="United States"` that need short-run output or unemployment, in `pm.seigniorage()` for the velocity of currency, and in `pm.foreign_debt()` for the net foreign assets.
- **Sources, all through FRED, Federal Reserve Bank of St. Louis:** U.S. Bureau of Economic Analysis, real GDP (GDPCA, GDPC1) and the GDP deflator (A191RD3A086NBEA). U.S. Congressional Budget Office, potential GDP (GDPPOT) and the short-term natural rate of unemployment (NROUST). U.S. Bureau of Labor Statistics, consumer prices (CPIAUCSL) and the unemployment rate (UNRATE). Board of Governors of the Federal Reserve System, currency and M2. U.S. Bureau of Economic Analysis, net international investment position.
- **License:** public domain, as FRED states for each series. It asks for a citation.
- **What was calculated:** since 1960, short-run output is the average of the four quarters. The values of October 2025 do not exist, because the government was closed, and they lie between the two months beside it. Potential GDP before 1949 is an estimate of the book, a smooth trend, and its first years are not reliable.

## growth.csv

- **What it holds:** GDP per person in US dollars of 2021 (`gdp_per_person`) and gross investment in percent of GDP (`investment_rate`), for 185 countries, from 1950 to 2023. Some countries begin later. Some investment rates are not plausible, such as 9,672 percent in Bermuda. The table keeps them as in the source, and the graph "investment" leaves out rates below 0 or above 100 percent.
- **Used in:** the graphs "convergence" and "investment" of `pm.solow()`, Figures 5.8, 5.9, and 5.10 of the book.
- **Source:** Penn World Table 11.0. Feenstra, Robert C., Robert Inklaar, and Marcel P. Timmer (2015), "The Next Generation of the Penn World Table", American Economic Review 105(10), 3150-3182. https://doi.org/10.34894/FABVLR
- **License:** Creative Commons Attribution 4.0 (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/

## capital_output.csv

- **What it holds:** the average investment rate from 1990 to 2023 and the capital-output ratio in 2023, for 110 countries.
- **Used in:** the graph "capital output" of `pm.solow()`, Figure 5.3 of the book.
- **Source:** Penn World Table 11.0, as above. The capital stock is an estimate of the book: perpetual inventory, with a depreciation rate of 5 percent for every country. It is not the capital stock of the Penn World Table.
- **License:** CC BY 4.0, as above.

## accounting.csv

- **What it holds:** output, capital, workers, hours of work, and human capital, by country and year, from 1970 to 2023. Growth over the years uses the columns in constant national prices (`gdp`, `capital`), and comparisons of countries use the columns in international prices (`output`, `output_now`, `capital_now`). All of them are in millions of US dollars of 2021. International prices are purchasing power parities (PPPs). `output` uses chained PPPs, and `output_now` and `capital_now` use the current PPPs of each year. So "now" does not mean dollars of each year.
- **Used in:** `pm.growth_accounting()` and `pm.development_accounting()`, Appendix D of the book.
- **Source:** Penn World Table 11.0, as above. The numbers have five digits.
- **License:** CC BY 4.0, as above.

## catching_up.csv

- **What it holds:** GDP per person in US dollars of 2017, for 84 countries with complete data from 1960 to 2019. The book leaves out the oil producers, such as Ecuador and Nigeria, and the countries with fewer than 1 million people. Another sample can give another result.
- **Used in:** the graphs "countries" and "dispersion" of `pm.convergence()`, Appendix E of the book.
- **Source:** Penn World Table 10.0. Feenstra, Inklaar, and Timmer (2015), as above. https://doi.org/10.15141/S5Q94M
- **License:** CC BY 4.0, as above.

## oecd.csv

- **What it holds:** the 38 members of the OECD, the year in which each one joined, and a mark for the 24 members of Figure 5.8.
- **Source:** OECD, Members and partners, https://www.oecd.org/en/about/members-partners.html

## groups.csv

- **Used in:** the names of groups in `pm.facts` and in `pm.relationship()`. `pm.data("groups")` shows the table.
- **What it holds:** the region and the income level of 217 countries, and True for the members of the OECD, the G7, the G20, and the euro area. The groups are the ones of 2026, also when the data are about earlier years. The European Union and the African Union belong to the G20 too, but they are no countries.
- **Used in:** the argument `countries=` of `pm.relationship()`, such as `countries="South Asia"` or `countries="low income"`.
- **Sources:** World Bank, list of economies with their regions and income levels, https://api.worldbank.org/v2/country. The members of the clubs come from their own websites, through the tables of the book.
- **License:** CC BY 4.0 for the list of the World Bank, as above.
- **What was calculated:** nothing. The name "Middle East, North Africa, Afghanistan and Pakistan" is shortened to "Middle East and North Africa", and it still includes Afghanistan and Pakistan.

## What is left out

- **Global Macro Database:** its terms do not allow a copy inside another product.
- **Jordà-Schularick-Taylor Macrohistory Database:** CC BY-NC-SA 4.0 does not allow commercial use, and a library with an open license cannot promise this.
- **External Wealth of Nations, and the data of Acemoglu, Johnson, and Robinson (2001):** we found no license that allows a copy.
- **Forecasts** of the World Economic Outlook: the library shows only years that are over.

## Changes to the sources

- The names of some countries are shorter, such as Bolivia, South Korea, and Türkiye.
- The graphs leave out Venezuela, because hyperinflation broke its price data in 2023. The tables keep it.
