"""True data in the accounts of a country, in the policy rule, and in the prices of two countries: Chapters 2, 13, and 18 to 20."""

from shapes import TrueData

PAGES: dict[str, TrueData] = {}

PAGES["gdp_expenditure"] = TrueData(
    call='bolivia = pm.gdp_expenditure(country="Bolivia")',
    sets="""With `country=`, the data set all four numbers: **consumption**, **investment**, **government consumption**, and **net exports**, each in percent of GDP. They come from the World Development Indicators of the World Bank, for 186 countries. `year=` chooses the year. Without it, you get the last year with data.

Two differences to the textbook matter. G is only what the government **consumes**, such as the work of teachers. A new public road is in the investment. And in some countries, the four shares do not add to 100, because statistical offices measure production and expenditure in different ways. `.sources()` says it when this happens, and the graph compares the spending of the country with the sum of the four shares.""",
    graphs=[
        ("The four parts of the GDP of Bolivia", "All numbers are in percent of GDP.", "bolivia.plot()"),
        ("The shares over the years", "Every country of the list works. Look at the years in which net exports change their sign.", 'bolivia.plot("data")'),
        ("Another year", "The same country in the year 2000.", 'pm.gdp_expenditure(country="Bolivia", year=2000).table()'),
        ("Two real countries", "Japan and Bolivia, side by side.", 'bolivia.compare(pm.gdp_expenditure(country="Japan"))'),
    ],
    own="""my_region = {
    "year": [2021, 2022, 2023],
    "consumption": [66.0, 65.1, 64.8],     # percent of GDP
    "investment": [19.2, 20.4, 21.0],      # percent of GDP, private and public
    "government": [16.0, 15.5, 15.2],      # percent of GDP, consumption of the government
    "net_exports": [-1.2, -1.0, -1.0],     # percent of GDP
}
pm.gdp_expenditure(data=my_region, country="My region").sources()""",
    own_words="Your table needs all four columns. Your region then also stands in the list of the graph \"data\".",
    care="These are shares at the prices of each year. When the share of investment falls, investment can still grow: it only grew more slowly than GDP, or its prices rose less. When the four shares are far from 100 together, as in Turkmenistan, the numbers have a large error, and the text of the graph warns you.",
)

PAGES["taylor_rule"] = TrueData(
    call='us = pm.taylor_rule(country="United States")',
    sets="""With `country=`, the data set two numbers: **inflation** and **short-run output** of one year. `year=` chooses it, and without it you get the last year that also has the interest rate of the central bank. For Germany, this is 1998, the year before the euro. The four numbers of the rule stay the ones of John Taylor. They are not the target or the response of a real central bank, so change them when you know better ones.

- **Inflation:** core inflation, without food and energy, when the data have it for this country and this year. Otherwise, it is headline inflation. `inflation="headline"` or `inflation="core"` chooses one of them.
- **Short-run output:** the estimate of the U.S. Congressional Budget Office or of the OECD. For other countries, the library compares real GDP with its own trend, and `.sources()` says so.
- **The central bank:** the average policy rate of the year. It is no number of the rule, but the graphs show it beside the rule. The data have no policy rate for Bolivia, so there it is the interest rate between banks.""",
    graphs=[
        ("The rule and the central bank in one year", "The square is what the central bank did. The point is what the rule says.", 'pm.taylor_rule(country="United States", year=2022).plot()'),
        ("The rule and the central bank over the years", "Move the four numbers of the rule. The text says how far the two lines are from each other.", 'us.plot("data")'),
        ("The rule without short-run output", "With x = 0, this is equation (10) of the book.", 'pm.taylor_rule(country="United States", x=0).plot("data")'),
        ("A country without an official estimate", "Here, short-run output is an estimate of this library.", 'pm.taylor_rule(country="Bolivia").sources()'),
    ],
    own="""my_country = {
    "year": [2019, 2020, 2021, 2022, 2023],
    "inflation": [2.1, 1.0, 3.8, 8.2, 5.0],         # percent a year
    "output_gap": [0.5, -4.8, -1.0, 1.2, 0.3],      # short-run output, percent of potential GDP
    "policy_rate": [2.0, 0.5, 0.5, 3.0, 5.5],       # percent, average of the year
}
pm.taylor_rule(data=my_country, country="My country").plot("data")""",
    own_words="With all three columns, your country stands in the list of the graph \"data\". The column policy_rate is only for the comparison.",
    care="A rate below the rule is not a mistake of the central bank. The bank knew other numbers when it decided, because GDP is corrected for years. It also looks at more than these two numbers. A country with a fixed exchange rate cannot follow such a rule at all, and the countries with the euro share one interest rate, so they are in the graph only until 1998.",
)

