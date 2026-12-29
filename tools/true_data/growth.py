"""True data in the models of growth: Chapters 3 to 6, and Appendices D to F."""

from shapes import TrueData

PAGES: dict[str, TrueData] = {}

PAGES["solow"] = TrueData(
    call='bolivia = pm.solow(country="Bolivia")',
    sets="""With `country=`, the data set two numbers of the model: the **investment rate**, as the average since 1990, and the **growth rate of the population** over the same years. The Penn World Table has both for 185 countries. For the other countries of the list, such as Cuba, the function says which number is missing. It also refuses Bermuda, where these statistics give an investment rate of more than 100 percent of GDP.

No data here measure **productivity**, so it stays at 1. The **depreciation rate** is 5 percent, the rate with which the book estimates the capital of real countries. The economy starts in its steady state. The command `.sources()` lists all of this:""",
    graphs=[
        ("The Solow diagram of Bolivia", "All sliders work as before. When a number leaves the data, the title says so.", "bolivia.plot()"),
        ("The model beside the data", "Each point is a country. Its place on the horizontal axis is what the model predicts from investment and population growth alone. Its height is the income in the data.", 'bolivia.plot("data")'),
        ("Another country, or other years", "Every country of the list works, with its English name or its code. `start` and `end` choose the years.", 'pm.solow(country="Japan", start=1960, end=1990).sources()'),
        ("What if?", "For an experiment, change a number afterwards. What would the investment rate of Japan do for Bolivia?", "bolivia.change(s=0.29).plot(steps=True)"),
        ("Two real countries", "The sentence below the table splits the difference between the two steady states.", 'bolivia.compare(pm.solow(country="Japan"))'),
    ],
    own="""my_region = {
    "year": [2015, 2016, 2017, 2018, 2019, 2020],
    "investment_rate": [21.0, 22.5, 22.0, 23.1, 24.0, 19.5],   # percent of GDP
    "population": [1.50, 1.52, 1.55, 1.57, 1.60, 1.62],        # millions of people
}
pm.solow(data=my_region, country="My region").sources()""",
    own_words="The table can also be a table of pandas, or the name of a CSV file. With one more column, `gdp_per_person` in US dollars of 2021 (PPPs), and at least 10 years between the first and the last one, your region also stands in the graph \"data\".",
    care="The model has the same productivity in every country here. So the distance between the model and the data is not a mistake in the data. It is what the model leaves unexplained, and the book calls it productivity. The income of the model depends on productivity to the power of 3/2. So when the data show one fifth of the prediction, productivity would have to be about one third of the American one, and not one fifth.",
)

PAGES["growth"] = TrueData(
    call='japan = pm.growth(country="Japan")',
    sets="""With `country=`, the data set both numbers: **GDP per person in the first year**, and the **constant growth rate** that leads from the first year to the last one. GDP is in national prices, because they are right for the growth of one country over the years. The unit is thousands of US dollars of 2021. The Penn World Table has these data since 1970, and without other years the model takes 1990 to 2023. Venezuela is left out of every number in dollars, because hyperinflation broke its price data.""",
    graphs=[
        ("Constant growth beside the data", "The model starts and ends where the data do. So look at the years in between: when was income above the line, and when below it?", 'japan.plot("data")'),
        ("Another country, or other years", "From 1970 to 1990, Japan was another economy.", 'pm.growth(country="Japan", start=1970, end=1990).plot("data")'),
        ("How long does it take to double?", "The doubling time follows from the growth rate of the data.", 'japan.plot("doubling time")'),
        ("Two real countries", "A small difference in growth becomes a large difference in income after some decades.", 'japan.compare(pm.growth(country="Bolivia")).plot()'),
    ],
    own="""my_region = {
    "year": [2015, 2016, 2017, 2018, 2019, 2020],
    "real_gdp": [9000, 9400, 9900, 10300, 10600, 9900],   # millions, without inflation
    "population": [1.50, 1.52, 1.55, 1.57, 1.60, 1.62],   # millions of people
}
pm.growth(data=my_region, country="My region").plot("data")""",
    own_words="The model divides GDP by the population. When your table already has GDP per person, one column `gdp_per_person` is enough.",
    care="The growth rate uses only the first year and the last one. When one of them is a crisis year, the rate says more about the crisis than about the long run. Try other years before you draw a conclusion. The level of income in national prices is not made to compare two countries in one year.",
)

