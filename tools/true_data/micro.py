"""True data in the models of consumption, investment, and the price of a share: Chapters 16 and 17."""

from shapes import TrueData

PAGES: dict[str, TrueData] = {}

PAGES["consumption"] = TrueData(
    call='japan = pm.consumption(country="Japan")',
    sets="""With `country=`, each of the two periods has **10 years**. Income in the future is the income of today after 10 years of growth, at the average rate of **real GDP per person**. R is the **real interest rate** over 10 years: the short-term rate minus inflation, for 51 countries. Elsewhere, it keeps the value of the book.

No data measure the weight of the future or the largest loan, so `beta` and `b_max` keep your numbers or the ones of the book.""",
    graphs=[
        ("A household with the income growth of Japan", "Income grows slowly, so the household borrows only a little.", "japan.plot()"),
        ("Do households save less where income grows faster?", "The model says so: the line falls. The points do not. Each point is one country, and you can move R and beta.", 'japan.plot("data")'),
        ("Another country", "Bolivia has no saving rate of households in these data, so it has no point in the graph. But the model works with its growth and its interest rate.", 'pm.consumption(country="Bolivia").sources()'),
    ],
    own="""my_country = {
    "year": [2015, 2020, 2025],
    "real_gdp": [200.0, 215.0, 248.0],     # without inflation, in any currency
    "population": [10.0, 10.4, 10.8],      # millions of people
    "short_rate": [3.0, 1.0, 4.5],         # percent a year
    "inflation": [2.0, 1.5, 3.2],          # percent a year
}
pm.consumption(data=my_country, country="My country").sources()""",
    own_words="The model takes what your table has: the first two columns set `y_future`, and the last two set `R`.",
    care="A country is not one household. Its saving rate depends on the ages of its people, on pensions, and on risk, and the model has none of them. The points show a pattern between countries, and not what happens when the income of one household grows faster. Only countries with complete data from 2000 to 2022 have a point. Others, such as Chile and Mexico, have a saving rate for a part of these years.",
)

PAGES["investment"] = TrueData(
    call='usa = pm.investment(country="United States")',
    sets="""With `country=`, the data set up to three numbers. R is the average **short-term interest rate** minus the inflation of the GDP deflator, because this is the price of what firms sell. `tau` is the average **corporate tax rate** of the central government, since 2000. `g_K` is the average **growth rate of capital**. K is then the capital that the firm wants with these numbers.

Depreciation, the growth of the price of capital, productivity, and labor keep the values of the book. The interest rate exists for 51 countries and the tax rate for 33. The model needs an R above zero, so a country with a rate below zero keeps the value of the book, and the table says so.""",
    graphs=[
        ("The user cost of each year and investment", "The black line is the user cost of the model with the interest rate, the inflation, and the tax rate of each year. The model says that investment is low when it is high.", 'usa.plot("data")'),
        ("The capital that the firm wants", "The same diagram as above, with the interest rate and the tax of the United States.", "usa.plot()"),
        ("Another country", "Bolivia has no tax rate in these data, so its line has only the interest rate and the inflation.", 'pm.investment(country="Bolivia").plot("data")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "investment": [21.0, 21.4, 19.0, 20.3, 22.1, 22.0],        # percent of GDP
    "short_rate": [4.0, 4.2, 1.5, 1.4, 4.4, 6.8],              # percent a year
    "deflator_inflation": [1.8, 1.7, 1.2, 3.0, 5.5, 4.1],      # percent a year
    "corporate_tax": [25, 25, 25, 25, 22, 22],                 # percent of profits
}
pm.investment(data=my_country, country="My country").plot("data")""",
    own_words="The model takes what your table has. The graph \"data\" needs investment, the interest rate, and the inflation.",
    care="In most countries, the two lines do not clearly move against each other. This does not show that the interest rate has no effect. In good years, firms want more machines and central banks raise the interest rate, so both rise together. A tax rate by law is also not what firms pay after all deductions.",
)

PAGES["stock_price"] = TrueData(
    call='japan = pm.stock_price(country="Japan")',
    sets="""With `country=`, the data set only the **growth rate of the dividend**. No free data have the dividends of whole countries, so the average growth rate of **real GDP** stands in their place.

R keeps the value of the book, and you can type another one. The short-term interest rate would be a bad measure: it was often below the growth rate of GDP, and then the formula gives no price. Owners of shares ask for more, because shares have more risk. The table of sources shows this rate too.""",
    graphs=[
        ("Share prices and GDP in Japan", "In the model, the price of a share grows as fast as its dividend. In 1990, share prices in Japan had just begun to fall, and they needed more than 30 years to come back.", 'japan.plot("data")'),
        ("The price with this growth rate", "A dividend of 3 that grows as slowly as the GDP of Japan.", "japan.plot()"),
        ("Another country", "In the United States, share prices grew faster than GDP.", 'pm.stock_price(country="United States").plot("data")'),
    ],
    own="""my_country = {
    "year": [2017, 2018, 2019, 2020, 2021, 2022, 2023],
    "growth": [2.4, 2.1, 1.9, -5.0, 4.8, 2.6, 1.7],              # real GDP, percent a year
    "share_prices": [100, 96, 104, 99, 121, 108, 117],           # an index without inflation
}
pm.stock_price(data=my_country, country="My country").plot("data")""",
    own_words="Without the column `share_prices`, the model still takes its growth rate from your table.",
    care="The graph has no dividends, so it does not show what the owners of shares earned. Firms on the stock market also sell abroad, so their dividends can grow faster or more slowly than the GDP of their country. And the result depends much on the first and on the last year.",
)
