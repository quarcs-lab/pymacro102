"""The lessons: each one begins with a question about the economy, and the equations come after the graphs.

A lesson is not a second chapter notebook. A chapter notebook follows one chapter of the book, with its equations and its
figures. A lesson follows one question through the models of several chapters. tools/build_notebook.py writes its notebook,
and tools/build_site.py writes its page. The numbers in ⟦ ⟧ come from the library itself.
"""

from __future__ import annotations

from dataclasses import dataclass, field

PWT = 'Penn World Table 11.0 (R. C. Feenstra, R. Inklaar, and M. P. Timmer, "The Next Generation of the Penn World Table", American Economic Review 105, 2015), CC BY 4.0.'
PWT10 = PWT.replace("11.0", "10.0")
WDI = "World Development Indicators of the World Bank, CC BY 4.0."
US = "Real GDP of the Bureau of Economic Analysis, potential GDP and the natural rate of unemployment of the Congressional Budget Office, and prices and unemployment of the Bureau of Labor Statistics, through FRED. Potential GDP before 1949 is an estimate of the book."


@dataclass
class Story:
    name: str
    title: str
    card: str  # one or two sentences for the card on the website
    models: list[str]
    chapters: list[str]  # the chapters of the book that hold these models, such as "5" or "D"
    intro: str
    parts: list[tuple[str, str, str, str]]  # heading (or nothing), words with a question, code, and the closed answer
    equations: tuple[str, list[str]]  # what connects the graphs, and the models whose equations stand behind them
    found: list[str]
    case: tuple[str, str]  # a new case to explain, and an answer
    data: str = ""  # the words of the chip on the card
    sources: list[str] = field(default_factory=list)


@dataclass
class Group:
    name: str
    icon: str
    words: str
    lessons: list[str]


STORIES: list[Story] = []

# Start here ----------------------------------------------------------------------------------------

STORIES.append(Story(
    "start-here",
    "Start here: four questions about an economy",
    "The first lesson, for students who have not used Python before: growth, recessions, prices, and five commands.",
    ["growth", "solow", "okun_law", "quantity_theory"],
    ["3", "5", "8", "9"],
    "Why does a small difference in growth matter so much? Why does growth slow down? What is a recession? And why do prices rise? In this lesson you look at each question with a graph that moves. On the way, you learn the five commands that all other lessons use.\n\nMost lessons play on **Islandia**, an imaginary island country. Its neighbor and trading partner is **Mainland**.",
    [
        ("Your first line of Python", """The next cell holds one line. `pm` is the short name of the library. `growth` is a model. And `.plot()` asks for its graph.

Income per person in Islandia is 6 in year 0, and it grows by 2 percent a year.

**Predict:** how large is it after 100 years: about 12, about 18, or more than 40?""",
         "pm.growth().plot()",
         "It is ⟦after(pm.growth(), 'y', 100) : 0⟧. In each year, income also grows on top of all earlier growth. This is **compound growth**.\n\nEach letter below the graph has a slider. You can also type a number at its right side."),
        ("Change one number", """The command `.change()` moves one parameter and keeps the old economy as a dashed line. A growth rate is a fraction: 0.03 is 3 percent.

**Predict:** growth rises from 2 to 3 percent. After 100 years, is Islandia richer by one percent, by half, or by more than twice as much?""",
         "pm.growth().change(g=0.03).plot()",
         "Its income is ⟦after(pm.growth(g=0.03), 'y', 100) / after(pm.growth(), 'y', 100) : 2⟧ times as high as without the change. In one year, nobody would notice the difference.\n\n**Your task:** write 0.01 in the place of 0.03, and run the cell again. This is all the Python that you need for the lessons."),
        ("Why does growth slow down?", """Now a model with a reason for growth. Each year, Islandia invests a part of its output, and a part of its capital wears out.

**Predict:** capital per person starts at 2.7. Does it grow forever?

**Try this:** press **Play**. Then move **s**, the investment rate, and press **Play** again.""",
         "pm.solow(k0=2.7).plot()",
         "No. Growth fades, and the economy comes to rest at a capital per person of ⟦pm.solow()['k*']⟧. This is its **steady state**. A higher investment rate moves the steady state, but growth still ends there."),
        ("Step by step", """With `steps=True`, a graph tells the story of a change in small steps: which line shifts, where the economy goes first, and where it arrives.

**Predict:** the investment rate rises from 0.4 to 0.5. Does the economy jump to the new steady state?

**Try this:** press **Next**, and say each step aloud before you read it.""",
         "pm.solow().change(s=0.5).plot(steps=True)",
         "It does not jump. The investment curve shifts up at once. Capital is still the same, so the economy needs many years to arrive at the new steady state, ⟦pm.solow(s=0.5)['k*'] : 1⟧. The shift is fast, and the adjustment is slow. You will see this difference in many lessons."),
        ("What is a recession?", """In a recession, output falls below what the economy could make, its **potential**. The left side shows what the United States produced and what it could produce, and the right side shows the distance between the two.

**Predict:** was output farther below potential in 1982 or in 2009?

**Try this:** choose both years in the list **Find a year**.""",
         'pm.okun_law().plot("actual and potential")',
         "In 1982, with ⟦-pm.data('united states').set_index('year').short_run_output[1982] : 1⟧ percent, and in 2009 it was ⟦-pm.data('united states').set_index('year').short_run_output[2009] : 1⟧ percent. The distance is called **short-run output**. It can stay below zero for years after a recession ends, and in a boom it is above zero. Growth lifts both lines for decades. The short run is about the distance between them."),
        ("Why do prices rise?", """Each point is a country. A point at the right side is a country in which the amount of money grew fast. A point high up is a country in which prices grew fast.

**Predict:** do the two go together?

**Try this:** find your own country in the list.""",
         'pm.quantity_theory().plot("countries", country="Japan")',
         "Yes, over a long time. All countries with very high inflation also had very fast money growth. In the cloud at the lower left, the link is weaker, so money growth alone does not explain small differences."),
        ("Say your prediction first", """The command `.predict()` draws your own number beside the answer of the model.

**Your task:** the investment rate rises to 0.5. How large is output per person in the new steady state? It was 2 before. Write your number in the place of the 2.5, and run the cell.""",
         'pm.solow().predict(s=0.5, y=2.5, after="steady state")',
         "The model finds ⟦pm.solow(s=0.5)['y*'] : 2⟧. An investment rate that is one quarter higher gives only ⟦100 * (pm.solow(s=0.5)['y*'] / 2 - 1) : 0⟧ percent more output. Most people expect more. A wrong prediction is useful, because it shows you where the model surprises you."),
    ],
    ("You have used four models. The command `.equations()` shows what stands behind a graph. This is the model of growth with investment. You do not have to understand every letter now, because the lessons come back to it.", ["pm.solow()"]),
    [
        "`.plot()` draws a graph, and `.change()` moves one parameter.",
        "`steps=True` tells the story of a change, and `.predict()` compares it with your own number.",
        "`.equations()` shows the model. In this course, the graph comes first and the equations come second.",
    ],
    ("Two students see a red text after they run a cell. The first one closes the notebook. The second one reads its last line. Write `pm.growht().plot()` in a new cell, run it, and say what the last line tells you.",
     "It says that the library has no function with this name. Nothing is broken. The reason of an error stands in the last line, so go there first, repair the word, and run the cell again."),
    "United States and 147 countries",
    [US, WDI],
))

# The long run --------------------------------------------------------------------------------------

STORIES.append(Story(
    "capital-or-productivity",
    "Capital or productivity: what would make a poor country rich?",
    "A gift of machines, a gift of productivity, and the question why investors do not send all their capital to poor countries.",
    ["production", "development_accounting", "growth_accounting"],
    ["4", "D"],
    "Islandia is poor, and Mainland is eight times as rich. A foundation wants to help Islandia, and it can pay for one thing only: more machines, or a program that makes the whole economy more productive. What should it choose? In this lesson you test both, and then you look at real countries.",
    [
        ("A gift of machines", """Ships bring so many machines to Islandia that each person has eight times as much capital as before.

**Predict:** is output per person eight times as large, four times, or only twice?""",
         'pm.production().change(K=8).plot("per person")',
         "Only ⟦pm.production(K=8)['y*'] : 0⟧ times as large. The first machines are very useful. Later ones go to people who already have several, so each of them adds less. This is **diminishing returns to capital**."),
        ("A gift of productivity", """Now no ship arrives. Instead, firms learn better methods, and the same people with the same machines make twice as much.

**Predict:** does the curve shift, or does the economy move along it?""",
         'pm.production().change(A=2).plot("per person", steps=True)',
         "The curve shifts up, and output per person doubles. Twice the productivity does the same as eight times the capital. So a difference of 2 times in productivity matters as much as a difference of 8 times in capital."),
        ("Where would you build the next factory?", """You are an investor. In Mainland, each person has eight times as much capital as in Islandia, and capital has diminishing returns. So it seems clear that the next machine earns more in Islandia.

But Mainland is also four times as productive.

**Predict:** where is the rental price of capital higher, in Islandia or in Mainland?""",
         'islandia = pm.production()\nmainland = pm.production(A=4, K=8, name="Mainland")\nmainland.compare(islandia).plot("r*")',
         "It is the same in both countries, ⟦pm.production()['r*'] : 2⟧. Two forces cancel each other: machines are scarce in Islandia, and they are more productive in Mainland. So investors have no reason to move their capital. This is one important answer to an old question of economics: why does so little capital flow from rich to poor countries? Risk and weak laws are other possible answers."),
        ("Real countries: is it capital?", """Here the model gives each country its own capital and the productivity of the United States. The dotted line shows the countries for which this prediction is right.

**Predict:** would Bolivia be richer or poorer than it is?""",
         'pm.production().plot("predicted income", country="Bolivia")',
         "Much richer. With American productivity, the capital of Bolivia would give ⟦100 * pm.data('production').set_index(['country', 'year']).loc[('Bolivia', 2023), 'capital'] ** (1/3) : 0⟧ percent of American income. Its actual income is ⟦100 * pm.data('production').set_index(['country', 'year']).loc[('Bolivia', 2023), 'income'] : 0⟧ percent. Almost all poor countries are above the line, so capital alone cannot explain why they are poor."),
        ("Or is it schooling?", """Workers with more schooling can do more. So we split the gap of a country into three parts: capital, human capital, and productivity.

**Predict:** which of the three parts is the smallest for India?

**Try this:** replace India by a country that you know.""",
         'pm.development_accounting(country="India").plot()',
         "Productivity. Workers in India produce ⟦100 * pm.development_accounting(country='India')['y'] : 0⟧ percent of the output of workers in the United States. Human capital is ⟦100 * pm.development_accounting(country='India')['h'] : 0⟧ percent of the American one, and the part of productivity is only ⟦100 * pm.development_accounting(country='India')['TFP'] : 0⟧ percent. This part also counts the capital that higher productivity would bring. Capital is not the reason here: compared with its output, India has more of it than the United States."),
        ("How did a country catch up?", """Japan grew fast between 1970 and 1990.

**Predict:** which part gave the most: more machines, more workers, or higher productivity? Is this the same after 1990?""",
         'fast = pm.growth_accounting(country="Japan", start=1971, end=1990, name="1970 to 1990")\nslow = pm.growth_accounting(country="Japan", start=1991, end=2023, name="1990 to 2023")\nfast.compare(slow).table("g_Y", "from capital", "from labor", "g_A")',
         "Capital gave ⟦pm.growth_accounting(country='Japan', start=1971, end=1990)['from capital'] : 1⟧ points of growth a year between 1970 and 1990, and productivity gave ⟦pm.growth_accounting(country='Japan', start=1971, end=1990)['g_A'] : 1⟧ points. After 1990, both parts are small, and productivity gives ⟦pm.growth_accounting(country='Japan', start=1991, end=2023)['g_A'] : 1⟧ points. A country can grow for some time with more machines, but diminishing returns make this harder every year."),
    ],
    ("The first three graphs come from one production function. Look at the exponent of capital: it is one third, so eight times the capital gives only twice the output. Productivity has the exponent one. The last two graphs turn the same function around, and calculate productivity as the part that is left.", ["pm.production()", "pm.development_accounting()"]),
    [
        "Capital has diminishing returns, so more of it closes only a part of a large income gap.",
        "Low productivity also makes capital less useful, and this keeps investors away.",
        "In the data, productivity explains the largest part of the gap. It is a name for what we cannot measure, and not yet a reason.",
    ],
    ("A mine opens in a poor country, and foreign machines arrive. Output per person doubles, but ten years later productivity in the rest of the economy is the same as before. What does this lesson say about growth in the next ten years?",
     "The jump came from capital, and capital has diminishing returns. Without higher productivity, more machines of the same kind add less and less, so growth should fade. The country needs a second source of growth, for example skills or methods that spread from the mine to other firms."),
    "110 countries",
    [PWT],
))

STORIES.append(Story(
    "can-investment-keep-growth-going",
    "Can a country invest its way to lasting growth?",
    "Raise the investment rate again and again, and see what happens. Then let some people look for ideas.",
    ["solow", "fixed_cost", "romer", "solow_romer"],
    ["5", "6"],
    "A new government in Islandia promises fast growth forever. Its plan is simple: invest more. In the first years, output rises. In this lesson you follow it for some decades, look for its limit, and find out what the plan forgot.",
    [
        ("The first plan", """The investment rate rises from 40 to 50 percent of output.

**Predict:** how does output per person look over the next 60 years: a straight line up, a curve that becomes flat, or a jump?""",
         'pm.solow().change(s=0.5).plot("transition")',
         "A curve that becomes flat. Growth is highest in the first year, and even then it is only ⟦100 * (after(pm.solow().change(s=0.5), 'y', 1) / 2 - 1) : 1⟧ percent. After 30 years, output per person is ⟦after(pm.solow().change(s=0.5), 'y', 30) : 2⟧, close to its new steady state of ⟦pm.solow(s=0.5)['y*'] : 2⟧. Then growth is over."),
        ("Do it again", """The government is disappointed and raises the rate again, from 50 to 60, to 70, and to 80 percent.

**Predict:** does each step of 10 points bring the same gain?""",
         'first, *others = [pm.solow(s=s, name=f"{100 * s:.0f} percent") for s in (0.5, 0.6, 0.7, 0.8)]\nfirst.compare(*others).table("y*", "c*")',
         "No. Output per person in the steady state rises from ⟦pm.solow(s=0.5)['y*'] : 2⟧ to ⟦pm.solow(s=0.6)['y*'] : 2⟧, ⟦pm.solow(s=0.7)['y*'] : 2⟧, and ⟦pm.solow(s=0.8)['y*'] : 2⟧, so each step brings less. And consumption falls with every step, to ⟦pm.solow(s=0.8)['c*'] : 2⟧ in the last one. The investment rate cannot go above 100 percent, so this road has an end."),
        ("Who lives well?", """Look at consumption only. The graph shows the steady state for every investment rate.

**Predict:** is there a rate that is too high even for people who live in the far future?""",
         'pm.solow().plot("golden rule")',
         "Yes. Above one third, more investment lowers consumption also in the steady state. The government worked for the machines, and not for the people."),
        ("Another engine", """Now forget capital. One of ten people does not produce anything. These people look for ideas: a better boat, a vaccine, a program. An idea is **nonrival**: when one person uses it, all others can use it too.

**Predict:** does growth fade here as well? The axis is a ratio scale, on which constant growth is a straight line.""",
         "pm.romer().plot()",
         "Growth does not fade. A new machine helps one worker, and a new idea helps everybody. Ideas do not wear out, and the number of people who look for them grows."),
        ("Why one good idea is enough", """A person in Islandia works for years on a better engine for the boats. Say that this costs as much as ten boats, and that each boat with the new engine then costs as much as before. The idea is paid for once.

**Predict:** Islandia spends the value of 20 boats, and then the value of 40. How many boats with the new engine does it get each time?""",
         "pm.fixed_cost(F=10, b=1, X=40, p=2).plot()",
         "⟦pm.fixed_cost(F=10, b=1, X=20, p=2)['Y'] : 0⟧ boats, and then ⟦pm.fixed_cost(F=10, b=1, X=40, p=2)['Y'] : 0⟧: with twice the spending, three times as many. The idea costs the same for 10 boats and for 1,000 boats, so it pays more in a larger country. Capital is the opposite: each additional machine is worth less than the one before."),
        ("Both engines together", """In the last model, Islandia has capital and ideas. The government raises the investment rate from 5 to 10 percent.

**Predict:** is growth higher forever, or only for some time?""",
         'pm.solow_romer().change(s=0.1).plot("growth")',
         "Only for some time. Growth jumps up, and then it returns to ⟦100 * pm.solow_romer()['g_y*'] : 1⟧ percent a year, the rate that comes from ideas."),
        ("A plan that is less popular", """The other plan moves people from production to research: the research share rises from 10 to 20 percent.

**Predict:** what do people say in the first year? And after 100 years?""",
         "pm.solow_romer().change(l=0.2).plot()",
         "In the first year, output per person falls from ⟦pm.solow_romer()['y'] : 2⟧ to ⟦pm.solow_romer().change(l=0.2)['y'] : 2⟧, because fewer people produce. Later, the new path is ⟦100 * (pm.solow_romer(l=0.2)['y*'] / pm.solow_romer()['y*'] - 1) : 0⟧ percent higher than the old one. It becomes parallel to the old path, so this plan too has a level effect and not a growth effect. In this model, growth in the long run needs a growing number of researchers."),
    ],
    ("Compare the two equations for the change of a stock. In the Solow model, investment has diminishing returns and depreciation has not, so the two must meet. In the Romer model, nothing wears out, and the number of new ideas grows with the number of people.", ["pm.solow()", "pm.romer()"]),
    [
        "More investment raises the level of income, and not its growth in the long run.",
        "Too much investment lowers consumption forever.",
        "Ideas are nonrival, so they can raise the income of everybody for a long time.",
    ],
    ("A country invested 45 percent of its output for 20 years and grew by 8 percent a year. Now growth is 4 percent, although it still invests 45 percent. A newspaper writes that something must have gone wrong. Do you agree?",
     "Not necessarily. With a constant investment rate, growth has to slow down when the economy comes closer to its steady state. The number to look at is productivity. If it still grows, the slowdown is the normal end of a transition."),
))

