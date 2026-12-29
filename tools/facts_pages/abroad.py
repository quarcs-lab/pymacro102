from shapes import Study

PAGES: dict[str, Study] = {}

PAGES["exports_and_imports"] = Study(
    title="Exports and imports",
    question="How much does a country trade with the rest of the world?",
    idea="""**Exports** are goods and services that a country sells abroad, and **imports** are the ones that it buys there. In percent of GDP, they show how open an economy is. Trade lets a country specialize in what it does relatively well, and buy the rest. Small countries usually trade a larger part of their GDP than large ones, because a large country has more of everything at home.""",
    call="pm.facts.exports_and_imports().plot()",
    graphs=[
        ("Bolivia", "**Predict:** in which years were exports above imports?", 'pm.facts.exports_and_imports("Bolivia").plot()'),
        ("The exports of three countries", "For several countries, choose `measure=\"exports\"` or `measure=\"imports\"`. **Predict:** which country changed the most since 1970?", 'pm.facts.exports_and_imports(["Bolivia", "Japan", "South Korea"], measure="exports", start=1970).plot()'),
        ("One year for many countries", "**Predict:** which kind of country stands at the top, and which kind at the bottom?", 'pm.facts.exports_and_imports("OECD", country="Japan", measure="exports", year=2023).plot()'),
        ("The regions of the world", "Each line is the median country of its region.", 'pm.facts.exports_and_imports("all", measure="imports", by="region", start=1990).plot()'),
        ("Changes in a world recession", "`form=\"change\"` is in percentage points of GDP. **Predict:** did trade fall faster than GDP in 2009?", 'pm.facts.exports_and_imports(form="change", start=2000).plot()'),
        ("Two tables", "`.table(\"years\")` has the numbers of the graph, and `.table(\"countries\")` the first, last, average, smallest, and largest number of each line.", 'pm.facts.exports_and_imports("Bolivia", start=2000).table("years")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "exports": [27.1, 26.8, 22.4, 26.0, 29.3, 27.7],   # percent of GDP
    "imports": [29.5, 29.0, 24.1, 28.2, 32.6, 30.1],   # percent of GDP
}
pm.facts.exports_and_imports(country="My country", data=my_country).plot()""",
    own_words="Goods and services belong together. Tourism is an export of services, so do not leave it out.",
    care=(
        "**Exports can be larger than GDP.** Exports count the whole price of a good, also the parts that were imported before. GDP counts only what was added at home. So the number is not the part of GDP that is sold abroad.",
        "**The ratio moves with prices.** When the price of oil or gas rises, the exports of a country that sells it rise in percent of GDP, although the country sells the same amount.",
        "**Open countries are richer on average, but this is not a proof** that trade made them rich. Rich countries also have better ports and roads, and these make trade easier.",
    ),
    yours="Compare your country with a neighbor of a very different size. Then compare it with a neighbor of the same size. Does the idea about small and large countries fit?",
)

PAGES["trade_balance"] = Study(
    title="The trade balance",
    question="Does a country sell more to the world than it buys?",
    idea="""The **trade balance** is exports minus imports. Below zero, the country has a **trade deficit**: it uses more goods and services than it produces. It pays for the difference with income from abroad, with money that others send, with loans, or by selling assets. Above zero, it has a **surplus**, and it can lend to the world. A deficit is no sign of failure by itself. A young economy that builds many factories can import machines today and pay for them with exports later.""",
    call="pm.facts.trade_balance().plot()",
    graphs=[
        ("Three countries", "The usual measure is `\"national prices\"`. **Predict:** in which years did Bolivia have a surplus?", 'pm.facts.trade_balance(["Bolivia", "Chile", "Japan"], start=1990).plot()'),
        ("An average of five years", "Two years in round brackets give the average of a period, so one unusual year matters less.", 'pm.facts.trade_balance("Latin America and Caribbean", country="Bolivia", year=(2015, 2019)).plot()'),
        ("How large is the balance for the world?", "The measure `\"international prices\"` compares the balance with the GDP of the country itself. `\"GDP of the United States\"` compares it with one large economy. **Predict:** which of the two countries, China or Germany, has the larger number in each of the two?", 'pm.facts.trade_balance(["United States", "Japan", "China", "France", "Germany"], year=2023, measure=["international prices", "GDP of the United States"]).plot()'),
        ("One measure over the years", "**Predict:** when did the surplus of China become large for the rest of the world?", 'pm.facts.trade_balance(["China", "Germany", "Japan"], measure="GDP of the United States", start=1990).plot()'),
        ("Changes", "Above zero, the balance rose from one year to the next, and below zero it fell.", 'pm.facts.trade_balance("Bolivia", form="change", start=2000).plot()'),
        ("Two tables", "`.table(\"countries\")` has one row for each country, and `.table(\"years\")` the numbers of the graph.", 'pm.facts.trade_balance(["Bolivia", "Chile", "Japan"], start=1990).table("countries")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "trade_balance": [-2.4, -2.2, -1.7, -2.2, -3.3, -2.4],   # percent of GDP, below zero for a deficit
}
pm.facts.trade_balance(country="My country", data=my_country).plot()""",
    own_words="The balance is exports minus imports, both in percent of GDP.",
    care=(
        "**A trade deficit does not say that a country is losing.** It says that the country spends more than it produces. Whether this is wise depends on what it buys.",
        "**The balance with one partner says little.** These numbers are about all partners together. A country can have a deficit with one of them and a surplus with another one.",
        "**The two kinds of prices give different numbers.** At international prices, the balance is what is left of GDP after consumption, investment, and government. It also holds errors of these data.",
        "**Do not ask if imports lower GDP.** Imports are subtracted only because they are inside consumption, investment, and government spending already.",
    ),
    yours="Find a country with a trade deficit in every year since 1990. How did it pay for its imports? Look at `pm.facts.net_foreign_assets()` for the same country, and find out how much money its people receive from relatives abroad.",
)

PAGES["budget_and_trade_deficits"] = Study(
    title="Two deficits",
    question="When the government borrows more, does the country borrow more from abroad?",
    idea="""The **budget deficit** is what the government borrows. The **trade deficit** is, roughly, what the whole country borrows from abroad, when little other income comes from there. Both are above zero here when there is a deficit. If the government borrows more and nobody at home saves more, the money has to come from abroad, or investment has to fall. Some economists called the two **twin deficits**, because they rose together in the United States in the 1980s.""",
    call="pm.facts.budget_and_trade_deficits().plot()",
    graphs=[
        ("With investment", "The third line completes the story. **Predict:** in the late 1990s the budget had a surplus. Why did the trade deficit not disappear?", 'pm.facts.budget_and_trade_deficits(measure=["investment", "budget deficit", "trade deficit"]).plot()'),
        ("Bolivia", "**Predict:** did Bolivia have both deficits at the same time after 2014?", 'pm.facts.budget_and_trade_deficits("Bolivia", start=1990).plot()'),
        ("Japan", "Japan had large budget deficits for many years. **Predict:** did it also have a large trade deficit?", 'pm.facts.budget_and_trade_deficits("Japan", start=1990).plot()'),
        ("One deficit in several countries", "For several countries, choose one of `\"budget deficit\"`, `\"trade deficit\"`, and `\"investment\"`.", 'pm.facts.budget_and_trade_deficits(["Bolivia", "Peru", "Chile"], measure="budget deficit", start=2000).plot()'),
        ("Changes from year to year", "**Predict:** in 2009, did the two deficits move in the same direction?", 'pm.facts.budget_and_trade_deficits(form="change", start=2000).plot()'),
        ("Averages of ten years, as a table", "`.table(\"years\")` has these numbers, and `.table(\"countries\")` the first, last, average, smallest, and largest number of each line.", 'pm.facts.budget_and_trade_deficits(by="decade").table("years")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "budget_deficit": [1.9, 1.9, 10.9, 6.4, 3.3, 3.1],   # percent of GDP, above zero for a deficit
    "trade_deficit": [2.4, 2.2, 1.7, 2.2, 3.3, 2.4],     # percent of GDP, above zero for a deficit
}
pm.facts.budget_and_trade_deficits(country="My country", data=my_country).plot()""",
    own_words="Many tables have the balance and not the deficit. Then change the sign first.",
    care=(
        "**Twins do not always walk together.** In a recession the budget deficit rises, but people import less, so the trade deficit falls.",
        "**The identity is always true, but it is not a reason.** Saving, investment, and the trade balance have to add up. This does not say which one moves first.",
        "**The signs are turned here.** In `pm.facts.trade_balance()` and `pm.facts.debt_and_budget_balance()`, a deficit is below zero.",
        "**The governments are not the same.** For the United States, the budget is the federal one. For other countries, it has all levels of government.",
    ),
    yours="Compare the United States with Japan since 1990. Both had budget deficits, but only one of them had a large trade deficit in most years. What does this say about the saving of households and firms in the two countries?",
)

PAGES["current_account"] = Study(
    title="The current account",
    question="Which countries borrow from the rest of the world, and which ones lend?",
    idea="""The **current account** adds three things: the trade balance, income from abroad such as interest and profits, and transfers such as the money that workers send home. When it is below zero, a country spends more than it earns, and it borrows from others or sells assets to them. When large loans from abroad suddenly stop, a country has to spend less very fast. This happened to several members of the euro area after 2009.""",
    call="pm.facts.current_account().plot()",
    graphs=[
        ("Bolivia, Japan, and the United States", "**Predict:** which of the three was a lender in every year?", 'pm.facts.current_account(["Bolivia", "Japan", "United States"], start=1990).plot()'),
        ("The euro area before and after its crisis", "Two periods in round brackets give two averages for each country. **Predict:** what changed for Greece?", 'pm.facts.current_account("euro area", country="Greece", year=[(2003, 2007), (2015, 2019)]).plot()'),
        ("One region in one year", "", 'pm.facts.current_account("Latin America and Caribbean", country="Bolivia", year=2023).plot()'),
        ("An average of five years", "`average=5` makes the line smooth. **Predict:** in which years was Bolivia a lender?", 'pm.facts.current_account("Bolivia", average=5).plot()'),
        ("Changes", "`form=\"change\"` is in percentage points of GDP. A large jump above zero is often no good news: it can be the year in which the loans stopped.", 'pm.facts.current_account(["Greece", "Spain"], form="change", start=2000).plot()'),
        ("Two tables", "`.table(\"countries\")` has one row for each country, and `.table(\"years\")` the numbers of the graph.", 'pm.facts.current_account(["Bolivia", "Japan", "United States"], start=1990).table("countries")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "current_account": [-3.1, -2.8, 0.2, -1.9, -4.0, -2.6],   # percent of GDP, below zero for a deficit
}
pm.facts.current_account(country="My country", data=my_country).plot()""",
    own_words="The current account is in the balance of payments, which the central bank of most countries publishes.",
    care=(
        "**It is not the same as the trade balance.** A country can have a trade deficit and no deficit in the current account, for example when many of its workers send money home.",
        "**A deficit can be good or bad.** The question is what the country does with the money: factories and roads can pay it back later, and consumption cannot.",
        "**The numbers of the world do not add up to zero, although they should.** Some trade and much income are never reported.",
        "**The numbers of Ireland and Luxembourg are special.** Large foreign companies move their profits and patents through these countries.",
    ),
    yours="Choose a country with a deficit of more than 5 percent of GDP for several years. What happened when the deficit became smaller: did exports rise, or did imports and output fall?",
)

PAGES["net_foreign_assets"] = Study(
    title="What a country owns abroad",
    question="Does a country own more in the world than it owes?",
    idea="""People and firms own shares, loans, and factories in other countries, and foreigners own such assets here. **Net foreign assets** are the first minus the second. Above zero, a country is a creditor of the world, and below zero it is a debtor. They are a stock, and the current account is the flow: each deficit makes a country a larger debtor. The number also changes when prices of shares or exchange rates move.""",
    call="pm.facts.net_foreign_assets().plot()",
    graphs=[
        ("Three different countries", "**Predict:** which one is the creditor, and which one stopped being a debtor for some years after 2007?", 'pm.facts.net_foreign_assets(["Japan", "United States", "Bolivia"]).plot()'),
        ("Seven rich countries", "**Predict:** are all of the G7 creditors?", 'pm.facts.net_foreign_assets("G7", year=2023).plot()'),
        ("Rich and poor countries", "Each line is the median country of its group. **Predict:** is the typical rich country a creditor or a debtor in most years?", 'pm.facts.net_foreign_assets("all", by="income", start=1990).plot()'),
        ("The change over one year", "**Predict:** what happened in 2008?", 'pm.facts.net_foreign_assets(form="change", start=2000).plot()'),
        ("Two tables", "`.table(\"countries\")` has one row for each country, and `.table(\"years\")` the numbers of the graph.", 'pm.facts.net_foreign_assets(["Japan", "United States", "Bolivia"], start=1990).table("countries")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "net_foreign_assets": [-24.0, -26.3, -31.5, -29.8, -31.0, -33.2],   # percent of GDP, below zero for a debtor
}
pm.facts.net_foreign_assets(country="My country", data=my_country).plot()""",
    own_words="Many central banks publish this number as the net international investment position.",
    care=(
        "**Owing more than owning is not a public debt.** Private firms and banks are in the number too. When a foreign company builds a factory, the country becomes a larger debtor in these data.",
        "**Prices move the number much.** When shares of a country rise fast, foreigners own more there, and the country looks like a larger debtor, although nobody borrowed.",
        "**The numbers of financial centers are extreme**, because much money only passes through them.",
        "**A debt can disappear in one year.** When other countries cancel it, as they did for Bolivia, the number jumps without any export.",
    ),
    yours="Take the United States from 2010 to today. Add up its current account over these years with `pm.facts.current_account()`, and compare the sum with the change of its net foreign assets. What else could explain the difference?",
)

PAGES["currency_value"] = Study(
    title="Exchange rates",
    question="How many yen, euros, or bolivianos does one dollar cost?",
    idea="""The **nominal exchange rate** is the price of one currency in another one. The usual graph shows how much of the national currency one dollar costs. So a line that goes **up** means a **weaker** currency. Exchange rates move much more than prices in shops, and they matter for everybody who buys from abroad. Some countries let their currency float, and others hold it at a fixed price for years.""",
    call="pm.facts.currency_value().plot()",
    graphs=[
        ("Bolivia", "**Predict:** for how many years did one dollar cost the same in Bolivia, and what happened after that?", 'pm.facts.currency_value("Bolivia", start=2000).plot()'),
        ("Hyperinflation on a ratio scale", "In 1985, prices in Bolivia rose so fast that a normal scale shows only a flat line and a jump. `form=\"log\"` shows equal ratios as equal distances.", 'pm.facts.currency_value("Bolivia", start=1980, form="log").plot()'),
        ("The other way around", "`measure=\"price\"` is the usual one. `measure=\"value\"` shows how many dollars the currency buys, so now a line that goes **down** means a weaker currency. **Predict:** which of the three lost the most since 2000?", 'pm.facts.currency_value(["Bolivia", "Peru", "Japan"], measure="value", form="index", start=2000).plot()'),
        ("Against the euro", "`against=` names the other currency: `\"dollar\"`, `\"euro\"`, `\"yen\"`, or the name of a country.", 'pm.facts.currency_value(["Japan", "Mexico"], against="euro", form="index", start=2000).plot()'),
        ("The currencies of the OECD in one year", "Growth above zero means that the currency became weaker. The members of the euro area have one currency, so they have the same number. **Predict:** did most currencies become weaker against the dollar in 2022?", 'pm.facts.currency_value("OECD", country="Japan", form="growth", year=2022).plot()'),
        ("Months, as a table", "A start with a month gives monthly numbers. `.table(\"years\")` has the numbers of the graph, and `.table(\"countries\")` the first, last, average, smallest, and largest one.", 'pm.facts.currency_value("Japan", start="2022-01").table("countries")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "price": [8.2, 8.4, 9.1, 8.9, 9.6, 9.8],   # units of my currency for one dollar
}
pm.facts.currency_value(country="My country", data=my_country).plot()""",
    own_words="With `measure=\"value\"`, the column has the name `value`, and its numbers are dollars for one unit of the currency.",
    care=(
        "**Say first what goes up.** The price of a dollar and the value of the currency are opposite numbers. Many mistakes come from this alone.",
        "**The level says nothing about strength.** One yen is worth less than one cent, and Japan is a rich country. Only the change over time has a meaning.",
        "**An official rate is not always the true one.** When a government fixes the price and sells few dollars, people pay more on the street. These data have the official rate.",
        "**A weaker currency can come from higher prices at home.** `pm.facts.real_exchange_rate()` takes the prices into account.",
    ),
    yours="Find the month since 2020 in which the yen was weakest, with `start=\"2020-01\"`. Then look at the policy rates of Japan and of the United States with `pm.facts.policy_interest_rate()`. How could the distance between the two rates matter for the yen?",
)

PAGES["real_exchange_rate"] = Study(
    title="The real exchange rate",
    question="Is a country cheap or expensive, compared with the United States?",
    idea="""The **real exchange rate** compares prices, and not currencies. It is the price of the same goods in a country, divided by their price in the United States, both in dollars. At 0.5, a basket costs half as much as in the United States. In poor countries, haircuts, rents, and other services are cheap, so their number is low. Over time, the line goes up when a country becomes more expensive, because its currency gets stronger or because its prices rise faster.""",
    call="pm.facts.real_exchange_rate().plot()",
    graphs=[
        ("Bolivia, Japan, and Switzerland", "The usual form is `\"index\"`, with 100 in the first year. **Predict:** did the three countries become cheaper or more expensive than the United States since 1990?", 'pm.facts.real_exchange_rate(["Bolivia", "Japan", "Switzerland"], start=1990).plot()'),
        ("The level", "`form=\"level\"` has the United States at 1, so it compares countries. **Predict:** was Japan ever more expensive than the United States?", 'pm.facts.real_exchange_rate(["Bolivia", "Japan", "Switzerland"], form="level", start=1970).plot()'),
        ("One region in one year", "**Predict:** is any country of this region more expensive than the United States?", 'pm.facts.real_exchange_rate("Latin America and Caribbean", country="Bolivia", year=2023).plot()'),
        ("Rich and poor countries", "Each line is the median country of its group.", 'pm.facts.real_exchange_rate("all", by="income", form="level", start=1990).plot()'),
        ("Two tables", "`.table(\"countries\")` has one row for each country, and `.table(\"years\")` the numbers of the graph.", 'pm.facts.real_exchange_rate(["Bolivia", "Japan", "Switzerland"], form="level", start=1990).table("countries")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "real_exchange_rate": [0.48, 0.47, 0.44, 0.45, 0.43, 0.44],   # United States = 1
}
pm.facts.real_exchange_rate(country="My country", data=my_country).plot()""",
    own_words="Divide the price of a basket in your country, in dollars, by the price of the same basket in the United States.",
    care=(
        "**A cheap country is not a country with a wrong exchange rate.** Services are cheap where wages are low, so poor countries are cheap also in normal times.",
        "**The same basket does not exist everywhere.** Statisticians compare goods that are as similar as possible, and this is difficult between very different countries.",
        "**Two things move the line.** The nominal exchange rate moves fast, and prices move slowly. The line does not say which one it was.",
        "**The official exchange rate is used.** Where it is far from the rate on the street, a country looks more expensive than it is.",
    ),
    yours="Find the year in which Japan was most expensive. Then draw `pm.facts.currency_value(\"Japan\")` for the same years, and compare inflation in Japan and in the United States. Which of the two explains more of the movement after that year?",
)

PAGES["big_mac_index"] = Study(
    title="The Big Mac index",
    question="Which currencies look too expensive, and which ones too cheap?",
    idea="""A Big Mac is almost the same in every country, so its price is a simple test of exchange rates. The magazine The Economist has made this test since 1986. The **raw index** says how far the price of a Big Mac in dollars is from its price in the United States, in percent. **Above zero**, a Big Mac costs more than in the United States, and by this rule the currency is **overvalued** against the dollar. **Below zero**, it costs less, and the currency is **undervalued**.

The usual graph shows the raw index, `measure="raw"`, and the US dollar is the base currency. The **adjusted index** takes into account that a Big Mac is normally cheaper in a poor country, because wages are lower there.""",
    call="pm.facts.big_mac_index().plot()",
    graphs=[
        ("Several countries over time", "Write the names in square brackets. This is the raw index against the dollar. **Predict:** which two of these currencies were overvalued in 2011, and are undervalued today?", 'pm.facts.big_mac_index(["Switzerland", "Japan", "South Korea", "Brazil", "United Kingdom"], start=2005).plot()'),
        ("Adjusted for GDP per person", "`measure=\"adjusted\"` compares the price with the one that one expects from the GDP per person of the country. **Predict:** is the number of India higher or lower than in the raw index? Draw the raw index too, with `measure=\"raw\"`, and compare.", 'pm.facts.big_mac_index(["Switzerland", "Japan", "Brazil", "India"], measure="adjusted", start=2011).plot()'),
        ("Another base currency", "`against=` changes the base: `\"dollar\"`, `\"euro\"`, `\"pound\"`, `\"yen\"`, or `\"yuan\"`. Now zero is the price in the euro area. **Predict:** is the dollar itself overvalued against the euro?", 'pm.facts.big_mac_index(["United States", "Japan", "Switzerland"], against="euro", start=2005).plot()'),
        ("All countries in one year", "Each bar is the average of the numbers of the year. **Predict:** are more currencies above or below zero?", 'pm.facts.big_mac_index("all", country="Japan", year=2025).plot()'),
        ("The price itself", "`measure=\"price\"` is the price of a Big Mac in dollars, at the exchange rate of the day. **Predict:** in which years was a Big Mac in Japan as expensive as in the United States?", 'pm.facts.big_mac_index(["Japan", "United States"], measure="price").plot()'),
        ("Two tables", "`.table(\"countries\")` has one row for each country, and `.table(\"years\")` the numbers of the graph.", 'pm.facts.big_mac_index(["Switzerland", "Japan", "Brazil"], start=2005).table("countries")'),
        ("Bolivia, and countries without a number", "The Big Mac index has no price for Bolivia. The library says this, and it names another function: `pm.purchasing_power(country=\"Bolivia\")` compares the prices of all goods. Germany and the other members of the euro area have one common number, `\"Euro area\"`.", 'try:\n    pm.facts.big_mac_index("Bolivia")\nexcept ValueError as message:\n    print(message)'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "usd_raw": [-41.0, -43.5, -47.2, -45.8, -48.1, -44.9],   # percent, compared with the United States
}
pm.facts.big_mac_index(country="My country", data=my_country).plot()""",
    own_words="Any good that is the same everywhere can take the place of the Big Mac. Convert its price into dollars, divide it by the price in the United States, subtract 1, and multiply by 100.",
    care=(
        "**It is one good, and not a basket.** Taxes, wages, rents, and the competition between restaurants change its price, and none of them is about the currency.",
        "**The raw index calls almost every poor country undervalued.** Services are cheap where wages are low. The adjusted index is the better one for a comparison of rich and poor countries.",
        "**Undervalued does not mean that the currency will rise soon.** Some currencies stay below zero for twenty years.",
        "**The adjusted index is an estimate**, and its history changes when the data on GDP change. 17 countries begin only in 2021, so the group has more countries after that year.",
    ),
    yours="Compare Japan in 2010 and in 2025 with `year=[2010, 2025]`. How much did the index change? Look at `pm.facts.currency_value(\"Japan\")` for the same years, and say which part of the change comes from the exchange rate, and which part from the prices.",
)