PAGES["saving_and_investment"] = TrueData(
    call='japan = pm.saving_and_investment(country="Japan")',
    sets="""With `country=`, the data set three numbers in percent of GDP: **investment**, the **budget balance** of the government, and **private saving**, which is national saving minus the budget balance. All of them come from one source, the World Economic Outlook of the International Monetary Fund, because series from different sources would not fit together. `year=` chooses the year.

The budget balance is not exactly the government saving of the book. The government also pays for roads and schools with its budget, and this public investment is a part of I. So the budget balance is lower than government saving, and the private part is higher by the same amount. The sum, national saving, is right.""",
    graphs=[
        ("From private saving to S − I", "The text compares S − I with the current account in the data. The current account is net exports and the income from abroad.", "japan.plot()"),
        ("Saving, investment, and the current account over the years", "The current account is the bar. It should be the distance between saving and investment.", 'japan.plot("data")'),
        ("The twin deficits", "Choose the United States. In which years do the budget and the current account move together, and in which years do they not?", 'japan.plot("data", country="United States")'),
        ("What if?", "Suppose the government had a balanced budget, and nothing else changed.", "japan.change(S_government=0).plot(steps=True)"),
    ],
    own="""my_country = {
    "year": [2021, 2022, 2023],
    "national_saving": [22.0, 21.4, 23.0],      # percent of GDP
    "total_investment": [24.1, 25.0, 24.2],     # percent of GDP, private and public
    "current_account": [-2.0, -3.4, -1.1],      # percent of GDP
    "budget_balance": [-5.1, -3.0, -2.2],       # percent of GDP, a deficit is below zero
}
pm.saving_and_investment(data=my_country, country="My country").sources()""",
    own_words="Your table needs all four columns, because the graph compares S − I with the current account.",
    care="In the data, S − I and the current account are not always equal, because saving, investment, and trade are measured in different ways. When they are far apart, as for Japan in 1981, the text goes by the current account, because it is the better measure of what a country lends to other countries. A jump in only one line can be a change of the statistics. And when two deficits rise in the same year, this does not show that one caused the other: a recession can raise the first one and lower the second one.",
)

PAGES["purchasing_power"] = TrueData(
    call='bolivia = pm.purchasing_power(country="Bolivia")',
    sets="""With `country=`, the data compare a country with the United States. Take a basket that costs **100 dollars** in the United States. P is the price of the same basket in the national currency, and E is the exchange rate. Both come from the Penn World Table, for 185 countries. `year=` chooses the year, up to 2023.

**Look at the direction of the exchange rate.** The column `exchange_rate` of the data is the national currency for one dollar, 6.91 bolivianos in 2023. In the book and in this model, E is the foreign money for one unit of own money, so it is one divided by this number. For the countries with the euro, the data count in euros in all years, also in the ones when people still paid with marks or francs.""",
    graphs=[
        ("The basket in Bolivia", "At the exchange rate of the year, the same basket costs much less than 100 dollars.", "bolivia.plot()"),
        ("Prices and income around the world", "Each point is a country. Prices are higher in richer countries, but many countries are far from the line.", 'bolivia.plot("data")'),
        ("Japan in two years", "In 1995, Japan was more expensive than the United States.", 'pm.purchasing_power(country="Japan", year=1995).compare(pm.purchasing_power(country="Japan", year=2023, name="Japan, 2023"))'),
        ("Another year for all countries", "The graph takes the year of the model.", 'pm.purchasing_power(country="Bolivia", year=2000).plot("data")'),
    ],
    own="""my_country = {
    "year": [2021, 2022, 2023],
    "price_level": [0.48, 0.46, 0.45],       # the United States is 1
    "exchange_rate": [20.0, 21.5, 22.1],     # national currency for one US dollar
}
pm.purchasing_power(data=my_country, country="My country").sources()""",
    own_words="With two more columns, `gdp_per_person` in US dollars of 2021 (PPPs) and `population` in millions, your country also stands in the graph \"data\".",
    care="A low price level does not say that a currency is too cheap. Many services never cross a border, and they cost less where wages are low. And the line in the graph describes a pattern: it does not show that income raises prices. When a country has a second exchange rate in the street, the official one makes its prices look too high.",
)
