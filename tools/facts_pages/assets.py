from shapes import Study

PAGES: dict[str, Study] = {}

PAGES["policy_interest_rate"] = Study(
    title="The policy interest rate",
    question="When does a central bank raise its interest rate, and when does it cut it?",
    idea="""A **central bank** decides on one interest rate: the rate for loans of one day between banks. This **policy rate** moves the other interest rates of the economy, and through them investment, output, and inflation. The central bank raises it when inflation is high and cuts it in a recession. In Chapter 12 of the book, it is the main instrument of monetary policy.""",
    call="pm.facts.policy_interest_rate().plot()",
    graphs=[
        ("Three central banks", "**Predict:** which of the three rates stayed close to zero for the longest time? The line of Japan has gaps from 2000 to 2006 and from 2013 to 2016. For most of this time, its central bank had a target for the quantity of money, and not for an interest rate.", 'pm.facts.policy_interest_rate(["United States", "Euro area", "Japan"], start=2000).plot()'),
        ("Three countries of Latin America", "**Predict:** in 2021, which central bank raised its rate first, Brazil, Mexico, or Chile? Compare it with the United States.", 'pm.facts.policy_interest_rate(["Brazil", "Mexico", "Chile", "United States"], start=2018).plot()'),
        ("Bolivia", "The central bank of Bolivia has no policy rate in these data, so the graph shows the interest rate for one day between banks. The title says it.", 'pm.facts.policy_interest_rate("Bolivia").plot()'),
        ("Only a few months", "Write the months in quotation marks. **Predict:** how many months did the United States need to go from almost zero to more than 5 percent?", 'pm.facts.policy_interest_rate(start="2021-01", end="2024-12").plot()'),
        ("One year for many countries", "**Predict:** where were interest rates highest in 2022? Think of the countries with high inflation.", 'pm.facts.policy_interest_rate("all", year=2022).plot()'),
        ("The change over one year", '`form="change"` is in percentage points. Above zero, the rate is higher than one year before.', 'pm.facts.policy_interest_rate(form="change", start=2000).plot()'),
        ("The averages of decades as a table", "", 'pm.facts.policy_interest_rate(by="decade").table()'),
    ],
    own="""my_country = {
    "year": [2019, 2020, 2021, 2022, 2023, 2024],
    "policy_rate": [3.5, 1.0, 1.0, 4.5, 7.0, 6.0],   # percent a year
}
pm.facts.policy_interest_rate(country="My country", data=my_country).plot()""",
    own_words="The table needs the year and the interest rate, in percent a year.",
    care=(
        "**It is a nominal rate.** A policy rate of 8 percent with inflation of 10 percent makes loans cheap. Investment depends on the real rate, and [`pm.facts.nominal_and_real_interest_rates()`](nominal_and_real_interest_rates.qmd) has both.",
        "**The central bank reacts to the economy.** Rates are high when inflation is high. This does not show that high rates make inflation high.",
        "**Families and firms pay other rates.** Loans for a house or a machine are longer and have more risk, so their rates are higher, and they move less.",
    ),
    yours="Draw the policy rate of the United States and its inflation since 1960. Find a year in which the central bank raised the rate much more than inflation had risen. What happened to unemployment in the next two years?",
)

