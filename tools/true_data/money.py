"""True data in the models of money, inflation, unemployment, and the short run: Chapters 7 to 9, and 12."""

from shapes import TrueData

PAGES: dict[str, TrueData] = {}

PAGES["quantity_theory"] = TrueData(
    call='bolivia = pm.quantity_theory(country="Bolivia")',
    sets="""With `country=`, the data set two numbers of the model: the **growth of the money supply** and the **growth of real GDP**. Both are averages since 1990, over the same years. The World Bank has the money supply of about 150 countries. It is broad money: cash and most bank deposits.

The **growth of velocity** stays at zero, as in the book. So the model shows what the quantity theory predicts, and the data show what happened.""",
    graphs=[
        ("The prediction and actual inflation", "The black line is the prediction with the average numbers. The dashed line is the average of actual inflation. The dotted line is money growth minus real growth in each single year.", 'bolivia.plot("data")'),
        ("When velocity changes", "The prediction for Bolivia is too high. In the quantity equation, this means that velocity fell: people held more money for each unit of GDP. Which `g_V` closes the distance?", 'bolivia.change(g_V=-5).plot("data")'),
        ("Another country, or other years", "`start` and `end` choose the years of the averages.", 'pm.quantity_theory(country="Japan", start=2000).plot("data")'),
        ("All countries in one graph", "Each point is the average of one country.", 'bolivia.plot("countries")'),
    ],
    own="""my_country = {
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "money_growth": [8.0, 7.5, 15.2, 11.0, 6.4, 5.9],   # percent a year
    "growth": [3.1, 2.8, -4.0, 5.2, 3.0, 2.6],          # real GDP, percent a year
    "inflation": [3.9, 3.5, 2.8, 6.1, 9.0, 5.2],        # percent a year
}
pm.quantity_theory(data=my_country, country="My country").plot("data")""",
    own_words="The model needs `money_growth` and `growth`. The graph \"data\" also needs `inflation`.",
    care="The quantity theory is about the long run. In a single year, money growth and inflation can go in different directions. The averages of two rates are also not a proof of a cause: the graph shows that they belong together, and the model gives the reason.",
)

PAGES["seigniorage"] = TrueData(
    call='bolivia = pm.seigniorage(country="Bolivia")',
    sets="""With `country=`, the model answers a question: **what if new money paid the whole budget deficit?** The data set the average **deficit** since 2000 and the average **growth of real GDP**, from the World Economic Outlook. When a country had a surplus on average, the deficit does not come from the data, and the function says so.

The **velocity of currency** is in the data only for Bolivia and the United States. For the United States, it is GDP divided by currency. For Bolivia, it is GDP divided by base money, which is currency and the reserves of banks. Every other country has the 12 of the book.

Some countries do not make their own money, such as the members of the euro area, Ecuador, or Senegal. The function gives numbers for them too, and it says that this is only a thought experiment.""",
    graphs=[
        ("The money growth that the deficit would need", "This is not what happened. It is the answer of the model to the question above.", "bolivia.plot()"),
        ("Deficits and inflation in many countries", "Each point is a country. The line shows the inflation that would pay for the whole deficit. Most countries lie far below it, because governments also borrow.", 'bolivia.plot("data")'),
        ("The same graph with the numbers of the book", "Without a country in the model, the line uses V = 12.", 'pm.seigniorage().plot("data", country="Japan")'),
    ],
    own="""my_country = {
    "year": [2019, 2020, 2021, 2022, 2023],
    "budget_balance": [-3.0, -7.5, -5.0, -4.2, -3.9],   # percent of GDP, a deficit is below zero
    "growth": [2.8, -4.0, 5.2, 3.0, 2.6],               # real GDP, percent a year
    "base_money": [9.0, 11.0, 11.5, 11.2, 10.9],        # percent of GDP
}
pm.seigniorage(data=my_country, country="My country").sources()""",
    own_words="All three columns are optional. The numbers without a column keep the value of the book. A table with only a budget surplus gives the model nothing to do, and the function says so.",
    care="The budget balance does not say who lent the money to the government. So the model cannot say how much of a real deficit new money paid. A small change of V also changes the answer a lot when the deficit is close to the ceiling, as in the United States.",
)

PAGES["fisher"] = TrueData(
    call='bolivia = pm.fisher(country="Bolivia")',
    sets="""With `country=`, the data set the **nominal interest rate** and **inflation**. Both are averages since 1990, over the same years. The interest rate is a short-term one, for about three months, from the OECD. For Bolivia, it is the rate between banks. About 50 countries have both series.""",
    graphs=[
        ("Interest rates and inflation over the years", "The black line is the real rate. It is the blue line minus the green one, as in the Fisher equation.", 'bolivia.plot("data")'),
        ("One year", "With the same year for `start` and `end`, the model takes the numbers of this year.", 'pm.fisher(country="United States", start=2022, end=2022).plot()'),
        ("A longer time", "For the United States, the data begin in 1960. In which years of the 1970s was the real rate below zero?", 'pm.fisher(country="United States", start=1960).plot("data")'),
    ],
    own="""my_country = {
    "year": [2019, 2020, 2021, 2022, 2023],
    "short_rate": [4.5, 3.0, 2.5, 6.0, 8.5],    # percent a year
    "inflation": [3.5, 2.8, 6.1, 9.0, 5.2],     # percent a year
}
pm.fisher(data=my_country, country="My country").plot("data")""",
    care="This is the real rate after the fact: it uses the inflation that happened. The people who signed a loan knew only the inflation that they expected. For high rates, use the exact equation, because i − π is an approximation.",
)

