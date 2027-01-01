"""The words for each model of the library except the Solow model: its page, one change with a question, and its typed form.

The numbers in ⟦ ⟧ come from the library itself, so they always agree with the graphs.
"""

import exchange_pages
from shapes import Learn, Page, Try, learned, tried

PAGES: dict[str, Page] = {}
TRIED: dict[str, Try] = {}
LEARNED: dict[str, Learn] = {}

# Chapter 2 ------------------------------------------------------------------------------------------

PAGES["gdp_expenditure"] = Page(
    "The expenditure on GDP",
    "Who buys what a country produces?",
    """Everything that a country produces is bought by somebody. So GDP is a sum of four parts: **consumption** of households, **investment**, **government purchases**, and **net exports**, which are exports minus imports.

Imports are in the first three parts, because people at home bought them. But nobody at home produced them, so they have to go out again, and net exports do this. When net exports are below zero, a country spends more than it produces.

This is an identity: it is true in every country and every year. It is not a theory. It does not say what happens to consumption when the government buys more.""",
    [
        ("The four parts and their sum", "Each bar starts where the one before it ended. Net exports are below zero here, so the last step goes down.", "pm.gdp_expenditure().plot()"),
        ("A country without a trade deficit", "Net exports rise to zero, and the other three parts stay.", "pm.gdp_expenditure().change(NX=0).plot(steps=True)"),
        ("Your own amounts", "The numbers can also be billions. The table gives the share of each part.", "pm.gdp_expenditure(C=1200, I=400, G=300, NX=100).table()"),
        ("The shares of a real country over the years", "Consumption is the largest part in almost every country. Choose another country in the list.", 'pm.gdp_expenditure().plot("data", country="Japan")'),
    ],
)
TRIED["gdp_expenditure"] = Try(
    "C=70, I=20, G=15, NX=-5",
    "I=25, NX=-10",
    "Firms buy new machines for 5, and all of them come from abroad. What happens to GDP?",
    "Nothing. Investment rises by 5, and net exports fall by 5, so GDP stays at ⟦new['Y'] : 0⟧. The country did not produce these machines. Domestic spending rises from ⟦old['used'] : 0⟧ to ⟦new['used'] : 0⟧.",
)
LEARNED["gdp_expenditure"] = Learn(
    """C = 70                     # consumption
I = 20                     # investment
G = 15                     # government purchases
NX = -5                    # net exports
Y = C + I + G + NX         # GDP
share_C = 100 C / Y        # share of consumption (percent)""",
    "C = 80",
    "Households buy more, and the other parts stay the same. What happens to the share of consumption?",
    "It rises from ⟦old['share_C'] : 0⟧ to ⟦new['share_C'] : 1⟧ percent. It does not rise to 80, because GDP is larger now too.",
    "Y = C + I + G",
    "These three parts are the spending of the country, and some of it goes to goods from abroad. Net exports take them out, and they add what foreigners buy here.",
)

# Chapter 3 ------------------------------------------------------------------------------------------

PAGES["growth"] = Page(
    "Constant growth",
    "How does a small growth rate turn into a large difference in income?",
    """A variable with **constant growth** rises by the same percentage every year. Each year, the growth comes on top of all the growth before, so the increases become larger and larger. This is **compounding**.

A **ratio scale** draws constant growth as a straight line, and the slope of the line is almost exactly the growth rate. The **Rule of 70** gives the doubling time: 70 divided by the growth rate in percent.""",
    [
        ("Income over 100 years", "The dotted line grows by the same amount each year, without compounding. Turn on the **ratio scale**, and look at the shape again.", "pm.growth().plot()"),
        ("One more point of growth", "Growth rises from 2 to 3 percent. The two paths start together, and the distance between them grows.", "pm.growth().change(g=0.03).plot()"),
        ("The doubling time", "The exact doubling time and the Rule of 70 are almost the same for small growth rates.", 'pm.growth().plot("doubling time")'),
    ],
    [],
    [("Figures 3.3 and 3.4", "constant growth on a linear and on a ratio scale", "pm.growth().plot()")],
)
TRIED["growth"] = Try(
    "g=0.02, y0=6",
    "g=0.03",
    "Income per person grows by 3 percent a year, and not by 2 percent. How much richer is the economy after 100 years: 1 percent, 50 percent, or more than twice as rich?",
    "More than twice as rich. Income after 100 years is ⟦after(new, 'y', 100)⟧, and not ⟦after(old, 'y', 100)⟧. The doubling time falls from ⟦old['t_double'] : 1⟧ to ⟦new['t_double'] : 1⟧ years, so the faster economy doubles more than four times in 100 years.",
)
LEARNED["growth"] = Learn(
    """g = 0.02                    # growth rate
y0 = 6                      # income per person in year 0
Δy = g y                    # increase in one year
t_double = ln(2) / ln(1 + g)  # doubling time""",
    "g = 0.07",
    "Growth is 7 percent a year. What does the Rule of 70 say about the doubling time?",
    "It says 70 / 7 = 10 years. The exact number is ⟦new['t_double'] : 1⟧ years.",
    "Δy = g",
    "The increase is a share of income, so g stands beside y. With Δy = g, income rises by the same amount each year, and there is no compounding.",
)

# Chapter 4 ------------------------------------------------------------------------------------------

PAGES["production"] = Page(
    "The production model",
    "Why does a worker in a rich country produce so much more than a worker in a poor one?",
    """Firms combine capital and labor with the **Cobb-Douglas production function**. Twice the capital and twice the labor give twice the output: these are **constant returns to scale**. But more capital with the same labor adds less and less output: this is the **diminishing marginal product of capital**.

Markets are competitive, so each input is paid its marginal product. In equilibrium, labor receives two thirds of GDP, and capital receives one third. Differences between countries come from capital per person and, above all, from **total factor productivity**.""",
    [
        ("Output and capital", "The slope of the curve is the marginal product of capital. It falls when capital rises.", "pm.production(K=8, L=64).plot()"),
        ("Output per person", "Capital per person has diminishing returns too. Move **A**, and compare its effect with the one of **K**.", 'pm.production().plot("per person")'),
        ("More capital, and the market for capital", "The supply of capital shifts to the right. The rental price falls, because each unit of capital now has less labor.", 'pm.production().change(K=2).plot("capital market", steps=True)'),
        ("More capital, and the market for labor", "The same change shifts labor demand up, because each worker has more capital. The wage rises.", 'pm.production().change(K=2).plot("labor market", steps=True)'),
        ("Who gets the output?", "The shares do not change when capital, labor, or productivity change. They depend only on alpha.", 'pm.production().plot("shares")'),
        ("Two economies", "Mainland has eight times the capital per person and four times the productivity of Islandia. Which difference matters more?", 'pm.production(A=4, K=8, name="Mainland").compare(pm.production()).plot("y*")'),
    ],
    [
        ("Can capital alone explain incomes?", "Each point is a country. The model has the same productivity everywhere here. Move **alpha**: can another exponent of capital bring the points to the dotted line?", 'pm.production().plot("predicted income", country="Bolivia")'),
        ("Capital, or productivity?", "The black curve is the production function of the United States, and the blue one belongs to the country that you choose. The distance between the two comes from productivity.", 'pm.production().plot("capital and income", country="China")'),
        ("Productivity since 1980", "Press **Play**. A country on the dotted line has as much capital per person as the United States, so all of its distance comes from productivity.", 'pm.production().plot("productivity", country="South Korea")'),
    ],
    [("Figure 4.1", "the diminishing marginal product of capital", 'pm.production().plot("per person")'), ("Figure 4.2", "the markets for capital and labor", 'pm.production().plot("capital market")'), ("Figures 4.4 and 4.6", "predicted incomes, and the production functions of the United States and China", 'pm.production().plot("capital and income")'), ("Figure 4.5", "the prediction of the model for income per person", 'pm.production().plot("predicted income")'), ("Figure 4.7", "measuring productivity so that the model fits exactly", 'pm.production().plot("productivity")')],
)
TRIED["production"] = Try(
    "A=1, K=1, L=1",
    "K=8",
    "An economy gets eight times its capital, and labor stays the same. Does output become eight times as large? What happens to the wage?",
    "Output rises from ⟦old['Y*']⟧ to ⟦new['Y*']⟧, so eight times the capital gives only twice the output: capital has diminishing returns. The wage rises from ⟦old['w*']⟧ to ⟦new['w*']⟧, and the rental price of capital falls from ⟦old['r*']⟧ to ⟦new['r*']⟧.",
)
LEARNED["production"] = Learn(
    """A = 1                      # total factor productivity
K = 8                      # capital
L = 64                     # labor
Y* = A K^(1/3) L^(2/3)     # output
r* = 1/3 × Y* / K          # rental price of capital
w* = 2/3 × Y* / L          # wage""",
    "L = 128",
    "The number of workers doubles, and capital stays the same. Does the wage rise or fall?",
    "It falls from ⟦old['w*']⟧ to ⟦new['w*']⟧, because each worker now has less capital. Output rises from ⟦old['Y*']⟧ to ⟦new['Y*']⟧, so it does not double.",
    "Y* = A K^(1/3) L^(1/3)",
    "The two exponents must add up to one. With 1/3 and 1/3, twice the inputs would give less than twice the output.",
)

# Chapter 6 ------------------------------------------------------------------------------------------

PAGES["fixed_cost"] = Page(
    "A fixed cost and increasing returns",
    "Why does twice the spending give more than twice the output?",
    """An idea is expensive to find, and cheap to use once more. A new medicine needs billions of dollars of research before the first dose exists. After that, each dose costs only a few dollars. The research is a **fixed cost**: the firm pays it once, for one dose or for a billion doses.

So output is zero until the fixed cost is paid, and then it rises in proportion to the rest of the spending. Twice the spending gives **more than twice** the output. These are **increasing returns to scale**, and the **average product**, output for each unit of spending, rises with the size of the firm.

This has a price. The **marginal cost** is what one more unit costs. A firm that sells at its marginal cost earns nothing for its research, so it makes a loss at every output. This is why new ideas need patents, public money, prizes, or another way to a price above the marginal cost.

In the usual numbers, spending is in billions of dollars and output in millions of doses, as in Figure 6.1 of the book. The price has the units of both: p=0.02 is 20 dollars for one dose.""",
    [
        ("Output for each spending", "The dotted lines start at zero, and their slope is the average product. Compare the slope at half of the spending with the slope at all of it. Then move **F** to zero.", "pm.fixed_cost().plot()"),
        ("No fixed cost", "The whole curve becomes a straight line through zero. Now both dotted lines have the same slope, and twice the spending gives exactly twice the output.", "pm.fixed_cost().change(F=0).plot()"),
        ("How much does the firm have to sell?", "The black line shows all costs. It starts at the fixed cost, and its slope is the marginal cost. The firm breaks even where the two lines cross.", 'pm.fixed_cost().plot("break even")'),
        ("A price equal to the marginal cost", "The two lines are parallel, so they never cross. The firm never earns back its research.", 'pm.fixed_cost().change(p=0.01).plot("break even", steps=True)'),
        ("A computer program", "A program costs 100 million dollars to write, and each copy costs 1 dollar. Output is in millions of copies here. At a price of 20 dollars, the firm needs to sell only a few million copies. Move **p** down to 2.", 'pm.fixed_cost(F=100, b=1, p=20).plot("break even")'),
    ],
    [],
    [("Figure 6.1", "a fixed cost leads to increasing returns", "pm.fixed_cost().plot()"), ("Figure 6.7", "the word processor, here with its revenue and its costs", 'pm.fixed_cost(F=100, b=1, p=20).plot("break even")')],
)
TRIED["fixed_cost"] = Try(
    "F=2.5, b=100, X=7.2, p=0.02",
    "p=0.015",
    "The price falls by one quarter, from 20 to 15 dollars for one dose. By how much does the break-even output rise: by one quarter, or by more?",
    "By much more: it doubles, from ⟦old['Y_even'] : 0⟧ to ⟦new['Y_even'] : 0⟧ million doses. What counts is the distance between the price and the marginal cost of 10 dollars. This distance falls from 10 to 5 dollars, so the firm needs twice as many doses to pay for its research.",
)
LEARNED["fixed_cost"] = Learn(
    """F = 2.5                    # fixed cost
b = 100                    # output for each unit of input above the fixed cost
X = 7.2                    # input
p = 0.02                   # price of one unit of output
Y = b max(0, X - F)        # output
AP = Y / X                 # average product
c = 1 / b                  # marginal cost
Y_even = F / (p - c)       # break-even output""",
    "X = 14.4",
    "The firm spends twice as much. What happens to the average product?",
    "It rises from ⟦old['AP'] : 1⟧ to ⟦new['AP'] : 1⟧ units of output for each unit of input. The fixed cost is the same, and it is a smaller part of the larger spending. However large the firm becomes, the average product stays below 100, the output that one unit of input gives without a fixed cost.",
    "Y = b (X - F)",
    "This line is right only when the spending is larger than the fixed cost. Below it, the output would be a number below zero. The word max takes the larger one of two numbers, so output is zero there.",
)

PAGES["romer"] = Page(
    "The Romer model",
    "What can keep income per person rising, decade after decade?",
    """An idea is **nonrival**: one person can use it without taking it away from another one. So one new idea raises the output of every worker. In the Romer model, a part of the people does research, and the stock of ideas never wears out.

In the long run, the economy is on a **balanced growth path**, where output per person grows at a constant rate. This rate depends on population growth and on the importance of ideas. A higher research productivity raises the **level** of the path, and not its slope. A larger research share does the same, as long as the share is not too large: more researchers find more ideas, but fewer people produce output.

The growth rate is about γ n. This is an approximation for small rates. In whole years, the exact rate is (1 + n)^γ − 1, and the graphs use this number: with γ = 0.6 and n = 0.05, it is 2.97 percent, and not 3.""",
    [
        ("The balanced growth path", "The scale is a ratio scale, so a straight line is constant growth.", "pm.romer(gamma=0.7).plot()"),
        ("A rise in the research share, step by step", "Fewer people produce output, and more people look for ideas. Output per person falls at once, and then it grows faster for many years.", "pm.romer(l=0.03).change(l=0.35).plot(steps=True)"),
        ("A rise in research productivity", "New ideas arrive faster. Growth is high at first, and then it returns to the old rate, on a higher path.", "pm.romer().change(z=8).plot()"),
        ("The growth rate", "Only population growth and the importance of ideas change the growth rate in the long run.", 'pm.romer().change(n=0.03).plot("growth")'),
        ("The best research share", "More researchers give more ideas, but fewer people produce output. One share gives the highest path.", 'pm.romer().plot("research share")'),
    ],
    [],
    [("Figure 6.2", "the balanced growth path", "pm.romer(gamma=0.7).plot()"), ("Figure 6.3", "a rise in research productivity", "pm.romer().change(z=8).plot()"), ("Figure 6.4", "a rise in the research share", "pm.romer(l=0.03).change(l=0.35).plot()")],
)
TRIED["romer"] = Try(
    "z=1, l=0.1, gamma=0.6, n=0.05, N0=1",
    "z=2",
    "Each researcher finds twice as many ideas. Does output per person jump at once? And does it grow faster forever?",
    "Two times no. In year 0, output per person is still ⟦new['y']⟧, because the stock of ideas is the same. Then growth is higher for many years. In the long run, the growth rate returns to about ⟦100 * new['g_y*']⟧ percent a year, but the path is ⟦100 * (new['y*'] / old['y*'] - 1) : 0⟧ percent higher than before.",
)
LEARNED["romer"] = Learn(
    """z = 1                      # research productivity
l = 0.1                    # research share
gamma = 0.6                # importance of ideas
n = 0.05                   # population growth rate
N0 = 1                     # population in year 0
A0 = 2                     # stock of ideas in year 0
y = (1 - l) A^gamma        # output per person
ΔA = z l N                 # new ideas
ΔN = n N                   # new people
g_y* = gamma n             # growth rate on the balanced growth path""",
    "n = 0.02",
    "The population grows by 2 percent a year, and not by 5 percent. What happens to growth in the long run?",
    "It falls from ⟦100 * old['g_y*']⟧ to ⟦100 * new['g_y*']⟧ percent a year. New ideas need more and more researchers, and their number grows with the population.",
    "ΔA = z l N - 0.05 A",
    "Ideas do not wear out. Capital has depreciation, but an old idea is as useful as before.",
)