STORIES.append(Story(
    "which-disaster-leaves-a-scar",
    "Which disaster leaves a scar?",
    "An earthquake, a civil war, and an epidemic hit the same island. One of them makes it poorer forever, and one makes the survivors richer for some time.",
    ["solow", "convergence", "solow_romer"],
    ["5", "6", "E"],
    "Some countries come back from a catastrophe within a generation. Others never do. In this lesson, three disasters hit Islandia, and each one destroys something else: machines, trust, or people. You trace each of them for 60 years.",
    [
        ("An earthquake", """An earthquake destroys three quarters of the capital. People, knowledge, and laws are as before.

**Predict:** output per person was 2. How large is it right after the earthquake? And in the long run?""",
         'pm.solow().change(k0=2).plot("transition")',
         "It falls to ⟦after(pm.solow(k0=2), 'y', 0) : 2⟧, so three quarters of the capital are only ⟦100 * (1 - after(pm.solow(k0=2), 'y', 0) / 2) : 0⟧ percent of the output. Then Islandia grows fast: output per person is ⟦after(pm.solow(k0=2), 'y', 10) : 2⟧ after 10 years and ⟦after(pm.solow(k0=2), 'y', 30) : 2⟧ after 30 years. In the long run, there is no scar."),
        ("A civil war", """A civil war destroys hardly any machine. But people stop trusting contracts, and firms lose their best partners. Productivity falls by one fifth, and it does not come back.

**Predict:** which line of the diagram moves this time? Is the first year the worst year?""",
         "pm.solow().change(A=0.8).plot(steps=True)",
         "The investment curve shifts down, because it is a share of a smaller output. The first year is not the worst one. Output per person falls at once to ⟦after(pm.solow().change(A=0.8), 'y', 0) : 2⟧. Then investment no longer pays for depreciation, so capital also falls, and output comes to rest at ⟦pm.solow(A=0.8)['y*'] : 2⟧."),
        ("Which one is worse?", """Put both disasters in one graph.

**Predict:** in the first year, the earthquake is worse. In which year do the two lines cross?""",
         'quake = pm.solow().change(k0=2, name="Earthquake")\nwar = pm.solow().change(A=0.8, name="Civil war")\nquake.compare(war).plot()',
         "After about six years. Photos of the first day show the earthquake as the larger disaster. After 60 years, nothing of it is left, and the civil war still costs ⟦100 * (1 - pm.solow(A=0.8)['y*'] / 2) : 0⟧ percent of income each year."),
        ("An epidemic", """An epidemic kills one third of the people. All machines are still there.

**Predict:** what happens to capital per person, and to the income of those who survive?""",
         'pm.solow().change(k0=12).plot("transition")',
         "Capital per person rises from 8 to 12, because fewer people share it. Output per person rises to ⟦after(pm.solow(k0=12), 'y', 0) : 2⟧. Then it falls back to 2, because investment is not enough to replace so much capital for each person. Total output is lower, and the loss of life is not in this number at all. Historians report higher wages in Europe after the plague of the 14th century."),
        ("How long does a recovery take?", """The time to recover has a number: the **half-life**, the years until half of the gap to the steady state is gone.

**Predict:** an economy has only half of the output of its steady state. After how many years has it three quarters: 5, 10, or 30?""",
         "pm.convergence(start=0.5).plot()",
         "After about 10 years: output is then ⟦100 * after(pm.convergence(start=0.5), 'y', 10) : 0⟧ percent of its steady state. The point in the graph stands at ⟦pm.convergence(start=0.5)['exact_half_life'] : 1⟧ years, because economists measure the gap in logs. Half of this log gap is gone when output is ⟦100 * 0.5 ** 0.5 : 0⟧ percent of the steady state. Far below the steady state, capital is scarce and very productive, so the first part of the recovery is fast. The last part is slow."),
        ("Does a scar stop growth?", """Now Islandia also has new ideas every year, so it grows in the long run. A bombing destroys three quarters of its capital. The ideas survive in books and in heads.

**Predict:** does the economy return to its old path, or to a lower one that is parallel?""",
         'pm.solow_romer().change(K0=0.25 * pm.solow_romer()["K"]).plot()',
         "It returns to the old path. For some decades, it grows faster than before. Ideas decide the path, and capital only decides how far below it the economy is."),
    ],
    ("Everything in this lesson follows from one distinction. The formula of the steady state holds the parameters $\\bar{s}$, $\\bar{d}$, and $\\bar{A}$, but not the capital of today. A disaster that changes only the capital of today cannot change the steady state.", ["pm.solow()", "pm.convergence()"]),
    [
        "Output recovers from a loss of capital, even from a very large one. It does not recover from a loss of productivity until productivity itself comes back.",
        "Ask of each shock: does it change the position of the economy, or its steady state?",
        "Income per person does not measure the whole cost of a disaster.",
    ],
    ("A small country loses half of its doctors, engineers, and teachers, because they move abroad. No building is damaged. Is this more like the earthquake or more like the civil war?",
     "It depends on how fast the country can train new ones. The people take skills with them, so output falls more than after an ordinary loss of workers. If schools and universities still work, human capital can be built again, as machines after an earthquake. If they lose their teachers too, productivity stays low, and the loss looks like the one after the civil war."),
))

STORIES.append(Story(
    "do-poor-countries-catch-up",
    "Two poor countries: why does only one of them catch up?",
    "Two economies start with the same capital, and one of them hardly grows. Then ask the same question to 110 real countries.",
    ["solow", "convergence"],
    ["5", "E"],
    "Two countries are equally poor today. Fifty years later, one of them is rich and the other one is not. It is easy to tell a story afterwards. In this lesson you use a model to say **before** what will happen, and then you check the rule with real countries.",
    [
        ("The same start", """Islandia and Mainland both have a capital per person of 1. Islandia invests 40 percent of its output, and Mainland invests 15 percent.

**Predict:** both are poor. Do both grow fast?""",
         'islandia = pm.solow(k0=1)\nmainland = pm.solow(k0=1, s=0.15, name="Mainland")\nislandia.compare(mainland).plot()',
         "No. After 30 years, output per person is ⟦after(pm.solow(k0=1), 'y', 30) : 2⟧ in Islandia, and ⟦after(pm.solow(k0=1, s=0.15), 'y', 30) : 2⟧ in Mainland. Both began with 1."),
        ("How far is the steady state?", """The table shows where the two economies stand today and where they are going.

**Predict:** in which country is capital per person farther below its steady state? How large is $k^*$ in Mainland?""",
         'islandia.compare(mainland).table("k", "g_k", "k*", "y*")',
         "In Islandia. The steady state of Mainland is a capital per person of ⟦pm.solow(s=0.15)['k*'] : 1⟧, and the one of Islandia is 8. Mainland is poor, and it is also close to the end of its road. A country grows fast when it is far below **its own** steady state, and not because it is poor."),
        ("A poor country that grows faster than a poorer one", """Now Mainland has less capital than Islandia: 0.5 and not 1.

**Predict:** Mainland is the poorer country. Does it grow faster?""",
         'poorer = pm.solow(k0=0.5, s=0.15, name="Mainland")\nislandia.compare(poorer).table("k", "g_k", "k*")',
         "No. In year 0, capital grows by ⟦100 * (0.4 * 1 - 0.1) : 0⟧ percent a year in Islandia and by ⟦100 * (0.15 * 0.5 ** (1/3) / 0.5 - 0.1) : 0⟧ percent in Mainland. So the simple rule, that poor countries grow faster, can fail even in this simple model."),
        ("Countries that are alike", """Now real countries. The horizontal axis shows GDP per person in the first year, and the vertical axis shows growth since then. The orange points are the 24 countries that joined the OECD by 1973.

**Predict:** in which group does the rule hold, in the orange group or among all countries?

**Try this:** find a poor country that grew very fast, and a poor country that did not grow at all.""",
         'pm.solow().plot("convergence", country="South Korea")',
         "In the orange group. These countries have similar investment rates, laws, and technologies, so their steady states are close to each other. For them, poorer means farther below the steady state. Among all countries, poorer can also mean a lower steady state. Be careful with this group: countries joined it because they were rich already or because they grew fast, so it was not chosen by chance."),
        ("Has something changed?", """The next graph has a line through 84 countries. **Play** moves the first year from 1960 to 2000 and beyond.

**Predict:** did the poor countries begin to catch up at some time?""",
         'pm.convergence().plot("countries", country="India")',
         "Since about 2000, the poorer countries grew faster on average. From 1960 to 2019, the line is almost flat. The model cannot say why this changed. It says where to look: at what moved the steady states of poor countries, such as better policies, more trade, or more schooling."),
        ("Patience", """Suppose that everything is right: the same steady state and a gap of three quarters.

**Predict:** after how many years is an economy that starts at one quarter of the output of its steady state above 90 percent of it?""",
         "pm.convergence(start=0.25).table(years=50, every=5)",
         "After about ⟦next(t for t, y in enumerate(pm.convergence(start=0.25).simulate(years=80).data['y']) if y >= 0.9) : 0⟧ years. This is the fast case, in which the share of capital is one third. With a share of three quarters, convergence has the speed of 2 percent a year that studies find for countries with the same steady state. Then it takes about ⟦round(next(t for t, y in enumerate(pm.convergence(start=0.25, alpha=0.75).simulate(years=200).data['y']) if y >= 0.9), -1) : 0⟧ years, and only when nothing goes wrong on the way."),
    ],
    ("The growth rate of capital is investment per unit of capital, minus depreciation. Capital has diminishing returns, so this rate falls when capital rises. It is zero in the steady state, and each country has its own.", ["pm.solow()", "pm.convergence()"]),
    [
        "Growth depends on the distance to the own steady state.",
        "Similar countries converge to similar incomes. Different countries do not have to.",
        "To help a poor country grow for a long time, change its steady state.",
    ],
    ("Country A is poor and has grown by 7 percent a year for ten years. Country B is equally poor and grows by 1 percent. An investor says that B must be next, because poor countries catch up. What would you ask?",
     "Ask what the steady state of B is. If its investment rate, its schools, and its productivity have not changed, slow growth can mean that B is already near its steady state. Fast growth would need a change that moves this steady state up."),
    "110 countries",
    [PWT, PWT10],
))

STORIES.append(Story(
    "machines-or-schools",
    "Machines or schools: where should a country invest?",
    "The same five points of output for machines or for education. Which one pays more, and how long does it take?",
    ["augmented_solow", "development_accounting"],
    ["D", "F"],
    "The parliament of Islandia has 5 percent of output to spend each year. One party wants new ports and factories. The other one wants better schools. Both say that their plan pays more. In this lesson you add people with skills to the model of growth, and you let the two plans compete.",
    [
        ("Two plans", """Today Islandia invests 20 percent of its output in machines and 10 percent in education. The first plan raises machines to 25 percent, and the second one raises education to 15 percent. Both plans cost the same.

**Predict:** which plan gives more output in the long run?""",
         'machines = pm.augmented_solow().change(s_K=0.25, name="Machines")\nschools = pm.augmented_solow().change(s_H=0.15, name="Schools")\nmachines.compare(schools).plot()',
         "Schools. Output per effective worker rises from ⟦pm.augmented_solow()['y*'] : 1⟧ to ⟦pm.augmented_solow(s_K=0.25)['y*'] : 1⟧ with more machines, and to ⟦pm.augmented_solow(s_H=0.15)['y*'] : 1⟧ with more education. This does not mean that schools are always better. Both kinds of capital have the same weight in this model, but Islandia has less human capital, so there the next unit is worth more."),
        ("What if schools were already good?", """Now Islandia invests 20 percent in people and 10 percent in machines. The parliament again has 5 points of output.

**Predict:** which plan wins this time?""",
         'before = pm.augmented_solow(s_K=0.1, s_H=0.2, name="Before")\nmachines = before.change(s_K=0.15, name="Machines")\nschools = before.change(s_H=0.25, name="Schools")\nbefore.compare(machines, schools).table("s_K", "s_H", "y*")',
         "Machines. Each kind of capital has diminishing returns, so the scarce one brings more. The right question is not which kind is better. It is which one is missing."),
        ("One helps the other", """**Predict:** the plan for schools does not pay for a single machine. Does the stock of machines change?""",
         "pm.augmented_solow().change(s_H=0.15).plot(steps=True)",
         "Yes, it rises. People with more skills produce more, and Islandia invests the same share of a larger output in machines. In the new steady state, machines per effective worker are ⟦100 * (pm.augmented_solow(s_H=0.15)['k*'] / pm.augmented_solow()['k*'] - 1) : 0⟧ percent higher."),
        ("When does it pay?", """A member of parliament wants to win the next election, in four years.

**Predict:** how much of the gain has arrived after 4 years, and how much after 40 years?""",
         'pm.augmented_solow().change(s_H=0.15).table("y", years=80, every=4)',
         "After 4 years, only ⟦100 * (after(pm.augmented_solow().change(s_H=0.15), 'y', 4) - pm.augmented_solow()['y*']) / (pm.augmented_solow(s_H=0.15)['y*'] - pm.augmented_solow()['y*']) : 0⟧ percent of the gain has arrived, and after 40 years it is ⟦100 * (after(pm.augmented_solow().change(s_H=0.15), 'y', 40) - pm.augmented_solow()['y*']) / (pm.augmented_solow(s_H=0.15)['y*'] - pm.augmented_solow()['y*']) : 0⟧ percent. Near the steady state, only about 2 percent of a gap closes each year. The plan for machines is equally slow in this model. Such plans need a parliament that thinks beyond the next election."),
        ("How large is the gap in schooling?", """In real countries, human capital is estimated from years of schooling and from the wages that schooling brings.

**Predict:** is the human capital of Kenya closer to one third or to two thirds of the American one? Is this enough to explain its income?""",
         'pm.development_accounting(country="Kenya").plot()',
         "It is ⟦100 * pm.development_accounting(country='Kenya')['h'] : 0⟧ percent. Workers in Kenya produce ⟦100 * pm.development_accounting(country='Kenya')['y'] : 0⟧ percent of the output of American workers, so schooling explains a part of the gap, and productivity explains more. This measure counts years in school, and it does not see how much a student learns in one year."),
    ],
    ("The model has two equations for two stocks. They look the same, with one investment rate for each. Output has an exponent for machines and one for people. Together they are two thirds, so there are still diminishing returns, but they are weaker than with machines alone.", ["pm.augmented_solow()"]),
    [
        "The kind of capital that is scarce brings the higher return.",
        "Human capital and machines support each other.",
        "Both kinds of investment pay late, so their costs come before their votes. In reality, schools can take even longer, because children first have to grow up.",
    ],
    ("A country doubles the years that children spend in school, and income does not rise. Give two reasons that fit this lesson, and one that the model leaves out.",
     "First, the time is too short, because the children do not work yet and convergence is slow. Second, productivity may have fallen at the same time. The model leaves out quality: more years in school do not add human capital when students learn little in them. It also assumes that people with skills find work in which they can use them."),
    "Kenya and other countries",
    [PWT],
))

STORIES.append(Story(
    "why-is-anybody-unemployed",
    "Why is anybody unemployed in good times?",
    "Start with a job for everybody, and watch unemployment come back. Then find out which kind of unemployment a policy can reach.",
    ["bathtub", "labor_market", "okun_law"],
    ["7", "9"],
    "Imagine that everybody in Islandia has a job this morning. How many people are without one next year? In this lesson you see that unemployment has different reasons. Each reason has its own picture, and a policy that works for one of them does nothing for another one.",
    [
        ("A job for everybody", """In month 0, nobody is unemployed. Each month, 1 percent of the workers lose or leave their job, and 20 percent of the unemployed find one.

**Predict:** does unemployment stay at zero?""",
         "pm.bathtub(u0=0).plot()",
         "No. After about a year, it is close to ⟦100 * pm.bathtub()['u*'] : 1⟧ percent, and there it stays. In every month, some people are between two jobs. This is the **natural rate**, and it exists in the best of times."),
        ("Two countries with the same number", """In the first country, few people lose their job: 0.5 percent each month. In the second country, the unemployed find a job quickly: 40 percent each month.

**Predict:** which of the two countries has the lower natural rate?""",
         'calm = pm.bathtub(u0=None, s=0.005, name="Few lose a job")\nfast = pm.bathtub(u0=None, f=0.4, name="Many find a job")\ncalm.compare(fast).table("s", "f", "u*")',
         "Both have the same rate, ⟦100 * pm.bathtub(s=0.005)['u*'] : 1⟧ percent. But life is not the same. In the first country, an unemployed person needs ⟦1 / 0.2 : 0⟧ months to find a job on average. In the second one, more people lose their job, and they need only ⟦1 / 0.4 : 1⟧ months. One number can hide two very different labor markets."),
        ("A crisis", """A crisis hits both flows. Twice as many people lose their job, 2 percent, and only 10 percent of the unemployed find one.

**Predict:** how high does unemployment go? How many months does it take to go most of the way?""",
         'pm.bathtub(u0=None).change(s=0.02, f=0.1).plot("path")',
         "It moves toward ⟦100 * pm.bathtub(s=0.02, f=0.1)['u*'] : 0⟧ percent. After 6 months it is ⟦100 * after(pm.bathtub(u0=None).change(s=0.02, f=0.1), 'u', 6) : 0⟧ percent, and after a year ⟦100 * after(pm.bathtub(u0=None).change(s=0.02, f=0.1), 'u', 12) : 0⟧ percent. If the crisis ends earlier, unemployment never arrives at this number."),
        ("A wage that is too high", """Now another reason. A law says that nobody can earn less than 60, and the wage of the market is 55.

**Predict:** how many people have no job because of this law? Did all of them lose a job that they had before?""",
         "pm.labor_market().change(w_bar=60).plot(steps=True)",
         "At 60, firms hire 40 people, and 50 people want to work, so 10 people find no job. Only 5 of them had one before. The other 5 begin to look for work, because the wage is attractive. In other markets, where one firm has power over wages, a minimum wage does not have to cost jobs. The model leaves this out."),
        ("Will a website for jobs help?", """The government pays for a website on which firms and workers find each other faster.

**Predict:** does it help the people of the crisis of Section 3? And the people of Section 4?""",
         "pm.bathtub(u0=None, s=0.02, f=0.1).change(f=0.2).plot(steps=True)",
         "In the crisis, it helps: the natural rate falls from ⟦100 * pm.bathtub(s=0.02, f=0.1)['u*'] : 0⟧ to ⟦100 * pm.bathtub(s=0.02)['u*'] : 0⟧ percent. In Section 4, it does not help, because there are fewer jobs than people who want one. First find the reason, and then choose the policy."),
        ("Natural and cyclical", """In real data, both kinds are mixed. The vertical axis shows unemployment above its natural rate, and the horizontal axis shows short-run output. Each point is a year of the United States.

**Predict:** in 2009, unemployment was 9.3 percent. How much of this was natural?""",
         'pm.okun_law().plot("united states")',
         "The natural rate was about ⟦pm.data('united states').set_index('year').natural_unemployment[2009] : 1⟧ percent, so about ⟦pm.data('united states').set_index('year').unemployment[2009] - pm.data('united states').set_index('year').natural_unemployment[2009] : 0⟧ points came from the recession. More spending can bring these people back to work. It cannot bring unemployment to zero."),
    ],
    ("The bathtub model has one equation: people who lose a job flow in, and people who find one flow out. When both flows are equal, the rate stands still. The natural rate is the job separation rate divided by the sum of the separation rate and the job finding rate, so only the ratio of the two rates matters.", ["pm.bathtub()", "pm.okun_law()"]),
    [
        "A low and stable unemployment rate still hides large flows in both directions.",
        "Unemployment can come from search, from a wage above the market, or from a recession.",
        "A policy helps only against its own kind of unemployment.",
    ],
    ("After a recession, output is back at its potential, but unemployment is still two points higher than before. Name a change in the bathtub model that could explain this, and a policy that fits.",
     "The job finding rate may have fallen, for example because the unemployed have skills that firms no longer need, or live far from the new jobs. Then the natural rate itself is higher, and more spending would raise inflation instead of employment. Training, or help with moving, fits better."),
    "United States since 1960",
    [US],
))

