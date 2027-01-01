"""The notebooks of all chapters except Chapter 5, which stands in build_notebook.py. Each lesson follows the order of the book.

The numbers in ⟦ ⟧ come from the library itself, so they always agree with the graphs.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from shapes import Chapter, say

BOOK = "https://quarcs-lab.github.io/macro102-site"


@dataclass
class Lesson:
    name: str  # the name of the page in the book, and of the notebook
    number: str
    title: str
    question: str
    card: str  # one or two sentences for the card on the website
    models: list[str]
    intro: str
    parts: list[tuple[str, str, str, str]]  # heading (or nothing), words with a question, code, and the closed answer
    plain: tuple[str, str]  # words, and the same calculation in plain Python
    tasks: list[tuple[str, str]]  # what to do alone, and the answer
    sources: list[str] = field(default_factory=list)

    @property
    def book(self) -> str:
        return f"{BOOK}/notebooks/{self.name}.html"

    def chapter(self) -> Chapter:
        return Chapter(self.number, self.title, self.question, self.card, self.name, self.models, self.book)


LESSONS: list[Lesson] = []

LESSONS.append(Lesson(
    "ch02-measuring-the-macroeconomy",
    "Chapter 2",
    "Measuring the macroeconomy",
    "Who buys what a country produces?",
    "GDP as the sum of consumption, investment, government purchases, and net exports, with the data of 186 countries.",
    ["gdp_expenditure"],
    "Before we explain an economy, we have to measure it. Everything that a country produces is bought by somebody, so we can count GDP by looking at the buyers. In this notebook you type this identity, change one part at a time, and then look at real countries.",
    [
        ("Four kinds of buyers", r"""GDP is the sum of consumption, investment, government purchases, and net exports:

$$Y = C + I + G + NX$$

Net exports are exports minus imports.

**Predict:** households buy goods for 70, firms invest 20, and the government buys goods for 15. The country imports 5 more than it exports. How large is GDP?""",
         'mine = pm.learn.gdp_expenditure("""\n    C = 70                # consumption\n    I = 20                # investment\n    G = 15                # government purchases\n    NX = -5               # net exports\n    Y = C + I + G + NX    # GDP\n    share_C = 100 C / Y   # share of consumption (percent)\n""")\nmine.plot()',
         "GDP is ⟦pm.gdp_expenditure()['Y'] : 0⟧. The country spends ⟦pm.gdp_expenditure()['used'] : 0⟧, more than it produces. The difference comes from abroad."),
        ("A machine from abroad", """A firm buys machines for 5 more, and all of them come from another country.

**Predict:** investment rises by 5. Does GDP rise too?""",
         "pm.gdp_expenditure().change(I=25, NX=-10).plot(steps=True)",
         "No. Investment rises by 5, and imports rise by 5, so net exports fall by 5. GDP counts only what the country itself produces. An import is no loss of GDP: it is in the first three parts, and net exports only take it out again."),
        ("Real countries", """The next graph shows the four shares of Bolivia over the years.

**Predict:** which part is the largest one? In which years were net exports above zero? **Try this:** choose your own country in the list.""",
         'pm.gdp_expenditure(country="Bolivia").plot("data")',
         "Consumption is the largest part, between about 60 and 80 percent of GDP. Net exports were above zero in every year from 2004 to 2014, when the prices of gas and minerals were high."),
        ("Two countries", """**Predict:** which country has the larger share of investment, Japan or Bolivia? And which one has the larger share of consumption?""",
         'japan = pm.gdp_expenditure(country="Japan")\nbolivia = pm.gdp_expenditure(country="Bolivia")\njapan.compare(bolivia)',
         "Japan invests more: ⟦pm.gdp_expenditure(country='Japan')['I'] : 0⟧ percent of its GDP, and Bolivia ⟦pm.gdp_expenditure(country='Bolivia')['I'] : 0⟧ percent. Bolivia consumes more: ⟦pm.gdp_expenditure(country='Bolivia')['C'] : 0⟧ percent, and Japan ⟦pm.gdp_expenditure(country='Japan')['C'] : 0⟧ percent. In the data, G is only the consumption of the government, and public roads and schools are in the investment."),
    ],
    ("The same sum in plain Python:", "C, I, G, NX = 70, 20, 15, -5\nY = C + I + G + NX\nprint(\"GDP:\", Y)\n\nfor name, part in ((\"C\", C), (\"I\", I), (\"G\", G), (\"NX\", NX)):\n    print(name, round(100 * part / Y, 1), \"percent of GDP\")"),
    [
        ("**A pension.** The government pays 10 more to old people, and they put the money into a bank. What happens to G and to GDP?", "Nothing. A pension is a transfer: the government buys nothing with it. When the old people spend it, consumption rises."),
        ("**Your own country.** Find the last year of your country with `.table()`. Do the four shares add to 100? Use `pm.gdp_expenditure(country=\"Zambia\").sources()` as an example in which they do not.", "In many countries they do. In some they do not, because statistical offices measure production and expenditure in different ways. The difference is called a statistical discrepancy."),
    ],
    ["World Development Indicators of the World Bank, CC BY 4.0."],
))

LESSONS.append(Lesson(
    "ch03-an-overview-of-long-run-economic-growth",
    "Chapter 3",
    "An overview of long-run economic growth",
    "How does a small growth rate turn into a large difference in income?",
    "Constant growth, the ratio scale, and the Rule of 70.",
    ["growth"],
    "One percentage point more growth a year sounds small. After some decades, it decides whether a country is poor or rich. In this notebook you type the rule of constant growth, draw it on two scales, and calculate how long it takes until income doubles.",
    [
        ("The constant growth rule", r"""Income per person grows by the same percentage every year:

$$y_{t+1} = y_t\,(1 + \bar{g}) \qquad\text{so}\qquad y_t = y_0\,(1 + \bar{g})^t$$

In the code, we write the increase in one year, $\Delta y = \bar{g}\,y$. A space means "times", and Δ means "change".

**Predict:** income is 6 in year 0, and it grows by 2 percent a year. Without compounding, it would be 18 after 100 years. How large is it with compounding?""",
         'mine = pm.learn.growth("""\n    g = 0.02          # growth rate\n    y0 = 6            # income per person in year 0\n    Δy = g y          # increase in one year\n""")\nmine.plot()',
         "Income is ⟦after(pm.growth(), 'y', 100) : 1⟧ after 100 years, more than twice as much as without compounding. Each year, income also grows on top of all earlier growth."),
        ("The ratio scale", """On a normal scale, constant growth looks like an explosion. Turn on the **ratio scale** in the next graph. On this scale, equal distances mean equal ratios.

**Predict:** what is the shape of constant growth on a ratio scale? What does a change of **g** do to it?""",
         "pm.growth().change(g=0.03).plot()",
         "Constant growth is a straight line on a ratio scale, and its slope is almost exactly the growth rate. With 3 percent, the line is steeper. After 100 years, income is ⟦after(pm.growth(g=0.03), 'y', 100) : 1⟧, and not ⟦after(pm.growth(), 'y', 100) : 1⟧."),
        ("", """A higher start is another kind of change. Move **y0** in the graph above, and compare.

**Predict:** two countries grow by 2 percent a year, and the first one is twice as rich in year 0. Does the ratio of their incomes change over time?""",
         'pm.growth().change(y0=12).plot()',
         "The ratio stays at 2 forever. On a ratio scale, the two lines are parallel. This is a **level effect**, and a change of the growth rate is a **growth effect**."),
        ("The doubling time", r"""How long does it take until income doubles? Set $y_t = 2\,y_0$ and solve for the time:

$$t_{\text{double}} = \frac{\ln 2}{\ln(1 + \bar{g})} \approx \frac{70}{100\,\bar{g}}$$

The second part is the **Rule of 70**.

**Predict:** how many years does a doubling take with a growth rate of 2 percent, and with 7 percent?""",
         'pm.growth().plot("doubling time")',
         "It takes ⟦pm.growth()['t_double'] : 1⟧ years with 2 percent, and ⟦pm.growth(g=0.07)['t_double'] : 1⟧ years with 7 percent. The Rule of 70 says 35 and 10. For small growth rates, the rule is almost exact."),
        ("A real country", """Real countries do not grow at the same rate in each year. The model draws one line with the average growth rate, from the first year to the last one. All amounts are real GDP per person, in thousands of US dollars of 2021.

**Predict:** in which years was the income of Bolivia above the line? What happened after them?""",
         'bolivia = pm.growth(country="Bolivia")\nbolivia.plot("data")',
         "Income grew by ⟦100 * pm.growth(country='Bolivia')['g'] : 1⟧ percent a year on average. It was below the line from 2000 to 2010, and above it from 2011 to 2019. In 2020, the year of the pandemic, it fell below the line again. So a constant rate describes the long run, and not each decade."),
        ("", "**Predict:** the next graph shows Japan since 1970. Is one constant growth rate a good description of this country?",
         'pm.growth(country="Japan", start=1970, end=2023).plot("data")',
         "No. From 1970 to 1991, GDP per person grew by ⟦100 * pm.growth(country='Japan', start=1970, end=1991)['g'] : 1⟧ percent a year, and since then by only ⟦100 * pm.growth(country='Japan', start=1991, end=2023)['g'] : 1⟧ percent. One average hides this change. Chapter 5 gives a reason for growth that is fast first and slow later."),
    ],
    ("Each year multiplies income by the same factor, so a power replaces the loop:", "y0, g = 6, 0.02\nprint(\"Income after 100 years:\", round(y0 * (1 + g) ** 100, 1))\n\nimport math\n\nprint(\"Doubling time:\", round(math.log(2) / math.log(1 + g), 1))"),
    [
        ("**Two countries.** The first one starts with an income of 10 and grows by 1 percent a year. The second one starts with 5 and grows by 3 percent. After how many years are they equally rich? Use `pm.growth(g=0.01, y0=10).compare(pm.growth(g=0.03, y0=5, name=\"Mainland\")).plot()`.", "After about 35 years. The ratio of the two incomes changes by about 2 percent a year, so it doubles in 35 years."),
        ("**A falling income.** Income shrinks by 1 percent a year. How long does it take until half of it is gone? Predict first, and then use `pm.growth(g=-0.01).table(years=80, every=10)`.", "About 70 years: the Rule of 70 works for a fall too."),
        ("""**Your own country.** Run `pm.growth(country="...").plot("data")` with your country. Then choose other years with `start=` and `end=`. How much does the growth rate change?""", """There is no single answer. When the first or the last year is a crisis year, the average can change a lot. This is why a report always names the years. `pm.data("country list")` has the names of all countries."""),
    ],
    [
        """The data: Penn World Table 11.0 (R. C. Feenstra, R. Inklaar, and M. P. Timmer, "The Next Generation of the Penn World Table", American Economic Review 105, 2015), CC BY 4.0.""",
    ],
))

LESSONS.append(Lesson(
    "ch04-a-model-of-production",
    "Chapter 4",
    "A model of production",
    "Why does a worker in a rich country produce so much more than a worker in a poor one?",
    "The Cobb-Douglas production function, the markets for capital and labor, and total factor productivity.",
    ["production"],
    "Islandia makes one good with capital and labor. In this notebook you type its production function, see how two markets set the wage and the rental price of capital, and ask what makes one economy richer than another one.",
    [
        ("The production function", r"""Firms combine capital $K$ and labor $L$:

$$Y = \bar{A}\,K^{1/3}\,L^{2/3}$$

The number $\bar{A}$ is **total factor productivity**. The two exponents add up to one, so twice the inputs give twice the output: **constant returns to scale**.

**Predict:** with $\bar{A} = 1$, $K = 8$, and $L = 64$, what is the output? Calculate it on paper first.""",
         'mine = pm.learn.production("""\n    A = 1                     # total factor productivity\n    K = 8                     # capital\n    L = 64                    # labor\n    Y* = A K^(1/3) L^(2/3)    # output\n    r* = 1/3 × Y* / K         # rental price of capital\n    w* = 2/3 × Y* / L         # wage\n""")\nmine.steps()',
         "The cube root of 8 is 2, and 64 to the power of 2/3 is 16, so output is ⟦pm.production(K=8, L=64)['Y*']⟧."),
        ("", """The next graph draws output against capital. Labor stays at 64.

**Predict:** each additional unit of capital adds output. Does it always add the same amount?""",
         "mine.plot()",
         "No. The curve becomes flatter, because each additional unit of capital has less labor to work with. This is the **diminishing marginal product of capital**."),
        ("The markets for capital and labor", r"""Markets are competitive, so a firm pays each input its marginal product:

$$r^* = \frac{1}{3}\,\frac{Y}{K} \qquad\qquad w^* = \frac{2}{3}\,\frac{Y}{L}$$

The supply of capital and the supply of labor are fixed, so they are vertical lines.

**Predict:** the economy gets twice as much capital. Which line shifts, and what happens to the rental price?""",
         'pm.production().change(K=2).plot("capital market", steps=True)',
         "The supply of capital shifts to the right, and demand stays. The rental price falls from ⟦pm.production()['r*']⟧ to ⟦pm.production(K=2)['r*']⟧."),
        ("", """**Predict:** the same change in the market for labor. Does the wage rise or fall? Does the supply of labor shift?""",
         'pm.production().change(K=2).plot("labor market", steps=True)',
         "Labor demand shifts up and to the right, because each worker now has more capital. The wage rises from ⟦pm.production()['w*']⟧ to ⟦pm.production(K=2)['w*']⟧. Labor supply does not move."),
        ("Who gets the output?", """The payments to labor and capital add up to all output. In the next graph, move **K**, **L**, and **A**.

**Predict:** which of these sliders changes the share of labor in GDP?""",
         'pm.production().plot("shares")',
         "None of them. The share of labor is always two thirds, and the share of capital is one third. They come from the exponents of the production function."),
        ("Why are some economies richer?", r"""Divide output by the number of people. Output per person is $y = \bar{A}\,k^{1/3}$, where $k$ is capital per person. Mainland has eight times the capital per person of Islandia, and four times its productivity.

**Predict:** how much richer is Mainland? Which of the two differences matters more?""",
         'islandia = pm.production()\nmainland = pm.production(A=4, K=8, name="Mainland")\nmainland.compare(islandia).plot("y*")',
         "Mainland is ⟦pm.production(A=4, K=8)['y*'] / pm.production()['y*']⟧ times as rich. Eight times the capital gives only a factor of 2, because capital has diminishing returns. Productivity gives a factor of 4."),
        ("Real countries", r"""Now the data. Give every country the same productivity as the United States, $\bar{A} = 1$. Then the model predicts income from capital alone: $y^* = \bar{k}^{1/3}$. All numbers are relative to the United States.

**Predict:** in the next graph, a country on the dotted line is exactly as rich as the model says. Where do the poor countries lie: on the line, above it, or below it?""",
         'pm.production().plot("predicted income", country="Bolivia")',
         "Far above it. The model predicts that poor countries are much richer than they are. For the typical country, the prediction is 2.8 times the actual income. With alpha = 1, most poor countries fall below the line, and most rich ones stay above it. And capital earns about one third of income in the data, and not all of it. So another exponent is not the answer."),
        ("", r"""The missing piece is productivity. We cannot see it, but we can calculate it. Choose the $\bar{A}$ that makes the model fit exactly:

$$\bar{A} = \frac{y^*}{\bar{k}^{1/3}}$$

**Predict:** in 2023, China had 35 percent of the capital per person of the United States, and 30 percent of its income. Is its productivity closer to 40 percent or to 90 percent of the American one?""",
         'pm.production().plot("capital and income", country="China")',
         "Closer to 40 percent: it was ⟦pm.data('production').set_index(['country', 'year']).loc[('China', 2023), 'productivity'] : 2⟧. With American productivity, China would have 71 percent of American income. Press Play: from 1980 to 2023, both capital and productivity came closer to the ones of the United States."),
        ("", """**Predict:** which countries have a higher productivity than the United States? And is productivity more important for the income gap of poor countries than capital?""",
         'pm.production().plot("productivity", country="Burundi")',
         "In 2023, five of the 110 countries had a higher productivity: Ireland, Luxembourg, Norway, Singapore, and Switzerland. The five richest countries were 82 times as rich as the five poorest ones. Capital explains a factor of about 5, and productivity a factor of about 16."),
        ("The numbers of one country", """With `country=`, the data set the numbers of the model. All of them are per person and relative to the United States. `K` is capital per person. `A` is the productivity with which the model gives exactly the GDP per person of the data.

**Predict:** Bolivia gets the capital per person of the United States, and its productivity stays the same. Which part of the American income does it reach?""",
         'bolivia = pm.production(country="Bolivia")\nbolivia.change(K=1).plot("per person")',
         "Only ⟦100 * pm.production(country='Bolivia').change(K=1)['Y*'] : 0⟧ percent, and before it was ⟦100 * pm.production(country='Bolivia')['Y*'] : 0⟧ percent. This is also the productivity of Bolivia, because $1^{1/3} = 1$. So with the same capital, a person in Bolivia would still produce about one third of the output of a person in the United States."),
    ],
    ("The model is three lines of Python:", "A, K, L = 1, 8, 64\nY = A * K ** (1 / 3) * L ** (2 / 3)\nprint(\"Output:\", round(Y, 2))\nprint(\"Rental price of capital:\", round(Y / 3 / K, 3))\nprint(\"Wage:\", round(2 * Y / 3 / L, 3))"),
    [
        ("**Twice as much of everything.** Double both K and L with `pm.production(K=8, L=64).change(K=16, L=128).table()`. What happens to output, and what happens to the wage?", "Output doubles, and the wage stays the same. These are constant returns to scale."),
        ("**An epidemic.** One third of the workers die, and the capital stays. Use `pm.production().change(L=2/3).plot(\"labor market\")`. Does the wage of the others rise or fall?", "It rises, because each worker now has more capital. Total output falls."),
        ("**Another share of capital.** Set `alpha=0.5` with `pm.production(alpha=0.5, A=4, K=8).table()`. How much richer is Mainland now?", "Output per person is ⟦pm.production(alpha=0.5, A=4, K=8)['y*'] : 1⟧, so it is richer than with an exponent of 1/3. With a larger exponent, capital explains more of the difference."),
        ("""**Your own country.** Run `pm.production(country="...").sources()` with your country, and then again with `year=1990`. Which of the two moved closer to the United States: capital or productivity?""", "There is no single answer. A number that rises means that the country came closer in this respect. Productivity is what is left, so mistakes in the data are in it too."),
    ],
    [
        """The data: Penn World Table 11.0 (R. C. Feenstra, R. Inklaar, and M. P. Timmer, "The Next Generation of the Penn World Table", American Economic Review 105, 2015), CC BY 4.0. Capital per person is an estimate of the book, with a depreciation rate of 5 percent.""",
    ],
))

