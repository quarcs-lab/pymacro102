from shapes import Study

PAGES: dict[str, Study] = {}

PAGES["inflation"] = Study(
    title="Inflation",
    question="How fast do prices rise, and is it the same everywhere?",
    idea="""**Inflation** is the growth rate of the price level: with inflation of 3 percent, a basket that cost 100 last year costs 103 today. The usual measure is the consumer price index, the prices of what households buy. Inflation was high in many countries in the 1970s, and in some countries it reached thousands of percent a year.""",
    call="pm.facts.inflation().plot()",
    graphs=[
        ("Several countries", "Write the names in square brackets. **Predict:** in which decade was inflation in Peru higher than anywhere else in this graph?", 'pm.facts.inflation(["Bolivia", "Peru", "Japan"], start=1990).plot()'),
        ("One country among many", "The gray lines are the other members of the OECD, and Japan is the marked one. **Predict:** is Japan above or below most of them?", 'pm.facts.inflation("OECD", country="Japan", start=2000).plot()'),
        ("Months, and without energy and food", "A start with a month gives monthly numbers. **Core inflation** leaves out energy and food, because their prices jump up and down.", 'pm.facts.inflation(["United States", "Euro area"], start="2020-01", measure="core").plot()'),
        ("Groups of countries", "Each line is the median country of its group: half of the countries have more inflation, and half have less.", 'pm.facts.inflation("all", by="income", start=1990).plot()'),
        ("One year for all", "Bars compare countries in one year.", 'pm.facts.inflation("Latin America and Caribbean", year=2022).plot()'),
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