PAGES["solow_romer"] = Page(
    "The Solow and Romer model",
    "What do capital and ideas do together?",
    """This model has both engines. **Ideas** give growth in the long run, as in the Romer model. **Capital** gives transition dynamics, as in the Solow model: an economy below its balanced growth path grows faster until it reaches the path.

Capital also makes ideas more powerful. A new idea raises output, a part of this output is invested, and the new capital raises output once more. So the long-run growth rate is one and a half times the one of the Romer model.""",
    [
        ("A rise in the investment rate", "Output per person rises to a higher balanced growth path, year by year.", "pm.solow_romer().change(s=0.15).plot()"),
        ("Growth during the transition", "Growth is higher for some decades, and then it returns to the old rate.", 'pm.solow_romer().change(s=0.15).plot("growth")'),
        ("The capital-output ratio", "The investment rate changes this ratio forever. Research productivity changes it only for a time.", 'pm.solow_romer().change(s=0.15).plot("capital output")'),
    ],
    [],
    [("Figure 6.8", "output after a rise in the investment rate", "pm.solow_romer().change(s=0.6).plot()")],
)
TRIED["solow_romer"] = Try(
    "s=0.05, d=0.02, z=1, l=0.1, gamma=2/3, n=0.03, N0=1",
    "s=0.1",
    "The investment rate doubles from 5 to 10 percent. Does the economy grow faster forever, as an economy with more ideas?",
    "No. Growth is higher only during the transition. The growth rate of the balanced growth path stays at ⟦100 * new['g_y*']⟧ percent a year. The capital-output ratio on the path rises from ⟦old['KY*']⟧ to ⟦new['KY*']⟧, so the level of output per person is higher.",
)
LEARNED["solow_romer"] = Learn(
    """s = 0.05                   # investment rate
d = 0.02                   # depreciation rate
z = 1                      # research productivity
l = 0.1                    # research share
gamma = 2/3                # importance of ideas
n = 0.03                   # population growth rate
N0 = 1                     # population in year 0
A0 = 3.33                  # stock of ideas in year 0
K0 = 3                     # capital in year 0
Y = A^gamma K^(1/3) ((1 - l) N)^(2/3)   # output
y = Y / N                  # output per person
ΔK = s Y - d K             # net investment
ΔA = z l N                 # new ideas
ΔN = n N                   # new people""",
    "K0 = 1",
    "A war destroys two thirds of the capital. Is output per person lower forever?",
    "No. In year 0, output per person is ⟦new['y']⟧, and not ⟦old['y']⟧. Then the economy grows faster than before, and it returns to the same balanced growth path.",
    "ΔK = s Y",
    "Capital wears out, so depreciation has to be taken away: ΔK = s Y - d K.",
)

# Chapter 7 ------------------------------------------------------------------------------------------

PAGES["labor_market"] = Page(
    "The labor market",
    "What decides how many people work, and what they earn?",
    """**Labor demand** falls with the wage: an additional worker adds less and less output, so firms hire more people only at a lower wage. **Labor supply** rises with the wage, because more people want to work when work pays more. The market clears where the two lines cross.

Two things can keep the market away from this point. A **tax** puts a wedge between the wage that a firm pays and the wage that a worker takes home. Both pay a part of it, whatever the law says, and the slopes of the two lines decide how large each part is. A **rigid wage** cannot fall, so after a fall in demand some people who want a job do not find one.""",
    [
        ("Demand, supply, and the equilibrium", "Move **a_d**, the intercept of labor demand, and see which line shifts.", "pm.labor_market().plot()"),
        ("A tax on labor income", "The supply line turns, because workers keep only a part of the wage. The bar between the two lines is the tax wedge, and the shaded area is the tax revenue. The dotted line inside it is the wage without the tax: the part above it is paid by firms, and the part below it by workers.", "pm.labor_market().change(tau=0.25).plot(steps=True)"),
        ("A fall in labor demand", "Labor demand shifts down, and the economy moves along the supply line to a new equilibrium.", "pm.labor_market().change(a_d=80).plot(steps=True)"),
        ("The same fall with a rigid wage", "The wage cannot fall below 55. Employment falls by more, and some people are unemployed.", "pm.labor_market(w_bar=55).change(a_d=80).plot(steps=True)"),
        ("Employment for every tax rate", "Each point of this line is one equilibrium.", 'pm.labor_market().plot("tax")'),
        ("The tax revenue for every tax rate", "This graph is not in the book. A higher tax takes more from each worker, but fewer people work. At some tax rate, the revenue is at its highest.", 'pm.labor_market().change(tau=0.25).plot("tax revenue")'),
    ],
    [],
    [("Figure 7.3", "the labor market", "pm.labor_market().plot()"), ("Figure 7.4", "an income tax", "pm.labor_market().change(tau=0.25).plot()"), ("Figure 7.5", "a fall in labor demand", "pm.labor_market().change(a_d=80).plot()"), ("Figure 7.6", "a fall in labor demand with a rigid wage", "pm.labor_market(w_bar=55).change(a_d=80).plot()")],
)
TRIED["labor_market"] = Try(
    "a_d=100, b_d=1, a_s=10, b_s=1",
    "a_d=80",
    "The demand for labor falls by 20 at every wage. Do the wage and employment both fall? By 20 each?",
    "Both fall, but by less than 20. Employment falls from ⟦old['L*']⟧ to ⟦new['L*']⟧, and the wage falls from ⟦old['w*']⟧ to ⟦new['w*']⟧. The lower wage brings a part of the jobs back.",
)
LEARNED["labor_market"] = Learn(
    """a_d = 100                  # intercept of labor demand
b_d = 1                    # slope of labor demand
a_s = 10                   # intercept of labor supply
b_s = 1                    # slope of labor supply
L* = (a_d - a_s) / (b_d + b_s)   # employment
w* = a_d - b_d L*          # wage""",
    "a_s = 30",
    "People ask for a higher wage before they work, for example because of a generous benefit. Which line shifts, and what happens to the wage and to employment?",
    "Labor supply shifts up, and labor demand stays where it is. The wage rises from ⟦old['w*']⟧ to ⟦new['w*']⟧, and employment falls from ⟦old['L*']⟧ to ⟦new['L*']⟧.",
    "w* = a_s - b_s L*",
    "Labor supply rises with the wage, so its slope has a plus: w* = a_s + b_s L*. With a_d and b_d, the line is labor demand, and its slope has a minus.",
)

PAGES["bathtub"] = Page(
    "The bathtub model of unemployment",
    "Why is there always some unemployment?",
    """Each month, some workers lose their job, and some of the unemployed find one. Unemployment is like the water in a bathtub: it rises when more flows in than out.

When the two flows are equal, the unemployment rate stays the same. This is the **natural rate of unemployment**. It depends on two numbers only: the **job separation rate** and the **job finding rate**.""",
    [
        ("Inflow, outflow, and the path", "Unemployment starts at 10 percent. The outflow is larger than the inflow, so unemployment falls month by month.", "pm.bathtub().plot()"),
        ("A higher job finding rate, step by step", "The outflow line turns up, and the economy converges to a lower natural rate.", "pm.bathtub().change(f=0.3).plot(steps=True)"),
        ("The path of unemployment", "More people lose their job each month. How long does the way to the new natural rate take?", 'pm.bathtub(u0=None).change(s=0.02).plot("path")'),
        ("The natural rate", "Each job separation rate has its natural rate.", 'pm.bathtub().plot("natural rate")'),
    ],
)
TRIED["bathtub"] = Try(
    "s=0.01, f=0.2, u0=0.1",
    "s=0.02",
    "Each month, 2 percent of the workers lose their job, and not 1 percent. Does the natural rate double?",
    "Almost. It rises from ⟦100 * old['u*']⟧ to ⟦100 * new['u*']⟧ percent. It does not double exactly, because with more unemployment there are fewer workers who can lose a job.",
)
LEARNED["bathtub"] = Learn(
    """s = 0.01                   # job separation rate
f = 0.2                    # job finding rate
u0 = 0.1                   # unemployment rate in month 0
Δu = s (1 - u) - f u       # inflow minus outflow
u* = s / (s + f)           # natural rate of unemployment""",
    "f = 0.1",
    "The unemployed need twice as long to find a job. What happens to the natural rate, and does unemployment still fall from 10 percent?",
    "The natural rate rises from ⟦100 * old['u*']⟧ to ⟦100 * new['u*']⟧ percent. Unemployment still falls from 10 percent, but only a little.",
    "Δu = s - f u",
    "Only people with a job can lose it, so the inflow is s (1 - u), and not s.",
)

# Chapter 8 ------------------------------------------------------------------------------------------

PAGES["quantity_theory"] = Page(
    "The quantity theory of money",
    "What makes prices rise year after year?",
    """The **quantity equation** says that the money in an economy, times the number of times that it changes hands, is equal to the value of all goods that people buy: M V = P Y. The quantity theory adds that velocity V is constant, and that real GDP does not depend on money in the long run.

So the money supply decides the price level, and the growth of money decides inflation: inflation is **money growth minus the growth of real GDP**. This rule for growth rates is an approximation that is good for low rates. The graph of the price level uses the exact numbers.""",
    [
        ("Money growth and inflation", "Each point of money growth adds one point of inflation.", "pm.quantity_theory().plot()"),
        ("Faster money growth", "The central bank lets the money supply grow by 10 percent a year. The economy moves along the line.", "pm.quantity_theory().change(g_M=10).plot(steps=True)"),
        ("The price level over the years", "The same change over time. Inflation is higher, so the price level rises faster each year.", 'pm.quantity_theory().change(g_M=10).plot("price level")'),
        ("Twice the money", "The money supply doubles once. The price level doubles, and inflation stays the same.", 'pm.quantity_theory().change(M0=200).plot("price level")'),
    ],
    [
        ("Money growth and inflation around the world", "Each point shows the simple averages of the yearly rates of a country since 1990, so a few years of very high inflation count a lot. Both averages use the same years. The book uses all years of each series, so some points stand at another place there. The line is the quantity theory, and **g_Y** moves it. Point at a country to see its years.", 'pm.quantity_theory().plot("countries", country="Bolivia")'),
    ],
    [("Figure 8.4", "money growth and inflation around the world", 'pm.quantity_theory().plot("countries")')],
)
TRIED["quantity_theory"] = Try(
    "g_M=5, g_Y=3, g_V=0, M0=100, V0=2, Y0=200",
    "g_Y=1",
    "Real GDP grows by 1 percent a year, and not by 3 percent. Money grows as before. Does inflation rise or fall?",
    "It rises from ⟦old['π*']⟧ to ⟦new['π*']⟧ percent. The same new money now meets fewer new goods.",
)
LEARNED["quantity_theory"] = Learn(
    """g_M = 5                    # growth of the money supply (percent)
g_Y = 3                    # growth of real GDP (percent)
g_V = 0                    # growth of velocity (percent)
pi* = g_M + g_V - g_Y      # inflation (percent)""",
    "g_M = 3",
    "The money supply grows as fast as real GDP. What is inflation?",
    "It is ⟦new['π*']⟧ percent. The new money is just enough for the new goods.",
    "pi* = g_M + g_V + g_Y",
    "More goods for the same money mean lower prices, so the growth of real GDP has a minus.",
    ("The price level", "The same theory for the level of prices, and not for its growth.", "M = 100                    # money supply\nV = 2                      # velocity of money\nY = 200                    # real GDP\nP* = M V / Y               # price level"),
)

PAGES["seigniorage"] = Page(
    "Seigniorage",
    "How much inflation does a government need to pay for a deficit with new money?",
    """A government can pay for its spending with taxes, with loans, or with new money. The revenue from new money is called **seigniorage**. The people who hold money pay for it, because their money buys less every year. So it is also called the **inflation tax**.

Faster money growth brings more revenue, but the revenue has a **ceiling**: it stays below 1/V of GDP, where V is the velocity of currency. With V = 12, this is about 8 percent of GDP. A deficit close to the ceiling needs extremely fast money growth. This is how a hyperinflation begins.""",
    [
        ("Seigniorage and the deficit", "The curve shows the revenue for every rate of money growth. The deficit is 3 percent of GDP.", "pm.seigniorage().plot()"),
        ("A larger deficit", "The deficit rises from 3 to 5 percent of GDP. The economy moves along the curve, and the curve becomes flatter and flatter.", "pm.seigniorage().change(sigma=5).plot(steps=True)"),
        ("People hold less currency", "When inflation is high, people spend their money faster. The curve shifts down, and the same deficit needs more inflation.", "pm.seigniorage().change(V=16).plot(steps=True)"),
        ("Inflation for every deficit", "Each additional percent of GDP costs more inflation than the one before.", 'pm.seigniorage().change(sigma=5).plot("inflation")'),
    ],
)
TRIED["seigniorage"] = Try(
    "sigma=3, V=12, g_Y=3",
    "sigma=6",
    "The deficit that new money has to pay doubles from 3 to 6 percent of GDP. Does inflation double too?",
    "It rises much more, from ⟦old['π'] : 0⟧ to ⟦new['π'] : 0⟧ percent a year. The revenue depends on the share of new money in all money, and this share cannot become larger than 100 percent. So each additional percent of GDP needs a larger rise of inflation.",
)
LEARNED["seigniorage"] = Learn(
    """sigma = 3                               # deficit paid with new money (percent of GDP)
V = 12                                  # velocity of currency
g_Y = 3                                 # growth of real GDP (percent)
g_M = 100 sigma V / (100 - sigma V)     # money growth (percent)
pi = 100 ((100 + g_M) / (100 + g_Y) - 1)   # inflation (percent)""",
    "sigma = 2",
    "The deficit falls to 2 percent of GDP. How fast does money have to grow?",
    "By ⟦new['g_M'] : 1⟧ percent a year, and inflation is ⟦new['π'] : 1⟧ percent.",
    "g_M = 100 sigma V / (100 + sigma V)",
    "The new money is a part of all money at the end of the year, so the sign below the line is a minus. With a plus, there would be no ceiling for the deficit.",
)