LESSONS.append(Lesson(
    "ch06-growth-and-ideas",
    "Chapter 6",
    "Growth and ideas",
    "What can keep income per person rising, decade after decade?",
    "The Romer model, balanced growth paths, and the Solow and Romer model together.",
    ["fixed_cost", "romer", "solow_romer"],
    "In the Solow model, growth ends in the steady state. In this notebook you replace capital by ideas. An idea is nonrival, so everybody can use it at the same time, and this is enough to make growth last.",
    [
        ("Why ideas are different", r"""A new medicine costs 2.5 billion dollars of research. This is a fixed cost $\bar{F}$: the firm pays it once. After that, each dose costs 10 dollars, so one billion dollars makes 100 million doses:

$$Y = 100\,(X - \bar{F}) \quad \text{for } X > \bar{F}$$

Here $X$ is all the spending in billions of dollars, and $Y$ is the output in millions of doses.

**Predict:** the firm spends 7.2 billion and not 3.6 billion, twice as much. Is its output twice as large?""",
         "pm.fixed_cost().plot()",
         "It is ⟦pm.fixed_cost()['Y'] / pm.fixed_cost()['Y_half'] : 1⟧ times as large. The research is paid only once, so a larger firm needs a smaller part of its spending for it. Doses for each billion dollars rise from ⟦pm.fixed_cost()['AP_half'] : 0⟧ to ⟦pm.fixed_cost()['AP'] : 0⟧ million. These are **increasing returns to scale**. Move **F** to zero: then twice the spending gives exactly twice the output."),
        ("", """A price of 20 dollars for one dose is `p=0.02` in these units. The graph shows the revenue and all costs.

**Predict:** now the price falls to 10 dollars, which is what one more dose costs. How many doses does the firm need to sell to pay for its research?""",
         'pm.fixed_cost().change(p=0.01).plot("break even", steps=True)',
         "No number is large enough. With a price of 20 dollars, ⟦pm.fixed_cost()['Y_even'] : 0⟧ million doses were enough. At 10 dollars, each dose pays only for itself, and the firm loses its research. So somebody has to pay for new ideas: buyers, through a patent and a higher price, or the public, through taxes and prizes."),
        ("The Romer model", r"""Each person produces output or looks for new ideas. The share $\bar{\ell}$ of the people does research:

$$Y_t = A_t^{\gamma}\,(1-\bar{\ell})\,N_t \qquad\qquad \Delta A_{t+1} = \bar{z}\,\bar{\ell}\,N_t \qquad\qquad \Delta N_{t+1} = \bar{n}\,N_t$$

The stock of ideas $A_t$ has no depreciation. In the code, $\bar{\ell}$ is `l`, and $\gamma$ is `gamma`.

**Predict:** the scale of the graph is a ratio scale. Does the path of output per person become flat, as in the Solow model?""",
         'mine = pm.learn.romer("""\n    z = 1, l = 0.1, gamma = 0.6, n = 0.05\n    N0 = 1, A0 = 2\n    y = (1 - l) A^gamma      # output per person\n    ΔA = z l N               # new ideas\n    ΔN = n N                 # new people\n""")\nmine.plot()',
         "No. It is a straight line on a ratio scale, so growth never ends. This is a **balanced growth path**: the growth rate of output per person is constant, about ⟦100 * pm.romer()['g_y*']⟧ percent a year."),
        ("A rise in research productivity", r"""Researchers become better: each of them finds eight times as many ideas, so $\bar{z}$ rises from 1 to 8.

**Predict:** does output per person jump in year 0? Is growth higher forever, or only for some time?""",
         "pm.romer().change(z=8).plot(steps=True)",
         "Nothing jumps in year 0, because the stock of ideas is still the old one. Then growth is very high for some years, and it slows down step by step. In the long run, the growth rate is the old one, but the path is ⟦pm.romer(z=8)['y*'] / pm.romer()['y*'] : 1⟧ times higher. This is a **level effect**."),
        ("A rise in the research share", r"""Now more people do research: $\bar{\ell}$ rises from 3 to 35 percent.

**Predict:** this change has a cost. What happens to output per person in year 0?""",
         "pm.romer(l=0.03).change(l=0.35).plot(steps=True)",
         "Output per person falls at once, from ⟦pm.romer(l=0.03)['y'] : 2⟧ to ⟦pm.romer(l=0.03).change(l=0.35)['y'] : 2⟧, because fewer people produce it. But there are many more new ideas every year. Already in year 2, output per person is ⟦after(pm.romer(l=0.03).change(l=0.35), 'y', 2) : 2⟧, and without the change it would be ⟦after(pm.romer(l=0.03), 'y', 2) : 2⟧."),
        ("What decides growth in the long run?", r"""On the balanced growth path, the growth rate is

$$g_y^* = \gamma\,\bar{n}$$

This is an approximation for small rates. In whole years, the exact rate is $(1+\bar{n})^{\gamma} - 1$, which is a little lower here.

**Predict:** population growth falls from 5 to 3 percent a year. What happens to the growth of output per person?""",
         'pm.romer().change(n=0.03).plot("growth")',
         "It falls slowly, year after year, from about ⟦100 * pm.romer()['g_y*']⟧ to about ⟦100 * pm.romer(n=0.03)['g_y*']⟧ percent, and in the long run it stays there. To keep growth constant, the number of researchers has to keep growing."),
        ("Capital and ideas together", r"""The last model has both engines. Investment adds capital, as in the Solow model, and research adds ideas.

**Predict:** the investment rate rises from 5 to 15 percent. Does the growth rate rise forever?""",
         'pm.solow_romer().change(s=0.15).plot("growth")',
         "No. Growth is higher during the transition, and then it returns to the rate of the balanced growth path, ⟦100 * pm.solow_romer()['g_y*'] : 1⟧ percent a year. The investment rate has a level effect, and only ideas make growth last."),
        ("", """The next graph shows the path itself.

**Predict:** are the two paths parallel in the end?""",
         "pm.solow_romer().change(s=0.15).plot()",
         "Yes. On a ratio scale, the new path becomes parallel to the old one. It is ⟦pm.solow_romer(s=0.15)['y*'] / pm.solow_romer()['y*'] : 2⟧ times higher, the square root of 3, because the capital-output ratio is three times as large."),
        ("Constant growth in real countries", """In the long run, output per person of the model grows at a constant rate. On a ratio scale, this is a straight line.

**Predict:** look at the United States since 1970. Does its GDP per person stay close to a straight line?""",
         'pm.romer().plot("data", country="United States")',
         "It stays quite close, but growth was not the same in both halves: ⟦100 * pm.growth(country='United States', start=1970, end=1997)['g'] : 1⟧ percent a year until 1997, and ⟦100 * pm.growth(country='United States', start=1997, end=2023)['g'] : 1⟧ percent after that. Now choose Japan in the list. Its line bends: ⟦100 * pm.growth(country='Japan', start=1970, end=1997)['g'] : 1⟧ percent first, and then ⟦100 * pm.growth(country='Japan', start=1997, end=2023)['g'] : 1⟧ percent."),
        ("Bolivia beside the model", """The model with capital and ideas can take the investment rate and the population growth of a real country. The numbers of the ideas stay as in the book.

**Predict:** the population of Bolivia grew by about ⟦100 * pm.solow_romer(country='Bolivia')['n'] : 1⟧ percent a year. How fast does output per person grow in the model in the long run?""",
         'pm.solow_romer(country="Bolivia").plot("data")',
         "At the same rate as the population, because of the numbers of the book for ideas: more people find more ideas. The line is close to the data, but this is no proof. The model has only the ideas of one country, and real countries use the ideas of the whole world."),
    ],
    ("The heart of the program is a loop. Each year, it adds the new ideas and the new people:", "z, l, gamma, n = 1, 0.1, 0.6, 0.05\nA, N = 2, 1\n\nfor year in range(100):\n    A, N = A + z * l * N, N * (1 + n)\n\nprint(\"Output per person after 100 years:\", round((1 - l) * A**gamma, 1))\nprint(\"With the library:\", round(mine.simulate(years=100).data[\"y\"].iloc[-1], 1))"),
    [
        ("**The best research share.** Which research share gives the highest balanced growth path? Use `pm.romer().plot(\"research share\")`.", "The share γ / (1 + γ), which is ⟦0.6 / 1.6 : 3⟧ with γ = 0.6. With more researchers, too few people produce output."),
        ("**Slower population growth.** What happens to growth when the population grows by only 1 percent a year? Predict first, and use `pm.romer().change(n=0.01).plot(\"growth\")`.", "Growth of output per person falls slowly, and in the long run it is about 0.6 percent a year. The stock of ideas still grows, but more and more slowly in percent."),
        ("**A war.** Half of the capital is gone. Compare `pm.solow_romer()` with an economy that has half of its capital. Is the loss permanent?", "No. The economy grows faster for some decades, and it returns to the same balanced growth path. This is the principle of transition dynamics."),
        ("""**Your own country.** Use `pm.romer().plot("data", country="...")`. Is the line straight, or does it bend? What does the model of Chapter 5 say about a line that bends?""", "In the Solow model, a country far below its steady state grows fast, and its growth becomes slower later. So a line that becomes flatter can be the way to a steady state. A crisis or a new policy can also bend it, and the graph alone cannot say which one it was."),
    ],
    [
        """The data: Penn World Table 11.0 (R. C. Feenstra, R. Inklaar, and M. P. Timmer, "The Next Generation of the Penn World Table", American Economic Review 105, 2015), CC BY 4.0.""",
    ],
))

LESSONS.append(Lesson(
    "ch07-the-labor-market-wages-and-unemployment",
    "Chapter 7",
    "The labor market, wages, and unemployment",
    "What decides how many people work, what they earn, and how many are without a job?",
    "Labor supply and demand, a tax, a rigid wage, and the bathtub model of unemployment.",
    ["labor_market", "bathtub"],
    "In this notebook you type the two lines of the labor market of Islandia and trace what happens after a tax, after a fall in demand, and when the wage cannot fall. Then you use the bathtub model to see why some unemployment never goes away.",
    [
        ("Labor demand and labor supply", r"""Both lines are straight:

$$\text{demand: } w = \bar{a}_d - \bar{b}_d\,L \qquad\qquad \text{supply: } w = \bar{a}_s + \bar{b}_s\,L$$

Firms hire more people when the wage is lower. More people want to work when the wage is higher. The solution is

$$L^* = \frac{\bar{a}_d - \bar{a}_s}{\bar{b}_d + \bar{b}_s}$$

**Predict:** calculate employment with the numbers in the next cell. Then calculate the wage.""",
         'mine = pm.learn.labor_market("""\n    a_d = 100, b_d = 1            # labor demand\n    a_s = 10,  b_s = 1            # labor supply\n    L* = (a_d - a_s) / (b_d + b_s)   # employment\n    w* = a_d - b_d L*             # wage\n""")\nmine.plot()',
         "Employment is ⟦pm.labor_market()['L*']⟧, and the wage is ⟦pm.labor_market()['w*']⟧. At this wage, everybody who wants to work has a job."),
        ("A tax on labor income", r"""The government takes 25 percent of each wage. A worker now keeps only $(1 - \bar{\tau})\,w$.

**Predict:** which line moves, demand or supply? Who pays the tax, the firm or the worker?""",
         "pm.labor_market().change(tau=0.25).plot(steps=True)",
         "The supply line turns up, because people look at the wage after tax. Employment falls from 45 to ⟦pm.labor_market(tau=0.25)['L*'] : 1⟧. The firm pays ⟦pm.labor_market(tau=0.25)['w*'] : 1⟧, which is more than 55, and the worker keeps ⟦0.75 * pm.labor_market(tau=0.25)['w*'] : 1⟧, which is less than 55. So both pay a part of the tax: the firm ⟦pm.labor_market(tau=0.25)['by_firms'] : 1⟧ more, and the worker ⟦pm.labor_market(tau=0.25)['by_workers'] : 1⟧ less. With equal slopes, the two parts are equal. The distance between the two wages is the **tax wedge**, and the shaded area is the tax revenue, ⟦pm.labor_market(tau=0.25)['revenue'] : 0⟧."),
        ("A fall in labor demand", r"""In a recession, firms can sell less. The value of each worker falls by 20.

**Predict:** do employment and the wage both fall?""",
         "pm.labor_market().change(a_d=80).plot(steps=True)",
         "Yes. Labor demand shifts down, and the economy moves along the supply line. Employment falls to ⟦pm.labor_market(a_d=80)['L*']⟧, and the wage falls to ⟦pm.labor_market(a_d=80)['w*']⟧."),
        ("The same fall with a rigid wage", """Contracts and laws can stop a wage from falling. Now the wage has to stay at 55 or above.

**Predict:** is employment higher or lower than in the last graph? How many people are unemployed?""",
         "pm.labor_market(w_bar=55).change(a_d=80).plot(steps=True)",
         "Employment falls to ⟦80 - 55⟧, much more than before. At a wage of 55, 45 people want to work, so 20 people find no job. The rigid wage protects the income of the people who keep their job, and the others pay for it."),
        ("The bathtub model of unemployment", r"""Even in good times, some people are unemployed. Each month, a share $\bar{s}$ of the workers lose their job, and a share $\bar{f}$ of the unemployed find one:

$$\Delta u_{t+1} = \bar{s}\,(1 - u_t) - \bar{f}\,u_t$$

**Predict:** unemployment starts at 10 percent. Does it fall to zero?""",
         'bath = pm.learn.bathtub("""\n    s = 0.01              # job separation rate\n    f = 0.2               # job finding rate\n    u0 = 0.1              # unemployment rate in month 0\n    Δu = s (1 - u) - f u  # inflow minus outflow\n    u* = s / (s + f)      # natural rate\n""")\nbath.plot()',
         r"No. It falls to ⟦100 * pm.bathtub()['u*'] : 1⟧ percent, and there the two flows are equal. This is the **natural rate of unemployment**, $u^* = \bar{s}/(\bar{s}+\bar{f})$."),
        ("", """**Predict:** a new website helps people to find a job. Each month, 30 percent of the unemployed find one, and not 20 percent. Which line moves, and what happens to the natural rate?""",
         "pm.bathtub(u0=None).change(f=0.3).plot(steps=True)",
         "The outflow line turns up. The natural rate falls from ⟦100 * pm.bathtub()['u*'] : 1⟧ to ⟦100 * pm.bathtub(f=0.3)['u*'] : 1⟧ percent. The change needs only a few months, because the flows are large."),
        ("Unemployment in a real country", """The bathtub model has a natural rate that depends only on s and f. The data have the unemployment rate of each year.

**Predict:** is the unemployment rate of Bolivia constant, as in the steady state of the model?""",
         'pm.bathtub(country="Bolivia").plot("data")',
         """No. It was ⟦pm.data('countries').query("country == 'Bolivia' and year >= 2000").unemployment.mean() : 1⟧ percent on average since 2000, but it was much higher in 2003 and in 2020 than in the years around 2012. The model gives ⟦100 * 0.01 / 0.21 : 1⟧ percent with the numbers of the book. The bathtub model explains why the average is not zero, and Chapter 9 explains why the rate moves around it. Be careful with one point: many people in Bolivia have informal work, and they count as employed."""),
        ("", """The next graph has another number: the share of all people of 15 years and older who work.

**Predict:** did this share rise or fall in Japan since 1991?""",
         'pm.labor_market().plot("data", country="Japan")',
         "It fell for about twenty years, and then it rose again. Two changes work against each other: the population became older, and more women and more older people work. The line shows only the sum. In the model, a change of labor demand or of labor supply could stand behind it, and the line alone does not say which one."),
    ],
    ("The bathtub model is a short loop:", "s, f, u = 0.01, 0.2, 0.1\n\nfor month in range(24):\n    u = u + s * (1 - u) - f * u\n\nprint(\"Unemployment after two years:\", round(100 * u, 2), \"percent\")\nprint(\"Natural rate:\", round(100 * s / (s + f), 2), \"percent\")"),
    [
        ("**The tax revenue.** The government wants as much revenue as possible. Which tax rate does it choose? Use `pm.labor_market().plot(\"tax revenue\")`. This graph is not in the book.", "About 58 percent. Above this rate, a higher tax brings less revenue, because employment falls so much. The highest revenue is not the best choice for the people: at this rate, only ⟦pm.labor_market(tau=0.581)['L*'] : 0⟧ people work, and not 45."),
        ("**A very high tax.** For which tax rate is employment only half of 45? Use `pm.labor_market().plot(\"tax\")`, and move the point.", "For a tax rate of about 58 percent."),
        ("**A higher labor supply.** More people want to work at every wage, so `a_s` falls from 10 to 0. Trace the change with `pm.labor_market().change(a_s=0).plot(steps=True)`.", "Labor supply shifts down and to the right. Employment rises to ⟦pm.labor_market(a_s=0)['L*']⟧, and the wage falls to ⟦pm.labor_market(a_s=0)['w*']⟧."),
        ("**Two countries.** In Europe, people lose their job less often, and they need more time to find a new one. Compare s = 0.01 and f = 0.1 with s = 0.02 and f = 0.3.", "The natural rates are ⟦100 * pm.bathtub(f=0.1)['u*'] : 1⟧ and ⟦100 * pm.bathtub(s=0.02, f=0.3)['u*']⟧ percent. A country can have low flows and still have more unemployment."),
        ("""**Your own country.** Draw the unemployment rate of your country with `pm.bathtub(country="...").plot("data")`. Move s and f until the natural rate meets the average of the data. Is there only one such pair?""", "No. The natural rate is s/(s + f), so it depends only on the ratio of the two. Twice as many separations and twice as many hires give the same rate. To know s and f, one has to count the people who lose and find a job."),
    ],
    [
        "The unemployment rate: International Monetary Fund, World Economic Outlook Database, October 2026. The employment rate: International Labour Organization, in the World Development Indicators of the World Bank, CC BY 4.0.",
    ],
))

LESSONS.append(Lesson(
    "ch08-inflation",
    "Chapter 8",
    "Inflation",
    "What makes prices rise year after year, and who pays for it?",
    "The quantity theory of money, seigniorage, the Fisher equation, and the costs of a surprise.",
    ["quantity_theory", "seigniorage", "fisher"],
    "Prices can double in 30 years or in 30 days. In this notebook you use the quantity theory to connect inflation with money. Then you use the Fisher equation to see who gains and who loses when inflation is a surprise.",
    [
        ("The quantity theory of money", r"""All spending in an economy is money times the number of times that it changes hands:

$$M_t\,V_t = P_t\,Y_t$$

The quantity theory says that velocity $\bar{V}$ is constant, and that real GDP $\bar{Y}_t$ does not depend on money in the long run. So the price level is

$$P_t^* = \frac{\bar{M}_t\,\bar{V}}{\bar{Y}_t}$$

**Predict:** the central bank doubles the money supply. What happens to the price level?""",
         'mine = pm.learn.quantity_theory("""\n    M = 100            # money supply\n    V = 2              # velocity of money\n    Y = 200            # real GDP\n    P* = M V / Y       # price level\n""")\nmine.change("M = 200").steps()',
         "It doubles, from ⟦pm.quantity_theory()['P*']⟧ to ⟦pm.quantity_theory(M0=200)['P*']⟧. The economy has twice the money for the same goods."),
        ("Money growth and inflation", r"""In growth rates, the theory says

$$\pi^* = \bar{g}_M - \bar{g}_Y$$

**Predict:** real GDP grows by 3 percent a year. Which rate of money growth gives an inflation of zero?""",
         "pm.quantity_theory().plot()",
         "A rate of 3 percent. The money supply then grows as fast as the goods. With a money growth of 5 percent, inflation is ⟦pm.quantity_theory()['π*']⟧ percent."),
        ("", """**Predict:** the central bank lets the money supply grow by 10 percent a year, and not by 5 percent. How does the path of the price level change? Is there a jump in year 0?""",
         'pm.quantity_theory().change(g_M=10).plot("price level", steps=True)',
         "Inflation rises from about 2 to about ⟦pm.quantity_theory(g_M=10)['π*']⟧ percent a year. The price level does not jump in year 0. The two paths move apart, and the distance grows every year."),
        ("Money and prices around the world", """Does this work outside of Islandia? Each point in the next graph is a real country, with the averages of its yearly money growth and of its yearly inflation since 1990. The line is the quantity theory.

**Predict:** do the points rise from the left to the right? Set **g_Y** to zero: do most countries lie above or below the line then?""",
         'pm.quantity_theory().plot("countries", country="Bolivia")',
         "The points rise: where money grows fast, prices grow fast. With g_Y = 0, most countries lie below the line, because their real GDP grows and needs a part of the new money. Half of the countries lie above the line when g_Y is about 5.8 percent. This is more than the growth of real GDP in most countries, which suggests that velocity fell in many of them."),
        ("Paying for a deficit with new money", r"""A government cannot raise taxes, and nobody gives it a loan. So its central bank prints money for a deficit of $\sigma$ percent of GDP. The revenue from new money is called **seigniorage**. As a share of GDP it is

$$\frac{\Delta M_t}{P_t Y_t} = \frac{\bar{g}_M}{(1+\bar{g}_M)\,\bar{V}}$$

Here $\bar{V} = 12$ is the velocity of currency.

**Predict:** the deficit rises from 3 to 5 percent of GDP. Does inflation rise by two thirds too?""",
         "pm.seigniorage().change(sigma=5).plot(steps=True)",
         "It rises much more, from ⟦pm.seigniorage()['π'] : 0⟧ to ⟦pm.seigniorage(sigma=5)['π'] : 0⟧ percent a year. The curve becomes flatter, because the revenue depends on the share of new money in all money, and this share cannot become larger than 100 percent. The revenue has a ceiling of 1/12 of GDP, about 8 percent. Very high inflation begins in the budget of the government."),
        ("The real interest rate", r"""A bank pays a **nominal** interest rate $i$. What counts for a saver is the **real** rate, in goods. The Fisher equation connects them:

$$R = i - \pi$$

This is an approximation that is good for low rates. Exactly, $1 + R = (1 + i)/(1 + \pi)$, with rates as fractions.

**Predict:** the bank pays 4 percent, and inflation is 8 percent. Is the saver richer or poorer after one year?""",
         "pm.fisher().change(pi=8).plot(steps=True)",
         "Poorer. The real rate is ⟦pm.fisher(pi=8)['R']⟧ percent. The saver has 4 percent more money, but prices are 8 percent higher."),
        ("A surprise", """A borrower and a lender agreed on 4 percent, and both expected an inflation of 2 percent. Then inflation is 8 percent.

**Predict:** who gains from this surprise? How much?""",
         "pm.fisher(pi_e=2).change(pi=8).plot(steps=True)",
         "The borrower gains 6 points, and the lender loses them. The borrower pays back money that is worth less than both of them expected. Inflation that everybody expects does not have this effect, because the nominal rate already includes it."),
        ("Taxes and inflation", """The government taxes nominal interest at 25 percent.

**Predict:** the nominal rate rises one for one with inflation, so the real rate before tax stays the same. Does the real return after tax stay the same too? Move **pi** and **i** together.""",
         'pm.fisher(tau=0.25).plot("after tax")',
         "No, it falls. With i = 4 and π = 2, the return after tax is ⟦4 * 0.75 - 2⟧ percent. With i = 10 and π = 8, it is ⟦10 * 0.75 - 8 : 1⟧ percent. The tax also takes a part of the interest that only makes up for inflation."),
        ("The quantity theory for one country", """With `country=`, the data set the growth of money and of real GDP. The model then predicts inflation, and the graph compares it with actual inflation.

**Predict:** the money supply of Bolivia grew by about ⟦pm.quantity_theory(country='Bolivia')['g_M'] : 0⟧ percent a year since 1990, and real GDP by about ⟦pm.quantity_theory(country='Bolivia')['g_Y'] : 1⟧ percent. Which inflation does the quantity theory predict? Was actual inflation higher or lower?""",
         'pm.quantity_theory(country="Bolivia").plot("data")',
         "The prediction is ⟦pm.quantity_theory(country='Bolivia')['π*'] : 1⟧ percent, and actual inflation was much lower. So velocity was not constant: it fell, because people and firms held more money for each unit of GDP. After the hyperinflation of 1985, people slowly began to trust their money and their banks again. This is one possible reason, and the graph does not prove it."),
        ("The real interest rate of a country", "**Predict:** the nominal interest rate of Japan was close to zero for many years. Was the real interest rate also close to zero, or was it far below?",
         'pm.fisher(country="Japan").plot("data")',
         "It was ⟦pm.fisher(country='Japan')['i'] - pm.fisher(country='Japan')['π'] : 1⟧ percent on average, because inflation was also very low for most of the time. When prices rose quickly after 2021, the nominal rate stayed near zero, and the real rate was far below zero. This was good for borrowers and bad for lenders."),
    ],
    ("Both models are one line each:", "g_M, g_Y = 5, 3\nprint(\"Inflation:\", g_M - g_Y, \"percent\")\n\ni, pi = 4, 8\nprint(\"Real interest rate:\", i - pi, \"percent\")"),
    [
        ("**Hyperinflation.** A government prints money to pay its bills, and the money supply grows by 100 percent a year. What does the quantity theory say about inflation? Use `pm.quantity_theory(g_M=100)`.", "The rule gives 97 percent a year, so prices almost double each year. With such large numbers, the rule for growth rates is only an approximation. Exactly, inflation is ⟦100 * (2 / 1.03 - 1) : 0⟧ percent."),
        ("**Faster money.** People pay with their phones, and velocity grows by 1 percent a year. Is the same money growth more or less inflationary? Use `g_V=1`.", "More. Inflation rises by one point, from 2 to ⟦pm.quantity_theory(g_V=1)['π*']⟧ percent."),
        ("**A loan for a house.** You have a loan with a fixed nominal rate. Do you hope for more or for less inflation than expected?", "For more. Your payments stay the same in money, and they are worth less in goods. Your bank hopes for the opposite."),
        ("""**Your own country.** Run `pm.quantity_theory(country="...").plot("data")` for your country. Is actual inflation close to the prediction? In which direction did velocity move?""", "When actual inflation is lower than the prediction, velocity fell. The prediction is best over many years and for countries with fast money growth."),
    ],
    [
        "The data: World Development Indicators of the World Bank, CC BY 4.0. The growth of real GDP: International Monetary Fund, World Economic Outlook Database, October 2026. The interest rate of Japan: OECD, Economic Outlook 119 (June 2026).",
    ],
))