PAGES["policy_interest_rate_forecasts"] = Study(
    title="Forecasts of the policy interest rate",
    question="Does the bond market know what the central bank will do?",
    idea="""Investors buy bonds for one year, two years, or longer. The interest rates of these bonds hold a **forecast**: a two-year loan has a high rate when investors expect high short rates next year. Each dashed line of this graph is what the market expected at the end of June of one year. The thick line is what the central bank did.""",
    call="pm.facts.policy_interest_rate_forecasts().plot()",
    graphs=[
        ("Three forecasts", "`dates=` chooses the years of the forecasts. **Predict:** in which of these years did the market expect the largest rise, and was it right?", "pm.facts.policy_interest_rate_forecasts(dates=[2009, 2012, 2021]).plot()"),
        ("Since 2015", "**Predict:** in which year was the forecast farthest from what happened?", "pm.facts.policy_interest_rate_forecasts(start=2015).plot()"),
        ("The forecasts as a table", 'Each row is one forecast, with the rate that the market expected and the rate that came. `.table("years")` has the rates of all months.', "pm.facts.policy_interest_rate_forecasts().table()"),
    ],
    own="""my_country = {
    "year": [2019, 2020, 2021, 2022, 2023, 2024],
    "policy_rate": [3.5, 1.0, 1.0, 4.5, 7.0, 6.0],   # percent a year
}
pm.facts.policy_interest_rate_forecasts(data=my_country).plot()""",
    own_words="Your table has no forecasts, so the graph shows only the rates. Draw your own forecast with a pencil before you run the cell.",
    care=(
        "**A bond rate is not a pure forecast.** Investors want a small extra for the risk of a long wait. So the lines are usually a little higher than what investors really expect.",
        "**A wrong forecast can be a good one.** Nobody could know the pandemic or the inflation of 2022 in advance. A forecast is good when it uses all that people knew on that day.",
        "**The rate cannot fall far below zero.** At a rate close to zero, almost every surprise is a rise or no change. Forecasts in these years cannot miss equally in both directions.",
    ),
    yours="Count the forecasts that were too high and the ones that were too low between 2009 and 2015. Why could the market expect a rise year after year?",
)

PAGES["nominal_and_real_interest_rates"] = Study(
    title="Nominal and real interest rates",
    question="What does a loan really cost after inflation?",
    idea="""The **nominal interest rate** is the number in the contract. But money loses value while you wait. The **real interest rate** takes this into account: it is the nominal rate minus inflation. With a nominal rate of 5 percent and inflation of 7 percent, the real rate is −2 percent, and the borrower gives back less than the loan could buy. This is the **Fisher equation** of Chapter 8 of the book.""",
    call="pm.facts.nominal_and_real_interest_rates().plot()",
    graphs=[
        ("Bolivia", "**Predict:** when was the real interest rate of Bolivia below zero?", 'pm.facts.nominal_and_real_interest_rates("Bolivia").plot()'),
        ("The nominal rate and inflation", 'A list chooses the lines: `"nominal"`, `"real"`, and `"inflation"`. The Fisher equation says that the nominal rate follows inflation in the long run. **Predict:** after 2020, which of the two lines rose first?', 'pm.facts.nominal_and_real_interest_rates(measure=["nominal", "inflation"]).plot()'),
        ("The real rate in two countries", "With several countries, choose one measure. **Predict:** in the 1970s, inflation was very high. Was the real rate high or low?", 'pm.facts.nominal_and_real_interest_rates(["Japan", "United Kingdom"], measure="real", start=1970).plot()'),
        ("Two years for many countries", "**Predict:** in which of the two years did savers lose money after inflation?", 'pm.facts.nominal_and_real_interest_rates("G7", country="Japan", measure="real", year=[1990, 2022]).plot()'),
        ("The numbers as a table", "", 'pm.facts.nominal_and_real_interest_rates("Bolivia", start=2010).table()'),
    ],
    own="""my_country = {
    "year": [2019, 2020, 2021, 2022, 2023, 2024],
    "nominal_rate": [4.0, 1.5, 1.2, 4.8, 7.5, 6.5],     # percent a year
    "real_rate": [1.0, -0.4, -2.6, -3.1, 1.7, 2.8],     # the nominal rate minus inflation
}
pm.facts.nominal_and_real_interest_rates(country="My country", data=my_country).plot()""",
    own_words="Calculate the real rate first: the nominal rate minus the inflation of the same year.",
    care=(
        "**People decide with the inflation that they expect.** This graph uses the inflation that came. In a year with a surprise, the real rate of the graph is not the one that borrowers had in mind.",
        "**A difference is only close to the truth.** The exact real rate divides and does not subtract. With inflation above 20 percent, the two are far apart, and the text below the graph says so.",
        "**These are short and safe loans.** A small firm pays much more, also after inflation.",
    ),
    yours="You lent 1,000 dollars for one year in 1975, and again in 1985. Use `.table(every=1)` with `start=1975, end=1985` to calculate how much more, or less, you could buy after each of the two years.",
)

