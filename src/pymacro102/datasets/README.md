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
- **What was calculated:** nothing but the rounding. The yearly money growth is the series of `money.csv`, with the same four values left out. When the deflator of a country jumps because of a new base of its national accounts, the models use consumer prices in that year, and `.sources()` says so. The file keeps the number of the source.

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
- **Yearly money growth:** series `FM.LBL.BMNY.ZG` of the World Bank, read on December 29, 2026, in `tools/data/broad_money_growth.csv`. For 146 of its 150 countries, the average and the number of years agree with the file of the book. The other four changed later at the World Bank. The four new values (Guinea-Bissau 1990, Grenada 2024 and 2025, Liberia 2025) are left out, so the data stay as old as the ones of the book. The two values for Grenada, −91 and +1,169 percent, are a break in the series and no real growth.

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

- **What it holds:** the region and the income level of 217 countries, and True for the members of the OECD, the G7, the G20, and the euro area. The groups are the ones of 2026, also when the data are about earlier years. The European Union and the African Union belong to the G20 too, but they are no countries.
- **Used in:** the argument `countries=` of `pm.relationship()`, such as `countries="South Asia"` or `countries="low income"`.
- **Sources:** World Bank, list of economies with their regions and income levels, https://api.worldbank.org/v2/country. The members of the clubs come from their own websites, through the tables of the book.
- **License:** CC BY 4.0 for the list of the World Bank, as above.
- **What was calculated:** nothing. The name "Middle East, North Africa, Afghanistan and Pakistan" is shortened to "Middle East and North Africa", and it still includes Afghanistan and Pakistan.

## What is left out

- **Global Macro Database:** its terms do not allow a copy inside another product.
- **Jordà-Schularick-Taylor Macrohistory Database:** CC BY-NC-SA 4.0 does not allow commercial use, and a library with an open license cannot promise this.
- **External Wealth of Nations, the Big Mac index of The Economist, and the data of Acemoglu, Johnson, and Robinson (2001):** we found no license that allows a copy.
- **Forecasts** of the World Economic Outlook: the library shows only years that are over.

## Changes to the sources

- The names of some countries are shorter, such as Bolivia, South Korea, and Türkiye.
- The graphs leave out Venezuela, because hyperinflation broke its price data in 2023. The tables keep it.
