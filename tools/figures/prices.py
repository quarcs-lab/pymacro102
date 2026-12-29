from figures import Figure

ALOUD = "The book has 100 times the change of the logarithm. The library has the change in percent, which is a little larger when inflation is high."

FIGURES = [
    Figure("1.3", 'pm.facts.inflation(["United States", "United Kingdom", "Euro area", "Japan"])', "inflation in four economies", "ch01/fig1-3.csv",
           {"inflation_us": "United States", "inflation_uk": "United Kingdom", "inflation_euro_area": "Euro area", "inflation_japan": "Japan"}, near=0.03),
    Figure("2.4", "pm.facts.price_level()", "the price level in the United States", "ch02/fig2-4.csv", {"gdp_deflator_2012_100": "United States"}),
    Figure("2.5", 'pm.facts.inflation(measure="GDP deflator")', "inflation of the GDP deflator in the United States", "ch02/fig2-5.csv", {"inflation_gdpdef": "United States"}),
    Figure("8.1", "pm.facts.inflation()", "inflation in the United States", "ch08/fig8-1.csv", {"inflation_cpi": "United States"}),
    Figure("8.2", "pm.facts.countries_with_high_inflation()", "the share of countries with inflation above 25 percent", "ch08/fig8-2.csv", {"share_above_25_pct": "share of countries", "n_countries": "share of countries, number of countries"}, near=0.01),
    Figure("8.3", 'pm.facts.money_growth_and_inflation(by="decade")', "money growth and inflation in the decades of the United States", "ch08/fig8-3.csv", {"money_growth": "money_growth", "inflation": "inflation"}),
    Figure("8.4", "pm.facts.money_growth_and_inflation()", "money growth and inflation in 165 countries", "ch08/fig8-4.csv", {"money_growth_1990_2025": "money_growth", "inflation_1990_2025": "inflation"}, near=0.06,
           without=("Canada", "United Kingdom", "Japan", "Switzerland"), differs="The library leaves out single years in which the statistics of a country have a new definition of money: 2020 in Bolivia, 2001 in Japan, 2001 and 2007 in Canada, 1992 in the United Kingdom, and 2000 in Switzerland. So their averages differ from the ones of the book."),
    Figure("8.6", 'pm.facts.inflation(["Argentina", "Brazil", "Russia"], start=1970)', "high inflation in three countries", "ch08/fig8-6.csv", {"argentina": "Argentina", "brazil": "Brazil", "russia": "Russia"}, differs="The library also has Brazil from 1970 to 1980."),
    Figure("8.7", 'pm.facts.inflation(["Mexico", "Nigeria", "Venezuela"])', "inflation in Mexico, Nigeria, and Venezuela", "ch08/fig8-7.csv", {"mexico": "Mexico", "nigeria": "Nigeria", "venezuela": "Venezuela"}, differs="The library has Venezuela from 1970, and the book from 2009."),
    Figure("9.5", "pm.facts.inflation()", "inflation in the United States", "ch09/fig9-5.csv", {"inflation_cpi": "United States"}, near=0.02),
    Figure("10.10", 'pm.facts.inflation(["United States", "United Kingdom", "Euro area"], start="2015-01")', "inflation in each month in three economies", differs=ALOUD),
    Figure("10.11", 'pm.facts.inflation(["United States", "United Kingdom", "Euro area"], start="2015-01", measure="core")', "inflation without energy and food in three economies", differs=ALOUD),
    Figure("12.9", "pm.facts.inflation()", "inflation in the United States", "ch12/fig12-9.csv", {"inflation_cpi": "United States"}),
    Figure("12.15", 'pm.facts.inflation(measure=["consumer prices", "core"], start="2020-01")', "inflation with and without energy and food in the United States", "ch12/fig12-15.csv", {"inflation_all": "Inflation", "inflation_core": "Core inflation"}, near=0.04,
           differs="The book has numbers that are adjusted for the seasons, and the library has the numbers without this adjustment. They differ by less than 0.2 points."),
    Figure("13.19", 'pm.facts.inflation(["United States", "United Kingdom", "Euro area", "Japan"])', "inflation in four economies", "ch13/fig13-19.csv",
           {"inflation_us": "United States", "inflation_uk": "United Kingdom", "inflation_euro_area": "Euro area", "inflation_japan": "Japan"}, near=0.07, differs="The book takes some of these numbers from the OECD, and the library takes them from the World Bank, and for the United States from the Bureau of Labor Statistics. They differ by less than 0.2 points."),
    Figure("13.21", "pm.facts.inflation_over_centuries()", "average inflation in the United Kingdom since 1737", "ch13/fig13-21.csv", {"avg_inflation": "United Kingdom"}),
    Figure("14.6", "pm.facts.money_growth()", "growth of currency, M1, and M2 in the United States", "ch14/fig14-6.csv", {"currency": "Currency", "m1": "M1", "m2": "M2"}, differs="M1 has no numbers from May 2020 to April 2021, because savings deposits became a part of it."),
    Figure("20.2", 'pm.facts.inflation(["United States", "Japan"])', "inflation in the United States and Japan", "ch20/fig20-2.csv", {"inflation_us": "United States", "inflation_jpn": "Japan"}, near=0.03, differs="The library has one more year for the United States."),
]
