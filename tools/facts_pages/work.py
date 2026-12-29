from shapes import Study

PAGES: dict[str, Study] = {}

PAGES["employment_rate"] = Study(
    title="The employment rate",
    question="How many adults have a job, and does this number fall in every recession?",
    idea="""The **employment rate** is the share of all adults who have a job. It counts everybody: people with a job, people who look for one, and people who do not look. So it also changes when more people study, retire, or stay at home. The unemployment rate cannot show this, because it leaves out the people who do not look for a job.""",
    call="pm.facts.employment_rate().plot()",
    graphs=[
        ("Three countries", "One number for each year since 1991. **Predict:** in which of the three countries do most adults have a job, Bolivia, Japan, or South Africa?", 'pm.facts.employment_rate(["Bolivia", "Japan", "South Africa"]).plot()'),
        ("One country among its neighbors", "The gray lines are the other countries of Latin America and the Caribbean, and Bolivia is the marked one. **Predict:** is Bolivia near the top, in the middle, or near the bottom?", 'pm.facts.employment_rate("Latin America and Caribbean", country="Bolivia").plot()'),
        ("One year for all members of a group", "Bars compare the members of the OECD in 2019, the last year before the pandemic. **Predict:** which part of Europe is at the lower end?", 'pm.facts.employment_rate("OECD", country="Japan", year=2019).plot()'),
        ("Rich and poor countries", "Each line is the median country of its income group. **Predict:** do more adults work in rich countries or in poor ones? A poor family can often not afford to be without work.", 'pm.facts.employment_rate("all", by="income").plot()'),
        ("Decades instead of months", "The average of ten years hides recessions and shows the slow movement. **Predict:** which decade had the highest employment rate in the United States?", 'pm.facts.employment_rate(by="decade").plot()'),
        ("The numbers as a table", "`.table()` has the years, and `.table(\"countries\")` has one row for each country, with its first, its last, its lowest, and its highest number.", 'pm.facts.employment_rate(["Bolivia", "Japan", "South Africa"]).table("countries")'),
    ],
    own="""my_region = {
    "year": [2019, 2020, 2021, 2022, 2023, 2024],
    "employment_rate": [61.2, 55.4, 57.9, 59.6, 60.8, 61.1],   # percent of all adults
}
pm.facts.employment_rate(country="My region", data=my_region).plot()""",
    own_words="The table needs the year and the employment rate. With a column `country`, it can hold several regions.",
    care=(
        "**A high rate is not always good news.** In a poor country, many people work because they have no savings and no benefits. The number says nothing about wages or hours.",
        "**An adult is not the same everywhere.** The monthly numbers of the United States count people of 16 years and older. The yearly numbers of all countries begin at 15 years, and they are estimates.",
        "**Age matters.** A country with many retired people has a lower employment rate, also when everybody else has a job.",
    ),
    yours="Draw the employment rate of your country and of two neighbors. Find the year in which it fell most, and look for a recession in that year with `pm.facts.real_output()` or `pm.business_cycle()`.",
)