PAGES["interest_rates_by_maturity"] = Study(
    title="Interest rates of short and long loans",
    question="Is a loan for thirty years more expensive than a loan for three months?",
    idea="""The **maturity** of a loan is its length. This graph shows the interest rates of loans to the government of the United States, from one month to thirty years, on one day. The line is called the **yield curve**. It usually rises, because investors want more for a longer wait. When investors expect lower short rates in the future, the curve can fall. In the past, a recession often came after such a curve.""",
    call="pm.facts.interest_rates_by_maturity().plot()",
    graphs=[
        ("Three months of a rapid change", "Each date is the first trading day of its month. **Predict:** the central bank raised its rate from almost zero to about 5 percent between these dates. Did the rates of long loans rise as much as the rates of short ones?", 'pm.facts.interest_rates_by_maturity(dates=["2022-01", "2022-07", "2023-04"]).plot()'),
        ("One month", "One date gives one line. **Predict:** is this line rising or falling?", 'pm.facts.interest_rates_by_maturity(dates="2026-10").plot()'),
        ("The tables", '`.table()` has one row for each maturity. `.table("days")` has one row for each day, with the difference between a long and a short loan.', 'pm.facts.interest_rates_by_maturity(dates=["2022-01", "2022-07", "2023-04"]).table("days")'),
    ],
    own="""my_country = {
    "months": [3, 12, 24, 60, 120],         # the length of the loan
    "rate": [6.1, 6.4, 6.9, 7.6, 8.2],      # percent a year
}
pm.facts.interest_rates_by_maturity(data=my_country).plot()""",
    own_words="With a third column `date`, the table can hold several days.",
    care=(
        "**These loans have almost no risk that the government does not pay.** The rates of firms and of most other governments are higher.",
        "**A falling curve is a sign, and not a law.** It says what investors expect. Sometimes a recession comes much later, and sometimes none comes.",
        "**The whole curve is one day.** News can move it within hours, so do not read much into one date.",
    ),
    yours="The central bank decides only on the rate of the shortest loans. Use two dates of your choice to explain why a decision about the next months also moves the rates for ten years.",
)

PAGES["interest_rate_spreads"] = Study(
    title="The extra interest that companies and banks pay",
    question="How afraid are lenders?",
    idea="""A loan to a company is less safe than a loan to the government. So the company pays more, and the difference is called a **spread**. It is in percentage points. In quiet years, it is small. In a financial crisis, lenders are afraid, and it jumps up. Then companies pay high rates, even when the central bank cuts its own rate. Chapter 14 of the book adds this extra interest to the short-run model.""",
    call="pm.facts.interest_rate_spreads().plot()",
    graphs=[
        ("Banks in the financial crisis", '`measure="banks"` has two lines: what banks pay each other for three months, and what they pay for their commercial paper, which is a short loan from investors. **Predict:** in which month was the fear largest?', 'pm.facts.interest_rate_spreads(measure="banks", start=2005, end=2010).plot()'),
        ("Only the commercial paper", '`measure="commercial paper"` goes on after 2022, when the old rate between banks ended. **Predict:** can you see the pandemic in this line?', 'pm.facts.interest_rate_spreads(measure="commercial paper", start=2015).plot()'),
        ("Other countries", 'For other countries, the data have only `measure="money market"`: loans between banks for three months, compared with loans for one day. **Predict:** did the crisis of 2008 also reach Japan and the euro area?', 'pm.facts.interest_rate_spreads(["Japan", "Euro area", "United States"], measure="money market", start=2005).plot()'),
        ("Companies, from month to month", 'The usual measure is `"companies"`: large companies with a high credit rating, A or better. `start=` and `end=` also take months.', 'pm.facts.interest_rate_spreads(measure="companies", start="2007-01", end="2010-12").plot()'),
        ("Averages of decades as a table", "", 'pm.facts.interest_rate_spreads(by="decade").table()'),
    ],
    own="""my_country = {
    "year": [2019, 2020, 2021, 2022, 2023, 2024],
    "companies": [2.1, 3.9, 2.4, 2.8, 2.5, 2.0],   # percentage points more than a safe loan
}
pm.facts.interest_rate_spreads(country="My country", data=my_country).plot()""",
    own_words="Subtract the rate of a safe loan from the rate of a risky loan with the same length.",
    care=(
        "**A spread mixes two things.** Lenders want more when they expect that some companies will not pay. They also want more when they are afraid. The number cannot tell them apart.",
        "**The money market is a different measure.** Its spread also moves when people expect a new policy rate, without any fear.",
        "**These are strong companies.** They are large enough to sell bonds, and their credit rating is A or better. Companies with a lower rating pay more. A small firm depends on its bank, and in a crisis it may get no loan at all.",
    ),
    yours="Compare the largest extra interest of companies in 2008, in 2020, and today. Then use `pm.is_mp()` or `pm.as_ad()` to show what such a jump does to output.",
)

