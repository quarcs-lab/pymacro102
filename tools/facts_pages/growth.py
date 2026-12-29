from shapes import Study

PAGES: dict[str, Study] = {}

PAGES["income_per_person"] = Study(
    title="Income per person",
    question="How much richer are people today than long ago, and do poor countries catch up?",
    idea="""**Income per person** is real GDP divided by the number of people. It says how much an economy produces for each person, after a correction for the price level. It is the most common measure of the standard of living, and long-run growth is the story of this one number. Small differences in its growth rate become very large differences after a century.""",
    call="pm.facts.income_per_person().plot()",
    graphs=[
        ("Your own choice of countries", "The names stand in square brackets, and `start=` cuts off the early years. **Predict:** in 1950, was income per person in Chile about the same as in Bolivia, or much higher?", 'pm.facts.income_per_person(["Bolivia", "Peru", "Chile"], start=1950).plot()'),
        ("Does a country catch up?", "`form=\"relative\"` gives 100 to the United States in each year. The gray lines are the other members of the OECD. **Predict:** did Japan come closer to the United States in every decade?", 'pm.facts.income_per_person("OECD", country="Japan", start=1950, form="relative").plot()'),
        ("Regions of the world", "Each line is the median country of a region. On the ratio scale of `form=\"log\"`, a straight line is a constant growth rate, so a steeper line means faster growth. **Predict:** which region had the steepest line since 1990?", 'pm.facts.income_per_person("all", start=1960, form="log", by="region").plot()'),
        ("Who grew most since 1960?", "`form=\"index\"` gives 100 to each country in the first year. **Predict:** in 1960, Ghana was richer than South Korea. How many times larger was income in South Korea in 2022 than in 1960?", 'pm.facts.income_per_person(["Bolivia", "South Korea", "Ghana"], start=1960, form="index").plot()'),
        ("Smooth growth rates", "Growth jumps from year to year. `average=10` shows the growth rate of the last ten years, as a rate for one year. **Predict:** does growth in the United States stay close to 2 percent a year?", 'pm.facts.income_per_person("United States", start=1960, form="growth", average=10).plot()'),
        ("Growth by decade, from another source", "`measure=\"Penn World Table\"` begins in 1950. The usual one, `measure=\"income\"`, is from the Maddison Project Database and goes back much further.", 'pm.facts.income_per_person(["Bolivia", "Nigeria", "China"], measure="Penn World Table", form="growth", start=1990, by="decade").plot()'),
        ("Actual and potential income", "`measure=\"potential\"` is an estimate for the United States: income per person when all resources are in normal use. A list draws both. **Predict:** in which years is actual income clearly below potential income?", 'pm.facts.income_per_person("United States", measure=["income", "potential"], form="log", start=2000).plot()'),
        ("The numbers as a table", "The table `\"years\"` has one row for each year. The table `\"countries\"` has one row for each country, with its first and its last number.", 'pm.facts.income_per_person(["Bolivia", "Peru", "Chile"], start=1950).table("countries")'),
    ],
    own="""my_country = {
    "year": [2000, 2005, 2010, 2015, 2020],
    "income": [4100, 4600, 5500, 6400, 6200],   # dollars of one year, for one person
}
pm.facts.income_per_person(country="My country", data=my_country).plot()""",
    own_words="Use money of one year for all rows, because a rise in prices is not a rise in income. A column `country` lets the table hold several countries.",
    care=(
        "**An average hides its people.** Income per person says nothing about how income is shared inside a country.",
        "**Levels need international prices.** The dollars here have the same purchasing power in every country. The market exchange rate gives other numbers, above all for poor countries.",
        "**Numbers before 1950 are estimates.** Historians put them together from wages, harvests, and tax records. For the years before 1800, only large differences have a meaning.",
        "**GDP is not welfare.** It leaves out leisure, health, and work at home, and it does not subtract damage to the environment.",
    ),
    yours="Choose a country that was about as rich as your country in 1960. Draw both with `form=\"log\"`. In which decade did the two lines move apart, or did they stay together?",
)

