from shapes import Study

PAGES: dict[str, Study] = {}

PAGES["investment_rate"] = Study(
    title="Investment rate",
    question="Which part of its output does a country use to build machines, houses, and roads?",
    idea="""The **investment rate** is investment divided by GDP, in percent. Investment is the purchase of new capital: machines, buildings, and roads. In the Solow model, it is the letter s. A country with a higher investment rate has more capital and more output per person in its steady state. But it also consumes a smaller part of what it produces.""",
    call="pm.facts.investment_rate().plot()",
    graphs=[
        ("Your own choice of countries", "**Predict:** was the investment rate of Chile above the one of Bolivia in all years since 1970?", 'pm.facts.investment_rate(["Bolivia", "Chile", "South Korea"], start=1970).plot()'),
        ("One country among the OECD", "**Predict:** Japan invested more than most members of the OECD in 1970. Is this still so today?", 'pm.facts.investment_rate("OECD", country="Japan", start=1960).plot()'),
        ("Averages of ten years", "Investment falls a lot in recessions. `average=10` shows the average of the last ten years, and this is closer to the constant rate of a model.", 'pm.facts.investment_rate(["Bolivia", "Japan", "China"], average=10, start=1970).plot()'),
        ("Two periods side by side", "Two years in round brackets are a period, and a list holds two of them. **Predict:** in which of these four countries did the investment rate fall?", 'pm.facts.investment_rate(["Bolivia", "Japan", "China", "Chile"], year=[(1970, 1979), (2010, 2019)]).plot()'),
        ("Regions of the world", "Each line is the median country of a region. **Predict:** which region invests the smallest part of its GDP today?", 'pm.facts.investment_rate("all", by="region", start=1970).plot()'),
        ("One year for all countries of a region", "The table `\"countries\"` puts the countries in order. For lines, there is also a table `\"years\"`, with one row for each year.", 'pm.facts.investment_rate("Latin America and Caribbean", year=2023).table("countries")'),
    ],
    own="""my_country = {
    "year": [2000, 2005, 2010, 2015, 2020],
    "investment_rate": [18.2, 19.5, 23.1, 22.4, 19.8],   # percent of GDP
}
pm.facts.investment_rate(country="My country", data=my_country).plot()""",
    own_words="The numbers are percent of GDP, so write 18.2 and not 0.182.",
    care=(
        "**Prices matter here.** These shares count goods at international prices. In poor countries, machines are expensive compared with other goods, so the investment rate at national prices is often higher.",
        "**Investment is not saving.** A country can also invest what foreigners save. The current account is the difference.",
        "**Investment is not the purchase of shares.** In macroeconomics, it is new capital, and not a financial asset that changes its owner.",
        "**A high rate does not prove fast growth.** Rich and fast growing countries also invest more because it pays there.",
    ),
    yours="Find the average investment rate of your country since 2000 with `year=(2000, 2023)`. Put it into the Solow model with `pm.solow(s=0.22)`, as a fraction and not in percent. How does the steady state change, compared with the usual numbers?",
)