PAGES["fisher"] = Page(
    "The Fisher equation",
    "Who gains and who loses when inflation rises?",
    """The **nominal interest rate** says how many more dollars you get back. The **real interest rate** says how many more goods you can buy with them. The difference is inflation: R = i - π. This is an approximation that is good for low rates. Exactly, 1 + R = (1 + i) / (1 + π), with rates as fractions.

A borrower and a lender agree on a nominal rate, and they have an inflation rate in mind. When inflation is higher than they expected, the borrower pays back less in goods, so the borrower gains and the lender loses. A tax on nominal interest makes the real return after tax fall when inflation rises.""",
    [
        ("The real interest rate", "Inflation is on the horizontal axis. The nominal rate stays, so one more point of inflation takes one point from the real rate.", "pm.fisher().plot()"),
        ("A surprise", "Both sides expected an inflation of 2 percent, and it was 8 percent.", "pm.fisher(pi_e=2).change(pi=8).plot(steps=True)"),
        ("A tax on interest", "The tax takes a part of the nominal interest, also of the part that only makes up for inflation.", 'pm.fisher(tau=0.25).plot("after tax")'),
    ],
)
TRIED["fisher"] = Try(
    "i=4, pi=2",
    "pi=8",
    "A bank pays 4 percent, and inflation rises from 2 to 8 percent. Can the real interest rate be below zero?",
    "Yes. It falls from ⟦old['R']⟧ to ⟦new['R']⟧ percent. The saver gets more dollars, but these dollars buy fewer goods than before.",
)
LEARNED["fisher"] = Learn(
    """i = 4                      # nominal interest rate (percent)
pi = 2                     # inflation (percent)
R = i - pi                 # real interest rate (percent)""",
    "i = 10",
    "The nominal rate rises to 10 percent. What must inflation be, so that the real rate stays at 2 percent?",
    "With an inflation of 2 percent, the real rate is now ⟦new['R']⟧ percent. It is 2 percent again when inflation is 8 percent.",
    "R = i + pi",
    "Inflation makes the money that comes back less valuable, so it has a minus.",
)

# Chapter 9 ------------------------------------------------------------------------------------------

PAGES["okun_law"] = Page(
    "The law of Okun",
    "How many jobs does a recession cost?",
    """When output is below potential, firms need fewer workers, and unemployment rises above its natural rate. The **law of Okun** gives the size: for each percent of output below potential, unemployment is **half a point** higher.

The rule also works with growth rates. When the economy grows as fast as potential output, unemployment stays the same.""",
    [
        ("Short-run output and unemployment", "At a short-run output of zero, unemployment is at its natural rate.", "pm.okun_law().plot()"),
        ("A recession", "Output falls to 2 percent below potential. The economy moves along the line.", "pm.okun_law().change(Y_tilde=-2).plot(steps=True)"),
        ("Growth and unemployment", "The change in unemployment for each growth rate of output.", 'pm.okun_law().change(g=-1).plot("growth")'),
        ("A business cycle", "Eight years with a recession and a boom. Unemployment is highest when output is farthest below potential.", 'pm.okun_law().change(Y_tilde=-3).plot("cycle")'),
    ],
    [
        ("Okun's law in the United States", "One point for each year since 1960. Move **slope** until the line fits best.", 'pm.okun_law().plot("united states")'),
        ("Actual and potential GDP since 1929", "On the ratio scale, the two lines are almost the same. The distance between them, on the right, is short-run output.", 'pm.okun_law().plot("actual and potential")'),
    ],
    [("Figure 9.1", "economic fluctuations and short-run output", 'pm.okun_law(Y_tilde=3).plot("cycle")'), ("Figure 9.8", "the law of Okun", "pm.okun_law().plot()"), ("Figures 9.2 and 9.3", "actual and potential GDP of the United States, and short-run output (yearly averages)", 'pm.okun_law().plot("actual and potential")'), ("Figure 9.8", "the data of the United States", 'pm.okun_law().plot("united states")')],
)
TRIED["okun_law"] = Try(
    "Y_tilde=0, u_bar=5, slope=0.5, g=2, g_bar=2",
    "Y_tilde=-4",
    "Output falls to 4 percent below potential. The natural rate of unemployment is 5 percent. What is the unemployment rate?",
    "It is ⟦new['u']⟧ percent: 5 percent, and half of 4 percent more.",
)
LEARNED["okun_law"] = Learn(
    """Y_tilde = -2               # short-run output (percent)
u_bar = 5                  # natural rate of unemployment (percent)
u = u_bar - 1/2 × Y_tilde  # unemployment rate (percent)""",
    "Y_tilde = 2",
    "The economy is in a boom. Can unemployment be below its natural rate?",
    "Yes. It is ⟦new['u']⟧ percent. The natural rate is no lower limit, but a boom also raises inflation, as the Phillips curve shows.",
    "u = u_bar + 1/2 × Y_tilde",
    "A higher output means more jobs, so unemployment is lower. The slope has a minus.",
)

PAGES["phillips_curve"] = Page(
    "The Phillips curve",
    "What does a boom do to inflation?",
    """In a boom, firms are busy, and they raise their prices by more than usual. In a slump, they raise them by less. So **short-run output changes inflation**. The usual rise is the inflation that people expect, and in this model they expect the inflation of last year.

With a short-run output of zero, inflation stays where it is. To bring it down, an economy has to accept some years with output below potential. This is the cost of a **disinflation**. An **inflation shock**, such as a rise in the price of oil, shifts the whole curve.""",
    [
        ("The curve of this year", "At a short-run output of zero, inflation is equal to the inflation of last year.", "pm.phillips_curve().plot()"),
        ("A boom", "A change of short-run output is a movement along the curve.", "pm.phillips_curve().change(Y_tilde=2).plot(steps=True)"),
        ("An oil shock", "Inflation is higher at every output, so the curve shifts up.", "pm.phillips_curve().change(o=2).plot(steps=True)"),
        ("A disinflation, year by year", "Inflation is 10 percent. Output stays 2 percent below potential for five years, and inflation falls by one point each year.", 'pm.phillips_curve(pi_start=10).change(Y_tilde=-2).plot("path")'),
    ],
    [
        ("The Phillips curve in the United States", "One point for each year since 1961. Move **nu** until the line fits best. The years far from the line had shocks, such as the price of oil in 1974.", 'pm.phillips_curve().plot("united states")'),
    ],
    [("Figures 9.6 and 12.7", "the Phillips curve", "pm.phillips_curve().plot()"), ("Figure 12.8", "an oil price increase", "pm.phillips_curve().change(o=2).plot()"), ("Figures 12.11 and 12.12", "a recession and falling inflation", 'pm.phillips_curve(pi_start=10).change(Y_tilde=-2).plot("path")'), ("Figure 9.7", "measuring the Phillips curve", 'pm.phillips_curve().plot("united states")'), ("Figure 13.4", "the aggregate supply curve, which is the Phillips curve", "pm.phillips_curve(nu=1).plot()")],
)
TRIED["phillips_curve"] = Try(
    "Y_tilde=0, nu=0.5, o=0, years=5, pi_start=2",
    "Y_tilde=2",
    "Output is 2 percent above potential. How high is inflation in this year, and does the curve shift?",
    "It is ⟦new['π']⟧ percent, one point more than last year. The curve does not shift, because short-run output is on its axis. When the boom lasts, each year adds one more point, because people then expect the higher inflation. The graph \"path\" shows these years.",
)
LEARNED["phillips_curve"] = Learn(
    """Y_tilde = 2                # short-run output (percent)
nu = 0.5                   # sensitivity of inflation to short-run output
o = 0                      # inflation shock (points)
past pi = 2                # inflation of last year (percent)
pi = past pi + nu Y_tilde + o   # inflation (percent)""",
    "Y_tilde = -4",
    "Output is 4 percent below potential. Is inflation below zero?",
    "No. It is ⟦new['π']⟧ percent: two points lower than last year. A slump lowers inflation, and it takes some time until prices fall.",
    "pi = nu Y_tilde + o",
    "Firms start from the inflation that they expect, which is the one of last year. Without it, inflation would be zero whenever output is at potential.",
)

# Chapter 11 -----------------------------------------------------------------------------------------

PAGES["is_curve"] = Page(
    "The IS curve",
    "When the real interest rate rises, how far does output fall?",
    """A firm invests when a new machine earns more than the money in the bank. The machine earns the **marginal product of capital**, and the bank pays the **real interest rate**. When the interest rate is above the marginal product, firms invest less, and output falls below potential. This is the **IS curve**.

A change of the interest rate is a movement **along** the curve. A change in demand at a given interest rate **shifts** the curve: more consumption, more government purchases, or more optimism of firms. With a multiplier, the effect on output is larger than the first change in spending.""",
    [
        ("The curve", "When the real interest rate is equal to the marginal product of capital, short-run output is zero.", "pm.is_curve().plot()"),
        ("A higher interest rate", "The interest rate is on the axis, so the economy moves along the curve.", "pm.is_curve().change(R=6).plot(steps=True)"),
        ("A demand shock", "At each interest rate, people want to buy more. The curve shifts to the right.", "pm.is_curve().change(a=2).plot(steps=True)"),
        ("The multiplier", "Less income means less consumption, and less consumption means less income. Each round is smaller than the one before.", 'pm.is_curve(x=1/3).change(R=6).plot("multiplier")'),
    ],
    [],
    [("Figure 11.2", "the IS curve", "pm.is_curve().plot()"), ("Figure 11.3", "an increase in the real interest rate", "pm.is_curve().change(R=6).plot()"), ("Figure 11.4", "an aggregate demand shock", "pm.is_curve().change(a=2).plot()"), ("Figure 11.7", "a reduction in the real interest rate", "pm.is_curve().change(R=4).plot()"), ("Figure 11.8", "pessimistic consumers", "pm.is_curve().change(a=-2).plot()")],
)
TRIED["is_curve"] = Try(
    "R=5, a=0, b=2, r_bar=5",
    "R=6",
    "The real interest rate rises from 5 to 6 percent. Does the IS curve shift? What happens to short-run output?",
    "The curve does not shift. The interest rate is on the vertical axis, so the economy moves along the curve. Short-run output falls from 0 to ⟦new['Y_tilde']⟧ percent, because each point of the interest rate takes away two percent of output.",
)
LEARNED["is_curve"] = Learn(
    """R = 5                      # real interest rate (percent)
a = 0                      # aggregate demand shock (percent)
b = 2                      # sensitivity of output to the interest rate
r_bar = 5                  # marginal product of capital (percent)
Y_tilde = a - b (R - r_bar)   # short-run output (percent)""",
    "r_bar = 6",
    "New machines earn 6 percent, and not 5 percent. The interest rate stays at 5 percent. Which way does the curve shift?",
    "To the right. Investment pays more now than the bank, so firms invest more, and short-run output rises from 0 to ⟦new['Y_tilde']⟧ percent.",
    "Y_tilde = a - b (r_bar - R)",
    "Investment falls when the interest rate is above the marginal product of capital. So R has to stand first: a - b (R - r_bar).",
)

# Chapter 12 -----------------------------------------------------------------------------------------

PAGES["life_cycle"] = Page(
    "The life-cycle model of consumption",
    "Why does consumption change so little when income changes so much?",
    """Most people earn little when they are young, much more in the middle of their life, and little again when they are old. But they eat every day. The **life-cycle model** says that a household looks at the income of its whole life, and consumes its average income in every year.

So the household borrows, or gets help from its family, when it is young. It saves in the years with a high income, and it uses these savings in old age. There is no interest in this model, so all saving of the middle years is exactly as large as all borrowing and all use of savings together.

This is the reason why consumption in the IS curve depends on potential output, and not on the output of the present year: in a short recession, households use their savings and go on as before.""",
    [
        ("Income and consumption", "Income rises and falls, and consumption is flat. The green area is saving, and the brown areas are borrowing and the use of savings.", "pm.life_cycle().plot()"),
        ("A longer work", "The household works until age 70. It has more income in only five years, and it consumes more in every year of its life.", "pm.life_cycle().change(retire=70).plot(steps=True)"),
        ("A longer life", "The same income has to pay for ten more years, so consumption falls, and the household saves more.", "pm.life_cycle().change(T=90).plot(steps=True)"),
    ],
    [],
    [("Figure 11.5", "the life-cycle model of consumption", "pm.life_cycle().plot()")],
)
TRIED["life_cycle"] = Try(
    "y_low=1, y_high=7.5, retire=65, T=80",
    "retire=70",
    "The household works for five more years. Does it consume more only in these five years, or in every year? And by how much?",
    "In every year, from age 0 to age 80: consumption rises from ⟦old['C'] : 2⟧ to ⟦new['C'] : 2⟧. The five additional years bring an income of ⟦new['Y_life'] - old['Y_life'] : 1⟧, and the household spreads it over all 80 years.",
)
LEARNED["life_cycle"] = Learn(
    """y_low = 1                  # income of one year when young and when old
y_high = 7.5               # highest income of one year
retire = 65                # age of retirement
T = 80                     # length of life (years)
Y_life = y_low T + (y_high - y_low) (retire - 37.5)   # income of the whole life
C = Y_life / T             # consumption of each year""",
    "T = 90",
    "The household lives ten years longer, and it works as long as before. What happens to its consumption?",
    "It falls from ⟦old['C'] : 2⟧ to ⟦new['C'] : 2⟧ in every year. The ten additional years bring only the low income of old age, so the average income is lower.",
    "C = Y_life / retire",
    "The income of a life has to pay for all years, and not only for the years until retirement. With retire in the place of T, nothing would be left for old age.",
)