LESSONS.append(Lesson(
    "ch09-an-introduction-to-the-short-run",
    "Chapter 9",
    "An introduction to the short run",
    "What does a recession do to inflation and to jobs?",
    "Short-run output, the Phillips curve, and the law of Okun.",
    ["okun_law", "phillips_curve"],
    "In the long run, output follows its potential. In the short run, it can be above or below. In this notebook you connect this distance, **short-run output**, with two things that people feel: jobs and prices.",
    [
        ("Short-run output and unemployment", r"""Short-run output $\tilde{Y}_t$ is the distance between actual and potential output, in percent. The law of Okun connects it with unemployment:

$$u_t - \bar{u} = -\frac{1}{2}\,\tilde{Y}_t$$

**Predict:** the natural rate $\bar{u}$ is 5 percent, and output is 2 percent below potential. What is the unemployment rate?""",
         'mine = pm.learn.okun_law("""\n    Y_tilde = -2                 # short-run output (percent)\n    u_bar = 5                    # natural rate of unemployment\n    u = u_bar - 1/2 × Y_tilde    # unemployment rate\n""")\nmine.plot()',
         "It is ⟦pm.okun_law(Y_tilde=-2)['u']⟧ percent. Each percent of lost output adds half a point to unemployment. Firms keep some workers in a recession, so unemployment moves by less than output."),
        ("", """**Predict:** the economy goes from this recession into a boom, with output 2 percent above potential. Is unemployment zero?""",
         "pm.okun_law(Y_tilde=-2).change(Y_tilde=2).plot(steps=True)",
         "No. It is ⟦pm.okun_law(Y_tilde=2)['u']⟧ percent, one point below the natural rate. Even in a boom, people change jobs, and some of them are between two jobs."),
        ("A business cycle", """The next graph shows eight years: first a recession, then a boom. On the left you see actual and potential output, and on the right unemployment.

**Predict:** in which year is unemployment highest: when output is lowest, or when it is farthest below potential?""",
         'pm.okun_law().change(Y_tilde=-3).plot("cycle")',
         "When output is farthest below potential, in year 2. Output itself is lowest in year 1, but potential output grows every year, so the distance still becomes larger."),
        ("Growth and unemployment", """The law of Okun also has a form with growth rates. Potential output grows by 2 percent a year.

**Predict:** output does not grow at all this year. Does unemployment stay the same?""",
         'pm.okun_law().change(g=0).plot("growth")',
         "No, it rises by ⟦pm.okun_law(g=0)['change of u']⟧ point. The economy can produce 2 percent more each year. When output stays the same, some workers are not needed any more."),
        ("The United States since 1929", """Now the data. The left side shows actual and potential GDP of the United States on a ratio scale, and the right side shows short-run output.

**Predict:** which two events before 1950 have the largest numbers on the right? After 1950, how far below potential was output in the deepest year?""",
         'pm.okun_law().plot("actual and potential")',
         "The Great Depression, with output ⟦-pm.data('united states').set_index('year').short_run_output[1933] : 0⟧ percent below potential in 1933, and the Second World War, with output ⟦pm.data('united states').set_index('year').short_run_output[1944] : 0⟧ percent above potential in 1944. After 1950, the deepest year is 1982, with ⟦-pm.data('united states').set_index('year').short_run_output[1982] : 1⟧ percent below potential. These are averages of whole years, and a quarter can be deeper: in the second quarter of 2020, output was 8.8 percent below potential, but the average of 2020 is only ⟦-pm.data('united states').set_index('year').short_run_output[2020] : 1⟧ percent below potential. Nobody published potential GDP before 1949, so the dotted part is an estimate, and its first years are not reliable: 1929 was no boom of 25 percent."),
        ("", """Each point in the next graph is one year of the United States since 1960.

**Predict:** is the slope of one half a good description of these points? Move **slope** until the squared misses are as small as possible.""",
         'pm.okun_law().plot("united states")',
         "The points fall close to a line. The squared misses are smallest with a slope of about 0.63, so unemployment reacted a little more than the one half of the rule. After the Great Recession, in 2010, unemployment stayed high although output was already recovering."),
        ("The Phillips curve", r"""Now the prices. In a boom, firms raise their prices by more than usual. So short-run output **changes** inflation:

$$\pi_t = \pi_{t-1} + \bar{\nu}\,\tilde{Y}_t + \bar{o}$$

In the code, `past pi` is the inflation of last year.

**Predict:** output is at potential. Is inflation zero?""",
         'phillips = pm.learn.phillips_curve("""\n    Y_tilde = 0                    # short-run output (percent)\n    nu = 0.5                       # sensitivity of inflation\n    o = 0                          # inflation shock\n    past pi = 2                    # inflation of last year\n    pi = past pi + nu Y_tilde + o  # inflation\n""")\nphillips.plot()',
         "No. Inflation stays at 2 percent. Firms expect that prices rise as they did last year, and nothing gives them a reason to do something else."),
        ("", """**Predict:** a boom begins, and output is 2 percent above potential. Does the Phillips curve shift?""",
         "pm.phillips_curve().change(Y_tilde=2).plot(steps=True)",
         "The curve does not shift, because output is on the horizontal axis. The economy moves along it, and inflation rises from 2 to ⟦pm.phillips_curve(Y_tilde=2)['π']⟧ percent."),
        ("A boom over several years", """**Predict:** the boom lasts five years. What is inflation in year 5? Does it come back when the boom is over?""",
         'pm.phillips_curve().change(Y_tilde=2).plot("path")',
         "It rises by one point each year and reaches ⟦after(pm.phillips_curve(Y_tilde=2), 'π', 5)⟧ percent in year 5. After the boom, it stays there. To bring it down again, output has to be below potential for some time."),
        ("The Phillips curve in the data", """Each point in the next graph is one year of the United States since 1961, with its short-run output and the change of its inflation.

**Predict:** do all years lie close to a line, as with the law of Okun? Move **nu** until the squared misses are as small as possible, and find the years that stay far away.""",
         'pm.phillips_curve().plot("united states")',
         "The points rise, but they are far from any line. The squared misses are smallest with a nu of about 0.35. In 1974, after the jump of the price of oil, inflation rose by almost 5 points, although output was below potential. In 2023, inflation fell by almost 4 points, while output was above potential. Inflation shocks move the points away from the line, and this is why the equation has $\\bar{o}$."),
        ("The two laws in other countries", """The numbers of the book come from the United States. With `country=`, the function draws the points of another country, and `slope` comes from the line of least squares.

**Predict:** output falls by the same percentage in the United States and in Japan. In which country does unemployment rise more?""",
         'pm.okun_law(country="Japan").plot("data")',
         "In the United States. There, unemployment was ⟦pm.okun_law(country='United States')['slope'] : 2⟧ points higher for each percent of output below potential, and in Japan only ⟦pm.okun_law(country='Japan')['slope'] : 2⟧ points. Japanese firms often keep their workers in a recession and reduce their hours. So one half is not a law of nature. It describes one country."),
    ],
    ("The inflation of each year is the one of last year, plus the effect of the boom:", "pi, nu, output = 2, 0.5, 2\n\nfor year in range(1, 6):\n    pi = pi + nu * output\n    print(\"Year\", year, \" inflation:\", pi, \"percent\")"),
    [
        ("**The cost of lower inflation.** Inflation is 6 percent, and a government wants 2 percent. Output is 2 percent below potential each year. How many years does it take? Use `pm.phillips_curve(pi_start=6, Y_tilde=-2).plot(\"path\")`, and move **years**.", "Four years, because inflation falls by one point each year. The economy loses 8 percent of one year of output."),
        ("**Unemployment and inflation.** Combine the two laws. In which direction does inflation move when unemployment is below its natural rate?", "It rises. Unemployment below the natural rate means that output is above potential. This is the Phillips curve with unemployment on the horizontal axis."),
        ("""**Your own country.** Run `pm.okun_law(country="...").plot("data")` and `pm.phillips_curve(country="...").plot("data")`. How close are the points to the lines? When your country has no official estimate of short-run output, the function says how it was calculated.""", "In most countries, the points of the Phillips curve lie far from the line, because oil prices and other shocks move inflation too. With few years, one single crisis can decide the slope."),
    ],
    [
        "The data of other countries: OECD, Economic Outlook 119 (June 2026), and International Monetary Fund, World Economic Outlook Database, October 2026.",
    ],
))

LESSONS.append(Lesson(
    "ch11-the-is-curve",
    "Chapter 11",
    "The IS curve",
    "When the real interest rate rises, how far does output fall?",
    "The IS curve, demand shocks, the multiplier, and consumption over a life.",
    ["is_curve", "life_cycle"],
    "The IS curve is the first piece of the short-run model. In this notebook you type it, move the interest rate, and trace demand shocks. The most important skill is to tell a **movement along the curve** from a **shift of the curve**.",
    [
        ("The curve", r"""A firm compares two returns: the **marginal product of capital** $\bar{r}$ from a new machine, and the **real interest rate** $R_t$ from the bank. When the bank pays more, the firm invests less, and output falls:

$$\tilde{Y}_t = \bar{a} - \bar{b}\,(R_t - \bar{r})$$

**Predict:** the interest rate is equal to $\bar{r}$, and $\bar{a}$ is zero. What is short-run output?""",
         'mine = pm.learn.is_curve("""\n    R = 5                         # real interest rate (percent)\n    a = 0                         # aggregate demand shock\n    b = 2                         # sensitivity to the interest rate\n    r_bar = 5                     # marginal product of capital\n    Y_tilde = a - b (R - r_bar)   # short-run output (percent)\n""")\nmine.plot()',
         "It is zero: output is at its potential. Firms invest just as much as in the long run."),
        ("A change of the interest rate", """**Predict:** the interest rate rises from 5 to 6 percent. Does the curve shift? How far does output fall?""",
         "pm.is_curve().change(R=6).plot(steps=True)",
         "The curve stays where it is, and the economy moves **along** it. Output falls to ⟦pm.is_curve(R=6)['Y_tilde']⟧ percent, because each point of the interest rate takes away 2 percent of output."),
        ("A demand shock", """New software makes firms optimistic, and they want to invest more at every interest rate. The interest rate stays at 5 percent.

**Predict:** what happens to the curve this time?""",
         "pm.is_curve().change(a=2).plot(steps=True)",
         "The curve **shifts** to the right. At the same interest rate, output is ⟦pm.is_curve(a=2)['Y_tilde']⟧ percent above potential. A shift of the curve comes from everything that is not on the two axes."),
        ("", """**Predict:** people become pessimistic, and they consume less. Which value of the interest rate brings output back to potential? Move **R** in the graph, and find it.""",
         "pm.is_curve().change(a=-2).plot()",
         "An interest rate of 4 percent. The lower rate brings back in investment what is missing in consumption. This is the task of a central bank, and the next chapter shows how it works."),
        ("The multiplier", r"""When a household spends less, somebody else earns less, and then spends less too. With a marginal propensity to consume of $\bar{x}$, the first effect becomes larger:

$$\tilde{Y}_t = \frac{1}{1-\bar{x}}\,\big(\bar{a} - \bar{b}\,(R_t - \bar{r})\big)$$

**Predict:** $\bar{x}$ is one third. Without the multiplier, a rise of the interest rate to 6 percent takes away 2 percent of output. How large is the loss with it?""",
         'pm.is_curve(x=1/3).change(R=6).plot("multiplier")',
         "The loss is ⟦-pm.is_curve(x=1/3, R=6)['Y_tilde']⟧ percent. The first round takes 2 percent, the second one a third of it, and each later round is again a third of the one before."),
        ("Consumption over a life", """In the IS curve, consumption depends on potential output, and not on the output of this year. The reason is the **life-cycle model**: a household looks at the income of its whole life. This household earns 1 unit a year when it is young and old, and up to 7.5 units in the middle of its life.

**Predict:** how does its consumption change over its life?""",
         "pm.life_cycle().plot()",
         "It does not change. The household consumes ⟦pm.life_cycle()['C'] : 2⟧ units in every year, its average income. It borrows when it is young, saves from about age 30 to 63, and uses its savings in old age. So a short recession changes its income, and hardly its consumption."),
        ("Can we see the IS curve in the data?", """Each point of the next graph is one year in the United States. The horizontal axis shows short-run output, and the vertical axis shows the real interest rate.

**Predict:** the IS curve falls. Do the points also fall from the left to the right?""",
         'pm.is_curve().plot("data", country="United States")',
         "No. There is almost no pattern, and the line of least squares even rises a little. This does not say that the IS curve is wrong. A demand shock moves the whole curve, and the central bank raises its interest rate when output is high. So each point lies on another IS curve. The points show both the curve and the answer of the central bank, and one graph cannot separate them."),
    ],
    ("The curve is one line of Python. With the multiplier, a loop adds all rounds:", "R, a, b, r_bar, x = 6, 0, 2, 5, 1 / 3\nfirst = a - b * (R - r_bar)\ntotal = sum(first * x**k for k in range(50))\nprint(\"Without the multiplier:\", first, \"percent\")\nprint(\"With the multiplier:\", round(total, 2), \"percent\")"),
    [
        ("**Along or shift?** Say for each case whether the economy moves along the IS curve or the curve shifts: the government builds roads; the central bank lowers its rate; a new technology raises the marginal product of capital.", "The curve shifts, the economy moves along the curve, and the curve shifts."),
        ("**A more sensitive economy.** Set `b=4` and raise R to 6 with `pm.is_curve(b=4).change(R=6).plot()`. Is the curve flatter or steeper?", "It is flatter: the same change of the interest rate moves output twice as far, to ⟦pm.is_curve(b=4, R=6)['Y_tilde']⟧ percent."),
        ("""**Your own country.** Choose your country in the list of `pm.is_curve().plot("data")`. Do the points fall or rise? Give one reason why they do not show the IS curve.""", "One reason is the central bank: it reacts to output. Another one is a demand shock, such as a boom of exports or a crisis abroad. A third one is the choice of the years. When your country is not in the list, the data have no short-term interest rate or no short-run output for it."),
    ],
    [
        "The data: short-run output of the U.S. Congressional Budget Office, the interest rate of the Federal Reserve, and inflation from the World Development Indicators of the World Bank, CC BY 4.0. For other countries, OECD, Economic Outlook 119 (June 2026).",
    ],
))

LESSONS.append(Lesson(
    "ch12-monetary-policy-and-the-phillips-curve",
    "Chapter 12",
    "Monetary policy and the Phillips curve",
    "How can one overnight interest rate move output this year and inflation in the years after?",
    "The IS/MP diagram, stabilization policy, oil shocks, and the cost of a disinflation.",
    ["is_mp", "money_market", "mistaken_recession"],
    "The Bank of Islandia sets one interest rate, for one night. In this notebook you follow its effect: from the nominal to the real interest rate, from the real rate to output, and from output to inflation, year by year.",
    [
        ("The MP curve", r"""The central bank sets the nominal rate $i_t$. Inflation is **sticky**: it does not move at once. So the central bank also decides the real rate:

$$R_t = i_t - \pi_t \qquad\qquad \tilde{Y}_t = \bar{a} - \bar{b}\,(R_t - \bar{r})$$

The first equation is the **MP curve**, and the second one is the IS curve.

**Predict:** the nominal rate is 7 percent, and inflation is 2 percent. What is the real rate, and what is short-run output?""",
         'mine = pm.learn.is_mp("""\n    i = 7                         # nominal interest rate (percent)\n    pi = 2                        # inflation (percent)\n    a = 0                         # aggregate demand shock\n    b = 2                         # sensitivity to the interest rate\n    r_bar = 5                     # marginal product of capital\n    R = i - pi                    # the MP curve\n    Y_tilde = a - b (R - r_bar)   # the IS curve\n""")\nmine.plot()',
         "The real rate is ⟦pm.is_mp()['R']⟧ percent. It is equal to the marginal product of capital, so short-run output is zero."),
        ("A higher policy rate", """**Predict:** the central bank raises the nominal rate to 8 percent. Which of the two curves shifts?""",
         "pm.is_mp().change(i=8).plot(steps=True)",
         "The MP curve shifts up. The IS curve stays, and the economy moves along it. Output falls to ⟦pm.is_mp(i=8)['Y_tilde']⟧ percent."),
        ("Stabilization", """House prices fall, people feel poorer, and they spend less: a falls to −2. The next graph starts with this recession.

**Predict:** what should the central bank do with its rate, so that output returns to potential?""",
         "pm.is_mp(a=-2).change(i=6).plot(steps=True)",
         "It lowers the nominal rate from 7 to 6 percent. The real rate falls to ⟦pm.is_mp(a=-2, i=6)['R']⟧ percent, and output is at ⟦pm.is_mp(a=-2, i=6)['Y_tilde']⟧ again. In reality, this takes 6 to 18 months, and nobody knows the shock exactly."),
        ("From output to inflation", r"""The Phillips curve is the last part of the model. Expected inflation is the inflation of last year:

$$\pi_t = \pi_{t-1} + \bar{\nu}\,\tilde{Y}_t + \bar{o}$$

An oil shock raises $\bar{o}$ by 2 points for one year.

**Predict:** does the Phillips curve shift, or does the economy move along it?""",
         "pm.phillips_curve().change(o=2).plot(steps=True)",
         "The curve shifts up, because the price of oil is on neither axis. Inflation is ⟦pm.phillips_curve(o=2)['π']⟧ percent at the same output. People then expect this higher inflation, so it stays when the shock is over."),
        ("A disinflation", """Inflation is 10 percent, and the central bank wants 5 percent. It raises its rate, and output is 2 percent below potential for five years.

**Predict:** does inflation fall at once, or year by year? What is the total cost in output?""",
         'pm.phillips_curve(pi_start=10).change(Y_tilde=-2).plot("path")',
         "It falls by one point each year: 9, 8, 7, 6, and then ⟦after(pm.phillips_curve(pi_start=10, Y_tilde=-2), 'π', 5)⟧ percent. The economy loses 2 percent of output in each of five years, so the total is 10 percent of the output of one year."),
        ("A mistake about potential output", """Potential output grew by 3.5 percent a year. From year 0 on, it grows by only 2.5 percent, and the central bank does not know it. It sees output below the old path, and it fights one half of this "recession" with low interest rates.

**Predict:** is output above or below its true potential? What happens to inflation?""",
         "pm.mistaken_recession().plot()",
         "Output is above its true potential, by ⟦after(pm.mistaken_recession(), 'Y_tilde', 7) : 1⟧ percent in year 7, while the central bank sees it ⟦-after(pm.mistaken_recession(), 'Y_seen', 7) : 1⟧ percent below. So inflation rises every year, from 2 to ⟦after(pm.mistaken_recession(), 'π', 7) : 0⟧ percent. This is one reason for the high inflation of the 1970s. The oil shocks are another one."),
        ("Where the interest rate comes from", r"""People hold less money when the nominal interest rate is higher, because money pays no interest: $M^d = m_0 - i$. With a fixed supply of money $M^s$, the market gives the interest rate:

$$i = m_0 - M^s$$

**Predict:** the central bank wants a higher interest rate. Does it need more money, or less?""",
         "pm.money_market().change(M_s=4).plot(steps=True)",
         "Less. With a supply of 4 and not 5, the interest rate rises from 5 to ⟦pm.money_market(M_s=4)['i'] : 0⟧ percent. This is what the words **tight money** mean."),
        ("", """Most central banks choose the interest rate, and not the supply of money. Now people want to hold one more unit of money at every interest rate.

**Predict:** what does the central bank have to do so that its rate stays at 5 percent?""",
         "pm.money_market(i=5).change(m_0=11).plot(steps=True)",
         "It supplies more money, ⟦pm.money_market(i=5, m_0=11)['M_s'] : 0⟧ units and not 5. With a fixed supply, the interest rate would have risen to ⟦pm.money_market(m_0=11)['i'] : 0⟧ percent, although nothing was wrong with the economy. This is why the MP curve is flat."),
        ("The model and real years", """The next graph takes the nominal interest rate and the inflation rate of each year in the United States. The black line is the short-run output of the model with these numbers, and the blue line is short-run output in the data.

**Predict:** the model has no demand shocks here. In which years is the distance between the two lines large?""",
         'pm.is_mp(country="United States", year=2007).plot("data")',
         "In most years. For example, interest rates were low in the years after 2008, and the model without shocks predicts a boom. In the data, output was below potential, because demand had fallen during the financial crisis. The central bank had lowered its rate for this reason. So the distance between the lines shows the demand shocks that the model needs."),
    ],
    ("The whole chain fits in a small loop. The central bank holds the real rate at 6 percent for five years:", "pi, R, b, r_bar, nu = 10, 6, 2, 5, 0.5\n\nfor year in range(1, 6):\n    output = -b * (R - r_bar)        # the IS curve\n    pi = pi + nu * output            # the Phillips curve\n    print(\"Year\", year, \" output:\", output, \" inflation:\", pi, \" nominal rate:\", R + pi)"),
    [
        ("**Behind the curve.** Inflation rises to 4 percent, and the central bank leaves its nominal rate at 7 percent. Is policy tighter or looser now? Use `pm.is_mp().change(pi=4).plot(steps=True)`.", "It is looser. The real rate falls to ⟦pm.is_mp(pi=4)['R']⟧ percent, and output rises to ⟦pm.is_mp(pi=4)['Y_tilde']⟧ percent, which adds more inflation. A central bank has to raise its nominal rate by more than the rise of inflation."),
        ("**Faster or slower?** The central bank can end the inflation in two years with an output of −5 percent, or in five years with −2 percent. Compare both paths. Is the total loss different?", "The total loss is the same, 10 percent, because each point of inflation costs 1/ν = 2 percent of output. The fast way has a deeper recession, and the slow way a longer one."),
        ("""**Your own country.** Use `pm.is_mp(country="...", year=...).table()` for a year that you know well. What does the model say about short-run output? Find a demand shock `a` with `.change(a=...)` that brings the model close to the data.""", """Compare your number with the graph "data". A large negative a is a year of weak demand, such as 2009 or 2020. The numbers b and r_bar keep the values of the book, so a also holds everything that they get wrong for your country."""),
    ],
    [
        "The data: short-run output of the U.S. Congressional Budget Office, the interest rate of the Federal Reserve, and inflation from the World Development Indicators of the World Bank, CC BY 4.0. For other countries, OECD, Economic Outlook 119 (June 2026).",
    ],
))