PAGES["investment_and_capital"] = Study(
    title="Investment and the capital-output ratio",
    question="Do countries with a high investment rate have more capital for each unit of output?",
    idea="""The **capital-output ratio** says how many years of GDP the capital of a country is worth. The Solow model makes a clear prediction: in the steady state, this ratio is the investment rate divided by the depreciation rate. So countries that invest more should have a higher ratio. Each point is one country, and the graph tests this prediction.""",
    call="pm.facts.investment_and_capital().plot()",
    graphs=[
        ("Where is one country?", "`country=` marks a point. **Predict:** Bolivia invested about 14 percent of its GDP on average. Is this much or little, compared with the other countries?", 'pm.facts.investment_and_capital(country="Bolivia").plot()'),
        ("One region, and other years", "`start=` and `end=` choose the years of the average. The capital-output ratio is the one of the last year. **Predict:** is the pattern as clear as in the whole world?", 'pm.facts.investment_and_capital("Latin America and Caribbean", start=1970, end=2000).plot()'),
        ("How far is each country from the line?", "The first graph has the name `\"points\"`, and the graph `\"misses\"` shows the distance from the line. A country above zero has more capital than its investment rate suggests.", 'pm.facts.investment_and_capital().plot("misses")'),
        ("The slope as a number", "The table `\"line\"` has the slope and its interval. The table `\"outliers\"` has the countries far from the line, and `\"points\"` has all of them.", 'pm.facts.investment_and_capital().table("line")'),
    ],
    own="""my_region = {
    "country": ["North", "South", "East", "West", "Center", "Islands"],
    "investment_rate": [12, 16, 19, 23, 27, 31],                    # percent of GDP
    "capital_output_ratio": [1.6, 2.1, 2.2, 2.9, 3.1, 3.8],         # years of GDP
}
pm.facts.investment_and_capital(data=my_region).plot()""",
    own_words="One row for each country, and at least five countries.",
    care=(
        "**Capital comes from investment here.** The stock of capital is an estimate that adds up the investment of many years. So a part of the pattern comes from the way of measuring.",
        "**The model speaks about a steady state.** Many countries are on their way to it, so they stand above or below the line.",
        "**The best line and the line of the model are different.** This graph draws the line that fits the points. The line of the model begins at zero, and `pm.solow().plot(\"capital output\")` shows it.",
    ),
    yours="Find a country far above the line and a country far below it. What could explain the distance: a war, a boom, or fast growth of the population? Write down which data would help you to decide.",
)

PAGES["investment_and_income"] = Study(
    title="Investment and income",
    question="Are countries that invest more also richer?",
    idea="""The Solow model says that a country with a higher **investment rate** has a higher level of income per person in its steady state. A famous study by Mankiw, Romer, and Weil tested this in 1992, with 98 countries. The usual graph shows their data. You can also repeat it with the data of today, and see whether the pattern is still there. Appendix F of the book explains the study.""",
    call="pm.facts.investment_and_income().plot()",
    graphs=[
        ("Where is one country?", "**Predict:** in 1985, was Bolivia richer or poorer than its investment rate suggests?", 'pm.facts.investment_and_income(country="Bolivia").plot()'),
        ("The same question with new data", "The usual one is `measure=\"study of 1992\"`. `measure=\"today\"` takes the Penn World Table. **Predict:** does the line still rise?", 'pm.facts.investment_and_income(measure="today", country="Bolivia").plot()'),
        ("All countries, and your own years", "`\"all\"` also has small countries and oil producers. **Predict:** is the pattern clearer or less clear with them?", 'pm.facts.investment_and_income("all", start=1990, end=2023).plot()'),
        ("Did the old numbers change?", "`measure=\"investment, then and today\"` compares two releases of the data for the same countries and the same years. If they agreed perfectly, all points would stand on one line.", 'pm.facts.investment_and_income(measure="investment, then and today").plot()'),
        ("And the incomes?", "**Predict:** do the two releases agree better about income or about investment?", 'pm.facts.investment_and_income(measure="income, then and today").plot()'),
        ("Which countries are far from the line?", "The graph `\"points\"` is the first one, and the graph `\"misses\"` shows the distance from the line. The tables have the names `\"line\"`, `\"outliers\"`, and `\"points\"`.", 'pm.facts.investment_and_income(measure="today").plot("misses")'),
    ],
    own="""my_region = {
    "country": ["North", "South", "East", "West", "Center", "Islands"],
    "investment_rate": [9, 13, 17, 21, 26, 30],                       # percent of GDP
    "income": [1500, 4200, 6000, 14500, 21000, 38000],                # dollars for one person
}
pm.facts.investment_and_income(data=my_region).plot()""",
    own_words="One row for each country, and at least five countries.",
    care=(
        "**Income can also act on investment.** Rich countries can save more, and firms invest where they expect to sell. So the line is no measure of what an increase in investment would do.",
        "**A third variable can move both.** Good institutions and schooling can make a country rich and also attract investment.",
        "**Old data change.** Statistical offices correct their numbers, and international prices are measured again. A result that holds in only one release is weak.",
        "**The sample leaves out oil producers.** The study did so because oil is income from nature, and not from production.",
    ),
    yours="Draw the graph for two samples with `measure=\"today\"`: the usual countries, and the members of the OECD. Compare the two slopes and their intervals. Why could they differ?",
)

