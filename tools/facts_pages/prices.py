from shapes import Study

PAGES: dict[str, Study] = {}

PAGES["inflation"] = Study(
    title="Inflation",
    question="How fast do prices rise, and is it the same everywhere?",
    idea="""**Inflation** is the growth rate of the price level: with inflation of 3 percent, a basket that cost 100 last year costs 103 today. The usual measure is the consumer price index, the prices of what households buy. Inflation was high in many countries in the 1970s, and in some countries it reached thousands of percent a year.""",
    call="pm.facts.inflation().plot()",
    graphs=[
        ("Several countries", "Write the names in square brackets. The graph begins in 1992, because Peru had inflation of thousands of percent in 1990, and this one number would hide all others. **Predict:** in which country was inflation lowest for most of these years?", 'pm.facts.inflation(["Bolivia", "Peru", "Japan"], start=1992).plot()'),
        ("One country among many", "The gray lines are the other members of the OECD, and Japan is the marked one. **Predict:** is Japan above or below most of them?", 'pm.facts.inflation("OECD", country="Japan", start=2000).plot()'),
        ("Months, and without energy and food", "A start with a month gives monthly numbers. `measure=\"core\"` is **core inflation**. It leaves out energy and food, because their prices jump up and down. The usual measure has the name `\"consumer prices\"`. **Predict:** which of the two economies had its peak first?", 'pm.facts.inflation(["United States", "Euro area"], start="2020-01", measure="core").plot()'),
        ("Groups of countries", "Each line is the median country of its group: half of the countries have more inflation, and half have less.", 'pm.facts.inflation("all", by="income", start=1990).plot()'),
        ("One year for all", "Bars compare countries in one year. **Predict:** in 2022, prices rose fast in most of the world. Was this also so in Bolivia, where the government sets the price of gasoline? The text above the graph says why Venezuela is missing.", 'pm.facts.inflation("Latin America and Caribbean", country="Bolivia", year=2022).plot()'),
        ("All goods that a country produces", '`measure="GDP deflator"` has the prices of everything that a country produces: also machines and exports, and no imports.', 'pm.facts.inflation(measure="GDP deflator").plot()'),
        ("The numbers as a table", "", 'pm.facts.inflation(["Bolivia", "Peru", "Japan"], start=2010).table()'),
    ],
    own="""my_country = {
    "year": [2020, 2021, 2022, 2023, 2024],
    "inflation": [1.1, 2.4, 6.3, 4.8, 3.9],   # percent a year
}
pm.facts.inflation(country="My country", data=my_country).plot()""",
    own_words="A table needs the year and the numbers. With a column `country`, it can hold several countries.",
    care=(
        "**A basket is an average.** A family that spends much on food can have more inflation than the index says.",
        "**Lower inflation is not lower prices.** When inflation falls from 8 to 3 percent, prices still rise, only more slowly.",
        "**Each country has its own basket**, and it changes over time. Small differences between countries say little.",
        "**One extreme year hides the others.** With inflation of thousands of percent, choose a later `start=`.",
    ),
    yours="Draw inflation in your country and in one of its neighbors since 1980. In which years do the two move together? Write down one possible reason, and say what other data you would need to test it.",
)