PAGES["government_bond_rates"] = Study(
    title="Interest rates of government bonds",
    question="Why does one government pay more for its debt than another?",
    idea="""A **government bond** is a loan to a government. This graph has bonds of ten years. A government pays a high rate when lenders expect high inflation, or when they are afraid that it will not pay. The members of the euro area have the same currency and the same central bank. So today, a difference between two of them is mostly about the second reason. The euro began in 1999. Before it, each country had its own currency, so the large differences of 1995 are also about inflation and exchange rates.""",
    call="pm.facts.government_bond_rates().plot()",
    graphs=[
        ("The crisis of the euro area", "**Predict:** how far apart were Germany, Greece, and Portugal in 2006? And in 2012?", 'pm.facts.government_bond_rates(["Germany", "Greece", "Portugal"], start=2005).plot()'),
        ("Three years as bars", "The first year is before Greece joined the euro, the second one is a quiet year, and the third one is in the crisis.", 'pm.facts.government_bond_rates(["Germany", "Italy", "Greece"], year=[2000, 2005, 2012]).plot()'),
        ("One country among many", "Japan has much more government debt relative to its GDP than the other members of the OECD. **Predict:** does it pay a higher rate than they do?", 'pm.facts.government_bond_rates("OECD", country="Japan", start=2000).plot()'),
        ("The change over one year", '`form="change"` is in percentage points. **Predict:** was the rise of 2022 larger in Germany or in Italy?', 'pm.facts.government_bond_rates(["Germany", "Italy"], form="change", start=2015).plot()'),
        ("The numbers as a table", 'With `.table("countries")`, each country has one row.', 'pm.facts.government_bond_rates(["Germany", "Spain", "Italy", "Greece"], start=2008, end=2014).table("countries")'),
    ],
    own="""my_country = {
    "year": [2019, 2020, 2021, 2022, 2023, 2024],
    "bond_rate": [5.2, 6.0, 5.8, 7.9, 8.4, 7.7],   # percent a year, bonds of ten years
}
pm.facts.government_bond_rates(country="My country", data=my_country).plot()""",
    own_words="The table needs the year and the interest rate, in percent a year.",
    care=(
        "**These are nominal rates.** Between countries with different currencies, a part of the difference is only expected inflation.",
        "**It is the rate of new lenders.** A government with old bonds still pays the old rates. So a jump of the market rate makes the whole debt more expensive only step by step.",
        "**Much debt and a high rate do not always go together.** It also matters who holds the debt, in which currency it is, and what the central bank does.",
    ),
    yours="Choose two members of the euro area. In which month was the difference between their rates the largest? Look for the news of that month.",
)