PAGES["growth_and_income"] = Study(
    title="Growth and income",
    question="Did the countries that are rich today grow fast, and do poor countries grow faster than rich ones?",
    idea="""Each point is a country. It shows the yearly **growth rate** of income per person over a long period, and the **level** of income. With income of the last year, the graph asks who became rich. With income of the first year, it asks another question: did countries that began poor grow faster? If they did, economists speak of **convergence**. These two questions sound alike, but the answers can differ.""",
    call="pm.facts.growth_and_income().plot()",
    graphs=[
        ("Did poor countries grow faster?", "`income=\"first year\"` puts income in 1960 on the horizontal axis, and `income=\"last year\"` is the usual one. **Predict:** in the whole world, does the line rise, fall, or stay almost flat?", 'pm.facts.growth_and_income(start=1960, income="first year", form="log").plot()'),
        ("The same question for the OECD", "Now the sample has only members of the OECD. **Predict:** is the line steeper than in the world? Before you believe the answer, think about which countries can become members.", 'pm.facts.growth_and_income("OECD", start=1960, income="first year").plot()'),
        ("One country among its neighbors", "`country=` marks a point. **Predict:** did Bolivia grow faster or slower than most countries of its region since 1990?", 'pm.facts.growth_and_income("Latin America and Caribbean", country="Bolivia", start=1990).plot()'),
        ("Compared with the United States", "`form=\"relative\"` shows income in percent of the United States. `measure=\"output\"` counts what people produce, and `measure=\"expenditure\"`, the usual one, counts what they can buy. The two differ when the prices of exports change.", 'pm.facts.growth_and_income(form="relative", measure="output").plot()'),
        ("How far is each country from the line?", "The first graph has the name `\"points\"`. The graph `\"misses\"` shows the distance of each country from the line. **Predict:** which country grew much faster than its income in 2023 suggests?", 'pm.facts.growth_and_income().plot("misses")'),
        ("The countries far from the line", "There are three tables: `\"line\"` has the slope and its interval, `\"outliers\"` the countries far from the line, and `\"points\"` all countries.", 'pm.facts.growth_and_income().table("outliers")'),
    ],
    own="""my_region = {
    "country": ["North", "South", "East", "West", "Center", "Islands"] * 2,
    "year": [1990] * 6 + [2020] * 6,
    "income": [2000, 3500, 5000, 8000, 12000, 15000,         # dollars for one person in 1990
               5200, 6100, 11500, 14800, 20500, 24000],      # and in 2020
}
pm.facts.growth_and_income(data=my_region, income="first year").plot()""",
    own_words="Each country needs income in the first and in the last year, in the same dollars. A line needs at least five countries.",
    care=(
        "**Who is in the sample matters.** The members of the OECD of today are countries that became rich. A group that is chosen by its result shows convergence more easily.",
        "**Growth and income in the last year are connected by arithmetic.** A country that grew fast has a higher income at the end. So the usual graph does not test a theory.",
        "**An error in the first year moves the line.** When income in 1960 is too low by mistake, growth is too high by the same mistake. This alone makes a line fall.",
        "**The line is a description.** It does not show that being poor causes fast growth.",
    ),
    yours="Draw the graph with `income=\"first year\"` and `form=\"log\"` for two periods, 1960 to 2000 and 2000 to 2023. Use `start=` and `end=`. On the ratio scale, both slopes have the same meaning: how much faster a country grew that was twice as rich in the first year. Compare the two slopes and their intervals in the text below the graphs. What changed?",
)