PAGES["unemployment_rate"] = Study(
    title="The unemployment rate",
    question="How many people look for a job and do not find one?",
    idea="""The **labor force** has everybody with a job and everybody who looks for one. The **unemployment rate** is the share of the labor force that has no job and looks for one. It rises fast in a recession and falls slowly after it. But it is not zero in good years, because it takes time to find a job. The long-run level is the **natural rate**, the topic of Chapter 7 of the book.""",
    call="pm.facts.unemployment_rate().plot()",
    graphs=[
        ("Three economies since the 1950s", "Europe is the euro area with its first 12 members. **Predict:** was unemployment in Europe always higher than in the United States?", 'pm.facts.unemployment_rate(["United States", "Europe", "Japan"]).plot()'),
        ("Three countries of South America", "**Predict:** which country has the lowest unemployment rate today, Bolivia, Peru, or Chile? Remember that many people in Bolivia and Peru work without a contract, and they count as employed.", 'pm.facts.unemployment_rate(["Bolivia", "Peru", "Chile"], start=1990).plot()'),
        ("One country among many", "Spain is the marked line, and the gray lines are other members of the OECD. **Predict:** what happened to Spain after 2008?", 'pm.facts.unemployment_rate("OECD", country="Spain", start=2000).plot()'),
        ("Only a few months", "Write the months in quotation marks. **Predict:** how many months did it take until the unemployment rate of April 2020 was cut in half?", 'pm.facts.unemployment_rate(start="2019-01", end="2022-12").plot()'),
        ("The average of a period", "Two years in round brackets give an average, so one unusual year decides less.", 'pm.facts.unemployment_rate(["Bolivia", "Spain", "Japan", "Chile"], year=(2015, 2019)).plot()'),
        ("The change over one year", '`form="change"` compares each month with the same month one year before, in percentage points. The change is above zero when unemployment rises, as in a recession, and below zero when it falls, as in a recovery.', 'pm.facts.unemployment_rate(form="change", end=2019).plot()'),
        ("The numbers as a table", "", 'pm.facts.unemployment_rate(["Bolivia", "Peru", "Chile"], start=2010).table()'),
    ],
    own="""my_city = {
    "year": [2019, 2020, 2021, 2022, 2023, 2024],
    "unemployment_rate": [6.8, 11.5, 9.2, 7.6, 7.1, 6.9],   # percent of the labor force
}
pm.facts.unemployment_rate(country="My city", data=my_city).plot()""",
    own_words="The table needs the year and the unemployment rate. With a column `country`, it can hold several cities.",
    care=(
        "**People who stop looking are not in the number.** When many of them give up, the unemployment rate falls, and nobody has found a job. Look at the employment rate too.",
        "**A low rate does not mean good jobs.** Where people have no unemployment benefits, they take any work. One hour of work in a week is enough to count as employed.",
        "**Definitions differ.** Each country has its own survey, so a difference of one or two points between countries says little.",
    ),
    yours="Compare your country with Japan since 1990. Then draw the employment rate for the same two countries. Do the two graphs tell the same story?",
)

PAGES["unemployment_forecasts"] = Study(
    title="Forecasts of unemployment in the Great Recession",
    question="How well did experts know in 2009 what would happen to unemployment?",
    idea="""In February 2009, the parliament of the United States decided on a large **fiscal stimulus**: more spending and lower taxes. A few days before the last vote, the budget office of the parliament published **forecasts** of unemployment, one without the program and two with it. This graph puts the forecasts beside the months that followed. It shows two things: how deep the recession was, and how uncertain a forecast is.""",
    call="pm.facts.unemployment_forecasts().plot()",
    graphs=[
        ("Only the years of the recession", "The peak of 2020 has nothing to do with these forecasts, so `end=2014` leaves it out. **Predict:** was unemployment above or below all three forecasts in 2010?", "pm.facts.unemployment_forecasts(end=2014).plot()"),
        ("The forecast without the program", 'The names of the lines are `"what happened"`, `"forecast without the program"`, `"forecast with a small effect of the program"`, and `"forecast with a large effect of the program"`. This graph has two of them. **Predict:** when did unemployment fall below the forecast without the program?', 'pm.facts.unemployment_forecasts(measure=["what happened", "forecast without the program"], end=2019).plot()'),
        ("The two forecasts with the program", "The office did not know how strongly the program would act, so it gave a small and a large effect. **Predict:** which of the two was farther from what happened in 2010?", 'pm.facts.unemployment_forecasts(measure=["what happened", "forecast with a small effect of the program", "forecast with a large effect of the program"], end=2014).plot()'),
        ("The largest misses", '`.table("misses")` compares each forecast with the average of October to December of its year, and shows the largest distance. `.table()` has all numbers.', 'pm.facts.unemployment_forecasts(end=2014).table("misses")'),
    ],
    own="""my_country = {
    "year": [2009, 2010, 2011, 2012],
    "unemployment_rate": [8.0, 9.6, 9.1, 8.2],       # what happened, percent of the labor force
    "without_the_program": [8.4, 8.8, 8.0, 7.2],     # the forecasts, in the same unit
    "with_a_small_effect": [8.1, 8.2, 7.6, 7.0],
    "with_a_large_effect": [7.8, 7.4, 7.0, 6.8],
}
pm.facts.unemployment_forecasts(country="My country", data=my_country).plot()""",
    own_words="Your table needs what happened and the three forecasts.",
    care=(
        "**The graph does not show the effect of the program.** For this, we would need the same years without it, and nobody can see them. Unemployment above the forecast can mean a weak program, or a recession that was deeper than the office knew.",
        "**The office did not know the present.** In February 2009, the first numbers for GDP at the end of 2008 were much too high. A forecast that begins at a wrong point misses its goal, also with a good model.",
        "**One forecast is one case.** It cannot say if this office is good or bad at forecasts in general.",
    ),
    yours="Somebody says: unemployment was higher than the forecast with the program, so the program made it worse. Write two sentences that explain why this graph cannot show it.",
)

