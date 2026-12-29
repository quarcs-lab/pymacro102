"""True data in the models of growth: Chapters 3 to 6, and Appendices D to F."""

from shapes import TrueData

PAGES: dict[str, TrueData] = {}

PAGES["solow"] = TrueData(
    call='bolivia = pm.solow(country="Bolivia")',
    sets="""With `country=`, the data set two numbers of the model: the **investment rate**, as the average since 1990, and the **growth rate of the population** over the same years. The Penn World Table has both for 185 countries.

No data here measure **productivity**, so it stays at 1. The **depreciation rate** is 5 percent, the rate with which the book estimates the capital of real countries. The economy starts in its steady state. The command `.sources()` lists all of this:""",
    graphs=[
        ("The Solow diagram of Bolivia", "All sliders work as before. When a number leaves the data, the title says so.", "bolivia.plot()"),
        ("The model beside the data", "Each point is a country. Its place on the horizontal axis is what the model predicts from investment and population growth alone. Its height is the income in the data.", 'bolivia.plot("data")'),
        ("Another country, or other years", "Every country of the list works, with its English name or its code. `start` and `end` choose the years.", 'pm.solow(country="Japan", start=1960, end=1990).sources()'),
        ("What if?", "For an experiment, change a number afterwards. What would the investment rate of Japan do for Bolivia?", "bolivia.change(s=0.29).plot(steps=True)"),
        ("Two real countries", "The sentence below the table splits the difference between the two steady states.", 'bolivia.compare(pm.solow(country="Japan"))'),
    ],
    own="""my_region = {
    "year": [2015, 2016, 2017, 2018, 2019, 2020],
    "investment_rate": [21.0, 22.5, 22.0, 23.1, 24.0, 19.5],   # percent of GDP
    "population": [1.50, 1.52, 1.55, 1.57, 1.60, 1.62],        # millions of people
}
pm.solow(data=my_region, country="My region").sources()""",
    own_words="The table can also be a table of pandas, or the name of a CSV file. With one more column, `gdp_per_person` in US dollars of 2021 (PPPs), and at least 10 years between the first and the last one, your region also stands in the graph \"data\".",
    care="The model has the same productivity in every country here. So the distance between the model and the data is not a mistake in the data. It is what the model leaves unexplained, and the book calls it productivity.",
)