STORIES.append(Story(
    "who-pays-when-money-is-printed",
    "Who pays when a government prints money?",
    "A deficit without taxes and without loans. Follow the bill until you find the people who pay it.",
    ["seigniorage", "quantity_theory", "fisher"],
    ["8"],
    "The government of Islandia needs money for 4 percent of GDP. It does not want to raise taxes, and no bank gives it a loan. So the central bank prints the money. Nobody receives a bill. In this lesson you look for the people who pay.",
    [
        ("It seems to work", """The curve shows how much the government can buy with new money, for every rate of money growth.

**Predict:** how much inflation does a deficit of 4 percent of GDP need: 4 percent, about 20 percent, or more than 80 percent?""",
         "pm.seigniorage().change(sigma=4).plot()",
         "⟦pm.seigniorage(sigma=4)['π'] : 0⟧ percent a year. People hold only a small part of their income as cash, about one twelfth of GDP. So the government has to take a large part of the value of this cash each year."),
        ("A little more", """An election is near, and the deficit rises step by step.

**Predict:** at 4 percent of GDP, inflation is about 87 percent. How high is it at 7 percent?""",
         'pm.seigniorage(sigma=4).change(sigma=7).plot("inflation")',
         "⟦pm.seigniorage(sigma=7)['π'] : 0⟧ percent. Each additional point of the deficit costs more inflation than the one before. At 8.3 percent of GDP, the road ends: no rate of inflation is high enough."),
        ("Prices in the shops", """The money supply now grows by 90 percent a year, and real GDP grows by 3 percent.

**Predict:** a loaf of bread costs 1 coin today. What does it cost after 5 years?""",
         'pm.quantity_theory(g_M=90).plot("price level")',
         "About ⟦after(pm.quantity_theory(g_M=90), 'P*', 5) / after(pm.quantity_theory(g_M=90), 'P*', 0) : 0⟧ coins. The government got real things for its new money, and the money of everybody else lost its value."),
        ("The first who pay", """A family keeps its savings in cash. Cash pays no interest.

**Predict:** inflation is 80 percent. How much of its savings does the family lose in one year?""",
         "pm.fisher(i=0).change(pi=80).plot()",
         "The simple rule says a real rate of ⟦pm.fisher(i=0, pi=80)['R'] : 0⟧ percent. With such large numbers, the exact loss is smaller: 100 coins buy what 56 coins bought before, so the family loses 44 percent. This is the **inflation tax**. Rich families hold only a small share of their wealth in cash, and they can buy land or foreign money. So the tax takes a larger share from the poor."),
        ("Others win", """A farmer has a loan with an interest rate of 10 percent. When the contract was made, everybody expected an inflation of 5 percent. Now it is 40 percent.

**Predict:** is the farmer happy? Who is not?""",
         "pm.fisher(i=10, pi_e=5).change(pi=40).plot()",
         "The farmer expected a real rate of 5 percent. By the simple rule it is ⟦pm.fisher(i=10, pi=40)['R'] : 0⟧ percent, and exactly it is ⟦100 * (1.1 / 1.4 - 1) : 0⟧ percent. The farmer pays back with coins that are worth much less. The lender loses the same amount. The largest borrower of the country is the government itself."),
        ("People run away from money", """People learn. They spend their wages on the day on which they receive them, so each coin changes hands more often: velocity rises from 12 to 16.

**Predict:** the government still wants 4 percent of GDP. Is inflation higher or lower than before?""",
         "pm.seigniorage(sigma=4).change(V=16).plot(steps=True)",
         "Higher: ⟦pm.seigniorage(sigma=4, V=16)['π'] : 0⟧ percent, and not ⟦pm.seigniorage(sigma=4)['π'] : 0⟧. People hold less cash, so there is less to tax, and the rate has to rise. Higher inflation then makes people hold even less cash. This is how a high inflation can become a hyperinflation."),
        ("Real countries", """**Predict:** find Türkiye in the list. Is its point near the line of the quantity theory?""",
         'pm.quantity_theory().plot("countries", country="Türkiye")',
         "In Türkiye, the yearly growth of money was ⟦pm.data('money growth').set_index('country').money_growth['Türkiye'] : 0⟧ percent on average since 1990, and yearly inflation was ⟦pm.data('money growth').set_index('country').inflation['Türkiye'] : 0⟧ percent. These are simple averages, so a few years of very high inflation count a lot. No country in the graph had very high inflation without fast money growth. The other direction is less strict: in Vietnam, the growth of money was ⟦pm.data('money growth').set_index('country').money_growth['Vietnam'] : 0⟧ percent on average, and inflation was only ⟦pm.data('money growth').set_index('country').inflation['Vietnam'] : 0⟧ percent, because the economy grew fast and people began to use much more money. Some of the most extreme cases are missing here, because the World Bank has no complete data for them."),
    ],
    ("Three equations stand behind this lesson. The first one says what new money can buy. The second one connects money with prices. The third one says what inflation does to a loan or to savings.", ["pm.seigniorage()", "pm.quantity_theory()", "pm.fisher()"]),
    [
        "Printing money is a tax on everybody who holds it.",
        "The tax rate is inflation. The tax base is the cash of the people, and it becomes smaller when the rate rises.",
        "Surprising inflation moves wealth from lenders to borrowers.",
    ],
    ("A government ends a high inflation. It stops printing money, and it cuts the deficit to zero. A year later, inflation is low, but many firms with old loans are bankrupt. Use the Fisher equation to explain why.",
     "The old loans have a high nominal rate, because everybody expected high inflation. When inflation falls to a low number, the real rate of these loans is suddenly very high. Borrowers lose what the lenders gain. This is the mirror image of the farmer in Section 5."),
    "147 countries",
    [WDI],
))

# The short run -------------------------------------------------------------------------------------

STORIES.append(Story(
    "what-does-a-recession-buy",
    "What does a recession cost, and what does it buy?",
    "Lost jobs on one side, lower inflation on the other. Calculate the price of a disinflation, and compare it with the United States of 1980.",
    ["okun_law", "phillips_curve", "as_ad"],
    ["9", "12", "13"],
    "Inflation in Islandia is 8 percent, and people are angry. The central bank says that it can bring inflation down to 2 percent, but that this will hurt. How much does it hurt, and who feels it? In this lesson you put a price on lower inflation.",
    [
        ("The cost in jobs", """The central bank raises its interest rate, and output falls to 3 percent below potential.

**Predict:** unemployment was 5 percent. How high is it now?""",
         "pm.okun_law().change(Y_tilde=-3).plot()",
         "⟦pm.okun_law(Y_tilde=-3)['u'] : 1⟧ percent. Each percent of lost output adds half a point to unemployment. In a country with 10 million workers, this is 150,000 people more without a job."),
        ("What it buys", """With output 3 percent below potential, firms find fewer buyers, and they raise their prices by less than last year.

**Predict:** inflation starts at 8 percent. After how many years is it 2 percent?""",
         'pm.phillips_curve(pi_start=8, years=4).change(Y_tilde=-3).plot("path")',
         "After four years: inflation is ⟦after(pm.phillips_curve(pi_start=8, Y_tilde=-3), 'π', 1) : 1⟧, ⟦after(pm.phillips_curve(pi_start=8, Y_tilde=-3), 'π', 2) : 1⟧, ⟦after(pm.phillips_curve(pi_start=8, Y_tilde=-3), 'π', 3) : 1⟧, and ⟦after(pm.phillips_curve(pi_start=8, Y_tilde=-3), 'π', 4) : 1⟧ percent. The whole cost is four times 3 percent, so 12 percent of the output of one year."),
        ("Fast or slow?", """One adviser wants a deep and short recession: 6 percent for two years. Another one wants a mild and long one: 1.5 percent for eight years.

**Predict:** which of them loses less output in total?""",
         'fast = pm.phillips_curve(pi_start=8, Y_tilde=-6, years=2, name="Deep and short")\nslow = pm.phillips_curve(pi_start=8, Y_tilde=-1.5, years=8, name="Mild and long")\nfast.compare(slow).plot()',
         "Both lose 12 percent. In this model, only the sum counts. But people can disagree about the better choice: the deep recession puts more people out of work at the same time, and the mild one keeps inflation high for longer."),
        ("The recovery is part of the plan", """In a real disinflation, the central bank does not choose output directly. It lowers its inflation target from 8 to 2 percent, and then it follows its rule.

**Predict:** in which year is the recession deepest? When is inflation close to 2 percent?

**Try this:** press **Next**, and follow both curves year by year.""",
         "pm.as_ad(pi_bar=8, nu=0.5).change(pi_bar=2).plot(steps=True)",
         "The recession is deepest in year 1, with ⟦after(pm.as_ad(pi_bar=8, nu=0.5).change(pi_bar=2), 'Y_tilde', 1) : 0⟧ percent. The AD curve shifts down once, and then the AS curve follows it year by year, because people learn that inflation is lower. Inflation arrives slowly: it is ⟦after(pm.as_ad(pi_bar=8, nu=0.5).change(pi_bar=2), 'π', 6) : 1⟧ percent in year 6 and ⟦after(pm.as_ad(pi_bar=8, nu=0.5).change(pi_bar=2), 'π', 10) : 1⟧ percent in year 10. All losses together are again 12 percent."),
        ("The United States of 1980", """In 1980, inflation in the United States was 13.5 percent. The central bank raised its interest rate very far. The table shows what followed.

**Predict:** add up the lost output of the three years from 1981 to 1983. How much output did each point of lower inflation cost?""",
         'us = pm.data("united states").set_index("year")\nus.loc[1979:1984, ["short_run_output", "inflation", "unemployment"]].round(1)',
         "The three years add up to ⟦-pm.data('united states').set_index('year').short_run_output.loc[1981:1983].sum() : 0⟧ percent of the output of one year. Inflation fell from ⟦pm.data('united states').set_index('year').inflation[1980] : 1⟧ percent in 1980 to ⟦pm.data('united states').set_index('year').inflation[1983] : 1⟧ percent in 1983. So each point cost about ⟦-pm.data('united states').set_index('year').short_run_output.loc[1981:1983].sum() / (pm.data('united states').set_index('year').inflation[1980] - pm.data('united states').set_index('year').inflation[1983]) : 1⟧ percent of output. This number is called the **sacrifice ratio**. In the model of this lesson, it is 2."),
        ("Is the line of the model right?", """The number of the model depends on one slope, the sensitivity of inflation to output.

**Predict:** move **nu** until the line fits the points of all years. Does lower inflation become cheaper or more expensive than with 0.5?""",
         'pm.phillips_curve().plot("united states")',
         "The best line has a slope of about 0.35, so inflation reacts less, and one point would cost almost 3 percent of output. From 1981 to 1983, it was cheaper. The price of oil also fell in those years, and people began to believe the central bank."),
    ],
    ("Two rules connect output with the things that people feel. Okun connects it with jobs, and Phillips connects it with prices. Together they give the price of lower inflation: one point costs $1/\\bar{\\nu}$ percent of output.", ["pm.okun_law()", "pm.phillips_curve()"]),
    [
        "Lower inflation costs output when people expect the inflation of last year.",
        "In this model, a fast and a slow disinflation cost the same in total, and the cost falls on different people.",
        "When people believe the central bank, the cost can be smaller.",
    ],
    ("A central bank lowers inflation from 6 to 2 percent, and there is almost no recession. Is the Phillips curve wrong?",
     "Not necessarily. Expected inflation may have fallen at once, because people believed the new target, so the curve shifted down without a recession. Or a good supply shock, such as cheaper energy, helped. The curve of this lesson assumes that people always expect the inflation of last year."),
    "United States since 1961",
    [US],
))

STORIES.append(Story(
    "you-set-the-interest-rate",
    "You set the interest rate",
    "You are the central bank of Islandia. Bad news arrives, inflation moves, and your information is wrong.",
    ["is_curve", "is_mp", "phillips_curve", "mistaken_recession", "as_ad", "taylor_rule", "money_market"],
    ["9", "11", "12", "13"],
    "Tomorrow at ten, you announce the interest rate of Islandia. You have one number, and millions of people react to it. In this lesson you begin with an easy decision. Then somebody takes away your best information, one piece after another.",
    [
        ("Bad news", """A foreign customer cancels large orders. At the interest rate of today, 5 percent, output would be 3 percent below potential.

**Your task:** move **R** until output is back at potential.""",
         "pm.is_curve().change(a=-3).plot()",
         "A real interest rate of 3.5 percent. The order from abroad does not come back. But loans are cheaper now, so firms build and families buy, and this fills the gap."),
        ("But you do not set this rate", """Your button does not say **real interest rate**. It sets the nominal rate $i$, which is 7 percent today, and inflation is 2 percent.

**Predict:** which nominal rate gives a real rate of 3.5 percent?""",
         "pm.is_mp(a=-3).change(i=5.5).plot(steps=True)",
         "5.5 percent. The MP curve shifts down, the economy moves along the IS curve, and output is ⟦pm.is_mp(a=-3, i=5.5)['Y_tilde'] : 0⟧. This works because inflation is slow. If prices reacted at once, a new nominal rate would change only prices."),
        ("You do nothing", """A year later, all is quiet, and your rate is 7 percent again. Then inflation rises from 2 to 4 percent. You do not want to scare anybody, so you leave the rate at 7 percent.

**Predict:** is your policy now the same as before, looser, or tighter?""",
         "pm.is_mp().change(pi=4).plot(steps=True)",
         "Looser. The real rate falls from 5 to ⟦pm.is_mp(pi=4)['R'] : 0⟧ percent, loans become cheap, and output rises to ⟦pm.is_mp(pi=4)['Y_tilde'] : 0⟧ percent above potential. This boom raises inflation further. Doing nothing was a decision."),
        ("How much is enough?", """**Predict:** inflation is 4 percent. Is a nominal rate of 9 percent enough to bring inflation down, or does it only stop the boom?""",
         "pm.is_mp(pi=4).change(i=10).plot(steps=True)",
         "With 9 percent, the real rate is 5 percent, so output is at potential, and inflation stays at 4 percent. To bring it down, you need more, for example 10 percent. Then output is ⟦pm.is_mp(pi=4, i=10)['Y_tilde'] : 0⟧ percent. When inflation rises by one point, a central bank has to raise its rate by **more** than one point. This is called the Taylor principle."),
        ("Your information is wrong", """Back to the bad news of Section 1. You cut your rate to 5.5 percent, so the real rate is 3.5 percent, and you keep the real rate there. But the customer changed its mind, and the orders arrived after all. You learn this only four years later.

**Predict:** what happens to inflation in these four years?""",
         'boom = pm.is_mp(i=5.5)["Y_tilde"]\npm.phillips_curve(years=4).change(Y_tilde=boom).plot("path")',
         "Output is ⟦pm.is_mp(i=5.5)['Y_tilde'] : 0⟧ percent above potential in each year, so inflation climbs from 2 to ⟦after(pm.phillips_curve(Y_tilde=3), 'π', 4) : 0⟧ percent. If you kept the nominal rate at 5.5 percent, the real rate would fall each year, as in Section 3, and inflation would rise even faster. A central bank never sees short-run output today. It sees old numbers, and it corrects them later."),
        ("A mistake that grows", """Short-run output is the distance from **potential** output, and nobody can see potential output. It grew by 3.5 percent a year for a long time. Now it grows by 2.5 percent, and nobody tells you. Output falls below the old path, so you see a recession, and you close one half of it with a lower rate.

**Predict:** is output really below potential? What happens to inflation?""",
         "pm.mistaken_recession().plot()",
         "No, it is above potential, and a little more every year. You fight a recession that does not exist. Inflation climbs from 2 to ⟦after(pm.mistaken_recession(), 'π', 7) : 0⟧ percent in seven years. Many economists think that this mistake is one reason for the high inflation of the 1970s. Inflation that rises while you see a recession is the warning."),
        ("Give the button to a rule", """A rule can react to something that you do see: inflation. The rule raises the real rate when inflation is above its target of 2 percent. In the next graph, the orders fall by 3 percent, for three years.

**Predict:** the rule knows nothing about the orders. Does it still help?""",
         'pm.as_ad(years=3).change(a=-3).plot("interest rate")',
         "Yes, but only in part. Lower orders reduce inflation, and the rule lowers the rate in the same year. So output in year 1 is ⟦after(pm.as_ad(years=3, a=-3), 'Y_tilde', 1) : 1⟧ percent, and not −3 percent. The rule does not close the whole gap, because it reacts to inflation and not to the orders. When the orders come back, output is above potential for some time. A rule makes smaller mistakes than a person who guesses wrong, and it is less exact than a person who guesses right."),
        ("What a real central bank did", """In 2022, prices in the United States rose faster than in the 40 years before. The next graph shows what a well-known rule would have asked for, part by part. The dashed line is what the central bank did, on average over the year.

**Predict:** was the central bank faster or slower than the rule?""",
         'pm.taylor_rule(country="United States", year=2022).plot("parts")',
         "Slower. The rule asks for ⟦pm.taylor_rule(country='United States', year=2022)['i'] : 1⟧ percent, and the average rate was 1.7 percent. In 2023, the rate was ⟦float(pm.taylor_rule(country='United States', year=2023).actual) : 1⟧ percent, closer to the rule. Was this a mistake? You see the corrected data of today, and the central bank saw the first numbers. Many people also expected that inflation would go away by itself."),
        ("Behind the button", """How does your button work? You cannot order the banks of Islandia to lend at 5 percent. But you are the only one who can create money, and people hold more money when the interest rate is low. Today, before a long holiday, everybody wants more cash.

**Predict:** what do you have to do so that the interest rate stays at 5 percent?""",
         "pm.money_market(i=5).change(m_0=12).plot(steps=True)",
         "You supply the money that people want: ⟦pm.money_market(i=5, m_0=12)['M_s'] : 0⟧ units, and not 5. If you did nothing, the interest rate would rise to ⟦pm.money_market(m_0=12)['i'] : 0⟧ percent, because of a holiday. So you choose the interest rate, and the people of Islandia choose the amount of money."),
    ],
    ("Your decision goes through three equations: from the nominal to the real rate, from the real rate to output, and from output to inflation. The rule closes the circle, from inflation back to the interest rate.", ["pm.is_mp()", "pm.phillips_curve()"]),
    [
        "What counts for output is the real rate, and the central bank can move it because inflation is slow.",
        "A constant nominal rate is not a neutral policy when inflation changes.",
        "Policy works with old and incomplete information, so a rule can be better than a clever guess.",
    ],
    ("The government asks you to keep the nominal rate at 3 percent for five years, so that firms can plan. What could happen when inflation rises by 2 points because of an oil shock?",
     "The real rate would fall by 2 points, which starts a boom. The boom raises inflation further, and the real rate falls again. The promise makes the economy unstable. Firms can plan their interest payments, but not their prices."),
))