PAGES["number_of_jobs"] = Study(
    title="The number of jobs",
    question="How many jobs does an economy have, and where are they?",
    idea="""The **number of jobs** grows with the population over the long run, and it falls in recessions. In the United States, firms report it each month, so it is one of the first numbers that show a recession. The number for **manufacturing**, the making of goods in factories, tells another story: its share of all jobs falls in many rich countries, because factories need fewer workers for each good and people spend more on services.""",
    call="pm.facts.number_of_jobs().plot()",
    graphs=[
        ("Three countries on one scale", 'Japan has many more jobs than Bolivia, so the numbers themselves are hard to compare. With `form="index"`, each country begins at 100. **Predict:** in which countries did the number of jobs more than double?', 'pm.facts.number_of_jobs(["Bolivia", "Peru", "Japan"], form="index").plot()'),
        ("Jobs in manufacturing", '`measure="manufacturing"` has only the jobs in factories, and `measure="all"` is the usual one. **Predict:** in which decade did the United States have the most of these jobs?', 'pm.facts.number_of_jobs(measure="manufacturing").plot()'),
        ("The share of manufacturing", '`measure="manufacturing share"` compares these jobs with all jobs of a country. **Predict:** did the share fall only in the United States, or also in Japan and South Korea?', 'pm.facts.number_of_jobs(["Japan", "South Korea", "United States"], measure="manufacturing share").plot()'),
        ("Rich and poor countries", "The median country of each income group. In 1991, a group with more income had a larger share of manufacturing. **Predict:** is this still so today?", 'pm.facts.number_of_jobs("all", measure="manufacturing share", by="income").plot()'),
        ("From one month to the next", '`measure="monthly change"` is in percent, and it is only for the United States. A long time below zero is a sign of a recession.', 'pm.facts.number_of_jobs(measure="monthly change", start=2005, end=2012).plot()'),
        ("Growth over five years", '`average=5` with `form="growth"` gives the yearly growth rate of the last five years, so single years do not jump up and down.', 'pm.facts.number_of_jobs(["Bolivia", "Japan"], form="growth", average=5).plot()'),
        ("The numbers as a table", "", 'pm.facts.number_of_jobs(["Bolivia", "Peru", "Japan"], start=2015).table()'),
    ],
    own="""my_region = {
    "year": [2019, 2020, 2021, 2022, 2023, 2024],
    "jobs": [1.82, 1.70, 1.74, 1.81, 1.86, 1.90],   # millions: 1.82, and not 1820000
}
pm.facts.number_of_jobs(country="My region", data=my_region, form="index").plot()""",
    own_words="The table needs the year and the number of jobs, in millions.",
    care=(
        "**Jobs and people are not the same.** The monthly numbers of the United States count jobs in the books of firms, so a person with two jobs counts twice, and the self-employed are missing. Graphs with several countries count people with a job, also for the United States.",
        "**More jobs do not mean more income for each person.** When the population grows, the number of jobs usually grows too. The employment rate takes the population into account.",
        "**A smaller share is not a smaller output.** Output in manufacturing can rise while its jobs fall, because each worker makes more.",
    ),
    yours="Draw the share of manufacturing for your country and for South Korea. Is there a year in which the share stops rising? Look for the income per person of that year with `pm.facts.income_per_person()`.",
)

