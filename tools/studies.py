"""The functions for data analysis: their pages on the website and their notebooks. They have no equations, so they are not models.

A new function of this kind needs an entry here and one in graph_list.py. Then it stands in every list.
"""

from shapes import Study

STUDIES: dict[str, Study] = {}

STUDIES["country_profile"] = Study(
    title="A country in numbers",
    question="How rich is a country, how fast does it grow, and what is it worried about?",
    idea="""Before a model, look at the country. This function puts its key numbers in one table: income, growth, inflation, unemployment, the uses of GDP, government debt, and the current account. A second country stands beside it, because a number alone says little. These are the variables of Chapters 1 to 3 of the book, and most models of the library explain one of them.""",
    call='bolivia = pm.country_profile("Bolivia")\nbolivia',
    graphs=[
        ("Income over the years", "On a ratio scale, equal distances are equal ratios. **Predict:** does the distance between Bolivia and the United States get smaller? Choose another country in the list below the graph.", "bolivia.plot()"),
        ("What GDP is used for", "The four parts of Y = C + I + G + NX, as shares of GDP. When net exports are below zero, a country uses more goods than it produces.", 'bolivia.plot("spending")'),
        ("Growth, inflation, and unemployment", "Each variable has its own graph. This one shows inflation. The others are `\"growth\"` and `\"unemployment\"`.", 'bolivia.plot("inflation")'),
        ("Government debt and the current account", "**Predict:** which of the two countries has more government debt relative to its GDP? The graph `\"current account\"` shows whether a country borrows from the rest of the world.", 'bolivia.plot("debt")'),
        ("Averages and growth rates", "One year can be unusual. This table has the averages since 2000, and the growth rate of real GDP per person in national prices.", 'bolivia.table("average")'),
        ("Another country, and other years", "Any two countries can stand side by side. `start` and `end` choose the years.", 'pm.country_profile("Japan", compare_with="South Korea", start=1980).plot("growth")'),
        ("Where the numbers come from", "Each variable has its unit, its years, and its source.", "bolivia.sources()"),
    ],
    own="""my_city = {
    "year": [2020, 2021, 2022, 2023, 2024],
    "growth": [-6.1, 5.2, 3.4, 2.8, 1.9],        # real GDP, percent a year
    "inflation": [1.1, 2.4, 6.3, 4.8, 3.9],      # percent a year
    "unemployment": [11.2, 9.8, 8.1, 7.9, 7.7],  # percent of the labor force
}
pm.country_profile("My city", compare_with="Bolivia", data=my_city)""",
    own_words="The table shows only the variables that you have. The names and the units are the ones of `pm.data(\"variables\")`.",
    care=(
        "**Levels and growth need different prices.** GDP per person is in dollars with the same purchasing power in every country, so it compares countries in one year. The growth rates use the prices of the country itself. The two can disagree over long periods.",
        "**The rows are from different years.** Each row takes the newest year that the source has, and the table names it. The newest numbers are often first estimates, and they change later.",
        "**A definition is not the same everywhere.** Unemployment comes from national surveys. In a country where many people work without a contract, a low rate does not mean that good jobs are easy to find.",
        "**An average hides its years.** With one year of very high inflation, such as 1985 in Bolivia, the average since 1980 describes no year at all.",
    ),
    yours="Make a profile of the country in which you were born, beside the country in which you live. Which number surprises you most?",
)