PAGES["sources_of_growth"] = Study(
    title="Sources of growth",
    question="Does a country grow because it has more machines, because more people work, or because it uses them better?",
    idea="""**Growth accounting** splits the growth of GDP into three parts: more **capital**, more **labor**, and more **productivity**. The first two come from the data. Productivity is what they leave over. The split matters, because growth from capital alone cannot last forever: capital has diminishing returns. Appendix D of the book explains the method.""",
    call="pm.facts.sources_of_growth().plot()",
    graphs=[
        ("One country, year by year", "The parts stand on top of each other, and together they are the growth of GDP. **Predict:** in Bolivia, is the largest part capital, labor, or productivity?", 'pm.facts.sources_of_growth("Bolivia").plot()'),
        ("Several countries", "With a list, each bar is an average of all years. This graph has the name `\"averages\"`. **Predict:** in which of the three countries did productivity give the largest part?", 'pm.facts.sources_of_growth(["Bolivia", "China", "Japan"], start=2000).plot("averages")'),
        ("Decades", "`by=\"decade\"` makes one bar for ten years. **Predict:** did the part of capital in South Korea become smaller over time?", 'pm.facts.sources_of_growth("South Korea", start=1970, by="decade").plot()'),
        ("Count hours instead of workers", "`measure=\"workers\"` is the usual one, `measure=\"hours\"` counts hours of work, and `measure=\"hours and schooling\"` also gives more weight to people with more schooling. **Predict:** in Japan, a worker works fewer hours than in 1970. Does the part of productivity get larger or smaller when labor counts hours?", 'pm.facts.sources_of_growth("Japan", start=1970, by="decade", measure="hours").plot()'),
        ("Another share of capital", "`alpha=` is the share of capital in income. With a larger share, the part of capital is larger and the part of labor is smaller. When capital grows faster than labor, as in Bolivia, less is left for productivity.", 'pm.facts.sources_of_growth("Bolivia", by="decade", alpha=0.45).plot()'),
        ("The numbers as a table", "The table `\"averages\"` has one row for each country, and the table `\"years\"` one row for each year. With several countries, `.plot(\"years\")` shows one country after the other.", 'pm.facts.sources_of_growth(["Bolivia", "China", "Japan"], start=2000).table("averages")'),
    ],
    own="""my_country = {
    "year": [2015, 2016, 2017, 2018, 2019, 2020],
    "real_gdp": [100, 103, 107, 110, 113, 106],          # at the prices of one year
    "real_capital": [250, 258, 267, 277, 286, 292],      # at the prices of one year
    "workers": [4.0, 4.1, 4.2, 4.3, 4.4, 4.2],           # millions
}
pm.facts.sources_of_growth(country="My country", data=my_country).plot()""",
    own_words="Only growth rates count here, so an index works as well as billions.",
    care=(
        "**Productivity is a leftover.** It holds new ideas, but also schooling, weather, recessions, and every error in the data.",
        "**Accounting is not a cause.** Better technology makes investment profitable, so a part of the growth of capital can come from productivity. The split does not show this.",
        "**The share of capital is a guess.** It is 0.33 for every country. The true number can be higher in countries with many natural resources.",
        "**Single years are noisy.** In a recession, machines stand still, and it looks as if productivity fell. Look at ten years or more.",
    ),
    yours="Split the growth of your country with `by=\"decade\"`. In which decade was productivity most important? Try `alpha=0.4`. Does your answer change?",
)

