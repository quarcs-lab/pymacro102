# Data in pymacro102

The files come from public databases. `tools/build_data.py` writes them from the data of the book *Data Science and Macroeconomic Models* (Macro 102), with short English names of the countries.

## growth.csv

- **What it holds:** GDP per person in US dollars of 2021 (`gdp_per_person`) and gross investment in percent of GDP (`investment_rate`), for 185 countries, from 1950 to 2023. Some countries begin later.
- **Used in:** the graphs "convergence" and "investment" of `pm.solow()`, Figures 5.8, 5.9, and 5.10 of the book.
- **Source:** Penn World Table 11.0. Feenstra, Robert C., Robert Inklaar, and Marcel P. Timmer (2015), "The Next Generation of the Penn World Table", American Economic Review 105(10), 3150-3182. https://doi.org/10.34894/FABVLR
- **License:** Creative Commons Attribution 4.0 (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/

## capital_output.csv

- **What it holds:** the average investment rate from 1990 to 2023 and the capital-output ratio in 2023, for 110 countries.
- **Used in:** the graph "capital output" of `pm.solow()`, Figure 5.3 of the book.
- **Source:** Penn World Table 11.0, as above. The capital stock is an estimate of the book: perpetual inventory, with a depreciation rate of 5 percent for every country. It is not the capital stock of the Penn World Table.
- **License:** CC BY 4.0, as above.

## accounting.csv

- **What it holds:** output, capital, workers, hours of work, and human capital, by country and year, from 1970 to 2023. Growth over the years uses the columns in constant national prices (`gdp`, `capital`), and comparisons of countries use the columns in international prices (`output`, `output_now`, `capital_now`).
- **Used in:** `pm.growth_accounting()` and `pm.development_accounting()`, Appendix D of the book.
- **Source:** Penn World Table 11.0, as above. The numbers have five digits.
- **License:** CC BY 4.0, as above.

## catching_up.csv

- **What it holds:** GDP per person in US dollars of 2017, for 84 countries with complete data from 1960 to 2019.
- **Used in:** the graph "countries" of `pm.convergence()`, Appendix E of the book.
- **Source:** Penn World Table 10.0. Feenstra, Inklaar, and Timmer (2015), as above.
- **License:** CC BY 4.0, as above.

## oecd.csv

- **What it holds:** the 38 members of the OECD, the year in which each one joined, and a mark for the 24 members of Figure 5.8.
- **Source:** OECD, Members and partners, https://www.oecd.org/en/about/members-partners.html

## Changes to the sources

- The names of some countries are shorter, such as Bolivia, South Korea, and Türkiye.
- The graphs leave out Venezuela, because hyperinflation broke its price data in 2023. The tables keep it.
