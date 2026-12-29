from shapes import Study

PAGES: dict[str, Study] = {}

PAGES["government_spending"] = Study(
    title="Government spending",
    question="How large is the government, compared with the economy?",
    idea="""**Government spending** is everything that the government pays: schools, roads, and soldiers, and also pensions and other transfers. In percent of GDP, it says how much money goes through the hands of the government. The number rises in a recession for two reasons: the government helps people, and GDP falls. Rich countries have larger governments than poor ones, but they also differ very much from each other.""",
    call="pm.facts.government_spending().plot()",
    graphs=[
        ("Bolivia and two neighbors", "**Predict:** in which years was the government of Bolivia largest, compared with GDP?", 'pm.facts.government_spending(["Bolivia", "Peru", "Chile"], start=2000).plot()'),
        ("All members of the OECD in one year", "**Predict:** is the government of Japan larger or smaller than the one of a typical member?", 'pm.facts.government_spending("OECD", country="Japan", year=2024).plot()'),
        ("Rich and poor countries", "Each line is the median country of its group. **Predict:** what happens to all lines in 2020?", 'pm.facts.government_spending("all", by="income", start=2000).plot()'),
        ("The federal government of the United States", "The measure `\"general\"` is the usual one, and it has all levels of government. `\"federal\"` has the federal government of the United States alone, but for many more years.", 'pm.facts.government_spending(measure="federal", start=1950).plot()'),
        ("The change from year to year", "`form=\"change\"` is in percentage points of GDP.", 'pm.facts.government_spending(["Bolivia", "Japan"], form="change", start=2005).plot()'),
        ("The numbers as a table", "", 'pm.facts.government_spending(["Bolivia", "Peru", "Chile"], start=2010).table("countries")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "spending": [28.4, 28.9, 35.2, 32.1, 30.0, 29.7],   # percent of GDP
}
pm.facts.government_spending(country="My country", data=my_country).plot()""",
    own_words="Add the spending of all levels of government, and count a payment from one level to another only once.",
    care=(
        "**This is not the G of the equation Y = C + I + G + NX.** G has only the goods and services that the government buys. Pensions and other transfers are in this graph, but not in G.",
        "**Compare the same levels of government.** In a federal country, states and cities spend a large part. The federal numbers of the United States are much lower than the ones of all levels together.",
        "**A larger share does not say if the money is well spent**, and a country with a large government is not rich because of it.",
        "**The newest years can be estimates.**",
    ),
    yours="Compare your country with two countries that have a similar income per person. How large is the difference in 2019, before the pandemic? Find one large program that could explain a part of it.",
)

PAGES["government_spending_by_type"] = Study(
    title="What the government spends its money on",
    question="Which part of federal spending grows, and which one shrinks?",
    idea="""A government can have a constant size and still change very much inside. In the United States, **Social Security** pays public pensions. **Medicare** is public health insurance for old people, and **Medicaid** the one for poor people. Everything else, from soldiers to roads, is the third part. When people live longer, the first two parts grow. This is one reason why many economists look at the public debt of the next decades with concern.""",
    call="pm.facts.government_spending_by_type().plot()",
    graphs=[
        ("The past alone", "`end=` leaves out the projections. **Predict:** in which year did spending on health pass spending on pensions, and stay above it?", "pm.facts.government_spending_by_type(start=1980, end=2025).plot()"),
        ("Three years side by side", "Years in square brackets give one bar for each year. The bar of 2050 is a projection.", "pm.facts.government_spending_by_type(year=[2000, 2025, 2050]).plot()"),
        ("One type alone", "The measures are `\"social security\"`, `\"medicare and medicaid\"`, and `\"other\"`.", 'pm.facts.government_spending_by_type(measure="medicare and medicaid").plot()'),
        ("The change of all other spending", "**Predict:** which year has the largest change?", 'pm.facts.government_spending_by_type(measure="other", form="change", end=2025).plot()'),
        ("Averages of ten years, as a table", "`.table(\"years\")` has the numbers of the graph, and `.table(\"countries\")` one row for each type, with its first, last, average, smallest, and largest number.", 'pm.facts.government_spending_by_type(end=2025, by="decade").table("years")'),
    ],
    own="""my_country = {
    "year": [2000, 2005, 2010, 2015, 2020],
    "social_security": [3.1, 3.6, 4.4, 5.2, 6.3],         # public pensions, percent of GDP
    "medicare_and_medicaid": [2.2, 2.6, 3.3, 3.9, 5.0],   # public health insurance
    "other_spending": [14.0, 13.6, 14.9, 13.1, 16.2],     # all other spending
}
pm.facts.government_spending_by_type(country="My country", data=my_country).plot()""",
    own_words="The columns keep the names of the programs in the United States. For another country, use the closest programs, and say which ones they are.",
    care=(
        "**A projection is not a forecast.** It says what would happen if the laws of today stay as they are. Laws change, and so do prices for health care.",
        "**Only the federal government is here.** States and cities pay for most schools, and for a part of Medicaid.",
        "**Interest on the debt is left out.** It is a large and growing part of the budget, and `pm.facts.debt_and_budget_balance()` shows the debt behind it.",
        "**A smaller share is not less money.** When GDP grows faster than a type of spending, its share falls, although the government spends more dollars on it.",
    ),
    yours="By how many points of GDP do pensions and health grow from 2000 to 2025, and from 2025 to 2050? Write down one change of the law that would make the second number smaller, and say who would lose from it.",
)

PAGES["government_revenue_and_spending"] = Study(
    title="Revenue and spending of the government",
    question="Does the government spend more than it receives?",
    idea="""**Revenue** is what the government receives, and most of it is taxes. When spending is above revenue, the distance between the two lines is the **deficit**, and the government has to borrow. A deficit in a bad year is normal, because taxes fall and more people need help. A deficit in every year makes the debt grow, and later the government has to pay interest on it.""",
    call="pm.facts.government_revenue_and_spending().plot()",
    graphs=[
        ("Bolivia", "**Predict:** in which years did Bolivia have a surplus, with revenue above spending?", 'pm.facts.government_revenue_and_spending("Bolivia").plot()'),
        ("Revenue in two countries", "For several countries, choose `measure=\"revenue\"` or `measure=\"spending\"`. **Predict:** which of the two countries had the higher revenue in 2014?", 'pm.facts.government_revenue_and_spending(["Bolivia", "Peru"], measure="revenue", start=2000).plot()'),
        ("Can a poor country collect taxes?", "Each line is the median country of its group.", 'pm.facts.government_revenue_and_spending("all", measure="revenue", by="income", start=2000).plot()'),
        ("The spending of many countries in one period", "Two years in round brackets give the average of a period.", 'pm.facts.government_revenue_and_spending("OECD", country="Japan", measure="spending", year=(2015, 2019)).plot()'),
        ("The next thirty years", "`projections=True` adds the projections of the budget office of the United States. Spending is without interest here, and the third line has the part for pensions and health.", "pm.facts.government_revenue_and_spending(projections=True).plot()"),
        ("Two tables", "`.table(\"years\")` has the numbers of the graph, and `.table(\"countries\")` the first, last, average, smallest, and largest number of each line.", 'pm.facts.government_revenue_and_spending("Bolivia", start=2010).table("years", every=1)'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "revenue": [25.1, 25.4, 23.9, 24.8, 25.6, 25.3],    # percent of GDP
    "spending": [27.0, 27.3, 34.8, 31.2, 28.9, 28.4],   # percent of GDP
}
pm.facts.government_revenue_and_spending(country="My country", data=my_country).plot()""",
    own_words="Both columns are in percent of GDP, for the same levels of government.",
    care=(
        "**Read who the government is.** The United States alone is the federal government. Other countries, and Bolivia too, have all levels of government.",
        "**Not all revenue is taxes.** In countries with oil, gas, or copper, a large part comes from exports, and it rises and falls with world prices.",
        "**Budget and economy move each other.** A recession makes a deficit larger. So a large deficit in a bad year does not show that the deficit made the year bad.",
        "**A projection follows the laws of today.** It is no forecast.",
    ),
    yours="Find the year in which spending of the United States was farthest above revenue since 1950. Did revenue fall more, or did spending rise more, compared with the year before?",
)

PAGES["government_debt_ratio"] = Study(
    title="Government debt",
    question="How much does a government owe, and is the debt growing faster than the economy?",
    idea="""The **debt ratio** is the debt of the government in percent of GDP. GDP is the income from which taxes are paid, so the ratio says more than the debt in dollars. **Net debt** is what the government owes minus its financial assets, and **gross debt** is everything that it owes. The ratio falls when the economy grows faster than the debt, even if nobody pays anything back. The model of the public debt in the book, `pm.government_debt()`, begins with this idea.""",
    call="pm.facts.government_debt_ratio().plot()",
    graphs=[
        ("Bolivia and two neighbors", "The usual measure is `\"net\"`. For most countries only `\"gross\"` has numbers. **Predict:** what happened to the debt of Bolivia between 2005 and 2010?", 'pm.facts.government_debt_ratio(["Bolivia", "Peru", "Chile"], measure="gross", start=2000).plot()'),
        ("Net and gross", "Japan has much debt, but also many financial assets. This graph has gross debt. **Predict:** which country is first here? Then write `measure=\"net\"`. Is the same country first?", 'pm.facts.government_debt_ratio("OECD", country="Japan", measure="gross", year=2024).plot()'),
        ("Two hundred years", "Some countries have very long series. **Predict:** in which years was the debt of the United Kingdom higher than today?", 'pm.facts.government_debt_ratio(["United Kingdom", "Chile"], measure="gross", start=1830).plot()'),
        ("The change over one year", "**Predict:** in which year did the debt ratio of Bolivia fall the most?", 'pm.facts.government_debt_ratio("Bolivia", measure="gross", form="change", start=2000).plot()'),
        ("Rich and poor countries", "Each line is the median country of its group.", 'pm.facts.government_debt_ratio("all", measure="gross", by="income", start=2000).plot()'),
        ("Two tables", "`.table(\"countries\")` has one row for each country, and `.table(\"years\")` the numbers of the graph.", 'pm.facts.government_debt_ratio(["Bolivia", "Peru", "Chile"], measure="gross", start=2000).table("countries")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "net_debt": [38.2, 39.0, 49.5, 51.8, 50.9, 51.4],   # percent of GDP
}
pm.facts.government_debt_ratio(country="My country", data=my_country).plot()""",
    own_words="Say which debt you have, net or gross, and of which levels of government.",
    care=(
        "**Never compare net debt with gross debt.** For Japan, they differ by about 60 to 120 points of GDP.",
        "**There are two kinds of net debt.** The OECD subtracts all financial assets of the government, also shares of companies. The International Monetary Fund subtracts only deposits, bonds, and loans. The library uses the numbers of the OECD when they have all of your countries, and the other ones when they do not. So Japan has 84 percent alone in 2024, and 141 percent beside Bolivia. Compare countries inside one graph, and not between two graphs.",
        "**There is no limit that fits all countries.** Some countries had a crisis with a debt below 60 percent of GDP, and Japan pays low interest with about 200 percent. It matters who holds the debt, and in which currency it is.",
        "**The ratio can jump without any new loan.** When other countries cancel a debt, or when a currency loses value, the number changes at once.",
        "**High debt and slow growth often stand together, and each can lead to the other.** The graph cannot separate them.",
    ),
    yours="Choose a country whose debt ratio fell by more than 20 points. Then look at its growth, its inflation, and its budget balance in the same years. Which of the three helped most?",
)

PAGES["debt_and_budget_balance"] = Study(
    title="Debt and budget balance",
    question="How do the deficits of many years become a debt?",
    idea="""The **budget balance** is revenue minus spending in one year. Below zero it is a deficit. The **debt** is what the government owes at the end of the year. So the balance is a flow, like the water that runs into a bathtub, and the debt is a stock, like the water in it. Wars and deep recessions bring large deficits, and the debt keeps their memory for a long time.""",
    call="pm.facts.debt_and_budget_balance().plot()",
    graphs=[
        ("Bolivia", "**Predict:** the balance was above zero for some years after 2005. What did the debt do in these years? The largest fall, in 2006, came mostly from international lenders, who cancelled old debt.", 'pm.facts.debt_and_budget_balance("Bolivia", start=2000).plot()'),
        ("Japan", "**Predict:** how many years without a deficit did Japan have since 1995?", 'pm.facts.debt_and_budget_balance("Japan", start=1990).plot()'),
        ("The balance of two countries", "For several countries, choose `measure=\"balance\"` or `measure=\"debt\"`.", 'pm.facts.debt_and_budget_balance(["Bolivia", "Japan"], measure="balance", start=2000).plot()'),
        ("The debt in one region", "", 'pm.facts.debt_and_budget_balance("Latin America and Caribbean", country="Bolivia", measure="debt", year=2019).plot()'),
        ("Changes", "`form=\"change\"` shows how both moved from one year to the next. When the balance falls, the debt often rises in the same year.", "pm.facts.debt_and_budget_balance(form=\"change\", start=1990).plot()"),
        ("Two tables", "`.table(\"years\")` has the numbers of the graph, and `.table(\"countries\")` the first, last, average, smallest, and largest number of each line.", "pm.facts.debt_and_budget_balance(start=2015).table(\"years\", every=1)"),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "debt": [38.2, 39.0, 49.5, 51.8, 50.9, 51.4],            # percent of GDP, at the end of the year
    "budget_balance": [-1.9, -1.9, -10.9, -6.4, -3.3, -3.1],   # percent of GDP, below zero for a deficit
}
pm.facts.debt_and_budget_balance(country="My country", data=my_country).plot()""",
    own_words="Take the balance and the debt of the same levels of government.",
    care=(
        "**The debt ratio does not rise by exactly the deficit.** GDP grows too, so a country can have small deficits and a falling ratio.",
        "**The numbers of the United States are different in kind.** They are about the federal government, and about the debt that the public holds. Other countries have the gross debt of all levels of government.",
        "**A deficit says nothing about its use.** A government can borrow for a bridge that is used for fifty years, or for the spending of one month.",
    ),
    yours="Take Bolivia. Add its deficits of 2020, 2021, 2022, and 2023, and compare the sum with the rise of the debt from 2019 to 2023. Why are the two numbers not the same?",
)

PAGES["investment_and_budget_balance"] = Study(
    title="Investment and the budget balance",
    question="When the government borrows more, do firms invest less?",
    idea="""Investment needs saving. When the government has a deficit, it uses a part of the saving of the country, so less can be left for firms. This is called **crowding out**. The graph puts **investment** and the **budget balance** together. If crowding out were the only force, the two lines would fall and rise together. In a recession, there is another force: both fall because output falls.""",
    call="pm.facts.investment_and_budget_balance().plot()",
    graphs=[
        ("Bolivia", "**Predict:** do the two lines move together after 2005?", 'pm.facts.investment_and_budget_balance("Bolivia", start=1990).plot()'),
        ("Investment in many countries", "For several countries, choose `measure=\"investment\"` or `measure=\"balance\"`.", 'pm.facts.investment_and_budget_balance("OECD", country="Japan", measure="investment", start=1990).plot()'),
        ("The balance in the pandemic", "**Predict:** did any member of the OECD have a surplus in 2020?", 'pm.facts.investment_and_budget_balance("OECD", country="Japan", measure="balance", year=2020).plot()'),
        ("Changes from year to year", "In percentage points of GDP. **Predict:** what did both lines do in 2009?", "pm.facts.investment_and_budget_balance(form=\"change\", start=2000).plot()"),
        ("Averages of ten years, as a table", "`.table(\"years\")` has these numbers, and `.table(\"countries\")` the first, last, average, smallest, and largest number of each line.", 'pm.facts.investment_and_budget_balance(by="decade").table("years")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "investment": [21.4, 21.0, 18.2, 20.3, 21.1, 20.8],        # percent of GDP
    "budget_balance": [-1.9, -1.9, -10.9, -6.4, -3.3, -3.1],   # percent of GDP, below zero for a deficit
}
pm.facts.investment_and_budget_balance(country="My country", data=my_country).plot()""",
    own_words="Private investment fits the question best. If you have only total investment, say it.",
    care=(
        "**Lines that move together do not show crowding out.** Recessions move both, and they are behind most of the large changes in this graph.",
        "**Saving can come from abroad.** A country can borrow from the rest of the world, so a deficit does not have to lower investment at home. `pm.facts.budget_and_trade_deficits()` looks at this way.",
        "**The countries are not measured as the United States is.** In the United States, investment is private, and the balance is the one of the federal government. In the other countries, investment is private and public, and the balance has all levels of government.",
    ),
    yours="Look at the United States from 1992 to 2000, and from 2009 to 2015. In both periods, the balance and investment rose together. Which of the two forces fits each period better: a government that borrows less, or an economy that recovers from a recession?",
)

PAGES["health_spending"] = Study(
    title="Health spending",
    question="Why does the United States spend so much more on health than other rich countries?",
    idea="""**Health spending** is everything that a country pays for doctors, hospitals, and medicine. The government, insurance companies, and families pay it together. Its share of GDP has grown almost everywhere, because people live longer, because medicine can do more, and because richer people want more years of good life. For the budget of the government, this growth is one of the largest questions of the future.""",
    call="pm.facts.health_spending().plot()",
    graphs=[
        ("Bolivia, Chile, and Japan", "**Predict:** which of the three used the smallest part of its GDP for health in every year?", 'pm.facts.health_spending(["Bolivia", "Chile", "Japan"], start=2000).plot()'),
        ("The members of the OECD in one year", "**Predict:** how far is the first country from the second one?", 'pm.facts.health_spending("OECD", country="Japan", year=2019).plot()'),
        ("The change from year to year", "**Predict:** in which year did the share jump, and what happened to GDP in that year?", 'pm.facts.health_spending("United States", form="change", start=1990).plot()'),
        ("Averages of ten years", "`by=\"decade\"` shows the slow movement without single years.", 'pm.facts.health_spending(["United States", "Japan", "Germany"], by="decade").plot()'),
        ("Two tables", "`.table(\"countries\")` has one row for each country, and `.table(\"years\")` the numbers of the graph.", 'pm.facts.health_spending(["Bolivia", "Chile", "Japan"], start=2000).table("countries")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "health_spending": [6.1, 6.3, 7.8, 7.4, 6.9, 6.8],   # percent of GDP, public and private
}
pm.facts.health_spending(country="My country", data=my_country).plot()""",
    own_words="Add public and private spending. If you have only the public part, say it.",
    care=(
        "**More spending is not better health.** The share says what a country pays, and not how long people live. Prices for the same treatment differ very much between countries.",
        "**The share rises when GDP falls.** In 2020, both parts of the ratio moved.",
        "**A jump can be a new definition.** Since 2011, the numbers of Japan count more of the care for old people, so the share jumps from 9.0 to 10.4 percent in that year. This is no sudden rise of spending.",
        "**Few poor countries are here.** The sample has the members of the OECD, a few other countries, and Bolivia. So a line for a group of poor countries is missing.",
        "**The newest numbers are early estimates**, and they are often corrected.",
    ),
    yours="Compare the United States with Japan in 2019. Then find the life expectancy in both countries. Write down two differences between the countries that have nothing to do with doctors.",
)