PAGES["is_mp"] = Page(
    "Monetary policy in the IS/MP diagram",
    "How can one overnight interest rate move the output of a country?",
    """The central bank sets the **nominal** interest rate. Inflation is sticky, so in the short run a change of the nominal rate is also a change of the **real** rate. The **MP curve** is a horizontal line at this rate, and the IS curve then gives short-run output.

The central bank can use its rate to answer a shock. When demand falls, a lower rate brings output back to potential. There is a limit: the nominal rate cannot go below zero. At the **zero lower bound**, the central bank may not be able to do enough.""",
    [
        ("The diagram", "The MP curve crosses the IS curve at a short-run output of zero.", "pm.is_mp().plot()"),
        ("A higher policy rate, step by step", "The MP curve shifts up, and the economy moves along the IS curve.", "pm.is_mp().change(i=8).plot(steps=True)"),
        ("A fall in demand, and no answer", "The IS curve shifts to the left. The interest rate stays the same, and output falls.", "pm.is_mp().change(a=-2).plot(steps=True)"),
        ("The answer of the central bank", "It lowers its rate by one point, and output is back at potential.", "pm.is_mp(a=-2).change(i=6).plot(steps=True)"),
        ("A financial crisis", "Firms borrow at a rate far above the one of the central bank, and the central bank cannot go below zero.", "pm.is_mp(i=2, pi=2, a=-2, b=1, r_bar=2).change(f=4).plot(steps=True)"),
    ],
    [],
    [("Figure 12.3", "the MP curve in the IS/MP diagram", "pm.is_mp().plot()"), ("Figures 12.4 and 12.10", "raising the interest rate", "pm.is_mp().change(i=8).plot()"), ("Figure 12.5", "stabilizing the economy after a housing bubble", "pm.is_mp(a=-2).change(i=6).plot()"), ("Figure 14.2", "a housing bubble and a financial crisis", "pm.is_mp(i=2, pi=2, a=-2, b=1, r_bar=2).change(f=4).plot()")],
)
TRIED["is_mp"] = Try(
    "i=7, pi=2, a=0, b=2, r_bar=5",
    "i=8",
    "The central bank raises its nominal rate from 7 to 8 percent. Inflation does not move in the short run. Which curve shifts, and what happens to output?",
    "The MP curve shifts up, because the real rate rises from ⟦old['R']⟧ to ⟦new['R']⟧ percent. The IS curve stays. Short-run output falls from 0 to ⟦new['Y_tilde']⟧ percent.",
)
LEARNED["is_mp"] = Learn(
    """i = 7                      # nominal interest rate (percent)
pi = 2                     # inflation (percent)
a = 0                      # aggregate demand shock (percent)
b = 2                      # sensitivity of output to the interest rate
r_bar = 5                  # marginal product of capital (percent)
R = i - pi                 # real interest rate: the MP curve
Y_tilde = a - b (R - r_bar)   # short-run output: the IS curve""",
    "pi = 3",
    "Inflation rises to 3 percent, and the central bank leaves its nominal rate at 7 percent. Does output rise or fall?",
    "It rises to ⟦new['Y_tilde']⟧ percent. With more inflation, the same nominal rate is a lower real rate, ⟦new['R']⟧ percent. To hold the real rate, the central bank has to raise its nominal rate.",
    "R = i",
    "Firms look at the real interest rate, so inflation has to be taken away: R = i - pi.",
)

PAGES["money_market"] = Page(
    "The money market",
    "How does a central bank set an interest rate?",
    """Cash pays no interest. So the **nominal interest rate** is the price of holding money: when it is higher, people keep less money in their pockets and more on their savings accounts. This is the **demand for money**, a falling line.

The central bank can choose the **supply of money**. Then the supply is an upright line, and the market gives the interest rate at which people want to hold exactly this amount. Less money means a higher rate.

But the demand for money changes all the time, for example before a holiday, and with a fixed supply each of these changes would move the interest rate. So central banks of today choose the **interest rate**, and supply as much money as people want to hold at this rate. Then the supply is a flat line. A central bank can choose one of the two numbers, and never both.

In the model, one more point of the interest rate lowers the demand for money by one unit.""",
    [
        ("Demand and supply", "People want to hold exactly the supply of money when the interest rate is 5 percent.", "pm.money_market().plot()"),
        ("Less money", "The central bank takes money out of the economy. Money is scarce now, so the interest rate rises.", "pm.money_market().change(M_s=4).plot(steps=True)"),
        ("People want more money, and the supply is fixed", "The interest rate rises, although nothing happened to inflation or to the plans of firms.", "pm.money_market().change(m_0=11).plot()"),
        ("People want more money, and the interest rate is the target", "The supply line is flat. The central bank supplies more money, and the interest rate stays.", "pm.money_market(i=5).change(m_0=11).plot(steps=True)"),
    ],
    [],
    [("Figure 12.18", "how the central bank sets the nominal interest rate", "pm.money_market().plot()"), ("Figure 12.19", "a higher nominal interest rate", "pm.money_market().change(M_s=4).plot()"), ("Figure 12.20", "a target for the nominal interest rate", "pm.money_market(i=5).change(m_0=11).plot()")],
)
TRIED["money_market"] = Try(
    "M_s=5, m_0=10",
    "M_s=5.5",
    "The central bank wants an interest rate of 4.5 percent, and it is 5 percent now. Does it need more money, or less?",
    "More: with a supply of ⟦new['M_s'] : 1⟧, the interest rate is ⟦new['i'] : 1⟧ percent. People hold more money only when it is cheaper to hold.",
)
LEARNED["money_market"] = Learn(
    """M_s = 5                    # supply of money
m_0 = 10                   # money that people want to hold at an interest rate of zero
i = m_0 - M_s              # nominal interest rate (percent)""",
    "m_0 = 12",
    "People want to hold more money, and the central bank does not react. What happens to the interest rate?",
    "It rises from ⟦old['i'] : 0⟧ to ⟦new['i'] : 0⟧ percent. The supply is fixed, so nobody can hold more money. The interest rate has to rise until people are content with the money that exists.",
    "i = M_s - m_0",
    "More money means a lower interest rate, so M_s needs the minus.",
)

PAGES["mistaken_recession"] = Page(
    "A slowdown mistaken for a recession",
    "How can a central bank cause high inflation by mistake?",
    """Nobody can see **potential output**. A central bank can only estimate it, often from the growth of the past. Now potential output begins to grow more slowly, and the central bank does not know it. It sees output fall below the old path, calls this a recession, and fights it with low interest rates.

But there is no recession. Output is **above** its true potential, so inflation rises. And each year, the distance between the belief and the truth becomes larger, so inflation rises every year.

Many economists think that this happened in the United States in the 1970s, after the growth of productivity had slowed down. When year 0 of the graph is 1973, year 7 is 1980. Two oil shocks also raised inflation in these years, and this model leaves them out.""",
    [
        ("The belief and the truth", "On the left, output lies between its true potential and the potential in which the central bank believes. On the right, perceived short-run output is below zero, true short-run output is above zero, and inflation rises.", "pm.mistaken_recession().plot()"),
        ("Without a slowdown", "Potential output grows as before. The central bank is right, and inflation stays.", "pm.mistaken_recession().change(g_new=3.5).plot(steps=True)"),
        ("A central bank that waits", "It sees a deeper and deeper recession, and it does nothing about it. This keeps inflation where it is.", "pm.mistaken_recession().change(answer=0).plot()"),
        ("The same mistake in the other direction", "Potential output begins to grow faster, as in the United States in the late 1990s. A central bank that does not see this fights a boom that is none, and inflation falls.", "pm.mistaken_recession(g_old=2.5, g_new=3.5).plot()"),
        ("The numbers of seven years", "Inflation rises by more every year, because the mistake grows.", "pm.mistaken_recession().table(years=7)"),
    ],
    [],
    [("Figure 12.13", "a slowdown of potential output that looks like a recession", "pm.mistaken_recession().plot()")],
)
TRIED["mistaken_recession"] = Try(
    "g_old=3.5, g_new=2.5, answer=0.5, nu=0.5, pi_start=2",
    "answer=1",
    "The central bank fights the whole recession that it sees, and not only one half. Is this better for the economy?",
    "No. Inflation in year 7 is ⟦after(new, 'π', 7) : 0⟧ percent, and not ⟦after(old, 'π', 7) : 0⟧. The central bank sees no recession any more, so it believes that its policy works. In truth, it has twice the boom.",
)
LEARNED["mistaken_recession"] = Learn(
    """g_old = 3.5                # growth of potential output in the belief of the central bank (percent)
g_new = 2.5                # true growth of potential output (percent)
answer = 0.5               # share of the perceived recession that the central bank closes
nu = 0.5                   # sensitivity of inflation to short-run output
past pi = 2                # inflation of last year (percent)
mistake = 0                # distance between believed and true potential output in year 0 (percent)
Δmistake = g_old - g_new   # the mistake grows
Y_tilde = answer mistake   # true short-run output (percent)
Y_seen = Y_tilde - mistake # short-run output in the belief of the central bank (percent)
pi = past pi + nu Y_tilde  # the Phillips curve""",
    "g_new = 3",
    "The slowdown is only half as large. Does inflation in year 7 rise by half as much?",
    "Yes: to ⟦after(new, 'π', 7) : 1⟧ percent, and not to ⟦after(old, 'π', 7) : 0⟧. From 2 percent on, this is a rise of ⟦after(new, 'π', 7) - 2 : 1⟧ points, and not of ⟦after(old, 'π', 7) - 2 : 0⟧. Every number of this model is in proportion to the slowdown.",
    "pi = past pi + nu Y_seen",
    "Prices react to the true short-run output, and not to the one in which the central bank believes. With Y_seen, inflation would fall, and the central bank would be right.",
)

# Chapter 13 -----------------------------------------------------------------------------------------

PAGES["as_ad"] = Page(
    "The AS/AD framework",
    "How does an economy find its way back after a shock?",
    """The central bank follows a **policy rule**: when inflation is above its target, it raises the real interest rate. So higher inflation means less investment and less output. This is the **aggregate demand curve** (AD). The Phillips curve is the **aggregate supply curve** (AS): higher output means higher inflation.

The two curves cross in every year. People expect the inflation of last year, so the AS curve **shifts every year** until inflation is back at the target and output is at potential. A change does not happen at once. It takes several years, and this framework shows each of them.""",
    [
        ("The two curves", "In the steady state, inflation is at the target, and short-run output is zero.", "pm.as_ad().plot()"),
        ("An inflation shock, step by step", "The price of oil rises for one year. The AS curve shifts up in year 1, and then it comes back year by year.", "pm.as_ad().change(o=2).plot(steps=True)"),
        ("A disinflation", "The central bank lowers its target from 4 to 2 percent. The AD curve shifts, and the AS curve follows year by year.", "pm.as_ad(pi_bar=4).change(pi_bar=2).plot(steps=True)"),
        ("A demand shock of nine years", "Output rises at first. Then inflation catches up, and in the end the boom has to be paid back with a slump.", "pm.as_ad(years=9).change(a=2).plot()"),
        ("Inflation and output over the years", "The same inflation shock as a path over time.", 'pm.as_ad().change(o=2).plot("path")'),
        ("The loop", "One point for each year. After an inflation shock, the economy moves up and to the left, and then back along the AD curve.", 'pm.as_ad().change(o=2).plot("loop")'),
        ("The interest rate", "What the central bank does each year. The nominal rate cannot go below zero.", 'pm.as_ad().change(a=-4).plot("interest rate")'),
        ("The AD curve alone", "Higher inflation is a movement along the curve: the central bank raises the real interest rate, and output falls. Here inflation is a number that you move. The AS curve alone is the [Phillips curve](phillips_curve.qmd).", 'pm.as_ad().change(o=2).plot("aggregate demand")'),
        ("A target that people trust", "With `credibility=1`, people expect the new target, and not the inflation of last year. Then both curves shift at once, and the disinflation costs no output. Move **credibility** down to zero.", "pm.as_ad(pi_bar=4, credibility=1).change(pi_bar=2).plot(steps=True)"),
    ],
    [],
    [("Figures 13.1 and 13.2", "the AD curve, and a movement along it", 'pm.as_ad().change(o=2).plot("aggregate demand")'), ("Figure 13.5", "the AD curve and the AS curve", "pm.as_ad().plot()"), ("Figure 13.3", "an aggressive monetary policy rule", "pm.as_ad().change(m=1).plot()"), ("Figures 13.6 to 13.9", "an inflation shock, year by year", "pm.as_ad().change(o=2).plot(steps=True)"), ("Figures 13.10 and 13.11", "a disinflation", "pm.as_ad(pi_bar=4).change(pi_bar=2).plot(steps=True)"), ("Figures 13.12 to 13.15", "a positive aggregate demand shock", "pm.as_ad(years=9).change(a=2).plot(steps=True)"), ("Figure 13.20", "a disinflation without a recession", "pm.as_ad(pi_bar=4, credibility=1).change(pi_bar=2).plot()"), ("Figure 14.3", "a financial crisis", "pm.as_ad(b=1, m=1, nu=0.5, years=8).change(a=-2, f=4).plot(steps=True)")],
)
TRIED["as_ad"] = Try(
    "o=0, a=0, years=1, pi_bar=2, m=0.5, nu=1, b=2, r_bar=2",
    "o=2",
    "The price of oil adds 2 points to inflation, for one year only. Is inflation 4 percent in this year? And is it back at 2 percent in the next one?",
    "Two times no. In year 1, inflation is ⟦new['π']⟧ percent and output is ⟦new['Y_tilde']⟧ percent: the central bank raises the interest rate, and the recession takes a part of the inflation away. In year 2, inflation is ⟦after(new, 'π', 2) : 1⟧ percent, and in year 3 it is ⟦after(new, 'π', 3) : 2⟧ percent. The shock is over, but people still expect the inflation of last year, so the way back takes several years.",
)
LEARNED["as_ad"] = Learn(
    """o = 2                      # inflation shock (points)
a = 0                      # aggregate demand shock (percent)
pi_bar = 2                 # inflation target (percent)
m = 0.5                    # response of the central bank
nu = 1                     # sensitivity of inflation to short-run output
b = 2                      # sensitivity of output to the interest rate
r_bar = 2                  # marginal product of capital (percent)
past pi = 2                # inflation of last year (percent)
Y_tilde = a - b m (pi - pi_bar)     # the AD curve
pi = past pi + nu Y_tilde + o       # the AS curve
R = r_bar + m (pi - pi_bar)         # real interest rate""",
    "m = 2",
    "The central bank answers inflation four times as strongly. Is inflation lower after the oil shock? What is the price?",
    "Inflation in year 1 is ⟦new['π'] : 1⟧ percent, and not ⟦old['π'] : 1⟧. The price is a deeper recession: output is ⟦new['Y_tilde'] : 1⟧ percent, and not ⟦old['Y_tilde'] : 1⟧.",
    "pi = pi_bar + nu Y_tilde + o",
    "People expect the inflation of last year, and not the target. With the target in this place, inflation would be back at 2 percent one year after the shock.",
)