LESSONS.append(Lesson(
    "ch13-stabilization-policy-and-the-as-ad-framework",
    "Chapter 13",
    "Stabilization policy and the AS/AD framework",
    "How does an economy find its way back after a shock?",
    "The policy rule, the AD and AS curves, and three shocks traced year by year.",
    ["as_ad", "taylor_rule"],
    "The central bank now follows a rule. This gives two curves, aggregate demand and aggregate supply, and they cross in every year. The important word is **year**: a change does not happen at once. In this notebook you trace each shock from the old steady state, through each year, to the new one.",
    [
        ("Two curves", r"""The policy rule says that the real interest rate rises when inflation is above its target:

$$R_t = \bar{r} + \bar{m}\,(\pi_t - \bar{\pi})$$

Put it into the IS curve, and you get the **AD curve**. The Phillips curve is the **AS curve**:

$$\text{AD: } \tilde{Y}_t = \bar{a} - \bar{b}\,\bar{m}\,(\pi_t - \bar{\pi}) \qquad\qquad \text{AS: } \pi_t = \pi_{t-1} + \bar{\nu}\,\tilde{Y}_t + \bar{o}$$

**Predict:** where do the two curves cross when there is no shock?""",
         'mine = pm.learn.as_ad("""\n    o = 0, a = 0                      # no shocks\n    pi_bar = 2                        # inflation target\n    m = 0.5                           # response of the central bank\n    nu = 1, b = 2, r_bar = 2\n    past pi = 2                       # inflation of last year\n    Y_tilde = a - b m (pi - pi_bar)   # the AD curve\n    pi = past pi + nu Y_tilde + o     # the AS curve\n""")\nmine.plot()',
         "They cross at an inflation of 2 percent, the target, and at a short-run output of zero. This is the **steady state**. Nothing changes from year to year."),
        ("An inflation shock", """The price of oil rises, and this adds 2 points to inflation, in year 1 only.

**Predict:** which curve shifts in year 1? And in year 2, when the shock is over: is the curve back at its old place?

**Try this:** press **Next**, and say for each year which curve moves and why.""",
         "pm.as_ad().change(o=2).plot(steps=True)",
         "The AS curve shifts up in year 1. Inflation is ⟦after(pm.as_ad(o=2), 'π', 1) : 0⟧ percent and output is ⟦after(pm.as_ad(o=2), 'Y_tilde', 1) : 0⟧ percent. This is **stagflation**: a recession with high inflation. In year 2, the shock is over, but people expect an inflation of 3 percent, so the AS curve comes only a part of the way back. Inflation is ⟦after(pm.as_ad(o=2), 'π', 2) : 1⟧ percent, then ⟦after(pm.as_ad(o=2), 'π', 3) : 2⟧ percent, and so on. The AD curve never moves."),
        ("", """The same shock as a path over the years.

**Predict:** how large is the total loss of output over all years?""",
         'pm.as_ad().change(o=2).plot("path")',
         "The losses are 1, 0.5, 0.25, and so on. Together, they come close to 2 percent of the output of one year. This is the price for bringing inflation back to the target."),
        ("A disinflation", """The target of the central bank is 4 percent, and the central bank lowers it to 2 percent.

**Predict:** which curve shifts first? Is there a recession, though nobody wanted one?""",
         "pm.as_ad(pi_bar=4).change(pi_bar=2).plot(steps=True)",
         "The AD curve shifts down in year 1, because the central bank raises the real interest rate. Output is ⟦after(pm.as_ad(pi_bar=4).change(pi_bar=2), 'Y_tilde', 1) : 0⟧ percent, and inflation is ⟦after(pm.as_ad(pi_bar=4).change(pi_bar=2), 'π', 1) : 0⟧ percent. Then the AS curve shifts down year by year, because people expect less inflation. In the new steady state, inflation is 2 percent, and output is at potential."),
        ("A target that people trust", """In the last graph, people looked only at the inflation of last year. Now they trust the central bank: when it says 2 percent, they expect 2 percent.

**Predict:** how deep is the recession this time?""",
         "pm.as_ad(pi_bar=4, credibility=1).change(pi_bar=2).plot(steps=True)",
         "There is none. Both curves shift in year 1, and inflation falls to ⟦after(pm.as_ad(pi_bar=4, credibility=1).change(pi_bar=2), 'π', 1) : 0⟧ percent at once. Move **credibility** to 0.5: now the recession in year 1 is half as deep as without any trust. So a central bank with a good reputation pays less for low inflation."),
        ("A demand shock that lasts nine years", """The rest of the world buys more from Islandia, for nine years.

**Predict:** is output above potential in all nine years? What happens in year 10, when the shock ends?""",
         "pm.as_ad(years=9).change(a=2).plot(steps=True)",
         "In year 1, output is ⟦after(pm.as_ad(years=9, a=2), 'Y_tilde', 1) : 0⟧ percent above potential. Then inflation rises each year, the central bank raises its rate, and output returns to potential with an inflation near 4 percent. In year 10, the AD curve shifts back, and output falls to about ⟦after(pm.as_ad(years=9, a=2), 'Y_tilde', 10) : 0⟧ percent. The boom has to be paid back: over all years, the gains and the losses of output add up to zero."),
        ("", """**Predict:** in the next graph, each point is one year, with output on the horizontal axis and inflation on the vertical one. In which direction does the economy go around?""",
         'pm.as_ad(years=9).change(a=2).plot("loop")',
         "Counterclockwise. First, output rises, and then inflation. After the shock, output falls below potential, and then inflation comes down."),
        ("The rule and a real central bank", r"""The central bank sets the nominal interest rate. So the rule has to add inflation, and this is equation (10):

$$i_t = \bar{r} + \pi_t + \bar{m}\,(\pi_t - \bar{\pi})$$

The full rule of John Taylor also adds a part for short-run output, $\bar{x}\,\tilde{Y}_t$.

**Predict:** the next graph shows the interest rate of the central bank of the United States beside the full rule. In which years was the rate far below the rule?""",
         'pm.taylor_rule(country="United States").plot("data")',
         "In the 1970s, when inflation was high, in the years after the crisis of 2008, when the rate could not go much below zero, and in 2021 and 2022, when inflation rose fast. In the early 1980s, the rate was far above the rule, and inflation fell. A distance is not a mistake by itself: a central bank knows more than two numbers, and it does not know the corrected data of today. Set **x** to zero to see equation (10)."),
        ("The disinflation of the 1980s", """In 1979, inflation in the United States was high, and the central bank decided to end it. The model starts with the inflation of 1978 and with a target of 2 percent. The blue loop is what happened.

**Predict:** was the recession in the data deeper or milder than in the model?""",
         'pm.as_ad(country="United States", start=1979, end=1986).plot("data")',
         "It was much deeper. Both loops end near 2 percent, but added up over the years, the loss of output was almost three times as large as in the model. The model knows only the inflation of 1978. In the data, an oil shock in 1979 raised inflation further. Move `o` and `m`: a shock and a stricter central bank bring the two loops closer to each other."),
    ],
    ("Two curves give one equation for inflation in each year. The loop below traces the oil shock:", "pi, target, m, nu, b = 2, 2, 0.5, 1, 2\nshock = {1: 2}\n\nfor year in range(1, 7):\n    o = shock.get(year, 0)\n    pi = (pi + o + nu * b * m * target) / (1 + nu * b * m)    # AS and AD together\n    output = -b * m * (pi - target)\n    print(\"Year\", year, \" inflation:\", round(pi, 3), \" output:\", round(output, 3))"),
    [
        ("**A strict central bank.** Compare m = 0.5 with m = 2 after the oil shock. Which economy has less inflation, and which one has the smaller recession? Use `pm.as_ad(m=2).change(o=2).plot(\"path\")`.", "With m = 2, inflation in year 1 is ⟦after(pm.as_ad(m=2, o=2), 'π', 1) : 1⟧ percent, and not 3. The recession is deeper in year 1, ⟦after(pm.as_ad(m=2, o=2), 'Y_tilde', 1) : 1⟧ percent, but it ends sooner. The total loss is the same."),
        ("**A good shock.** The price of oil falls, so o is −1 for one year. Predict each year, and check with `steps=True`.", "Inflation falls below the target and output rises above potential in year 1. Then both return to the steady state year by year."),
        ("**The limit of the policy rule.** Demand falls by 4 percent for one year. What does the rule say about the nominal rate? Use `pm.as_ad().change(a=-4).plot(\"interest rate\")`.", "The rule asks for a nominal rate of ⟦after(pm.as_ad(a=-4), 'i', 1) : 0⟧ percent, not far above the lower limit of zero. With a larger shock, the central bank could not follow its rule. Chapter 14 continues here."),
        ("""**Your own country.** Run `pm.taylor_rule(country="...").plot("data")`. In which years was the interest rate far below the rule? Then change `pi_bar` to the inflation target of your central bank.""", "Many central banks were far below the rule in 2021 and 2022, because inflation rose quickly. This does not mean that they made a mistake: they did not know the later numbers, and they look at more than two variables. A country with a fixed exchange rate cannot follow such a rule."),
    ],
    [
        "The data for 1979 to 1986: short-run output of the U.S. Congressional Budget Office, and consumer prices of the World Development Indicators of the World Bank, CC BY 4.0.",
    ],
))

LESSONS.append(Lesson(
    "ch14-financial-crises-and-the-short-run-model",
    "Chapter 14",
    "Financial crises and the short-run model",
    "Why can a crisis be deep even when the central bank cuts its rate to zero?",
    "Financial frictions, the zero lower bound, and the deflationary spiral.",
    ["deflationary_spiral"],
    "In a financial crisis, firms and households pay much more for a loan than the central bank asks for its money. In this notebook you add this **risk premium** to the short-run model, meet the limit of monetary policy, and see how a crisis can feed itself.",
    [
        ("Financial frictions", r"""Banks add a premium $\bar{f}$ to the rate of the central bank. Firms look at the rate that they have to pay:

$$R_t = R_t^{ff} + \bar{f}$$

The next graph starts with a housing crash: demand is 2 percent lower, and the central bank has cut its real rate to zero. Then the risk premium rises from 0 to 4 points.

**Predict:** which curve does the premium move? What happens to output?""",
         "pm.is_mp(i=2, pi=2, a=-2, b=1, r_bar=2).change(f=4).plot(steps=True)",
         "The MP curve. It shifts up by 4 points, because firms now pay the rate of the central bank plus the premium. The rate for firms rises to ⟦pm.is_mp(i=2, pi=2, a=-2, b=1, r_bar=2, f=4)['R']⟧ percent, although the central bank did not do anything. The economy moves along the IS curve, and output falls to ⟦pm.is_mp(i=2, pi=2, a=-2, b=1, r_bar=2, f=4)['Y_tilde']⟧ percent."),
        ("The zero lower bound", """The central bank wants to bring output back to potential.

**Predict:** lower **i** in the graph above as far as it goes. Is this enough?""",
         "pm.is_mp(i=2, pi=2, a=-2, b=1, r_bar=2, f=4).change(i=0).plot(steps=True)",
         "No. Cash pays zero, so nobody accepts a nominal rate far below zero. With i = 0, the real rate for firms is still ⟦pm.is_mp(i=0, pi=2, a=-2, b=1, r_bar=2, f=4)['R']⟧ percent, and output is ⟦pm.is_mp(i=0, pi=2, a=-2, b=1, r_bar=2, f=4)['Y_tilde']⟧ percent. The central bank needs a real rate of −4 percent for this, and it cannot reach it."),
        ("A crisis in the AS/AD framework", """Now year by year. Demand is lower and the risk premium is 4 points, for eight years.

**Predict:** in which direction does the AD curve shift? What happens to inflation over the years?""",
         "pm.as_ad(b=1, m=1, nu=0.5, years=8).change(a=-2, f=4).plot(steps=True)",
         "The AD curve shifts to the left. In year 1, output is ⟦after(pm.as_ad(b=1, m=1, nu=0.5, years=8, a=-2, f=4), 'Y_tilde', 1) : 1⟧ percent, and inflation falls to ⟦after(pm.as_ad(b=1, m=1, nu=0.5, years=8, a=-2, f=4), 'π', 1) : 1⟧ percent. The AS curve then shifts down each year, and prices begin to fall. This graph assumes that the central bank can follow its rule. The graph \"interest rate\" shows that it would need a rate below zero."),
        ("The deflationary spiral", r"""What happens when the nominal rate is stuck at $\bar{\imath}$? People expect the inflation of last year, so the real rate is $R_t = \bar{\imath} - \pi_{t-1}$.

Here is a simple picture of the years after 1929: demand falls by 3 percent, and the nominal rate stays at 5 percent.

**Predict:** falling inflation changes the real rate. In which direction? Does the recession end by itself?""",
         'spiral = pm.learn.deflationary_spiral("""\n    i_bar = 5                     # nominal rate, which is stuck\n    a = -3                        # aggregate demand shock\n    b = 1, nu = 0.5, r_bar = 2\n    past pi = 0                   # inflation of last year\n    R = i_bar - past pi           # real interest rate\n    Y_tilde = a - b (R - r_bar)   # the IS curve\n    pi = past pi + nu Y_tilde     # the Phillips curve\n""")\nspiral.plot()',
         "Output is ⟦after(pm.deflationary_spiral(i_bar=5, a=-3), 'Y_tilde', 1) : 0⟧, then ⟦after(pm.deflationary_spiral(i_bar=5, a=-3), 'Y_tilde', 2) : 0⟧, and then ⟦after(pm.deflationary_spiral(i_bar=5, a=-3), 'Y_tilde', 3) : 1⟧ percent. Falling prices raise the real rate, the higher rate lowers output, and lower output makes prices fall faster. The recession becomes one and a half times as deep each year."),
        ("", """**Predict:** the central bank cuts the rate to zero at once, and the government raises its purchases by 2 percent. Is the spiral over?""",
         "pm.deflationary_spiral(i_bar=5, a=-3).change(i_bar=0, a=-1).plot()",
         "Yes. Output is now ⟦pm.deflationary_spiral(i_bar=0, a=-1)['Y_tilde']⟧ percent in year 1, so inflation rises, and the real rate falls. The same mechanism now works in the other direction, so the central bank has to raise its rate again in time."),
        ("Japan: a stuck interest rate without a spiral", """The interest rate of Japan has been near zero since the end of the 1990s. The next graph gives the model the interest rate of Japan and the inflation of 1997.

**Predict:** the model has a spiral. Does it go up or down here? What happened in the data?""",
         'pm.deflationary_spiral(country="Japan", start=1998, end=2003).plot("data")',
         "In the model, it goes up. The stuck real rate is below the long-run rate of the book, so output is above potential, and inflation rises faster and faster. In the data, neither spiral happened: inflation fell a little below zero and stayed there. Two things are different in reality. Demand was weak after the crisis of the banks, so `a` was below zero. And people did not expect that the inflation of the last year simply goes on. Move `a` to about −5, and look at the first years."),
    ],
    ("The spiral is a loop in which nothing pulls the economy back:", "i_bar, a, b, nu, r_bar, pi = 5, -3, 1, 0.5, 2, 0\n\nfor year in range(1, 5):\n    R = i_bar - pi                 # people expect the inflation of last year\n    output = a - b * (R - r_bar)\n    pi = pi + nu * output\n    print(\"Year\", year, \" real rate:\", R, \" output:\", output, \" inflation:\", pi)"),
    [
        ("**The balance sheet of a bank.** A bank has assets of 100 and owes 95 to others. Its assets lose 4 percent of their value. How large is the loss of its own capital, in percent?", "Its capital falls from 5 to 1, which is a loss of 80 percent. With high leverage, a small fall of the assets is enough to make a bank fail."),
        ("**Higher expected inflation.** Start the spiral with an inflation of 4 percent: `pm.deflationary_spiral(i_bar=0, a=-3, pi_start=4).plot()`. Why does this help?", "The real rate is −4 percent, so output is ⟦pm.deflationary_spiral(i_bar=0, a=-3, pi_start=4)['Y_tilde']⟧ percent in year 1 and not below zero. This is a reason for a target above zero."),
        ("""**Your own country.** Did your country have an interest rate near zero after 2008 or in 2020? Try `pm.deflationary_spiral(country="...", start=2009, end=2014).plot("data")`. Was there a spiral?""", "In most countries, there was none. Central banks promised to keep inflation near their target, and governments spent more. When you see a message about missing data, choose another country, such as the United States."),
    ],
    [
        "The data of Japan: OECD, Economic Outlook 119 (June 2026), and consumer prices of the World Development Indicators of the World Bank, CC BY 4.0.",
    ],
))

LESSONS.append(Lesson(
    "ch15-dsge-models-the-frontier-of-business-cycle-research",
    "Chapter 15",
    "DSGE models: the frontier of business cycle research",
    "What moves employment and wages from one quarter to the next?",
    "The labor market of a DSGE model, a productivity shock, a tax, a sticky wage, and sticky prices.",
    ["dsge"],
    "Modern models of the business cycle have households and firms that plan over time, and random shocks that hit them. In this notebook you work with the heart of such a model, the labor market. The full model of the chapter also has capital accumulation and the plans of households, and this simple version leaves them out: consumption is given.",
    [
        ("The labor market of the model", r"""Firms hire people until the marginal product of labor is equal to the real wage. Households work until the wage makes up for the lost free time:

$$\text{demand: } w = \frac{2}{3}\,A\,\Big(\frac{K}{L}\Big)^{1/3} \qquad\qquad \text{supply: } w = \frac{\bar{c}\,L}{\bar{\ell}}$$

**Predict:** which of the two curves falls with employment, and why?""",
         'mine = pm.learn.dsge("""\n    A = 1                                # total factor productivity\n    rho = 0.958                          # persistence of a shock\n    K = 1, l = 0.9, c = 0.6\n    L* = (2/3 × A K^(1/3) l / c)^(3/4)   # employment\n    w* = c L* / l                        # real wage\n    Y* = A K^(1/3) L*^(2/3)              # output\n    ΔA = (rho - 1) (A - 1)               # a shock fades\n""")\nmine.plot()',
         "Labor demand falls: each additional worker has less capital, so the marginal product is lower. The two curves cross at an employment of 1 and a real wage of ⟦pm.dsge()['w*'] : 2⟧."),
        ("A negative productivity shock", """**Predict:** productivity falls by 10 percent. Which curve shifts? Does output fall by 10 percent?""",
         "pm.dsge().change(A=0.9).plot(steps=True)",
         "Labor demand shifts down, and the economy moves along the supply curve. Employment falls to ⟦pm.dsge(A=0.9)['L*'] : 2⟧, and the wage to ⟦pm.dsge(A=0.9)['w*'] : 2⟧. Output falls to ⟦pm.dsge(A=0.9)['Y*'] : 2⟧, which is more than 10 percent, because people also work less."),
        ("The impulse response", r"""A shock does not disappear in the next quarter. The share $\rho$ of it is left:

$$A_{t+1} - 1 = \rho\,(A_t - 1)$$

**Predict:** productivity is 3 percent below its steady state, and $\rho$ is 0.958. After how many quarters is half of the shock gone?""",
         'pm.dsge(A=0.97).plot("impulse response")',
         "After about 16 quarters, or four years. Such a graph is called an **impulse response**. It is the usual way to show what a DSGE model does."),
        ("A sales tax", """The government takes 10 percent of all sales.

**Predict:** does the tax change labor demand or labor supply? What does it do to output?""",
         "pm.dsge().change(tau=0.1).plot(steps=True)",
         "Labor demand shifts down, because a firm keeps only 90 percent of what a worker produces. Employment falls to ⟦pm.dsge(tau=0.1)['L*'] : 2⟧, as after a fall of productivity by 10 percent. Output falls by less, to ⟦pm.dsge(tau=0.1)['Y*'] : 2⟧, because total factor productivity is the same as before."),
        ("A sticky wage", """Many wages stand in contracts. Now the nominal wage is fixed at 0.75, and the price level rises by 5 percent, for example because of a monetary expansion.

**Predict:** what happens to the real wage, and to employment?""",
         "pm.dsge(W_bar=0.75).change(P=1.05).plot(steps=True)",
         "The real wage falls from 0.75 to ⟦0.75 / 1.05 : 2⟧. Labor is cheaper for firms, so they hire more people: employment rises from ⟦pm.dsge(W_bar=0.75)['L'] : 2⟧ to ⟦pm.dsge(W_bar=0.75, P=1.05)['L'] : 2⟧. With a flexible wage, the same expansion would change no real variable, because the nominal wage would rise by 5 percent too. So a sticky wage gives monetary policy its power."),
        ("", r"""This power does not last. In time, the contracts end, and the nominal wage catches up. The book says this in words, and the library adds a simple rule for it: in each quarter, the share $\xi_w$ of the wages stays the same, and the others change to the level that clears the market. The value 0.74 comes from the estimated model in Appendix I of the book.

$$\Delta \bar{W}_{t+1} = (1 - \xi_w)\,(P\,w^*_{t+1} - \bar{W}_t)$$

**Predict:** how long does the monetary expansion raise employment?""",
         'pm.dsge(W_bar=0.75).change(P=1.05).plot("impulse response")',
         "Compare the solid lines with the dashed ones, the same economy without the expansion. In quarter 0, employment is higher by ⟦pm.dsge(W_bar=0.75, P=1.05)['L'] - pm.dsge(W_bar=0.75)['L'] : 2⟧. After two years, most of the difference is gone, and in the long run money is neutral again. The solid and the dashed lines both rise, because a wage of 0.75 was too high from the beginning."),
        ("Sticky prices", r"""Now the wage is flexible, and firms do not change their prices. They produce what their customers want to buy, $Y^d$, and the production function says how many workers this needs:

$$L = \Big(\frac{Y^d}{A\,K^{1/3}}\Big)^{3/2}$$

The wage is not in this equation, so labor demand is an upright line.

**Predict:** a monetary expansion raises the output demanded by 15 percent. What happens to employment, and what happens to the real wage?""",
         "pm.dsge(Y_d=1).change(Y_d=1.15).plot(steps=True)",
         "Both rise: employment from 1 to ⟦pm.dsge(Y_d=1.15)['L'] : 2⟧, and the real wage from ⟦pm.dsge(Y_d=1)['w'] : 2⟧ to ⟦pm.dsge(Y_d=1.15)['w'] : 2⟧, because firms have to pay more to get more workers. With a sticky wage, the real wage fell. In real booms, employment and real wages often rise together."),
        ("Productivity and output in the data", """The idea of the model is that shocks to productivity move output. The next graph shows both for the United States, as distances from their trends.

**Predict:** which of the two lines moves more? Do they move together?""",
         'pm.dsge(country="United States", year=2009).plot("data")',
         "Output moves about twice as much as productivity, and in most years they move in the same direction. In the model, this happens because people also work less when productivity is low. But the graph does not show that productivity moves output. This productivity is what is left of GDP after capital, hours, and the education of the workers. When firms have few customers, they use less of their machines and of the time of their workers, and measured productivity falls too."),
    ],
    ("The equilibrium is a short formula, and the shock is a loop:", "K, l, c, rho = 1, 0.9, 0.6, 0.958\nA = 0.97\n\nfor quarter in range(0, 21):\n    if quarter % 5 == 0:\n        L = (2 / 3 * A * K ** (1 / 3) * l / c) ** (3 / 4)\n        print(\"Quarter\", quarter, \" employment:\", round(L, 4), \" output:\", round(A * K ** (1 / 3) * L ** (2 / 3), 4))\n    A = 1 + rho * (A - 1)"),
    [
        ("**A lasting shock.** Compare rho = 0.958 with rho = 0.5. Which economy is back in its steady state first? Use `pm.dsge(A=0.97, rho=0.5).plot(\"impulse response\")`.", "The one with rho = 0.5. Half of the shock is gone after one quarter."),
        ("**A sticky wage in a recession.** Productivity falls to 0.95 while the nominal wage stays at 0.75. Is employment lower than with a flexible wage? Use `pm.dsge(W_bar=0.75).change(A=0.95).plot()`.", "Yes. Employment is ⟦pm.dsge(W_bar=0.75, A=0.95)['L'] : 2⟧, and with a flexible wage it is ⟦pm.dsge(A=0.95)['L*'] : 2⟧. It was ⟦pm.dsge(W_bar=0.75)['L'] : 2⟧ before the recession, because a wage of 0.75 is above the market-clearing wage. So the recession lowers employment by ⟦100 * (1 - pm.dsge(W_bar=0.75, A=0.95)['L'] / pm.dsge(W_bar=0.75)['L']) : 0⟧ percent with the sticky wage, and by only ⟦100 * (1 - pm.dsge(A=0.95)['L*']) : 0⟧ percent with a flexible one. The wage cannot fall, so firms employ fewer people."),
        ("""**Your own country.** Run `pm.dsge(country="...", year=2009).plot("data")`. In which years did productivity and output fall together? Look for a reason that is not technology.""", "A financial crisis, a war, a drought, or a pandemic are such reasons. The data have productivity for about 120 countries."),
    ],
    [
        """The data: Penn World Table 11.0 (R. C. Feenstra, R. Inklaar, and M. P. Timmer, "The Next Generation of the Penn World Table", American Economic Review 105, 2015), CC BY 4.0. The trends come from the filter of Hodrick and Prescott.""",
    ],
))