STORIES.append(Story(
    "one-oil-shock-three-central-banks",
    "One oil shock, three central banks",
    "The same bad news and three answers: patient, normal, and strict. Which one is the best?",
    ["as_ad", "phillips_curve"],
    ["9", "12", "13"],
    "The price of oil jumps. In the same week, three countries have to decide. The first central bank is patient, because it fears a recession. The second one follows a normal rule. The third one is strict, because it fears inflation. In this lesson you follow them for ten years.",
    [
        ("What the shock does by itself", """Oil adds 3 points to inflation in year 1, and only then. Suppose that output stays at its potential.

**Predict:** the shock is over after one year. Is inflation back at 2 percent then?""",
         'pm.phillips_curve().simulate(years=5, o={1: 3}).plot("π")',
         "No. Inflation jumps to ⟦float(pm.phillips_curve().simulate(years=5, o={1: 3}).data['π'].loc[5]) : 0⟧ percent and stays there, because people expect the inflation of last year. Without a recession, nothing brings it back. So all three banks have the same problem: somebody has to pay."),
        ("The normal answer", """The second bank raises its real interest rate by half a point for each point of inflation above 2 percent.

**Predict:** which curve shifts in year 1? Does the other one ever move?""",
         "pm.as_ad().change(o=3).plot(steps=True)",
         "Only the AS curve moves: up in year 1, and then down again, a little each year. The economy moves along the AD curve. Output is ⟦after(pm.as_ad(o=3), 'Y_tilde', 1) : 1⟧ percent in year 1, and inflation is ⟦after(pm.as_ad(o=3), 'π', 1) : 1⟧ percent. High inflation in a recession is called **stagflation**."),
        ("Three banks", """The patient bank reacts with 0.1, the normal one with 0.5, and the strict one with 2.

**Predict:** who has the deepest recession in year 1? Who has the highest inflation in year 5?

**Try this:** the graph shows the strict bank and, dashed, the patient one. Move **m** to 0.5, and the solid line becomes the normal bank.""",
         'patient = pm.as_ad(m=0.1, o=3, name="Patient")\nnormal = pm.as_ad(m=0.5, o=3, name="Normal")\nstrict = pm.as_ad(m=2, o=3, name="Strict")\nstrict.compare(patient).plot()',
         "The strict bank has the deepest recession, ⟦after(pm.as_ad(m=2, o=3), 'Y_tilde', 1) : 1⟧ percent, and it is almost over in year 3. The patient bank has a recession of only ⟦after(pm.as_ad(m=0.1, o=3), 'Y_tilde', 1) : 1⟧ percent, but in year 5 inflation is still ⟦after(pm.as_ad(m=0.1, o=3), 'π', 5) : 1⟧ percent, and output is still below potential."),
        ("Who lost the most?", """**Predict:** add up the lost output of all years, until everything is over. Which bank has the largest sum?""",
         'losses = {one.name: one.simulate(years=200).data["Y_tilde"].sum() for one in (patient, normal, strict)}\npm.table(losses, title="Lost output of all years together (percent)", decimals=2)',
         "All three lose the same: 3 percent. The shock added 3 points to inflation. To remove each of these points, this economy has to lose 1 percent of output, early or late. The bank chooses **when** the bill is paid, and not how large it is."),
        ("Another shock", """Now the bad news is different: people buy less, and demand falls by 3 percent for one year.

**Predict:** is the strict bank again the one with the deepest recession?""",
         'patient = pm.as_ad(m=0.1, a=-3, name="Patient")\nstrict = pm.as_ad(m=2, a=-3, name="Strict")\nstrict.compare(patient).plot()',
         "No, the patient one has. The strict bank now has the mildest recession, ⟦after(pm.as_ad(m=2, a=-3), 'Y_tilde', 1) : 1⟧ percent, and also the most stable inflation. Lower demand pushes output and inflation in the same direction, so the answer that helps one of them also helps the other one. After an oil shock, they go in opposite directions, and the bank has to choose."),
        ("Look at the interest rate", """The strict bank reacts strongly to a small change.

**Predict:** after the fall in demand of 3 percent, does its nominal rate go below zero?""",
         'pm.as_ad(m=2).change(a=-3).plot("interest rate")',
         "It falls from 4 to ⟦after(pm.as_ad(m=2, a=-3), 'i', 1) : 1⟧ percent. With a shock a little more than twice this size, the rule would ask for a rate below zero, and people would rather hold cash. The next lesson begins there."),
    ],
    ("In the AD curve, look for $\\bar{m}$, the response of the bank. A strict bank has a flat AD curve: a small rise of inflation costs much output. A patient bank has a steep one.", ["pm.as_ad()"]),
    [
        "After an inflation shock, a central bank has to choose between output today and inflation tomorrow.",
        "In this model, the total loss is the same for all three, and only its timing is different.",
        "After a demand shock, there is no such choice. A strong answer helps both.",
    ],
    ("The people of a fourth country believe that their central bank always brings inflation back to 2 percent, so they expect 2 percent also in the year of the shock and after it. What happens to the AS curve in year 2? What does this mean for the lost output?",
     "Without the shock, the AS curve is back at its old place in year 2, because expected inflation never moved. So no recession is needed after year 1, and the total loss is smaller. This is why central banks care so much about what people believe."),
))

STORIES.append(Story(
    "what-can-a-bank-do-at-zero",
    "What can a central bank do at a rate of zero?",
    "The interest rate is at its limit, and output is still too low. Look for other ways out before prices begin to fall.",
    ["is_mp", "deflationary_spiral", "as_ad"],
    ["12", "13", "14"],
    "Islandia has low inflation and low interest rates, and everybody is content. Then a crisis comes. The central bank does what it always does, it cuts its rate, and after two weeks the rate is zero. Output is still falling. In this lesson you look for the tools that are left.",
    [
        ("The last cut", """Before the crisis, the nominal rate is 3 percent, inflation is 1 percent, and output is at potential. Then demand falls by 4 percent.

**Predict:** the bank cuts its rate from 3 to 0 percent. Is this enough?""",
         "pm.is_mp(i=3, pi=1, b=1, r_bar=2, a=-4).change(i=0).plot(steps=True)",
         "No. The real rate falls to ⟦pm.is_mp(i=0, pi=1, b=1, r_bar=2, a=-4)['R'] : 0⟧ percent, and output is still ⟦pm.is_mp(i=0, pi=1, b=1, r_bar=2, a=-4)['Y_tilde'] : 0⟧ percent. The bank needs a real rate of −2 percent. But cash pays zero, so nobody accepts a nominal rate far below zero. This is the **zero lower bound**."),
        ("What happens when you wait?", """A small gap of 1 percent does not sound dangerous. The bank leaves its rate at zero and waits.

**Predict:** does output come back by itself?""",
         "pm.deflationary_spiral(i_bar=0, a=-4, pi_start=1).plot()",
         "No, it becomes worse: output is ⟦after(pm.deflationary_spiral(i_bar=0, a=-4, pi_start=1), 'Y_tilde', 1) : 1⟧, ⟦after(pm.deflationary_spiral(i_bar=0, a=-4, pi_start=1), 'Y_tilde', 2) : 1⟧, and then ⟦after(pm.deflationary_spiral(i_bar=0, a=-4, pi_start=1), 'Y_tilde', 3) : 1⟧ percent. Weak demand lowers inflation. Lower inflation raises the real rate, and this weakens demand again. When prices fall, a loan becomes more expensive every year."),
        ("The first way out: the government", """The bank can do no more. But the government can buy more. It builds railways for 2 percent of GDP, so demand is −2 and not −4 percent.

**Predict:** does the spiral stop, or does it turn around?""",
         "pm.deflationary_spiral(i_bar=0, a=-4, pi_start=1).change(a=-2).plot()",
         "It turns around. Output is ⟦after(pm.deflationary_spiral(i_bar=0, a=-2, pi_start=1), 'Y_tilde', 1) : 0⟧ percent in year 1, inflation rises, and the real rate falls. At the zero lower bound, public spending is stronger than usual, because the central bank does not raise its rate against it. And now the bank has to be ready to raise its rate in time."),
        ("The second way out: the premium", """In a crisis, a firm pays more than the rate of the central bank, because banks fear that it cannot pay back. Here this risk premium is 3 points. The central bank lends directly to firms, and the premium falls to 1 point.

**Predict:** the policy rate is zero before and after. Does output change?""",
         "pm.is_mp(i=0, pi=1, b=1, r_bar=2, a=-2, f=3).change(f=1).plot(steps=True)",
         "Yes. The rate that firms pay falls by 2 points, and output rises from ⟦pm.is_mp(i=0, pi=1, b=1, r_bar=2, a=-2, f=3)['Y_tilde'] : 0⟧ to ⟦pm.is_mp(i=0, pi=1, b=1, r_bar=2, a=-2, f=1)['Y_tilde'] : 0⟧ percent. A bank at zero can still lower other interest rates. This is what central banks tried after 2008 when they bought bonds."),
        ("The third way out: a higher target", """Before the crisis, suppose that Islandia had an inflation of 3 percent, and not 1 percent.

**Predict:** the same fall in demand, and again a rate of zero. How large is output now?""",
         "pm.is_mp(i=0, pi=1, b=1, r_bar=2, a=-4).change(pi=3).plot(steps=True)",
         "It is ⟦pm.is_mp(i=0, pi=3, b=1, r_bar=2, a=-4)['Y_tilde'] : 0⟧ percent above potential. With an inflation of 3 percent, a nominal rate of zero is a real rate of −3 percent. So a little inflation gives the bank more room. This is one reason why most central banks have a target of about 2 percent, and not of zero. In the middle of a crisis, it is hard to make people believe in higher inflation."),
        ("How often does it happen?", """The next graph shows which nominal rate the usual rule asks for when demand is 5 percent lower for three years, and the target is 2 percent.

**Predict:** is the rate below zero in one of these years?""",
         'pm.as_ad(years=3, m=1).change(a=-5).plot("interest rate")',
         "Yes. In year 2, the rule asks for ⟦after(pm.as_ad(years=3, m=1, a=-5), 'i', 2) : 1⟧ percent, and in year 3 for ⟦after(pm.as_ad(years=3, m=1, a=-5), 'i', 3) : 1⟧ percent. The rule is a formula, and it does not know that zero is a limit. Here the normal rate is 4 percent. When it is lower, a smaller recession is enough to reach the limit."),
    ],
    ("In the MP curve, the real rate is the nominal rate minus inflation, plus the premium. A central bank usually moves the first term. At zero, only the other two are left, and the government can move $\\bar{a}$ in the IS curve.", ["pm.is_mp(f=0)", "pm.deflationary_spiral()"]),
    [
        "At a nominal rate of zero, falling inflation raises the real rate, and nothing stops a recession by itself.",
        "Public spending, lower risk premiums, and higher expected inflation still work.",
        "A small and stable inflation in good times is an insurance for bad times.",
    ],
    ("Prices in a country fall by 1 percent a year, and the nominal rate is zero. A politician says that this is wonderful, because everything becomes cheaper and loans cost nothing. What is missing?",
     "A loan costs 1 percent a year in goods, because it is paid back with money that buys more. Wages and incomes also fall with prices, and old debts do not. If people wait for lower prices, demand becomes even weaker. Falling prices are less of a problem when they come from higher productivity and incomes still grow."),
))

STORIES.append(Story(
    "which-shock-was-it",
    "Which shock was it?",
    "Three recessions and three different reasons. Be the detective, and then open the files of 1974, 1982, and 2009.",
    ["as_ad", "dsge", "phillips_curve"],
    ["9", "13", "15"],
    "Output in Islandia is 1 percent below potential. The newspaper wants to know who is to blame. The central bank says that it was the oil price. The unions say that people have no money to spend. A professor says that productivity fell. All three explain the recession. In this lesson you find the clue that separates them.",
    [
        ("Two suspects", """In the first story, demand falls. In the second one, the price of oil rises.

**Predict:** in both cases, output is 1 percent below potential in year 1. In which other number do the two stories differ?""",
         'demand = pm.as_ad(a=-2, name="Lower demand")\noil = pm.as_ad(o=2, name="Dearer oil")\ndemand.compare(oil).plot()',
         "In inflation. With lower demand, it falls to ⟦after(pm.as_ad(a=-2), 'π', 1) : 0⟧ percent, and with dearer oil it rises to ⟦after(pm.as_ad(o=2), 'π', 1) : 0⟧ percent. So the first clue is simple: **look at output and inflation together**. The same direction points to demand, and opposite directions point to supply."),
        ("Why does this clue work?", """Look at the diagram of the first suspect.

**Predict:** which curve shifts, and along which curve does the economy move?""",
         "pm.as_ad().change(a=-2).plot(steps=True)",
         "The AD curve shifts to the left, and the economy moves down along the AS curve. So output and inflation both fall. After an oil shock, the AS curve shifts up, and the economy moves along the AD curve, so inflation rises when output falls. When only one curve shifts, the economy moves along the other one. So the direction of output and inflation tells you which curve it was."),
        ("The third suspect", """Productivity falls by 5 percent: a trade route closes, or a new rule makes work slower.

**Predict:** the professor says that people are worth less to their firms. What happens to the real wage and to employment?""",
         "pm.dsge().change(A=0.95).plot(steps=True)",
         "Labor demand shifts down. The real wage falls to ⟦pm.dsge(A=0.95)['w*'] : 2⟧, employment falls to ⟦pm.dsge(A=0.95)['L*'] : 2⟧, and output falls by ⟦100 * (1 - pm.dsge(A=0.95)['Y*']) : 0⟧ percent. Output for each worker falls too. In this model, wages are flexible, so potential output falls together with output."),
        ("A look-alike", """Now a sales tax of 5 percent, with the old productivity.

**Predict:** employment and the wage of the workers are exactly as in the last graph. How can you see that it was not productivity?""",
         'before = pm.dsge(name="Before")\nproductivity = before.change(A=0.95, name="Productivity")\ntax = before.change(tau=0.05, name="Sales tax")\nbefore.compare(productivity, tax).table("L*", "w*", "Y*")',
         "Divide output by employment. With lower productivity, each worker makes less: ⟦pm.dsge(A=0.95)['Y*'] / pm.dsge(A=0.95)['L*'] : 3⟧ and not 1. With the tax, each worker makes even a little more, ⟦pm.dsge(tau=0.05)['Y*'] / pm.dsge(tau=0.05)['L*'] : 3⟧, because fewer workers share the same machines. So the second clue is output per worker. But look also at how many hours the machines run: when firms use their workers and machines less, output per worker falls too, without any loss of productivity."),
        ("Three real files", """Each point is one year of the United States. The horizontal axis shows short-run output, and the vertical axis shows the change of inflation.

**Predict:** 1974, 1982, and 2009 were bad years. In which of them did inflation rise? Which suspect fits each year?

**Try this:** choose each year in the list.""",
         'pm.phillips_curve().plot("united states")',
         "In 1974, inflation rose by ⟦pm.data('united states').set_index('year').change_of_inflation[1974] : 1⟧ points while output fell below potential: this was the oil shock. In 1982 and in 2009, inflation fell by about 4 points, which fits lower demand. In 1982, the central bank had raised its interest rate, and in 2009 a financial crisis had stopped spending. In 2009, the price of oil also fell sharply, so not all of the fall in inflation came from lower demand. The clue says which curve moved, and not who moved it."),
        ("Why does it matter?", """The central bank can answer with a stronger rule.

**Predict:** a strict bank, with m = 2, sees both recessions. In which case does it make the recession smaller?""",
         'normal = pm.as_ad(a=-2, name="Demand, normal bank")\nstrict = pm.as_ad(a=-2, m=2, name="Demand, strict bank")\noil = pm.as_ad(o=2, name="Oil, normal bank")\noil_strict = pm.as_ad(o=2, m=2, name="Oil, strict bank")\nnormal.compare(strict, oil, oil_strict).table("Y_tilde", "π")',
         "After lower demand, output is ⟦after(pm.as_ad(a=-2, m=2), 'Y_tilde', 1) : 1⟧ percent with the strict bank, and not ⟦after(pm.as_ad(a=-2), 'Y_tilde', 1) : 0⟧. After dearer oil, it is ⟦after(pm.as_ad(o=2, m=2), 'Y_tilde', 1) : 1⟧ percent, so the recession is deeper. The right medicine depends on the illness."),
    ],
    ("A detective needs a model, because the same symptom has several causes. The AD and the AS curve say how output and inflation move together. The labor market of the DSGE model says how employment and wages move together.", ["pm.as_ad()", "pm.dsge()"]),
    [
        "Output and inflation in the same direction point to demand. Opposite directions point to supply.",
        "Output per worker separates a loss of productivity from other reasons, as long as firms use their workers and machines as much as before.",
        "Two suspects can act at the same time, and then the clues are weaker.",
    ],
    ("In 2021 and 2022, inflation in many countries rose fast, output was above potential, and energy became expensive. Which suspects do you have? Which clue would you look for next?",
     "Inflation and output were both high, which points to strong demand. But inflation rose by more than such a boom usually brings, and expensive energy is a supply shock, so both suspects were probably at work. Look at the timing: when did energy prices rise, and did inflation fall again when they fell, while output stayed high? In the United States, inflation fell by almost 4 points in 2023 with output above potential."),
    "United States since 1961",
    [US],
))

# Decisions and policy ------------------------------------------------------------------------------