PAGES["speed_of_convergence"] = Study(
    title="The speed of convergence",
    question="How fast do poor countries come closer to rich ones, and does it depend on the years?",
    idea="""When poor countries grow faster than rich ones, the gap between them shrinks. The **speed of convergence** is the part of the gap that closes in one year, in percent. A speed of 2 percent means that half of a gap closes in about 35 years. A speed below zero means **divergence**: on average, the gap grows. The speed comes from a regression of growth on the income of the first year.""",
    call="pm.facts.speed_of_convergence().plot()",
    graphs=[
        ("Rich countries of today", "The bars are the speeds, and the thin lines are their 95 percent intervals. The first graph has the name `\"periods\"`. **Predict:** is the speed among the members of the OECD above or below the one of the whole sample?", 'pm.facts.speed_of_convergence("OECD").plot()'),
        ("Another first year", "The graph `\"first years\"` moves the first year and keeps the last one. **Predict:** for which first years does the whole interval lie above zero?", 'pm.facts.speed_of_convergence().plot("first years")'),
        ("Every period at once", "In the graph `\"all periods\"`, each square is one first year and one last year. Look for the place where the color changes. One period alone could be chosen to tell a story. This picture shows all stories.", 'pm.facts.speed_of_convergence().plot("all periods")'),
        ("Your own period", "`start=` and `end=` choose the years. The table `\"periods\"` also has the **half-life**: the years until half of the gap is closed. The table `\"first years\"` has one row for each first year.", 'pm.facts.speed_of_convergence(start=1980, end=2010).table("periods")'),
    ],
    own="""places = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J"]
my_regions = {
    "country": places * 2,
    "year": [1990] * 10 + [2020] * 10,
    "income": [2.1, 2.9, 3.8, 5.0, 6.2, 8.1, 9.9, 12.5, 15.0, 19.8,          # thousands of dollars in 1990
               5.0, 5.9, 7.1, 9.8, 10.2, 13.9, 15.1, 19.0, 21.7, 27.5],      # and in 2020
}
pm.facts.speed_of_convergence(data=my_regions).plot()""",
    own_words="The places can be countries, states, or cities. You need at least 10 of them, and income in the same prices in every year.",
    care=(
        "**Look at the interval, and not only at the point.** When the interval includes zero, the data show neither convergence nor divergence.",
        "**Every country counts the same.** India and Botswana have one point each. When people count and not countries, the picture is different, because China and India grew fast.",
        "**The sample decides much.** The usual sample leaves out oil producers and very small countries. The members of the OECD are a group of countries that did well.",
        "**The speed is no law of nature.** It describes the past of these countries. It does not say that a poor country will catch up if it only waits.",
    ),
    yours="Find a period of at least 9 years with fast convergence in the graph `\"all periods\"`. Then compute it with `start=` and `end=`, and look at its interval. The strongest colors belong to periods of one or two years. Why would you not trust them?",
)

PAGES["income_dispersion"] = Study(
    title="The spread of incomes between countries",
    question="Do the average incomes of countries become more alike?",
    idea="""Convergence has a second meaning. It is not only about who grows faster, but also about the **spread**: are countries more alike than before? The usual number is the **variance** of the logarithm of income per person. It is zero when all countries have the same income. Poor countries can grow faster on average, and the spread can still rise, when shocks throw countries apart.""",
    call="pm.facts.income_dispersion().plot()",
    graphs=[
        ("The members of the OECD", "**Predict:** did the spread between these countries fall in every decade, or only in some of them?", 'pm.facts.income_dispersion("OECD").plot()'),
        ("Two years side by side", "`year=` with a list shows one bar for each year. **Predict:** was the spread in 2019 larger or smaller than in 1960?", 'pm.facts.income_dispersion(year=[1960, 2019]).plot()'),
        ("Inside each region", "`by=\"region\"` measures the spread between the countries of a region. `measure=\"ratio\"` is easy to read: how many times richer is a rich country (90th percentile) than a poor one (10th percentile)?", 'pm.facts.income_dispersion("all", start=1990, by="region", measure="ratio").plot()'),
        ("Another number for the spread", "`measure=\"standard deviation\"` is the square root of `measure=\"variance\"`, the usual one. Both move in the same direction, but the standard deviation moves less in percent.", 'pm.facts.income_dispersion(measure="standard deviation").plot()'),
        ("The numbers as a table", "The table has all three measures, and the number of countries.", 'pm.facts.income_dispersion("OECD", start=1960).table()'),
    ],
    own="""places = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J"]
my_regions = {
    "country": places * 3,
    "year": [2000] * 10 + [2010] * 10 + [2020] * 10,
    "income": [2.1, 2.9, 3.8, 5.0, 6.2, 8.1, 9.9, 12.5, 15.0, 19.8,          # thousands of dollars in 2000
               3.3, 4.2, 5.1, 6.9, 7.8, 10.4, 12.2, 15.1, 18.0, 23.0,        # in 2010
               5.0, 5.9, 7.1, 9.8, 10.2, 13.9, 15.1, 19.0, 21.7, 27.5],      # and in 2020
}
pm.facts.income_dispersion(data=my_regions).plot()""",
    own_words="The table needs at least 10 places, and the same ones in every year. They can be countries, states, or cities.",
    care=(
        "**This is inequality between countries.** Inequality between the people inside a country is another number, and it can move in the other direction.",
        "**Every country counts the same.** The growth of China changes one point of 84, although it changed the lives of more than a billion people.",
        "**The groups are the ones of today.** Countries of the group `\"high income\"` are alike at the end, because this is how the group is made. So a falling spread inside it says little.",
        "**A logarithm is about ratios.** When every income doubles, the spread stays the same, although the distance in dollars doubles.",
    ),
    yours="Compare the spread in Sub-Saharan Africa and in East Asia and Pacific since 1990. In which region did countries become more alike? Look at `pm.facts.income_per_person()` to find the countries behind the change.",
)