LESSONS.append(Lesson(
    "ch16-consumption",
    "Chapter 16",
    "Consumption",
    "Why does a household not simply spend what it earns today?",
    "The budget constraint, the Euler equation, consumption smoothing, and borrowing constraints.",
    ["consumption"],
    "Two people earn the same today. One of them is a student of medicine, and the other one will retire next year. They will not consume the same. In this notebook you use a model with two periods, today and the future, to see how a household spreads its wealth over time.",
    [
        ("Total wealth", r"""A household earns $y_{today}$ and $y_{future}$, and it has financial wealth $f_{today}$. In present value, all of this is its **total wealth**:

$$\bar{X} = f_{today} + y_{today} + \frac{y_{future}}{1+R}$$

The utility of the household is $\ln(c_{today}) + \beta\,\ln(c_{future})$. The solution is

$$c_{today} = \frac{\bar{X}}{1+\beta} \qquad\qquad \frac{c_{future}}{c_{today}} = \beta\,(1+R)$$

The second equation is the **Euler equation**.

**Predict:** the household earns 1 today and 5 in the future. Does it consume 1 today?""",
         'mine = pm.learn.consumption("""\n    y_today = 1, y_future = 5       # labor income\n    f_today = 0                     # financial wealth\n    R = 0.05                        # real interest rate\n    beta = 1                        # weight of the future\n    X = f_today + y_today + y_future / (1 + R)   # total wealth\n    c_today = X / (1 + beta)        # consumption today\n    c_future = beta (1 + R) c_today # the Euler equation\n""")\nmine.plot()',
         "No. Its total wealth is ⟦pm.consumption()['X'] : 2⟧, and it consumes ⟦pm.consumption()['c_today'] : 2⟧ today. For this, it borrows ⟦-pm.consumption()['f_future'] : 2⟧. It **smooths its consumption**: the two periods are almost the same, though the incomes are very different."),
        ("More income today", """**Predict:** the household gets one more unit of income today. Does it consume all of it today?""",
         "pm.consumption().change(y_today=2).plot(steps=True)",
         "No. Consumption today rises by only one half, from ⟦pm.consumption()['c_today'] : 2⟧ to ⟦pm.consumption(y_today=2)['c_today'] : 2⟧. The rest goes to the future. So the marginal propensity to consume is one half here. With more periods, it would be even smaller. This is the **permanent income hypothesis**."),
        ("A higher interest rate", """**Predict:** the interest rate rises to 50 percent. This is a loan over many years. The household is a borrower. Does it consume more or less today?""",
         "pm.consumption().change(R=0.5).plot(steps=True)",
         "Less. The future income is worth less today, so total wealth falls to ⟦pm.consumption(R=0.5)['X'] : 2⟧, and consumption today falls to ⟦pm.consumption(R=0.5)['c_today'] : 2⟧. The budget line turns around the point where the household neither borrows nor saves."),
        ("A household that cannot borrow", """Banks do not lend to everybody. Now the household cannot borrow at all.

**Predict:** what does it consume today? Is it worse off?""",
         "pm.consumption().change(b_max=0).plot(steps=True)",
         "It consumes ⟦pm.consumption(b_max=0)['c_today']⟧ today, just its income, and ⟦pm.consumption(b_max=0)['c_future']⟧ in the future. It would like to have more today, so it is worse off."),
        ("", """**Predict:** the household that cannot borrow gets one more unit of income today, for example from the government. How much of it does it consume?""",
         "pm.consumption(b_max=0).change(y_today=2).plot(steps=True)",
         "All of it: consumption today rises from ⟦pm.consumption(b_max=0)['c_today']⟧ to ⟦pm.consumption(b_max=0, y_today=2)['c_today']⟧. For this household, the marginal propensity to consume is one. So a payment to people who cannot borrow has a much larger effect on spending than a payment to people who can."),
        ("Income growth and saving in the data", """The model says something that data can show: a household that expects fast growth of its income borrows from its future, so it saves less. Each point of the next graph is a country.

**Predict:** do the households of countries with fast growth save less?""",
         'pm.consumption(country="Japan").plot("data")',
         "No, the points do not fall. The one country with very fast growth, China, has a very high saving rate. Without China, there is almost no pattern. A country is not one household: its saving also depends on the ages of its people, on pensions, and on risk. And growth can depend on saving, so the direction is not clear. The model is about one household, and this graph is not a test of it."),
    ],
    ("The whole model is a few lines:", "y_today, y_future, f_today, R, beta = 1, 5, 0, 0.05, 1\nX = f_today + y_today + y_future / (1 + R)\nc_today = X / (1 + beta)\nc_future = (1 + R) * (f_today + y_today - c_today) + y_future\nprint(\"Today:\", round(c_today, 3), \" Future:\", round(c_future, 3))\nprint(\"Euler equation holds:\", round(c_future / c_today, 4) == round(beta * (1 + R), 4))"),
    [
        ("**A lottery ticket.** The household wins 2 today, so `f_today` is 2. How much of it does the household consume today?", "One half, which is 1. It does not matter whether the money is labor income or financial wealth."),
        ("**An impatient household.** Set beta to 0.5. What happens to consumption in both periods? Use `pm.consumption().change(beta=0.5).plot(steps=True)`.", "It consumes ⟦pm.consumption(beta=0.5)['c_today'] : 2⟧ today and ⟦pm.consumption(beta=0.5)['c_future'] : 2⟧ in the future. It borrows even more."),
        ("**A temporary tax cut.** The government lowers taxes by 1 today and raises them by 1 + R in the future. What happens to consumption?", "Nothing, because total wealth is the same. The household saves the tax cut to pay the future tax. This is **Ricardian equivalence**, and it fails for a household that cannot borrow."),
        ("""**Your own country.** Run `pm.consumption(country="...").sources()`. How large is the income of the future in the model? Would a young household in your country save or borrow?""", "When `y_future` is above 1, income is expected to grow, and the household of the model borrows. With beta = 1, it consumes half of its total wealth today. In reality, many households cannot borrow, as in the section above."),
    ],
    [
        """The data: OECD, National Accounts at a Glance, for the saving rates of households, and the Penn World Table 11.0 (R. C. Feenstra, R. Inklaar, and M. P. Timmer, "The Next Generation of the Penn World Table", American Economic Review 105, 2015), CC BY 4.0.""",
    ],
))

LESSONS.append(Lesson(
    "ch17-investment",
    "Chapter 17",
    "Investment",
    "How much capital does a firm want to own, and what is a share of a firm worth?",
    "The arbitrage equation, the user cost of capital, taxes, Tobin's q, and the price of a share.",
    ["investment", "stock_price"],
    "A firm can put its money in the bank, or it can buy a machine. In this notebook you use this one comparison again and again: it gives desired capital, the effect of taxes, and the price of a share.",
    [
        ("The arbitrage equation", r"""A machine and a bank account must give the same return, or else everybody would choose the better one. So the marginal product of capital has to pay for the interest and for depreciation, minus any gain in the price of the machine:

$$MPK = R + \bar{d} - \frac{\Delta p_k}{p_k}$$

The right side is the **user cost of capital**.

**Predict:** the interest rate is 2 percent, and depreciation is 8 percent. How much does the last machine have to earn?""",
         'mine = pm.learn.investment("""\n    R = 0.02                    # real interest rate\n    d = 0.08                    # depreciation rate\n    gpk = 0                     # growth of the price of capital\n    A = 0.3, L = 1\n    uc = R + d - gpk            # user cost of capital\n    K* = L (A / (3 uc))^(3/2)   # desired capital\n""")\nmine.plot()',
         "It has to earn ⟦100 * pm.investment()['uc']⟧ percent of its price each year. The firm adds capital until the marginal product has fallen to this number. With these numbers, desired capital is ⟦pm.investment()['K*']⟧."),
        ("A higher interest rate", """**Predict:** the interest rate rises from 2 to 4 percent. Which line shifts, and does the firm want more or less capital?""",
         "pm.investment().change(R=0.04).plot(steps=True)",
         "The user cost shifts up to ⟦100 * pm.investment(R=0.04)['uc']⟧ percent. The firm moves along the curve to a smaller capital stock, ⟦pm.investment(R=0.04)['K*'] : 2⟧. This is the reason why the IS curve of Chapter 11 falls."),
        ("A tax on profits", r"""With a corporate income tax $\bar{\tau}$, the firm keeps only a part of what the machine earns. So the machine has to earn more:

$$MPK\,(1 - \bar{\tau}) = R + \bar{d} - \frac{\Delta p_k}{p_k}$$

**Predict:** the tax rate is 35 percent. What happens to desired capital?""",
         "pm.investment().change(tau=0.35).plot(steps=True)",
         "The user cost rises to ⟦100 * pm.investment(tau=0.35)['uc'] : 1⟧ percent, and desired capital falls to ⟦pm.investment(tau=0.35)['K*'] : 2⟧. A high tax rate is not enough to say how much firms really pay, because most countries let them subtract a part of their investment."),
        ("The investment rate", """**Predict:** the same tax also lowers the share of output that the economy invests in the long run. From 33 percent to which number?""",
         'pm.investment().plot("investment rate")',
         "To ⟦100 * pm.investment(tau=0.35)['investment rate'] : 0⟧ percent. In the Solow model of Chapter 5, a lower investment rate means a lower steady state. So a tax on capital makes a country poorer in the long run."),
        ("The price of a share", r"""A share is also an investment. It pays a dividend, and its price can grow. The same arbitrage equation gives

$$p_s = \frac{\text{dividend}}{R - g}$$

**Predict:** the dividend is 3, and the interest rate is 5 percent. What is the price when the dividend never grows? And when it grows by 2 percent a year?""",
         "pm.stock_price().change(g=0.02).plot(steps=True)",
         "The price is ⟦pm.stock_price()['p_s']⟧ without growth, and ⟦pm.stock_price(g=0.02)['p_s']⟧ with a growth of 2 percent. Investors pay today for dividends that come many years later."),
        ("Tobin's q", """Compare the value of a firm with the price of its capital. This ratio is **Tobin's q**. The firm in the next graph has only half of its desired capital.

**Predict:** is its q above or below one? Should it invest?""",
         'pm.investment().change(K=0.5).plot("tobin q")',
         "It is ⟦pm.investment(K=0.5)['q'] : 1⟧, far above one. A machine is worth more inside the firm than it costs, so the firm invests. When it has all the capital that it wants, q is one. The book writes q without a tax. The library takes the tax into account, q = ((1 − τ) MPK − d) / R, so q is one at the desired capital with a tax too: try `pm.investment(tau=0.1).plot(\"tobin q\")`."),
        ("The user cost of a real country", """The next graph calculates the user cost for each year, with the interest rate, the inflation, and the tax rate of the United States. The blue line is investment in percent of GDP.

**Predict:** does investment fall in the years in which the user cost rises?""",
         'pm.investment(country="United States").plot("data")',
         "Not clearly. The two lines even move a little in the same direction. This does not show that the interest rate has no effect. In good years, firms want more machines, and the central bank raises its rate, so both rise together. To see the effect of the user cost alone, one would need a change that has nothing to do with the state of the economy."),
        ("Share prices and growth", """In the model, the price of a share grows as fast as its dividend.

**Predict:** real GDP of Japan has grown slowly since 1990. Did real share prices follow it closely?""",
         'pm.stock_price(country="Japan").plot("data")',
         "Only over the whole period, and not at all in between. Prices fell by more than half after 1990, and they came back to the level of 1990 only in 2024. A small change in the expected growth of dividends or in the interest rate moves the price a lot, because the price is the dividend divided by their difference."),
    ],
    ("Both formulas in plain Python:", "R, d, A, L = 0.02, 0.08, 0.3, 1\nuser_cost = R + d\nprint(\"Desired capital:\", round(L * (A / (3 * user_cost)) ** 1.5, 2))\n\ndividend, R, g = 3, 0.05, 0.02\nprice = sum(dividend * (1 + g) ** t / (1 + R) ** (t + 1) for t in range(2000))\nprint(\"Present value of all dividends:\", round(price, 1), \" Formula:\", dividend / (R - g))"),
    [
        ("**A house.** A house costs 200,000. The interest rate is 5 percent, repairs cost 2 percent a year, and the price of the house grows by 3 percent a year. What is a fair rent?", "The user cost is 5 + 2 − 3 = 4 percent, so the fair rent is 8,000 a year."),
        ("**News about interest rates.** The interest rate rises from 5 to 6 percent, and the dividend grows by 2 percent. How large is the fall of the price of a share? Use `pm.stock_price(g=0.02).change(R=0.06).plot()`.", "It falls from 100 to ⟦pm.stock_price(g=0.02, R=0.06)['p_s']⟧, which is 25 percent. Shares of firms with much growth react strongly to the interest rate."),
        ("""**Your own country.** Run `pm.investment(country="...").plot("data")`. In which year was the user cost highest: because of the interest rate, or because of low inflation?""", "Look at `.sources()` and at the numbers of the year. A high nominal rate with high inflation can still be a low real rate. In the United States, the user cost was lowest in 2021 and 2022, when prices rose much faster than the interest rate."),
    ],
    [
        "The data: OECD, Economic Outlook 119 (June 2026), for the interest rate. OECD, Corporate Tax Statistics. World Development Indicators of the World Bank, CC BY 4.0, for investment and the deflator. OECD, Main Economic Indicators, for share prices.",
    ],
))

LESSONS.append(Lesson(
    "ch18-the-government-and-the-macroeconomy",
    "Chapter 18",
    "The government and the macroeconomy",
    "When can a government carry its debt forever?",
    "The debt-GDP ratio, primary deficits, and the race between interest and growth.",
    ["government_debt"],
    "A government can have a deficit every year and still be fine, and another one can have a small deficit and end in a crisis. In this notebook you type one equation for the debt-GDP ratio, and it explains the difference.",
    [
        ("The debt-GDP ratio", r"""The debt grows with its interest and with the **primary deficit**, the deficit without interest payments. GDP grows too. So the ratio $b_t$ of debt to GDP changes by

$$\Delta b_{t+1} = \frac{i - \bar{g}}{1 + \bar{g}}\,b_t + \bar{d}$$

**Predict:** the debt is 99.5 percent of GDP, and the primary deficit is 2 percent. The interest rate is 3 percent, and nominal GDP grows by 4 percent. Does the ratio rise forever?""",
         'mine = pm.learn.government_debt("""\n    b0 = 99.5                          # debt-GDP ratio in year 0 (percent)\n    i = 0.03                           # nominal interest rate\n    g = 0.04                           # growth rate of nominal GDP\n    d = 2                              # primary deficit (percent of GDP)\n    Δb = (i - g) / (1 + g) × b + d     # change of the ratio\n    b* = (1 + g) d / (g - i)           # steady state\n""")\nmine.plot()',
         "It rises, but not forever. It converges to ⟦pm.government_debt()['b*'] : 0⟧ percent of GDP. At this ratio, growth takes away each year just as much as the interest and the primary deficit add."),
        ("When the interest rate is above growth", """Investors become nervous, and the interest rate rises to 5 percent. Growth and the deficit stay the same.

**Predict:** is there still a steady state to which the ratio converges?""",
         "pm.government_debt().change(i=0.05).plot(steps=True)",
         "No. After 60 years, the ratio is ⟦after(pm.government_debt(i=0.05), 'b', 60) : 0⟧ percent of GDP, and not ⟦after(pm.government_debt(), 'b', 60) : 0⟧ percent, and it rises faster every year. The **ratio** now grows by itself, even without a primary deficit: the debt grows by 5 percent a year with its interest, and GDP by only 4 percent."),
        ("The primary surplus", r"""To hold the ratio where it is, the government needs a primary surplus of

$$\text{surplus} = \frac{i - \bar{g}}{1 + \bar{g}}\,b_t$$

**Predict:** with $i = 0.05$ and $\bar{g} = 0.04$, how large does it have to be, in percent of GDP? Is it more or less than 2 percent?""",
         "pm.government_debt(i=0.05).table()",
         "It has to be ⟦pm.government_debt(i=0.05)['stabilizing'] : 2⟧ percent of GDP. This is not a large number. But the government has a deficit of 2 percent now, so it would have to change its budget by about 3 percent of GDP. The table has no number for the steady state, because the ratio does not converge when i is above g."),
        ("Stable or unstable?", """The next graph shows the change of the ratio for every ratio. Above the horizontal axis, the ratio rises, and below it, the ratio falls.

**Predict:** move **i** from 0.03 to 0.05. How does the slope of the line change, and what does this mean?""",
         'pm.government_debt().plot("dynamics")',
         "With i below g, the line falls. To the left of the steady state, the ratio rises, and to the right of it, the ratio falls, so the economy converges. With i above g, the line rises. Here it is above zero at every ratio, so the ratio rises without end. With a primary surplus, the line can cross zero, but the ratio moves away from this point: the steady state is unstable."),
        ("Austerity", """The government stops its primary deficit: d is zero. The interest rate is 3 percent again.

**Predict:** how fast does the ratio fall?""",
         "pm.government_debt().change(d=0).plot(steps=True)",
         "Slowly. After 60 years, it is still ⟦after(pm.government_debt(d=0), 'b', 60) : 0⟧ percent of GDP. Growth takes away about 1 percent of the debt each year. A fast fall needs a surplus or much more growth."),
        ("The debt of Japan", """With `country=`, the data set the debt at the start, the interest rate, the growth of nominal GDP, and the primary deficit. The black line puts the numbers of each year into the budget constraint.

**Predict:** interest rates in Japan were very low. Why did the debt-GDP ratio still rise so much?""",
         'japan = pm.government_debt(country="Japan")\njapan.plot("data")',
         "The primary deficit was ⟦pm.government_debt(country='Japan')['d'] : 1⟧ percent of GDP on average, and there was a deficit in every year. And nominal GDP grew by only ⟦100 * pm.government_debt(country='Japan')['g'] : 1⟧ percent a year, so growth did not make the old debt much smaller. The budget constraint comes close to the data. What is left are changes that are not in it, such as assets that the government bought or sold."),
        ("Where do the numbers come from?", "**Predict:** the interest rate in this table is lower than the one that you read in the news. Why?",
         'japan.sources()',
         "It is the average interest on the whole debt, after the interest that the government receives. New bonds pay another rate than old ones. This is the right number for the budget constraint, because the government pays interest on all of its debt."),
    ],
    ("The loop of the debt-GDP ratio:", "b, i, g, d = 99.5, 0.03, 0.04, 2\n\nfor year in range(60):\n    b = b * (1 + i) / (1 + g) + d\n\nprint(\"Debt after 60 years:\", round(b, 1), \"percent of GDP\")\nprint(\"Steady state:\", round((1 + 0.04) * d / (g - i), 1), \"percent of GDP\")"),
    [
        ("**Growth or austerity?** Start with i = 0.03. Compare a growth rate of 5 percent with a deficit of 1 percent. Which one gives the lower steady state?", "They are almost the same: ⟦pm.government_debt(g=0.05)['b*'] : 0⟧ percent with more growth, and ⟦pm.government_debt(d=1)['b*'] : 0⟧ percent with a smaller deficit."),
        ("**Japan.** The debt is about 250 percent of GDP, the interest rate is 1 percent, and GDP grows by 1 percent. What happens to the ratio with a deficit of 3 percent? Use `pm.government_debt(b0=250, i=0.01, g=0.01, d=3).plot()`.", "It rises by 3 points each year. When the interest rate is equal to growth, the old debt does not matter, and each new deficit adds to the ratio."),
        ("""**Your own country.** Run `pm.government_debt(country="...").plot("data")` and then `.sources()`. Was the interest rate above or below the growth of GDP? What does this mean for a government with a primary deficit?""", "When growth is above the interest rate, the ratio can stay stable with a small primary deficit. When it is below, the government needs a primary surplus. High inflation raises the growth of nominal GDP, so it makes old debt in the money of the country smaller. Debt in foreign money does not become smaller in this way."),
    ],
    [
        "Source: International Monetary Fund, World Economic Outlook Database, October 2026. The deflator of GDP: World Development Indicators of the World Bank, CC BY 4.0.",
    ],
))