PAGES["central_bank_assets"] = Study(
    title="What a central bank owns",
    question="What did the central bank buy when its interest rate was already at zero?",
    idea="""A central bank buys bonds and pays with new money. In quiet years, it owns mostly government bonds, short and long ones. When the policy rate is close to zero, it cannot cut it much more. Then it can buy **long-term bonds** and bonds that pay for houses, to push down the rates of long loans. This is called **quantitative easing**. The graph shows what the central bank of the United States owns in each week.""",
    call="pm.facts.central_bank_assets().plot()",
    graphs=[
        ("Only two parts", 'A list chooses the parts: `"long-term bonds"` are bonds of the government, and `"mortgages"` are bonds that pay for houses. **Predict:** how many times did the central bank begin to buy?', 'pm.facts.central_bank_assets(measure=["long-term bonds", "mortgages"], start=2008).plot()'),
        ("The first months of the crisis", 'The other parts are `"short-term bonds"`, `"credit programs"`, and `"other"`, which has the loans to banks. **Predict:** in autumn 2008, did the central bank first buy bonds, or first give loans?', 'pm.facts.central_bank_assets(measure=["short-term bonds", "credit programs", "other"], start=2007, end=2010).plot()'),
        ("The total", '`measure="total"` is the sum of all parts.', 'pm.facts.central_bank_assets(measure="total", start=2019).plot()'),
        ("Three central banks", 'Dollars and yen are hard to compare, so other countries have percent of GDP. For the United States alone, `measure="percent of GDP"` gives the same unit. **Predict:** which central bank owns most, compared with its economy?', 'pm.facts.central_bank_assets(["Japan", "Euro area", "United States"]).plot()'),
        ("Bolivia", "The central bank of a small country often owns foreign currency, gold, and loans to its own government and state companies.", 'pm.facts.central_bank_assets("Bolivia").plot()'),
        ("The numbers as a table", "", 'pm.facts.central_bank_assets(measure="percent of GDP", start=2015).table()'),
    ],
    own="""my_country = {
    "year": [2019, 2020, 2021, 2022, 2023, 2024],
    "assets": [21.0, 27.5, 30.2, 28.9, 26.4, 25.1],   # percent of GDP
}
pm.facts.central_bank_assets(country="My country", data=my_country).plot()""",
    own_words="Your table has the total, in percent of GDP.",
    care=(
        "**More assets are more money for banks, and not directly for families.** Most of the new money stays as deposits of banks at the central bank. So prices need not rise by the same percentage.",
        "**A percentage of GDP has two parts.** It also rises when GDP falls, as in 2020.",
        "**Central banks have different tasks.** In a country with a fixed exchange rate, the central bank needs a large stock of foreign currency. A high number is then no sign of a crisis.",
    ),
    yours="Find the two times in which the total grew fastest. Then look at inflation in the three years after each of them. Were the two times similar?",
)

PAGES["bank_lending"] = Study(
    title="Bank loans",
    question="How large was the credit boom before the crisis of the euro area?",
    idea="""**Bank loans** let families buy houses and firms buy machines before they have saved the money. This graph shows the stock of loans to households and companies, in percent of GDP. When it grows much faster than GDP for some years, economists speak of a **credit boom**. Many financial crises began after such a boom.""",
    call="pm.facts.bank_lending().plot()",
    graphs=[
        ("The years as lines", "With `start=`, the function draws lines. **Predict:** in which year was the number highest in Ireland and in Spain?", 'pm.facts.bank_lending(["Ireland", "Spain", "Germany"], start=1990).plot()'),
        ("Three countries of South America", "**Predict:** in which country are bank loans the largest today, compared with GDP?", 'pm.facts.bank_lending(["Bolivia", "Chile", "Peru"], start=1990).plot()'),
        ("One year for a region", "**Predict:** is Bolivia in the upper or in the lower half of its region?", 'pm.facts.bank_lending("Latin America and Caribbean", country="Bolivia", year=2020).plot()'),
        ("Rich and poor countries", "The median country of each income group. **Predict:** does the distance between rich and poor countries get smaller?", 'pm.facts.bank_lending("all", by="income", start=1995).plot()'),
        ("The numbers as a table", "", 'pm.facts.bank_lending(["Ireland", "Spain", "Germany"], year=[2002, 2007, 2012]).table()'),
    ],
    own="""my_country = {
    "year": [2000, 2004, 2008, 2012, 2016, 2020],
    "lending": [38.0, 52.5, 81.0, 74.2, 66.0, 70.3],   # percent of GDP
}
pm.facts.bank_lending(country="My country", data=my_country, start=2000).plot()""",
    own_words="The table needs the year and the loans, in percent of GDP.",
    care=(
        "**The ratio can rise without new loans.** When GDP falls in a crisis, the old loans become larger relative to it.",
        "**More credit is not always a boom.** In a poor country, growth of bank loans can mean that more people have a bank for the first time.",
        "**The numbers come from two databases.** One ends in 2021, and the other one goes on. The text with the graph says how far apart they are for each country.",
        "**Be careful with Ireland.** Its GDP jumped by about a quarter in 2015, because foreign companies moved profits and patents there. So a part of the fall after 2014 comes from GDP, and not from loans.",
    ),
    yours="For Ireland, Spain, and Germany, calculate the change of bank loans from 2002 to 2007 with the table. Then look at unemployment in 2012. Is the order of the three countries the same?",
)