PAGES["job_forecasts"] = Study(
    title="Forecasts of the number of jobs",
    question="Did professional forecasters see the Great Recession coming?",
    idea="""Every quarter, a survey asks **professional forecasters** in the United States what they expect for the next year. Each thin line of this graph is the middle answer of one quarter, for the number of jobs. The thick line is what happened. Policy makers have the same problem as the forecasters: they must act before they know how deep a recession is.""",
    call="pm.facts.job_forecasts().plot()",
    graphs=[
        ("One forecast", 'The lines have the names `"what happened"` and `"forecast of 2007 Q4"` to `"forecast of 2009 Q4"`, one for each quarter. This is the forecast of the summer of 2008, just before the large bank Lehman Brothers failed. **Predict:** how many jobs did the forecasters expect to lose until the summer of 2009?', 'pm.facts.job_forecasts(measure=["what happened", "forecast of 2008 Q3"]).plot()'),
        ("An early, a middle, and a late forecast", "**Predict:** do the forecasts come closer to what happened when the recession is older?", 'pm.facts.job_forecasts(measure=["what happened", "forecast of 2008 Q1", "forecast of 2008 Q4", "forecast of 2009 Q4"]).plot()'),
        ("As growth rates", '`form="growth"` compares each quarter with the same quarter of the year before. Then the revisions of old numbers matter less.', 'pm.facts.job_forecasts(form="growth").plot()'),
        ("The largest miss of each forecast", '`.table("misses")` shows for which quarter each forecast was farthest away, and by how much. `.table()` has all numbers.', 'pm.facts.job_forecasts().table("misses")'),
    ],
    own="""my_country = {
    "year": [2006, 2007, 2008, 2009, 2010],
    "jobs": [9.8, 10.0, 9.7, 9.3, 9.4],                      # what happened, in millions
    "forecast_2007q4": [None, 10.0, 10.1, 10.3, 10.4],       # what somebody expected at the end of 2007
}
pm.facts.job_forecasts(country="My country", data=my_country, measure=["what happened", "forecast of 2007 Q4"]).plot()""",
    own_words="The columns of the forecasts have the names of the usual ones, from `forecast_2007q4` to `forecast_2009q4`. `measure=` says which of them your table has.",
    care=(
        "**A part of each miss is a revision.** The line of what happened has the numbers of today. The forecasters had only the first numbers. Most of these were too high, above all from the autumn of 2008 on.",
        "**The middle answer hides doubts.** The forecasters did not agree with each other. The survey also asks how sure they are, and this graph does not show it.",
        "**Nine quarters are one recession.** The graph cannot say how good these forecasters are in normal years.",
    ),
    yours="Look at the table of the largest misses. In which quarter did the forecasters begin to be right? What had they learned by then?",
)

