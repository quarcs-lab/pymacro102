"""The words of the website and of the notebooks of the reference: the chapters, and the page of each model.

tools/build_site.py runs the code in this file and writes the pages. tools/check_site.py tests that no model, chapter,
function, or named graph is missing.
"""

from chapters import OTHERS
from model_pages import PAGES
from shapes import Chapter, Page

SITE = "https://quarcs-lab.github.io/pymacro102"
REPO = "https://github.com/quarcs-lab/pymacro102"
COLAB = "https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks"
BOOK = "https://quarcs-lab.github.io/macro102-site"


CHAPTERS = [
    Chapter(
        "Chapter 5",
        "The Solow growth model",
        "Can more and more capital make a country rich forever?",
        "The Solow diagram, the steady state, comparative statics, transition dynamics, and the data of 110 countries.",
        "ch05-the-solow-growth-model",
        ["solow"],
        f"{BOOK}/notebooks/ch05-the-solow-growth-model.html",
    ),
]
CHAPTERS = sorted([*CHAPTERS, *OTHERS], key=lambda c: (c.number[0] == "A", len(c.number), c.number))  # the appendices stand last

PARTS = [  # the parts of the book: a name, a few words, and the chapters with a model
    ("Preliminaries", "How to measure an economy.", ("2",)),
    ("The long run", "Growth, productivity, jobs, and inflation over decades.", ("3", "4", "5", "6", "7", "8")),
    ("The short run", "Recessions, interest rates, and shocks, year by year.", ("9", "11", "12", "13", "14", "15")),
    ("Applications", "Families, firms, governments, and the rest of the world.", ("16", "17", "18", "19", "20")),
    ("Appendices", "Growth of real countries, for students who want to go further.", ("D", "E", "F", "G")),
    ("Exchange rates and crises", "Foreign debt, fixed and flexible exchange rates, and why some of them end in a crisis.", ("J", "K")),
]

MODELS = {
    "solow": Page(
        "The Solow growth model",
        "Can more and more capital make a country rich forever?",
        """Each year, an economy invests a fixed share of its output, and a fixed share of its capital wears out. While investment is larger than depreciation, capital per person grows. Capital has diminishing returns, so each additional unit adds less output and less investment than the one before.

In the end, investment only replaces the capital that wears out. This is the **steady state**. A higher investment rate raises the steady state, but growth still ends there.""",
        [
            (
                "The Solow diagram",
                "Capital per person starts below its steady state. Press **Play**, and watch net investment, the bar between the two lines.",
                "pm.solow(k0=2.7).plot()",
            ),
            (
                "Output, investment, and consumption",
                "The output curve shows both uses of output. The bar above investment is consumption.",
                'pm.solow().plot("output")',
            ),
            (
                "A rise in the investment rate, step by step",
                "Press **Next**. The investment curve shifts, and then the economy moves year by year to its new steady state.",
                "pm.solow().change(s=0.6).plot(steps=True)",
            ),
            (
                "Output per person during the transition",
                "The same change over time. Growth is fast at first, and then it fades.",
                'pm.solow().change(s=0.6).plot("transition")',
            ),
            (
                "Transition dynamics",
                "The growth rate depends on the distance to the steady state. Far below it, an economy grows fast.",
                'pm.solow(k0=2.7).plot("growth")',
            ),
            (
                "The golden rule",
                "One investment rate gives the highest consumption per person in the steady state. Which one?",
                'pm.solow().plot("golden rule")',
            ),
            (
                "Population growth",
                "New people need capital too, so the straight line is steeper than depreciation alone, the dotted line.",
                "pm.solow(d=0.08, n=0.02).change(n=0.03).plot()",
            ),
            (
                "Two economies side by side",
                "Both start with the same capital. One of them has twice the productivity.",
                'pm.solow(k0=2.7).compare(pm.solow(A=2, k0=2.7, name="Mainland")).plot()',
            ),
        ],
        [
            (
                "The capital-output ratio",
                "The model predicts K*/Y* = s/d. Move **d** until the line goes through the middle of the points. The best d is larger than the depreciation rate of 5 percent in these data, because GDP also grows: then K/Y = s/(d + g).",
                'pm.solow().plot("capital output", country="South Korea")',
            ),
            (
                "Do poor countries catch up?",
                "Look at the orange points, the 24 countries that joined the OECD by 1973, and then at all countries. The two answers are different. The orange countries were not chosen by chance: they joined because they were rich or grew fast.",
                'pm.solow().plot("convergence", country="Bolivia")',
            ),
            (
                "Investment in three countries",
                "The investment rates of South Korea, the Philippines, and the United States since 1950. You can choose other countries.",
                'pm.solow().plot("investment")',
            ),
        ],
        [
            ("Figure 5.1", "the Solow diagram", "pm.solow(k0=2.7).plot()"),
            ("Figure 5.2", "the Solow diagram with output", 'pm.solow().plot("output")'),
            ("Figure 5.3", "capital across countries", 'pm.solow().plot("capital output")'),
            ("Figures 5.4 and 5.5", "a rise in the investment rate", "pm.solow().change(s=0.6).plot()"),
            ("Figures 5.6 and 5.7", "a rise in the depreciation rate", "pm.solow().change(d=0.15).plot()"),
            ("Figures 5.8 and 5.9", "growth in the OECD and in the world", 'pm.solow().plot("convergence")'),
            ("Figure 5.10", "investment in three countries", 'pm.solow().plot("investment")'),
            ("Figure 5.11", "population growth", "pm.solow(d=0.08, n=0.02).plot()"),
            ("Figures 5.12 and 5.13", "an earthquake", "pm.solow().change(k0=4).plot()"),
        ],
    ),
} | PAGES