STORIES.append(Story(
    "would-you-spend-a-tax-rebate",
    "Would you spend a tax rebate?",
    "The government sends money to everybody. Some people spend all of it, others spend nothing, and both are right.",
    ["consumption", "life_cycle", "is_curve", "gdp_expenditure"],
    ["2", "11", "16"],
    "Islandia is in a recession. The government sends every household one coin and hopes that people run to the shops. The minister expects a boom, and the central bank expects nothing. In this lesson you visit three households before you decide who is right.",
    [
        ("The first household", """This household earns 1 today and will earn 5 in the future. It can borrow, so it already lives better than its income of today. Now the coin arrives.

**Predict:** how much of the coin does it spend today: all of it, half of it, or nothing?""",
         "pm.consumption().change(y_today=2).plot(steps=True)",
         "Half of it. Consumption today rises from ⟦pm.consumption()['c_today'] : 2⟧ to ⟦pm.consumption(y_today=2)['c_today'] : 2⟧. The household thinks about its whole life. One coin more is a gift for today and for the future, so it spreads the coin over both."),
        ("The first household reads the news", """The newspaper reports how the government pays for the coins: with a loan. In the future, every household has to pay a tax of 1.05, the coin plus interest.

**Predict:** how much does the household spend today now?""",
         "pm.consumption().change(y_today=2, y_future=5 - 1.05).plot(steps=True)",
         "Nothing. Its total wealth is ⟦pm.consumption(y_today=2, y_future=3.95)['X'] : 2⟧ as before, so its consumption does not change. It borrows ⟦-pm.consumption(y_today=2, y_future=3.95)['f_future'] : 2⟧ today, and not ⟦-pm.consumption()['f_future'] : 2⟧, so it has less to pay back later, and the difference is just enough for the tax. This is **Ricardian equivalence**: a tax cut that is paid later is no gift."),
        ("The second household", """This household has the same income, but no bank gives it a loan. So it consumes just what it earns.

**Predict:** it reads the same newspaper and knows about the future tax. What does it do with the coin?""",
         "pm.consumption(b_max=0).change(y_today=2, y_future=5 - 1.05).plot(steps=True)",
         "It spends the whole coin: consumption today rises from ⟦pm.consumption(b_max=0)['c_today'] : 0⟧ to ⟦pm.consumption(b_max=0, y_today=2, y_future=3.95)['c_today'] : 0⟧. For this household, the coin is the loan that no bank gave it. It wanted to consume more today all the time."),
        ("The third household", """This household is near retirement. It earns 5 today and only 2 in the future, so it saves.

**Predict:** it cannot borrow either. Does this matter? How much does it spend when the coin comes with the future tax?""",
         "pm.consumption(y_today=5, y_future=2, b_max=0).change(y_today=6, y_future=2 - 1.05).plot(steps=True)",
         "It does not matter, because this household does not want to borrow. Consumption today stays at ⟦pm.consumption(y_today=6, y_future=0.95, b_max=0)['c_today'] : 2⟧, so it behaves like the first household. So the income of a household does not tell you what it does with a coin. Ask whether it would like to borrow and cannot."),
        ("A rumor", """No coin arrives today. But the government promises one for the future, and people believe it. Another country gives the money, so nobody has to pay for the coin later.

**Predict:** does the first household spend more today? And the second one?""",
         'free = pm.consumption().change(y_future=6, name="Can borrow")\ntight = pm.consumption(b_max=0).change(y_future=6, name="Cannot borrow")\npm.consumption(name="No rumor").compare(free, tight).table("c_today", "c_future")',
         "The first household spends ⟦pm.consumption(y_future=6)['c_today'] - pm.consumption()['c_today'] : 2⟧ more today, before it has the money. The second one still consumes 1, its income of today, and has to wait. News about the future moves the spending of people who can borrow, and money in the hand moves the spending of people who cannot."),
        ("A whole life", """The first household looked at two periods. Now look at a whole life. This household earns 1 a year when it is young and old, and up to 7.5 in the middle of its life. It can borrow.

**Predict:** in which years does it save? How does its consumption change from age 20 to age 50?""",
         "pm.life_cycle().plot()",
         "It saves from about age 30 to 63, and its consumption does not change at all: it is ⟦pm.life_cycle()['C'] : 2⟧ in every year, the average income of its life. One coin more would be spread over 80 years, so the household would spend only a small part of it this year."),
        ("How much do households count?", """The minister hopes for the shops, because households buy so much. How large is their part in a real country?

**Predict:** which share of the GDP of the United States is consumption: one third, one half, or two thirds?""",
         'pm.gdp_expenditure(country="United States").plot()',
         "About two thirds: ⟦pm.gdp_expenditure(country='United States')['C'] : 0⟧ percent of GDP. So a small change in the plans of all households is a large change for the economy. If consumption rises by 1.5 percent, this is about 1 percent of GDP."),
        ("From one household to the economy", """The coins are worth 2 percent of GDP. People spend half of them, so the first round of spending is 1 percent of GDP. The shops then earn more, and their workers spend half of what they earn, and so on. This is the **multiplier**.

**Predict:** how much does output rise after all rounds?""",
         'pm.is_curve(x=0.5).change(a=1).plot("multiplier")',
         "By ⟦pm.is_curve(x=0.5, a=1)['Y_tilde'] : 0⟧ percent. If people save all the coins, the first round is zero, and nothing happens. If the first round is still 1 percent, but only one fifth of later income is spent, output rises by ⟦pm.is_curve(x=0.2, a=1)['Y_tilde'] : 2⟧ percent. In this graph, the central bank keeps its interest rate where it is. If it raises the rate against the boom, the effect is smaller. So the minister and the central bank can both be right: it depends on who receives the coins."),
    ],
    ("Total wealth is the key. A household that can borrow looks at all its income, today and in the future. The Euler equation says how it spreads this wealth. A household at its borrowing limit cannot follow the Euler equation, and it looks at the income of today.", ["pm.consumption()", "pm.is_curve(x=0.5)"]),
    [
        "People who can borrow spread a gift over many years, and save a tax cut that they have to pay back.",
        "People who would like to borrow and cannot spend it at once.",
        "A rebate moves the economy most when it goes to the second group.",
    ],
    ("A government has two plans for a recession. The first one sends the same amount to everybody. The second one pays more to people who lost their job. Both cost the same. Which plan raises spending more, and what do you assume?",
     "Probably the second one. Many people without a job have a low income today, expect more later, and cannot get a loan, so they spend what they receive. This assumes that the unemployed have few savings. A person with large savings who lost a job would behave like the first household."),
))

STORIES.append(Story(
    "how-far-does-an-interest-rate-reach",
    "How far does an interest rate reach?",
    "One decision of the central bank travels to a factory, to the stock market, and to a family. Who feels it most?",
    ["investment", "stock_price", "consumption", "is_curve"],
    ["11", "16", "17"],
    "The central bank of Islandia raises the real interest rate. In the evening news, this takes ten seconds. In this lesson you follow the decision to four places and ask in each of them: who changes a plan, and by how much?",
    [
        ("A factory", """A firm buys machines as long as each one earns more than it costs. The cost is the interest rate plus the wear of the machine. The rate rises from 2 to 5 percent.

**Predict:** how much capital does the firm want now: a little less, or about one third less?""",
         "pm.investment().change(R=0.05).plot(steps=True)",
         "About one third less: desired capital falls from ⟦pm.investment()['K*'] : 0⟧ to ⟦pm.investment(R=0.05)['K*'] : 2⟧. The user cost of a machine rises from ⟦100 * pm.investment()['uc'] : 0⟧ to ⟦100 * pm.investment(R=0.05)['uc'] : 0⟧ percent of its price. The firm stops buying new machines until enough old ones are worn out."),
        ("Machines that live long", """A computer wears out by 30 percent a year, and a bridge by 2 percent.

**Predict:** the rate rises from 2 to 5 percent in both cases. For which of them does demand fall more?""",
         'computer = pm.investment(d=0.3, name="Computer").change(R=0.05)\nbridge = pm.investment(d=0.02, name="Bridge").change(R=0.05)\npm.table(\n    {\n        "computer": 100 * (computer["K*"] / pm.investment(d=0.3)["K*"] - 1),\n        "bridge": 100 * (bridge["K*"] / pm.investment(d=0.02)["K*"] - 1),\n    },\n    title="Change of desired capital (percent)",\n    decimals=0,\n)',
         "For the bridge. Desired capital falls by ⟦100 * (1 - pm.investment(d=0.02, R=0.05)['K*'] / pm.investment(d=0.02)['K*']) : 0⟧ percent for bridges, and by only ⟦100 * (1 - pm.investment(d=0.3, R=0.05)['K*'] / pm.investment(d=0.3)['K*']) : 0⟧ percent for computers. For a thing that lives long, interest is a large part of the cost: one half for the bridge, and only one sixteenth for the computer. This is why houses and bridges react so strongly to the interest rate."),
        ("The stock market", """Two firms pay a dividend of 3. The dividend of the old one stays the same, and the dividend of the young one grows by 3 percent a year. The interest rate rises from 5 to 6 percent.

**Predict:** which share loses more of its value?""",
         'old = pm.stock_price(name="Old firm")\nyoung = pm.stock_price(g=0.03, name="Young firm")\npm.table(\n    {\n        "old firm, 5 percent": old["p_s"],\n        "old firm, 6 percent": old.change(R=0.06)["p_s"],\n        "young firm, 5 percent": young["p_s"],\n        "young firm, 6 percent": young.change(R=0.06)["p_s"],\n    },\n    title="The price of a share",\n    decimals=0,\n)',
         "The young one. The old share falls from ⟦pm.stock_price()['p_s'] : 0⟧ to ⟦pm.stock_price(R=0.06)['p_s'] : 0⟧, which is 17 percent. The young share falls from ⟦pm.stock_price(g=0.03)['p_s'] : 0⟧ to ⟦pm.stock_price(g=0.03, R=0.06)['p_s'] : 0⟧, which is 33 percent. Most dividends of the young firm lie far in the future, and the interest rate counts most there."),
        ("Is it a bubble?", """The price of a share is 100, its dividend is 3, and the interest rate is 5 percent. A friend says that this is a bubble, because 3 divided by 0.05 is only 60.

**Your task:** move **g** until the price is 100. What do the buyers believe?""",
         "pm.stock_price().plot()",
         "They believe that dividends grow by 2 percent a year. This is not absurd. So a high price alone does not prove a bubble. Ask instead whether the growth that the price needs is possible for many decades."),
        ("Two families", """The first family borrows: it earns 1 today and 5 in the future. The second one saves: it earns 5 today and 1 in the future. The interest rate for the many years between today and the future rises from 5 to 50 percent.

**Predict:** both read that saving pays more now. Do both consume less today?""",
         'borrower = pm.consumption(name="Borrower")\nsaver = pm.consumption(y_today=5, y_future=1, name="Saver")\nborrower.compare(\n    borrower.change(R=0.5, name="Borrower, high rate"), saver, saver.change(R=0.5, name="Saver, high rate")\n).table("c_today", "c_future")',
         "The borrower consumes ⟦100 * (1 - pm.consumption(R=0.5)['c_today'] / pm.consumption()['c_today']) : 0⟧ percent less today. The saver changes almost nothing today, ⟦100 * (1 - pm.consumption(y_today=5, y_future=1, R=0.5)['c_today'] / pm.consumption(y_today=5, y_future=1)['c_today']) : 0⟧ percent, and has much more in the future. A higher rate makes saving more attractive, and it also makes savers richer, so the two effects work against each other."),
        ("All together", """The IS curve adds up what everybody does. Its slope says how far output falls when the real rate rises by one point. In the next graph, the real rate is 6 percent, one point above the marginal product of capital, and people begin to take larger loans for their houses.

**Predict:** in a country where most people have large loans, is the curve flatter or steeper?""",
         "pm.is_curve(b=1, R=6).change(b=3).plot(steps=True)",
         "Flatter: the same rise of the rate takes away ⟦-pm.is_curve(b=3, R=6)['Y_tilde'] : 0⟧ percent of output, and not ⟦-pm.is_curve(b=1, R=6)['Y_tilde'] : 0⟧ percent. The number $\\bar{b}$ of the IS curve is a summary of factories, houses, and families. It is different in each country, and it can change over time."),
    ],
    ("One idea stands behind the firm and the share: a machine, a share, and a bank account have to give the same return. The Euler equation gives the plan of a family. The IS curve is the sum of all these decisions.", ["pm.investment()", "pm.stock_price()", "pm.is_curve()"]),
    [
        "The interest rate matters most for things that live long and for incomes that come late.",
        "Borrowers react more than savers.",
        "The slope of the IS curve is a summary of many different reactions.",
    ],
    ("The central bank raises its rate, and the price of houses falls, but the sales of refrigerators hardly change. A year later, sales of refrigerators fall too. Explain both facts.",
     "A house lives very long, so the interest rate is a large part of its cost, and demand reacts at once. A refrigerator is cheap and wears out faster, so the direct effect is small. The later fall comes from income: builders lose their work and spend less, and people who do not buy a house do not need a new refrigerator. This is the multiplier."),
))

STORIES.append(Story(
    "can-a-government-borrow-forever",
    "Can a government borrow forever?",
    "One government has deficits every year and is safe. Another one owes less and is in danger. Find the difference.",
    ["government_debt"],
    ["18"],
    "Two ministers of finance meet at a conference. The first one has a debt of 100 percent of GDP and a deficit every year, and sleeps well. The second one has a debt of 60 percent and cannot sleep. In this lesson you find out why, and you test the usual advice.",
    [
        ("Two ministers", """The first country pays 3 percent interest, and its GDP grows by 4 percent. The second one pays 5 percent, and its GDP grows by 3 percent. Both have a primary deficit: 2 percent of GDP in the first country, and 1 percent in the second one.

**Predict:** which country has the larger debt ratio after 60 years?""",
         'calm = pm.government_debt(name="First country")\nnervous = pm.government_debt(b0=60, i=0.05, g=0.03, d=1, name="Second country")\ncalm.compare(nervous).plot()',
         "The second one. After 60 years, its debt is ⟦after(pm.government_debt(b0=60, i=0.05, g=0.03, d=1), 'b', 60) : 0⟧ percent of GDP, and the debt of the first country is ⟦after(pm.government_debt(), 'b', 60) : 0⟧ percent and moves toward a steady state. The race between interest and growth is more important than the debt of today."),
        ("What growth does", """Nothing changes in the first country, except that growth falls from 4 to 2 percent. The interest rate is still 3 percent.

**Predict:** is the first minister still safe?""",
         "pm.government_debt().change(g=0.02).plot(steps=True)",
         "No. Interest is now above growth, and the ratio rises faster every year: ⟦after(pm.government_debt(g=0.02), 'b', 20) : 0⟧ percent after 20 years and ⟦after(pm.government_debt(g=0.02), 'b', 50) : 0⟧ percent after 50 years. The government did not spend one coin more than before."),
        ("Fear", """Investors see this and ask for a higher rate: 5 percent.

**Predict:** how large a primary **surplus** does the government need now to stop the ratio at 99.5 percent?""",
         'calm = pm.government_debt(g=0.02, name="Interest of 3 percent")\nfear = calm.change(i=0.05, name="Interest of 5 percent")\ncalm.compare(fear).table("i", "g", "stabilizing")',
         "⟦pm.government_debt(g=0.02, i=0.05)['stabilizing'] : 1⟧ percent of GDP, and before it was ⟦pm.government_debt(g=0.02)['stabilizing'] : 1⟧ percent. So fear can create the problem that it is afraid of: with 3 percent, the government could pay, and with 5 percent, it may not be able to."),
        ("Austerity", """The usual advice is to cut spending until the primary deficit is zero. But less spending also slows down the economy. Suppose that growth falls from 4 to 2 percent when the deficit falls from 2 to 0.

**Predict:** is the ratio lower than without the cut after 20 years?""",
         'keep = pm.government_debt(name="No cut")\ncut = pm.government_debt(d=0, g=0.02, name="Cut, and slower growth")\nkeep.compare(cut).plot()',
         "No. After 20 years, it is ⟦after(pm.government_debt(d=0, g=0.02), 'b', 20) : 0⟧ percent with the cut, and ⟦after(pm.government_debt(), 'b', 20) : 0⟧ percent without it. And later, the ratio with the cut rises faster, because interest is above growth. If growth stays at 4 percent, the same cut brings the ratio down to ⟦after(pm.government_debt(d=0), 'b', 20) : 0⟧ percent. So the result of austerity depends on what it does to growth. Usually, growth suffers for some years and not forever, so the truth lies between the two."),
        ("Inflation as a way out", """The central bank could print money. Prices would rise faster, and GDP in money too: nominal growth, the g of the model, is 8 percent, and not 4 percent. The interest rate of the old loans is still 3 percent.

**Predict:** what happens to the ratio?""",
         "pm.government_debt().change(g=0.08).plot(steps=True)",
         "It falls, to ⟦after(pm.government_debt(g=0.08), 'b', 20) : 0⟧ percent after 20 years. The lenders pay for this, because they get back money that is worth less. But this works only as long as they are surprised. New loans will have a higher rate, and then the government is back where it began."),
        ("Two real countries", """Now the data. Since the year 2000, the governments of Japan and of Bolivia had a primary deficit on average.

**Predict:** in which of the two countries was the growth of GDP in money far above the interest rate?""",
         'japan = pm.government_debt(country="Japan")\nbolivia = pm.government_debt(country="Bolivia")\njapan.compare(bolivia).table("i", "g", "d")',
         "In Bolivia: GDP in money grew by ⟦100 * pm.government_debt(country='Bolivia')['g'] : 1⟧ percent a year, and the interest rate was ⟦100 * pm.government_debt(country='Bolivia')['i'] : 1⟧ percent. In Japan, the interest rate was very low, but growth was low too: ⟦100 * pm.government_debt(country='Japan')['i'] : 1⟧ and ⟦100 * pm.government_debt(country='Japan')['g'] : 1⟧ percent. So the old debt of Japan did not become smaller by itself, and each deficit came on top. Draw your own country with `pm.government_debt(country=\"...\").plot(\"data\")`."),
        ("Which way does the arrow point?", """The next graph shows the change of the ratio for every ratio, first with interest below growth, and then above it.

**Predict:** in which case does the ratio return after a shock?""",
         'pm.government_debt().change(i=0.05).plot("dynamics", steps=True)',
         "With interest below growth, the line falls. Above the steady state, the ratio falls, and below it, the ratio rises, so the steady state is stable. With interest above growth, the line rises, and it is above zero everywhere, so the ratio rises without end. A primary surplus can hold the ratio still, but then a small bad surprise is enough to start an explosion."),
    ],
    ("The change of the debt ratio has two parts: what happens to the old debt, and the new primary deficit. The sign of $i - \\bar{g}$ decides everything about the old debt.", ["pm.government_debt()"]),
    [
        "A government can have deficits forever when growth is above its interest rate.",
        "The interest rate depends on trust, so a safe debt can become unsafe without new spending.",
        "To judge a plan, ask what it does to the deficit, to growth, and to the interest rate.",
    ],
    ("The debt of Japan is far above 200 percent of GDP, and its government paid very low interest rates for many years. Some countries had a crisis with a debt of 60 percent. Use the lesson to explain how both can be true. What could change the case of Japan?",
     "With an interest rate near or below growth, even a very large debt does not explode. Lenders at home who trust the government keep the rate low. A country with 60 percent can be in a crisis when investors ask for a high rate, when growth is low, or when the debt is in foreign money. In Japan, a lasting rise of the interest rate above growth would be expensive, because each point applies to a very large debt."),
    "Japan and Bolivia since 2000",
    ["Source: International Monetary Fund, World Economic Outlook Database, October 2026. The deflator of GDP: World Development Indicators of the World Bank, CC BY 4.0."],
))

