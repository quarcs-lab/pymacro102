"""Real data in the models of Appendices J and K."""

from shapes import TrueData

PAGES: dict[str, TrueData] = {}

PAGES["current_account"] = TrueData(
    call='mexico = pm.current_account(country="Mexico")',
    sets="""With `country=`, the data set **investment** and the **current account** of the last year, or of the year that you name. From them, the library finds `S_bar`, `I_bar`, and `z`, so that the model starts at these numbers with a real exchange rate of 100. Saving is investment plus the current account.

The reactions to the interest rate and to the real exchange rate keep the values of the book, because no data show them directly. So the model answers what would happen in a country with these numbers, and with the reactions of the book.""",
    graphs=[
        ("A tax cut in a real country", "The budget deficit rises by 2 percent of GDP.", "mexico.change(deficit=2).plot(steps=True)"),
        ("Saving, investment, and the current account over the years", "The bars are the current account in the data, and the line is saving minus investment. The two should be equal, and small differences are errors in the data.", 'mexico.plot("data")'),
        ("Another country", "Many books say that a budget deficit and a current account deficit come together. **Predict:** is this true for Bolivia in every year?", 'pm.current_account(country="Bolivia").plot("data")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "total_investment": [21.0, 20.4, 16.8, 18.9, 20.1, 20.8],    # percent of GDP
    "national_saving": [18.2, 17.9, 16.5, 17.8, 16.9, 17.5],     # percent of GDP
    "current_account": [-2.8, -2.5, -0.3, -1.1, -3.2, -3.3],     # percent of GDP
    "budget_balance": [-1.8, -2.0, -6.5, -4.1, -3.0, -2.7],      # percent of GDP, below zero for a deficit
}
pm.current_account(data=my_country, country="My country").plot("data")""",
    own_words="The model needs investment and the current account. The graph also needs national saving and the budget balance.",
    care="The graph shows numbers that move together, and it does not show a cause. When a recession lowers investment and tax revenue at the same time, the current account rises and the budget falls. This is the opposite of the example with the tax cut, and both can be true in the same country.",
)

PAGES["debt_run"] = TrueData(
    call='bolivia = pm.debt_run(country="Bolivia")',
    sets="""With `country=`, the data set all three numbers in billions of US dollars: the **reserves** `FX` and the **short-term foreign debt** `STD` at the end of the year, and the **current account** `CA` of this year. They come from the World Bank. Reserves are without gold, and `gold=True` adds the gold at its market price.

The World Bank has short-term debt only for countries with a low or a middle income. For many countries and years at once, use [`pm.facts.short_term_debt_and_reserves`](../facts/short_term_debt_and_reserves.qmd).""",
    graphs=[
        ("The share that lenders have to renew", "**Predict:** how much smaller is this share when you count the gold?", "bolivia.plot()"),
        ("With gold", "The same year, and all reserves with their gold.", 'pm.debt_run(country="Bolivia", gold=True).plot()'),
        ("One year before a crisis", "The fixed rate of Thailand ended in July 1997. **Predict:** was a run possible at the end of 1996?", 'pm.debt_run(country="Thailand", year=1996).plot("run")'),
    ],
    care="The model asks what is possible, and not what is likely. Most countries in the zone of a run never have one. The debt of the World Bank has an original term of up to one year, so old debts that end this year are missing. And a government can borrow from the International Monetary Fund, which the model leaves out.",
)

PAGES["sudden_stop"] = TrueData(
    call='mexico = pm.sudden_stop(country="Mexico", year=1995)',
    sets="""With `country=`, the data set only the size of the stop, `s`: the **rise of the current account** from the year before to the year that you choose, in percent of GDP. Without `year=`, the library takes the year since 1980 with the largest rise. All other numbers keep the values of the book.

The library cannot see whether foreign lenders really left. A current account also rises when the price of oil or gas rises. So always look at the graph with the data.""",
    graphs=[
        ("What the model says about a stop of this size", "", "mexico.plot()"),
        ("The current account and growth", "**Predict:** did output rise in 1995, as the model says for a flexible rate?", 'mexico.plot("data")'),
        ("A rise that is no stop", "The current account of this country also rose fast in some years. **Predict:** what happened to output in 2021?", 'pm.sudden_stop(country="Bolivia", year=2021).plot("data")'),
    ],
    own="""my_country = {
    "year": [2015, 2016, 2017, 2018, 2019, 2020],
    "current_account": [-5.2, -6.1, -6.4, 0.8, 1.9, 1.2],   # percent of GDP
    "growth": [3.1, 2.8, 2.2, -5.6, 1.0, 2.7],              # percent
}
pm.sudden_stop(data=my_country, country="My country", year=2018).plot("data")""",
    own_words="Without `growth`, the model works, but the graph with the data does not.",
    care="In the model, a flexible rate even raises output after a stop. In the data, output falls in most stops, also after a large depreciation. The model leaves out debts in foreign money, banks that fail, and firms that cannot buy foreign parts. So use it for the direction of trade, and not for the size of the recession.",
)

PAGES["required_depreciation"] = TrueData(
    call='chile = pm.required_depreciation(country="Chile")',
    sets="""With `country=`, the data set `omega` for one of five countries in 1998: **Argentina, Brazil, Chile, Colombia, and Ecuador**. The numbers are the ones of Calvo, Izquierdo, and Talvi (2003). There is no public database with this share, so other countries are not possible. You can calculate it for your own country and type it as `omega=`.

The reaction of demand keeps the value of the book, 0.4.""",
    graphs=[
        ("Chile and the other four countries", "**Predict:** which country has to change its prices the most?", "chile.plot()"),
        ("Two countries in one table", "", 'chile.compare(pm.required_depreciation(country="Argentina")).table()'),
        ("Argentina with the share of Chile", "How much of the difference comes from openness?", 'pm.required_depreciation(country="Argentina").change(omega=0.81).plot(steps=True)'),
    ],
    care="The five numbers are for one year and rest on a judgment about which goods are traded. The formula asks how far the real exchange rate has to move when nothing else changes. In Argentina, prices and output also moved, and the government stopped paying its debts.",
)
