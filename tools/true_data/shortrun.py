"""True data in the models of the short run: Chapters 11 to 15 and 20."""

from shapes import TrueData

PAGES: dict[str, TrueData] = {}

REAL_RATE = "The real interest rate is the short-term interest rate of a year minus the inflation of the same year. Nobody knew this inflation in advance, so it is not exactly the rate that people expected."
GAP = "Short-run output is an official estimate for 39 countries: the OECD publishes it, and for the United States the Congressional Budget Office. For the other countries, such as Bolivia, the library compares real GDP with its own trend."

PAGES["is_curve"] = TrueData(
    call="line = pm.is_curve(r_bar=1, b=0.5)",
    sets=f"""The numbers of this model come from the book, or from you. No data measure them directly. So this function has no `country=`. The graph `"data"` shows the **real interest rate** and **short-run output** of a country, with one point for each year. The line is the IS curve with your numbers.

{REAL_RATE} {GAP}""",
    graphs=[
        ("One point for each year", "These are the years of the United States. Choose another country below the graph.", 'line.plot("data")'),
        ("Another country", "The same graph for Bolivia, with the numbers of the book for the line.", 'pm.is_curve().plot("data", country="Bolivia")'),
    ],
    care="The points are not the IS curve of a country. A demand shock moves the whole curve to another place, so each year can lie on another curve. And the central bank does not choose the interest rate by chance: it raises the rate when output is high. So a line through the points mixes the IS curve with the answers of the central bank, and its slope is not −b.",
)

PAGES["is_mp"] = TrueData(
    call='usa = pm.is_mp(country="United States", year=2007)',
    sets=f"""With `country=` and `year=`, the data set two numbers: `i`, the **short-term interest rate** of this year, and `pi`, the **inflation** of this year. Without `year=`, you get the last year with data. The interest rates cover 51 countries.

No data measure `a`, `b`, and `r_bar`, so they stay the ones of the book. You can type your own ones in the same call.

{REAL_RATE} {GAP}""",
    graphs=[
        ("The IS/MP diagram of 2007", "The MP curve stands at the real interest rate of this year. The IS curve comes from the book.", "usa.plot()"),
        ("The prediction for every year", "The black line puts the real interest rate of each year into the IS curve. The blue line is short-run output in the data.", 'usa.plot("data")'),
        ("Another country", "The last year of Japan, with a lower marginal product of capital than in the book.", 'pm.is_mp(country="Japan", r_bar=1, b=0.5).plot("data")'),
    ],
    own="""my_country = {
    "year": [2019, 2020, 2021, 2022, 2023],
    "short_rate": [2.0, 0.5, 0.5, 3.0, 5.5],      # percent
    "inflation": [1.8, 0.9, 3.5, 7.9, 4.2],       # percent
    "output_gap": [0.5, -4.8, -0.5, 1.2, 0.6],    # percent of potential output
}
pm.is_mp(data=my_country, country="My country").plot("data")""",
    own_words="The model needs the columns `short_rate` and `inflation`. The graph also needs `output_gap`.",
    care="The distance between the two lines is not an error of the data. In the model, it is the demand shock of the year, which the interest rate alone does not show. The correlation of the lines can be negative, because the central bank lowers its rate in a recession. With the numbers of the book, the model can also be far from the data. In 2025, the real interest rate of Japan was far below r_bar = 5, so the model says that output is 15 percent above potential, and in the data it is close to potential. The text of each graph gives both numbers.",
)

PAGES["as_ad"] = TrueData(
    call='usa = pm.as_ad(country="United States", start=1979, end=1986)',
    sets=f"""With `country=`, the data set one number: `pi_start`, the **inflation of the year before** `start`. Year 1 of the model is `start`. Here, the model begins with the inflation of 1978, and then it goes its own way to the target of 2 percent.

All other numbers stay the ones of the book, also the shocks `o` and `a`, which are zero. You can type your own ones in the same call.

{GAP}""",
    graphs=[
        ("The inflation-output loop of the data and of the model", "Each blue point is one year. The black loop starts from the same inflation, without any shock.", 'usa.plot("data")'),
        ("The same with an inflation shock", "In 1979, oil became much more expensive. An inflation shock of 3 points moves the black loop up in the first year.", 'usa.change(o=3).plot("data")'),
        ("Another country", "Inflation in Bolivia was 14 percent in 2008. In the model, a disinflation costs output. Do the data show this cost?", 'pm.as_ad(country="Bolivia", start=2009, end=2015).plot("data")'),
    ],
    own="""my_country = {
    "year": [2021, 2022, 2023, 2024, 2025],
    "inflation": [6.0, 9.5, 7.0, 4.1, 3.0],       # percent
    "output_gap": [0.8, 1.5, -0.9, -1.6, -0.7],   # percent of potential output
}
pm.as_ad(data=my_country, country="My country").plot("data")""",
    own_words="The model starts from the inflation of your first year. The graph also needs the column `output_gap`.",
    care="A loop that looks like the one of the model does not prove that the same shocks were at work. Different shocks can give similar loops. And short-run output is an estimate, which later data often revise. The straight lines of the model are made for small distances from potential. After an inflation of hundreds or thousands of percent, as in Bolivia in 1985, its numbers for output are no forecast, and the text of the graph says so.",
)