PAGES["inflation_over_centuries"] = Study(
    title="Inflation over centuries",
    question="Is it normal that prices rise every year?",
    idea="""Today, prices rise in almost every year. This was not always so. Before the twentieth century, prices rose in some years and fell in others, and over a long time they changed little. Most countries then tied their money to gold or silver. This graph shows the average inflation of periods of 20 years, because single years in the past jump up and down.""",
    call="pm.facts.inflation_over_centuries().plot()",
    graphs=[
        ("Two countries", "**Predict:** in which period did prices fall on average in both countries?", 'pm.facts.inflation_over_centuries(["United Kingdom", "United States"], start=1877).plot()'),
        ("Shorter periods", "`average=10` makes periods of ten years. In Japan, one year decides the bar of the 1940s: prices became more than ten times as high in 1945. The text below the graph says what remains without this year.", 'pm.facts.inflation_over_centuries("Japan", average=10).plot()'),
        ("Longer periods", "`average=50` leaves only a few bars. **Predict:** which half century in the United Kingdom has average inflation close to zero?", "pm.facts.inflation_over_centuries(average=50).plot()"),
        ("The tables", '`.table()` has the periods, and `.table("countries")` has one row for each country.', 'pm.facts.inflation_over_centuries(["United Kingdom", "Japan", "Sweden"], start=1877).table()'),
    ],
    own="""my_country = {
    "year": list(range(2005, 2025)),
    "inflation": [3.1, 2.9, 3.4, 5.8, 1.2, 2.2, 4.1, 3.0, 2.6, 2.1, 1.4, 1.1, 1.9, 2.3, 1.8, 0.9, 3.7, 7.9, 5.2, 3.0],   # percent a year
}
pm.facts.inflation_over_centuries(country="My country", data=my_country, average=5).plot()""",
    own_words="The table needs one number for each year. `average=` is the length of a period.",
    care=(
        "**Old numbers are rough.** Nobody measured a basket of consumer prices in 1750. Historians made the index from the prices of a few goods, such as grain, meat, and coal, in the books of towns and schools.",
        "**An average can hide opposite years.** Average inflation of zero can mean stable prices, or prices that rise by 10 percent and then fall by 10 percent.",
        "**The baskets are different.** A basket of 1850 has no telephone. Over centuries, no index can say exactly how much more expensive life became.",
    ),
    yours="Choose a country, and find its period with the highest average inflation. Look up what happened there in these years: a war, a new currency, or something else?",
)

PAGES["countries_with_high_inflation"] = Study(
    title="How common is high inflation?",
    question="Is high inflation the problem of a few countries, or of many?",
    idea="""This graph counts countries. In each year, it shows the **share of countries** with inflation above 25 percent. When the share is high, the problem is not only the bad luck of one country. In the 1990s, many central banks became independent of their governments, and a group of countries began a new life with market prices. After that, high inflation became rare.""",
    call="pm.facts.countries_with_high_inflation().plot()",
    graphs=[
        ("Another border", "`above=` says what high means. **Predict:** in 1980, did more or less than half of all countries have inflation above 10 percent?", "pm.facts.countries_with_high_inflation(above=10, start=1980).plot()"),
        ("One region", "**Predict:** in which decades was the share above 20 percent in most years?", 'pm.facts.countries_with_high_inflation("Latin America and Caribbean").plot()'),
        ("Groups of countries", "Here, each line is the share inside one income group. **Predict:** did rich countries ever have high inflation in this sense?", 'pm.facts.countries_with_high_inflation(by="income").plot()'),
        ("Which countries were these?", '`.table("years")` has the share in each year. `.table("countries")` has the countries: how many years with high inflation each one had, when, and the highest number.', 'pm.facts.countries_with_high_inflation(start=2010).table("countries")'),
    ],
    own="""my_regions = {
    "country": ["North", "South", "East"] * 4,
    "year": [2021] * 3 + [2022] * 3 + [2023] * 3 + [2024] * 3,
    "inflation": [3.0, 12.0, 28.0, 8.0, 31.0, 45.0, 6.0, 26.0, 22.0, 4.0, 14.0, 9.0],   # percent a year
}
pm.facts.countries_with_high_inflation(data=my_regions).plot()""",
    own_words="The table needs at least three countries or regions, because the graph shows a share of them.",
    care=(
        "**Every country counts the same.** A small island has the same weight as India. So this is not the share of the people who live with high inflation.",
        "**The group of countries grows.** In 1960, only 63 countries have data, and later about 170. Many of the new ones were poor countries, or they had just left the Soviet Union. A part of the change comes from this.",
        "**A border is a choice.** Inflation of 24 percent is also painful, and it does not count here. Try another number, and see if the story stays the same.",
    ),
    yours="Find a border `above=` for which the share is larger than half of all countries in 1974. Then look at the same border today. How would you describe the change in one sentence?",
)

