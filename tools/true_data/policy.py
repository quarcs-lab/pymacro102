"""True data in the models of debt and of the open economy: Chapters 18 to 20."""

from shapes import TrueData

PAGES: dict[str, TrueData] = {}

PAGES["government_debt"] = TrueData(
    call='japan = pm.government_debt(country="Japan")',
    sets="""With `country=`, the data set all four numbers of the model. The first one is the **debt-GDP ratio** of the first year. The other three come from the years after it: the average **interest rate**, the constant **growth rate of nominal GDP** that leads from the first year to the last one, and the average **primary deficit**.

The interest rate is what the government paid in a year, divided by its debt of the year before. It is net of the interest that the government received, so it can be very low, as in Japan. The debt and the budget come from the World Economic Outlook. The model works for about 170 countries. It refuses a government that received more interest than it paid, such as the ones of Norway and Estonia, because the interest on its debt is then not the main part of the story.""",
    graphs=[
        ("The debt that the model predicts, and the debt in the data", "The black line uses the same average numbers in every year, and it has all the sliders of the model. The dotted line uses the numbers of each year. What it misses comes from outside the equation.", 'japan.plot("data")'),
        ("The next 60 years, if nothing changes", "This is not a forecast. It shows where the average numbers of the past would lead.", "japan.plot()"),
        ("Another country", "The same years, with the numbers of Bolivia.", 'pm.government_debt(country="Bolivia").plot("data")'),
    ],
    own="""my_city = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "debt": [40.0, 41.5, 52.0, 50.1, 47.0, 46.2],                 # percent of GDP
    "budget_balance": [-2.0, -2.2, -8.0, -4.1, -1.9, -2.3],       # a deficit is below zero
    "primary_balance": [-0.8, -1.0, -6.9, -2.9, -0.6, -0.9],      # without interest
    "growth": [2.1, 1.9, -5.0, 4.8, 2.6, 1.7],                    # real GDP, percent a year
    "deflator_inflation": [1.8, 1.7, 1.2, 3.0, 5.5, 4.1],         # percent a year
}
pm.government_debt(data=my_city, country="My city").sources()""",
    own_words="This model needs all five columns, because each number of the model comes from two or three of them.",
    care="The dotted line and the data agree when the budget explains the debt. The difference is the part that a budget does not show, such as a loss of the currency that makes foreign debt larger. When a statistical office counts more of the economy from one year on, as in Bolivia in 2017, the deflator of GDP jumps. The library finds such a year, uses consumer prices for it, and says so below the graph.",
)