PAGES["sources_of_income_gaps"] = Study(
    title="Sources of income gaps",
    question="Why does a worker in a poor country produce so much less than a worker in the United States?",
    idea="""**Development accounting** compares countries in one year. It writes output per worker as a product of three terms: **capital**, **schooling**, and **productivity**, each compared with the United States. The term of capital is about the **capital-output ratio**: how much capital a country has for each unit of its output, and not for each worker. So a poor country can have a term above 1, although its workers have few machines. A term of 1 means that the country is equal to the United States in this respect. A term of 0.5 means that this alone would halve output. Output is the product of all three.""",
    call="pm.facts.sources_of_income_gaps().plot()",
    graphs=[
        ("Three countries", "The graph `\"terms\"` is the first one. **Predict:** in Bolivia, which of the three terms is farthest from 1?", 'pm.facts.sources_of_income_gaps(["Bolivia", "Chile", "Peru"]).plot()'),
        ("Every country at once", "The graph `\"shares\"` shows which part of the gap belongs to productivity, for each country. **Predict:** is this part above one half in most countries?", 'pm.facts.sources_of_income_gaps("all", country="Bolivia").plot("shares")'),
        ("The medians since 1970", "The graph `\"over time\"` follows the median country. **Predict:** did productivity become more or less important?", 'pm.facts.sources_of_income_gaps().plot("over time")'),
        ("Four ways to measure", "The graph `\"measures\"` compares the four values of `measure=`: `\"workers\"`, `\"hours\"`, `\"labor shares\"`, and `\"without natural resources\"`. If all four agree, the result does not depend on one choice.", 'pm.facts.sources_of_income_gaps().plot("measures")'),
        ("Hours instead of workers", "`measure=\"hours\"` compares output for each hour of work.", 'pm.facts.sources_of_income_gaps(["Bolivia", "Japan", "Chile"], measure="hours").plot()'),
        ("The numbers as a table", "The table `\"terms\"` has the terms of each country, `\"medians\"` the medians over the years, and `\"measures\"` the four ways to measure.", 'pm.facts.sources_of_income_gaps(["Bolivia", "Chile", "Peru"]).table("terms")'),
    ],
    own="""my_table = {
    "country": ["My country", "Neighbor", "United States"],
    "year": [2020] * 3,
    "output": [60, 150, 21000],                 # billions of dollars, international prices
    "real_capital": [150, 420, 65000],          # billions of dollars, international prices
    "workers": [4.0, 7.0, 155],                 # millions
    "human_capital": [2.2, 2.6, 3.7],           # an index of schooling
}
pm.facts.sources_of_income_gaps(["My country", "Neighbor"], year=2020, data=my_table).plot()""",
    own_words="The table needs the United States, because every term is a comparison with it. All money has to be in international prices.",
    care=(
        "**Productivity is what the other two leave over.** It holds technology, institutions, health, and every error in the data. A large number shows how much we do not know.",
        "**The terms are multiplied, and not added.** The shares come from logarithms. For a country close to the United States, or ahead of it, they have no clear meaning.",
        "**Years of schooling are not knowledge.** The index does not see how good the schools are.",
        "**Another method gives other parts.** When productivity is high, firms also invest more. This method counts such capital as a result of productivity. A method with capital for each worker would give capital a larger part.",
    ),
    yours="Find the terms of your country in 1990 and in 2020 with `year=`. Which term came closer to 1, and which one moved away?",
)