PAGES["price_level"] = Study(
    title="The price level",
    question="How much more expensive did everything become?",
    idea="""The **price level** is the average of all prices, as an index: a base year has 100. **Inflation** is the growth rate of this index. This function uses the **GDP deflator**, the prices of everything that a country produces. When inflation falls, the line of the price level becomes flatter, but it does not go back. So prices stay high after a time of high inflation.""",
    call="pm.facts.price_level().plot()",
    graphs=[
        ("On a ratio scale", 'With `form="log"`, the slope of the line is inflation. **Predict:** in which decade is the line steepest?', 'pm.facts.price_level(form="log").plot()'),
        ("Two countries from the same start", 'With `form="index"`, both countries have 100 in the first year. **Predict:** how many times higher is the price level of Bolivia after 35 years? And the one of Japan?', 'pm.facts.price_level(["Bolivia", "Japan"], start=1990, form="index").plot()'),
        ("Growth of the price level", '`form="growth"` is inflation, measured with the prices of everything that a country produces.', 'pm.facts.price_level(["Bolivia", "Japan", "United States"], start=2000, form="growth").plot()'),
        ("Groups of countries", "The median country of each income group. **Predict:** is inflation higher in poor countries?", 'pm.facts.price_level("all", start=2000, form="growth", by="income").plot()'),
        ("The numbers as a table", "", 'pm.facts.price_level(["Bolivia", "Japan"], start=2010, form="index").table()'),
    ],
    own="""my_country = {
    "year": [2019, 2020, 2021, 2022, 2023, 2024],
    "price_level": [100.0, 101.8, 105.1, 112.9, 118.6, 122.7],   # an index above zero
}
pm.facts.price_level(country="My country", data=my_country, form="growth").plot()""",
    own_words="Your index can have any base year.",
    care=(
        "**The index does not say which country is expensive.** Every country has 100 in the base year. To compare prices between countries, use [`pm.facts.real_exchange_rate()`](real_exchange_rate.qmd) or [`pm.facts.big_mac_index()`](big_mac_index.qmd).",
        "**It is not the price of what families buy.** The GDP deflator includes machines, government services, and exports. Imports are not in it. Consumer prices are in [`pm.facts.inflation()`](inflation.qmd).",
        "**New and better goods are hard to count.** A computer of today costs the same as an old one and does much more. Statistical offices correct for this, but nobody can do it perfectly.",
    ),
    yours="A person kept 1,000 bolivianos in a drawer from 2000 until today. Use the price level of Bolivia to calculate how much this money can still buy, in bolivianos of 2000. This index has the prices of everything that Bolivia produces. Why would consumer prices fit better here? Try them too, with `pm.facts.inflation()`.",
)

PAGES["money_growth_and_inflation"] = Study(
    title="Money growth and inflation",
    question="Do countries with fast money growth have high inflation?",
    idea="""The **quantity theory** says that in the long run, prices grow with the quantity of money. When output and the speed of money do not react, one more percentage point of money growth means one more percentage point of inflation. This graph tests the idea with averages of many years: each point is one country. Long averages are important, because the theory is about the long run.

The first graph has ratio scales, so its slope is in percent of the growth rates. Do not compare it with the one percentage point of the theory. The graph on simple scales below has percentage points.""",
    call="pm.facts.money_growth_and_inflation().plot()",
    graphs=[
        ("One region, and one country in color", "**Predict:** does Bolivia lie above or below the line of its region?", 'pm.facts.money_growth_and_inflation("Latin America and Caribbean", country="Bolivia", start=2000).plot()'),
        ("The years of one country", "With one country, each point is one year. **Predict:** is the relation closer or looser than between countries?", 'pm.facts.money_growth_and_inflation(country="Japan").plot()'),
        ("Decades of the United States", '`by="decade"` has one point for each decade since 1870.', 'pm.facts.money_growth_and_inflation(by="decade").plot()'),
        ("On simple scales", 'Many countries together have ratio scales, because a few numbers are very large. `form="level"` has simple ones. Now the slope is in percentage points, as in the theory. **Predict:** which few countries decide the position of the line? Touch the points at the upper right to see their names.', 'pm.facts.money_growth_and_inflation("all", country="Bolivia", start=2010, form="level").plot()'),
        ("What the line leaves open", 'The usual graph has the name `"points"`. The graph `"misses"` shows the distance of each country from the line. Countries far from zero have a story of their own.', 'pm.facts.money_growth_and_inflation().plot("misses")'),
        ("The tables", '`.table("line")` has the numbers of the line, `.table("outliers")` has the countries far from it, and `.table("points")` has all of them.', 'pm.facts.money_growth_and_inflation().table("outliers")'),
    ],
    own="""my_country = {
    "year": [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022],
    "money_growth": [12.0, 10.5, 9.0, 11.2, 8.1, 15.4, 13.0, 9.5],   # percent a year
    "inflation": [6.1, 5.8, 4.4, 5.0, 4.1, 3.9, 7.2, 8.8],           # percent a year
}
pm.facts.money_growth_and_inflation(country="My country", data=my_country).plot()""",
    own_words="One country needs at least five years. A table with many countries gives one point for each of them.",
    care=(
        "**Together does not mean because.** The theory says that money moves prices. But a government can also print money because prices have risen. Both give the same picture.",
        "**Extreme countries decide the average.** One year with inflation of thousands of percent makes a high average, also when all other years were calm.",
        "**The relation belongs to the long run.** In the single years of one country, it can be loose. So this graph is no recipe for a forecast of next year.",
    ),
    yours="Draw the members of the OECD alone since 2000. Is the line as steep as for all countries? Explain the difference with the quantity theory.",
)