STORIES.append(Story(
    "who-gains-from-trade",
    "Who gains when a country opens its borders?",
    "The North is better at everything and still trades. Both countries gain, and some people in them lose.",
    ["trade", "foreign_debt", "labor_market", "saving_and_investment"],
    ["7", "18", "19"],
    "Workers in the North make more apples and more computers than workers in the South. So the North needs nobody, and the South has no chance. This sounds right, and it is wrong. In this lesson you open the border and count who has more afterwards.",
    [
        ("The border opens", """One worker in the North makes 160 apples or 16 computers. One worker in the South makes 100 apples or 2 computers.

**Predict:** the North is better at both. Who has more to consume after the border opens: the North, the South, or both?""",
         "pm.trade().plot()",
         "Both. A person in the North has 120 more apples and as many computers as before. A person in the South has twice as many computers and as many apples as before. When we count both goods together, trade is as good as ⟦pm.trade()['gain_n'] : 0⟧ percent more of both goods without trade in the North, and ⟦pm.trade()['gain_s'] : 0⟧ percent more in the South. In the North, a computer costs 10 apples that nobody makes, and in the South it costs 50. So the North makes computers, the South makes apples, and they trade at a price between the two."),
        ("The North becomes even better", """A new method doubles everything in the North: 320 apples or 32 computers.

**Predict:** is this bad for the workers in the South, who are now even less productive than their competitors?""",
         "pm.trade().change(x_n=320, z_n=32).plot(steps=True)",
         "No, they gain more than before: ⟦pm.trade(x_n=320, z_n=32)['gain_s'] : 0⟧ percent. The new method did not change what a computer costs in apples in the North, so the pattern of trade is the same. But there are more computers, and they are cheaper: ⟦pm.trade(x_n=320, z_n=32)['p'] : 1⟧ apples, and not ⟦pm.trade()['p'] : 0⟧."),
        ("The South learns to make apples", """Now the farmers in the South become better: 150 apples for each worker, and not 100.

**Predict:** do the workers in the North win or lose from this?""",
         "pm.trade().change(x_s=150).plot(steps=True)",
         "They win. Apples are what they buy, and apples become cheaper. With a computer, they now get ⟦pm.trade(x_s=150)['p'] : 1⟧ apples. A country gains when its partner becomes better at making the goods that the country imports. It can lose when the partner becomes better at making the goods that the country exports. To see this, move **z_s** from 2 to 8, so that computers from the South compete with those from the North: the price of a computer falls to ⟦pm.trade(x_s=150, z_s=8)['p'] : 1⟧ apples, and the North consumes less than at the start."),
        ("Inside the country", """Before trade, some people in the North grew apples. Now apples come from abroad, and the demand for the workers of these farms falls. If they cannot move to a computer factory, their market looks like this.

**Predict:** what happens to their wage and to their jobs?""",
         "pm.labor_market().change(a_d=70).plot(steps=True)",
         "The wage falls from 55 to ⟦pm.labor_market(a_d=70)['w*'] : 0⟧, and employment falls from 45 to ⟦pm.labor_market(a_d=70)['L*'] : 0⟧. The model of trade has only one kind of worker, who can change the job at no cost, so it does not show this loss. A country as a whole gains, and some of its people lose. The gain is large enough to pay them, but this does not happen by itself."),
        ("A country that buys more than it sells", """Mainland imports 3 percent of GDP more than it exports, every year. It pays the difference with loans from abroad.

**Predict:** GDP grows by 4 percent. Does the foreign debt rise forever?""",
         "pm.foreign_debt().plot()",
         "No. It moves toward ⟦-100 * pm.foreign_debt()['f*'] : 0⟧ percent of GDP and stays there. A trade deficit is a loan and not a defeat: Mainland consumes or invests more today. It can go on when the economy grows. This graph assumes that foreign lenders ask for no return."),
        ("Is it the fault of the partner?", """People often say that a country has a trade deficit because other countries do not buy enough. Look at the accounts of the United States: what it saves, what it invests, and what comes from abroad.

**Predict:** does the country save more or less than it invests?""",
         'pm.saving_and_investment(country="United States").plot()',
         "Less. It saves about ⟦pm.saving_and_investment(country='United States')['S'] : 0⟧ percent of its GDP and invests about ⟦pm.saving_and_investment(country='United States')['I'] : 0⟧ percent, so money has to come from abroad. This is true whatever the partners do. A tariff can change with whom a country trades. It changes the whole deficit only when it changes saving or investment."),
        ("The lenders want a return", """Now foreign lenders ask for 5 percent a year.

**Predict:** GDP still grows by 4 percent. Can Mainland have a trade deficit every year?""",
         "pm.foreign_debt().change(r=0.05).plot(steps=True)",
         "No. The debt now grows faster than GDP, and there is no steady state that it can reach. At some time, Mainland needs a trade surplus. It is the same race as for the debt of a government: the return against growth."),
    ],
    ("The model of trade has only labor. What counts is the cost of a computer in apples, and it is different in the two countries. The absolute numbers decide the wages, and the ratios decide the trade.", ["pm.trade()", "pm.foreign_debt()"]),
    [
        "Comparative advantage decides who makes what. Even a country that is better at everything gains from trade.",
        "A country gains, and groups inside it can lose.",
        "A trade deficit is borrowing. Whether it can last depends on growth and on the return for the lenders.",
    ],
    ("A politician says: our workers cannot compete with a country where wages are four times lower. Use the numbers of this lesson to answer.",
     "In the model, the wage in the South is one quarter of the wage in the North, because workers in the South make less. Low wages are the result of low productivity, so they do not make every good cheap. The North sells computers although its wages are four times higher. But the politician is right about one thing: the workers who make the goods of the other country can lose their job, and they need help."),
))

STORIES.append(Story(
    "should-a-country-fix-its-exchange-rate",
    "Should a country fix its exchange rate?",
    "Three wishes and only two of them come true: a stable currency, open capital markets, and an interest rate of your own.",
    ["exchange_rate", "currency_peg", "open_economy", "is_mp", "purchasing_power"],
    ["12", "20"],
    "The people of Islandia are tired of a currency that moves every day. A party promises to fix it to the currency of Mainland, forever. Firms like the idea, and the central bank does not. In this lesson you live with both systems and choose at the end.",
    [
        ("A currency that floats", """The central bank of Mainland raises its interest rate from 5 to 6 percent. Investors can move their money to the country with the better return.

**Predict:** the rate in Islandia stays at 5 percent. What happens to its currency today?""",
         "pm.exchange_rate().change(i_w=0.06).plot(steps=True)",
         "It loses about 1 percent of its value: one unit now buys ⟦pm.exchange_rate(i_w=0.06)['E'] : 3⟧ units of foreign money, and not ⟦pm.exchange_rate()['E'] : 2⟧. From this lower value, it is expected to rise again, and this gain takes the place of the lower interest. So the exchange rate takes the shock, and the interest rate of Islandia stays free."),
        ("A currency that is fixed", """Now Islandia has a fixed exchange rate. Again, Mainland raises its rate to 6 percent.

**Predict:** what does the central bank of Islandia have to do?""",
         "pm.currency_peg().change(i_w=0.06).plot(steps=True)",
         "It has to raise its rate to ⟦100 * pm.currency_peg(i_w=0.06)['i'] : 0⟧ percent too. Otherwise, investors would move all their money to Mainland, and nobody would want the currency of Islandia at the fixed price. The central bank keeps its promise, and it gives away its own interest rate."),
        ("What this costs", """Mainland raised its rate because it had a boom. Islandia has no boom: its output was at potential. But its rate rises from 5 to 6 percent, only because of the promise.

**Predict:** what happens to output in Islandia?""",
         "pm.is_mp(i=5, r_bar=3).change(i=6).plot(steps=True)",
         "It falls to ⟦pm.is_mp(i=6, r_bar=3)['Y_tilde'] : 0⟧ percent. Islandia gets a recession because Mainland has a boom. With a floating currency, a cheaper currency would even help the exports of Islandia."),
        ("The same shock with a floating currency", """This graph shows an open economy that follows its own rule. The real rate in Mainland rises from 5 to 7 percent, for three years.

**Predict:** is the first year a recession or a boom?""",
         "pm.open_economy(years=3).change(R_w=7).plot(steps=True)",
         "A boom: output is ⟦after(pm.open_economy(years=3, R_w=7), 'Y_tilde', 1) : 0⟧ percent above potential. The currency loses value, so foreigners buy more from Islandia. Then inflation rises, the central bank raises its rate, and the boom fades. When the rate in Mainland falls back in year 4, output is below potential for some time. The shock is not lost, but the central bank of Islandia can answer it with its own rate."),
        ("What the promise is good for", """So why does anybody fix a currency? In this country, prices rose by 20 percent a year, and in Mainland by 2 percent.

**Predict:** without a peg, what happens to the currency over ten years?""",
         'pm.exchange_rate(pi=0.2).plot("long run")',
         "It loses most of its value. After ten years, it buys only ⟦100 * (1.02 / 1.2)**10 : 0⟧ percent of the foreign money of today, as you can read at year 10 of the graph. The exchange rate follows the difference in inflation. This is **purchasing power parity**. With a peg that people believe, inflation in the country cannot stay far above the one of Mainland for long. A government that nobody trusts can borrow the trust of another central bank."),
        ("Doubt", """Now investors expect that Islandia gives up the peg, and that its currency then falls by 20 percent.

**Predict:** which interest rate does the bank need so that investors stay?""",
         "pm.currency_peg().change(fall=0.2).plot(steps=True)",
         "About ⟦100 * pm.currency_peg(fall=0.2)['i'] : 0⟧ percent, and not 5. No economy can live with such a rate for long, so the doubt can bring the end that it expects. Argentina gave up its peg to the dollar in 2002, after more than three years of recession."),
        ("The end of a peg, in prices", """For ten years, one peso of Argentina was one dollar. In January 2002, the peg ended. Take a basket that costs 100 dollars in the United States.

**Predict:** in 2001, this basket cost about 81 dollars in Argentina. What did it cost there in 2002, in dollars?""",
         'before = pm.purchasing_power(country="Argentina", year=2001, name="Argentina, 2001")\nafter = pm.purchasing_power(country="Argentina", year=2002, name="Argentina, 2002")\nbefore.compare(after)',
         "Only ⟦pm.purchasing_power(country='Argentina', year=2002)['P_f'] : 0⟧ dollars. The peso lost two thirds of its value in one year, and prices in pesos rose by much less. So Argentina became a cheap country for foreigners almost at once. For the people of Argentina, everything from abroad became three times as expensive, and so did every debt that stayed in dollars."),
    ],
    ("The interest rates and the exchange rate belong together, because investors compare the return at home with the return abroad. This is **uncovered interest parity**. With a floating currency, the exchange rate makes them equal. With a fixed one, only the interest rate can do this. This is the **policy trilemma**: of a fixed exchange rate, free flows of capital, and an own monetary policy, a country can have only two.", ["pm.exchange_rate()", "pm.currency_peg()"]),
    [
        "With a floating currency, the exchange rate moves after a shock from abroad, and the central bank stays free to choose its interest rate. Output can still change.",
        "A fixed currency gives stable prices for trade, and it imports the interest rate of another country.",
        "A peg lives from trust. Without it, it becomes very expensive.",
    ],
    ("Several countries share one currency, and one central bank sets one interest rate for all of them. One country has a boom, and another one has a recession. What does this lesson say about the interest rate for each of them? Which other tools are left?",
     "The rate is too low for the country with the boom and too high for the one with the recession. Neither of them can use the exchange rate. What is left is public spending and taxes in each country, payments between the countries, workers who move, and wages and prices that adjust slowly. In return, firms and travelers never pay for changing money, and no peg can break."),
))

# Evidence, and the whole economy -------------------------------------------------------------------

STORIES.append(Story(
    "do-good-laws-make-a-country-rich",
    "Do good laws make a country rich?",
    "Everybody can see that the two go together. Learn how to find out whether one causes the other, on islands where you know the truth.",
    ["institutions", "production"],
    ["4", "G"],
    "Rich countries have courts that work and laws that protect property. So good laws make a country rich, right? Perhaps. Or rich countries can pay for good courts. Or something else gives both. In this lesson you work with 64 imaginary islands. You decide what is true, and then you see whether a graph of the data tells you.",
    [
        ("A world in which laws do nothing", """You decide: on these islands, laws have **no** effect on income. But fertile soil helps an island to have good laws, because farmers stayed there for good and made rules about their land. And it also makes people more productive.

**Predict:** you see only laws and income, and not the soil. Do islands with better laws look richer?""",
         "pm.institutions(phi=0, psi=0, confound=1).plot()",
         "Yes. The line of the regression rises, with a slope of ⟦pm.institutions(phi=0, psi=0, confound=1)['OLS'] : 2⟧, although the true effect is zero. A newspaper would write that better laws raise income. The soil did it, and the graph does not show the soil. This is an **omitted variable**. Income can also change laws, when rich islands pay for better courts. This **reverse causality** makes the slope too large as well. These islands do not have it."),
        ("A world in which laws matter", """In the second world, laws have a true effect of 1. But nobody can measure laws exactly. An expert looks at an island for a week and writes down a number, which is sometimes too high and sometimes too low.

**Predict:** the soil is the same on all islands now. Does the regression find 1?""",
         "pm.institutions(confound=0).plot()",
         "No, it finds ⟦pm.institutions(confound=0)['OLS'] : 2⟧, which is too small. The errors pull points to the left and to the right, and this makes the line flatter. So a weak slope can hide a strong effect."),
        ("Both problems together", """In a real country, both problems are at work: one makes the slope too large, and the other one makes it too small.

**Predict:** when you add 10,000 more islands, does the slope come closer to the truth?""",
         "pm.institutions().plot()",
         "No. The slope is ⟦pm.institutions()['OLS'] : 2⟧, and more islands would only make this wrong number more precise. More data help against luck. They do not help against an omitted variable or a bad measure."),
        ("An accident of history", """You need something that changed the laws of some islands, and that has nothing to do with the soil or with the mistakes of the expert. Long ago, deadly fevers kept settlers away from some islands. There, nobody built courts. The fevers are gone now.

**Predict:** islands with old fevers have worse laws and lower incomes. How can this help you?""",
         'pm.institutions().plot("instrument")',
         "The fevers move laws, and only through laws can they move income. So divide the effect on income, ⟦pm.institutions()['ρ'] : 1⟧, by the effect on laws, ⟦pm.institutions()['π'] : 1⟧. The answer is ⟦pm.institutions()['IV'] : 0⟧, the truth. The old fevers are an **instrument**."),
        ("Back to the first world", """Use the same instrument in the world in which laws do nothing.

**Predict:** the simple regression was fooled there. Is the instrument fooled too?""",
         'pm.institutions(phi=0, psi=0, confound=1).plot("instrument")',
         "No. It says ⟦abs(round(pm.institutions(phi=0, psi=0, confound=1)['IV'], 6)) : 0⟧, which is right. A good method can also say that there is no effect. The text of the graph adds a warning: the instrument is weak in this world, so with 64 random islands, luck could move this answer away from zero."),
        ("Then what do laws do?", """Suppose that better laws raise productivity by half.

**Predict:** does this only raise output directly, or does it also change where investors build factories?""",
         'pm.production().change(A=1.5).plot("capital market", steps=True)',
         "Both. Output rises at once, and each machine earns more: the rental price of capital rises from ⟦pm.production()['r*'] : 2⟧ to ⟦pm.production(A=1.5)['r*'] : 2⟧. So investors bring more capital, and this raises output again. This is the channel that the 64 islands have built in."),
    ],
    ("You wrote the truth yourself, so you can check each method. $\\beta$ is the true effect. OLS is what the simple regression finds, with the soil and the error of measurement in it. IV is the ratio of the two slopes of the instrument.", ["pm.institutions()"]),
    [
        "Two things can go together without one causing the other.",
        "An omitted variable and a bad measure stay a problem in the largest data set.",
        "A good instrument changes the result only through the cause, and it is not related to the omitted factors. Whether this is true is a question of history and economics, and not of statistics.",
    ],
    ("A study finds that countries with more hospitals have more sick people. A minister wants to close hospitals. Name the omitted variable or the wrong direction. Then describe an accident that could show the true effect of a new hospital.",
     "Countries and cities with more sick people build more hospitals, so the direction is the other way around, and age or poverty can be behind both. An accident could be a lottery that decides which of many similar towns gets a new hospital first. The towns that win and the towns that lose differ only by luck, so a later difference in health comes from the hospital."),
    "64 imaginary islands",
))