PAGES["commodity_prices"] = Study(
    title="Real prices of commodities",
    question="Do the prices of metals, fuels, and food rise, because the world needs more and more of them?",
    idea="""A **real price** is the price of a good compared with the prices of other goods. When people use more of a resource that nature gives only once, its real price should rise. But new mines, better methods, and substitutes work in the other direction. The history of real prices since 1900 shows which side was stronger. Chapter 6 of the book connects this with the growth of ideas.""",
    call="pm.facts.commodity_prices().plot()",
    graphs=[
        ("One metal", "The usual one is `measure=\"industrial commodities\"`, an index of six metals and fuels. The first argument can also be a single commodity. **Predict:** was tin more expensive in 2025 than in 1900, after a correction for inflation?", 'pm.facts.commodity_prices("tin").plot()'),
        ("Oil", "Petroleum has short periods with very high prices. **Predict:** in which years do you expect the peaks?", 'pm.facts.commodity_prices("petroleum", start=1960).plot()'),
        ("Two commodities from a common start", "`form=\"index\"` gives 100 to the first year of the graph, so `start=` changes the numbers.", 'pm.facts.commodity_prices(["copper", "natural gas"], start=1970, form="index").plot()'),
        ("Growth by decade", "**Predict:** in how many decades did the real price of coffee fall?", 'pm.facts.commodity_prices("coffee", form="growth", by="decade").plot()'),
        ("Averages of ten years", "`average=10` takes out the short booms, so the long trend is easier to see.", 'pm.facts.commodity_prices(["copper", "zinc", "wheat"], average=10).plot()'),
        ("The numbers as a table", "The table `\"years\"` has one row for each year. The table `\"countries\"` has one row for the whole period.", 'pm.facts.commodity_prices("tin", by="decade").table("years")'),
    ],
    own="""my_market = {
    "year": [1980, 1990, 2000, 2010, 2020],
    "copper": [100, 83, 48, 121, 88],     # real price, 1980 = 100
}
pm.facts.commodity_prices("copper", data=my_market).plot()""",
    own_words="Divide each price by the consumer price index of the same year before you write it into the table. The column has the name of the commodity.",
    care=(
        "**An index compares years, and not commodities.** Every line has 100 in the first year. So a higher line does not mean a more expensive good.",
        "**The first year decides much.** With a start in a year of very high prices, every later year looks cheap.",
        "**The correction uses consumer prices of the United States.** If these prices rise too much in the statistics, because new and better goods are hard to count, real prices look too low.",
        "**A low price does not mean that a resource never ends.** It says that supply grew at least as fast as demand until now.",
    ),
    yours="Choose a commodity that your country exports. In which years was its real price very high? Compare these years with the growth of your country in `pm.facts.real_output()`.",
)

PAGES["institutions_and_income"] = Study(
    title="Institutions and income",
    question="Are countries richer when the government protects property?",
    idea="""**Institutions** are the rules of a society: laws, courts, and limits on the power of a government. One of them is the **protection of property**. If a firm must fear that the government takes it, it invests less. The index here goes from 0, a high risk, to 10, a low risk. Appendix G of the book follows a famous study by Acemoglu, Johnson, and Robinson about this question.""",
    call="pm.facts.institutions_and_income().plot()",
    graphs=[
        ("Where is one country?", "**Predict:** was Bolivia richer or poorer in 1995 than its protection of property suggests?", 'pm.facts.institutions_and_income(country="Bolivia").plot()'),
        ("One region", "**Predict:** is the pattern still there among the countries of Sub-Saharan Africa?", 'pm.facts.institutions_and_income("Sub-Saharan Africa").plot()'),
        ("Without a ratio scale", "With `form=\"level\"`, income has a normal axis. The pattern is a curve now, and this is one reason for the usual `form=\"log\"`.", 'pm.facts.institutions_and_income(form="level").plot()'),
        ("Which countries are far from the line?", "The graph `\"points\"` is the first one. The graph `\"misses\"` shows the distance of each country from the line.", 'pm.facts.institutions_and_income().plot("misses")'),
        ("The slope as a number", "The table `\"line\"` has the slope and its interval, `\"outliers\"` the countries far from the line, and `\"points\"` all countries.", 'pm.facts.institutions_and_income().table("line")'),
    ],
    own="""my_region = {
    "country": ["North", "South", "East", "West", "Center", "Islands"],
    "protection": [3.5, 4.8, 5.9, 6.7, 8.1, 9.4],             # from 0 to 10
    "income": [900, 2100, 3000, 6800, 11500, 24000],          # dollars for one person
}
pm.facts.institutions_and_income(data=my_region).plot()""",
    own_words="Any index from 0 to 10 works, when a higher number means better protection.",
    care=(
        "**Rich countries can pay for good institutions.** Courts and an honest administration cost money. So the line does not show how much institutions change income.",
        "**The index is an opinion.** Experts gave these numbers to help investors. They knew which countries were rich, and this can influence the numbers.",
        "**A third variable can move both.** Geography, history, and schooling are examples.",
        "**The numbers are old.** The index is an average of 1985 to 1995, and income is the one of 1995.",
    ),
    yours="Look at your country in the graph. Then read about `pm.facts.settler_mortality_and_institutions()`. Which idea did the authors have to find an answer that is more than a correlation?",
)