STUDIES["business_cycle"] = Study(
    title="The business cycle of a country",
    question="Is an economy above or below its usual level, and how sure can we be?",
    idea="""Real GDP grows in most years, and it also goes up and down. The short-run models of Chapters 9 to 15 explain the ups and downs. To see them, we need a line for the usual level. The United States has an official estimate of potential GDP, and so have most rich countries. Bolivia has none, and neither do most countries of the world. There, a **trend** takes its place: a smooth line through the data. **Short-run output** is the distance between real GDP and this line, in percent.""",
    call='bolivia = pm.business_cycle("Bolivia")\nbolivia',
    graphs=[
        ("Real GDP and its trend", "The dashed line follows real GDP, but it does not like to change its growth rate. **Predict:** when was Bolivia farthest below its trend? Choose another country in the list.", "bolivia.plot()"),
        ("The years in which output fell", "A simple rule needs no trend: a recession is a year in which real GDP falls.", "bolivia.plot(\"growth\")"),
        ("How long until output was as high again?", "The last column has the year in which real GDP passed its old level.", 'bolivia.table("recessions")'),
        ("A trend and an official estimate", "For Japan, both exist. The official estimate uses workers, capital, and productivity. The trend uses only GDP itself. **Predict:** do they agree about 2009?", 'pm.business_cycle("Japan").plot("short run")'),
        ("How smooth should the trend be?", "Nobody knows. The usual number for yearly data is 100, and it is the one of the book. Move **smooth**, and watch how the cycle changes with it.", 'bolivia.plot("smoothness")'),
        ("Do not trust the last years", "A trend looks at the years before and after each year. In the last year, it knows nothing about what comes after. This graph leaves out some years at the end. The gray points show what the trend said about each year when it was the last one.", 'bolivia.plot("last years")'),
        ("All years as a table", "The numbers behind the graphs. `.data` has them with all decimals, as a table of pandas.", 'bolivia.table("years")'),
        ("Where the numbers come from", "", "bolivia.sources()"),
    ],
    own="""my_region = {
    "year": list(range(2006, 2025)),
    "real_gdp": [100, 104, 109, 107, 111, 116, 121, 127, 132, 137, 141, 146, 151, 154, 139, 147, 153, 157, 159],
}
pm.business_cycle("My region", data=my_region).plot("smoothness")""",
    own_words="The table needs at least 15 years without a gap, and a column `real_gdp` (any unit, but in constant prices) or `growth` (percent a year).",
    care=(
        "**A trend is not potential GDP.** It is a calculation with one variable. A long crisis pulls the trend down, so the trend can call a weak decade normal.",
        "**The last years are unreliable.** For Bolivia, the number of a last year changed by 3.5 points on average after later years became known. This is as large as the usual distance from the trend. The data here are the ones of today, and the first estimates of GDP change too, so in real life the uncertainty is larger.",
        "**The smoothness is a choice.** A result that holds only with smooth = 100 is not a strong result. Try 25 and 400 as well.",
        "**Yearly data miss short recessions.** In the United States, output fell for some quarters in 2001, and not for the whole year.",
        "**A trend can create cycles.** Even a series that grows by pure chance seems to have a cycle after this calculation. So a correlation between two such cycles needs care.",
    ),
    yours="Choose a country that you know. In which year was its deepest recession, and how many years did it take until output was as high again?",
)

STUDIES["relationship"] = Study(
    title="Two variables and a line",
    question="Do two variables go together, and how sure can we be?",
    idea="""Many ideas of the book are about two variables: countries that invest more are richer, and money growth goes with inflation. This function draws the points, fits the **line of least squares**, and says how certain its slope is. Each point is a country, or one year of a single country. The interval is right for each case: some countries lie much farther from the line than others, and neighboring years are alike.""",
    call='income = pm.relationship("investment_rate", "gdp_per_person", year=2019, log="y")\nincome',
    graphs=[
        ("Across countries", "Each point is a country, and the shaded area is the 95 percent interval of the line. **Predict:** does a country that invests more have a higher income? How far from the line are most countries?", "income.plot()"),
        ("Which countries are far from the line?", "A line describes the usual case. The countries far from it often teach more than the line.", 'income.table("outliers")'),
        ("What the line leaves open", "The same countries, measured from the line. On this scale, 2 × is twice the income that the line says.", 'income.plot("misses")'),
        ("Averages of many years", "In one year, luck counts. An average over many years is closer to the long run, and the quantity theory of money is about the long run.", 'money = pm.relationship("money_growth", "inflation", start=2000, end=2023)\nmoney.plot(country="Bolivia")'),
        ("A group of countries", "`countries` takes a list of names or a group: `\"OECD\"`, `\"G7\"`, `\"G20\"`, `\"euro area\"`, a region such as `\"South Asia\"`, an income level such as `\"low income\"`, or `\"all\"`. A group has its members of today. `\"growth of real_gdp\"` is the growth of a variable, in percent a year.", 'pm.relationship("growth of population", "growth of real_gdp", countries="OECD", start=1990, end=2019).plot(country="Ireland")'),
        ("One country among others", "With `countries` and `country` together, the country is the marked point of the group. The regions and the income levels are the ones of the World Bank.", 'latin = pm.relationship("money_growth", "inflation", start=2000, countries="Latin America and Caribbean", country="Bolivia")\nlatin.plot()'),
        ("The years of one country", "With `country` alone, each point is one year. This is Okun's law without a natural rate: in years of high growth, unemployment falls.", 'okun = pm.relationship("growth", "change of unemployment", country="United States")\nokun.plot()'),
        ("One unusual year", "The table has the slope without the point that counts most. Here it is a year with a pandemic.", "okun"),
        ("Two variables that only grow", "Consumption prices in one country and the population of another one can fit a line almost perfectly, because both rise every year. The function warns you when both variables follow time.", 'trap = pm.relationship("population", "real_gdp", country="Bolivia", log="both")\ntrap.plot("over time")'),
        ("The same two variables, as growth rates", "Growth rates have no such trend. **Predict:** does the close fit survive?", 'pm.relationship("growth of population", "growth of real_gdp", country="Bolivia")'),
        ("Where the numbers come from", "", "income.sources()"),
    ],
    own="""my_survey = {
    "country": ["Bolivia", "Brazil", "Chile", "Colombia", "Ecuador", "Paraguay", "Peru", "Uruguay"],
    "trust": [9, 7, 15, 11, 10, 8, 12, 21],        # an invented example: percent of people who trust others
}
pm.relationship("trust", "gdp_per_person", data=my_survey, year=2019, log="y")""",
    own_words="Your table needs a column `country`, a column `year`, or both. Your columns can have any name. A variable that your table does not have, such as `gdp_per_person` here, comes from the library. The function names the countries of your table for which it finds no numbers.",
    care=(
        "**A line is no proof of a cause.** A third variable can be behind both, and y can also act on x. Rich countries can invest more because they are rich.",
        "**The countries are not a random sample.** They are the ones with data. Poor countries and countries at war are often missing, and the ones with fewer than 1 million people are left out here. A line can look different with them: try `countries=\"all\"`.",
        "**Every country counts the same.** China is one point, and so is Uruguay. The line is about countries and not about people.",
        "**An interval covers only one kind of error.** It says how much the slope could differ by chance. It knows nothing about bad data, about a missing variable, or about a relationship that is not a straight line. Look at the graph first.",
        "**Two series that both rise over the years fit almost any line.** Compare their growth rates or their changes.",
        "**Few points say little.** With fewer than about 20 points, one country can decide the slope. The row `without one` of the table shows it.",
    ),
    yours="Choose two variables of `pm.data(\"variables\")`. Write down the sign that you expect, and then draw the graph.",
)