PAGES["production"] = TrueData(
    call='bolivia = pm.production(country="Bolivia")',
    sets="""With `country=`, every number is per person and compared with the United States. So `L` is 1, and `Y*` is GDP per person. **Capital per person** comes from the data of 2023, or of another year with `year=`. The book estimates it from the investment of the Penn World Table, with a depreciation rate of 5 percent.

**Productivity** is not in any statistic. It is what is left: the number `A` with which the model gives exactly the GDP per person of the data.""",
    graphs=[
        ("The production function of Bolivia", "The point is the GDP per person of Bolivia, as a part of the American one.", 'bolivia.plot("per person")'),
        ("The model beside the data", "Here, all countries have the same productivity. The model then predicts too much income for almost every poor country.", 'bolivia.plot("data")'),
        ("What if?", "Give Bolivia the capital per person of the United States. How much of the gap is closed?", 'bolivia.change(K=1).plot("per person")'),
        ("Another year", "`year` chooses any year from 1980 on.", 'pm.production(country="Bolivia", year=1990).sources()'),
        ("Two real countries", "The sentence below the table splits the income ratio into productivity and capital.", 'pm.production(country="Japan").compare(bolivia)'),
    ],
    own="""my_region = {
    "year": [2019],
    "gdp_per_person": [7500],       # US dollars of 2021, PPPs
    "capital_per_person": [21000],  # US dollars of 2021, PPPs
}
pm.production(data=my_region, country="My region").sources()""",
    own_words="Both columns need the same prices as the American numbers beside them, so use US dollars of 2021 in PPPs. The model takes the last year of your table, or the one in `year=`.",
    care="A is a residual. It has everything that the model leaves out: technology, but also schooling, institutions, natural resources, and mistakes in the data. A low A does not say which of them is the reason.",
)

PAGES["romer"] = TrueData(
    call="ideas = pm.romer()",
    sets="""This model keeps the numbers of the book. No data measure the ideas of one country, and countries use the ideas of each other. But the model says something that data can show: in the long run, output per person grows at a **constant rate**, so it is a straight line on a ratio scale.""",
    graphs=[
        ("Does a real country grow at a constant rate?", "The dashed line is a trend with one growth rate, the line of least squares. The blue line is GDP per person since 1970, in national prices.", 'ideas.plot("data", country="United States")'),
        ("A country that changed its speed", "The line of Japan bends: growth was fast at first, and slow later.", 'ideas.plot("data", country="Japan")'),
    ],
    care="A straight line fits the model, but it does not prove it. Other models also have constant growth in the long run. A line that bends does not reject the model either, because a country can be on its way to its balanced growth path.",
)

PAGES["solow_romer"] = TrueData(
    call='bolivia = pm.solow_romer(country="Bolivia")',
    sets="""With `country=`, the data set the **investment rate**, as the average since 1990, and the **growth rate of the population** over the same years. The depreciation rate is 5 percent, the rate with which the book estimates the capital of real countries.

The numbers of the ideas stay as in the book: research productivity, the research share, and the importance of ideas. The economy starts on its balanced growth path.""",
    graphs=[
        ("GDP per person beside the model", "The model starts at the income of the data. From there on, it follows its own long-run growth.", 'bolivia.plot("data")'),
        ("What if?", "A higher investment rate changes the level of the path in the long run, and not its slope.", 'bolivia.change(s=0.29).plot("data")'),
        ("Where the numbers come from", "", "bolivia.sources()"),
    ],
    own="""my_region = {
    "year": [2015, 2016, 2017, 2018, 2019, 2020],
    "investment_rate": [21.0, 22.5, 22.0, 23.1, 24.0, 19.5],   # percent of GDP
    "population": [1.50, 1.52, 1.55, 1.57, 1.60, 1.62],        # millions of people
    "real_gdp": [9000, 9400, 9900, 10300, 10600, 9900],        # millions, without inflation
}
pm.solow_romer(data=my_region, country="My region").plot("data")""",
    own_words='Only the graph "data" needs `real_gdp`.',
    care="In this model, more people find more ideas, and only the ideas of the own country count. Real ideas cross borders, so the growth of the own population says little about the growth of one country. For Japan since 1990, the population hardly grew, and the model has no balanced growth path. The function then says so and gives no graph.",
)

PAGES["convergence"] = TrueData(
    call='japan = pm.convergence(country="Japan")',
    sets="""With `country=`, the data set one number: the **growth rate of the population**. The share of capital, the growth of technology, and depreciation keep the values of the book. No data measure how far a country is from its steady state, so `start` is still your number.

In this function, `start` is the output of year 0. So the years of the data have the name `period`.""",
    graphs=[
        ("The speed of convergence", "Slow population growth means slow convergence, because less capital has to be spread over new workers.", "japan.plot()"),
        ("Do poor countries grow faster?", "Each point is a country, and Japan has its name. Press Play for later starting years.", 'japan.plot("data")'),
        ("Other years", "", 'pm.convergence(country="Japan", period=(1960, 1990)).sources()'),
    ],
    own="""my_region = {
    "year": [2015, 2016, 2017, 2018, 2019, 2020],
    "population": [1.50, 1.52, 1.55, 1.57, 1.60, 1.62],   # millions of people
}
pm.convergence(data=my_region, country="My region").sources()""",
    care="The speed comes from the model and not from the income of Japan. The graph of the 84 countries is about absolute convergence, without a look at different steady states. The model is about the way to the own steady state, which is conditional convergence.",
)