PAGES["settler_mortality_and_institutions"] = Study(
    title="Settler mortality and institutions",
    question="Do the diseases of colonial times still show in the institutions of a country?",
    idea="""Where many European settlers died from diseases, few of them stayed. The study by Acemoglu, Johnson, and Robinson says that colonial powers then built institutions to take resources away, and not to protect property. In places with low **settler mortality**, they built institutions for themselves. The authors argue that these early institutions lasted. This graph shows the first step of their argument.""",
    call="pm.facts.settler_mortality_and_institutions().plot()",
    graphs=[
        ("Where is one country?", "**Predict:** in Bolivia, was the protection of property better or worse than the line says?", 'pm.facts.settler_mortality_and_institutions(country="Bolivia").plot()'),
        ("One region", "**Predict:** among the former colonies of Latin America and the Caribbean, is the pattern as clear as in the whole sample?", 'pm.facts.settler_mortality_and_institutions("Latin America and Caribbean").plot()'),
        ("Why a ratio scale?", "With `form=\"level\"`, a few countries with very high mortality stand far to the right, and most of the others are close together. The usual one is `form=\"log\"`.", 'pm.facts.settler_mortality_and_institutions(form="level").plot()'),
        ("Which countries are far from the line?", "The graph `\"points\"` is the first one, and the graph `\"misses\"` shows the distance from the line.", 'pm.facts.settler_mortality_and_institutions().plot("misses")'),
        ("The slope as a number", "The table `\"line\"` has the slope and its interval, `\"outliers\"` the countries far from the line, and `\"points\"` all countries.", 'pm.facts.settler_mortality_and_institutions().table("line")'),
    ],
    own="""my_region = {
    "country": ["North", "South", "East", "West", "Center", "Islands"],
    "mortality": [15, 40, 70, 130, 280, 480],                 # deaths per 1,000 settlers a year
    "protection": [8.9, 7.4, 6.9, 6.0, 5.6, 4.7],             # from 0 to 10
}
pm.facts.settler_mortality_and_institutions(data=my_region).plot()""",
    own_words="One row for each country, and at least five countries.",
    care=(
        "**The old numbers are uncertain.** They come from soldiers, bishops, and sailors. Several countries have the number of a neighbor.",
        "**Diseases can matter in other ways.** They can also make people poor today, and not only through institutions. This is one of the main criticisms of the study. Another one is about the quality of the old numbers.",
        "**The sample has former colonies.** The graph says nothing about countries such as Japan or Thailand. Ethiopia is a special case: it is in the sample, but a foreign power occupied it for only a few years.",
        "**The history behind the numbers is violent.** Colonial rule also killed many local people and took their land, and this is not in these data.",
    ),
    yours="Compare this graph with `pm.facts.settler_mortality_and_income()`. Say in your own words what has to be true so that both graphs together tell something about the role of institutions.",
)