PAGES["population_by_income"] = Study(
    title="People and the income of their country",
    question="How many people live in poor countries, and how did this change?",
    idea="""Most graphs of growth give one point to each country. This one counts **people**. It puts the countries in order, from the poorest to the richest, and adds up their people. The line answers a simple question: which share of the people lives in countries with this income per person or less? When large countries grow, the line moves to the right.""",
    call="pm.facts.population_by_income().plot()",
    graphs=[
        ("Where is one country?", "A name marks a country on both lines. **Predict:** was the share of people in countries poorer than Bolivia larger in 1960 or in 2019?", 'pm.facts.population_by_income("Bolivia").plot()'),
        ("Three years", "`year=` takes up to six years. **Predict:** was the change larger from 1960 to 1990, or from 1990 to 2023? Think of the years in which China and India began to grow fast.", 'pm.facts.population_by_income(year=[1960, 1990, 2023]).plot()'),
        ("One region", "**Predict:** in Sub-Saharan Africa, how large was the share of people in countries below $5,000 per person in 2023?", 'pm.facts.population_by_income("Sub-Saharan Africa", year=[1990, 2023]).plot()'),
        ("The numbers as a table", "The table `\"levels\"` has the share of people below several levels of income. The table `\"countries\"` has the income and the people of each country.", "pm.facts.population_by_income().table(\"levels\")"),
    ],
    own="""my_world = {
    "country": ["North", "South", "East", "West", "Center"] * 2,
    "year": [1990] * 5 + [2020] * 5,
    "income": [1200, 2500, 4000, 9000, 20000,           # dollars for one person in 1990
               4100, 5200, 7000, 15000, 31000],         # and in 2020
    "population": [300, 120, 60, 40, 80,                # millions of people in 1990
                   410, 190, 75, 45, 95],               # and in 2020
}
pm.facts.population_by_income(data=my_world, year=[1990, 2020]).plot()""",
    own_words="Income needs the same prices in both years, and population is in millions.",
    care=(
        "**All people of a country count at its average income.** Rich people in poor countries and poor people in rich countries are not visible. So this is not a poverty rate.",
        "**The dollars have international prices.** They compare what people can buy. With market exchange rates, poor countries would look even poorer.",
        "**A few countries decide the line.** China and India have about 40 percent of the people in this sample, so their growth moves the line most.",
        "**The sample has only countries with data for all years.** Countries that split up, or that had wars, are often missing.",
    ),
    yours="Which share of the people lived in countries poorer than your country in 1960, and which share in 2019? Did your country move up or down in this order?",
)

PAGES["output_and_population"] = Study(
    title="GDP, population, and GDP per person",
    question="Does an economy grow because it has more people, or because each person produces more?",
    idea="""GDP is the number of people times **GDP per person**. So the growth rate of GDP is about the sum of two growth rates: the one of the population, and the one of GDP per person. The size of an economy matters for its weight in the world. GDP per person matters for how people live. This graph shows the three together.""",
    call="pm.facts.output_and_population().plot()",
    graphs=[
        ("One country since 1950", "Each line has 100 in the first year. **Predict:** in Bolivia, did the population or GDP per person grow more since 1950?", 'pm.facts.output_and_population("Bolivia", start=1950).plot()'),
        ("Growth rates by decade", "In each decade, the growth rate of GDP is about the sum of the other two. **Predict:** in which decade did the population of Japan begin to fall?", 'pm.facts.output_and_population("Japan", form="growth", by="decade", start=1960).plot()'),
        ("Only the population", "With one measure, many countries fit into one graph. `measure=\"population\"` shows people in millions.", 'pm.facts.output_and_population(["Bolivia", "Chile", "Ecuador"], measure="population", form="level", start=1950).plot()'),
        ("The size of economies", "`measure=\"output\"` is GDP. On a ratio scale, a steeper line is faster growth. **Predict:** which of the three economies grew fastest before 1973?", 'pm.facts.output_and_population(["Japan", "Germany", "United States"], measure="output", form="log", start=1950).plot()'),
        ("Only GDP per person", "`measure=\"income\"` is GDP per person. The table `\"years\"` has one row for each year, and `\"countries\"` one row for each country.", 'pm.facts.output_and_population(["Bolivia", "Peru", "Chile"], measure="income", form="level", start=1950).table("countries")'),
    ],
    own="""my_country = {
    "year": [2000, 2005, 2010, 2015, 2020],
    "output": [40, 48, 60, 74, 78],                # GDP, billions of dollars
    "income": [5000, 5647, 6667, 7789, 7800],      # GDP for one person, dollars
    "population": [8.0, 8.5, 9.0, 9.5, 10.0],      # millions of people
}
pm.facts.output_and_population(country="My country", data=my_country).plot()""",
    own_words="Check your numbers: GDP in billions is GDP per person times the population in millions, divided by 1,000.",
    care=(
        "**The sum is not exact.** With large growth rates, the product of the two adds a little. For small rates, the sum is a very good approximation.",
        "**An index hides the level.** All three lines begin at 100, so the graph says nothing about how rich the country is.",
        "**The two parts are not independent.** Income can change how many children families have, and the age of the population can change income. The sum is arithmetic, and it does not say what causes growth.",
        "**Large numbers hide small ones.** GDP grows much more than the other two, so their lines look flat. Draw one of them alone with `measure=`, or compare growth rates with `form=\"growth\"`.",
    ),
    yours="Draw your country with `form=\"growth\"` and `by=\"decade\"`. In which decade did the population give the largest part of the growth of GDP?",
)