STUDIES["estimates"] = Study(
    title="Estimates side by side",
    question="Do several regressions agree, and how sure is each of them?",
    idea="""A single regression gives a number, and the next one gives another number: with more countries, with one more variable, or with another method. This function puts such estimates beside each other. Each estimate is a point, and its **95 percent interval** is a line. A long line means that the data say little. `pm.estimates()` does not estimate anything itself. You fit your regressions with a package such as **statsmodels**, **linearmodels**, or **pyfixest**, and give the results to this function.""",
    call='''income = pm.estimates({
    "OLS": {"no controls": (0.52, 0.42, 0.62), "latitude": (0.47, 0.34, 0.59), "continents": (0.42, 0.31, 0.53)},
    "IV": {"no controls": (0.94, 0.60, 1.29), "latitude": (1.00, 0.52, 1.47), "continents": (0.98, 0.33, 1.63)},
}, "institutions")
income''',
    graphs=[
        ("Points and intervals", "These are the estimates of Appendix G of the book: the effect of better institutions on log income, without and with an instrument. **Predict:** which of the two methods has the longer intervals? Do the two methods agree?", "income.plot()"),
        ("Numbers without an interval", "An estimate can also be one number. These are the shares of capital that two regressions of Appendix F imply: the first one with the data of Mankiw, Romer, and Weil, and the second one with newer data. Without intervals, nobody can see whether the two numbers are really different.", 'pm.estimates({"1960 to 1985": 0.31, "1990 to 2023": 0.47}, "alpha").plot()'),
        ("Where the numbers come from", "For a fitted model, this table names its package.", "income.sources()"),
    ],
    own="""my_estimates = {
    "all regions": (0.42, 0.18, 0.66),       # the estimate, and the two ends of its interval
    "without the capital": (0.25, -0.05, 0.55),
}
pm.estimates(my_estimates, "schooling").plot()""",
    own_words="""With the package statsmodels, you do not have to type any number. This is how two fitted regressions become a graph and a table, for a table `d` with the columns `income`, `investment`, and `schooling`:

```python
import statsmodels.formula.api as smf

models = {
    "one variable": smf.ols("income ~ investment", data=d).fit(),
    "two variables": smf.ols("income ~ investment + schooling", data=d).fit(),
}
pm.estimates(models, "investment").plot()    # one coefficient, with its interval in each model
pm.estimates(models)                         # all coefficients, with their standard errors, observations, and R²
```

Numbers that you read in a paper work too. The next cell has invented ones:""",
    care=(
        "**An interval covers only luck.** It says how much an estimate could differ in another sample. It does not know whether the regression forgot a variable, or whether the cause goes in the other direction.",
        "**A narrow interval is not a sign of truth.** A simple regression can be very precise and wrong. The graph `pm.institutions().plot(\"samples\")` shows this with 1,000 samples.",
        "**Two intervals can overlap, and the estimates can still be different.** The right question is whether the difference of the two estimates is far from zero, and this needs a test of its own.",
        "**The table shows what you fitted.** Robust standard errors, for example, belong into the call of `.fit()`.",
    ),
    yours="Take the estimates of a paper that you know. Type the main estimate of each column with its interval, and draw the graph. Does the conclusion of the paper depend on one column?",
    from_library=False,
)