PAGES["share_prices"] = Study(
    title="Share prices",
    question="How much did the shares of companies grow after inflation?",
    idea="""A **share** is a small part of a company. Its price is what people pay for the profits of the future. A **real** price is the price after inflation, so it says how much more a buyer can really have. Share prices rise over the long run, but they can lose more than half of their value in one or two years. Chapter 17 of the book explains the price of a share with its dividends and the interest rate.""",
    call="pm.facts.share_prices().plot()",
    graphs=[
        ("On a ratio scale", 'On the usual scale, the crash of 1929 looks tiny. With `form="log"`, equal distances are equal percentages. **Predict:** which fall was the deepest: 1929, the 1970s, or 2008?', 'pm.facts.share_prices(form="log").plot()'),
        ("Three countries", "Each country begins at 100. **Predict:** how long did it take until shares in Japan were as high as in 1989 again?", 'pm.facts.share_prices(["United States", "Japan", "Germany"], start=1985, form="index").plot()'),
        ("Growth over one year", '`form="growth"` compares each month with the same month one year before. **Predict:** are years with a rise of more than 20 percent rare?', 'pm.facts.share_prices(form="growth", start=1990).plot()'),
        ("Two indexes for the United States", '`measure="S&P 500"` has about 500 large companies, and it is the usual one. `measure="all shares"` is the index that other countries have too. For the United States, it follows the New York Stock Exchange.', 'pm.facts.share_prices(measure="all shares", start=1990).plot()'),
        ("One country among many", "Japan is the marked line, and all countries begin at 100 in the same year.", 'pm.facts.share_prices("OECD", country="Japan", start=2000, form="index").plot()'),
        ("The numbers as a table", "", 'pm.facts.share_prices(["United States", "Japan", "Germany"], start=2015, form="index").table()'),
    ],
    own="""my_company = {
    "year": [2019, 2020, 2021, 2022, 2023, 2024],
    "share_price": [100.0, 84.0, 121.5, 104.2, 117.8, 131.0],   # after inflation, in any currency
}
pm.facts.share_prices(country="My company", data=my_company, form="growth").plot()""",
    own_words="Divide the price of the share by the consumer price index first, so inflation is out of it.",
    care=(
        "**Dividends are missing.** A shareholder also gets a part of the profits each year. With dividends, the long-run growth would be much higher.",
        "**The index has the winners.** Companies that fail leave the index, and successful ones come in. One share chosen by chance can do much worse.",
        "**The past gives no promise.** The graph cannot say if a price of today is high or low, because the profits of the future are not in the data.",
    ),
    yours="A family put its savings into shares in the most expensive month before 1930. Use the table with `every=1` to find out when the real price came back to that level.",
)