PAGES["bathtub"] = TrueData(
    call='bolivia = pm.bathtub(country="Bolivia")',
    sets="""With `country=`, the data set one number: the **unemployment rate** at the start, `u0`. It is the rate of the last year with data, from the World Economic Outlook, for about 120 countries. The numbers of the United States come from its Bureau of Labor Statistics.

The **job separation rate** and the **job finding rate** stay at the values of the book, because the data here have no job flows. So the natural rate of the model is not an estimate for this country.""",
    graphs=[
        ("From the last unemployment rate to the natural rate", "Where would unemployment go with the job flows of the book?", 'bolivia.plot("path")'),
        ("The unemployment rate over the years", "The black line is the natural rate of the model. Move `s` or `f` until it meets the average of the data.", 'bolivia.plot("data")'),
        ("The United States", "For this country, there is also an official estimate of the natural rate, the dotted line.", 'pm.bathtub(country="United States", start=1960).plot("data")'),
    ],
    own="""my_city = {
    "year": [2019, 2020, 2021, 2022, 2023],
    "unemployment": [6.2, 9.8, 8.1, 6.9, 6.5],   # percent of the labor force
}
pm.bathtub(data=my_city, country="My city").plot("data")""",
    care="Many pairs of `s` and `f` give the same natural rate, because only their ratio counts. The unemployment rate alone cannot say which pair is right. In countries with much informal work, as in Bolivia, a low rate also does not mean that everybody has a good job.",
)

PAGES["labor_market"] = TrueData(
    call="market = pm.labor_market()",
    sets="""No data measure the lines of labor demand and labor supply. The data only show the point where they meet, once in each year. So the numbers of this model stay the ones of the book, and `country=` belongs to the graph.""",
    graphs=[
        ("The share of people with a job", "The employment rate is the L of the model, as a share of all people of 15 years and older. The World Bank has it for more than 180 countries since 1991.", 'market.plot("data", country="Japan")'),
        ("Another country", "You can also choose the country in the list under the graph.", 'market.plot("data", country="Bolivia")'),
    ],
    care="When employment falls, labor demand can be lower, or labor supply can be lower. The wage helps to tell the two apart: it falls in the first case and rises in the second one. This graph has no wage.",
)

PAGES["okun_law"] = TrueData(
    call='bolivia = pm.okun_law(country="Bolivia")',
    sets="""With `country=`, the data set all five numbers. The **slope** is the one of least squares over all years with data. **Short-run output**, the **natural rate of unemployment**, and the two **growth rates** are the ones of the last year.

Short-run output and the natural rate are never observed. For the United States and most members of the OECD, short-run output is an official estimate. For other countries, this library compares real GDP with its own smooth trend. The natural rate is official for the United States, and the trend of the unemployment rate elsewhere. After a deep crisis, even the sign of such an estimate can be wrong, and the function warns you when it is very far from the trend. The command `.sources()` says which one you have, and it gives the R² of the slope:""",
    graphs=[
        ("One point for each year", "The black line has the slope of least squares. The list under the graph has about 110 countries.", 'bolivia.plot("data")'),
        ("The United States", "Here the slope is about 0.62, a little above the one half of the book, and the points lie close to the line.", 'pm.okun_law(country="United States").plot("data")'),
        ("The law with the numbers of Bolivia", "What would a deeper recession do to unemployment, according to this slope?", "bolivia.change(Y_tilde=-6).plot()"),
    ],
    own="""my_country = pm.data("countries").query("country == 'Chile'")[["year", "unemployment", "growth"]]
pm.okun_law(data=my_country, country="My country").sources()""",
    own_words="This table comes from the library, so that you see its form. A trend needs at least 15 years. With a column `output_gap`, the library does not estimate one.",
    care="A trend is least reliable in the last years, and these are the years that you want to know most. The slope is a correlation of two estimates, and a few years, such as 2020, can move it a lot. In Bolivia it is much smaller than in the United States. Many people there work without a contract, and they do not become unemployed in a recession: this is one possible reason, and the graph cannot prove it.",
)

PAGES["phillips_curve"] = TrueData(
    call='japan = pm.phillips_curve(country="Japan")',
    sets="""With `country=`, the data set two numbers: the **inflation** and the **short-run output** of the last year. So the model starts where the country is now.

The sensitivity **nu** stays at one half, the value of the book. The command `.sources()` shows the slope of least squares for this country too, with its R². This slope is not a good estimate of `nu`, because shocks and expectations also move inflation.""",
    graphs=[
        ("Inflation in the next years, if nothing else happens", "This is not a forecast. It shows what the equation says when short-run output stays the same for five years.", 'japan.plot("path")'),
        ("One point for each year", "The points form a cloud, and not a line. Move `nu`: which slope fits best?", 'japan.plot("data")'),
        ("The United States", "The black line starts with the one half of the book. The slope of least squares is smaller.", 'pm.phillips_curve(country="United States").plot("data")'),
        ("Years of very high inflation", "Bolivia had a hyperinflation in the 1980s. The graph leaves out the years with inflation above 25 percent and the year after each of them, and it says how many they are.", 'pm.phillips_curve(country="Bolivia").plot("data")'),
    ],
    own="""my_country = {
    "year": [2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023],
    "inflation": [3.1, 3.4, 3.9, 3.5, 2.8, 6.1, 9.0, 5.2],         # percent a year
    "output_gap": [-0.5, 0.2, 0.9, 1.1, -5.0, -1.2, 0.8, 0.3],     # percent of potential GDP
}
pm.phillips_curve(data=my_country, country="My country").sources()""",
    own_words="Without a column `output_gap`, give the growth rate of real GDP in a column `growth`, for at least 14 years.",
    care="A flat cloud does not mean that the Phillips curve is wrong. A central bank that acts early keeps inflation stable, and then the data show little of the relation. An oil shock moves inflation and output in opposite directions, and it hides the relation too.",
)