PAGES["taylor_rule"] = Page(
    "The policy rule",
    "Which interest rate should a central bank set?",
    """A central bank can follow a rule. It looks at two numbers, **inflation** and **short-run output**. When inflation is above its target, or when output is above potential, the rule raises the **real** interest rate, and this slows spending down.

The central bank sets the **nominal** rate, so the rule adds inflation. With a response of one half, one more point of inflation raises the nominal rate by one and a half points. It has to be more than one point. Otherwise, the real rate would fall when inflation rises.

The usual numbers are the ones that John Taylor suggested: a real rate of 2 percent, a target of 2 percent, and two responses of one half. The simple rule of equation (10) looks only at inflation: write `x=0`.""",
    [
        ("The interest rate for each rate of inflation", "On the dotted line, the nominal rate rises just as much as inflation, so the real rate stays the same. The rule is steeper.", "pm.taylor_rule().plot()"),
        ("Inflation rises, step by step", "Inflation is on the axis, so the economy moves along the rule.", "pm.taylor_rule().change(pi=6).plot(steps=True)"),
        ("A recession, and the parts of the interest rate", "Output falls below potential. The part of output is now below zero, and the rule sets a lower rate.", 'pm.taylor_rule().change(Y_tilde=-4).plot("parts", steps=True)'),
        ("A central bank that does not react", "With m = 0, the real rate does not react to inflation, so the rule lies on the dotted line.", "pm.taylor_rule().change(m=0).plot()"),
    ],
    [],
    [("Figure 13.16", "the policy rate and the rule, here for whole years and with short-run output", 'pm.taylor_rule(x=0).plot("data", country="United States")')],
)
TRIED["taylor_rule"] = Try(
    "pi=4, Y_tilde=0, r_bar=2, pi_bar=2, m=0.5, x=0.5",
    "pi=6",
    "Inflation rises from 4 to 6 percent. By how many points does the rule raise the nominal interest rate?",
    "By 3 points, from ⟦old['i'] : 0⟧ to ⟦new['i'] : 0⟧ percent. Two points only follow inflation. The third one raises the real interest rate from ⟦old['R'] : 0⟧ to ⟦new['R'] : 0⟧ percent, and only this point slows spending down.",
)
LEARNED["taylor_rule"] = Learn(
    """pi = 4                     # inflation (percent)
Y_tilde = 0                # short-run output (percent)
r_bar = 2                  # real interest rate in the long run (percent)
pi_bar = 2                 # inflation target (percent)
m = 0.5                    # response to inflation
x = 0.5                    # response to short-run output
R = r_bar + m (pi - pi_bar) + x Y_tilde   # real interest rate of the rule
i = R + pi                 # nominal interest rate of the rule""",
    "Y_tilde = -4",
    "A recession begins: output is 4 percent below potential, and inflation is still 4 percent. Which nominal rate does the rule set now?",
    "It falls from ⟦old['i'] : 0⟧ to ⟦new['i'] : 0⟧ percent. The recession takes away two points, because the response to output is one half.",
    "i = r_bar + m (pi - pi_bar) + x Y_tilde",
    "This is the real interest rate. The central bank sets the nominal one, so inflation has to be added.",
)

# Chapter 14 -----------------------------------------------------------------------------------------

PAGES["deflationary_spiral"] = Page(
    "The deflationary spiral",
    "Why can falling prices make a crisis worse and worse?",
    """Normally, a central bank lowers its interest rate when output and inflation fall. But the nominal rate cannot go below zero, and in some crises, as in 1929, the central bank did not lower it enough. Then the nominal rate is **stuck**.

In this case, falling inflation raises the **real** interest rate. A higher real rate lowers output, lower output lowers inflation once more, and the real rate rises again. This is a **deflationary spiral**. The economy does not come back to its steady state by itself.""",
    [
        ("The Great Depression", "A simple picture of the years after 1929: demand falls by 3 percent, and the nominal interest rate stays at 5 percent. Read the paths year by year.", "pm.deflationary_spiral().change(i_bar=5, a=-3).plot()"),
        ("A financial crisis at the zero lower bound", "The nominal rate is zero, and firms pay a high risk premium.", "pm.deflationary_spiral(i_bar=0, pi_start=2).change(a=-2, f=4).plot()"),
    ],
    [],
    [("Figures 14.12 and 14.13", "the Great Depression", "pm.deflationary_spiral().change(i_bar=5, a=-3).plot()")],
)
TRIED["deflationary_spiral"] = Try(
    "i_bar=2, a=0, b=1, nu=0.5, r_bar=2, pi_start=0",
    "a=-2",
    "Demand falls by 2 percent, and the nominal interest rate does not move. Does the recession become smaller over the years, as in the AS/AD framework, or larger?",
    "It becomes larger. Output is ⟦new['Y_tilde'] : 1⟧ percent in year 1, ⟦after(new, 'Y_tilde', 2) : 1⟧ percent in year 2, and ⟦after(new, 'Y_tilde', 3) : 1⟧ percent in year 3. Each year, falling inflation raises the real interest rate, and output falls further.",
)
LEARNED["deflationary_spiral"] = Learn(
    """i_bar = 5                  # nominal interest rate, which is stuck (percent)
a = -3                     # aggregate demand shock (percent)
b = 1                      # sensitivity of output to the interest rate
nu = 0.5                   # sensitivity of inflation to short-run output
r_bar = 2                  # marginal product of capital (percent)
past pi = 0                # inflation of last year, which people expect (percent)
R = i_bar - past pi        # real interest rate
Y_tilde = a - b (R - r_bar)   # short-run output
pi = past pi + nu Y_tilde  # inflation""",
    "i_bar = 0",
    "The central bank lowers its rate to zero in year 1. Is this enough to stop the spiral?",
    "Not quite. Output is ⟦new['Y_tilde']⟧ percent in year 1, and not ⟦old['Y_tilde']⟧. It is still below zero, so inflation falls, and the spiral goes on more slowly. More demand has to come from another place, such as fiscal policy.",
    "R = i_bar + past pi",
    "Expected inflation makes a loan cheaper, so it has a minus. With a plus, falling prices would help the economy, and there would be no spiral.",
)

# Chapter 15 -----------------------------------------------------------------------------------------

PAGES["dsge"] = Page(
    "A simple DSGE model",
    "What moves employment and wages from one quarter to the next?",
    """DSGE stands for **dynamic, stochastic, general equilibrium**. Such a model has households and firms that plan over time, and random shocks that hit them. This page has a simple version with the heart of the chapter: the **labor market**.

A shock to total factor productivity shifts labor demand. Then the shock fades quarter by quarter, and the economy returns to its steady state. With a **sticky wage**, the wage cannot adjust at once, so a fall of productivity costs more jobs. The model takes consumption as given, so it leaves out capital accumulation and the plans of households over time.

A sticky wage does not stay the same forever. The book says that it catches up in time, and its pictures show only the first moment. This function also shows the way back. In each quarter, the share **ξ** of the nominal wages stays the same, and the others change to the level that clears the market. The usual value is 0.74, the estimate of Smets and Wouters in Appendix I of the book, so a wage lasts about four quarters. This is a simple form of the model of Calvo: a worker who gets a new wage does not look ahead. With `xi=1`, the wage never changes.

With **sticky prices**, demand decides output. Give the output demanded as `Y_d`, and firms employ the workers that this output needs. Then good news about the future raises employment, and with flexible prices it lowers it. Sticky prices are a picture of one quarter here.""",
    [
        ("The labor market", "Labor demand comes from firms, and labor supply comes from households.", "pm.dsge().plot()"),
        ("A negative productivity shock", "Workers produce less, so labor demand shifts down. Employment and the wage fall.", "pm.dsge().change(A=0.9).plot(steps=True)"),
        ("A sales tax", "The tax puts a wedge between the marginal product of labor and the wage.", "pm.dsge().change(tau=0.1).plot(steps=True)"),
        ("A sticky wage and a higher price level", "The nominal wage stays, so a higher price level lowers the real wage, and firms hire more people.", "pm.dsge(W_bar=0.75).change(P=1.05).plot(steps=True)"),
        ("Sticky prices and more demand", "Firms do not raise their prices, so they produce what their customers want to buy. Labor demand is upright: firms need the workers for this output at any wage. More demand raises employment and the real wage.", "pm.dsge(Y_d=1).change(Y_d=1.15).plot(steps=True)"),
        ("The impulse response", "The productivity shock fades quarter by quarter. Output and employment follow it.", 'pm.dsge(A=0.97).plot("impulse response")'),
        ("A sticky wage catches up", "The price level rises by 5 percent, and employment rises too. The nominal wage follows quarter by quarter, so the effect disappears. The dashed lines show the same economy without the change. Move **xi** to make the wage more sticky.", 'pm.dsge(W_bar=0.75).change(P=1.05).plot("impulse response")'),
    ],
    [],
    [("Figure 15.2", "the labor market in the DSGE model", "pm.dsge().plot()"), ("Figure 15.3", "a negative TFP shock", "pm.dsge().change(A=0.8).plot()"), ("Figure 15.4", "a sales tax", "pm.dsge().change(tau=0.2).plot()"), ("Figure 15.6", "sticky wages", "pm.dsge(W_bar=0.75).plot()"), ("Figure 15.7", "a monetary expansion with sticky wages", "pm.dsge(W_bar=0.75).change(P=1.05).plot()"), ("Figure 15.8", "a monetary expansion with sticky prices", "pm.dsge(Y_d=1).change(Y_d=1.15).plot()"), ("Figure 15.10", "good news with sticky prices", "pm.dsge(Y_d=1).change(Y_d=1.1, c=0.7).plot()")],
)
TRIED["dsge"] = Try(
    "A=1, rho=0.958, K=1, l=0.9, c=0.6",
    "A=0.9",
    "Productivity falls by 10 percent. Does output fall by 10 percent, by less, or by more?",
    "By more. Output falls from ⟦old['Y*'] : 2⟧ to ⟦new['Y*'] : 2⟧. The same workers produce less, and firms also employ fewer people: employment falls from ⟦old['L*'] : 2⟧ to ⟦new['L*'] : 2⟧, and the real wage falls from ⟦old['w*'] : 2⟧ to ⟦new['w*'] : 2⟧.",
)
LEARNED["dsge"] = Learn(
    """A = 1                      # total factor productivity
rho = 0.958                # persistence of the shock
K = 1                      # capital
l = 0.9                    # willingness to work
c = 0.6                    # consumption
L* = (2/3 × A K^(1/3) l / c)^(3/4)   # employment
w* = c L* / l              # real wage
Y* = A K^(1/3) L*^(2/3)    # output
ΔA = (rho - 1) (A - 1)     # the shock fades""",
    "c = 0.7",
    "Households consume more, for example because of good news about the future. Do they work more or less?",
    "Less. A richer household also wants more free time, so labor supply shifts to the left. Employment falls from ⟦old['L*'] : 2⟧ to ⟦new['L*'] : 2⟧, and the real wage rises from ⟦old['w*'] : 2⟧ to ⟦new['w*'] : 2⟧.",
    "w* = c L* × l",
    "People who are more willing to work accept a lower wage, so l has to stand below the line: w* = c L* / l.",
)

# Chapter 16 -----------------------------------------------------------------------------------------

PAGES["consumption"] = Page(
    "The model of consumption",
    "Why does a household not simply spend what it earns today?",
    """A household lives in two periods, today and the future. It can save, and it can borrow, so its consumption today does not depend only on its income today. It depends on its **total wealth**: financial wealth, income today, and the present value of future income.

Each additional unit of consumption is worth less than the one before, so the household prefers to **smooth its consumption**. The **Euler equation** says how: consumption grows faster from today to the future when the interest rate is higher, and when the future has more weight. A household that **cannot borrow** has to live with the income of today.""",
    [
        ("The budget line and the choice", "The household has little income today and much in the future, so it borrows. The bar on the horizontal axis shows the loan.", "pm.consumption().plot()"),
        ("More income today", "Income today rises by 1, but consumption today rises by only about one half.", "pm.consumption().change(y_today=2).plot(steps=True)"),
        ("A higher interest rate", "The budget line turns around the income of the household, the point where it neither saves nor borrows.", "pm.consumption().change(R=0.5).plot(steps=True)"),
        ("A household that cannot borrow", "Consumption today cannot be larger than income today.", "pm.consumption().change(b_max=0).plot(steps=True)"),
        ("Consumption for every income", "The slope is the marginal propensity to consume.", 'pm.consumption().plot("consumption function")'),
    ],
)
TRIED["consumption"] = Try(
    "y_today=1, y_future=5, f_today=0, R=0.05, beta=1",
    "y_future=3",
    "The household learns that its income in the future will be 3, and not 5. Nothing changes today. Does it consume less today?",
    "Yes. Its total wealth falls from ⟦old['X']⟧ to ⟦new['X']⟧, so it consumes less in both periods. Consumption today falls from ⟦old['c_today']⟧ to ⟦new['c_today']⟧, though income today is the same.",
)
LEARNED["consumption"] = Learn(
    """y_today = 1                # labor income today
y_future = 5               # labor income in the future
f_today = 0                # financial wealth today
R = 0.05                   # real interest rate
beta = 1                   # weight of the future
X = f_today + y_today + y_future / (1 + R)   # total wealth
c_today = X / (1 + beta)   # consumption today
c_future = beta (1 + R) c_today   # the Euler equation""",
    "beta = 0.5",
    "The household gives less weight to the future. What happens to its consumption today and in the future?",
    "Consumption today rises from ⟦old['c_today']⟧ to ⟦new['c_today']⟧, and consumption in the future falls from ⟦old['c_future']⟧ to ⟦new['c_future']⟧. Total wealth is the same.",
    "X = f_today + y_today + y_future",
    "Income in the future is worth less than the same income today, because the money of today earns interest. So it is divided by 1 + R.",
)

# Chapter 17 -----------------------------------------------------------------------------------------