PAGES["augmented_solow"] = TrueData(
    call='bolivia = pm.augmented_solow(country="Bolivia")',
    sets="""With `country=`, the data set three numbers: the **investment rate**, the **growth rate of the population**, and **investment in human capital**. For the last one, the model uses the share of the people of working age who are in secondary school, as the authors of the model did.

The data of schooling have two periods, 1960 to 1985 and 1990 to 2023. The function takes the one that shares most years with yours. Many countries have gaps in these data, and `.sources()` says how many years stand behind the average.""",
    graphs=[
        ("The model beside the data", "Each point is a country. Move beta to zero, and human capital leaves the model.", 'bolivia.plot("data")'),
        ("The effect of the investment rate", "With human capital, the same rise in investment changes income by more.", 'bolivia.plot("investment rate")'),
        ("Another period", "", 'pm.augmented_solow(country="Bolivia", start=1960, end=1985).plot("data")'),
        ("Where the numbers come from", "", "bolivia.sources()"),
    ],
    own="""my_region = {
    "year": [2015, 2016, 2017, 2018, 2019, 2020],
    "investment_rate": [21.0, 22.5, 22.0, 23.1, 24.0, 19.5],   # percent of GDP
    "population": [1.50, 1.52, 1.55, 1.57, 1.60, 1.62],        # millions of people
}
pm.augmented_solow(data=my_region, country="My region", s_H=0.09).sources()""",
    own_words="Your table has no column for schooling, so write `s_H=` yourself: the share of the people of working age who are in secondary school.",
    care="Rich countries have more schooling, but this does not say which one comes first. The measure also depends on age: in Japan, fewer people of working age are in secondary school than in Bolivia, because Japan has few young people. It counts students, and not what they learn.",
)

PAGES["growth_accounting"] = TrueData(
    call='china = pm.growth_accounting(country="China")',
    sets="""With `country=`, the data set three growth rates: **real GDP**, the **capital stock**, and **labor**. Each one is the average of the yearly growth rates from 1990 to 2023, or from a later first year where the data begin later, as in Kazakhstan. They are in national prices, from the Penn World Table. The share of capital is 0.33 for every real country, as in the book.

The growth of productivity is what is left. No statistic measures it directly.""",
    graphs=[
        ("Where does growth come from?", "", "china.plot()"),
        ("Decade by decade", "The list has every country with complete data since 1970.", 'china.plot("data")'),
        ("Other years", "The growth of 1971 is the growth from 1970 to 1971.", 'pm.growth_accounting(country="Japan", start=1971, end=1990).plot()'),
        ("Another measure of labor", "`labor` can count persons, hours, or hours weighted with human capital. The answer depends on the measure: in Japan, hours for each worker fell, and human capital rose. So less or more of growth is left for productivity.", 'pm.growth_accounting(country="Japan", labor="quality").sources()'),
    ],
    own="""my_region = {
    "year": [2015, 2016, 2017, 2018, 2019, 2020],
    "real_gdp": [9000, 9400, 9900, 10300, 10600, 9900],           # millions, without inflation
    "real_capital": [24000, 25000, 26200, 27400, 28500, 29100],   # millions, without inflation
    "workers": [0.70, 0.71, 0.73, 0.74, 0.76, 0.72],              # millions of people
}
pm.growth_accounting(data=my_region, country="My region").plot()""",
    care="The split is arithmetic and not a cause. When productivity grows, firms also invest more, and the split gives this part of growth to capital.",
)

PAGES["development_accounting"] = TrueData(
    call='mexico = pm.development_accounting(country="Mexico")',
    sets="""With `country=`, the data set three numbers for 2023, or for another year with `year=`: **output per worker**, the **capital-output ratio**, and **human capital**. Each one is compared with the United States, and the prices are PPPs, because this is a comparison between countries. The share of capital is 0.33 for every real country, as in the book.""",
    graphs=[
        ("Why is output per worker lower?", "The three parts multiply to output per worker.", "mexico.plot()"),
        ("Mexico among all countries", "On the dotted line, productivity explains the whole gap.", 'mexico.plot("data")'),
        ("What if?", "Give the workers of Mexico the human capital of American workers. Output stays the same in this calculation, so productivity takes the difference.", "mexico.change(h=1).plot(steps=True)"),
        ("Another year", "", 'pm.development_accounting(country="Bolivia", year=1990).sources()'),
    ],
    own="""my_region = {
    "year": [2019],
    "gdp_per_person": [7500],       # US dollars of 2021, PPPs
    "capital_per_person": [21000],  # US dollars of 2021, PPPs
    "population": [1.60],           # millions of people
    "workers": [0.76],              # millions of people
    "human_capital": [2.4],         # index of the Penn World Table
}
pm.development_accounting(data=my_region, country="My region").plot()""",
    care="The model compares countries with each other. It does not say what would happen in one country after a change. Human capital comes from years of schooling, so the quality of schools is in the part of productivity.",
)