LESSONS.append(Lesson(
    "ch19-international-trade",
    "Chapter 19",
    "International trade",
    "Why do countries trade, and what does a trade deficit mean?",
    "Comparative advantage in a world with two countries, and the foreign debt behind a trade deficit.",
    ["trade", "saving_and_investment", "foreign_debt"],
    "The North is better at making apples, and it is also better at making computers. Why should it buy anything from the South? In this notebook you calculate the answer. Then you ask what it means when a country buys more than it sells.",
    [
        ("Two countries, two goods, and labor alone", """One worker in the North makes 160 apples or 16 computers. One worker in the South makes 100 apples or 2 computers.

Without trade, the price of a computer is the number of apples that a worker gives up for it.

**Predict:** what is this price in each country? Which country is relatively better at making apples?""",
         'mine = pm.learn.trade("""\n    x_n = 160, z_n = 16, L_n = 100      # North: apples, computers, workers\n    x_s = 100, z_s = 2,  L_s = 400      # South: apples, computers, workers\n    p_n = x_n / z_n                     # price of a computer in the North\n    p_s = x_s / z_s                     # price of a computer in the South\n    p = max(p_n, min(p_s, L_s x_s / (L_n z_n)))   # price with trade\n    w_n = max(x_n, p z_n)               # wage in the North, in apples\n    w_s = max(x_s, p z_s)               # wage in the South, in apples\n""")\nmine.steps()',
         "A computer costs ⟦pm.trade()['p_n']⟧ apples in the North and ⟦pm.trade()['p_s']⟧ in the South. The South gives up fewer computers for each apple, so it has the **comparative advantage** in apples, though the North makes more apples per worker."),
        ("What trade does", """With trade, each country makes the good in which it has the comparative advantage. Each person spends half of the income on each good.

**Predict:** who can consume more than before, the North, the South, or both?""",
         "pm.trade().plot()",
         "Both. A person in the North consumes 200 apples and 8 computers with trade, and 80 apples and 8 computers without it. A person in the South consumes 50 apples and 2 computers, and before it was 50 apples and 1 computer. For the welfare of a person in the North, trade is as good as ⟦pm.trade()['gain_n'] : 0⟧ percent more of both goods without trade, and in the South, it is as good as ⟦pm.trade()['gain_s'] : 0⟧ percent more."),
        ("A larger South", """The number of workers in the South grows from 400 to 600.

**Predict:** more apples come to the world market. What happens to the price of a computer? Does the North gain or lose?""",
         "pm.trade().change(L_s=600).plot(steps=True)",
         "The price rises from ⟦pm.trade()['p']⟧ to ⟦pm.trade(L_s=600)['p'] : 1⟧ apples. The North sells computers, so its wage rises to ⟦pm.trade(L_s=600)['w_n'] : 0⟧ apples, and it gains more from trade. People in the South can now buy fewer computers with their apples, so they gain less than before."),
        ("The price with trade", """**Predict:** can the price with trade be higher than 50 or lower than 10 apples? Move **L_s** in the next graph.""",
         'pm.trade().plot("price")',
         "No. At a price above 50, the South would make its own computers, and at a price below 10, the North would make its own apples. So the price always lies between the two prices without trade."),
        ("Saving and investment", r"""Now the balance of trade. What a country saves and does not invest at home goes abroad:

$$NX = S - I \qquad\text{with}\qquad S = \underbrace{(Y - T - C)}_{\text{private saving}} + \underbrace{(T - G)}_{\text{government saving}}$$

**Predict:** the government buys 5 more, and taxes, consumption, and investment stay the same. What happens to net exports?""",
         "pm.saving_and_investment().change(G=20).plot(steps=True)",
         "They fall by 5, from ⟦pm.saving_and_investment()['NX'] : 0⟧ to ⟦pm.saving_and_investment(G=20)['NX'] : 0⟧. The government deficit and the trade deficit rise together, and so they are called **twin deficits**. This is an account, and not a law of behavior: when households save more at the same time, net exports fall by less."),
        ("", """**Predict:** the next graph shows Japan. Has it saved more or less than it invested since the year 2000?""",
         'pm.saving_and_investment(country="Japan").plot("data")',
         "More, in every year. So Japan lends to the rest of the world, although its government had a deficit in all these years. Its households and firms saved enough for both."),
        ("A trade deficit", r"""A country with a trade deficit borrows. How large does its foreign debt become? Net foreign assets $f_t$, as a share of GDP, change by

$$\Delta f_{t+1} = \frac{\bar{r} - \bar{g}}{1 + \bar{g}}\,f_t + \overline{nx}$$

**Predict:** the country has a trade deficit of 3 percent of GDP every year. Does its foreign debt grow without an end?""",
         'debt = pm.learn.foreign_debt("""\n    f0 = 0                             # net foreign assets (share of GDP)\n    nx = -0.03                         # trade balance (share of GDP)\n    g = 0.04                           # growth rate of nominal GDP\n    r = 0                              # return on foreign assets\n    Δf = (r - g) / (1 + g) × f + nx    # change of net foreign assets\n    f* = (1 + g) nx / (g - r)          # steady state\n""")\ndebt.plot()',
         "No. It converges to ⟦-100 * pm.foreign_debt()['f*'] : 0⟧ percent of GDP, because GDP grows too. This is the same mathematics as for government debt."),
        ("", """**Predict:** foreign lenders now ask for a return of 5 percent, which is more than the growth of GDP. What happens?""",
         "pm.foreign_debt().change(r=0.05).plot(steps=True)",
         "The foreign debt grows faster every year. The country cannot have a trade deficit forever: at some time it needs surpluses. In present value, the trade deficits of today are paid with the surpluses of the future."),
        ("The foreign debt of the United States", """The United States had a trade deficit in every year since 2000. The next graph shows its net foreign assets, and the line that one would expect from the current accounts alone.

**Predict:** is the debt in the data larger or smaller than the sum of the deficits?""",
         'pm.foreign_debt(country="United States").plot("data")',
         "In 2024, it is larger. Until about 2018, it was the other way around: the foreign assets of Americans gained more in value than the assets that foreigners hold in the United States. After 2010, American share prices rose fast, and foreigners own many of these shares. So net foreign assets change with prices too, and not only with trade."),
    ],
    ("The equilibrium in plain Python:", "x_n, z_n, L_n = 160, 16, 100\nx_s, z_s, L_s = 100, 2, 400\n\np = L_s * x_s / (L_n * z_n)                    # both spend half of their income on each good\np = max(x_n / z_n, min(x_s / z_s, p))          # the price lies between the two old prices\nprint(\"Price of a computer:\", p, \"apples\")\nprint(\"North:\", p * z_n / 2, \"apples and\", z_n / 2, \"computers per person\")\nprint(\"South:\", x_s / 2, \"apples and\", x_s / 2 / p, \"computers per person\")"),
    [
        ("**The same ratios.** Give the South 80 apples and 8 computers per worker. Is there still a gain from trade? Use `pm.trade(x_s=80, z_s=8).table()`.", "No. The price of a computer is 10 apples in both countries, so nobody has a comparative advantage. The North is richer, but trade does not help."),
        ("**Wages.** With trade, are the wages in both countries the same?", "No. The wage is ⟦pm.trade()['w_n']⟧ apples in the North and ⟦pm.trade()['w_s']⟧ in the South. Workers in the North are more productive. If the workers could move, many of them would go to the North."),
        ("""**Your own country.** Run `pm.trade().plot("data", country="...")` and `pm.saving_and_investment(country="...").plot("data")`. Does your country lend to the world or borrow from it? Is saving or investment the reason for the change over the years?""", "A country with a current account above zero lends to the world. The difference between saving and investment is the same number, but it does not say which of the two is the cause. Small countries often trade much more in percent of GDP than large ones."),
    ],
    [
        "Source: International Monetary Fund, World Economic Outlook Database, October 2026. Exports, imports, and net exports: World Development Indicators of the World Bank, CC BY 4.0. The net foreign assets of the United States: U.S. Bureau of Economic Analysis.",
    ],
))

LESSONS.append(Lesson(
    "ch20-exchange-rates-and-international-finance",
    "Chapter 20",
    "Exchange rates and international finance",
    "What sets the price of a currency, and what does it do to output at home?",
    "The exchange rate in the long run and in the short run, a fixed exchange rate, and the short-run model of an open economy.",
    ["exchange_rate", "purchasing_power", "currency_peg", "open_economy"],
    "Islandia and Mainland have their own currencies. In this notebook you find out what decides the exchange rate over many years and over some weeks. Then you put net exports into the short-run model and trace what happens at home when the interest rate abroad rises.",
    [
        ("The exchange rate in the long run", r"""The exchange rate $E_t$ is the foreign money that one unit of the own currency buys. When $E$ rises, the own currency **appreciates**.

A good should cost the same in both countries when we count in one currency. This is the **law of one price**. For a whole basket of goods, it is called **purchasing power parity**:

$$E_t\,P_t = P_t^w \qquad\text{so}\qquad \bar{E} = \frac{P^w}{P}$$

**Predict:** the basket costs 100 at home and 92 abroad. What is the exchange rate?""",
         'mine = pm.learn.exchange_rate("""\n    P = 100, P_w = 92                   # price levels at home and abroad\n    i = 0.05, i_w = 0.05                # interest rates at home and abroad\n    n = 1                               # years with these rates\n    E_bar = P_w / P                     # exchange rate in the long run\n    E = E_bar ((1 + i) / (1 + i_w))^n   # exchange rate today\n""")\nmine.steps()',
         "It is ⟦pm.exchange_rate()['E_bar']⟧. One unit of the own currency buys 0.92 units of the foreign one."),
        ("Inflation and the exchange rate", """**Predict:** inflation at home is 4 percent a year, and abroad it is 2 percent. What happens to the own currency over 25 years?""",
         'pm.exchange_rate().change(pi=0.04).plot("long run")',
         "It loses about 2 percent of its value each year. After 25 years, it is worth ⟦100 * (1 - (1.02 / 1.04)**25) : 0⟧ percent less than in the beginning. In the long run, the exchange rate follows the price levels. This is purchasing power parity in growth rates."),
        ("Prices in real countries", r"""The **real exchange rate** compares the two prices in one currency: $RER_t = E_t P_t / P_t^w$. With purchasing power parity, it is one.

**Predict:** a basket costs 100 dollars in the United States. What does the same basket cost in Bolivia, in dollars: more than 100, about 100, or less?""",
         'pm.purchasing_power(country="Bolivia").plot()',
         "Much less: ⟦pm.purchasing_power(country='Bolivia', year=2023)['P_f'] : 0⟧ dollars in 2023. Many goods and services of the basket never cross a border, such as haircuts and rents, so nothing pulls their prices together."),
        ("", """**Predict:** each point of the next graph is a country. Are prices higher or lower in rich countries?""",
         'pm.purchasing_power(country="Bolivia").plot("data")',
         "Higher, on average. One explanation is productivity: a rich country makes traded goods with little work, so its wages are high, also for services. But the graph shows only a pattern, and many countries are far from the line."),
        ("The exchange rate in the short run", r"""Prices are sticky, so in the short run something else decides. Investors compare a bond at home with a bond abroad. Both give the same return when

$$1 + i_t = (1 + i^w)\,\frac{E_t}{E^e_{t+1}}$$

This is **uncovered interest parity**. The central bank at home raises its interest rate from 5 to 6 percent, for five years.

**Predict:** does the own currency become stronger or weaker? When is the change largest?""",
         'pm.exchange_rate(n=5).change(i=0.06).plot("path", steps=False)',
         "It becomes stronger at once, from 0.92 to ⟦pm.exchange_rate(n=5, i=0.06)['E'] : 3⟧. Everybody wants the currency that pays more. After that, it loses value year by year, until it is back at 0.92. This expected loss takes away the additional interest, so both currencies give the same return in every year."),
        ("A fixed exchange rate", r"""The central bank can promise that the exchange rate never changes. Investors who trust this **peg** want the same interest in both countries. When they expect a fall of the currency, the interest rate has to pay for it. This is uncovered interest parity again, with $E_{fix}$ in the place of $E_t$:

$$1 + i_t = (1 + i^w)\,\frac{E_{fix}}{E^e_{t+1}}$$

**Predict:** the interest rate abroad is 5 percent, and investors begin to expect a fall of 10 percent. Which interest rate defends the peg?""",
         "pm.currency_peg().change(fall=0.1).plot(steps=True)",
         "It has to rise from 5 to ⟦100 * pm.currency_peg(fall=0.1)['i'] : 1⟧ percent, also in a recession. If the central bank does not pay so much, investors take its foreign reserves, and at the end the peg breaks. This is the **policy trilemma**: a country can have only two of three things, a fixed exchange rate, free flows of capital, and its own monetary policy."),
        ("Net exports in the IS curve", r"""A stronger currency makes the goods of Islandia expensive abroad, and net exports fall. So the interest rate now works in two ways, through investment and through net exports:

$$\tilde{Y}_t = \bar{a} - \bar{b}_i\,(R_t - \bar{r}) + \bar{b}_{nx}\,(\bar{R}^w - R_t)$$

**Predict:** is the IS curve of an open economy flatter or steeper than the one of a closed economy?""",
         'pm.open_economy().plot("is curve")',
         "It is flatter. The same rise of the interest rate lowers output by more, because investment and net exports both fall."),
        ("A higher interest rate abroad", """The central bank of Mainland raises its real rate from 5 to 7 percent, for nine years. The central bank at home follows its own rule.

**Predict:** is this good or bad for output at home in year 1? And in year 10, when it ends?""",
         "pm.open_economy().change(R_w=7).plot(steps=True)",
         "In year 1, the own currency becomes weaker, net exports rise, and output is ⟦after(pm.open_economy(R_w=7), 'Y_tilde', 1) : 0⟧ percent above potential. Then inflation rises year by year, the central bank at home raises its rate too, and output returns to potential. When the rate abroad falls again in year 10, output at home is ⟦after(pm.open_economy(R_w=7), 'Y_tilde', 10) : 1⟧ percent. A decision abroad has moved the economy at home for many years."),
        ("", """**Predict:** the next graph shows net exports in each year. Are they above zero during all nine years?""",
         'pm.open_economy().change(R_w=7).plot("net exports")',
         "They are highest in year 1, and then they fall a little, because the interest rate at home rises too. They stay above zero as long as the rate abroad is higher. After year 9, they are below zero for some time."),
        ("The exchange rate of Japan and the two inflation rates", """Prices rose more slowly in Japan than in the United States. In the long run, the currency of the country with less inflation should gain value.

**Predict:** did one yen buy more or fewer US dollars in 2023 than in 2000?""",
         'pm.exchange_rate(country="Japan").plot("data")',
         "Fewer. The model expects a gain of value. Until 2012, the yen did gain value, but after that it lost more than it had gained. So the real exchange rate changed: Japan became cheap for Americans. One possible reason for the last years is the interest rate, which rose in the United States and stayed near zero in Japan. The law of one price needs a very long time, and many goods and services are never traded."),
        ("A real peg", """From 2012 to 2023, one US dollar cost 6.91 bolivianos in every year at the official exchange rate.

**Predict:** with a fixed exchange rate and free flows of money, the interest rates of the two countries should be equal. Are they?""",
         'pm.currency_peg(country="Bolivia", start=2012).plot("data")',
         "No. The rate in Bolivia was higher in most years. In the model, investors then expect that the currency will lose value one day. But in the data, other reasons are possible too: Bolivia is not fully open to flows of money, and a loan there has other risks. The gap alone does not say which reason is right."),
    ],
    ("The two rules for the exchange rate:", "P, P_w = 100, 92\nE_bar = P_w / P\nprint(\"Long run:\", E_bar)\n\ni, i_w, years = 0.06, 0.05, 5\nE = E_bar * ((1 + i) / (1 + i_w)) ** years\nprint(\"Today:\", round(E, 4))\n\nfor year in range(1, years + 1):\n    E = E * (1 + i_w) / (1 + i)\n    print(\"Year\", year, \" exchange rate:\", round(E, 4))"),
    [
        ("**A strong currency.** The exchange rate is 1.10, and the law of one price says 0.92. In which country is the basket cheaper?", "Abroad. The own currency buys more there than at home. The real exchange rate is 1.10 / 0.92 = 1.2, so goods at home cost 20 percent more."),
        ("**The policy trilemma.** A country wants a fixed exchange rate and free flows of capital. What happens to its own interest rate?", "It has to be equal to the one abroad. A country can have two of three things: a stable exchange rate, its own monetary policy, and free flows of capital."),
        ("**A closed economy.** Set b_nx to zero with `pm.open_economy(b_nx=0).change(R_w=7).plot()`. What does the interest rate abroad do now?", "Nothing. It works only through net exports."),
        ("""**Your own country.** Run `pm.exchange_rate(country="...").plot("data")` and `pm.purchasing_power(country="...").plot()`. Did your currency follow the difference in inflation? Is your country cheap or expensive compared with the United States?""", "Look first at the direction of the exchange rate: in this book, it is the foreign money for one unit of own money. In countries with high inflation, the exchange rate usually follows prices closely. In countries with low inflation, the real exchange rate moves a lot from year to year."),
    ],
    [
        "The interest rates: OECD, Economic Outlook 119 (June 2026), the Federal Reserve, and Banco Central de Bolivia, through the International Monetary Fund.",
    ],
))

LESSONS.append(Lesson(
    "appD-growth-and-development-accounting",
    "Appendix D",
    "Growth and development accounting",
    "How much of growth, and of the gap between countries, comes from productivity?",
    "The Solow residual, the growth of real countries since 1970, and the gap to the United States.",
    ["growth_accounting", "development_accounting"],
    "Why did an economy grow, and why is another one poor? Accounting cannot give the last reason, but it can say where to look: at capital, at workers, or at productivity. In this notebook you do both calculations, first with simple numbers and then with real countries.",
    [
        ("Growth accounting", r"""Take the production function $Y = A\,K^{\alpha}L^{1-\alpha}$, and write it in growth rates:

$$g_Y = g_A + \alpha\,g_K + (1-\alpha)\,g_L$$

We can measure output, capital, and labor. The growth of productivity is what is left. It is the **Solow residual**.

**Predict:** output and capital grow by 3 percent, labor grows by 1.5 percent, and α is one third. How fast does productivity grow?""",
         'mine = pm.learn.growth_accounting("""\n    g_Y = 3, g_K = 3, g_L = 1.5               # growth rates (percent)\n    alpha = 1/3                               # share of capital in income\n    g_A = g_Y - alpha g_K - (1 - alpha) g_L   # growth of productivity\n""")\nmine.plot()',
         "By ⟦pm.growth_accounting()['g_A']⟧ percent. Capital contributes 1 point, labor contributes 1 point, and productivity the last one."),
        ("", """**Predict:** capital grows by 6 percent, and output still grows by 3 percent. What does this say about productivity?""",
         "pm.growth_accounting().change(g_K=6).plot(steps=True)",
         "Productivity does not grow at all. The economy invested more and has nothing more to show for it."),
        ("One country", """Now real numbers: the averages of China from 1990 to 2023.

**Predict:** output grew by almost 9 percent a year. Did this come only from the many new factories?""",
         'pm.growth_accounting(country="China").plot()',
         "No. The contribution of capital is about ⟦pm.growth_accounting(country='China')['from capital'] : 1⟧ points, and productivity gives ⟦pm.growth_accounting(country='China')['g_A'] : 1⟧ points, more than half of the growth. The number of workers grew very little."),
        ("Decade by decade", """**Predict:** the next graph shows South Korea in each decade. In which decade did productivity give the most? **Try this:** choose your own country in the list.""",
         'pm.growth_accounting().plot("countries", country="South Korea")',
         "In the 1970s and 1980s. Growth became slower in each decade, as in an economy that comes closer to its steady state."),
        ("Development accounting", r"""The second question compares countries in one year. Output per worker, relative to the United States, has three parts:

$$\frac{y}{y_{US}} = \underbrace{\Big(\frac{K/Y}{(K/Y)_{US}}\Big)^{\frac{\alpha}{1-\alpha}}}_{\text{capital}} \times \underbrace{\frac{h}{h_{US}}}_{\text{human capital}} \times \underbrace{\Big(\frac{A}{A_{US}}\Big)^{\frac{1}{1-\alpha}}}_{\text{productivity}}$$

The part of productivity has the exponent $1/(1-\alpha)$, and it is not $A$ itself. Higher productivity also brings more capital, and this effect is counted here.

**Predict:** workers in Mexico produce about 29 percent of the output of workers in the United States. Is this because Mexico has too little capital?""",
         'pm.development_accounting(country="Mexico").plot()',
         "No. Mexico has even more capital for each unit of output than the United States. Its human capital is about three quarters of the American one, and the part of productivity is about one third. So productivity explains most of the gap: ⟦100 * pm.development_accounting(country='Mexico')['share_TFP'] : 0⟧ percent by the measure of the book, and ⟦100 * pm.development_accounting(country='Mexico')['log_TFP'] : 0⟧ percent when the gap is measured in logs. The measure of the book is for parts below one, and here the part of capital is above one. (Productivity $A$ itself is about ⟦100 * pm.development_accounting(country='Mexico')['TFP'] ** 0.67 : 0⟧ percent of the American one.)"),
        ("All countries", """**Predict:** each point is a country. On the dotted line, productivity explains the whole gap. Are the poorest countries on the line?""",
         'pm.development_accounting().plot("countries", country="Bolivia")',
         "Almost all of them are above it. Their human capital is only about half of the American one, so productivity does not explain everything. Capital is not the reason: compared with its output, the typical poor country has about as much capital as the United States. Productivity explains the largest part. This leads to the next question, and accounting cannot answer it: why is productivity so different?"),
    ],
    ("The residual is one line:", "g_Y, g_K, g_L, alpha = 3, 3, 1.5, 1 / 3\nprint(\"Growth of productivity:\", round(g_Y - alpha * g_K - (1 - alpha) * g_L, 2), \"percent\")\n\ntable = pm.data(\"accounting\")\nmexico = table[table.country == \"Mexico\"].set_index(\"year\")\ngrowth = 100 * mexico[[\"gdp\", \"capital\", \"workers\"]].pct_change().loc[1990:2023].mean()\nprint(growth.round(2))"),
    [
        ("**Your own country.** Use `pm.growth_accounting(country=\"...\").plot()` with your country. Which part was the largest?", "There is no single answer. If productivity is below zero, output grew by less than the inputs, for example because of a crisis."),
        ("**Hours and schooling.** Workers can work more hours, and they can have more schooling. Compare `labor=\"persons\"`, `labor=\"hours\"`, and `labor=\"quality\"` for South Korea. What happens to productivity?", "With hours, the contribution of labor falls from ⟦pm.growth_accounting(country='South Korea')['from labor'] : 2⟧ to ⟦pm.growth_accounting(country='South Korea', labor='hours')['from labor'] : 2⟧ points, because each person works fewer hours than before. So more is left for productivity: ⟦pm.growth_accounting(country='South Korea', labor='hours')['g_A'] : 1⟧ points, and not ⟦pm.growth_accounting(country='South Korea')['g_A'] : 1⟧. With schooling, the contribution of labor rises again, to ⟦pm.growth_accounting(country='South Korea', labor='quality')['from labor'] : 1⟧ points, and productivity gives ⟦pm.growth_accounting(country='South Korea', labor='quality')['g_A'] : 1⟧ points. The residual depends on how well we measure the inputs."),
        ("**An older gap.** Compare your country in 1990 and in 2023 with `pm.development_accounting(country=\"...\", year=1990).table()`.", "Look first at y, and then at the three parts. A country can catch up through capital, through schooling, or through productivity."),
    ],
    ["The data: Penn World Table 11.0 (R. C. Feenstra, R. Inklaar, and M. P. Timmer, \"The Next Generation of the Penn World Table\", American Economic Review 105, 2015), CC BY 4.0."],
))