PAGES["investment"] = Page(
    "The model of investment",
    "How much capital does a firm want to own?",
    """A firm can put its money in the bank, or it can buy a machine. In equilibrium, both give the same return. This is the **arbitrage equation**. So a firm adds capital until the marginal product of capital is equal to its **user cost**: the interest rate plus depreciation, minus any rise in the price of the machine.

A higher interest rate or a tax on profits raises the user cost, and firms want less capital. **Tobin's q** compares the value of a firm with the value of its capital. With q above one, more capital is worth more than it costs, so the firm invests. As in the book, this q is for a firm that keeps its capital constant.

The book writes q without a tax. Here a tax takes the share τ of what a machine earns, as in the user cost of the book: q = ((1 − τ) MPK − d) / R. So q is one exactly when the firm has its desired capital, with a tax too.""",
    [
        ("The marginal product and the user cost", "Desired capital is where the curve meets the line.", "pm.investment().plot()"),
        ("A higher interest rate", "The user cost shifts up, and the firm moves along the curve to less capital.", "pm.investment().change(R=0.04).plot(steps=True)"),
        ("A tax on profits", "The machine has to earn the tax too, so the user cost rises.", "pm.investment().change(tau=0.35).plot(steps=True)"),
        ("The investment rate", "A higher tax rate lowers the share of output that firms invest.", 'pm.investment().plot("investment rate")'),
        ("Tobin's q", "A firm with too little capital has a q above one.", 'pm.investment().change(K=0.5).plot("tobin q")'),
        ("Tobin's q with a tax", "The tax lowers the profit of each machine, so the curve of q shifts down. A firm that had its desired capital now has too much.", 'pm.investment(tau=0).change(tau=0.1).plot("tobin q", steps=True)'),
    ],
    [],
    [("Figure 17.1", "how much should a firm invest?", "pm.investment().plot()"), ("Figure 17.2", "an increase in the corporate income tax", "pm.investment().change(tau=0.35).plot()")],
)
TRIED["investment"] = Try(
    "R=0.02, d=0.08, gpk=0, A=0.3, L=1, K=1, g_K=0.02",
    "R=0.04",
    "The real interest rate rises from 2 to 4 percent. Does desired capital fall by a little or by a lot?",
    "By a lot. The user cost rises from ⟦100 * old['uc']⟧ to ⟦100 * new['uc']⟧ percent, and desired capital falls from ⟦old['K*'] : 2⟧ to ⟦new['K*'] : 2⟧. The curve is flat here, so a small change of the user cost moves desired capital far.",
)
LEARNED["investment"] = Learn(
    """R = 0.02                   # real interest rate
d = 0.08                   # depreciation rate
gpk = 0                    # growth of the price of capital
A = 0.3                    # productivity
L = 1                      # labor
uc = R + d - gpk           # user cost of capital
K* = L (A / (3 uc))^(3/2)  # desired capital""",
    "gpk = 0.02",
    "The firm expects that the price of its building rises by 2 percent a year. Does it want more or less capital?",
    "More. The capital gain lowers the user cost from ⟦100 * old['uc']⟧ to ⟦100 * new['uc']⟧ percent, so desired capital rises from ⟦old['K*'] : 2⟧ to ⟦new['K*'] : 2⟧.",
    "uc = R + d + gpk",
    "A rise in the price of capital is a gain for its owner, so it lowers the user cost. It needs a minus.",
)

PAGES["stock_price"] = Page(
    "The price of a share",
    "What is a share of a firm worth?",
    """A share pays a dividend, and its price can rise. An investor compares this return with the interest rate of a bank. In equilibrium, both are equal, so the price of the share is the **present value of all dividends**.

With dividends that grow at a constant rate, this gives one short formula: the dividend divided by the interest rate minus the growth rate. A higher interest rate lowers the price, and faster growth raises it. The **price-earnings ratio** compares the price with the earnings of the firm.""",
    [
        ("The price for every interest rate", "The price falls when the bank pays more.", "pm.stock_price().plot()"),
        ("Dividends that grow", "The whole curve shifts up.", "pm.stock_price().change(g=0.02).plot(steps=True)"),
        ("The price-earnings ratio", "A high ratio can mean high growth, a low interest rate, or a price that is too high.", 'pm.stock_price(g=0.02).change(R=0.07).plot("price earnings")'),
    ],
)
TRIED["stock_price"] = Try(
    "dividend=3, R=0.05, g=0, payout=0.5",
    "R=0.06",
    "The interest rate rises from 5 to 6 percent. The dividend is still 3. What happens to the price of the share?",
    "It falls from ⟦old['p_s']⟧ to ⟦new['p_s']⟧. At the old price, a dividend of 3 is a return of only 5 percent, and the bank now pays 6 percent. Investors sell until the return is the same.",
)
LEARNED["stock_price"] = Learn(
    """dividend = 3               # dividend of this year
R = 0.05                   # interest rate
g = 0                      # growth rate of the dividend
p_s = dividend / (R - g)   # price of the share""",
    "g = 0.03",
    "Investors now expect that the dividend grows by 3 percent a year. By how much does the price rise?",
    "It rises from ⟦old['p_s']⟧ to ⟦new['p_s']⟧. A small change in the expected growth moves the price a lot.",
    "p_s = dividend / (R + g)",
    "Growing dividends make the share more valuable, so g needs a minus below the line.",
)

# Chapter 18 -----------------------------------------------------------------------------------------

PAGES["government_debt"] = Page(
    "Government debt",
    "When can a government carry its debt forever?",
    """The debt of a government grows with its **interest payments** and with its **primary deficit**, the deficit without interest. GDP grows too. So we compare the two in the **debt-GDP ratio**. The interest rate and the growth rate of GDP are both nominal: inflation is in both of them.

When GDP grows faster than the interest rate, the ratio converges to a steady state, even with a deficit each year. When the interest rate is higher than growth, there is no such rest: the debt rises faster and faster, and the government needs a **primary surplus** to hold the ratio where it is.""",
    [
        ("The ratio over the years", "Growth is above the interest rate, so the ratio converges to a steady state, far above its start.", "pm.government_debt().plot()"),
        ("An interest rate above growth", "The same deficit now has another end: the ratio rises faster every year.", "pm.government_debt().change(i=0.05).plot(steps=True)"),
        ("A balanced primary budget", "The government stops its primary deficit. The ratio falls slowly, because GDP grows faster than the debt.", "pm.government_debt().change(d=0).plot(steps=True)"),
        ("The change of the ratio", "Above the horizontal axis, the ratio rises. Where the line crosses the axis is the steady state.", 'pm.government_debt().plot("dynamics")'),
    ],
)
TRIED["government_debt"] = Try(
    "b0=99.5, i=0.03, g=0.04, d=2",
    "d=1",
    "The primary deficit falls from 2 to 1 percent of GDP. The government still has a deficit each year. Does its debt-GDP ratio still rise?",
    "Almost not. The steady state falls from ⟦old['b*'] : 0⟧ to ⟦new['b*'] : 0⟧ percent of GDP, which is close to the ratio of today. The growth rate of GDP is one percentage point higher than the interest rate, and this is enough to carry a small deficit.",
)
LEARNED["government_debt"] = Learn(
    """b0 = 99.5                  # debt-GDP ratio in year 0 (percent)
i = 0.03                   # nominal interest rate
g = 0.04                   # growth rate of nominal GDP
d = 2                      # primary deficit (percent of GDP)
Δb = (i - g) / (1 + g) × b + d   # change of the ratio
b* = (1 + g) d / (g - i)   # steady state""",
    "g = 0.05",
    "GDP grows by 5 percent, and not by 4 percent. What happens to the steady state?",
    "It falls from ⟦old['b*'] : 0⟧ to ⟦new['b*'] : 0⟧ percent of GDP. With faster growth, the same debt is a smaller part of GDP.",
    "Δb = i b + d",
    "This is the change of the debt when GDP does not grow. Growth of GDP makes the ratio smaller, so g has to stand in the equation.",
)

# Chapter 19 -----------------------------------------------------------------------------------------

PAGES["trade"] = Page(
    "The model of trade",
    "Why do countries trade, even when one of them is better at everything?",
    """The North and the South produce apples and computers with labor alone. A worker in the North makes more of both goods, so the North has an **absolute advantage** in both. But the South gives up fewer computers for each apple. It has the **comparative advantage** in apples.

With trade, each country makes the good in which it has the comparative advantage. The price of a computer lies between the two prices without trade, and people in **both** countries can consume more than before. The wages stay different, because workers in the North are more productive.""",
    [
        ("Consumption with and without trade", "Each person spends half of the income on apples and half on computers.", "pm.trade().plot()"),
        ("A larger South", "More apples come to the world market, so computers become more expensive. Who gains from this?", "pm.trade().change(L_s=600).plot(steps=True)"),
        ("The price of a computer", "The price stays between the prices that the two countries had without trade.", 'pm.trade().plot("price")'),
        ("Who gains more?", "What counts is the ratio of the two prices, and not their difference. Here the world price is 2.5 times the old price of the North, and the old price of the South is only 2 times the world price, so the North gains more.", 'pm.trade().plot("gains")'),
    ],
    [
        ("The trade of a real country", "The numbers of this model are invented, and no data measure how many apples or computers a worker can make. So `country=` works only here, in a graph beside the model. It shows how much a country sells to the rest of the world and how much it buys, in percent of its GDP. The data come from the World Bank, for 186 countries. When the two lines differ, the country lends or borrows, and `pm.foreign_debt` is the model for this.", 'pm.trade().plot("data", country="Bolivia")'),
        ("Another country", "The trade of the United States is a smaller share of its GDP than the one of Bolivia. Large countries can buy more from their own people. A large share does not show that a country gains more from trade.", 'pm.trade().plot("data", country="United States")'),
    ],
)
TRIED["trade"] = Try(
    "x_n=160, z_n=16, L_n=100, x_s=100, z_s=2, L_s=400",
    "z_n=20",
    "Workers in the North learn to make 20 computers, and not 16. Does the South gain from this?",
    "Yes. The price of a computer falls from ⟦old['p']⟧ to ⟦new['p']⟧ apples, so each person in the South consumes ⟦new['computers_s'] : 1⟧ computers, and not ⟦old['computers_s'] : 1⟧. The wage of the North, in apples, stays at ⟦new['w_n']⟧, and its people buy more computers with it.",
)
LEARNED["trade"] = Learn(
    """x_n = 160                  # apples per worker in the North
z_n = 16                   # computers per worker in the North
L_n = 100                  # workers in the North
x_s = 100                  # apples per worker in the South
z_s = 2                    # computers per worker in the South
L_s = 400                  # workers in the South
p_n = x_n / z_n            # price of a computer in the North, without trade
p_s = x_s / z_s            # price of a computer in the South, without trade
p = max(p_n, min(p_s, L_s x_s / (L_n z_n)))   # price with trade
w_n = max(x_n, p z_n)      # wage in the North
w_s = max(x_s, p z_s)      # wage in the South""",
    "L_s = 200",
    "The South has half as many workers. What happens to the price of a computer and to the wage of the North?",
    "Fewer apples come to the market, so the price of a computer falls from ⟦old['p'] : 1⟧ to ⟦new['p'] : 1⟧ apples. The wage of the North falls from ⟦old['w_n']⟧ to ⟦new['w_n']⟧, because the North sells computers.",
    "p_n = z_n / x_n",
    "The price of a computer is the number of apples that a worker gives up for it, so the apples stand above the line.",
)

PAGES["saving_and_investment"] = Page(
    "Saving, investment, and the trade balance",
    "Where does the money for a trade deficit come from?",
    """A country saves what it does not consume. **Private saving** is income without taxes and consumption, and **government saving** is taxes minus government purchases. Together, they are **national saving**, S.

Some of this money pays for investment at home. The rest goes abroad, and it is equal to net exports: NX = S − I. A country that invests more than it saves gets the difference from abroad, and it has a trade deficit. So a trade deficit is a fact about saving and investment, and not only about ships and tariffs.

When the government has a larger deficit, and private saving and investment stay the same, the trade deficit rises too. These are the **twin deficits**. But this is an identity, so it does not say that the other two parts really stay the same.""",
    [
        ("From private saving to net exports", "Each bar starts where the one before it ended. The government has a deficit, so national saving is smaller than private saving.", "pm.saving_and_investment().plot()"),
        ("The twin deficits, step by step", "The government buys more. Taxes, consumption, and investment stay the same.", "pm.saving_and_investment().change(G=20).plot(steps=True)"),
        ("More taxes", "Consumption stays the same, so taxes only move saving from the households to the government.", "pm.saving_and_investment().change(T=17).plot(steps=True)"),
        ("Saving and investment over the years", "All lines come from one source, so they fit together. Choose another country in the list.", 'pm.saving_and_investment().plot("data", country="United States")'),
    ],
)
TRIED["saving_and_investment"] = Try(
    "Y=100, C=70, I=20, G=15, T=12",
    "I=25",
    "Firms invest 5 more, and nobody saves more. What happens to net exports?",
    "They fall from ⟦old['NX'] : 0⟧ to ⟦new['NX'] : 0⟧. The money for the new machines comes from abroad. This trade deficit is not a sign of a weak economy: good projects can be the reason for it.",
)
LEARNED["saving_and_investment"] = Learn(
    """Y = 100                    # income of the country
C = 70                     # consumption
I = 20                     # investment
G = 15                     # government purchases
T = 12                     # taxes minus transfers
S_private = Y - T - C      # private saving
S_government = T - G       # government saving
S = S_private + S_government   # national saving
NX = S - I                 # net exports""",
    "T = 7",
    "The government lowers its taxes by 5, and households save all of it. What happens to the government deficit, and what happens to net exports?",
    "The deficit rises from ⟦-old['S_government'] : 0⟧ to ⟦-new['S_government'] : 0⟧. Net exports stay at ⟦new['NX'] : 0⟧, because private saving rises by the same amount. So the two deficits are twins only when private saving does not react.",
    "NX = I - S",
    "This is the money that comes from abroad. Net exports have the other sign: a country with much saving and little investment sells more than it buys.",
)

PAGES["foreign_debt"] = Page(
    "Trade deficits and foreign debt",
    "What does it mean when a country buys more than it sells?",
    """A country with a **trade deficit** buys more from the rest of the world than it sells. It has to pay for the difference, so it borrows, or it sells assets. Each deficit lowers its **net foreign assets**.

Nominal GDP grows too, so the foreign debt can stay a constant share of GDP when its growth rate is above the interest rate. If it is not, the country needs trade surpluses later. In present value, the debts of today are paid with the surpluses of the future.""",
    [
        ("Net foreign assets over the years", "The country has a trade deficit of 3 percent of GDP each year.", "pm.foreign_debt().plot()"),
        ("A return on foreign assets", "Now the country pays 2 percent on its debt, and the debt grows larger.", "pm.foreign_debt().change(r=0.02).plot(steps=True)"),
        ("A trade surplus", "The country sells more than it buys, and it becomes a lender.", "pm.foreign_debt().change(nx=0.03).plot(steps=True)"),
        ("The change of net foreign assets", "Where the line crosses the axis is the steady state.", 'pm.foreign_debt().plot("dynamics")'),
        ("The surplus that a foreign debt requires", "The country owes 40 percent of its GDP, and it pays 7 percent of interest. The graph shows the trade balance that keeps the debt at the same share of GDP, for every size of the debt.", 'pm.foreign_debt(f0=-0.4, r=0.07, g=0.02).change(r=0.12).plot("required surplus", steps=True)'),
    ],
)
TRIED["foreign_debt"] = Try(
    "nx=-0.03, g=0.04, r=0, f0=0",
    "nx=-0.01",
    "The trade deficit falls from 3 to 1 percent of GDP. The country still buys more than it sells. Where does its foreign debt go in the long run?",
    "To ⟦-100 * new['f*'] : 0⟧ percent of GDP, and not to ⟦-100 * old['f*'] : 0⟧ percent. A smaller deficit still gives a debt, but a smaller one.",
)
LEARNED["foreign_debt"] = Learn(
    """f0 = 0                     # net foreign assets in year 0 (share of GDP)
nx = -0.03                 # trade balance (share of GDP)
g = 0.04                   # growth rate of nominal GDP
r = 0                      # return on foreign assets
Δf = (r - g) / (1 + g) × f + nx   # change of net foreign assets
f* = (1 + g) nx / (g - r)  # steady state""",
    "g = 0.02",
    "GDP grows by only 2 percent a year. Is the foreign debt larger or smaller in the long run?",
    "Larger. It is ⟦-100 * new['f*'] : 0⟧ percent of GDP, and not ⟦-100 * old['f*'] : 0⟧ percent, because GDP grows more slowly beside the debt.",
    "Δf = (r - g) / (1 + g) × f - nx",
    "A trade surplus adds foreign assets, and a deficit has a negative nx. So nx needs a plus.",
)