STORIES.append(Story(
    "one-crisis-from-start-to-end",
    "One crisis, from the first day to the last decade",
    "A bank fails in Islandia. Follow it through six models, and finish with a project of your own.",
    ["is_mp", "as_ad", "okun_law", "bathtub", "government_debt", "solow"],
    ["5", "7", "9", "12", "13", "14", "18"],
    "On a Monday, the largest bank of Islandia closes its doors. In this last lesson you follow one event through the whole course: the first week, the first year, the jobs, the public debt, and the decades after. Each model sees one part of the story, and none of them sees all of it.",
    [
        ("The first week: credit", """Banks stop trusting each other. The rate of the central bank is still 4 percent, but a firm now has to pay a risk premium of 3 points on top.

**Predict:** the central bank did nothing. Which curve moves?""",
         "pm.is_mp(i=4, r_bar=2, f=0, b=1).change(f=3).plot(steps=True)",
         "The MP curve shifts up, because it shows the rate that firms pay. The real rate rises from ⟦pm.is_mp(i=4, r_bar=2, f=0, b=1)['R'] : 0⟧ to ⟦pm.is_mp(i=4, r_bar=2, f=3, b=1)['R'] : 0⟧ percent, and output falls to ⟦pm.is_mp(i=4, r_bar=2, f=3, b=1)['Y_tilde'] : 0⟧ percent."),
        ("The first years: output and inflation", """People see their savings shrink and spend less, so demand falls by 2 percent as well. Both shocks last three years.

**Predict:** in which year is output lowest? In which year is inflation lowest?""",
         "pm.as_ad(b=1, m=1, nu=0.5, years=3).change(a=-2, f=3).plot(steps=True)",
         "Output is lowest in year 1, with ⟦after(pm.as_ad(b=1, m=1, nu=0.5, years=3, a=-2, f=3), 'Y_tilde', 1) : 1⟧ percent. Inflation still falls for two more years, to ⟦after(pm.as_ad(b=1, m=1, nu=0.5, years=3, a=-2, f=3), 'π', 3) : 1⟧ percent in year 3. When the shocks end, output jumps above potential, because the central bank keeps its rate low until inflation is back. This graph lets the bank go below zero. If it cannot, the recession is deeper, as in the lesson about the rate of zero."),
        ("The jobs", """Output is 3.3 percent below potential in year 1.

**Predict:** unemployment was 5 percent. How high is it now?""",
         "pm.okun_law().change(Y_tilde=-3.3).plot()",
         "⟦pm.okun_law(Y_tilde=-3.3)['u'] : 1⟧ percent. The law of Okun gives a number for a year. It does not say how long one person has to wait."),
        ("The people", """The bathtub model does. In the crisis, only 12 percent of the unemployed find a job each month, and not 20 percent.

**Predict:** how long does an unemployed person look for a job on average, before and during the crisis?""",
         "pm.bathtub(u0=None).change(f=0.12).plot(steps=True)",
         "The average time is one divided by the finding rate, so it rises from ⟦1 / 0.2 : 0⟧ to about ⟦1 / 0.12 : 0⟧ months. Unemployment moves toward ⟦100 * pm.bathtub(f=0.12)['u*'] : 1⟧ percent. Behind the same rate, there can be many people who wait a short time, or few people who wait a very long time."),
        ("The public debt", """The government saves the bank and pays the unemployed. Its debt jumps from 60 to 80 percent of GDP, and its primary deficit rises from 1 to 3 percent. Growth falls from 4 to 3 percent.

**Predict:** the interest rate is still 3 percent. Is the debt ratio on its way to a steady state?""",
         "pm.government_debt(b0=60, d=1).change(b0=80, d=3, g=0.03).plot()",
         "No. The interest rate and the growth rate are now equal, so the old debt stays the same compared with GDP, and each primary deficit is added to the ratio. After 20 years, the ratio is ⟦after(pm.government_debt(b0=80, d=3, g=0.03), 'b', 20) : 0⟧ percent. When the crisis is over, the deficit has to fall, or growth has to come back."),
        ("The decades after", """For ten years, banks are careful, and the investment rate is lower: 0.3, and not 0.4. After year 10, it is 0.4 again.

**Predict:** is Islandia poorer forever?""",
         'pm.solow().simulate(years=60, s={year: 0.3 for year in range(10)} | {year: 0.4 for year in range(10, 61)}).plot("y")',
         "No. Output per person falls for ten years, and then it returns to 2. It takes some decades, because the machines that nobody bought have to be built later. If the crisis also hurt productivity, for example because young firms never started, the loss would be permanent. Economists still argue about how often this happens."),
        ("What would you do?", """You can choose one policy in the first year: the government spends 2 percent of GDP more, so $\\bar{a}$ is 0 and not −2, or the central bank lends to firms, so that the premium is 1 and not 3 points.

**Predict:** which policy gives more output in year 1?""",
         'nothing = pm.as_ad(b=1, m=1, nu=0.5, years=3, a=-2, f=3, name="Nothing")\nspend = nothing.change(a=0, name="Spend more")\nlend = nothing.change(f=1, name="Lend to firms")\nnothing.compare(spend, lend).table("a", "f", "Y_tilde", "π")',
         "Both give the same: output is ⟦after(pm.as_ad(b=1, m=1, nu=0.5, years=3, a=0, f=3), 'Y_tilde', 1) : 0⟧ percent. With b = 1, two points of the premium do as much as 2 percent of demand. But they differ in the rest of the story. Spending adds to the debt of Section 5. Loans to firms can bring losses to the central bank, and they reward banks that took too much risk."),
    ],
    ("You used six models for one event. Each has its own time: weeks for credit, months for jobs, years for inflation, and decades for debt and capital. Compare the letters that move in each of them.", ["pm.as_ad()", "pm.government_debt()"]),
    [
        "One event reaches different parts of the economy at different speeds.",
        "A model is a map. Choose it by the question, and say what it leaves out.",
        "A policy that helps in one model can cost something in another one.",
    ],
    ("**Your final project.** Choose another event: a pandemic, a jump of the oil price, a new technology, or a war in a neighbor country. (1) Write down which parameter moves first. (2) Choose the model for the first year, and predict before you run it. (3) Follow the event into the labor market or into the public debt. (4) Follow it into the long run. (5) Say which policy you would choose, and who pays for it. (6) Name one important thing that your models cannot see.",
     "There is no single answer. A good project names the parameter before the graph, keeps the difference between a shift and a movement along a curve, says how long each effect lasts, and is honest about step 6. An example for a new technology: productivity rises, so labor demand shifts up and the steady state of the Solow model rises. In the short run, some workers lose their job, and inflation can fall. The models do not see which workers they are."),
))

# Exchange rates and crises ------------------------------------------------------------------------

CPR = 'G. Corsetti, P. Pesenti, and N. Roubini, "What Caused the Asian Currency and Financial Crisis?", 1998.'
CRISES = "The ten crises: the data of Appendix K, from the World Bank, the International Monetary Fund, and the Global Macro Database. The library reads this table from the book."

STORIES.append(Story(
    "where-did-the-dollars-go",
    "Where did the dollars go?",
    "A country sells more than it buys, and its foreign money still disappears. Follow each dollar through the accounts.",
    ["balance_of_payments", "current_account", "foreign_debt"],
    ["19", "J"],
    "The newspaper of Islandia is surprised. The country sells more goods than it buys, and the central bank still lost foreign money this year. Did somebody steal it? In this lesson you follow the money. First you learn the accounts in Islandia, and then you solve the same puzzle for Mexico in 1982.",
    [
        ("One sale, two entries", """Islandia sells boats for 100 million dollars. The buyer pays into a bank account in Mainland.

**Predict:** the sale is written down in the current account, on the left side. What is written on the right side?""",
         "pm.balance_of_payments(transactions=1).plot()",
         "The bank account: Islandia now owns 100 million dollars more abroad. Every sale has two sides, what you give and what you get. So the current and the capital account together are always as large as the financial account."),
        ("A good year for trade", """Now a year with four differences: Islandia sells boats for only 70 million, it pays 60 million of interest for old debts, nobody forgives a debt, and nobody from Mainland buys a factory. It still sells more boats than it buys food.

**Predict:** is the current account above or below zero?""",
         "pm.balance_of_payments(boats=70, interest=60, forgiven=0, factory=0).plot()",
         "Below zero: ⟦pm.balance_of_payments(boats=70, interest=60, forgiven=0, factory=0)['CA'] : 0⟧ million dollars. Trade in goods gives a surplus of 10, but the interest is much larger. The trade balance is only a part of the current account."),
        ("Mexico, the year of the crisis", """In August 1982, Mexico told its lenders that it could not pay. Look at the first bar and at the bar of income.

**Predict:** who took the dollars: the people who bought foreign goods, or the foreign lenders?""",
         'pm.facts.balance_of_payments("Mexico", year=1982).table()',
         "The lenders. Goods brought in 6.2 billion dollars. Interest and profits for foreigners took 12 billion. And there is a line with the name errors and omissions, with −7.5 billion. Most of this money probably left the country, and nobody wrote down how. So the newspaper is right to be surprised: much of the money left in ways that the trade balance does not show."),
        ("Why does a country need foreign loans?", """In Islandia, saving is 22 percent of GDP, and investment is 23 percent. Now the government cuts taxes by 3 percent of GDP.

**Predict:** by how much does the current account fall?""",
         "pm.current_account().change(deficit=3).plot()",
         "By 3 percent of GDP, to ⟦pm.current_account(deficit=3)['CA'] : 0⟧ percent. National saving falls, and investment stays, because the interest rate comes from abroad. So the whole tax cut is paid with foreign loans."),
        ("The price of old debts", """Islandia owes 40 percent of its GDP to foreigners. The interest rate is 7 percent, and GDP grows by 2 percent. Then lenders become nervous and ask for 12 percent.

**Predict:** how large does the trade surplus have to be so that the debt does not grow compared with GDP?""",
         'pm.foreign_debt(f0=-0.4, r=0.07, g=0.02).change(r=0.12).plot("required surplus")',
         "It rises from ⟦100 * 0.05 / 1.02 * 0.4 : 1⟧ to ⟦100 * 0.10 / 1.02 * 0.4 : 1⟧ percent of GDP. A country with a large debt has to sell more than it buys only to stand still. When its lenders are afraid, this becomes much harder."),
        ("Your country", """The graph shows the accounts of Bolivia over the years. Bars above the line bring foreign money into the country, or show money that is spent on assets abroad.

**Your task:** find a year in which goods brought in much money and the current account was still close to zero. Then put your own country in the place of `"Bolivia"`.""",
         'pm.facts.balance_of_payments("Bolivia", start=2000).plot()',
         "Look for years with a tall bar for goods and long bars below zero for services and income. Many countries that export raw materials look like this: foreign companies own a part of the mines and gas fields, and their profits go abroad."),
    ],
    ("Two equations stand behind this lesson. The first one is an account, and it is always true: CA + KA = FA. The second one is also an account, with another view: the current account is saving minus investment. What the model adds is a reason, the interest rate and the trust of lenders.", ["pm.balance_of_payments()", "pm.current_account()"]),
    [
        "Every transaction has two entries, so the balance of payments always balances. What can be a problem is how it balances: with new loans, or with the last reserves.",
        "A trade surplus is not enough. Interest on old debts can be larger than the surplus.",
        "Large errors and omissions are a warning. They often show money that leaves a country in secret.",
    ],
    ("A minister says: our exports are higher than our imports, so our reserves cannot fall. Name three ways in which they still can.",
     "Interest and profits go to foreigners, so the current account can be below zero. Foreign lenders can ask for their money back, and residents can bring their savings abroad. Both are in the financial account, and the central bank pays for all of them with reserves."),
    "Mexico and Bolivia",
    [WDI],
))

STORIES.append(Story(
    "how-long-can-a-central-bank-keep-its-promise",
    "How long can a central bank keep its promise?",
    "A fixed exchange rate is a promise. Calculate the day on which it breaks, and find out why it breaks earlier.",
    ["currency_market", "reserves_and_credit", "speculative_attack"],
    ["J", "K"],
    "The central bank of Islandia promises: one dollar costs 0.92 euros, today and always. For this promise, it has a safe full of euros. In this lesson you are the governor, and later you are one of the people who think about the safe.",
    [
        ("A day at the bank", """Foreigners buy fewer goods from Islandia, so they want 10 million dollars a day less. The rate is fixed.

**Predict:** what do you have to do every day?""",
         "pm.currency_market(fall=0).change(fall=10).plot()",
         "You have to buy the 10 million dollars that nobody else wants, and you pay ⟦pm.currency_market(fall=10)['lost'] : 1⟧ million euros for them. If you do not, one dollar soon costs only ⟦pm.currency_market(fall=10)['E_float'] : 2⟧ euros, and the promise is broken."),
        ("Look into the safe", """You have 1,840 million euros. The government asks for a small favor: a fixed rate that is a little higher, 1.00 and not 0.92 euros.

**Predict:** do the reserves last longer or shorter when each dollar costs you more?""",
         'pm.currency_market(fall=10).change(E_fix=1).plot("reserves")',
         "Shorter: ⟦pm.currency_market(fall=10, E_fix=1)['days'] : 0⟧ days, and not ⟦pm.currency_market(fall=10)['days'] : 0⟧. In a real market it would be worse, because at a higher rate even fewer people want dollars."),
        ("A slow leak", """The market is quiet again. But the government borrows from you, so your domestic credit grows by 15 percent each year.

**Predict:** nobody abroad attacks the currency. Do you lose reserves?""",
         'pm.reserves_and_credit().plot("path")',
         "Yes, every year. People do not want more money, so they bring the new money back and ask for euros. After ⟦pm.reserves_and_credit()['years_left'] : 1⟧ years, the safe is empty. You kept your promise to the market and to the government, and both together are not possible."),
        ("Can you save the promise?", """You tell the minister that credit has to grow more slowly.

**Predict:** credit grows by 5 percent, and not by 15. How many years do you win?

**Try this:** move **g_DC** toward zero, and look at the curve.""",
         'pm.reserves_and_credit().change(g_DC=0.05).plot("years left")',
         "The reserves now last ⟦pm.reserves_and_credit(g_DC=0.05)['years_left'] : 1⟧ years, three times as long. They still end one day. Only when credit does not grow faster than the demand for money is there no end."),
        ("The day of the attack", """Now you are on the other side: you own money of Islandia, and you can calculate too. The reserves end in year 6.1.

**Predict:** do you wait until this day?""",
         'pm.speculative_attack().change(g_DC=0.2).plot("attack", steps=True)',
         "No, and nobody else does. When the reserves are gone, the currency loses value every day. Whoever changes money one day earlier is safe. Everybody thinks like this, so all run at the same time. With credit that grows by 20 percent, this happens after ⟦pm.speculative_attack(g_DC=0.2)['T'] : 1⟧ years, when ⟦pm.speculative_attack(g_DC=0.2)['lost'] : 0⟧ units of reserves are still in the safe."),
        ("A real safe", """The graph shows the reserves of Bolivia in billions of US dollars. The country fixed its rate in 2011 and kept it until June 2026.

**Predict:** draw a line through the years 2015 to 2022. In which year does it touch zero?""",
         'pm.facts.international_reserves("Bolivia", start=2005).plot()',
         "Around 2023. In that year, the reserves without gold really were almost zero. The rate stayed fixed for about three more years, but many people could no longer get dollars at this price. The line with gold is higher, because the bank also owns gold, and gold became more expensive. So Bolivia is a slow case of this lesson. The end was visible for years."),
        ("Not every country looks like this", """Mexico held its currency inside a narrow band until December 1994.

**Predict:** did its reserves fall for years before the end?""",
         'pm.facts.international_reserves("Mexico", start="1988", end="1998").plot()',
         "No. They rose until 1993, and then they fell by three quarters in one year. The budget deficit was small too, less than 3 percent of GDP. So the model of this lesson explains some crises and not all. The next lessons have other models."),
    ],
    ("The balance sheet of the central bank connects all graphs: money is reserves plus domestic credit. The date of the attack comes from one more idea: on this day, the exchange rate must not jump, because everybody would see the profit and run a day earlier.", ["pm.reserves_and_credit()", "pm.speculative_attack()"]),
    [
        "A fixed exchange rate means that the central bank buys everything that nobody wants. The reserves decide how long it can do so.",
        "A central bank cannot lend more and more to its government and keep a fixed rate.",
        "An attack comes before the reserves are gone. It looks sudden, but its cause can be old.",
    ],
    ("A president says after an attack: greedy speculators destroyed our currency in one day. Our reserves were still large on the evening before. What do you answer?",
     "In the model, the attack always comes while there are still reserves, so large reserves on the evening before prove nothing. Ask how fast domestic credit grew in the years before. If it grew faster than the demand for money, the speculators only chose the day. If it did not, the president may be right, and another model is needed."),
    "Bolivia and Mexico",
    [WDI, "The gold of Bolivia at the end of 2025: Central Bank of Bolivia."],
))

STORIES.append(Story(
    "who-pays-for-a-tax-cut-when-money-crosses-borders",
    "Who pays for a tax cut when money crosses borders?",
    "One tax cut in three countries: it works, it works very well, or it does nothing at all.",
    ["is_lm", "mundell_fleming", "overshooting", "exchange_rate_regime"],
    ["J", "K"],
    "Three governments make the same promise before an election: lower taxes, and more jobs for everybody. The first country lives behind closed borders for money. The second one has open borders and a fixed exchange rate. The third one has open borders and a flexible rate. In which of them is the promise true?",
    [
        ("Behind closed borders", """The tax cut raises demand by 3 percent. The central bank keeps the quantity of money.

**Predict:** output rises. Why does it rise by less than 3 percent?""",
         "pm.is_lm().change(a=3).plot(steps=True)",
         "Output rises by ⟦pm.is_lm(a=3)['Y_tilde'] : 1⟧ percent. People buy more and need more money for this. There is no more money, so the interest rate rises by ⟦pm.is_lm(a=3)['i'] : 1⟧ points, and firms invest less. A part of the demand also goes to imports. So investors pay a part of the tax cut."),
        ("Open borders and a fixed rate", """Now foreigners can lend, and the exchange rate is fixed.

**Predict:** the interest rate wants to rise again. What do foreign lenders do, and what does the central bank have to do?""",
         'pm.mundell_fleming("fixed").change(a=3).plot(steps=True)',
         "Foreign money comes in at once. The central bank has to buy it, or the currency would become stronger. It pays with new money, so the interest rate does not rise at all. Output rises by ⟦pm.mundell_fleming('fixed', a=3)['Y_tilde'] : 1⟧ percent. Here the promise is true, and foreigners pay first: the country now borrows more from them."),
        ("Open borders and a flexible rate", """**Predict:** the same tax cut in the third country. Who pays for it?""",
         'pm.mundell_fleming("flexible").change(a=3).plot(steps=True)',
         "The exporters. The currency becomes ⟦pm.mundell_fleming('flexible', a=3)['e'] : 0⟧ percent stronger, and their goods are too expensive for foreigners. They lose exactly as much as the others gain, so output does not change. The promise of new jobs is not true. Some people win, and others lose."),
        ("The other tool", """In the third country, the central bank wants to help. It creates 3 percent more money.

**Predict:** is this tool weak too?""",
         'pm.mundell_fleming("flexible").change(m=3).plot(steps=True)',
         "No, it is strong: output rises by ⟦pm.mundell_fleming('flexible', m=3)['Y_tilde'] : 0⟧ percent. The currency becomes weaker, and exports rise. With a fixed rate, the central bank could not do this at all. So the exchange rate regime decides which tool works, and the other one does nothing."),
        ("A half-open country", """Real countries are not perfectly open. The graph shows the effect of a tax cut and of more money, for every degree of openness to foreign lenders.

**Predict:** a country opens its borders for money, step by step. Which policy loses its power when the rate is flexible?""",
         'pm.mundell_fleming(a=0).plot("mobility")',
         "The tax cut. On the left side, a tax cut works better with a flexible rate, and on the right side with a fixed one. So the sentence \"fiscal policy does not work with a flexible rate\" is true only for a very open country."),
        ("The first day", """More money makes the currency weaker. In the third country, prices need two years to adjust.

**Predict:** money rises by 3 percent. Does the currency lose 3 percent on the first day, or more?""",
         "pm.overshooting(n=2).change(m=3).plot(steps=True)",
         "More: ⟦-pm.overshooting(n=2, m=3)['e_today'] : 0⟧ percent. As long as prices wait, the interest rate is low, and people hold the currency only when they expect it to rise. So it first falls too far. A headline about a crash can be a normal answer to a small change."),
        ("Which regime would you choose?", """The fixed rate gives up the own monetary policy, and in return inflation is as low as in the partner country. In this country, shocks to output are large: 6 percent in a typical year.

**Predict:** which regime has the smaller loss?""",
         "pm.exchange_rate_regime().change(shock=6).plot(steps=True)",
         "The flexible one. The central bank can fight the large recessions, and this is worth more than the lower inflation. With small shocks, it was the other way round. The answer also depends on trust: a central bank that people trust does not need the anchor."),
    ],
    ("All three countries have the same two markets, for goods and for money. What differs is one line. Behind closed borders, the interest rate is free. With open borders, it is equal to the one abroad, and then either money or the exchange rate has to give way.", ["pm.is_lm()", 'pm.mundell_fleming("fixed")', 'pm.mundell_fleming("flexible")']),
    [
        "With perfect capital mobility and a fixed rate, fiscal policy is strong and monetary policy does nothing. With a flexible rate, it is the other way round.",
        "A policy without an effect on output can still have winners and losers.",
        "Exchange rates can move much more than prices, without any mistake of the market.",
    ],
    ("Mainland is a very large country. It cuts taxes, and its interest rate rises by 2 points. What happens to output in small Islandia, with a fixed and with a flexible rate? Use `pm.mundell_fleming(\"fixed\").change(i_w=2)`, and think about the exports of Islandia too.",
     "With a fixed rate, the central bank of Islandia has to raise its rate too, and output falls. With a flexible rate, its currency becomes weaker, and output rises. The model leaves out one thing that helps in both cases: people in Mainland are richer now and buy more from Islandia. You can add it as a rise of a."),
))