PAGES["labor_share"] = Study(
    title="The labor share",
    question="Which part of the income of a country goes to its workers?",
    idea="""GDP is also the income of everybody who helps to make it. The **labor share** is the part that goes to workers as wages and benefits. The rest goes to the owners of capital, as profits, rents, and interest. The production model of Chapter 4 of the book takes a constant labor share of two thirds, so it is important to know how constant this share is in the data.""",
    call="pm.facts.labor_share().plot()",
    graphs=[
        ("Three countries", "**Predict:** is the labor share close to two thirds in Bolivia, Japan, and Mexico, or is it lower?", 'pm.facts.labor_share(["Bolivia", "Japan", "Mexico"]).plot()'),
        ("One country among many", "Japan is the marked line, and the gray lines are the other members of the OECD.", 'pm.facts.labor_share("OECD", country="Japan", start=1995).plot()'),
        ("All countries in one year", "**Predict:** how far apart are the country with the largest share and the one with the smallest? Countries with much oil are often at the lower end, because oil needs few workers.", 'pm.facts.labor_share("all", country="Bolivia", year=2015).plot()'),
        ("Groups of countries", "The median country of each income group. Too few poor countries have data, so their group is missing.", 'pm.facts.labor_share("all", by="income", start=1995).plot()'),
        ("Decades", "**Predict:** did the labor share of the United States fall all the time since the 1950s, or only after some decade?", 'pm.facts.labor_share(by="decade").plot()'),
        ("The numbers as a table", "", 'pm.facts.labor_share(["Bolivia", "Japan", "Mexico"], start=2005).table()'),
    ],
    own="""my_country = {
    "year": [2000, 2005, 2010, 2015, 2020],
    "labor_share": [58.0, 56.5, 55.1, 55.8, 54.9],   # percent of GDP
}
pm.facts.labor_share(country="My country", data=my_country).plot()""",
    own_words="The table needs the year and the labor share, in percent of GDP.",
    care=(
        "**The self-employed are the hard part.** The income of a farmer or a shop owner is wage and profit together, and nobody can see the border. Each source splits it in its own way. So the usual graph of the United States and the table of all countries have different levels. That graph also leaves out taxes on production.",
        "**Many numbers are estimates between two years.** Poor countries measure the share only in some years, and the table fills in the years between them.",
        "**A lower share is not a lower wage.** When GDP grows fast, wages can rise and the labor share can fall at the same time.",
    ),
    yours="The production model says that the labor share is constant. Choose five countries, and look at their lines since 1990. For which of them is this a good description, and for which is it not?",
)

PAGES["wages_and_education"] = Study(
    title="Wages and education",
    question="How much more do people with a college degree earn, and is it because few people have one?",
    idea="""The **wage premium** of a college degree says how much more people with a degree earn than people who finished only high school. It is the price of a skill, so it depends on supply and on demand. In the United States, the share of people with a degree and their wage premium rose together for many years. More supply alone would push the premium down, so the demand for skills must have grown too.""",
    call="pm.facts.wages_and_education().plot()",
    graphs=[
        ("Bolivia", "With one country, the graph has both numbers. **Predict:** is the wage premium larger or smaller than in the United States?", 'pm.facts.wages_and_education("Bolivia").plot()'),
        ("How many people have a degree?", '`measure="college share"` has one line for each country. **Predict:** in which of the three countries is the share the largest?', 'pm.facts.wages_and_education(["Bolivia", "Chile", "Japan"], measure="college share").plot()'),
        ("The wage premium in many countries", '`measure="wage premium"` compares the members of the OECD in one year. **Predict:** is the premium larger where many people have a degree, or where few people have one? Then draw `measure="college share"` for the same year, and compare.', 'pm.facts.wages_and_education("OECD", country="Chile", measure="wage premium", year=2024).plot()'),
        ("Three countries of Latin America", "**Predict:** does the premium rise or fall in these countries? Look for the sudden jumps too: they are probably not about wages.", 'pm.facts.wages_and_education(["Bolivia", "Chile", "Mexico"], measure="wage premium").plot()'),
        ("Decades", "The averages of ten years for the United States.", 'pm.facts.wages_and_education(by="decade").table()'),
    ],
    own="""my_country = {
    "year": [2000, 2005, 2010, 2015, 2020],
    "wage_premium": [82.0, 79.5, 75.0, 71.2, 68.4],     # percent more than people with high school
    "college_share": [9.5, 11.8, 14.6, 18.0, 22.3],     # percent
}
pm.facts.wages_and_education(country="My country", data=my_country).plot()""",
    own_words="The table can have both numbers, or only one of them.",
    care=(
        "**The premium is not what a degree gives to one person.** People who go to college differ from other people in more than their degree: in their families, their health, and their grades at school. A part of the difference would exist without college.",
        "**The countries measure different things.** The numbers of the United States compare people of similar age and region who have a job. The numbers of the OECD compare all full-time workers. The numbers of Bolivia compare hourly earnings of all employees.",
        "**A sudden jump is seldom about wages.** In Mexico, the premium falls by more than 40 points from 2016 to 2018, and in Chile by more than 60 points from 2022 to 2023. Wages do not change so fast, so a change in the survey is more likely. Look for slow movements over many years.",
        "**A high premium has two sides.** It is a good reason to study, and it also means a large distance between two groups of workers.",
    ),
    yours="Find a country in which the share of people with a degree rises and the wage premium falls. Explain it with a supply curve and a demand curve for workers with a degree.",
)