PAGES["money_growth"] = Study(
    title="Money growth",
    question="How fast does the quantity of money grow, and what is money?",
    idea="""Money is what people use to pay. There are several answers to what belongs to it. **Currency** is banknotes and coins. **M1** adds bank deposits that people can pay with at any time. **M2** adds savings deposits. For most other countries, the data have **broad money**, which is close to M2. The central bank makes currency, but most money is made by banks when they give loans.""",
    call="pm.facts.money_growth().plot()",
    graphs=[
        ("The pandemic", '`measure="M2"` has only one line. **Predict:** when did M2 grow fastest, and when did it shrink?', 'pm.facts.money_growth(measure="M2", start=2015).plot()'),
        ("Currency and M1", 'A list has several measures of the United States: `"currency"`, `"M1"`, and `"M2"`. The line of M1 has a gap, because its definition changed in 2020.', 'pm.facts.money_growth(measure=["currency", "M1"], start=2000).plot()'),
        ("Other countries", "Other countries have broad money. **Predict:** in which country does it grow slowest, Bolivia, Peru, or Japan? A line has a gap where a country has a new definition of money.", 'pm.facts.money_growth(["Bolivia", "Peru", "Japan"], start=2000).plot()'),
        ("Groups of countries", "**Predict:** does money grow faster in rich or in poor countries? GDP and prices also grow at different rates there.", 'pm.facts.money_growth("all", by="income", start=1995).plot()'),
        ("Averages of five years", '`measure="broad money"` is the usual one for these countries. `average=5` makes the line calm. An average needs all five years, so a year that is left out makes a longer gap.', 'pm.facts.money_growth(["Bolivia", "Japan"], measure="broad money", average=5).plot()'),
        ("The numbers as a table", "", 'pm.facts.money_growth(["Bolivia", "Peru", "Japan"], start=2010).table()'),
    ],
    own="""my_country = {
    "year": [2019, 2020, 2021, 2022, 2023, 2024],
    "broad_money": [8.2, 14.9, 11.3, 6.0, 4.8, 5.9],   # growth in percent a year
}
pm.facts.money_growth(country="My country", data=my_country).plot()""",
    own_words="The table needs growth rates, and not the quantity of money.",
    care=(
        "**The definition changes the answer.** M1 and M2 can move in different directions, when people move money from one kind of deposit to another.",
        "**New definitions break a series.** The library leaves out years in which a country has a new definition of money, such as 2020 in Bolivia, 2001 in Japan, and the months after May 2020 in M1 of the United States.",
        "**Fast money growth is not always inflation.** People can also hold more money and spend it more slowly. This happened after 2008.",
    ),
    yours="Draw M2 growth and inflation of the United States since 2015 in two graphs. For inflation, write `start=\"2015-01\"`, so that you get months. How many months lie between the two peaks? Say why one episode cannot prove a rule.",
)