LESSONS.append(Lesson(
    "appE-growth-and-convergence-across-countries",
    "Appendix E",
    "Growth and convergence across countries",
    "Do poor countries catch up, and how fast?",
    "The speed of convergence, the half-life, and the growth of 84 countries since 1960.",
    ["convergence"],
    "The Solow model says that an economy below its steady state grows faster. In this notebook you calculate how fast, and then you ask 84 countries whether it is true.",
    [
        ("The speed of convergence", r"""The gap to the steady state is measured in logs, $\ln \hat{y}^* - \ln \hat{y}$. Near its steady state, an economy closes the same share of this gap every year:

$$\beta = (1-\alpha)\,(\bar{n} + \bar{g} + \bar{d})$$

**Predict:** with a share of capital of one third, is it closer to 1, 5, or 20 percent a year?""",
         'mine = pm.learn.convergence("""\n    alpha = 1/3                       # share of capital in income\n    n = 0.01, g = 0.02, d = 0.05      # population, technology, depreciation\n    beta = (1 - alpha) (n + g + d)    # speed of convergence\n    half_life = ln(2) / beta          # years until half of the log gap is gone\n""")\nmine.steps()',
         "It is ⟦100 * pm.convergence()['β'] : 1⟧ percent a year, so half of the log gap is gone after ⟦pm.convergence()['half_life'] : 0⟧ years."),
        ("The way to the steady state", """The economy in the next graph has three quarters of the output of its steady state.

**Predict:** the solid line is the exact path, and the dotted line is the approximation. Which one is faster?""",
         "pm.convergence().plot()",
         "The exact path. Half of the log gap is gone after ⟦pm.convergence()['exact_half_life'] : 1⟧ years, and not after 13. Far below the steady state, capital is scarce and very productive, so the economy grows faster than the approximation says."),
        ("A larger share of capital", """Studies that control for the steady state of each country find a speed near 2 percent a year, much slower than in our model. This is **conditional convergence**: a country grows faster when it is far below its own steady state.

**Predict:** which share of capital gives this speed? Move the point in the next graph.""",
         'pm.convergence().plot("speed")',
         "A share of 0.75. This is far above the share of machines and buildings in income, which is one third. It is less strange when capital also includes human capital. Appendix F follows this idea."),
        ("", """**Predict:** with this larger share, how many years does it take until half of the log gap is gone?""",
         "pm.convergence().change(alpha=0.75).plot(steps=True)",
         "It takes ⟦pm.convergence(alpha=0.75)['half_life'] : 0⟧ years near the steady state, and not ⟦pm.convergence()['half_life'] : 0⟧. Weak diminishing returns mean slow convergence."),
        ("Do poor countries grow faster?", """Each point is one of 84 countries. The horizontal axis shows GDP per person in the first year, and the vertical axis shows growth until 2019. The line is a regression without any controls, so it tests **absolute convergence**: do poorer countries grow faster, whatever their steady states are?

**Predict:** did poorer countries grow faster since 1960? **Try this:** press **Play**, and stop at 2000.""",
         'pm.convergence().plot("countries", country="Bolivia")',
         "Since 1960, these data do not show it: the line is almost flat, and its slope is not statistically different from zero. Since 2000, poorer countries grew faster on average: the line falls, and the slope is significant. But the speed is only 0.36 percent a year, far below the 2 percent of conditional convergence. The model does not say that all countries converge to the same income. Each one converges to its **own** steady state."),
        ("Do average incomes move closer together?", r"""Poor countries can grow faster and incomes can still move apart, because each country also has its own good and bad years. We measure the spread between countries with the variance of log GDP per person. Each country counts once, and inequality inside a country is not part of this number.

**Predict:** did the spread become smaller since 1960? And since 2000? **Try this:** press **Play**, and stop at 2000.""",
         'pm.convergence().plot("dispersion")',
         "Since 1960, it became much larger: the variance almost doubled, from 0.92 to 1.76. Since 2000, it fell a little, from 1.89 to 1.76. Is this fall clear? Both years have the same 84 countries, so a paired test compares them (the test of Pitman and Morgan). Its p value is 0.21, so the fall is not statistically clear. From 2006, the year with the highest variance, p is 0.035. But this year was chosen after a look at the data, and this makes a fall look clearer than it is. The book makes the same test in Section E.9, with the same warning. Without new shocks, the variance would have fallen to 1.65, but the shocks in each country added 0.11. So faster growth of poor countries is necessary for a smaller spread, and it is not sufficient."),
        ("The speed of a real country", """The speed of convergence depends on the growth of the population. With `country=`, the data set this number.

**Predict:** the population of Japan hardly grew after 1990, and the one of Bolivia grew by about ⟦100 * pm.convergence(country='Bolivia')['n'] : 1⟧ percent a year. Which country comes closer to its steady state faster?""",
         'japan = pm.convergence(country="Japan")\nbolivia = pm.convergence(country="Bolivia")\njapan.compare(bolivia)',
         "Bolivia: ⟦100 * pm.convergence(country='Bolivia')['β'] : 1⟧ percent of the gap closes each year, and in Japan ⟦100 * pm.convergence(country='Japan')['β'] : 1⟧ percent. With fast population growth, capital per person falls quickly when a country has too much of it. But its steady state is also lower. So fast convergence does not mean a high income."),
    ],
    ("The regression in plain Python. The slope gives the speed of convergence:", "import numpy as np\n\ntable = pm.data(\"catching up\").pivot(index=\"country\", columns=\"year\", values=\"gdp_per_person\")\n\nfor start in (1960, 2000):\n    years = 2019 - start\n    growth = np.log(table[2019] / table[start]) / years\n    slope, constant = np.polyfit(np.log(table[start]), growth, 1)\n    print(start, \" slope:\", round(slope, 5), \" speed:\", round(-100 * np.log(1 + slope * years) / years, 2), \"percent a year\")"),
    [
        ("**A country that starts above its steady state.** Use `pm.convergence(start=1.3).plot()`. Does it grow?", "Output per effective worker falls back to its steady state. Output per person can still grow, because technology grows."),
        ("**No population growth.** Set n to zero. Is convergence faster or slower?", "Slower. The speed falls from ⟦100 * pm.convergence()['β'] : 1⟧ to ⟦100 * pm.convergence(n=0)['β'] : 1⟧ percent a year."),
        ("""**Your own country.** Find your country with `pm.convergence().plot("countries", country="...")`. Did it grow faster or more slowly than its income in 1960 suggests? Press **Play** for later starting years.""", "A point above the line grew faster than the typical country with the same income. The sample leaves out oil producers and small countries. When your country is not in it, the library says why."),
    ],
    ["The data: Penn World Table 10.0 (R. C. Feenstra, R. Inklaar, and M. P. Timmer, \"The Next Generation of the Penn World Table\", American Economic Review 105, 2015), CC BY 4.0.", "The method: R. J. Barro and X. Sala-i-Martin, \"Convergence\", Journal of Political Economy 100, 1992.",
        """The growth of the population: Penn World Table 11.0 (R. C. Feenstra, R. Inklaar, and M. P. Timmer, "The Next Generation of the Penn World Table", American Economic Review 105, 2015), CC BY 4.0.""",
    ],
))

LESSONS.append(Lesson(
    "appF-augmented-solow-growth-model",
    "Appendix F",
    "The augmented Solow growth model",
    "Does human capital explain the income gap between countries?",
    "The model of Mankiw, Romer, and Weil: machines and people in one Solow model.",
    ["augmented_solow"],
    "The Solow model gives the right directions, but its effects are too small, and its convergence is too fast. In this notebook you add one thing, human capital, and both problems become smaller.",
    [
        ("Two kinds of capital", r"""The economy invests a share $\bar{s}_K$ of output in machines and a share $\bar{s}_H$ in people. All variables are per effective worker:

$$\hat{y} = \hat{k}^{\alpha}\,\hat{h}^{\beta} \qquad \Delta \hat{k} = \bar{s}_K\,\hat{y} - (\bar{n}+\bar{g}+\bar{d})\,\hat{k} \qquad \Delta \hat{h} = \bar{s}_H\,\hat{y} - (\bar{n}+\bar{g}+\bar{d})\,\hat{h}$$

**Predict:** the economy starts with half of its long-run capital. Does it take 10, 50, or more than 100 years to come close to the steady state?""",
         'mine = pm.learn.augmented_solow("""\n    s_K = 0.2, s_H = 0.1              # investment rates\n    n = 0.01, g = 0.02, d = 0.03\n    alpha = 1/3, beta = 1/3           # shares of physical and human capital\n    k0 = 10, h0 = 5                   # capital in year 0\n    y = k^alpha h^beta                # output per effective worker\n    Δk = s_K y - (n + g + d) k        # physical capital\n    Δh = s_H y - (n + g + d) h        # human capital\n""")\nmine.plot()',
         "More than 100 years. Near the steady state, only about 2 percent of the gap closes each year."),
        ("A rise in the investment rate", """The economy is in its steady state. Then the investment rate in machines rises from 20 to 30 percent.

**Predict:** in the Solow model without human capital, output would rise by 22 percent in the long run. Is it more or less here?""",
         "pm.augmented_solow().change(s_K=0.3).plot(steps=True)",
         "It is more: ⟦100 * (pm.augmented_solow(s_K=0.3)['y*'] / pm.augmented_solow()['y*'] - 1) : 0⟧ percent. More machines raise output, and a part of this output becomes human capital, which raises output again."),
        ("", """The next graph shows the steady state for every investment rate, in both models.

**Predict:** which curve is steeper?""",
         'pm.augmented_solow().change(s_K=0.3).plot("investment rate")',
         "The one with human capital. One percent more investment raises output by 1 percent, and not by only 0.5 percent. So differences in investment explain a larger part of the differences between countries."),
        ("More investment in people", """**Predict:** the investment rate in human capital rises from 10 to 15 percent. Does physical capital change too?""",
         "pm.augmented_solow().change(s_H=0.15).plot(steps=True)",
         "Yes. Output rises, and the same share of a larger output is invested in machines. In the new steady state, physical capital is ⟦pm.augmented_solow(s_H=0.15)['k*'] : 1⟧, and not ⟦pm.augmented_solow()['k*'] : 1⟧."),
        ("The speed of convergence", r"""With two kinds of capital, the speed is

$$\lambda = (1 - \alpha - \beta)\,(\bar{n}+\bar{g}+\bar{d})$$

**Predict:** is convergence faster or slower than without human capital?""",
         'pm.augmented_solow().plot("speed")',
         "Slower: ⟦100 * pm.augmented_solow()['λ'] : 0⟧ percent a year, and not ⟦100 * pm.augmented_solow()['λ_S'] : 0⟧. The half-life of the log gap is ⟦pm.augmented_solow()['half_life'] : 0⟧ years. This is close to the usual estimate of conditional convergence, 2 percent a year."),
        ("Does human capital help to explain incomes?", """Each point of the next graph is a country. The horizontal axis shows what the model predicts from investment, population growth, and schooling. The vertical axis shows the income in the data.

**Predict:** move beta to zero, so that human capital leaves the model. Do the points come closer to the dotted line, or do they move away from it?""",
         'pm.augmented_solow(country="Bolivia").plot("data")',
         "They move away. With schooling, the model describes a larger part of the differences between countries. But most poor countries are still below the line. For Bolivia, the model predicts more than half of the American income, and the data show ⟦100 * pm.production(country='Bolivia')['Y*'] : 0⟧ percent. So productivity still matters. And this is a correlation: rich countries can also afford more schools."),
    ],
    ("The loop now has two stocks:", "s_K, s_H, n, g, d, a, b = 0.2, 0.1, 0.01, 0.02, 0.03, 1 / 3, 1 / 3\nk, h = 10, 5\n\nfor year in range(150):\n    y = k**a * h**b\n    k, h = k + s_K * y - (n + g + d) * k, h + s_H * y - (n + g + d) * h\n\nprint(\"Output after 150 years:\", round(k**a * h**b, 2))\nprint(\"Steady state:\", round(pm.augmented_solow()[\"y*\"], 2))"),
    [
        ("**Population growth.** It rises from 1 to 2 percent. Is the effect on output larger than in the Solow model without human capital? Use `pm.augmented_solow().change(n=0.02).plot()`.", "Yes. Both kinds of capital have to be spread over more people. Output falls by ⟦100 * (1 - pm.augmented_solow(n=0.02)['y*'] / pm.augmented_solow()['y*']) : 0⟧ percent. Without human capital, it would fall by 7 percent."),
        ("**Back to Solow.** Set beta to zero. Which model do you get?", "The Solow model with population growth and technology. The two curves of the graph \"speed\" are then the same."),
        ("""**Your own country.** Run `pm.augmented_solow(country="...").plot("data")` and `.sources()`. How far is your country from the dotted line? Then use `.change(s_H=...)` with the value of South Korea. How much would the steady state change?""", "The distance from the line is what productivity has to explain. The change of `s_H` is a what-if of the model. It does not say how a country gets more students into its schools, or how good these schools are."),
    ],
    ["The model: N. G. Mankiw, D. Romer, and D. N. Weil, \"A Contribution to the Empirics of Economic Growth\", Quarterly Journal of Economics 107, 1992.",
        """The data: Penn World Table 11.0 (R. C. Feenstra, R. Inklaar, and M. P. Timmer, "The Next Generation of the Penn World Table", American Economic Review 105, 2015), CC BY 4.0. Schooling: World Development Indicators of the World Bank, CC BY 4.0.""",
    ],
))

LESSONS.append(Lesson(
    "appG-growth-and-institutions",
    "Appendix G",
    "Growth and institutions",
    "Do better institutions make a country richer, and by how much?",
    "A simple regression, its two mistakes, and an instrument that finds the true effect.",
    ["institutions"],
    "Rich countries have better laws and safer property. Does this make them rich, or can rich countries simply pay for better laws? In this notebook you work with 64 imaginary islands. You know the true effect, because you chose it, so you can see which method finds it.",
    [
        ("The true effect", r"""Institutions raise productivity, with the effect $\bar{\phi}$, and investment, with the effect $\bar{\psi}$. In the steady state of the Solow model, the effect on log income is

$$\beta = \frac{3}{2}\,\bar{\phi} + \frac{1}{2}\,\bar{\psi}$$

**Predict:** both effects are 0.5. How much richer is an island with one more point of institutions?""",
         'mine = pm.learn.institutions("""\n    phi = 0.5, psi = 0.5          # effects on productivity and investment\n    confound = 0.5                # effect of the omitted factor\n    noise = 1                     # error of measurement\n    strength = 0.6                # effect of the old fevers\n    beta = 3/2 phi + 1/2 psi      # the true effect\n    Var_R = strength^2 + confound^2 + 0.64\n    OLS = (beta Var_R + 0.5 confound) / (Var_R + noise^2)   # the simple regression\n""")\nmine.steps()',
         "The effect on log income is 1, so income is multiplied by about 2.7."),
        ("The simple regression", """The next graph shows the islands. The blue line has the true slope, and the orange line is the simple regression.

**Predict:** does the regression find the true effect?""",
         "pm.institutions().plot()",
         "No. Its slope is ⟦pm.institutions()['OLS'] : 2⟧, and the true one is 1. Two mistakes are at work, and they go in opposite directions."),
        ("Error of measurement", """Nobody can measure institutions exactly. In the next graph, this error goes away.

**Predict:** is the slope right now?""",
         "pm.institutions().change(noise=0).plot(steps=True)",
         "No. It is ⟦pm.institutions(noise=0)['OLS'] : 2⟧, which is too large. The error of measurement made the line flatter. Without it, only the other mistake is left."),
        ("An omitted factor", """Some islands have fertile soil. Farmers stayed there for good and made laws about their land, so fertile soil helps institutions. It also raises income directly, because harvests are larger. The regression does not see the soil. (The book uses a healthy climate as its example. Here it is the soil, because a healthy climate has fewer fevers, and the fevers are the instrument of the next section.)

**Predict:** now this factor goes away too. What is the slope?""",
         "pm.institutions(noise=0).change(confound=0).plot(steps=True)",
         "It is ⟦pm.institutions(noise=0, confound=0)['OLS'] : 0⟧, the true effect. Before, the regression gave the credit of the soil to the institutions. In real data, we cannot simply switch off these two mistakes. There is also a third one, **reverse causality**: rich countries can pay for better courts, so income also changes institutions. This makes the slope too large as well. These islands do not have it."),
        ("An instrument", """Hundreds of years ago, deadly fevers decided where settlers stayed and which laws they made. On these islands, the fevers of that time have no other effect on income today, and they are not related to the omitted factor or to the error of measurement. So they are an **instrument**.

**Predict:** the left graph shows what the fevers did to institutions, and the right one shows what they did to income. How do you get the effect of institutions from the two slopes?""",
         'pm.institutions().plot("instrument")',
         "Divide the second slope by the first one: ⟦pm.institutions()['ρ'] : 1⟧ divided by ⟦pm.institutions()['π'] : 1⟧ is ⟦pm.institutions()['IV'] : 0⟧, the true effect. Move **noise** and **confound**: the answer stays the same."),
        ("", """**Predict:** the instrument has only a weak effect on institutions: strength is 0.1. Look at the first stage. Would you trust the ratio of the two slopes?""",
         'pm.institutions().change(strength=0.1).plot("instrument")',
         "Be careful. In this graph, the ratio is still right, because the islands were built without any correlation between the fevers and the other factors. In real data, there is always a little, and a weak instrument makes a small mistake very large. With 64 random islands and this strength, 95 percent of the estimates lie between about −8 and 10. The F statistic of the first stage is typically about 0.6, and a common rule asks for more than 10."),
        ("Luck", """Until now, chance played no role on these islands. In real data, it does. The next graph has 1,000 archipelagos, each with 64 random islands. Each archipelago gives one estimate with each method.

**Predict:** which of the two methods gives estimates that stand close together? And which one is right in the middle?""",
         'pm.institutions().plot("samples")',
         "The simple regression is more precise, but around a wrong number: its middle estimate is about 0.67, and the true effect is 1. The estimates with the instrument are spread more widely, and their middle is right. Move **strength** to 0.15. Then many estimates with the instrument are far away, and even their middle is too low."),
    ],
    ("The same estimates from random islands. With only 64 of them, each sample gives other numbers, and the estimate with the instrument moves a lot:", "import numpy as np\n\nrng = np.random.default_rng(1)\nfever, soil, own, luck, error = rng.normal(size=(5, 64))\ntrue = 5 - 0.6 * fever + 0.5 * soil + 0.8 * own\nincome = 2 + true + 0.5 * soil + 0.5 * luck\nmeasured = true + error\n\nprint(\"Simple regression:\", round(np.cov(measured, income)[0, 1] / np.var(measured, ddof=1), 2))\nprint(\"With the instrument:\", round(np.cov(fever, income)[0, 1] / np.cov(fever, measured)[0, 1], 2))"),
    [
        ("**Many samples.** Change the number in `default_rng(1)` and run the cell again, ten times. Which of the two estimates moves more from sample to sample?", "The one with the instrument. It is close to the truth in the middle of many samples, but it is less precise. This is the price for the correct answer."),
        ("**A bad instrument.** Suppose that the fevers of the past also make people ill today, and this lowers income. Is the estimate with the instrument still right?", "No. The instrument would then have a second way to income, and the estimate would give all of it to institutions."),
    ],
    ["The study behind this appendix: D. Acemoglu, S. Johnson, and J. A. Robinson, \"The Colonial Origins of Comparative Development\", American Economic Review 91, 2001. The islands and their numbers are imaginary."],
))

