# Data in pymacro102

The files come from public databases. `tools/build_data.py` writes them from the data of the book *Data Science and Macroeconomic Models* (Macro 102), with short English names of the countries.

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

- **What it holds:** actual and potential GDP in trillions of US dollars of 2022, short-run output, inflation and its change, the unemployment rate, and the natural rate of unemployment, by year, from 1929 to 2025. The rates of prices and unemployment start in 1960.
- **Used in:** the graphs "united states" and "actual and potential" of `pm.okun_law()`, and the graph "united states" of `pm.phillips_curve()`, Figures 9.2, 9.3, 9.7, and 9.8 of the book.
- **Sources, all through FRED, Federal Reserve Bank of St. Louis:** U.S. Bureau of Economic Analysis, real GDP (GDPCA, GDPC1) and the GDP deflator (A191RD3A086NBEA). U.S. Congressional Budget Office, potential GDP (GDPPOT) and the short-term natural rate of unemployment (NROUST). U.S. Bureau of Labor Statistics, consumer prices (CPIAUCSL) and the unemployment rate (UNRATE).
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

## Changes to the sources

- The names of some countries are shorter, such as Bolivia, South Korea, and Türkiye.
- The graphs leave out Venezuela, because hyperinflation broke its price data in 2023. The tables keep it.