PAGES["deflationary_spiral"] = TrueData(
    call='japan = pm.deflationary_spiral(country="Japan", start=1998, end=2003)',
    sets=f"""With `country=`, the data set two numbers: `i_bar`, the **short-term interest rate** of the first year, and `pi_start`, the **inflation of the year before**. The model keeps this interest rate in all years. Without `start=`, the model begins in the first year since 1990 with an interest rate below 1 percent.

The numbers `a`, `b`, `nu`, and `r_bar` stay the ones of the book, or yours.

{GAP}""",
    graphs=[
        ("Japan from 1998", "Without a demand shock, the model predicts a boom, because the real interest rate was below the r_bar of the book.", 'japan.plot("data")'),
        ("The same with a fall in demand", "With a = −5, the model starts close to the data. Then its deflation becomes faster every year. In Japan, prices fell by less than 1 percent a year, so the spiral of the model did not happen.", 'japan.change(a=-5).plot("data")'),
        ("The Great Depression in the United States", "For these years, the library has no short-term interest rate, so i_bar stays the one of the book. Inflation is the one of the GDP deflator.", 'pm.deflationary_spiral(country="United States", start=1931, end=1933).plot("data")'),
    ],
    own="""my_country = {
    "year": [2008, 2009, 2010, 2011, 2012],
    "short_rate": [2.5, 0.4, 0.3, 0.3, 0.2],       # percent
    "inflation": [2.1, -0.6, 0.4, 0.9, 0.7],       # percent
    "output_gap": [0.4, -4.9, -4.0, -3.1, -2.8],   # percent of potential output
}
pm.deflationary_spiral(data=my_country, country="My country", a=-6).plot("data")""",
    own_words="The model starts in your second year, because it needs the inflation of the year before.",
    care="Before 1949, nobody published potential GDP of the United States. The short-run output of the 1930s is a rough estimate of the book, and other methods give other numbers. In the model, people expect the inflation of last year. When they expect something else, such as the target of the central bank, the spiral can stop.",
)

PAGES["open_economy"] = TrueData(
    call='japan = pm.open_economy(country="Japan", start=1981, end=1986)',
    sets=f"""With `country=`, the data set `pi_start`, the **inflation of the year before** `start`, and `R_w`, the **real interest rate abroad**. The country abroad is the United States. With `partner="Brazil"`, it is another one.

In the steady state of the model, the interest rate abroad is equal to `r_bar`, the marginal product of capital. No data measure `r_bar`, so it stays the one of the book, and only the **change** abroad comes from the data. `R_w` is `r_bar` plus this change: the average real rate from `start` to `end`, minus the one of the year before. The shock lasts as long as the years that you choose. For another marginal product of capital, type `r_bar` in the same call, and `R_w` moves with it. With `.change(r_bar=2)`, `R_w` stays where it is, so change both.

{REAL_RATE}""",
    graphs=[
        ("The interest rate abroad, and net exports", "The real interest rate of the United States rose by several points after 1980. The model predicts more net exports of Japan.", 'japan.plot("data")'),
        ("The AS/AD diagram with this shock", "A higher interest rate abroad is a demand shock for Japan.", "japan.plot()"),
        ("Another country", "The real interest rate of the United States rose again after 2021. In Bolivia, net exports fell, and the model predicts a rise.", 'pm.open_economy(country="Bolivia", start=2022, end=2024).plot("data")'),
    ],
    own="""my_country = {
    "year": [2021, 2022, 2023, 2024],
    "inflation": [3.1, 7.4, 5.0, 3.6],        # percent
    "net_exports": [-1.0, -0.2, 0.9, 1.1],    # percent of GDP
    "short_rate": [1.0, 3.5, 6.0, 5.5],       # percent
}
pm.open_economy(data=my_country, country="My country").plot("data")""",
    own_words="The interest rate abroad comes from the library. The column `short_rate` is only for the line of your own real interest rate.",
    care="Net exports also move with the prices of exports, with growth at home and abroad, and with the exchange rate. When net exports and the interest rate abroad rise in the same years, this alone does not show that one moved the other.",
)

PAGES["dsge"] = TrueData(
    call='usa = pm.dsge(country="United States", year=2009)',
    sets="""With `country=`, the data set two numbers. `A` is the **productivity** of one year, compared with its own trend: with A = 0.99, productivity is 1 percent below its trend. Without `year=`, you get the last year with data. `rho` is the **persistence** of such a distance. The data are yearly, and the model counts quarters. So the library takes the share of a distance that is left after one year, and then its fourth root. This is an approximation: the fourth root is exact for the same moment of each year, and the data are averages of whole years.

Productivity is total factor productivity of the Penn World Table, for 120 countries. The trend is the one of Hodrick and Prescott with the number 100, as in the book. All other numbers stay the ones of the book, or yours.""",
    graphs=[
        ("Productivity and real GDP over the years", "Both lines show the distance from the own trend. The dotted line is the output of the model when only productivity moves.", 'usa.plot("data")'),
        ("How the shock fades", "The model starts from the productivity of 2009, and the distance becomes smaller in every quarter.", 'usa.plot("impulse response")'),
        ("Another country", "The shock of 2020 in Bolivia.", 'pm.dsge(country="Bolivia", year=2020).plot("data")'),
    ],
    own="""my_country = {
    "year": list(range(2004, 2024)),
    "productivity": [96, 97, 99, 100, 99, 95, 97, 98, 98, 99, 100, 101, 101, 102, 103, 103, 98, 101, 102, 103],     # an index
    "real_gdp": [80, 83, 86, 89, 89, 85, 88, 91, 92, 94, 97, 99, 101, 104, 107, 109, 102, 108, 111, 113],         # without inflation
}
pm.dsge(data=my_country, country="My country", year=2009).sources()""",
    own_words="A trend needs at least 15 years without a gap.",
    care="This productivity is not a measure of technology alone. It is what is left of GDP when capital, hours of work, and the education of the workers are taken into account. In a recession, machines stand still and workers have less to do, so it falls also when technology stays the same. The correlation with GDP does not say which one moves the other. And another trend gives another A and another rho: this trend follows the data closely, so the distances from it do not last long, and rho is lower than in the book.",
)