PAGES["top_income_share"] = Study(
    title="The income of the richest people",
    question="How much of all income goes to the richest 0.1 percent of the people?",
    idea="""This graph is about the richest **0.1 percent** of the people, one person of a thousand. If everybody had the same income, their **share of all income** would be 0.1 percent too. In truth, it is many times larger. The numbers come from tax data, surveys, and national accounts, and they go back more than a hundred years for some countries.""",
    call="pm.facts.top_income_share().plot()",
    graphs=[
        ("Three countries since 1980", "**Predict:** in which country is the share the largest, Bolivia, Chile, or Japan?", 'pm.facts.top_income_share(["Bolivia", "Chile", "Japan"], start=1980).plot()'),
        ("The long history", "`average=5` shows the average of the last five years at each point, so single years matter less. **Predict:** in which decades did the share fall in all three countries?", 'pm.facts.top_income_share(["United States", "France", "Japan"], average=5).plot()'),
        ("One year for many countries", "**Predict:** is Japan closer to the country with the largest share or to the one with the smallest?", 'pm.facts.top_income_share("OECD", country="Japan", year=2015).plot()'),
        ("Regions of the world", "The median country of each region. Regions with too few countries are left out, and the text below the graph says which ones.", 'pm.facts.top_income_share("all", by="region", start=1990).plot()'),
        ("The numbers as a table", "", 'pm.facts.top_income_share(["Chile", "Japan"], start=2010).table()'),
    ],
    own="""my_country = {
    "year": [1990, 2000, 2010, 2020],
    "top_income_share": [5.1, 6.4, 7.9, 7.6],   # percent of national income
}
pm.facts.top_income_share(country="My country", data=my_country).plot()""",
    own_words="The table needs the year and the share of the richest 0.1 percent, in percent of all income.",
    care=(
        "**Income here is before taxes and benefits.** In many countries, taxes and benefits make the distance between rich and poor people smaller.",
        "**The richest people are hard to count.** They are few, they seldom answer surveys, and a part of their income is not in the tax data. Experts still debate about the numbers of the United States.",
        "**A share says nothing about the size of the cake.** The income of everybody else can grow while the share of the richest people rises. [Growth of income groups](growth_by_income_group.qmd) shows this.",
    ),
    yours="Compare your country with France since 1980. Did the share rise in both? Name one change in policy and one change in technology that could be behind the difference, and say which data you would need to test them.",
)

PAGES["growth_by_income_group"] = Study(
    title="Growth for poor, middle, and rich people",
    question="When a country grows, does the income of everybody grow?",
    idea="""GDP per person is an average. This graph puts the people of a country in the order of their income and shows how fast each group grew. The horizontal axis has the **percentile**: at percentile 10, a tenth of the people have less income, and at percentile 99, only one person of a hundred has more. A flat line means that all groups grew at the same rate. A line that rises to the right means that the rich grew faster.""",
    call="pm.facts.growth_by_income_group().plot()",
    graphs=[
        ("Bolivia", "**Predict:** did the incomes of poor people grow faster or slower than the ones of rich people? The text above the graph says why the early years are uncertain. The very end of the line, above percentile 99, jumps up and down, so do not read much into it.", 'pm.facts.growth_by_income_group("Bolivia", year=(1990, 2024)).plot()'),
        ("Three rich countries", "`year=` chooses the period, in round brackets. **Predict:** do the lines of the United States, France, and Japan have the same form?", 'pm.facts.growth_by_income_group(["United States", "France", "Japan"], year=(1980, 2014)).plot()'),
        ("One country among many", "France is the marked line, and the gray lines are the other members of the OECD.", 'pm.facts.growth_by_income_group("OECD", country="France", year=(1990, 2024)).plot()'),
        ("Groups of countries", "Here, the lines are groups of countries, and the axis still has the people inside a country. **Predict:** in which groups of countries did the incomes of poor people grow faster than the ones of rich people?", 'pm.facts.growth_by_income_group("all", by="income", year=(1990, 2024)).plot()'),
        ("The numbers as a table", "The table has some percentiles of each period.", "pm.facts.growth_by_income_group().table()"),
    ],
    own="""my_country = {
    "percentile": [10, 30, 50, 70, 90, 99],
    "growth": [1.2, 1.4, 1.5, 1.7, 2.1, 2.8],   # percent a year
}
pm.facts.growth_by_income_group(country="My country", data=my_country).plot()""",
    own_words="The table needs the percentile and the growth rate of each group.",
    care=(
        "**The people of a group change.** The poorest tenth of 2014 are not the same people as the poorest tenth of 1980. The graph compares places in the order, and not persons.",
        "**Two definitions of income.** The usual graph of the United States is after taxes and benefits. The graphs of other countries, and the ones with several countries, are before them. So the United States has another line there.",
        "**Data about poor people are weak.** In many countries, the source knows only one common growth rate for all poorer people, and then the line is flat at the left side. For Bolivia, the first estimate is from 2000, so growth since 1990 rests partly on an assumption.",
    ),
    yours="Draw your country from 1990 to 2024. Then compare the middle of the line, percentile 50, with the growth of GDP per person in the same years. Why can the two differ?",
)

