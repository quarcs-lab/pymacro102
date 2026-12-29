"""True data in the models of debt and of the open economy: Chapters 18 to 20."""

from shapes import TrueData

PAGES: dict[str, TrueData] = {}

PAGES["government_debt"] = TrueData(
    call='japan = pm.government_debt(country="Japan")',
    sets="""With `country=`, the data set all four numbers of the model. The first one is the **debt-GDP ratio** of the first year. The other three are averages of the years after it: the **interest rate**, the **growth rate of nominal GDP**, and the **primary deficit**.

The interest rate is what the government paid in a year, divided by its debt of the year before. It is net of the interest that the government received, so it can be very low, as in Japan. The debt and the budget come from the World Economic Outlook, for 184 countries.""",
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
    care="The dotted line and the data agree when the budget explains the debt. The difference is the part that a budget does not show, such as a loss of the currency that makes foreign debt larger.",
)