# Chapter 20 -----------------------------------------------------------------------------------------

PAGES["exchange_rate"] = Page(
    "The exchange rate",
    "What sets the price of one currency in terms of another one?",
    """The exchange rate E is the foreign money that one unit of the own currency buys. When E rises, the own currency **appreciates**.

In the **long run**, the exchange rate follows the price levels. A good should cost the same in two countries when we count in one currency. This is the **law of one price**. For whole baskets of goods, it is called **purchasing power parity**, and it means that a country with more inflation has a currency that loses value.

In the **short run**, prices are sticky, and the interest rates decide. When a country pays a higher interest rate, investors want its currency, and it **appreciates** at once. Then it loses value year by year, until it is back at its long-run value. This expected loss takes away the additional interest, so both investments give the same return in every year. This is **uncovered interest parity**.""",
    [
        ("The interest rate and the exchange rate", "A higher interest rate in this country means a stronger currency.", "pm.exchange_rate().plot()"),
        ("A higher interest rate for five years", "The currency jumps up at once, and then it returns step by step to its long-run value.", 'pm.exchange_rate(n=5).change(i=0.06).plot("path")'),
        ("More inflation than abroad", "Over many years, the exchange rate falls with the difference of the two inflation rates.", 'pm.exchange_rate().change(pi=0.04).plot("long run")'),
    ],
)
TRIED["exchange_rate"] = Try(
    "P=100, P_w=92, i=0.05, i_w=0.05, n=1, pi=0.02, pi_w=0.02",
    "i=0.06",
    "The central bank raises its interest rate from 5 to 6 percent for one year. The rate abroad stays at 5 percent. Does the currency become stronger or weaker?",
    "Stronger. The exchange rate rises from ⟦old['E']⟧ to ⟦new['E'] : 4⟧. Investors want the currency with the higher rate. It then loses about 1 percent during the year, and this takes away the gain of the higher interest rate.",
)
LEARNED["exchange_rate"] = Learn(
    """P = 100                    # price level of this country
P_w = 92                   # price level abroad
i = 0.05                   # interest rate of this country
i_w = 0.05                 # interest rate abroad
n = 1                      # years with these interest rates
E_bar = P_w / P            # exchange rate in the long run
E = E_bar ((1 + i) / (1 + i_w))^n   # exchange rate today""",
    "i_w = 0.07",
    "The interest rate abroad rises to 7 percent. What happens to the currency of this country?",
    "It depreciates: the exchange rate falls from ⟦old['E']⟧ to ⟦new['E'] : 3⟧. Investors now want the foreign currency.",
    "E_bar = P / P_w",
    "The exchange rate is the foreign money for one unit of the own currency. When prices at home rise, this unit buys less, so P has to stand below the line.",
)

PAGES["purchasing_power"] = Page(
    "Prices in two countries",
    "Why does the same basket cost less in some countries?",
    """Take one basket of goods and services, and buy it in two countries. The exchange rate says what the basket at home costs in foreign money. The **real exchange rate** compares this price with the price abroad. When it is one, the two prices are equal.

The exchange rate that makes the prices equal is called **purchasing power parity**. Goods that cross borders pull the exchange rate toward it, but this takes years.

A haircut crosses no border. In a country that makes traded goods with high productivity, wages are high, also for hairdressers. So services cost more there, and the basket can stay more expensive forever. This is one explanation of high prices in rich countries.""",
    [
        ("The basket for each exchange rate", "The blue line is the price of the basket at home, in foreign money. Where it crosses the other line, the two prices are equal.", "pm.purchasing_power().plot()"),
        ("A weaker currency", "The exchange rate falls. The economy moves along the blue line, and the basket at home becomes cheaper for foreigners.", "pm.purchasing_power().change(E=0.8).plot(steps=True)"),
        ("Higher prices at home", "The blue line turns. The exchange rate that makes the prices equal is lower now.", "pm.purchasing_power().change(P=120).plot(steps=True)"),
        ("Why prices are higher in rich countries", "a compares productivity in traded goods with productivity in services, here and abroad. The curve is the real exchange rate of the long run.", 'pm.purchasing_power().change(a=4).plot("services", steps=True)'),
    ],
)
TRIED["purchasing_power"] = Try(
    "P=100, P_w=92, E=1",
    "P=110, E=0.9",
    "Prices at home rise by 10 percent, and the own currency loses 10 percent of its value. Is the basket at home cheaper or more expensive for a foreigner?",
    "Almost the same. The real exchange rate goes from ⟦old['RER'] : 2⟧ to ⟦new['RER'] : 2⟧. For the foreigner, the weaker currency takes away the higher price.",
)
LEARNED["purchasing_power"] = Learn(
    """P = 100                    # price of the basket at home, in own money
P_w = 92                   # price of the basket abroad, in foreign money
E = 1                      # exchange rate, foreign money for one unit of own money
RER = E P / P_w            # real exchange rate
E_bar = P_w / P            # exchange rate that makes the prices equal""",
    "P_w = 110",
    "The basket abroad becomes more expensive. In which country is it cheaper now?",
    "At home. The real exchange rate falls from ⟦old['RER'] : 2⟧ to ⟦new['RER'] : 2⟧, so it is below one. The exchange rate that makes the prices equal rises to ⟦new['E_bar'] : 1⟧.",
    "RER = P / (E P_w)",
    "E is the foreign money for one unit of own money. So E times P is the price at home in foreign money, and it can be compared with P_w.",
)

PAGES["currency_peg"] = Page(
    "A fixed exchange rate",
    "What does a central bank give up when it fixes the exchange rate?",
    """The exchange rate is the foreign money that one unit of the own currency buys. A central bank can promise a **fixed exchange rate**, also called a peg. When money moves freely between the two countries, both currencies must give the same expected return. This is **uncovered interest parity**. If investors trust the peg, the interest rate has to be **equal to the one abroad**. The central bank has no monetary policy of its own.

When investors expect a fall of the currency, they hold it only for a higher interest rate, and this rate has to pay for the whole fall. If the central bank does not pay so much, it loses its foreign reserves, and at the end the peg breaks. In the long run, the price level follows the one abroad too.""",
    [
        ("A peg that investors do not trust", "Investors expect that the currency falls by 10 percent. The interest rate has to rise far above the one abroad.", "pm.currency_peg().change(fall=0.1).plot(steps=True)"),
        ("A higher interest rate abroad", "The central bank has to follow, also when its own economy is in a recession.", "pm.currency_peg().change(i_w=0.06).plot(steps=True)"),
        ("The price level in the long run", "Prices abroad rise by 10 percent. With a fixed exchange rate, prices in this country rise by 10 percent too.", 'pm.currency_peg().change(P_w=101.2).plot("price level")'),
    ],
)
TRIED["currency_peg"] = Try(
    "i_w=0.05, fall=0, P_w=92, E_fix=0.92",
    "fall=0.05",
    "Investors begin to expect that the currency falls by 5 percent. Which interest rate keeps them?",
    "The interest rate rises from ⟦old['i']⟧ to ⟦new['i'] : 3⟧. The higher rate pays for the fall that investors expect: 5 percent from abroad, and a little more than 5 percent for the fall.",
)
LEARNED["currency_peg"] = Learn(
    """i_w = 0.05                 # interest rate abroad
fall = 0                   # fall of the currency that investors expect
E_fix = 0.92               # fixed exchange rate
E_e = E_fix (1 - fall)     # exchange rate that investors expect
i = (1 + i_w) E_fix / E_e - 1   # interest rate that defends the peg""",
    "fall = 0.1",
    "Investors expect that the currency falls by 10 percent. What does the peg cost now?",
    "An interest rate of ⟦new['i'] : 3⟧, and not of ⟦old['i']⟧. Few economies can pay so much for a long time.",
    "i = (1 + i_w) E_e / E_fix - 1",
    "A weaker currency next year is a loss for investors, so the interest rate has to rise when E_e falls. E_e has to stand below the line.",
)

PAGES["open_economy"] = Page(
    "The open economy in the short run",
    "What does a higher interest rate abroad do to output at home?",
    """In an open economy, the interest rate has a second channel. A higher real interest rate makes the currency stronger. Then exports are expensive abroad, imports are cheap, and **net exports** fall. So the IS curve is flatter than in a closed economy.

The interest rate **abroad** matters too. When it rises, the own currency becomes weaker, net exports rise, and aggregate demand shifts to the right. After that, inflation rises, the central bank answers, and the economy adjusts year by year, as in the AS/AD framework.""",
    [
        ("A higher interest rate abroad, for nine years", "The AD curve shifts to the right, and the AS curve follows year by year.", "pm.open_economy().change(R_w=7).plot(steps=True)"),
        ("Inflation and output over the years", "The boom ends when inflation has caught up. After the shock, output is below potential.", 'pm.open_economy().change(R_w=7).plot("path")'),
        ("The loop of output and inflation", "Each point is one year. The economy goes around once, and it comes back to potential output and the inflation target.", 'pm.open_economy().change(R_w=7).plot("loop")'),
        ("The interest rates at home and abroad", "The real interest rate abroad is 7 percent for nine years. The central bank raises the real interest rate at home, because inflation is higher.", 'pm.open_economy().change(R_w=7).plot("interest rate")'),
        ("The IS curve with and without trade", "Net exports make the curve flatter, so monetary policy has more effect.", 'pm.open_economy().plot("is curve")'),
        ("Net exports", "Net exports rise at once, and then they fall with the higher interest rate at home.", 'pm.open_economy().change(R_w=7).plot("net exports")'),
    ],
    [],
    [("Figure 20.4", "increasing interest rates and the IS curve", 'pm.open_economy().plot("is curve")'), ("Figure 20.5", "an increase in foreign interest rates", "pm.open_economy().change(R_w=7).plot()")],
)
TRIED["open_economy"] = Try(
    "R_w=5, years=9, a=0, o=0, b_nx=1, b_i=1, pi_bar=2, m=0.5, nu=1, r_bar=5",
    "R_w=7",
    "The real interest rate abroad rises from 5 to 7 percent for nine years. Do the people at home buy more or fewer foreign goods? Does output rise forever?",
    "The own currency becomes weaker, so people buy fewer foreign goods, and net exports are ⟦new['NX'] : 1⟧ percent of potential output in year 1. Output rises to ⟦new['Y_tilde'] : 1⟧ percent, and inflation to ⟦new['π'] : 1⟧ percent. Output does not stay high: in year 5, it is ⟦after(new, 'Y_tilde', 5) : 2⟧ percent, because inflation rises and the central bank answers.",
)
LEARNED["open_economy"] = Learn(
    """R_w = 7                    # real interest rate abroad (percent)
years = 9                  # years that the shocks last
a = 0                      # aggregate demand shock (percent)
o = 0                      # inflation shock (points)
b_nx = 1                   # sensitivity of net exports
b_i = 1                    # sensitivity of investment
pi_bar = 2                 # inflation target (percent)
m = 0.5                    # response of the central bank
nu = 1                     # sensitivity of inflation to short-run output
r_bar = 5                  # marginal product of capital (percent)
past pi = 2                # inflation of last year (percent)
Y_tilde = a + b_nx (R_w - r_bar) - (b_i + b_nx) m (pi - pi_bar)   # the AD curve
pi = past pi + nu Y_tilde + o          # the AS curve
R = r_bar + m (pi - pi_bar)            # real interest rate""",
    "b_nx = 0",
    "The country does not trade with the rest of the world. What does the higher interest rate abroad do now?",
    "Nothing. Short-run output is ⟦new['Y_tilde']⟧ percent, and inflation stays at ⟦new['π']⟧ percent. The rate abroad works only through net exports.",
    "Y_tilde = a - b_nx (R_w - r_bar) - (b_i + b_nx) m (pi - pi_bar)",
    "A higher rate abroad makes the own currency weaker, and this raises net exports. So this part needs a plus.",
)

# Appendix D -----------------------------------------------------------------------------------------

PAGES["growth_accounting"] = Page(
    "Growth accounting",
    "How much growth comes from inputs, and how much from productivity?",
    """Growth accounting takes the growth of output and splits it into three parts. The first part comes from **capital**: its growth rate, times the share of capital in income. The second part comes from **labor**. What is left is the growth of **total factor productivity**. It is a residual: we do not measure it, we calculate it.

This is accounting, and it does not show causes. A part of the new capital is there only because productivity grew: higher productivity raises output, and a part of this output is invested.

The function works with your own numbers, and also with the data of more than 100 countries.""",
    [
        ("The three contributions", "The black bar is the growth of output. The other three bars add up to it.", "pm.growth_accounting().plot()"),
        ("Faster growth of capital", "Output grows as before, so productivity explains less of it.", "pm.growth_accounting().change(g_K=6).plot(steps=True)"),
    ],
    [
        ("One country", "The averages of China from 1990 to 2023. You can choose another country and other years.", 'pm.growth_accounting(country="China").plot()'),
        ("Decade by decade", "The contributions in South Korea since the 1970s. Choose another country in the list.", 'pm.growth_accounting().plot("countries", country="South Korea")'),
    ],
    [("Figures D.3 and D.4", "the growth accounting of one economy", 'pm.growth_accounting().plot("countries", country="Mexico")'), ("Figure D.5", "average contributions over a period", 'pm.growth_accounting(country="China").plot()')],
)
TRIED["growth_accounting"] = Try(
    "g_Y=3, g_K=3, g_L=1.5, alpha=1/3",
    "g_K=6",
    "Capital grows by 6 percent a year, and not by 3 percent. Output and labor grow as before. What does this mean for productivity?",
    "The contribution of capital rises from ⟦old['from capital']⟧ to ⟦new['from capital']⟧ points. Output still grows by 3 percent, so nothing is left for productivity: its growth falls from ⟦old['g_A']⟧ to ⟦new['g_A']⟧ percent.",
)
LEARNED["growth_accounting"] = Learn(
    """g_Y = 3                    # growth of output (percent)
g_K = 3                    # growth of capital (percent)
g_L = 1.5                  # growth of labor (percent)
alpha = 1/3                # share of capital in income
g_A = g_Y - alpha g_K - (1 - alpha) g_L   # growth of productivity""",
    "g_L = 0",
    "Labor does not grow, and output still grows by 3 percent. How fast does productivity grow?",
    "By ⟦new['g_A']⟧ percent, and not by ⟦old['g_A']⟧ percent. Without more workers, productivity has to explain more.",
    "g_A = g_Y - g_K - g_L",
    "Each input counts only with its share in income. Without the shares, the inputs would explain more than all growth.",
)

