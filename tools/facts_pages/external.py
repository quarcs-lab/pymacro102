from shapes import Study

PAGES: dict[str, Study] = {}

PAGES["international_reserves"] = Study(
    title="International reserves",
    question="How much foreign money does a central bank have, and for how long is it enough?",
    idea="""A central bank holds foreign money, such as dollars and euros, and often gold. These are its **international reserves**. With a fixed exchange rate, it needs them to buy its own currency when nobody else wants it. When the reserves are gone, the fixed rate is gone too.

**With gold or without?** Both numbers are useful. Gold is worth much, but a central bank has to sell it before it can pay a bill. So the usual graph shows both, side by side.""",
    call="pm.facts.international_reserves().plot()",
    graphs=[
        ("One country, with and without gold", "**Predict:** in which years did the central bank of Bolivia gain reserves, and when did it lose them?", 'pm.facts.international_reserves("Bolivia", start=2000).plot()'),
        ("When would the reserves end?", "`trend=` puts a straight line through the years that you choose, and follows it into the future. This is a simple forecast, and no model. **Predict:** which end comes first, the one with gold or the one without?", 'pm.facts.international_reserves("Bolivia", start=2011, trend=(2014, 2019)).plot()'),
        ("Countries of different size", "`form=\"percent of peak\"` divides each number by the highest value of the country in these years. So you can compare a small country with a large one.", 'pm.facts.international_reserves(["Argentina", "Bolivia", "Mexico"], start=2000, form="percent of peak").plot()'),
        ("All countries in one year", "On a scale of logs, equal ratios are equal distances. **Predict:** which country has the largest reserves?", 'pm.facts.international_reserves("all", country="Bolivia", year=2024, measure="with gold", form="log").plot()'),
        ("Growth", "**Predict:** was the loss of 1994 in Mexico larger than any other loss since 1980?", 'pm.facts.international_reserves("Mexico", start=1980, form="growth", measure="without gold").plot()'),
        ("Tables", "`.table(\"countries\")` has the first, last, average, smallest, and largest value, and `.table(\"years\")` the numbers of the graph.", 'pm.facts.international_reserves("Bolivia", start=2000).table("years")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "reserves": [8.1, 7.4, 6.0, 5.2, 3.9, 2.8],              # billions of US dollars, without gold
    "reserves_with_gold": [9.0, 8.5, 7.4, 6.5, 5.2, 4.3],    # billions of US dollars, with gold
}
pm.facts.international_reserves(country="My country", data=my_country, trend=(2018, 2023)).plot()""",
    own_words="The central bank of most countries publishes its reserves every week or every month. Take the number at the end of the year.",
    care=(
        "**Gold is counted at its market price.** When gold becomes more expensive, the reserves with gold rise, although the central bank bought nothing.",
        "**Not all reserves can be used.** Some of them are borrowed, or promised to somebody else. These data have only the total.",
        "**A straight line is no forecast of a crisis.** People do not wait until the reserves are gone, and a government can borrow, sell gold, or change its policy.",
        "**Large reserves are not free.** The money could also pay for roads or schools, and it usually earns a low interest rate.",
    ),
    yours="Take Bolivia, and change the years of the trend to `(2014, 2017)` and to `(2016, 2022)`. How much does the date of the end move? What does this say about such forecasts?",
)

PAGES["balance_of_payments"] = Study(
    title="The balance of payments",
    question="Where did the foreign money of a country come from, and where did it go?",
    idea="""The **balance of payments** has three accounts. The **current account** has trade, income, and transfers. The **capital account** is small in most countries. The **financial account** says what the country bought abroad minus what foreigners bought at home, and the reserves of the central bank are a part of it.

The current and the capital account together are equal to the financial account. In real data, some payments are missing, so there is a line for **errors and omissions**.

**The signs:** in the current account, a number above zero brings foreign money into the country. In the financial account, a number above zero means that the country bought more abroad than foreigners bought at home. For the reserves, it means that the central bank gained foreign money.""",
    call="pm.facts.balance_of_payments().plot()",
    graphs=[
        ("One country in one year", "**Predict:** in which account does Japan have its large surplus: goods, or income from abroad?", 'pm.facts.balance_of_payments("Japan", year=2023).plot()'),
        ("The accounts over the years", "Each number is in percent of GDP. **Predict:** in which years did Bolivia lend to the world?", 'pm.facts.balance_of_payments("Bolivia", start=2000, form="percent of GDP").plot()'),
        ("The parts of the current account", "`measure=` takes one item or a list of items. **Predict:** which two items are below zero in every year?", 'pm.facts.balance_of_payments("Bolivia", start=2000, measure=["goods", "services", "income", "transfers"], form="percent of GDP").plot()'),
        ("Several countries", "", 'pm.facts.balance_of_payments(["Bolivia", "Chile", "Peru"], start=1990, measure="current account", form="percent of GDP").plot()'),
        ("Money that nobody recorded", "Errors below zero are often money that left the country in secret. **Predict:** in which years were they largest in Mexico?", 'pm.facts.balance_of_payments("Mexico", start=1979, end=2000, measure="errors and omissions").plot()'),
        ("As a table", "`.table()` has the numbers of the graph.", 'pm.facts.balance_of_payments("Mexico", year=1982).table()'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "goods": [-1.2, -0.9, 0.4, 0.8, -0.3, -1.0],       # billions of US dollars
    "income": [-0.8, -0.8, -0.5, -0.9, -1.1, -1.2],
    "transfers": [1.1, 1.2, 1.1, 1.3, 1.4, 1.4],
}
pm.facts.balance_of_payments(country="My country", data=my_country, measure=["goods", "income", "transfers"]).plot()""",
    own_words="The names of the columns are the names of the accounts and items in `measure=`, with `_` in the place of a space.",
    care=(
        "**Books do not agree about the sign of the financial account.** Older books write it the other way round, so that all accounts add up to zero. This library follows the manual of the International Monetary Fund, as the book does.",
        "**The item reserves is wider than the stock of reserves.** The World Bank also counts emergency loans, such as the ones of the International Monetary Fund, in this item.",
        "**A surplus is not a success, and a deficit is not a failure.** A country that builds many factories often has a deficit, and a country in a deep recession often has a surplus.",
        "**In some years, the accounts do not add up,** because one of them is missing or was revised at another time. The text under the graph says when they do.",
    ),
    yours="Choose a country that had a crisis, and draw its items for the year before it and for the year of the crisis. Which item changed the most?",
)

PAGES["short_term_debt_and_reserves"] = Study(
    title="Short-term debt and reserves",
    question="Could a country pay its short-term debts if no lender stayed?",
    idea="""**Short-term debt** has to be paid back within a year. In normal times, lenders renew it again and again. When they are afraid, they do not, and then the country has to pay with its **reserves**.

The number is the short-term foreign debt in percent of the reserves. **Below 100**, the country can pay everybody. **Above 100**, it needs lenders who stay, and then a run is possible. The model behind this number is [`pm.debt_run`](../models/debt_run.qmd).""",
    call="pm.facts.short_term_debt_and_reserves().plot()",
    graphs=[
        ("One country over the years", "The two graphs show reserves without and with gold. **Predict:** in which years could Bolivia not pay all of its short-term debts?", 'pm.facts.short_term_debt_and_reserves("Bolivia", start=1975).plot()'),
        ("Three countries", "**Predict:** which of the three was above 100 before a crisis?", 'pm.facts.short_term_debt_and_reserves(["Argentina", "Mexico", "Thailand"], start=1985, end=2010, measure="without gold").plot()'),
        ("Many countries in one year", "**Predict:** are most countries of this region above or below 100?", 'pm.facts.short_term_debt_and_reserves("Latin America and Caribbean", country="Bolivia", year=2023, measure="with gold").plot()'),
        ("The change from year to year", "`form=\"change\"` is in percentage points.", 'pm.facts.short_term_debt_and_reserves("Thailand", start=1990, end=2005, form="change", measure="without gold").plot()'),
        ("The debt that lenders must renew", "The table of the nine cases also has the share of the debt that lenders have to renew, when the current account is zero.", "pm.facts.short_term_debt_and_reserves().table()"),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "without_gold": [48, 55, 71, 90, 118, 135],   # short-term debt in percent of reserves without gold
    "with_gold": [44, 50, 62, 77, 96, 104],       # in percent of reserves with gold
}
pm.facts.short_term_debt_and_reserves(country="My country", data=my_country).plot()""",
    own_words="Divide the short-term foreign debt by the reserves at the end of the same year, and multiply by 100.",
    care=(
        "**The border of 100 is a rule of thumb.** Many countries were above it for years and had no crisis, and some had a crisis below it.",
        "**The debt has an original term of up to one year.** Old long-term debts that end this year are not counted, although they have to be paid too.",
        "**When reserves are almost zero, the number is very large.** Then look at the two amounts, and not at their ratio.",
        "**Rich countries have no numbers here.** The World Bank asks only countries with a low or a middle income for these data.",
        "**The nine cases have two sources.** The numbers of 1981 count all short-term debt, and the ones of 1996 only debt to foreign banks.",
    ),
    yours="Take Türkiye and look at the years before 2001. Was it above 100? Then use `pm.debt_run(country=\"Turkey\", year=2000).plot()` for the same country. What does the current account add to the picture?",
)

PAGES["currency_crises"] = Study(
    title="Currency crises",
    question="Which numbers were bad before a currency crisis, and which ones only after it?",
    idea="""In a **currency crisis**, a currency loses much of its value in a short time. The graph has five panels for the years around one crisis: the current account, the budget, the reserves, the growth of output, and the value of the currency in dollars. A dotted line marks the year of the crisis.

The table compares the ten crises of the book. There is more than one kind of crisis, and four models of the library explain four of them: [`pm.speculative_attack`](../models/speculative_attack.qmd), [`pm.defend_or_quit`](../models/defend_or_quit.qmd), [`pm.sudden_stop`](../models/sudden_stop.qmd), and [`pm.debt_in_foreign_money`](../models/debt_in_foreign_money.qmd).""",
    call="pm.facts.currency_crises().plot()",
    graphs=[
        ("The same country, twelve years later", "Mexico had two crises. **Predict:** was the budget deficit as large before the second one?", 'pm.facts.currency_crises("Mexico", year=1994).plot()'),
        ("A crisis without a budget deficit", "**Predict:** Thailand had a surplus in its budget. Which other number was bad?", 'pm.facts.currency_crises("Thailand").plot()'),
        ("An end that everybody could see", "", 'pm.facts.currency_crises("Bolivia").plot()'),
        ("Another country, and other years", "Any country works when you name the year. `before=` and `after=` are the numbers of years in the graph. **Predict:** what happened to the current account of Türkiye in 2001?", 'pm.facts.currency_crises("Turkey", year=2001, before=5, after=5).plot()'),
        ("Ten crises in one table", "**Predict:** is there one number that was bad before all of them?", "pm.facts.currency_crises().table()"),
        ("Two crises side by side", "", 'pm.facts.currency_crises("Mexico", year=1982).compare(pm.facts.currency_crises("Chile"))'),
    ],
    own="""my_country = {
    "year": [2015, 2016, 2017, 2018, 2019, 2020, 2021],
    "current_account": [-4.1, -5.0, -5.8, -1.2, 0.9, 1.1, 0.4],     # percent of GDP
    "budget_balance": [-2.0, -2.2, -3.1, -4.0, -3.2, -2.5, -2.1],   # percent of GDP
    "reserves": [9.2, 8.8, 6.1, 2.9, 3.6, 4.4, 5.1],                # billions of US dollars
    "growth": [3.8, 3.5, 2.9, -4.2, 0.6, 2.4, 3.1],                 # percent
    "exchange_rate": [5.0, 5.0, 5.0, 8.9, 9.4, 9.6, 9.5],           # units of my currency for one US dollar
}
pm.facts.currency_crises(country="My country", year=2018, data=my_country).plot()""",
    own_words="A missing column leaves its panel empty. The exchange rate is the average of the year, and it is the price of one dollar in your currency.",
    care=(
        "**The table has only countries with a crisis.** To find out what predicts a crisis, you would also need the countries with the same numbers and no crisis.",
        "**A number that is bad after a crisis is not its cause.** Budgets usually get worse in a recession.",
        "**The numbers do not show who owes dollars.** The debts of firms in foreign money are important in several of these crises, and most countries did not count them well.",
        "**The ten crises are read from the internet.** One of their sources, the Global Macro Database, allows no copy, so the library takes them from the data folder of the book.",
    ),
    yours="Choose one crisis of the table and one of the four models. Write down two numbers that fit the model, and one that does not.",
)