STORIES.append(Story(
    "can-fear-alone-break-a-currency",
    "Can fear alone break a currency?",
    "Two countries with the same numbers. One has a crisis, and the other one does not. The difference is what people believe.",
    ["defend_or_quit", "debt_run"],
    ["J", "K"],
    "On Monday, everything is calm in Islandia. On Tuesday, there is a rumor. On Friday, the currency is worth half as much. Nothing else changed: no war, no bad harvest, no new law. Can this happen? In this lesson you look for the numbers that make a country fragile.",
    [
        ("A government that counts", """The government of Islandia can always keep its fixed rate with a high interest rate. But a high rate lowers output. It gives up when output is more than 5 percent below normal. Demand is normal now, and people trust the rate.

**Predict:** a rumor says that the currency will lose 5 percent. People ask for 5 points more interest. Does the government give up?""",
         "pm.defend_or_quit(a=0, delta=0).change(delta=5).plot(steps=True)",
         "No. Output would fall by ⟦-pm.defend_or_quit(a=0)['Y_fear'] : 0⟧ percent, and this is still less than the cost of giving up. The government keeps the rate, and the rumor dies. In good times, fear is weak."),
        ("The same rumor in a recession", """Now demand is 3 percent below normal.

**Predict:** and now?""",
         "pm.defend_or_quit(a=0).change(a=-3).plot(steps=True)",
         "Now it depends. If people trust the rate, output is ⟦pm.defend_or_quit()['Y_trust'] : 1⟧ percent, and nothing happens. If they believe the rumor, output would be ⟦pm.defend_or_quit()['Y_fear'] : 1⟧ percent, and the government gives up. The rumor makes itself true. This is the **fragile zone**: with the same numbers, there can be a crisis or no crisis."),
        ("A deeper recession", """**Predict:** demand is 7 percent below normal, and everybody trusts the rate. Does it survive?""",
         "pm.defend_or_quit().change(a=-7).plot(steps=True)",
         "No. Even with full trust, output is ⟦pm.defend_or_quit(a=-7)['Y_trust'] : 1⟧ percent, and the government gives up. This is the **doomed zone**. So fear alone can break a currency only in the middle: when a country is weak, but not lost."),
        ("Lenders who watch each other", """The same story exists for debts. Islandia has 20 billion dollars of reserves, and 30 billion of debt that is due this year.

**Predict:** you are one of many lenders. All others renew their loans. What do you do? And what do you do when all others leave?""",
         'pm.debt_run(FX=20).plot("run")',
         "When the others renew, you renew too, because you get your money with interest. When the others leave, you leave too, because the last one in the line gets almost nothing. Both are reasonable. So the same country can be calm for years and have a run next week."),
        ("How much is enough?", """**Your task:** move **FX** to the right until a run is not possible any more. How much money does the central bank need?""",
         'pm.debt_run(FX=20).change(FX=31).plot("run", steps=True)',
         "More than 30 billion, the whole debt that is due. Then each lender gets the money back in every case, so nobody has a reason to run, and the reserves are never used. The safest reserves are the ones that nobody needs. A long debt helps as well: a debt that is due in ten years cannot run away this year."),
        ("Real countries before a crisis", """The graph shows nine countries one year before a crisis. The dotted line is the border of the model: at its right side, a run is possible.

**Predict:** which countries were on the safe side?""",
         "pm.facts.short_term_debt_and_reserves().table()",
         "Malaysia and the Philippines in 1996, and Bolivia in 1981 when you count its gold. All three had a crisis. The currencies of Malaysia and the Philippines fell together with the ones of their neighbors. So enough reserves lower the risk of a run, and they do not protect against everything."),
        ("Is it only fear?", """The line of Thailand shows its short-term debt in percent of its reserves, over many years.

**Predict:** was the number high only in 1997, or already before?""",
         'pm.facts.short_term_debt_and_reserves("Thailand", start=1985, end=2010).plot()',
         "Already before. It doubled from 1990 to 1996, and it passed the border of 100 in 1995. (This is another source than in the last graph, so the number of 1996 is not the same.) So the fear of 1997 did not come from nothing. It hit a country that had become fragile over some years. Economists still discuss how much of the Asian crisis was panic and how much was weakness. This lesson says why both can be true: weakness opens the zone, and fear decides inside it."),
    ],
    ("Both models have the same form. Each person asks: what is best for me, if the others do this? When the answer is \"the same as the others\", there can be two outcomes. The equations give the borders of the zone, and they cannot say which outcome comes.", ["pm.defend_or_quit()", "pm.debt_run()"]),
    [
        "Fear alone does not break a strong currency, and it is not needed to break a doomed one. It decides in the zone between them.",
        "Short-term debt above the reserves makes a run possible. It does not make it certain.",
        "Because beliefs matter, nobody can predict the day of such a crisis. But the zone can be measured before.",
    ],
    ("The International Monetary Fund offers Islandia a loan that it can use at any time. The country never uses it, and the run stops anyway. How can a loan that nobody uses help?",
     "It has the same effect as more reserves. Each lender knows that there is enough money for everybody, so leaving first brings no gain. A deposit insurance for banks works in the same way. There is also a danger: when a country knows that help always comes, it may borrow too much for a short time."),
    "Nine countries, and Thailand",
    [WDI, CPR],
))

STORIES.append(Story(
    "is-a-weaker-currency-good-news",
    "Is a weaker currency good news?",
    "Exporters say yes, and firms with debts in dollars say no. Who is right depends on one number.",
    ["mundell_fleming", "sudden_stop", "required_depreciation", "debt_in_foreign_money"],
    ["K"],
    "The currency of Islandia falls. On television, an exporter smiles: more orders from Mainland. The owner of an airline does not smile: she bought her planes with a loan in dollars. In this lesson you find out when a weaker currency helps a country, and when it makes a crisis worse.",
    [
        ("The exporter is right", """In the model of Mundell and Fleming, the government lowers the fixed rate by 6 percent.

**Predict:** what happens to output?""",
         'pm.mundell_fleming("fixed").change(e=-6).plot(steps=True)',
         "It rises by ⟦pm.mundell_fleming('fixed', e=-6)['Y_tilde'] : 1⟧ percent. Goods of Islandia are cheaper for foreigners, and foreign goods are more expensive at home. In this model, nobody has debts in foreign money."),
        ("When foreign loans stop", """Islandia borrows 5 percent of its output each year from abroad. In one week, all lenders leave.

**Predict:** compare a fixed and a flexible rate. In which case is the recession deeper?""",
         "pm.sudden_stop(s=5).plot()",
         "With the fixed rate: output would have to fall by ⟦-pm.sudden_stop(s=5)['Y_fixed'] : 0⟧ percent, until people buy much fewer imports. With a flexible rate, the currency falls by about ⟦-pm.sudden_stop(s=5)['e_money'] : 0⟧ percent, and it does the work instead of a recession. So the exporter is still right."),
        ("What really happened", """Mexico had such a stop in 1995. Its currency lost half of its value.

**Predict:** did output rise, as in the model?""",
         'pm.sudden_stop(country="Mexico", year=1995).plot("data")',
         "No. The current account rose by 5 points of GDP, and output fell by 5.9 percent. The model is right about trade and wrong about output. Something is missing."),
        ("A large change in prices", """How far does a currency have to fall? In Brazil, people paid 56 percent of their traded goods with their own income, and foreigners lent the rest.

**Predict:** the number was higher in Chile. Does its currency have to fall more or less than the one of Brazil?""",
         'pm.required_depreciation(country="Brazil").compare(pm.required_depreciation(country="Chile")).table()',
         "Less: ⟦pm.required_depreciation(country='Chile')['fall'] : 0⟧ percent, and ⟦pm.required_depreciation(country='Brazil')['fall'] : 0⟧ percent in Brazil. These are very large changes in prices. A fall of this size is no small help for exporters. It changes the value of every debt in dollars."),
        ("The airline is right too", """Now firms in Islandia have debts in dollars. There is a small shock: the currency falls by 2 percent.

**Predict:** debts rise from 20 to 60 percent of GDP. What happens to the number of possible outcomes?""",
         "pm.debt_in_foreign_money(d=0.2).change(d=0.6).plot(steps=True)",
         "It rises from one to more than one. With small debts, the currency loses ⟦-pm.debt_in_foreign_money(d=0.2)['e_calm'] : 0⟧ percent, and that is all. With large debts, a crisis is possible too: the fall makes firms poorer, lenders ask for more interest, the currency falls again, and at the end it has lost ⟦-pm.debt_in_foreign_money(d=0.6)['e_crisis'] : 0⟧ percent."),
        ("The number that decides", """Each line of the graph is one size of the shock. The vertical axis is output in the worst outcome.

**Predict:** at which debt does a large shock change from good news into bad news?""",
         'pm.debt_in_foreign_money(d=0.4).plot("debt")',
         "Look for the place where a line jumps down. The larger the shock, the smaller the debt that is enough. In calm times, the border is at ⟦100 * pm.debt_in_foreign_money()['critical'] : 0⟧ percent of GDP. So the exporter and the airline are both right. The debt of the whole country in dollars decides whose effect is larger."),
        ("What can the central bank do?", """The currency is falling, and the debts are large. The central bank can raise the interest rate by 1.5 points.

**Predict:** is this a good idea, although it lowers investment?""",
         "pm.debt_in_foreign_money().change(i=1.5).plot(steps=True)",
         "In this example yes: the crisis is not possible any more, and output is ⟦pm.debt_in_foreign_money(i=1.5)['Y_calm'] : 1⟧ percent, and not ⟦pm.debt_in_foreign_money()['Y_crisis'] : 1⟧. But the numbers are only an example. If a high interest rate destroys the firms, it makes lenders more afraid, and this model does not have that. After 1997, economists did not agree on this question."),
    ],
    ("One letter changes the sign. A weaker currency means that e is below zero. In the last model, its effect on output is b_e minus β times the debt d. Without debts, a fall helps. When the debt is above b_e / β, it hurts.", ['pm.mundell_fleming("fixed")', "pm.debt_in_foreign_money()"]),
    [
        "A weaker currency helps exporters and hurts everybody who owes foreign money.",
        "The model of trade alone explains why the current account improves after a stop. It does not explain why output falls.",
        "Large debts in foreign money can turn a small shock into a crisis.",
    ],
    ("Two countries have the same shock. In the first one, firms borrow in their own currency from local banks. In the second one, they borrow in dollars, because the interest rate is lower. In calm years, the second country grows faster. What would you tell its government?",
     "The lower interest rate is not free: it is paid with a risk that only shows in a crisis. Each firm looks only at its own loan. Together, they bring the country above the border at which a falling currency hurts. The government can ask banks to hold more capital against loans in dollars, or limit such loans for firms that do not export."),
    "Mexico, Brazil, and Chile",
    [WDI, 'The five countries of 1998: G. A. Calvo, A. Izquierdo, and E. Talvi, "Sudden Stops, the Real Exchange Rate, and Fiscal Sustainability", NBER Working Paper 9828, 2003.'],
))

STORIES.append(Story(
    "which-crisis-was-it",
    "Which crisis was it?",
    "Four models and real numbers. Play the doctor: read the numbers of a country, and find the disease.",
    ["speculative_attack", "defend_or_quit", "sudden_stop", "debt_in_foreign_money"],
    ["K"],
    "Four countries come to you after a currency crisis. Each of them says that it did nothing wrong. You have the numbers of the years before, and you have four models. Each model leaves its own trace in the data. This lesson uses what you learned in the other lessons about crises, so do them first.",
    [
        ("The four traces", """In the first model, a government borrows from its central bank, and reserves fall for years. The next graph shows this disease.

**Predict:** which two numbers of a real country should you look at, to find it?""",
         'pm.speculative_attack().plot("attack")',
         "The budget balance and the reserves. For the other models, look at other numbers: weak output and high interest rates for a government that wants to quit, a large current account deficit that disappears in one year for a sudden stop, and large short-term debts in dollars for the last one."),
        ("Patient 1", """This is Chile. Its fixed rate ended in 1982.

**Predict:** the budget before the crisis was in surplus. Which model can you cross out, and which number is the worst one?""",
         'pm.facts.currency_crises("Chile").plot()',
         "The first model, because the government did not need money from the central bank. The worst number is the current account: −13.4 percent of GDP in 1981. When foreign lenders stopped, output fell by 11.5 percent in one year. This is the trace of a sudden stop. The firms and banks of Chile also had large debts in dollars, and you cannot see this in the graph."),
        ("Patient 2", """This is Thailand, whose fixed rate ended in July 1997. Look at the short-term debt in percent of reserves too.

**Predict:** which two of the four models fit?""",
         'pm.facts.currency_crises("Thailand").plot()',
         "The third and the fourth one. The current account was −8 percent of GDP, and two years later it was above +12 percent: lending stopped. Short-term debts were 169 percent of reserves, and the currency lost more than one third of its value, so debts in dollars became much larger. The budget was in surplus before the crisis. Its deficit came after it."),
        ("The model for patient 2", """Put a stop of the size of 1998 into the model of a sudden stop.

**Predict:** what does the model say about output with a flexible rate, and what do the data say?""",
         'pm.sudden_stop(country="Thailand", year=1998).plot("data")',
         "The model without debts expects that output rises when the currency falls. In the data, output fell by 7.6 percent. So the third model alone is not enough. A good diagnosis can need two models."),
        ("What the third model does not see", """The next model adds one thing: debts of 60 percent of GDP in dollars.

**Predict:** when the currency becomes weaker, exporters sell more. Is output now higher or lower than before?""",
         'pm.debt_in_foreign_money().plot("debt")',
         "Lower. In the worst outcome of the model, output falls by 8.8 percent. This is close to the 7.6 percent of Thailand, but the numbers of the model are examples, so do not read this as proof. The debts turn a weaker currency from help into harm. For patient 2, the third and the fourth model belong together."),
        ("Patient 3", """This is Argentina. For ten years, one peso was one dollar.

**Predict:** look at growth from 1999 on. Which model speaks about a government that no longer wants to pay the price of its promise?""",
         'pm.facts.currency_crises("Argentina").plot()',
         "The second one. Output fell in 1999, 2000, and 2001, and each year made the defense of the rate more expensive. But the budget deficit grew too, reserves fell in 2001, and firms, families, and the government had debts in dollars. All four models have something to say about Argentina. This is why economists still argue about it."),
        ("The model for patient 3", """Demand was weak for three years. In the model, let demand fall by 8 percent, and not by 3.

**Predict:** in which zone is the country now: safe, fragile, or doomed?""",
         'pm.defend_or_quit().change(a=-8).plot()',
         "Doomed. Even when people trust the rate, output is 6.4 percent below normal, and the government gives up when output is more than 5 percent below normal. With the smaller fall of 3 percent, trust could still save the rate. The numbers are examples and not data of Argentina, but the logic is the one of its three bad years."),
        ("Patient 4", """This is Bolivia. The graph ends in the year in which the fixed rate ended.

**Predict:** compare it with patient 1. Which model fits here that did not fit there?""",
         'pm.facts.currency_crises("Bolivia", before=12).plot()',
         "The first one. The budget was in deficit every year since 2014, with more than 11 percent of GDP in 2025, and the reserves without gold fell from 13.5 billion dollars almost to zero. The current account was small in the last years, so no large stop of foreign loans was needed. But there was no attack in one day. The rate on paper stayed for years after many people could no longer buy dollars at this price."),
        ("Are all numbers bad before a crisis?", """**Predict:** the table compares ten crises. Is there a country with a surplus in the budget and a small short-term debt that still had a crisis?""",
         'pm.facts.currency_crises("Malaysia").compare(pm.facts.currency_crises("Philippines"))',
         "Yes, two of them: Malaysia and the Philippines. Their neighbor Thailand had a crisis, and lenders became afraid of the whole region. This is called **contagion**. None of the four models has a neighbor, so none of them explains it well."),
        ("Your own patient", """**Your task:** choose a crisis that is not in the book, such as Türkiye in 2001 or Russia in 1998. Write down which model fits before you read the numbers of the years after the crisis.""",
         'pm.facts.currency_crises("Turkey", year=2001, before=6, after=4).plot()',
         "There is no single answer. A good diagnosis names the number that supports the model, one number that speaks against it, and one thing that the data do not show, such as the debts of firms in dollars."),
    ],
    ("The four models are changes of one model, and each of them adds one thing: a government that prints money, a government that can choose, lenders who leave, and debts in foreign money.", ["pm.speculative_attack()", "pm.debt_in_foreign_money()"]),
    [
        "Each model leaves a trace: deficits and falling reserves, weak output, a current account that jumps, or a large debt in dollars.",
        "One crisis can fit more than one model, and a surplus in the budget is no protection.",
        "A diagnosis after the crisis is much easier than a prediction before it. Many countries had the same numbers and no crisis.",
    ],
    ("A newspaper prints a list with the title \"The next ten currency crises\". It ranks countries by the current account deficit alone. What is wrong with this list, and what would you add?",
     "The table of ten crises shows countries with very different deficits, from 0.7 to more than 13 percent of GDP, so this number alone does not say much. Add the reserves, the debt that is due soon, the debts in dollars, the budget, and the exchange rate regime: a country with a flexible rate has no promise that can break. And say honestly that such a list only finds fragile countries. It does not know the day."),
    "Ten crises since 1982",
    [CRISES, CPR],
))

GROUPS = [
    Group("Start here", "flag", "The first steps with the library. No Python needed.", ["start-here"]),
    Group("The long run", "graph-up-arrow", "Why are some countries rich, and what can a poor one do?", [
        "capital-or-productivity", "can-investment-keep-growth-going", "which-disaster-leaves-a-scar", "do-poor-countries-catch-up",
        "machines-or-schools", "why-is-anybody-unemployed", "who-pays-when-money-is-printed",
    ]),
    Group("The short run", "activity", "What is a recession, and what can a central bank do about it?", [
        "what-does-a-recession-buy", "you-set-the-interest-rate", "one-oil-shock-three-central-banks", "what-can-a-bank-do-at-zero", "which-shock-was-it",
    ]),
    Group("Decisions and policy", "signpost-split", "What do families, firms, and governments do, and who pays for it?", [
        "would-you-spend-a-tax-rebate", "how-far-does-an-interest-rate-reach", "can-a-government-borrow-forever", "who-gains-from-trade",
        "should-a-country-fix-its-exchange-rate",
    ]),
    Group("Exchange rates and crises", "currency-exchange", "Where does foreign money come from, and why do fixed exchange rates break?", [
        "where-did-the-dollars-go", "how-long-can-a-central-bank-keep-its-promise", "who-pays-for-a-tax-cut-when-money-crosses-borders", "can-fear-alone-break-a-currency",
        "is-a-weaker-currency-good-news", "which-crisis-was-it",
    ]),
    Group("Evidence, and the whole economy", "search", "How do we know what we know? And how do all parts fit together?", ["do-good-laws-make-a-country-rich", "one-crisis-from-start-to-end"]),
]
LESSONS = {one.name: one for one in STORIES}