PAGES["output_per_worker"] = Study(
    title="Output per worker",
    question="How much does one worker produce, and do countries differ less or more than in income per person?",
    idea="""**Output per worker** is GDP divided by the number of people who work. It is a simple measure of the productivity of labor. Income per person can be low because workers produce little, or because few people work. Output per worker looks only at the first reason, so it is the number that development accounting explains.""",
    call="pm.facts.output_per_worker().plot()",
    graphs=[
        ("Compared with the United States", "**Predict:** did Bolivia, Peru, and Chile come closer to the United States since 1970?", 'pm.facts.output_per_worker(["Bolivia", "Peru", "Chile"], form="relative").plot()'),
        ("One country among the OECD", "**Predict:** Japan was above the middle of the OECD in 1990. Is it still there in 2023?", 'pm.facts.output_per_worker("OECD", country="Japan", start=1990).plot()'),
        ("Income groups on a ratio scale", "Each line is the median country of a group. **Predict:** which of the four lines is the flattest since 2000?", 'pm.facts.output_per_worker("all", start=1990, by="income", form="log").plot()'),
        ("Growth by decade", "Growth comes from real GDP at national prices. **Predict:** in which decade did output per worker grow fastest in China?", 'pm.facts.output_per_worker(["Bolivia", "Nigeria", "China"], form="growth", start=1990, by="decade").plot()'),
        ("Two years for a few countries", "A list of years draws two bars for each country.", 'pm.facts.output_per_worker(["Bolivia", "Peru", "Chile", "Japan", "Mexico"], year=[1990, 2023]).plot()'),
        ("The numbers as a table", "The table `\"years\"` has one row for each year, and `\"countries\"` one row for each country.", 'pm.facts.output_per_worker(["Bolivia", "Peru", "Chile"], form="relative").table("countries")'),
    ],
    own="""my_country = {
    "year": [2000, 2005, 2010, 2015, 2020],
    "output_per_worker": [21000, 22500, 25800, 28000, 27100],   # dollars of one year
}
pm.facts.output_per_worker(country="My country", data=my_country).plot()""",
    own_words="The dollars need the prices of one year. A column `country` lets the table hold several countries.",
    care=(
        "**A worker is not an hour.** In some countries, people work many more hours in a year. Output per hour then tells another story.",
        "**Workers are hard to count.** In countries with many small farms and family businesses, the number of workers is an estimate.",
        "**Levels and growth have different prices.** International prices compare countries in one year. National prices follow one country over time. So the growth rate can differ from the rise of the levels.",
        "**GDP can hold more than the work of the people.** Oil, gas, and the profits of foreign firms make it large in a few small countries, such as Ireland.",
    ),
    yours="Compare income per person and output per worker in your country, both with `form=\"relative\"`. For income per person, write `measure=\"Penn World Table\"` too, so both numbers have the same source. Is the gap to the United States larger in one of them? What does this say about how many people work?",
)

