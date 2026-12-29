from shapes import Study

PAGES: dict[str, Study] = {}

PAGES["real_output"] = Study(
    title="Real GDP",
    question="How large is the economy, and in which years did it shrink?",
    idea="""**Real GDP** is everything that a country produces in one year or one quarter, at prices that do not change. So when real GDP rises, the country produces more, and not only at higher prices. In the long run it grows. In a **recession** it falls for some months or years, and the short-run chapters of the book ask why.""",
    call="pm.facts.real_output().plot()",
    graphs=[
        ("Countries in the pandemic", "A start with a quarter gives quarterly numbers for the members of the OECD, with 100 in the first quarter. **Predict:** which of the three countries had the deepest fall in 2020?", 'pm.facts.real_output(["United States", "Japan", "Spain"], start="2019 Q4").plot()'),
        ("Bolivia, Peru, and Japan", "With `form=\"index\"`, all three countries begin at 100. The graph then compares how much they grew, and not how large they are.", 'pm.facts.real_output(["Bolivia", "Peru", "Japan"], start=1990, form="index").plot()'),
        ("The size of three large economies", "On a ratio scale, a steeper line is faster growth. **Predict:** in which decade does the line of China cross the line of the United States?", 'pm.facts.real_output(["United States", "China", "Japan"], start=1970, form="log").plot()'),
        ("One bad year in all countries", "Bars show the growth of each country in 2020, and Bolivia is the marked one. **Predict:** did any country grow in that year?", 'pm.facts.real_output("all", country="Bolivia", form="growth", year=2020).plot()'),
        ("Growth by decade", "`by=\"decade\"` gives one rate for ten years, so the ups and downs of single years disappear.", 'pm.facts.real_output("Japan", form="growth", by="decade").plot()'),
        ("Two tables", "`.table(\"years\")` has the numbers of the graph. `.table(\"countries\")` has one row for each country, with its first, last, average, smallest, and largest number.", 'pm.facts.real_output(["Bolivia", "Peru", "Japan"], start=2000, form="growth").table("countries")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "real_output": [41.2, 42.3, 38.9, 41.5, 43.0, 44.1],   # billions, at the prices of 2015
}
pm.facts.real_output(country="My country", data=my_country, form="growth").plot()""",
    own_words="The table needs the year and real GDP. Any unit is fine, but the prices must be the ones of one fixed year.",
    care=(
        "**A large economy is not a rich one.** Real GDP grows when there are more people. For the standard of living, look at `pm.facts.income_per_person()`.",
        "**The unit is not the same in every call.** The United States alone is in dollars of one year. Several countries are in dollars with the same purchasing power, because the exchange rate hides that prices are lower in poor countries.",
        "**Growth can be measured in two ways.** Here a quarter is compared with the same quarter one year before. News reports often compare it with the quarter before, and then the numbers are different.",
        "**The newest numbers change.** They are first estimates, and statistical offices correct them later.",
    ),
    yours="Choose your country and draw its growth since 1980. List the years in which real GDP fell, and find out what happened in one of them.",
)

PAGES["actual_and_potential_output"] = Study(
    title="Actual and potential output",
    question="Does an economy produce as much as it could?",
    idea="""**Potential output** is what an economy can produce when workers and machines are used as much as usual, so that inflation has no reason to rise or fall. **Actual output** is what it does produce. The distance between the two lines is short-run output, the variable that the short-run model explains. Nobody can see potential output, so it is always an estimate.""",
    call="pm.facts.actual_and_potential_output().plot()",
    graphs=[
        ("Since 2000", "Over a long time the two lines look like one. A later start shows the distance between them. **Predict:** in which year was actual GDP farthest below potential GDP?", "pm.facts.actual_and_potential_output(start=2000).plot()"),
        ("What people believed in 2007", "The third line is the estimate that was made before the Great Recession. This graph is in dollars of 2017, and the first one in dollars of 2022, so the numbers here are smaller. **Predict:** is the estimate of today above or below the old one?", 'pm.facts.actual_and_potential_output(measure=["actual", "potential", "potential as seen in 2007"]).plot()'),
        ("Bolivia", "Bolivia has no official estimate of potential GDP. The smooth line is a trend of its GDP. **Predict:** where is Bolivia in 2020, above or below the line?", 'pm.facts.actual_and_potential_output("Bolivia", start=1995).plot()'),
        ("How fast can an economy grow?", "One measure can compare countries. The growth of potential GDP is the speed that an economy can keep for a long time. **Predict:** in which of the three countries did it fall and then rise again?", 'pm.facts.actual_and_potential_output(["Japan", "Spain", "Germany"], measure="potential", form="growth").plot()'),
        ("Actual output alone", "`measure=\"actual\"` leaves out the estimates. With `form=\"index\"`, the first year with data for all countries is 100.", 'pm.facts.actual_and_potential_output(["Japan", "Spain", "Germany"], measure="actual", form="index", start=1995).plot()'),
        ("The numbers", "`.table(\"years\")` has the two series, and `.table(\"countries\")` their first and last numbers.", "pm.facts.actual_and_potential_output(start=2006, end=2015).table(\"years\", every=1)"),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "actual": [41.2, 42.3, 38.9, 41.5, 43.0, 44.1],      # billions, at the prices of 2015
    "potential": [41.0, 41.8, 42.4, 43.0, 43.6, 44.3],   # in the same unit
}
pm.facts.actual_and_potential_output(country="My country", data=my_country).plot()""",
    own_words="Both series need the same unit. Without an official estimate, you can use the trend of `pm.business_cycle()`.",
    care=(
        "**Potential output is an estimate.** Different institutions have different numbers for the same year, and each of them changes its numbers later.",
        "**Old estimates and new ones can be far apart.** When output stays low for a long time, the estimates of potential output are often lowered too. Then the distance looks small, although much output was lost.",
        "**A trend is not the same as an official estimate.** The numbers of Bolivia and the years before 1949 in the United States come from a smooth line through GDP itself.",
    ),
    yours="Draw the three lines for the United States again, and read the distance between the two estimates of potential GDP in 2017. How much output is this, in percent? Write down two possible reasons.",
)

PAGES["short_run_output"] = Study(
    title="Short-run output",
    question="How far is an economy above or below its potential?",
    idea="""**Short-run output** is the distance between actual GDP and potential GDP, in percent of potential GDP. At −3 percent, the economy produces 3 percent less than it could with the usual use of its workers and machines. Above zero, firms work more than usual. The short-run model of the book is about this one variable, and central banks look at it before they change the interest rate.""",
    call="pm.facts.short_run_output().plot()",
    graphs=[
        ("Bolivia and Japan", "The line of Bolivia comes from a smooth trend, and the line of Japan from an official estimate. **Predict:** which of the two was farther below zero in 2009?", 'pm.facts.short_run_output(["Bolivia", "Japan"], start=1990).plot()'),
        ("One country among the members of the OECD", "The gray lines are the other members. In a world recession, most lines fall together.", 'pm.facts.short_run_output("OECD", country="Japan", start=2000).plot()'),
        ("One year for all", "**Predict:** was every member of the OECD below its potential in 2009?", 'pm.facts.short_run_output("OECD", country="Spain", year=2009).plot()'),
        ("The past also changes", "The measure `\"latest\"` uses the data of today, and `\"as seen in 2023\"` the data that people had in that year. **Predict:** do the two lines agree about 2022?", 'pm.facts.short_run_output(measure=["latest", "as seen in 2023"], start=2000).plot()'),
        ("How fast it changes", "`form=\"change\"` compares each quarter with the same quarter one year before, in percentage points.", 'pm.facts.short_run_output(form="change", start=2000).plot()'),
        ("Two tables", "`.table(\"years\")` has the numbers of the graph, and `.table(\"countries\")` the first, last, average, smallest, and largest number of each country. The United States has other numbers here than in the first graph, in 2025 even with another sign. Beside other countries, they come from the OECD, and alone from the budget office of the parliament of the United States. This shows how uncertain such estimates are.", 'pm.facts.short_run_output(["Bolivia", "Japan", "United States"], start=1990).table("countries")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "short_run_output": [0.5, 1.2, -8.3, -3.5, -1.4, -0.5],   # percent of potential GDP
}
pm.facts.short_run_output(country="My country", data=my_country).plot()""",
    own_words="With actual and potential GDP, calculate it yourself: 100 × (actual − potential) / potential.",
    care=(
        "**It is not measured, but estimated.** Half of it is potential output, which nobody can see. An error of 1 percent there is an error of 1 percentage point here.",
        "**The last years are the least certain.** They change when new data come, as the graph with two measures shows. A central bank has to decide with the first numbers.",
        "**Below zero is not the same as a recession.** In a recession output falls. After it, output grows again, but it can stay below its potential for years.",
    ),
    yours="Find the quarter in which short-run output of the United States crossed zero again after the Great Recession. How many years after the start of the recession was it?",
)

PAGES["short_run_output_and_inflation"] = Study(
    title="Short-run output and inflation",
    question="Does inflation rise when an economy produces more than its potential?",
    idea="""The **Phillips curve** says that inflation rises when output is above its potential, and that it falls when output is below. Each point is one year of a country: short-run output on the horizontal axis, and the change of inflation on the vertical axis. If the curve is right, the points go up from left to right. The data show how clear this pattern is.""",
    call="pm.facts.short_run_output_and_inflation().plot()",
    graphs=[
        ("Bolivia", "**Predict:** will the points of Bolivia follow the same line? Look at the interval in the text, and not only at the slope.", 'pm.facts.short_run_output_and_inflation(country="Bolivia").plot()'),
        ("The level of inflation, year by year", "`inflation=\"level\"` shows inflation itself, and a thin line goes from year to year. In a short period, output and inflation often move in a loop. **Predict:** what comes first after 1979, lower output or lower inflation?", 'pm.facts.short_run_output_and_inflation(inflation="level", start=1976, end=1986).plot()'),
        ("Many countries in one year", "Now each point is a country in 2009, and Japan is the marked one.", 'pm.facts.short_run_output_and_inflation("OECD", country="Japan", year=2009).plot()'),
        ("The two variables over the years", "`.plot(\"points\")` is the first graph. `.plot(\"over time\")` draws the same numbers as two lines, so you see which years belong together.", 'pm.facts.short_run_output_and_inflation().plot("over time")'),
        ("What the line does not say", "`.plot(\"misses\")` shows how far each year is from the line. **Predict:** in which two decades are the largest distances?", 'pm.facts.short_run_output_and_inflation().plot("misses")'),
        ("The line as a table", "`.table(\"line\")` has the slope and its interval, `.table(\"outliers\")` the points far from the line, and `.table(\"points\")` all points.", 'pm.facts.short_run_output_and_inflation().table("line")'),
    ],
    own="""my_country = {
    "year": [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023],
    "short_run_output": [0.4, 0.9, 1.3, 1.1, 0.6, -6.2, -2.1, 0.2, 0.8],   # percent of potential GDP
    "inflation_change": [0.1, 0.3, 0.6, 0.2, 0.1, -1.4, 0.7, 2.9, -0.6],   # percentage points
}
pm.facts.short_run_output_and_inflation(country="My country", data=my_country).plot()""",
    own_words="A line needs at least five years. More years give a more certain line.",
    care=(
        "**A pattern is not a proof.** Oil prices, taxes, and the central bank also move inflation, and some of them move output at the same time.",
        "**The slope is uncertain.** Read the interval in the text. When it has zero inside, the data do not show a clear pattern.",
        "**A good central bank can hide the curve.** If it keeps inflation at its target, inflation changes little, and then no pattern is left to see.",
        "**Short-run output is an estimate**, and an error in it moves the points to the left or to the right.",
    ),
    yours="Draw the points of the United States for 1960 to 1985, and then for 1990 to 2019. In which period is the line steeper? Write down one explanation, and say which data could test it.",
)

PAGES["short_run_output_and_unemployment"] = Study(
    title="Short-run output and unemployment",
    question="How much does unemployment rise when output falls below its potential?",
    idea="""When firms produce less, they need fewer workers. **Cyclical unemployment** is the unemployment rate minus its natural rate, the rate of normal times. The **law of Okun** describes a pattern in the data of the United States: when output is 1 percent below its potential, the unemployment rate is a little more than half a point above its natural rate. So a known number about output says something about jobs.""",
    call="pm.facts.short_run_output_and_unemployment().plot()",
    graphs=[
        ("Bolivia", "In Bolivia, many people work for themselves or without a contract. **Predict:** is the line of Bolivia steeper or flatter than the one of the United States?", 'pm.facts.short_run_output_and_unemployment(country="Bolivia").plot()'),
        ("Changes from year to year", "`form=\"change\"` uses the change of both variables. Then the natural rate matters much less.", 'pm.facts.short_run_output_and_unemployment(country="Japan", form="change").plot()'),
        ("Many countries in one year", "Each point is a member of the OECD in 2010, and Spain is the marked one.", 'pm.facts.short_run_output_and_unemployment("OECD", country="Spain", year=2010).plot()'),
        ("The unemployment rate itself", "The usual measure is `\"cyclical unemployment\"`. With `\"unemployment rate\"`, nobody has to estimate a natural rate. **Predict:** does the line describe more or less of the differences between the years?", 'pm.facts.short_run_output_and_unemployment(measure="unemployment rate").plot()'),
        ("Over the years, and the distances from the line", "`.plot(\"points\")` is the first graph. `.plot(\"over time\")` has the two variables as lines, and `.plot(\"misses\")` the distance of each year from the line.", 'pm.facts.short_run_output_and_unemployment().plot("over time")'),
        ("The years far from the line", "The other tables are `\"line\"`, with the slope and its interval, and `\"points\"`, with all years.", 'pm.facts.short_run_output_and_unemployment().table("outliers")'),
    ],
    own="""my_country = {
    "year": [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023],
    "short_run_output": [0.4, 0.9, 1.3, 1.1, 0.6, -6.2, -2.1, 0.2, 0.8],       # percent of potential GDP
    "cyclical_unemployment": [-0.1, -0.3, -0.5, -0.6, -0.4, 2.8, 1.5, 0.3, -0.2],   # percentage points
}
pm.facts.short_run_output_and_unemployment(country="My country", data=my_country).plot()""",
    own_words="Cyclical unemployment is the unemployment rate minus the rate of normal times. A long average is a simple first guess for normal times.",
    care=(
        "**The law of Okun is a pattern, and not a law of nature.** Its slope differs between countries, and it can change over time.",
        "**Two estimates meet here.** Potential output and the natural rate are both estimates. Often the same people make both, with the same data, so the two are not independent.",
        "**Unemployment counts people who look for a job.** When people stop looking, unemployment falls, although nobody found work.",
    ),
    yours="Compare Japan and Spain with `form=\"change\"`. In which of them does unemployment react more to output? Find out how easy it is to lose a job in each of the two countries.",
)

PAGES["pandemic_deaths_and_lost_output"] = Study(
    title="Deaths and lost output in the pandemic",
    question="Did countries with fewer deaths lose more output, or less?",
    idea="""The pandemic of Covid-19 had two large costs. One is the number of people who died. The other is **lost output**: how far real GDP was below its level of the end of 2019, added up over all quarters. If countries had to choose between health and income, the points would go down from left to right. Each point is one country.""",
    call="pm.facts.pandemic_deaths_and_lost_output().plot()",
    graphs=[
        ("Where is Bolivia?", "`country=` marks one country. **Predict:** did Bolivia lose more output than a typical country with as many deaths?", 'pm.facts.pandemic_deaths_and_lost_output(country="Bolivia").plot()'),
        ("Rich countries, with newer data", "`year=2023` is the usual one: deaths until March 2023, and output until the third quarter of 2022. `year=2026` has deaths until August 2026, and output until the second quarter of 2026. **Predict:** is Japan at the left or at the right side?", 'pm.facts.pandemic_deaths_and_lost_output("OECD", country="Japan", year=2026).plot()'),
        ("What the line does not say", "`.plot(\"points\")` is the first graph, and `.plot(\"misses\")` shows how far each country is from the line. A country above zero lost more output than the line says.", 'pm.facts.pandemic_deaths_and_lost_output().plot("misses")'),
        ("How clear is the pattern?", "`.table(\"line\")` has the slope and its interval. The other tables are `\"outliers\"`, the countries far from the line, and `\"points\"`, all countries.", 'pm.facts.pandemic_deaths_and_lost_output().table("line")'),
    ],
    own="""my_regions = {
    "country": ["North", "South", "East", "West", "Center", "Coast"],
    "deaths": [1200, 2100, 800, 1700, 2600, 1500],      # confirmed deaths for each million people
    "lost_output": [4.1, 6.3, 2.2, 5.9, 5.1, 7.4],      # percent of the GDP of one year
}
pm.facts.pandemic_deaths_and_lost_output(data=my_regions).plot()""",
    own_words="Here each row is one country or one region. A line needs at least five of them.",
    care=(
        "**Confirmed deaths are too few in many countries.** Where few people were tested, many deaths have no confirmed reason. So part of the differences comes from tests and not from the disease.",
        "**The points do not show what a policy did.** Countries differ in age, income, tourism, and health care, and all of these matter for both costs.",
        "**The sample is not the world.** Most of these countries are rich or have middle incomes, because the others publish no quarterly GDP.",
        "**Lost output leaves out the growth that did not come.** A country that grew fast before 2020 lost more than this number says.",
    ),
    yours="Find two countries with almost the same death rate and very different lost output. Which differences between the two could matter? Name one that is not a health policy.",
)