LIVE = {  # the live parts of the pages that stand in docs/
    "home": "pm.solow(k0=2.7).plot()",
    "home-steps": '''pm.learn.solow("""
    s = 0.4                 # investment rate
    d = 0.1                 # depreciation rate
    A = 1                   # productivity
    k0 = 2.7                # capital per person in year 0
    y = A k^(1/3)           # output per person
    Δk = s y - d k          # net investment
""").steps()''',
    "home-simulate": "pm.solow().change(s=0.6).table()",
    "own-model": '''economy = pm.learn.model("""
    A = 1                   # productivity
    s = 0.4                 # investment rate
    d = 0.1                 # depreciation rate
    k = 1                   # capital per person
    y = A k^(1/3)           # output per person
    Δk = s y - d k          # net investment
""")
economy.plot(x="k", y=["s y", "d k"])''',
    "unknown": '''pm.learn.model("""
    s = 0.4                 # investment rate
    d = 0.1                 # depreciation rate
    k = ?                   # capital per person in the steady state
    s k^(1/3) = d k
""").steps()''',
    "bars": '''pm.learn.model("""
    r_bar = 2               # marginal product of capital in the long run
    R = 5                   # real interest rate
    b = 0.5                 # sensitivity of investment
    x = -b (R - r_bar)      # short-run output
""").equations()''',
    "data": "pm.data()",
    # The guide to the data figures, docs/choose-data.qmd
    "home-facts": 'pm.facts.income_per_person(["South Korea", "Bolivia"], start=1960, form="relative").plot()',
    "facts-group": 'pm.facts.inflation("OECD", country="Japan", start=1980).plot()',
    "facts-groups": 'pm.data("groups")',
    "facts-wrong": '''try:
    pm.facts.inflation(["Bolvia", "Peru"])
except ValueError as message:
    print(message)''',
    "facts-year": 'pm.facts.government_debt_ratio(["Bolivia", "Japan", "United States", "Germany", "Brazil"], year=2023).plot()',
    "facts-log": 'pm.facts.income_per_person(["South Korea", "Bolivia", "United States"], start=1960, form="log").plot()',
    "facts-relative": 'pm.facts.income_per_person(["South Korea", "Bolivia"], start=1960, form="relative").plot()',
    "facts-measure": 'pm.facts.exports_and_imports(["Bolivia", "Peru", "Japan"], measure="exports", start=1990).plot()',
    "facts-by": 'pm.facts.investment_rate("all", by="region", start=1980).plot()',
    "facts-table": 'debt = pm.facts.government_debt_ratio(["Bolivia", "Japan"], start=2015)\ndebt.table()',
    "facts-compare": 'before = pm.facts.inflation("Bolivia", start=1990, end=2005)\nafter = pm.facts.inflation("Bolivia", start=2006, end=2025)\nbefore.compare(after)',
    "facts-own": '''my_country = {
    "year": [2020, 2021, 2022, 2023, 2024],
    "inflation": [1.1, 2.4, 6.3, 4.8, 3.9],   # percent a year
}
pm.facts.inflation(country="My country", data=my_country).plot()''',
    # The lesson about real data, docs/data.qmd
    "home-true": 'pm.solow(country="Bolivia").plot("data")',
    "true-country": 'bolivia = pm.solow(country="Bolivia")\nbolivia.plot()',
    "true-beside": 'bolivia = pm.solow(country="Bolivia")\nbolivia.plot("data")',
    "true-sources": 'bolivia = pm.solow(country="Bolivia")\nbolivia.sources()',
    "true-years": 'pm.solow(country="Bolivia", start=1970, end=1990).sources()',
    "true-change": 'bolivia = pm.solow(country="Bolivia")\nbolivia.change(s=0.29).plot()      # the investment rate of Japan',
    "true-conflict": '''try:
    pm.solow(country="Bolivia", s=0.29)
except ValueError as message:
    print(message)''',
    "true-compare": 'bolivia = pm.solow(country="Bolivia")\njapan = pm.solow(country="Japan")\nbolivia.compare(japan).table("s", "n", "k*", "y*")',
    "true-list": 'pm.data("country list")',
    "true-search": 'names = pm.data("country list")\nnames[names.country.str.contains("Korea")]',
    "true-table": '''table = pm.data("countries")
two = table[table.country.isin(["Bolivia", "Japan"])]
two.plot("investment_rate")''',
    "true-own": '''my_region = {
    "year": [2015, 2016, 2017, 2018, 2019, 2020],
    "investment_rate": [21.0, 22.5, 22.0, 23.1, 24.0, 19.5],   # percent of GDP
    "population": [1.50, 1.52, 1.55, 1.57, 1.60, 1.62],        # millions of people
}
pm.solow(data=my_region, country="My region").sources()''',
    "true-missing": '''my_region = {
    "year": [2021, 2022, 2023],
    "consumption": [66.0, 65.1, 64.8],     # percent of GDP
    "investment": [19.2, 20.4, 21.0],      # percent of GDP
}
try:
    pm.gdp_expenditure(data=my_region, country="My region")
except ValueError as message:
    print(message)''',
    "true-partly": '''my_region = {
    "year": [2021, 2022, 2023],
    "investment_rate": [21.0, 22.5, 22.0],
}
pm.solow(data=my_region, country="My region").sources()''',
    "true-units": '''my_region = {
    "year": [2021, 2022, 2023],
    "investment_rate": [0.21, 0.225, 0.22],
}
try:
    pm.solow(data=my_region, country="My region")
except ValueError as message:
    print(message)''',
}
