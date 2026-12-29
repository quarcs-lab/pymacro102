from shapes import Study

PAGES: dict[str, Study] = {}

PAGES["household_income_and_consumption"] = Study(
    title="Income and consumption of households",
    question="When income jumps, does consumption jump too?",
    idea="""**Income after taxes and transfers** is what households can spend or save. **Consumption** is what they buy. Both are real here, so higher prices alone do not raise them. Theories of consumption say that people look ahead: a payment that comes only once should change consumption much less than a rise that stays. The months of the pandemic, with their large payments to households, are a rare look at this idea.""",
    call="pm.facts.household_income_and_consumption().plot()",
    graphs=[
        ("Growth over one year", "**Predict:** which of the two lines jumps more in the spring of 2021?", 'pm.facts.household_income_and_consumption(form="growth", start=2019).plot()'),
        ("Germany", "Other countries have quarterly indexes for one person. With `form=\"index\"`, the first quarter is 100. **Predict:** did income in Germany jump in 2020 as in the United States?", 'pm.facts.household_income_and_consumption("Germany", form="index").plot()'),
        ("Consumption in three countries", "For several countries, choose one measure, `\"income\"` or `\"consumption\"`.", 'pm.facts.household_income_and_consumption(["Chile", "Germany", "United States"], measure="consumption", form="index", start=2019).plot()'),
        ("Income in Japan and in the United States", "", 'pm.facts.household_income_and_consumption(["Japan", "United States"], measure="income", form="index").plot()'),
        ("Two tables", "`.table(\"years\")` has the numbers of the graph, and `.table(\"countries\")` the first, last, average, smallest, and largest one of each series.", 'pm.facts.household_income_and_consumption(start=2019).table("countries")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "income": [30.1, 30.8, 31.9, 31.5, 31.2, 31.9],        # billions, at the prices of 2018
    "consumption": [27.5, 28.2, 25.9, 28.4, 29.3, 29.8],   # in the same unit
}
pm.facts.household_income_and_consumption(country="My country", data=my_country).plot()""",
    own_words="Both columns need the same unit, and the prices of one fixed year.",
    care=(
        "**Two lines do not show why people spend.** In 2020, shops and restaurants were closed, so consumption fell also for people whose income rose.",
        "**Growth depends on the year before.** In April 2020, many shops were closed. So consumption in April 2021 grew very fast, although its level was not unusual.",
        "**The totals hide who gets the income.** The same payment can matter little for a rich family and very much for a poor one.",
        "**The countries have indexes, and not dollars.** They show how much a country changed, and never which country has more.",
    ),
    yours="Look at the United States in March 2021. How large is the jump of income over one year, and how large is the one of consumption? Then remember what happened to shops in the spring of 2020: which part of the jump of consumption comes from that?",
)

PAGES["household_saving_rate"] = Study(
    title="Saving of households",
    question="Which part of their income do households save?",
    idea="""The **saving rate** is the part of income after taxes that households do not spend. Saving is how families prepare for old age, for a bad year, or for a house. For the whole economy, it is one source of the funds for investment. A rate below zero is possible: households then spend more than their income, from old savings or with new debt.""",
    call="pm.facts.household_saving_rate().plot()",
    graphs=[
        ("Three countries", "**Predict:** Japan was known for its high saving. Is this still true today?", 'pm.facts.household_saving_rate(["Japan", "Germany", "Chile"]).plot()'),
        ("One year for many countries", "**Predict:** was the saving rate below zero in any member of the OECD in 2020?", 'pm.facts.household_saving_rate("OECD", country="Japan", year=2020).plot()'),
        ("Before and during the pandemic", "Two years in square brackets give two bars for each country.", 'pm.facts.household_saving_rate(["Japan", "Germany", "Spain", "United States"], year=[2019, 2020]).plot()'),
        ("An average of five years", "`average=5` makes the line smooth, so the long movement is easier to see.", 'pm.facts.household_saving_rate("Japan", average=5).plot()'),
        ("Bolivia", "Bolivia publishes no saving of households. You get the saving of the whole country in its place, and the title says so. **Predict:** in which years was it highest?", 'pm.facts.household_saving_rate("Bolivia").plot()'),
        ("Two tables", "`.table(\"countries\")` has one row for each country, and `.table(\"years\")` the numbers of the graph.", 'pm.facts.household_saving_rate(["Japan", "Germany", "Chile"], start=2003).table("countries")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "saving_rate": [7.2, 7.5, 14.1, 11.0, 6.1, 6.4],   # percent of income after taxes
}
pm.facts.household_saving_rate(country="My country", data=my_country).plot()""",
    own_words="The rate is 100 × (income − consumption) / income.",
    care=(
        "**The rate is a small difference of two large numbers.** A small error in income or consumption is a large error in saving, and the numbers are often corrected later.",
        "**A rise in wealth is not saving.** When houses or shares become more expensive, households are richer, but they did not save this out of their income.",
        "**Definitions differ.** The United States alone has another source than in a group, so its numbers are not exactly the same in the two graphs.",
        "**An average is not a typical family.** Rich households do a large part of all saving, and many families save nothing.",
    ),
    yours="Compare your country with Japan since 2000. Then write down one reason why an older population could lower the saving rate, and say how you would test it.",
)

PAGES["household_debt"] = Study(
    title="Debt of households",
    question="How much do families owe, compared with the size of the economy?",
    idea="""**Household debt** is what families owe to banks and other lenders, mostly for their homes. It stands in percent of GDP, so it says how large the debt is compared with one year of production. Debt lets a young family buy a house before it has saved the money. But when prices of houses fall or jobs disappear, families with much debt have to spend less, and this can make a recession deeper.""",
    call="pm.facts.household_debt().plot()",
    graphs=[
        ("Three different paths", "**Predict:** in which of these countries is the debt now much lower than at its peak?", 'pm.facts.household_debt(["Australia", "Spain", "South Korea"], start=1995).plot()'),
        ("All countries with data", "**Predict:** is household debt higher in rich countries or in poorer ones?", 'pm.facts.household_debt("all", country="Switzerland", year=2024).plot()'),
        ("Rich countries and the others", "Each line is the median country of its group.", 'pm.facts.household_debt("all", by="income", start=2000).plot()'),
        ("The change over one year", "`form=\"change\"` is in percentage points of GDP. Below zero, the debt grows more slowly than GDP, or it falls.", 'pm.facts.household_debt(["Japan", "Spain", "United States"], form="change", start=2000).plot()'),
        ("Bolivia", "Bolivia has no numbers for households alone. This is the credit of households and firms together, so do not compare it with the other graphs.", 'pm.facts.household_debt("Bolivia").plot()'),
        ("Two tables", "`.table(\"countries\")` has the first, last, average, smallest, and largest number, and `.table(\"years\")` the numbers of the graph.", 'pm.facts.household_debt(["Australia", "Spain", "South Korea"], start=1995).table("countries")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "debt": [31.0, 32.4, 36.9, 35.2, 34.1, 33.8],   # percent of GDP
}
pm.facts.household_debt(country="My country", data=my_country).plot()""",
    own_words="Debt and GDP must be in the same money of the same year. Then divide debt by GDP, and multiply by 100.",
    care=(
        "**The ratio has two parts.** It can rise because families borrow more, or because GDP falls, as in 2020.",
        "**Debt is only one side.** A family with a large loan can own a house that is worth more than the loan. `pm.facts.household_wealth()` shows both sides together.",
        "**Low debt can mean that people get no loans.** In many poor countries, banks lend little to families.",
        "**High debt before a crisis is not a proof that debt was the reason.** House prices, banks, and interest rates changed at the same time.",
    ),
    yours="Find the peak of household debt in Spain and in the United States. How many years did each country need until the debt was 20 points lower, if this has happened?",
)

PAGES["household_wealth"] = Study(
    title="Wealth of households",
    question="How many years of income are families worth?",
    idea="""**Wealth** is everything that households own, such as homes, savings, and shares, minus their debt. The graph divides it by the income of one year. A number of 6 means that households own as much as they earn in six years. Wealth matters for consumption: when people feel richer, they can spend more out of the same income.""",
    call="pm.facts.household_wealth().plot()",
    graphs=[
        ("Three countries", "**Predict:** in which of the three countries do families own the most, compared with their income?", 'pm.facts.household_wealth(["Japan", "Germany", "United States"]).plot()'),
        ("One year for many countries", "**Predict:** how large is the distance between the first and the last country, in years of income?", 'pm.facts.household_wealth("OECD", country="Japan", year=2020).plot()'),
        ("Compared with 1990", "`form=\"index\"` gives 100 to the first quarter.", 'pm.facts.household_wealth(form="index", start=1990).plot()'),
        ("Good years and bad years", "`form=\"change\"` is the difference to the year before, in years of income. **Predict:** in which years did wealth fall most, compared with income?", 'pm.facts.household_wealth(form="change", start=2000).plot()'),
        ("Two tables", "`.table(\"years\")` has the numbers of the graph, and `.table(\"countries\")` one row for each country.", 'pm.facts.household_wealth(["Japan", "Germany", "United States"], start=2005).table("countries")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "wealth": [5.1, 5.2, 5.4, 5.9, 5.3, 5.2],   # years of income after taxes
}
pm.facts.household_wealth(country="My country", data=my_country).plot()""",
    own_words="Divide the wealth of all households by their income after taxes in the same year.",
    care=(
        "**Most of the movement comes from prices.** When shares or houses become more expensive, wealth rises, although nobody saved more.",
        "**The number also moves with income.** The payments of 2020 and 2021 raised income in the United States for a few months. So the number fell and then jumped, and a part of this is not a change of wealth.",
        "**It is an average, and wealth is very unequal.** A small group owns a large part of it, so the number says little about a typical family.",
        "**Pensions count in different ways.** Where the state pays the pensions, families own less in these data, but they can still expect an income when they are old.",
        "**Homes and land are difficult to value.** Not every country does it in the same way.",
    ),
    yours="Look at the change of wealth in the United States in 2008 and in 2022. Find out which prices fell in each of these years: houses, shares, or both?",
)

PAGES["investment_by_type"] = Study(
    title="Private investment by type",
    question="Which kind of investment moves most in a recession?",
    idea="""**Private investment** has three parts. Firms buy **buildings and machines**, families buy new **houses**, and firms add goods to their **stocks**, or sell from them. All of them are in percent of GDP. Investment is much smaller than consumption, but it moves much more, so it is important for the ups and downs of an economy.""",
    call="pm.facts.investment_by_type().plot()",
    graphs=[
        ("Buildings and machines, and houses", "A list of measures leaves out the other parts. **Predict:** which of the two fell first before the Great Recession?", 'pm.facts.investment_by_type(measure=["buildings and machines", "houses"], start=2000).plot()'),
        ("Houses in three countries", "For several countries, choose one measure. **Predict:** in which country was the rise before 2007 the largest?", 'pm.facts.investment_by_type(["Australia", "Ireland", "United States"], measure="houses", start=1995).plot()'),
        ("Changes of stocks", "`\"stocks\"` are goods that firms made and did not sell yet. They are not shares of firms. Below zero, firms sell more than they make.", 'pm.facts.investment_by_type(measure="stocks").plot()'),
        ("All parts together in many countries", "`measure=\"total\"` adds the three parts.", 'pm.facts.investment_by_type("OECD", country="Japan", measure="total", year=2023).plot()'),
        ("Bolivia", "Bolivia publishes neither houses nor private investment alone. The title and the text say what you see.", 'pm.facts.investment_by_type("Bolivia").plot()'),
        ("Averages of ten years, as a table", "`.table(\"years\")` has the numbers, and `.table(\"countries\")` the first, last, average, smallest, and largest number of each part.", 'pm.facts.investment_by_type(by="decade").table("years")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "total": [18.9, 19.0, 15.3, 18.3, 19.8, 18.9],          # all parts, percent of GDP
    "nonres_fixed": [13.0, 13.1, 12.0, 12.6, 13.3, 13.5],   # buildings and machines
    "residential": [5.4, 5.6, 4.7, 5.3, 5.2, 5.1],          # houses
    "inventories": [0.5, 0.3, -1.4, 0.4, 1.3, 0.3],         # changes of stocks
}
pm.facts.investment_by_type(country="My country", data=my_country).plot()""",
    own_words="All columns are in percent of GDP, and the three parts add up to the total.",
    care=(
        "**Investment is not buying shares.** In macroeconomics, it is new capital: machines, buildings, houses, and stocks of goods.",
        "**The government invests too.** Roads and public schools are not in these numbers. For Bolivia they are, because it has no separate numbers.",
        "**What comes first is not always the reason.** Investment in houses often falls before a recession. Interest rates that rise can be behind both.",
        "**Be careful with Ireland.** Foreign companies count much of their profits and patents there, so its investment jumps in some years without new buildings.",
    ),
    yours="Compare 2006 with 2009 in the United States. By how many points of GDP did each of the three parts fall? Which one fell more compared with its own size, houses, or buildings and machines?",
)