LESSONS.append(Lesson(
    "appJ-balance-of-payments-and-exchange-rates",
    "Appendix J",
    "Balance of payments and exchange rates",
    "Why can a country run out of foreign money?",
    "The accounts of a country with the world, its foreign debt, its reserves, and the choice between a fixed and a flexible exchange rate.",
    ["balance_of_payments", "current_account", "debt_run", "currency_market", "reserves_and_credit", "exchange_rate_regime"],
    "Islandia sells boats and buys food. For both, it needs foreign money. In this notebook you follow this money: where it comes from, where it goes, and what happens when it is gone. Then you look at real countries before a currency crisis.",
    [
        ("The accounts of a country", r"""The **balance of payments** has three accounts: the current account $CA$, the capital account $KA$, and the financial account $FA$. In real data there are also errors and omissions $EO$. The two sides are always equal:

$$CA + KA + EO = FA$$

$FA$ counts what the country buys abroad minus what foreigners buy at home. The reserves of the central bank are a part of it.

**Predict:** Islandia sells boats for 100 million dollars, and the buyer pays into a bank account abroad. Which two accounts change?""",
         'mine = pm.learn.balance_of_payments("""\n    boats = 100, food = 60, tourist = 20, interest = 15, worker = 10    # current account\n    factory = 50, forgiven = 5, euros = 40\n    CA = boats - food + tourist - interest + worker   # current account\n    KA = forgiven                                     # capital account\n""")\nmine.plot()',
         "The current account and the financial account. The sale is worth 100 in $CA$, and the money in the bank abroad is an asset of 100 in $FA$. After all eight transactions, both sides are ⟦pm.balance_of_payments()['FA'] : 0⟧. Move **transactions**, and look at them one after the other."),
        ("Mexico in 1982", """In August 1982, Mexico told its lenders that it could not pay. The next graph shows its balance of payments in this year.

**Predict:** was the trade balance of Mexico above or below zero?""",
         "pm.facts.balance_of_payments().plot()",
         "It was above zero: goods brought in 6.2 billion dollars, and services cost 1.1 billion. But interest and profits for foreigners took 12 billion, so the current account was below zero. The reserves item fell by 10.4 billion. The errors are large too. Economists often read such errors as a sign of **capital flight**: people bring their money out of the country, and nobody records it."),
        ("Saving, investment, and the real exchange rate", r"""What makes a current account fall? A country that invests more than it saves borrows abroad:

$$CA = S(R) - I(R) \qquad R = \bar{R}^w + f$$

$R$ is the real interest rate abroad plus a **risk premium** $f$. The real exchange rate then moves until trade fits this number:

$$RER = 100 + \frac{\bar{z} - \left[S(R) - I(R)\right]}{\bar{c}}$$

**Predict:** the government cuts taxes, and its deficit rises by 3 percent of GDP. Do the goods of Islandia become cheaper or more expensive for foreigners?""",
         "pm.current_account().change(deficit=3).plot(steps=True)",
         "More expensive: the real exchange rate rises from ⟦pm.current_account()['RER'] : 0⟧ to ⟦pm.current_account(deficit=3)['RER'] : 0⟧. The country borrows more abroad, and this brings in foreign money. So the currency becomes stronger in real terms, and exports fall. The current account falls to ⟦pm.current_account(deficit=3)['CA'] : 0⟧ percent of GDP."),
        ("", """Now lenders lose trust and ask for a risk premium of 2 points.

**Predict:** what happens to investment, to the current account, and to the real exchange rate?""",
         "pm.current_account().change(f=2).plot(steps=True)",
         "Investment falls to ⟦pm.current_account(f=2)['I'] : 0⟧ percent of GDP, and saving rises. The current account goes from ⟦pm.current_account()['CA'] : 0⟧ to ⟦pm.current_account(f=2)['CA'] : 0⟧, and the real exchange rate falls. A smaller deficit is good news only when it does not come from fear."),
        ("The surplus that a debt requires", r"""A deficit adds to the foreign debt $d$, which is a share of GDP. The trade surplus that keeps this share constant is

$$tb = \frac{r - g}{1 + g}\,d$$

**Predict:** the foreign debt is 60 percent of GDP. The interest rate is 8 percent, and nominal GDP grows by 2 percent. How large does the surplus have to be: about 1, 4, or 8 percent of GDP?""",
         'pm.foreign_debt(f0=-0.6, r=0.08, g=0.02).plot("required surplus")',
         "About 4: exactly ⟦100 * 0.06 / 1.02 * 0.6 : 1⟧ percent of GDP, in every year. When lenders become nervous, they raise r, and the surplus has to be larger. So their fear makes the debt harder to carry."),
        ("Debts that are due soon", r"""A country can have a small debt and still run out of money, when most of it is due within a year. $FX$ are its reserves, and $STD$ is its short-term debt. The share that lenders have to renew is

$$x_{min} = \max\left\{0,\; 1 - \frac{FX + CA}{STD}\right\}$$

**Predict:** reserves are 15, the debt is 30, and the current account is $-3$. Which share has to be renewed?""",
         "pm.debt_run().change(CA=-3).plot(steps=True)",
         "⟦100 * pm.debt_run(CA=-3)['x_min'] : 0⟧ percent. When fewer lenders stay, the country cannot pay. Each of them knows this, so each of them looks at the others."),
        ("", """The next graph shows real countries, one year before a crisis. At the right side of the dotted line, the debt is larger than the reserves.

**Predict:** how many of the nine countries stand at the right side?""",
         "pm.facts.short_term_debt_and_reserves().plot()",
         "Seven without gold, and six with gold. But the graph has no country without a crisis, so it cannot show that such a debt always ends in one. It shows only that the debts were large before many of them."),
        ("Two ways to quote an exchange rate", r"""In this book, $E$ is the price of the **own** money: a depreciation is a **fall** of $E$. Newspapers often give the other number, the price of one dollar. When $E$ falls by a share $v$, the price of a dollar rises by

$$\frac{v}{1-v}$$

**Predict:** in June 2026, the boliviano lost 28 percent of its value. By how many percent did the price of a dollar rise?""",
         'pm.table(\n    {f"E falls by {v} percent": 100 * (v / 100) / (1 - v / 100) for v in (5, 10, 28, 50, 70)},\n    title="How much more a dollar costs, in percent",\n    decimals=1,\n)',
         "By 39 percent, or 40 percent with the exact numbers of that day. Both percentages describe the same news. For small changes they are close, and for large ones they are far apart. A currency can never lose more than 100 percent of its value."),
        ("The market for a currency", """Foreigners who want goods or assets of Islandia need its currency, the dollar. Now they want 20 million dollars a day less.

**Predict:** what happens with a flexible exchange rate, and what happens with a fixed one?""",
         "pm.currency_market(fall=0).change(fall=20).plot(steps=True)",
         "With a flexible rate, a dollar costs ⟦pm.currency_market()['E_float'] : 2⟧ euros, and not ⟦pm.currency_market()['E_fix'] : 2⟧. With the fixed rate, the central bank has to buy the dollars that nobody wants. It pays ⟦pm.currency_market()['lost'] : 1⟧ million euros a day, and its reserves last ⟦pm.currency_market()['days'] : 0⟧ days."),
        ("Reserves and domestic credit", r"""The money of a country is backed by the reserves of the central bank and by its **domestic credit**, which is mostly money for the government:

$$M = DC + \frac{FX}{E}$$

In the graph, reserves are counted in home money.

**Predict:** the central bank gives 15 percent more credit each year, and people want the same amount of money. What happens to the reserves?""",
         "pm.reserves_and_credit().plot()",
         "They fall every year, and they are gone after ⟦pm.reserves_and_credit()['years_left'] : 1⟧ years. The new money comes back to the bank, because people do not want to hold it at the fixed rate. They exchange it for foreign money."),
        ("Reserves before a crisis", """The next graph shows four countries. Year 0 is the last year with the old exchange rate, or the year of the crisis. Gold is counted at its market price.

**Predict:** did the reserves fall slowly or in one year?""",
         "pm.facts.international_reserves().plot()",
         "Both happened. Mexico lost most of its reserves within one year. Bolivia lost them over a decade. At the end of 2025, only 4 percent of the highest value was left without gold, but 25 percent with gold. So it matters whether a country can sell its gold, and whether it wants to."),
        ("Four regimes", """Japan lets its currency float. Hong Kong promises a fixed rate by law. Bolivia held its rate fixed from 2011 on. Ecuador gave up its own money in 2000 and uses the US dollar. The scale is a ratio scale, and all lines start at 100.

**Predict:** which line falls the most?""",
         'pm.facts.currency_value(["Japan", "Hong Kong", "Bolivia", "Ecuador"], measure="value", form="index", start=1990, scale="ratio").plot()',
         "The one of Ecuador. Its old currency lost more than 95 percent of its value before the country gave it up. The yen moved up and down a lot, and no crisis followed. A currency that moves is not the same as a currency in a crisis."),
        ("Fixed or flexible?", """A central bank is tempted to surprise people with inflation. They know it, so inflation is high and output is not. A fixed rate to a stable country takes this temptation away. But then the bank cannot help after a shock at home.

**Predict:** for which country is a fixed rate better: for one with small shocks, or for one with large ones?""",
         "pm.exchange_rate_regime().plot()",
         "For the one with small shocks. With these numbers, both regimes are equal when a typical shock is ⟦pm.exchange_rate_regime()['equal'] : 0⟧ percent of output. Below, the inflation of the flexible rate is the larger loss. Above, the recessions of the fixed rate are."),
    ],
    ("The end of the reserves is a loop with one condition:", "money, credit, growth = 100, 40, 0.15\nyear = 0\n\nwhile credit < money:\n    credit = credit * 2.718281828 ** (growth / 100)     # one hundredth of a year\n    year = year + 0.01\n\nprint(\"Reserves are gone after\", round(year, 1), \"years\")\nprint(\"The library:\", round(pm.reserves_and_credit()[\"years_left\"], 1))"),
    [
        ("**A gift.** Another country forgives a debt of 20 million dollars. Which accounts change? Check with `pm.balance_of_payments().change(forgiven=25).plot()`.", "The capital account rises by 20, and foreigners own 20 less of Islandia, so the financial account rises by 20 too. The current account stays the same, because nobody bought or sold anything."),
        ("**A growing economy.** People want 5 percent more money each year. How much longer do the reserves last? Use `pm.reserves_and_credit().change(g_M=0.05).plot(\"years left\")`.", "They last ⟦pm.reserves_and_credit(g_M=0.05)['years_left'] : 1⟧ years, and not ⟦pm.reserves_and_credit()['years_left'] : 1⟧. A part of the new credit is now the money that people want."),
        ("**A trusted central bank.** Set k to 1 with `pm.exchange_rate_regime(k=1).plot()`. Which regime is better now?", "The flexible one, for every size of the shocks. A bank without a large temptation needs no anchor abroad."),
        ("""**Your own country.** Run `pm.facts.balance_of_payments("...").plot()` and `pm.facts.international_reserves("...").plot()`. Is the current account above or below zero in most years? How many years of such deficits could the reserves pay?""", "Look at the two numbers in dollars. A country with its own currency in high demand, such as the United States, needs few reserves. For most countries, reserves of three months of imports are a common minimum, and this is a rule of thumb and no law."),
    ],
    [
        "The accounts and their signs: International Monetary Fund, Balance of Payments and International Investment Position Manual, sixth edition, 2009.",
        "The data: World Development Indicators of the World Bank, CC BY 4.0. The exchange rates: International Monetary Fund. The debts of 1996: G. Corsetti, P. Pesenti, and N. Roubini, \"What Caused the Asian Currency and Financial Crisis?\", 1998. The gold of Bolivia in 2025: Central Bank of Bolivia.",
        "Fixed or flexible: R. J. Barro and D. B. Gordon, \"A Positive Theory of Monetary Policy in a Natural Rate Model\", Journal of Political Economy 91, 1983. The six numbers of the model are examples.",
    ],
))

LESSONS.append(Lesson(
    "appK-the-mundell-fleming-model-and-exchange-rate-crises",
    "Appendix K",
    "The Mundell-Fleming model and exchange rate crises",
    "Why does the same policy work in one country and fail in another, and why do fixed exchange rates end in a crisis?",
    "Output, interest, and the exchange rate in one model. Then four ways into a currency crisis, and the numbers of ten real ones.",
    ["is_lm", "mundell_fleming", "overshooting", "speculative_attack", "defend_or_quit", "sudden_stop", "required_depreciation", "debt_in_foreign_money"],
    "Islandia opens its borders for money. From now on, foreigners can lend to it in one second and leave in the next. In this notebook you build the model of Mundell and Fleming step by step, and then you change it four times. Each change explains another crisis. All variables are changes from normal: 4 is 4 percent, or 4 points for the interest rate.",
    [
        ("The goods market and the money market", r"""Two curves are enough for a country with a given exchange rate. The first one is the goods market, IS. The second one is the money market, LM:

$$\tilde{Y} = \frac{\bar{a} - \bar{b}_i\,i - \bar{b}_e\,e}{1 + \bar{b}_y} \qquad\qquad i = \frac{\tilde{Y} - m + u}{\bar{\psi}}$$

$e$ is the change of the exchange rate. Above zero, the currency is stronger, and exports fall.

**Predict:** the government cuts taxes, and demand rises by 4 percent. The central bank keeps the quantity of money. Does output also rise by 4 percent?""",
         'mine = pm.learn.is_lm("""\n    a = 4                      # change in demand (percent)\n    m = 0, u = 0, e = 0        # money, demand for money, exchange rate (percent)\n    b_i = 1, b_e = 1/3, b_y = 0.25, psi = 2\n    Y_tilde = (a - b_e e + (b_i / psi) (m - u)) / (1 + b_y + b_i / psi)   # output\n    i = (Y_tilde - m + u) / psi                                           # interest rate\n""")\nmine.plot()',
         "No, by ⟦pm.is_lm(a=4)['Y_tilde'] : 1⟧ percent. A part of the demand goes to imports. And with more output, people need more money for their purchases. There is no more, so the interest rate rises by ⟦pm.is_lm(a=4)['i'] : 1⟧ points and investment falls."),
        ("", """Now the central bank creates 4 percent more money.

**Predict:** which curve shifts, and in which direction do output and the interest rate go?""",
         "pm.is_lm().change(m=4).plot(steps=True)",
         "LM shifts. The interest rate falls by ⟦-pm.is_lm(m=4)['i'] : 1⟧ points, and output rises by ⟦pm.is_lm(m=4)['Y_tilde'] : 1⟧ percent. In a closed economy, both policies work."),
        ("A fixed exchange rate", r"""Now foreigners can lend. With **perfect capital mobility**, they lend any amount as soon as the interest rate at home is above the one abroad. So it has to be

$$i = i^w + f - e^e$$

where $f$ is the risk premium and $e^e$ the expected change of the exchange rate. The central bank promises that $E$ never moves.

**Predict:** the government cuts taxes again. Is the effect on output larger or smaller than before?""",
         'pm.mundell_fleming("fixed").change(a=4).plot(steps=True)',
         "Larger: ⟦pm.mundell_fleming('fixed', a=4)['Y_tilde'] : 1⟧ percent, and not ⟦pm.is_lm(a=4)['Y_tilde'] : 1⟧. The interest rate wants to rise, and foreign money comes in. To keep the exchange rate, the central bank buys this money with new home money. So LM shifts too, and the interest rate returns to the one abroad."),
        ("", """With a fixed rate, one more tool is left: the government can choose another rate. It lowers $E$ by 10 percent. This is a **devaluation**.

**Predict:** what happens to output?""",
         'pm.mundell_fleming("fixed").change(e=-10).plot(steps=True)',
         "It rises by ⟦pm.mundell_fleming('fixed', e=-10)['Y_tilde'] : 1⟧ percent, because exports become cheaper for foreigners. Keep this result in mind. In Section 9, a weaker currency does the opposite."),
        ("A flexible exchange rate", """The central bank gives up its promise. Now the quantity of money is fixed, and the exchange rate moves.

**Predict:** the same tax cut again. How much does output rise?""",
         'pm.mundell_fleming("flexible").change(a=4).plot(steps=True)',
         "Not at all. The interest rate wants to rise, foreign money comes in, and the currency becomes ⟦pm.mundell_fleming('flexible', a=4)['e'] : 0⟧ percent stronger. Exports fall until they have taken away the whole boom. Trade pays for the tax cut."),
        ("", """**Predict:** and what does 4 percent more money do now?""",
         'pm.mundell_fleming("flexible").change(m=4).plot(steps=True)',
         "Output rises by ⟦pm.mundell_fleming('flexible', m=4)['Y_tilde'] : 0⟧ percent, and the currency loses ⟦-pm.mundell_fleming('flexible', m=4)['e'] : 0⟧ percent. The interest rate cannot fall below the one abroad, so money works through the exchange rate alone. With a fixed rate, the same policy would do nothing. This is the **policy trilemma** in numbers."),
        ("Which rule protects output?", """The next graph has four shocks and three rules: a fixed rate, a flexible rate with a fixed quantity of money, and a flexible rate with an active central bank.

**Predict:** is one rule the best for every shock?""",
         'pm.mundell_fleming().plot("rules")',
         "No, not between the first two. A fixed rate is better when people suddenly want more money, and a flexible rate is better when demand falls. A central bank that moves its interest rate does best in all four cases. But it has to know the shock at once, and real central banks do not."),
        ("What people expect", r"""Prices at home need $n$ years to adjust. The central bank creates $m$ percent more money. On the first day, the exchange rate changes by

$$e_{today} = -\,m\left(1 + \frac{n}{\bar{\psi}}\right)$$

**Predict:** money rises by 4 percent. In the end, the currency loses 4 percent. How much does it lose on the first day?""",
         "pm.overshooting().plot()",
         "⟦-pm.overshooting()['e_today'] : 0⟧ percent. For three years, the interest rate at home is ⟦-pm.overshooting()['i'] : 0⟧ points below the one abroad. People hold the currency only when they expect it to rise by 2 percent a year. So it first has to fall too far. This is **overshooting**."),
        ("Crisis 1: the reserves run out", r"""A fixed rate, and a government that borrows from its central bank. Domestic credit grows at the rate $g_{DC}$. Everybody can calculate the day on which the reserves are gone. But the attack comes earlier, at

$$T = \frac{1}{g_{DC}}\,\ln\!\left(\frac{M}{DC_0}\right) - \bar{\psi}$$

**Predict:** without an attack, the reserves would last 6.1 years. Do they fall slowly until the last day?""",
         "pm.speculative_attack().plot()",
         "No. After ⟦pm.speculative_attack()['T'] : 1⟧ years, people buy the last ⟦pm.speculative_attack()['lost'] : 0⟧ units of the reserves in one day. Whoever waits longer sells at a worse rate. So the attack looks like a surprise, although its cause was visible for years: the growth of credit."),
        ("Crisis 2: defend or quit", """The government could defend the rate with a high interest rate, but a high interest rate makes a recession deeper. It gives up when output falls below −5 percent.

**Predict:** demand is 3 percent below normal. Does the fixed rate survive?""",
         "pm.defend_or_quit().plot()",
         "It depends on what people believe. When they trust it, output is ⟦pm.defend_or_quit()['Y_trust'] : 1⟧ percent, and the government keeps the rate. When they fear a devaluation of 5 percent, they ask for more interest. Output would then be ⟦pm.defend_or_quit()['Y_fear'] : 1⟧ percent, so the government gives up, and the fear was right. Move **a**: above ⟦pm.defend_or_quit()['safe'] : 2⟧ percent, fear alone cannot do this."),
        ("Crisis 3: lending stops", """Islandia has a current account deficit of 3 percent of output. In one night, all foreign lenders leave.

**Predict:** in which regime does output fall more?""",
         "pm.sudden_stop().plot()",
         "With a fixed rate: output falls by ⟦-pm.sudden_stop()['Y_fixed'] : 0⟧ percent, until people are so poor that they buy fewer imports. With a flexible rate, the currency falls by ⟦-pm.sudden_stop()['e_money'] : 1⟧ percent, exports rise, and output even rises. In real sudden stops, output falls, also after a large depreciation. So something is missing, and the last model adds it."),
        ("", r"""How far does the real exchange rate have to fall? It depends on the share $\omega$ of traded goods that people pay with their own income:

$$\text{fall in } RER = \frac{x}{1+x} \qquad x = \frac{1-\omega}{0.4}$$

**Predict:** in 1998, $\omega$ was 0.81 in Chile and 0.66 in Argentina. Which currency has to fall more?""",
         "pm.required_depreciation().plot()",
         "The one of Argentina: ⟦pm.required_depreciation()['fall'] : 0⟧ percent, and ⟦pm.required_depreciation(omega=0.81)['fall'] : 0⟧ percent in Chile. Foreign lending paid for a larger part of the traded goods in Argentina, so a larger part has to disappear."),
        ("Crisis 4: debts in foreign money", r"""Firms in Islandia owe dollars and earn home money. When the currency falls, their debts grow, and they spend less. The debt is $d$, as a share of GDP, and it changes the sign of the effect:

$$\tilde{Y} = \frac{-\bar{b}_i\,(i + f) - (\bar{b}_e - \bar{\beta}\,d)\,e}{1 + \bar{b}_y}$$

Lenders see the losses and ask for a higher premium $f$, and the currency falls again.

**Predict:** the shock is a fall of only 2 percent. Can the currency end up much lower?""",
         "pm.debt_in_foreign_money().plot()",
         "Yes. Two outcomes are possible with the same numbers. In the calm one, the currency loses ⟦-pm.debt_in_foreign_money()['e_calm'] : 0⟧ percent. In the crisis, fear, losses, and the premium push each other, and it loses ⟦-pm.debt_in_foreign_money()['e_crisis'] : 0⟧ percent. Output is then ⟦pm.debt_in_foreign_money()['Y_crisis'] : 1⟧ percent. Move **d** to 0.2, and the crisis is not possible any more."),
        ("", """**Predict:** a shock of 5 or 10 percent hits the currency. Does it help or hurt output? What does this depend on?""",
         'pm.debt_in_foreign_money().plot("debt")',
         "It depends on the debt. Without a debt in foreign money, a weaker currency helps. With a large debt, it hurts, because the losses of the debtors are larger than the gains of the exporters. For a small fall in calm times, the border is ⟦100 * pm.debt_in_foreign_money()['critical'] : 0⟧ percent of GDP. When lenders are afraid, it is lower."),
        ("Real crises", """The table has ten crises of the book. The first four columns are from the year before each one.

**Predict:** is there one number that was bad before all ten crises?""",
         "pm.facts.currency_crises().table()",
         "No. The budget was in deficit in Mexico in 1982 and in surplus in Chile in the same year. Before the Asian crisis, all five budgets were in surplus. Every country had a current account deficit, but the one of Bolivia was small. So first ask which of the four models fits, and only then which policy could help."),
        ("One crisis from close", """**Predict:** Bolivia held its rate fixed from 2011 on, and gave it up in June 2026. Which of the four models fits its numbers best?

**Try this:** run the cell, and then put `"Thailand"` or `"Argentina"` in the place of `"Bolivia"`.""",
         'pm.facts.currency_crises("Bolivia").plot()',
         "The first one fits well: large budget deficits for more than ten years, and reserves that fall almost to zero. But the model says nothing about gold, and the reserves with gold rose again after 2023. It also expects a sudden attack, and Bolivia had a slow end with a second price for dollars on the street. In Thailand, the budget was in surplus and the short-term debts were large, so models 3 and 4 fit better."),
    ],
    ("The two outcomes of the last model come from one line that is repeated. Only the first fall is different:", "debt, shock, beta_z = 0.6, 2, 0.75\nyears, losses, highest = 3, 3, 8\n\nfor first in (2, 20):                                       # a small and a large first fall of the currency\n    fall = first\n    for turn in range(200):\n        premium = min(highest, max(0, beta_z * (debt * fall - losses)))\n        fall = shock + years * premium\n    print(\"First fall:\", first, \" final fall:\", round(fall, 1), \"percent\")"),
    [
        ("**A shock from abroad.** The interest rate abroad rises by 2 points. Compare `pm.mundell_fleming(\"fixed\").change(i_w=2).plot()` with `\"flexible\"`.", "With a fixed rate, output falls by ⟦-pm.mundell_fleming('fixed', i_w=2)['Y_tilde'] : 1⟧ percent, because the central bank has to raise its rate too. With a flexible rate and a fixed quantity of money, output rises by ⟦pm.mundell_fleming('flexible', i_w=2)['Y_tilde'] : 0⟧ percent, because the currency becomes weaker."),
        ("**Earlier or later?** The government needs less credit, and it grows by 10 percent a year. When does the attack come? Use `pm.speculative_attack().change(g_DC=0.1).plot()`.", "After ⟦pm.speculative_attack(g_DC=0.1)['T'] : 1⟧ years, and not after ⟦pm.speculative_attack()['T'] : 1⟧. The attack is later, and it still comes. Only credit that does not grow faster than money can stop it."),
        ("**Defend the currency.** In the last model, raise the interest rate by 1.5 points: `pm.debt_in_foreign_money().change(i=1.5).plot()`. Is the crisis still possible?", "No, only the calm outcome is left. But output is then ⟦pm.debt_in_foreign_money(i=1.5)['Y_calm'] : 1⟧ percent. With other numbers, a higher interest rate can also hurt more than it helps, and economists still discuss this about Asia in 1997."),
        ("""**Your own country.** Choose a year in which its currency lost much value, and run `pm.facts.currency_crises("...", year=...).plot()`. Which numbers were bad before this year?""", "Compare your country with all four models, and write down one number that does not fit your favorite. A crisis often has more than one cause."),
    ],
    [
        "The model: R. A. Mundell, \"Capital Mobility and Stabilization Policy under Fixed and Flexible Exchange Rates\", Canadian Journal of Economics and Political Science 29, 1963, and J. M. Fleming, \"Domestic Financial Policies under Fixed and under Floating Exchange Rates\", IMF Staff Papers 9, 1962. Overshooting: R. Dornbusch, \"Expectations and Exchange Rate Dynamics\", Journal of Political Economy 84, 1976.",
        "The crises: P. Krugman, \"A Model of Balance-of-Payments Crises\", Journal of Money, Credit and Banking 11, 1979; R. P. Flood and P. M. Garber, \"Collapsing Exchange-Rate Regimes\", Journal of International Economics 17, 1984; M. Obstfeld, \"Models of Currency Crises with Self-Fulfilling Features\", European Economic Review 40, 1996; G. A. Calvo, A. Izquierdo, and E. Talvi, \"Sudden Stops, the Real Exchange Rate, and Fiscal Sustainability\", NBER Working Paper 9828, 2003.",
        "The ten crises: the data of Appendix K, which come from the World Bank, the International Monetary Fund, and the Global Macro Database. The library reads this table from the book, because one of the sources allows no copy.",
    ],
))

for one in LESSONS:
    one.parts = [(head, say(words), code, say(answer)) for head, words, code, answer in one.parts]
    one.tasks = [(task, say(answer)) for task, answer in one.tasks]

OTHERS = [one.chapter() for one in LESSONS]