PAGES["foreign_debt"] = TrueData(
    call='usa = pm.foreign_debt(country="United States")',
    sets="""With `country=`, the data set the **trade balance** and the **growth rate of nominal GDP**. The first one is an average of the years after the first year, and the second one is the constant rate over the same years. For the United States, the data also set the **net foreign assets** of the first year.

The return on foreign assets keeps the value of the book, zero. You can type another one, such as `r=0.02`. For other countries, this library has no data on net foreign assets that it may copy, so `f0` stays at zero and the graph shows the change since the first year. When you type another `f0`, the black line begins there, and the lines of the data still begin at zero.""",
    graphs=[
        ("The model and the net foreign assets of the United States", "The dotted line adds up the net exports of each year, and the dashed line adds up the current accounts. The blue line is the true number. It moves much more, because prices of shares and other assets change too.", 'usa.plot("data")'),
        ("A country with income from abroad", "The net exports of Japan are close to zero, but its current account has a large surplus. The difference is mostly income from the assets that Japan owns abroad.", 'pm.foreign_debt(country="Japan").plot("data")'),
        ("Another country", "Bolivia had surpluses when the price of its gas was high, and mostly deficits after 2014.", 'pm.foreign_debt(country="Bolivia").plot("data")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "net_exports": [-2.0, -2.5, -1.0, -3.0, -3.5, -2.8],          # percent of GDP
    "current_account": [-1.5, -2.2, -0.4, -2.7, -3.6, -2.5],      # percent of GDP
    "growth": [2.1, 1.9, -5.0, 4.8, 2.6, 1.7],                    # real GDP, percent a year
    "deflator_inflation": [1.8, 1.7, 1.2, 3.0, 5.5, 4.1],         # percent a year
}
pm.foreign_debt(data=my_country, country="My country").plot("data")""",
    own_words="This model needs all four columns, and at least six years without a gap.",
    care="Current accounts that are added up are not the wealth of a country. They leave out new prices of assets and the exchange rate. In the United States, this part was more than 20 percent of GDP from 2000 to 2024. The growth rate of nominal GDP also holds the rise of prices. In a country with high inflation, such as Argentina, old debts seem to become small very fast. But most foreign debts are in dollars, and the dollar usually becomes more expensive too when prices at home rise so fast.",
)

PAGES["exchange_rate"] = TrueData(
    call='japan = pm.exchange_rate(country="Japan")',
    sets="""With `country=`, the country abroad is the **United States**. `P_w` is 100 dollars, and `P` says how much the same goods cost in the currency of the country. Both price levels come from the Penn World Table. The two **interest rates** are short-term rates of the last year, for 51 countries. Elsewhere, they keep the value of the book. The two **inflation rates** are averages over the years.

So E is the number of US dollars for one unit of the currency. How long the difference of the interest rates lasts is a choice, so `n` keeps the value of the book.""",
    graphs=[
        ("The yen and the prices in two countries", "Prices rose much less in Japan than in the United States. With purchasing power parity, one yen would now buy more dollars than in 2000. In the data, it buys fewer.", 'japan.plot("data")'),
        ("The interest rates of the last year", "With the numbers of the data, how far is the exchange rate of the model from its value of the long run?", "japan.plot()"),
        ("Another country", "The exchange rate of Bolivia did not change for many years, although its prices rose faster than the ones of the United States.", 'pm.exchange_rate(country="Bolivia").plot("data")'),
        ("Another time", "The first year matters, because all lines begin there.", 'pm.exchange_rate(country="Japan", start=1975, end=1995).plot("data")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "exchange_rate": [10.0, 10.4, 11.1, 11.0, 12.3, 12.9],    # own currency for one US dollar, average of the year
    "price_level": [0.52, 0.51, 0.50, 0.52, 0.48, 0.47],      # United States = 1
    "inflation": [4.0, 4.4, 3.1, 5.2, 9.0, 6.1],              # percent a year
}
pm.exchange_rate(data=my_country, country="My country").sources()""",
    own_words="With the column `short_rate`, in percent a year, the data set the interest rates too.",
    care="In the model, the same goods cost the same everywhere in the long run. In the data, they are often cheaper in poorer countries. So the graph compares changes since the first year, and the level of E in the model can be far from the true exchange rate. The text of the graph gives both numbers. In a country with high inflation, such as Argentina or Türkiye, a large part of the interest rate pays for inflation that people expect. The model takes it for a gain of investors, so its answer does not describe such years.",
)

PAGES["currency_peg"] = TrueData(
    call='bolivia = pm.currency_peg(country="Bolivia", start=2012)',
    sets="""With `country=`, the country abroad is the **United States**. `i_w` is its average short-term interest rate, and `E_fix` is the exchange rate of the last year, in US dollars for one unit of the currency. `P_w` is 100 dollars.

`fall` is not measured. It is the fall that investors would have to expect, if only the exchange rate counted, to explain why the interest rate of the country is higher than the American one. A country with a lower rate keeps the value of the book, zero. The interest rates exist for 51 countries, and the exchange rates end in 2023.""",
    graphs=[
        ("Two interest rates and a fixed exchange rate", "From 2012 to 2023, the official exchange rate of Bolivia did not change, and the orange line stays close to zero. Its interest rate did not follow the American one.", 'bolivia.plot("data")'),
        ("The interest rate that defends this peg", "Move **fall** to zero. This is the interest rate for a peg that every investor trusts.", "bolivia.plot()"),
        ("A currency that is not fixed", "The yen was not fixed to the dollar, so the model does not describe these years, and the text of each graph tells you so.", 'pm.currency_peg(country="Japan").plot("data")'),
    ],
    own="""my_country = {
    "year": [2019, 2020, 2021, 2022, 2023],
    "short_rate": [4.0, 2.5, 2.2, 4.1, 7.3],            # percent a year
    "exchange_rate": [3.75, 3.75, 3.75, 3.75, 3.75],    # own currency for one US dollar, average of the year
}
pm.currency_peg(data=my_country, country="My country").plot("data")""",
    own_words="The interest rate of the United States comes from the library, for the same years.",
    care="A higher interest rate is not a proof that investors expect a fall. They also ask for more when loans have a risk, or when a market is small. And with rules against free flows of money, a central bank can keep its own interest rate. The official exchange rate can also differ from the price of a dollar on other markets.",
)