PAGES["predicted_and_actual_income"] = Study(
    title="Predicted and actual income",
    question="Can differences in capital explain why some countries are rich and others are poor?",
    idea="""A model makes a **prediction** of income for each country, and the data have the **actual income**. If the model were right, all points would stand on the line on which both are equal. The production model uses only capital per person, and it gives the same productivity to every country. The distance from the line shows what capital cannot explain. In the model, this distance is **total factor productivity**.""",
    call="pm.facts.predicted_and_actual_income().plot()",
    graphs=[
        ("One country among all", "A name marks the country. **Predict:** the capital of Bolivia predicts an income of about 40 percent of the United States. Is actual income higher or lower?", 'pm.facts.predicted_and_actual_income("Bolivia").plot()'),
        ("An earlier year", "**Predict:** in 1980, how many of 111 countries were poorer than the model predicts: about half, or almost all?", "pm.facts.predicted_and_actual_income(year=1980).plot()"),
        ("Without a ratio scale", "With `form=\"level\"`, rich countries spread out, and poor countries stand close together near zero. The usual `form=\"log\"` shows them better.", 'pm.facts.predicted_and_actual_income(form="level", country="Japan").plot()'),
        ("The Solow model", "`model=\"production\"` is the usual one. `model=\"Solow\"` predicts income in 1985 from the investment rate and the growth of the population. Here the prediction is a regression, so it is right on average.", 'pm.facts.predicted_and_actual_income(model="Solow").plot()'),
        ("The Solow model with schooling", "`model=\"augmented Solow\"` also uses schooling. **Predict:** do the points come closer to the line?", 'pm.facts.predicted_and_actual_income(model="augmented Solow").plot()'),
        ("The countries farthest from the prediction", "The table `\"farthest\"` has the countries where the model fails most. The table `\"points\"` has all countries.", 'pm.facts.predicted_and_actual_income().table("farthest")'),
    ],
    own="""my_test = {
    "country": ["North", "South", "East", "West", "Center"],
    "year": [2020] * 5,
    "income": [12, 25, 38, 61, 90],            # percent of the richest country
    "predicted": [41, 47, 62, 80, 97],         # what my model says, in the same unit
}
pm.facts.predicted_and_actual_income(data=my_test).plot()""",
    own_words="Both columns need the same unit. So you can test the predictions of any model, also of your own.",
    care=(
        "**The distance is everything that the model leaves out.** Schooling, health, institutions, natural resources, and errors in the data all stand in it.",
        "**The first model is given, and the other two are fitted.** The production model takes its exponent from the share of capital in income. The two Solow models come from a regression, so they are right on average by construction. The production model has no such help, and it predicts too much income for almost every country.",
        "**Capital is an estimate.** It adds up the investment of many years, and it depends on the depreciation rate.",
        "**Capital is not independent of productivity.** A productive country invests more. So a good fit does not show that capital alone makes a country rich.",
    ),
    yours="Find your country in the graph. How large is its income in percent of the prediction? Then draw `year=1980`. Did your country come closer to the line?",
)