PAGES["development_accounting"] = Page(
    "Development accounting",
    "Why are some countries so much poorer than the United States?",
    """Development accounting compares countries in one year. Output per worker, relative to the United States, is the product of three parts: **capital**, **human capital**, and **total factor productivity**.

The first two parts can be measured. Productivity is again a residual. The part of productivity is A^(1/(1 − α)), and not A itself: higher productivity also brings more capital, and this effect is counted here. In the poorest countries, productivity explains the largest part of the gap.

The share of the gap follows the measure of the book. It compares two gaps: 1/TFP, the one of productivity, and 1/(capital × human capital), the one of the two inputs together. The share of productivity is its gap divided by the sum of both. This is useful when the parts are below one, but the share jumps when a part reaches one.

The library also shows **shares in logs**, which are not in the book. The three parts multiply to output per worker, so their logs add up to its log. The share of productivity is then ln(TFP) / ln(y), and it does not jump. A part above one has a share below zero, because it makes the gap smaller. For a country that is almost as rich as the United States, there is almost no gap, and these shares say little. For Mexico, the measure of the book gives 71 percent to productivity, and the logs give 86 percent.""",
    [
        ("The three parts", "The parts multiply, and do not add up. A part of 1 means that the country is as good as the United States.", "pm.development_accounting().plot()"),
        ("More human capital", "Workers have the same schooling as in the United States, and output per worker stays the same.", "pm.development_accounting().change(h=1).plot(steps=True)"),
    ],
    [
        ("One country", "Mexico in 2023. You can choose another country and another year.", 'pm.development_accounting(country="Mexico").plot()'),
        ("All countries", "On the dotted line, productivity explains the whole gap. Choose a country in the list.", 'pm.development_accounting().plot("countries", country="Bolivia")'),
    ],
    [("Figure D.6", "the three terms, relative to the United States", 'pm.development_accounting(country="Mexico").plot()'), ("Figure D.7", "how much of the gap is due to productivity", 'pm.development_accounting().plot("countries")')],
)
TRIED["development_accounting"] = Try(
    "y=0.25, KY=0.8, h=0.7, alpha=1/3",
    "y=0.5",
    "Another country has the same capital-output ratio and the same human capital, but twice the output per worker. What explains the difference?",
    "Productivity alone. Its part rises from ⟦old['TFP'] : 2⟧ to ⟦new['TFP'] : 2⟧, and the parts of capital and human capital stay the same.",
)
LEARNED["development_accounting"] = Learn(
    """y = 0.25                   # output per worker (United States = 1)
KY = 0.8                   # capital-output ratio (United States = 1)
h = 0.7                    # human capital of a worker (United States = 1)
alpha = 1/3                # share of capital in income
TFP = y / (KY^(alpha / (1 - alpha)) h)   # the part of productivity""",
    "KY = 1",
    "The country has as much capital for each unit of output as the United States. Is its productivity higher or lower than we thought?",
    "Lower: ⟦new['TFP'] : 2⟧, and not ⟦old['TFP'] : 2⟧. With more capital and the same output, the country uses its inputs less well.",
    "TFP = y / (KY h)",
    "The capital-output ratio needs its exponent, alpha / (1 - alpha). With alpha = 1/3, it is one half.",
)

# Appendix E -----------------------------------------------------------------------------------------

PAGES["convergence"] = Page(
    "The speed of convergence",
    "How fast does an economy close the gap to its steady state?",
    """In the Solow model, an economy below its steady state grows faster, and the gap becomes smaller. Near the steady state, the same share of the gap closes every year. This share is the **speed of convergence**. The **half-life** is the number of years until half of the gap is gone. The gap is measured in logs.

With a share of capital of one third, the gap closes by about 5 percent a year. Studies that compare countries with the same steady state, or that control for the differences, find a slower speed, near 2 percent. This is **conditional convergence**. The model gives this speed only with a much larger share of capital, for example when capital includes human capital.

The graphs with real countries have no controls, so they show **absolute convergence**: do poorer countries grow faster, whatever their steady states are? Since 2000 they did on average, but the speed is only 0.36 percent a year.""",
    [
        ("The gap over the years", "The solid line is the exact path. The dotted line is the approximation near the steady state.", "pm.convergence().plot()"),
        ("A larger share of capital", "Diminishing returns are weaker, so convergence is slower.", "pm.convergence().change(alpha=0.75).plot(steps=True)"),
        ("An economy far below its steady state", "Its capital is very productive, so it grows faster than the approximation says.", "pm.convergence(start=0.25).plot()"),
        ("The speed for every share of capital", "Where does the curve cross 2 percent, the usual estimate of conditional convergence?", 'pm.convergence().plot("speed")'),
    ],
    [
        ("Do poor countries grow faster?", "Each point is a country. Press **Play** for later starting years, and watch the regression line.", 'pm.convergence().plot("countries", country="Bolivia")'),
        ("Do average incomes move closer together?", "The blue line is the variance of log GDP per person between countries. The dotted line shows what it would be without new shocks in each country. Press **Play** for later starting years. The text compares the two years with a **paired test**, because both hold the same countries. The book compares two intervals instead, and this finds fewer clear changes.", 'pm.convergence().plot("dispersion")'),
    ],
)
TRIED["convergence"] = Try(
    "alpha=1/3, n=0.01, g=0.02, d=0.05, start=0.75",
    "d=0.1",
    "Capital wears out twice as fast. Does the economy converge faster or more slowly?",
    "Faster. The speed rises from ⟦100 * old['β'] : 1⟧ to ⟦100 * new['β'] : 1⟧ percent a year, and the half-life falls from ⟦old['half_life'] : 0⟧ to ⟦new['half_life'] : 0⟧ years. The more capital must be replaced each year, the faster the capital stock adjusts to its new level.",
)
LEARNED["convergence"] = Learn(
    """alpha = 1/3                # share of capital in income
n = 0.01                   # population growth rate
g = 0.02                   # growth rate of technology
d = 0.05                   # depreciation rate
beta = (1 - alpha) (n + g + d)   # speed of convergence
half_life = ln(2) / beta   # half-life of the log gap (years)""",
    "alpha = 0.75",
    "Capital includes human capital, so its share is three quarters. How fast is convergence now?",
    "The speed is ⟦100 * new['β'] : 0⟧ percent a year, and the half-life is ⟦new['half_life'] : 0⟧ years. This is close to the usual estimate of conditional convergence.",
    "beta = alpha (n + g + d)",
    "Convergence comes from diminishing returns, and these are strong when the share of capital is small. So 1 - alpha has to stand in the equation.",
)

# Appendix F -----------------------------------------------------------------------------------------

PAGES["augmented_solow"] = Page(
    "The Solow model with human capital",
    "Does human capital explain the income gap between countries?",
    """Mankiw, Romer, and Weil added a second kind of capital to the Solow model: **human capital**, the knowledge and the skills of the workers. The economy invests a share of its output in machines, and another share in people.

This changes two results. First, the investment rate matters **more**, because more output also pays for more schooling. Second, convergence is **slower**, because the returns to all capital together diminish more slowly. Both results bring the model closer to the data.""",
    [
        ("More investment in physical capital", "The steady state rises, and the transition takes many decades.", "pm.augmented_solow().change(s_K=0.3).plot(steps=True)"),
        ("More investment in human capital", "Physical capital grows too, because output is higher.", "pm.augmented_solow().change(s_H=0.15).plot(steps=True)"),
        ("The investment rate and income", "The two curves go through the same point, the investment rate at the start. With human capital, income depends more on the investment rate.", 'pm.augmented_solow().change(s_K=0.3).plot("investment rate")'),
        ("The speed of convergence", "An economy at 80 percent of its steady state, with and without human capital.", 'pm.augmented_solow().plot("speed")'),
    ],
    [],
    [("Figure F.2", "how much does investment matter?", 'pm.augmented_solow().plot("investment rate")'), ("Figure F.4", "moving to a new steady state", "pm.augmented_solow().change(s_K=0.3).plot()"), ("Figure F.5", "the speed of convergence with and without human capital", 'pm.augmented_solow().plot("speed")')],
)
TRIED["augmented_solow"] = Try(
    "s_K=0.2, s_H=0.1, n=0.01, g=0.02, d=0.03, alpha=1/3, beta=1/3",
    "s_K=0.3",
    "The investment rate in physical capital rises from 20 to 30 percent, which is 50 percent more. How much higher is output per effective worker in the new steady state?",
    "It is ⟦100 * (new['y*'] / old['y*'] - 1) : 0⟧ percent higher: ⟦new['y*']⟧, and not ⟦old['y*']⟧. In the Solow model without human capital, it would be only 22 percent higher. The way is long: after 50 years, output is ⟦after(new, 'y', 50)⟧.",
)
LEARNED["augmented_solow"] = Learn(
    """s_K = 0.2                  # investment rate in physical capital
s_H = 0.1                  # investment rate in human capital
n = 0.01                   # population growth rate
g = 0.02                   # growth rate of technology
d = 0.03                   # depreciation rate
alpha = 1/3                # share of physical capital in income
beta = 1/3                 # share of human capital in income
k0 = 10                    # physical capital per effective worker in year 0
h0 = 5                     # human capital per effective worker in year 0
y = k^alpha h^beta         # output per effective worker
Δk = s_K y - (n + g + d) k   # change in physical capital
Δh = s_H y - (n + g + d) h   # change in human capital""",
    "s_H = 0.2",
    "The economy invests twice as much in human capital. Does physical capital stay the same?",
    "No. Human capital raises output, and a part of this output is invested in physical capital. After 50 years, physical capital is ⟦after(new, 'k', 50) : 1⟧, and not ⟦after(old, 'k', 50) : 1⟧.",
    "Δh = s_H y",
    "Human capital per effective worker also becomes smaller each year: people forget, new workers arrive, and technology moves on. So it needs the same term as physical capital.",
)

# Appendix G -----------------------------------------------------------------------------------------

PAGES["institutions"] = Page(
    "Institutions and income",
    "Do better institutions make a country richer, and by how much?",
    """Rich countries have better institutions than poor ones. A simple regression of income on institutions gives a number, but this number can be wrong. Another factor, such as fertile soil, may help both institutions and income: where the soil was fertile, farmers stayed for good and made laws about the land, and the soil also raises harvests directly. Then the slope is **too large**. And institutions are measured with error, which makes the slope **too small**.

An **instrument** helps. It is something that changed institutions in the past, has no other effect on income today, and is not related to the omitted factor. The function builds 64 imaginary islands, on which old fevers changed the institutions. So we know the true effect, and we can see which method finds it.

The book uses a healthy climate as its example of an omitted factor. This page uses fertile soil, because a healthy climate and the absence of fevers are almost the same thing, and then the fevers would not be a good instrument.

The islands are invented. The famous data on this question, by Acemoglu, Johnson, and Robinson, have no licence that allows a copy in this library, so there is no graph with true data here.""",
    [
        ("The simple regression and the truth", "The slopes are different. Set **noise** to zero, and then **confound** to zero.", "pm.institutions().plot()"),
        ("Institutions without an error of measurement", "Now only the omitted factor is left, and the slope is too large.", "pm.institutions().change(noise=0).plot(steps=True)"),
        ("The instrument", "The first graph shows what the fevers did to institutions, and the second one what they did to income. The ratio of the two slopes is the effect of institutions. Make **strength** small: with 64 random islands, a weak instrument could give an estimate far from the truth.", 'pm.institutions().plot("instrument")'),
        ("The size of the mistake", "More noise makes the slope of the simple regression smaller.", 'pm.institutions().plot("bias")'),
        ("Real samples have luck", "In the graphs above, chance plays no role. In this one it does: each of 1,000 archipelagos has 64 random islands, and both methods give one estimate for each archipelago. The estimates of the simple regression stand close together, but around a wrong number. The ones with the instrument differ more, and the true effect is in their middle. Then move **strength** to 0.15: with a weak instrument, a single sample says little.", 'pm.institutions().plot("samples")'),
        ("Measurement without an error", "Now the estimates of the simple regression move to the other side of the true effect.", 'pm.institutions().change(noise=0).plot("samples")'),
    ],
)
TRIED["institutions"] = Try(
    "phi=0.5, psi=0.5, confound=0.5, noise=1, strength=0.6",
    "confound=0",
    "The omitted factor no longer changes institutions. Institutions are still measured with an error. Is the slope of the simple regression right now?",
    "No, it is even farther away. The slope falls from ⟦old['OLS'] : 2⟧ to ⟦new['OLS'] : 2⟧, and the true effect is ⟦new['β']⟧. Before, the two mistakes went in opposite directions. The estimate with the instrument is ⟦new['IV']⟧ in both cases.",
)
LEARNED["institutions"] = Learn(
    """phi = 0.5                  # effect of institutions on log productivity
psi = 0.5                  # effect of institutions on the log investment rate
confound = 0.5             # effect of the omitted factor on institutions
noise = 1                  # error in the measure of institutions
strength = 0.6             # effect of the old fevers on institutions
beta = 3/2 phi + 1/2 psi   # true effect of institutions
Var_R = strength^2 + confound^2 + 0.64   # variance of the true institutions
OLS = (beta Var_R + 0.5 confound) / (Var_R + noise^2)   # slope of the simple regression""",
    "noise = 0",
    "Institutions are measured without an error. Is the simple regression right now?",
    "No. Its slope is ⟦new['OLS']⟧, and the true effect is ⟦new['β']⟧. The omitted factor raises both institutions and income, and the regression gives all the credit to institutions.",
    "beta = 1/2 phi + 1/2 psi",
    "Productivity has an exponent of 3/2 in the steady state of the Solow model, because it also raises capital. So phi needs 3/2.",
)

PAGES.update(exchange_pages.PAGES)
TRIED.update(exchange_pages.TRIED)
LEARNED.update(exchange_pages.LEARNED)

for _name in PAGES:
    tried(_name, TRIED[_name])
    learned(_name, LEARNED[_name])