PAGES["settler_mortality_and_income"] = Study(
    title="Settler mortality and income",
    question="Are countries poorer today when diseases kept settlers away in the past?",
    idea="""This graph leaves out the step in the middle. It puts **settler mortality**, the deaths of settlers in colonial times, beside **income per person** in 1995. If mortality shaped institutions, and if institutions shape income, then the two should go together. An old variable has one advantage: income today cannot change it. But this is not enough to show how it works.""",
    call="pm.facts.settler_mortality_and_income().plot()",
    graphs=[
        ("Where is one country?", "**Predict:** was Bolivia richer or poorer in 1995 than the line says?", 'pm.facts.settler_mortality_and_income(country="Bolivia").plot()'),
        ("One region", "**Predict:** is the line steeper or flatter inside Sub-Saharan Africa than in the whole sample?", 'pm.facts.settler_mortality_and_income("Sub-Saharan Africa").plot()'),
        ("Without ratio scales", "`form=\"level\"` has normal axes. Most countries then stand close to one of the two axes. The usual one is `form=\"log\"`.", 'pm.facts.settler_mortality_and_income(form="level").plot()'),
        ("Which countries are far from the line?", "The graph `\"points\"` is the first one, and the graph `\"misses\"` shows the distance from the line.", 'pm.facts.settler_mortality_and_income().plot("misses")'),
        ("The countries far from the line, as a table", "The table `\"line\"` has the slope and its interval, `\"outliers\"` the countries far from the line, and `\"points\"` all countries.", 'pm.facts.settler_mortality_and_income().table("outliers")'),
    ],
    own="""my_region = {
    "country": ["North", "South", "East", "West", "Center", "Islands"],
    "mortality": [15, 40, 70, 130, 280, 480],                 # deaths per 1,000 settlers a year
    "income": [21000, 9000, 5200, 4100, 2300, 1100],          # dollars for one person
}
pm.facts.settler_mortality_and_income(data=my_region).plot()""",
    own_words="One row for each country, and at least five countries.",
    care=(
        "**Old does not mean harmless.** Income today cannot change mortality in the past. But a third variable, such as the climate, can stand behind both.",
        "**The graph does not show the way.** Institutions are one way from the past to the present. The people who came, their skills, and the diseases of today are others.",
        "**A few countries have much weight.** The text below the graph says when one point changes the slope.",
        "**The mortality numbers are rough.** Several countries have the number of a neighbor.",
    ),
    yours="Choose two countries with about the same settler mortality and very different incomes. What happened in their history that this graph cannot show?",
)

PAGES["data_coverage"] = Study(
    title="Countries with data",
    question="How many countries can we compare, and since when?",
    idea="""Every graph with many countries has a hidden question: **which countries are missing?** Rich countries often have data since 1950, and many poor countries only since 1960 or 1970. A country without data is not a random country. So look at the **coverage** before you compare: how many countries have a number in each year?""",
    call="pm.facts.data_coverage().plot()",
    graphs=[
        ("One region", "**Predict:** for which variable do most countries of Latin America and the Caribbean have no number?", 'pm.facts.data_coverage("Latin America and Caribbean").plot()'),
        ("Other variables", "`variable=` takes the columns of `pm.data(\"countries\")`. **Predict:** do more countries have numbers for inflation or for government debt?", 'pm.facts.data_coverage(variable=["inflation", "debt"]).plot()'),
        ("Only low income countries", "The same function for one group. **Predict:** did more or fewer than half of the 25 low income countries have a number for inflation in 1980?", 'pm.facts.data_coverage("low income", variable="inflation", start=1960).plot()'),
        ("The first and the last year of each variable", "The table `\"variables\"` has one row for each variable, and the table `\"years\"` one row for each year.", 'pm.facts.data_coverage().table("variables")'),
    ],
    own="""my_survey = {
    "country": ["North", "North", "South", "South", "East", "East"],
    "year": [2019, 2020, 2019, 2020, 2019, 2020],
    "wages": [410, 415, None, 280, 350, None],              # None is a missing number
    "poverty": [12.1, 14.0, 22.5, 25.1, None, 19.3],
}
pm.facts.data_coverage(data=my_survey).plot()""",
    own_words="The function counts every column that is not the country or the year.",
    care=(
        "**Missing countries are not random.** Wars, poverty, and small budgets for statistics are reasons why numbers are missing. A sample with complete data is richer than the world.",
        "**A number is not always a measurement.** Some statistics fill gaps with estimates from similar countries.",
        "**Use the same countries in every year.** When new countries enter a sample, an average can change although nothing changed in any country.",
    ),
    yours="Choose a question that interests you, and find the variables for it with `pm.data(\"variables\")`. How many countries have all of them since 1990?",
)