PAGES["productivity_and_income"] = Study(
    title="Productivity and income across countries",
    question="Are rich countries rich because they use their resources better?",
    idea="""**Total factor productivity** is the part of output that capital and labor do not explain. In the production model, it is the letter A. Two countries can have the same capital per person, and one of them still produces more. This graph puts productivity beside income per person, both in percent of the United States.""",
    call="pm.facts.productivity_and_income().plot()",
    graphs=[
        ("One region, and one country", "**Predict:** Bolivia has 13 percent of the income of the United States. Is its productivity also 13 percent, or higher?", 'pm.facts.productivity_and_income("Latin America and Caribbean", country="Bolivia").plot()'),
        ("One country over the years", "With one name, each point is one year. **Predict:** did productivity in China rise together with income?", 'pm.facts.productivity_and_income("China").plot()'),
        ("Changes instead of levels", "Two series that both grow always seem to belong together. `form=\"change\"` compares each year with the one before. This is a harder test. But productivity is calculated from income, so a part of the pattern stays also here.", 'pm.facts.productivity_and_income("China", form="change").plot()'),
        ("Another year, without a ratio scale", "`year=` chooses the year, and `form=\"level\"` has normal axes. The usual one is `form=\"log\"`.", 'pm.facts.productivity_and_income(year=1980, form="level").plot()'),
        ("Which countries are far from the line?", "The graph `\"points\"` is the first one, and the graph `\"misses\"` shows the distance from the line. A country above zero has more productivity than its income suggests.", 'pm.facts.productivity_and_income().plot("misses")'),
        ("The numbers as a table", "The table `\"line\"` has the slope and its interval, `\"outliers\"` the countries far from the line, and `\"points\"` all of them.", 'pm.facts.productivity_and_income().table("outliers")'),
    ],
    own="""my_region = {
    "country": ["North", "South", "East", "West", "Center", "Islands"],
    "year": [2020] * 6,
    "income": [10, 18, 27, 45, 70, 100],            # percent of the Islands
    "productivity": [27, 33, 44, 58, 80, 100],      # percent of the Islands
}
pm.facts.productivity_and_income(data=my_region).plot()""",
    own_words="Both columns are in percent of one country. A line needs at least five countries.",
    care=(
        "**The two variables have a common part.** Productivity is income divided by the cube root of capital. So a close fit is no surprise, and it is no evidence for a theory.",
        "**Productivity is a leftover.** It holds technology, but also schooling, the use of machines, natural resources, and every error in the data.",
        "**Oil makes a country look productive.** A part of this income is the value of the oil in the ground, and not the result of capital and labor.",
        "**The line does not say what makes a country productive.** The graph shows where to look, and not why.",
    ),
    yours="Choose two countries with about the same income per person. Which of them has the higher productivity? What does this say about their capital per person?",
)

PAGES["productivity"] = Study(
    title="Total factor productivity over the years",
    question="How fast do economies learn to produce more with the same resources?",
    idea="""**Total factor productivity** grows when output grows more than capital and labor explain. In models with ideas, it is the only source of growth of output per person in the long run. Nobody can measure it directly. Statisticians subtract the contribution of capital and labor from the growth of output, and the rest is productivity. Its growth rate changes much from decade to decade.""",
    call="pm.facts.productivity().plot()",
    graphs=[
        ("Three countries", "For most countries there is one measure, `measure=\"whole economy\"`. Each country has 100 in the year 2000. **Predict:** which of the three countries had more productivity in 2023 than in 1990?", 'pm.facts.productivity(["Bolivia", "Peru", "Chile"], start=1990).plot()'),
        ("One country among the OECD", "**Predict:** has productivity in Italy grown since 2000?", 'pm.facts.productivity("OECD", country="Italy", start=1990).plot()'),
        ("Growth by decade", "**Predict:** in Japan, was the growth of productivity higher in the 1980s or in the 1990s?", 'pm.facts.productivity(["Bolivia", "Japan"], start=1980, form="growth", by="decade").plot()'),
        ("Private business and manufacturing", "The United States has `measure=\"private business\"` and `measure=\"manufacturing\"`. With `average=10`, you see the growth rate of the last ten years. **Predict:** did the growth of productivity slow down after 2005?", 'pm.facts.productivity(measure="private business", form="growth", average=10).plot()'),
        ("Growth without the business cycle", "In a recession, machines stand still, and output for each machine falls. This is not a loss of knowledge. `measure=\"adjusted growth\"` takes this change out.", 'pm.facts.productivity(measure="adjusted growth", by="decade").plot()'),
        ("The numbers as a table", "The table `\"years\"` has one row for each year, and `\"countries\"` one row for each country.", 'pm.facts.productivity(["Bolivia", "Peru", "Chile"], start=1990).table("countries")'),
    ],
    own="""my_country = {
    "year": [2000, 2005, 2010, 2015, 2020],
    "productivity": [100, 104, 109, 111, 108],   # an index, 2000 = 100
}
pm.facts.productivity(country="My country", measure="whole economy", data=my_country).plot()""",
    own_words="An index has no unit, so the first number can be 100. Without `measure=`, the column has the name `private_business`.",
    care=(
        "**Compare growth, and not levels.** Every country has 100 in the same year, so the height of a line does not say who is more productive.",
        "**Productivity is a leftover.** An error in GDP, in capital, or in hours of work goes into it.",
        "**One year says little.** In recessions, firms keep workers and machines that they do not use fully. Ten years are a better horizon.",
        "**Different measures are not the same.** The series for private business of the United States and the one for whole economies come from different sources and count different things.",
    ),
    yours="Draw the productivity of your country and of two neighbors since 1990. In which years does it fall? Compare them with `pm.facts.real_output()`: were these years recessions?",
)