PAGES["unit_labor_costs"] = Study(
    title="Unit labor costs",
    question="Do wages grow faster than productivity?",
    idea="""**Unit labor costs** are what firms pay their workers for one unit of output. When wages rise by 5 percent and each worker produces 3 percent more, unit labor costs rise by about 2 percent. Inside the euro area, countries cannot change their exchange rate. So a country whose unit labor costs grow faster than the ones of its neighbors becomes a more expensive place to produce. This is a part of the story of the euro crisis.""",
    call="pm.facts.unit_labor_costs().plot()",
    graphs=[
        ("Before the crisis", "Germany and Spain from the first years of the euro to 2008. Both lines begin at 100. **Predict:** by how much did unit labor costs rise in each of the two countries?", 'pm.facts.unit_labor_costs(["Germany", "Spain"], start=2000, end=2008).plot()'),
        ("One country among the members of the euro area", "**Predict:** is Germany above or below most other members? Look at the years until 2010, and then at the last years.", 'pm.facts.unit_labor_costs("euro area", country="Germany", start=2000).plot()'),
        ("Growth in each decade", '`form="growth"` with `by="decade"` gives one yearly rate for ten years. **Predict:** in which decade did the costs fall in Greece?', 'pm.facts.unit_labor_costs(["Greece", "Germany"], form="growth", by="decade").plot()'),
        ("Growth over five years", "`average=5` takes the growth rate of the last five years, so single years do not jump up and down.", 'pm.facts.unit_labor_costs(["Greece", "Spain", "Germany"], form="growth", average=5).plot()'),
        ("Outside Europe", "**Predict:** did unit labor costs rise in Japan? Think of the years in which prices did not grow there.", 'pm.facts.unit_labor_costs(["Japan", "South Korea", "United States"], start=1998).plot()'),
        ("The numbers as a table", "", 'pm.facts.unit_labor_costs(["Germany", "Spain", "Greece"], start=2000).table()'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "unit_labor_costs": [96.0, 98.1, 103.5, 102.2, 106.9, 112.4],   # an index, or an amount of money for one unit
}
pm.facts.unit_labor_costs(country="My country", data=my_country).plot()""",
    own_words="Take an index, or divide all wages of a firm by its output.",
    care=(
        "**An index has no level.** Every country has 100 in the same year, so the graph says where costs grew faster, and not where they are higher.",
        "**Costs can rise for two reasons.** Wages grow, or output falls while workers keep their jobs. In 2020, output fell, so unit labor costs rose in many countries without higher wages.",
        "**Each country counts in its own currency.** Between countries with different currencies, the exchange rate also decides who is cheaper.",
    ),
    yours="Draw Ireland, Spain, and Germany since 2000. Then draw their current accounts with `pm.facts.current_account()`. Do costs and deficits move together? Say why this alone does not prove that one of them moves the other.",
)