PAGES["share_prices_and_earnings"] = Study(
    title="Share prices and profits",
    question="Are shares expensive, compared with the profits of the companies?",
    idea="""A high share price is normal when a company makes high profits. So it helps to divide the price by the profits. The **price-earnings ratio** says how many years of profits a buyer pays. This graph uses the average profit of ten years, because the profit of one year jumps up and down. The dashed line is the average of the months in the graph, so it moves when you choose another start. When the ratio is far above it, some economists speak of a **bubble**.""",
    call="pm.facts.share_prices_and_earnings().plot()",
    graphs=[
        ("Since 1990", "**Predict:** is the ratio of today higher than in 2007, before the financial crisis? And higher than at the end of 1999?", "pm.facts.share_prices_and_earnings(start=1990).plot()"),
        ("The crash of 1929", "**Predict:** how many years of profits did a buyer pay in September 1929, and how many three years later?", "pm.facts.share_prices_and_earnings(start=1920, end=1940).plot()"),
        ("On a ratio scale", 'With `form="log"`, a fall from 40 to 20 looks the same as a fall from 20 to 10.', 'pm.facts.share_prices_and_earnings(form="log").plot()'),
        ("The numbers as a table", "The table has chosen months. With `every=1`, you get all of them.", "pm.facts.share_prices_and_earnings(start=2015).table()"),
    ],
    own="""my_country = {
    "year": [2019, 2020, 2021, 2022, 2023, 2024],
    "price_earnings": [16.2, 19.8, 22.4, 17.1, 16.5, 18.9],   # price divided by yearly profits
}
pm.facts.share_prices_and_earnings(data=my_country).plot()""",
    own_words="Divide the price of a share by the profit for each share.",
    care=(
        "**A high ratio can have a good reason.** Investors pay more when they expect fast growth of profits, or when interest rates are low. So a high ratio does not prove a bubble.",
        "**The average is not a law.** Since 1990, the ratio was almost always above its average since 1881, which is about 18. It can stay far from an average for decades.",
        "**The profits are from the past.** Rules of accounting changed over 140 years, so profits of 1890 and of today are not measured in the same way.",
    ),
    yours="Find three months in which the ratio was above 30. What happened to real share prices in the ten years after each of them, or until today? Use `pm.facts.share_prices()`.",
)

PAGES["house_prices"] = Study(
    title="House prices",
    question="Do houses become more expensive than other goods?",
    idea="""A **real house price** is the price of a house after inflation. When it rises, houses become more expensive than other goods. For many families, a house is the largest part of their wealth, and most of them pay for it with a loan. So a fall of house prices can hurt families and banks together. This happened in the United States after 2006.""",
    call="pm.facts.house_prices().plot()",
    graphs=[
        ("Three countries", "Each country begins at 100. **Predict:** in which country were real house prices in 2025 almost the same as in 1980?", 'pm.facts.house_prices(["United States", "Japan", "Spain"], start=1980, form="index").plot()'),
        ("Growth over one year", '`form="growth"` compares each quarter with the same quarter one year before. **Predict:** until 2019, which of the three countries had a boom and a deep fall, and which one had none?', 'pm.facts.house_prices(["Spain", "Ireland", "Germany"], form="growth", start=1997, end=2019).plot()'),
        ("One country among many", "Japan is the marked line, and the gray lines are the other members of the OECD.", 'pm.facts.house_prices("OECD", country="Japan", start=2000, form="index").plot()'),
        ("Two indexes for the United States", '`measure="Case-Shiller"` is the usual one for the United States, with a number for each month. `measure="BIS"` has a number for each quarter, and it is the one that all countries have. In the first graph, the highest number is in May 2022. **Predict:** does this index have its highest number in the same year?', 'pm.facts.house_prices(measure="BIS", start=1990).plot()'),
        ("Decades as a table", "", 'pm.facts.house_prices(["Japan", "Spain", "United States"], form="growth", by="decade").table()'),
    ],
    own="""my_city = {
    "year": [2019, 2020, 2021, 2022, 2023, 2024],
    "house_price": [100.0, 103.5, 109.8, 111.2, 105.4, 104.1],   # after inflation
}
pm.facts.house_prices(country="My city", data=my_city).plot()""",
    own_words="Divide the price of a typical house by the consumer price index first.",
    care=(
        "**An index does not say where houses are expensive.** Each country has its own base, so the graph compares growth, and not levels.",
        "**A country is an average.** Prices in a large city can double while prices in villages fall.",
        "**The houses must be comparable.** New houses are larger and better than old ones. A good index follows the same houses over time, and not every country can do this.",
    ),
    yours="Look for a boom in real house prices in a country of your choice: a rise of more than 50 percent in ten years. Did bank loans grow in the same years? Use `pm.facts.bank_lending()`.",
)
