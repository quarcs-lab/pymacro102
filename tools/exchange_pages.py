"""The words for the models of Appendices J and K: exchange rates and crises. tools/model_pages.py adds them to the other models.

The numbers in ⟦ ⟧ come from the library itself.
"""

from shapes import Learn, Page, Try

PAGES: dict[str, Page] = {}
TRIED: dict[str, Try] = {}
LEARNED: dict[str, Learn] = {}

# Appendix J ------------------------------------------------------------------------------------------

PAGES["balance_of_payments"] = Page(
    "The balance of payments",
    "Where does the foreign money of a country come from, and where does it go?",
    """The **balance of payments** writes down everything that a country sells to other countries and buys from them. It has three accounts:

- the **current account**, CA: trade, income such as interest and wages, and transfers
- the **capital account**, KA: debts that are forgiven, and a few other gifts of capital
- the **financial account**, FA: what the country buys abroad minus what foreigners buy at home. The reserves of the central bank are a part of it.

Every sale has two sides. When Islandia sells boats, it also gets something for them: money, or a claim on a foreigner. So the two sides are always equal, CA + KA = FA.

The model has the eight transactions of Islandia. No data measure single transactions of a real country, so it has no `country=`. The accounts of real countries stand in [`pm.facts.balance_of_payments`](../facts/balance_of_payments.qmd).""",
    [
        ("Eight transactions of Islandia", "The bars at the left side are the current and the capital account. The bars at the right side are the financial account, with the reserves. Both sides have the same height.", "pm.balance_of_payments().plot()"),
        ("One transaction at a time", "Only the first two are here: boats that are sold, and food that is bought on credit. Move **transactions**, and see how each one changes both sides.", "pm.balance_of_payments(transactions=2).plot()"),
        ("Fewer boats", "Islandia sells boats for 60 million dollars, and not for 100. The current account falls, and the financial account falls by the same amount.", "pm.balance_of_payments().change(boats=60).plot(steps=True)"),
        ("Your own ledger", "Each row is one transaction. A table with your own words works too, and the page of this function shows its columns.", """my_ledger = [
    {"transaction": "coffee sold abroad", "CA": 30, "assets": 30},
    {"transaction": "machines bought on credit", "CA": -45, "liabilities": 45},
    {"transaction": "the central bank sells dollars", "assets": 10, "reserves": -10},
]
pm.balance_of_payments(data=my_ledger, name="My country").plot()"""),
    ],
)
TRIED["balance_of_payments"] = Try(
    "boats=100, food=60, tourist=20, interest=15, worker=10, factory=50, forgiven=5, euros=40",
    "factory=0",
    "The firm from Mainland does not buy the factory. Does the current account change?",
    "No. The current account stays at ⟦new['CA'] : 0⟧, because nobody buys or sells goods, and no income is paid. Foreigners own less of Islandia, and Islandia has less foreign money, so the financial account also stays at ⟦new['FA'] : 0⟧.",
)
LEARNED["balance_of_payments"] = Learn(
    """boats = 100, food = 60, tourist = 20, interest = 15, worker = 10    # current account
factory = 50, forgiven = 5, euros = 40
CA = boats - food + tourist - interest + worker   # current account
KA = forgiven              # capital account""",
    "interest = 40",
    "Islandia has to pay 40 million dollars of interest, and not 15. What happens to its current account?",
    "It falls from ⟦old['CA'] : 0⟧ to ⟦new['CA'] : 0⟧. Interest is income that leaves the country, so it lowers the current account although trade is the same.",
    "CA = boats - food + tourist + interest + worker",
    "Islandia pays the interest, so foreign money leaves the country. It needs a minus.",
)

PAGES["current_account"] = Page(
    "The current account and the real exchange rate",
    "Why does a country with a budget deficit borrow abroad?",
    """A country that invests more than it saves has to borrow the rest from other countries. So the **current account** is saving minus investment, CA = S − I. In a small open economy, the real interest rate comes from abroad. A country that lenders do not trust pays a **risk premium** on top of it.

Trade has to agree with this number. When goods at home become more expensive than foreign goods, the **real exchange rate** rises, exports fall, and imports rise. So the real exchange rate moves until net exports and the other parts of the current account fit S − I.

A tax cut lowers national saving. The country then borrows more abroad, and its currency becomes stronger in real terms. A current account deficit can also come from high investment, so a deficit alone is not a sign of a bad policy.""",
    [
        ("Saving, investment, and the real exchange rate", "At the left side, the bar between saving and investment is the current account. At the right side, trade gives the same number at one real exchange rate only.", "pm.current_account().plot()"),
        ("A tax cut", "Saving shifts to the left. The country borrows more, and the real exchange rate rises.", "pm.current_account().change(deficit=3).plot(steps=True)"),
        ("Lenders ask for a premium", "The interest rate rises, so people save more and firms invest less. The country now lends to others, and its goods become cheaper.", "pm.current_account().change(f=2).plot(steps=True)"),
        ("The prices of exports fall", "Saving falls too when people do not cut their spending by the same amount. Here saving and investment stay, so only the real exchange rate moves.", "pm.current_account().change(terms=-2).plot()"),
    ],
)
TRIED["current_account"] = Try(
    "deficit=0, f=0, R_w=2, terms=0, S_bar=20, I_bar=26, z=-1, c=0.25",
    "deficit=3",
    "The government of Islandia cuts taxes, and its budget deficit rises by 3 percent of GDP. Does the current account fall by 3 percent of GDP, or by less?",
    "By 3 percent of GDP, from ⟦old['CA'] : 0⟧ to ⟦new['CA'] : 0⟧. The interest rate comes from abroad, so it does not rise and private saving does not help. The real exchange rate rises from ⟦old['RER'] : 0⟧ to ⟦new['RER'] : 0⟧.",
)
LEARNED["current_account"] = Learn(
    """deficit = 0                # rise of the budget deficit (percent of GDP)
f = 0                      # risk premium (points)
R_w = 2                    # real interest rate abroad (percent)
terms = 0                  # gain in the terms of trade (percent of GDP)
S_bar = 20, I_bar = 26, z = -1, c = 0.25
R = R_w + f                # real interest rate
S = S_bar + R - deficit    # national saving
I = I_bar - 1.5 R          # investment
CA = S - I                 # current account
RER = 100 + (z + terms - CA) / c   # real exchange rate""",
    "R_w = 4",
    "The real interest rate abroad rises from 2 to 4 percent. Does Islandia still borrow?",
    "No. Its current account rises from ⟦old['CA'] : 0⟧ to ⟦new['CA'] : 0⟧ percent of GDP. People save more, and firms invest less, so the country now lends.",
    "S = S_bar + R + deficit",
    "A budget deficit is negative saving of the government. So it lowers national saving and needs a minus.",
)

PAGES["debt_run"] = Page(
    "A run on short-term debt",
    "When can the fear of lenders alone stop a country from paying?",
    """A country with much **short-term debt** has to find new lenders every year. It can pay a part of the debt from its reserves and from its current account. The rest has to be **renewed** by the lenders.

When reserves are larger than the short-term debt, nobody has a reason to run. When they are smaller, the last lender in the line gets nothing. So each lender watches the others. If all renew, the country pays all of them. If all leave, it cannot pay, and those who stayed lose. Both outcomes are possible with the same numbers, as in a run on a bank.

This is why reserves are often compared with short-term debt. The rule is a warning and not a law: many countries lived with less cover for years.""",
    [
        ("The share that lenders must renew", "With reserves of 15 and debts of 30 billion dollars, lenders have to renew one half. Move **FX** to the right until the share is zero.", "pm.debt_run().plot()"),
        ("A deficit in the current account", "The country also needs foreign money for its trade, so the line shifts to the right.", "pm.debt_run().change(CA=-3).plot(steps=True)"),
        ("Leave or renew?", "The horizontal axis is the foreign money for each unit of debt. At the left side of one, a lender does better by leaving when all others leave, and by staying when all others stay.", 'pm.debt_run().plot("run")'),
        ("Enough reserves", "With reserves above the debt, a lender who stays always gets the money back. The run has no reason to start.", 'pm.debt_run().change(FX=33).plot("run", steps=True)'),
    ],
)
TRIED["debt_run"] = Try(
    "FX=15, STD=30, CA=0",
    "CA=-6",
    "The current account falls to a deficit of 6 billion dollars. Which share of the debt do lenders have to renew now?",
    "⟦100 * new['x_min'] : 0⟧ percent, and not ⟦100 * old['x_min'] : 0⟧ percent. The deficit has to be paid too, so less foreign money is left for the old debt.",
)
LEARNED["debt_run"] = Learn(
    """FX = 15                    # reserves (billions of dollars)
STD = 30                   # short-term foreign debt (billions of dollars)
CA = 0                     # current account (billions of dollars)
cover = (FX + CA) / STD    # foreign money for each dollar of debt
x_min = max(0, 1 - (FX + CA) / STD)   # share that lenders have to renew""",
    "FX = 24",
    "The central bank has 24 billion dollars, and not 15. How much of the debt has to be renewed now?",
    "⟦100 * new['x_min'] : 0⟧ percent. Before, it was ⟦100 * old['x_min'] : 0⟧ percent.",
    "x_min = max(0, 1 - STD / (FX + CA))",
    "The share compares the money with the debt, so the debt has to stand below the line.",
)

PAGES["currency_market"] = Page(
    "The market for a currency",
    "What does a central bank do when nobody wants its currency?",
    """A currency has a price like other things: the **exchange rate** E is the number of euros for one dollar. Foreigners who buy goods or assets here need dollars, so they are the demand. People here who buy abroad give dollars away, so they are the supply.

When demand falls, there are two ways:

- With a **flexible** rate, E falls until demand and supply are equal again. The currency depreciates.
- With a **fixed** rate, the central bank keeps E. It buys all dollars that nobody wants, and it pays with its reserves of euros. This works only as long as the reserves last.

So the shock is the same, and the regime decides what moves: the price, or the reserves. No data measure these two curves for a real country, so the model has no `country=`. The exchange rates of real countries stand in [`pm.facts.currency_value`](../facts/currency_value.qmd), and their reserves in [`pm.facts.international_reserves`](../facts/international_reserves.qmd).""",
    [
        ("Demand for dollars falls", "With a flexible rate, the economy goes to the point where the lines cross. With the fixed rate, the thick line shows how many dollars the central bank has to buy each day.", "pm.currency_market().plot()"),
        ("Step by step", "First demand shifts. Then look at the two answers.", "pm.currency_market(fall=0).change(fall=20).plot(steps=True)"),
        ("How long do the reserves last?", "Each day costs the same amount, so reserves fall along a straight line.", 'pm.currency_market().plot("reserves")'),
        ("Half of the reserves", "The bank buys as many dollars each day, and it can do so for half as many days.", 'pm.currency_market().change(FX=920).plot("reserves", steps=True)'),
    ],
)
TRIED["currency_market"] = Try(
    "fall=20, E_fix=0.92, FX=1840",
    "fall=10",
    "Demand falls by only 10 million dollars a day. Do the reserves last twice as long?",
    "Yes. They last ⟦new['days'] : 0⟧ days, and not ⟦old['days'] : 0⟧. With a flexible rate, the currency would lose half as much too: E would be ⟦new['E_float'] : 2⟧, and not ⟦old['E_float'] : 2⟧.",
)
LEARNED["currency_market"] = Learn(
    """fall = 20                  # fall in the demand for dollars (millions a day)
E_fix = 0.92               # fixed exchange rate, euros for one dollar
FX = 1840                  # reserves (millions of euros)
E_float = E_fix - fall / 200   # exchange rate without the central bank
bought = fall              # dollars that the bank buys each day
lost = E_fix bought        # euros that it pays each day""",
    "fall = 30",
    "Demand falls by 30 million dollars a day. How many euros does the central bank lose each day?",
    "⟦new['lost'] : 1⟧ million euros, and not ⟦old['lost'] : 1⟧ million.",
    "E_float = E_fix + fall / 200",
    "When people want fewer dollars, the price of a dollar falls. So E falls, and the fall needs a minus.",
)

PAGES["reserves_and_credit"] = Page(
    "Reserves and domestic credit",
    "Why do reserves disappear when a central bank lends to its government?",
    """A central bank has two kinds of assets: **reserves** in foreign money, and **domestic credit**, which is mostly money that it lent to its own government. Together they back the money that people hold.

With a fixed exchange rate, people decide how much money they want to hold. When the central bank creates more through credit, they bring the rest back and ask for dollars. So each new unit of credit takes away one unit of reserves, and money stays the same.

If credit grows and the demand for money does not, the reserves end at a date that everybody can calculate. A growing economy needs more money, and this gives the bank some room. In the model of a [speculative attack](speculative_attack.qmd), people do not wait until this date.""",
    [
        ("The balance sheet, year by year", "The height of all bars is the money of the country. The gray part grows, and the reserves shrink.", "pm.reserves_and_credit().plot()"),
        ("Faster credit", "Credit grows by 25 percent a year, and not by 15.", 'pm.reserves_and_credit().change(g_DC=0.25).plot("path", steps=True)'),
        ("How many years are left?", "The curve is steep at the left side: a little less credit gives many more years.", 'pm.reserves_and_credit().plot("years left")'),
        ("An economy that grows", "People want 5 percent more money each year, so the bank can create some credit without a loss of reserves.", 'pm.reserves_and_credit().change(g_M=0.05).plot("years left", steps=True)'),
    ],
)
TRIED["reserves_and_credit"] = Try(
    "M=100, DC=40, g_DC=0.15, g_M=0",
    "g_DC=0.3",
    "Domestic credit grows twice as fast. Do the reserves last half as long?",
    "Exactly half as long: ⟦new['years_left'] : 1⟧ years, and not ⟦old['years_left'] : 1⟧. Credit has to grow by the same factor until it backs all of the money, and it now gets there in half the time.",
)
LEARNED["reserves_and_credit"] = Learn(
    """M = 100                    # money
DC = 40                    # domestic credit
g_DC = 0.15                # growth rate of domestic credit
g_M = 0                    # growth rate of the demand for money
FX = max(0, M - DC)        # reserves
ΔM = (exp(g_M) - 1) M      # change of money in one year
ΔDC = (exp(g_DC) - 1) DC   # change of credit in one year""",
    "DC = 70",
    "The central bank has already given more credit, 70 and not 40. How large are its reserves?",
    "They are ⟦new['FX'] : 0⟧, and not ⟦old['FX'] : 0⟧. Money is the same, so more credit means fewer reserves.",
    "FX = max(0, M + DC)",
    "Reserves are what is left of money after domestic credit. So credit needs a minus.",
)

PAGES["exchange_rate_regime"] = Page(
    "A fixed or a flexible exchange rate?",
    "When is it better to give up the own monetary policy?",
    """A central bank wants low inflation and stable output. But it is also **tempted**: a surprise with more inflation would raise output for a short time. People know this and expect inflation. In the end there is inflation, and no more output.

With a **fixed exchange rate** to a stable country, the bank gives this power away. Inflation then comes from the other country, and the temptation has no effect. But the bank also cannot help when a shock hits output at home.

So there are two losses to compare. A flexible rate costs inflation in every year, and a fixed rate costs larger recessions. When shocks at home are small and nobody trusts the central bank, the fixed rate is better. When shocks are large, or when people trust the bank, the flexible rate is better.

The model leaves out crises. It asks only which regime is better while it lasts. No data measure the loss and the temptation of a real central bank, so it has no `country=`. The exchange rates of four regimes stand in [`pm.facts.currency_value`](../facts/currency_value.qmd).""",
    [
        ("Two losses", "Each curve is the average loss of one year. At the square, both regimes are equal.", "pm.exchange_rate_regime().plot()"),
        ("A central bank that people trust", "The temptation is half as large. The flexible rate costs less inflation, so it is better for smaller shocks too.", "pm.exchange_rate_regime().change(k=2).plot(steps=True)"),
        ("A table for six sizes of shocks", "**Predict:** at which size does the better regime change?", "pm.exchange_rate_regime().simulate(shock=[1, 2, 3, 4, 5, 6]).table()"),
        ("Where the two are equal", "Below the curve the fixed rate is better, and above it the flexible one.", 'pm.exchange_rate_regime().plot("turning point")'),
    ],
)
TRIED["exchange_rate_regime"] = Try(
    "shock=3, k=4, w=0.25, nu=0.5, partner=1",
    "partner=3",
    "Islandia fixes its rate to a country with much larger inflation shocks. Is the fixed rate still the better one?",
    "No. The loss with a fixed rate rises from ⟦old['loss_fixed'] : 1⟧ to ⟦new['loss_fixed'] : 1⟧, and the one with a flexible rate stays at ⟦new['loss_flexible'] : 1⟧. An anchor helps only when it is stable.",
)
LEARNED["exchange_rate_regime"] = Learn(
    """shock = 3                  # typical size of shocks to output (percent)
k = 4                      # output that tempts the central bank (percent)
w = 0.25                   # weight of output in the loss
nu = 0.5                   # reaction of inflation to output
partner = 1                # inflation shocks abroad (percent)
inflation = w k / nu       # inflation with a flexible rate
loss_flexible = inflation^2 + w k^2 + shock^2 × w nu^2 / (nu^2 + w)
loss_fixed = partner^2 + w (partner^2 / nu^2 + shock^2 + k^2)""",
    "shock = 6",
    "The shocks at home are twice as large. Which regime is better now?",
    "The flexible one: its loss is ⟦new['loss_flexible'] : 1⟧, and with a fixed rate it is ⟦new['loss_fixed'] : 1⟧. Before, the two losses were ⟦old['loss_flexible'] : 1⟧ and ⟦old['loss_fixed'] : 1⟧.",
    "inflation = w k nu",
    "When inflation reacts strongly to output, a surprise brings less. So a large nu lowers the temptation, and it has to stand below the line.",
)

# Appendix K ------------------------------------------------------------------------------------------

PAGES["is_lm"] = Page(
    "Output and the interest rate: the IS-LM model",
    "What stops a boom when the central bank does nothing?",
    """Two markets have to be in balance at the same time:

- **Goods**, the IS curve: a higher interest rate lowers investment, so output is lower.
- **Money**, the LM curve: with more output, people need more money for their purchases. If the central bank keeps the quantity of money, the interest rate has to rise.

Where the two curves cross, both markets are in balance. All numbers are changes from normal: 4 is 4 percent, or 4 points for the interest rate.

A central bank today usually chooses an interest rate, and it supplies the money that people want. Then LM is a flat line, as in the [IS-MP model](is_mp.qmd). Both versions stand here, because the crises of Appendix K need both. The exchange rate is given in this model, and the [Mundell-Fleming model](mundell_fleming.qmd) explains it.

No data measure the two curves, so the model has no `country=`. For the interest rates of real central banks, use [`pm.facts.policy_interest_rate`](../facts/policy_interest_rate.qmd).""",
    [
        ("A tax cut with a fixed quantity of money", "The IS curve shifts to the right. The interest rate rises, and this takes away a part of the boom.", "pm.is_lm().change(a=4).plot(steps=True)"),
        ("The same tax cut with a fixed interest rate", "The central bank supplies more money, so nothing slows the boom.", 'pm.is_lm(bank="fixed rate").change(a=4).plot(steps=True)'),
        ("More money", "The LM curve shifts, the interest rate falls, and output rises.", "pm.is_lm().change(m=4).plot(steps=True)"),
        ("The goods market alone", "A weaker currency helps exporters. The interest rate does not move here, so the shift is the whole effect.", 'pm.is_lm().change(e=-10).plot("goods market", steps=True)'),
        ("The money market alone", "At the same output, more money needs a lower interest rate.", 'pm.is_lm().change(m=4).plot("money market")'),
    ],
)
TRIED["is_lm"] = Try(
    "a=0, m=0, u=0, e=0, b_i=1, b_e=1/3, b_y=0.25, psi=2",
    "a=4",
    "Demand rises by 4 percent, and the central bank keeps the quantity of money. Does output rise by 3.2 percent, as with a fixed interest rate?",
    "No, only by ⟦new['Y_tilde'] : 1⟧ percent. The interest rate rises by ⟦new['i'] : 1⟧ points, because people need more money, and there is no more.",
)
LEARNED["is_lm"] = Learn(
    """a = 4                      # change in demand (percent)
m = 0, u = 0, e = 0        # money, demand for money, exchange rate (percent)
b_i = 1, b_e = 1/3, b_y = 0.25, psi = 2
Y_tilde = (a - b_e e + (b_i / psi) (m - u)) / (1 + b_y + b_i / psi)   # output
i = (Y_tilde - m + u) / psi   # interest rate""",
    "u = 4",
    "People also want to hold 4 percent more money, because they are afraid. What happens to output?",
    "It rises by only ⟦new['Y_tilde'] : 1⟧ percent, and not by ⟦old['Y_tilde'] : 1⟧. People try to get money, and the interest rate goes up by ⟦new['i'] : 1⟧ points.",
    "i = (Y_tilde + m - u) / psi",
    "More money lowers the interest rate, and more demand for money raises it. The two signs are the wrong way round.",
    (
        "The central bank keeps its interest rate",
        "Type i as a number, and find the money that this needs:",
        """a = 4, i = 0, u = 0, e = 0
b_i = 1, b_e = 1/3, b_y = 0.25, psi = 2
Y_tilde = (a - b_i i - b_e e) / (1 + b_y)
m = Y_tilde - psi i + u""",
    ),
)

PAGES["mundell_fleming"] = Page(
    "The Mundell-Fleming model",
    "Why does the same policy work in one country and fail in another?",
    """The model adds a third curve to IS and LM: **BP**, the external balance. Foreign lenders bring money when the interest rate is above the rate abroad. With **perfect capital mobility**, a tiny difference is enough, so BP is a flat line and the interest rate has to be equal to the one abroad.

Now the exchange rate regime decides which policy works:

- With a **fixed** rate, the central bank has to buy or sell its currency until the rate is right. So it cannot choose the quantity of money. A tax cut works fully, and monetary policy does not work at all.
- With a **flexible** rate, the currency moves. A tax cut brings in foreign money, the currency becomes stronger, and exports fall until nothing is left of the boom. Monetary policy works strongly, because the currency becomes weaker.

E is the price of the own currency, as in the whole book. So a **depreciation is a fall of E**, and e below zero means a weaker currency. All numbers are changes from normal.

No data measure the shocks and the reactions of a real economy, so the model has no `country=`. The numbers around ten real crises stand in [`pm.facts.currency_crises`](../facts/currency_crises.qmd).""",
    [
        ("A tax cut with a fixed rate", "First output rises along LM. Then foreign money comes in, and the central bank has to create money until the interest rate is back.", 'pm.mundell_fleming("fixed").change(a=4).plot(steps=True)'),
        ("The same tax cut with a flexible rate", "Foreign money comes in here too, and it moves the exchange rate. IS goes back to where it was.", 'pm.mundell_fleming("flexible").change(a=4).plot(steps=True)'),
        ("More money with a flexible rate", "The currency becomes weaker, and this shifts IS to the right as well.", 'pm.mundell_fleming("flexible").change(m=4).plot(steps=True)'),
        ("A devaluation", "With a fixed rate, the government can choose another rate. A lower E helps exporters.", 'pm.mundell_fleming("fixed").change(e=-10).plot(steps=True)'),
        ("The external balance", "Above the line, more foreign money comes in than goes out. With perfect mobility, the line is flat, and with little mobility it is steep.", 'pm.mundell_fleming().plot("external balance")'),
        ("Between closed and open", "b_k is the reaction of foreign lenders. At the left side, nobody lends across the border. At the right side, mobility is perfect. The two regimes change their roles on the way.", 'pm.mundell_fleming().plot("mobility")'),
        ("Four shocks and three rules", "Each group of bars is one shock. Look for the rule with the smallest bar in each group.", 'pm.mundell_fleming().plot("rules")'),
    ],
)
TRIED["mundell_fleming"] = Try(
    'regime="fixed", a=0, u=0, i_w=0, f=0, e=0, e_e=0, b_i=1, b_e=1/3, b_y=0.25, psi=2',
    "i_w=2",
    "The interest rate abroad rises by 2 points, and Islandia has a fixed rate. What happens to its output?",
    "It falls by ⟦-new['Y_tilde'] : 1⟧ percent. The central bank has to raise its own rate by ⟦new['i'] : 0⟧ points too, or lenders would leave. A country with a fixed rate imports the monetary policy of the other one.",
)
LEARNED["mundell_fleming"] = Learn(
    """a = 4                      # change in demand (percent)
e = 0                      # exchange rate: a number here, so it is fixed
u = 0, i_w = 0, f = 0, e_e = 0
b_i = 1, b_e = 1/3, b_y = 0.25, psi = 2
i = i_w + f - e_e          # interest rate: perfect capital mobility
Y_tilde = (a - b_i i - b_e e) / (1 + b_y)   # output
m = Y_tilde - psi i + u    # money that the central bank has to supply""",
    "f = 2",
    "Foreign lenders ask for a risk premium of 2 points. Can the tax cut still raise output?",
    "Yes, but by ⟦new['Y_tilde'] : 1⟧ percent, and not by ⟦old['Y_tilde'] : 1⟧. The premium raises the interest rate and lowers investment.",
    "Y_tilde = (a - b_i i + b_e e) / (1 + b_y)",
    "E is the price of the own currency. When it rises, exports fall, so e needs a minus.",
    (
        "A flexible exchange rate",
        "Now m is a number, and the model finds e:",
        """a = 4, m = 0, u = 0, i_w = 0, f = 0, e_e = 0
b_i = 1, b_e = 1/3, b_y = 0.25, psi = 2
i = i_w + f - e_e
Y_tilde = m - u + psi i
e = (a - b_i i - (1 + b_y) Y_tilde) / b_e""",
    ),
)

PAGES["overshooting"] = Page(
    "Why exchange rates overshoot",
    "Why does a currency fall by more than prices ever rise?",
    """The central bank creates 4 percent more money. In the long run, prices rise by 4 percent, and the currency loses 4 percent. But prices in shops need years, and the exchange rate moves in seconds.

Until prices have adjusted, there is more money than people need for their purchases. So the interest rate falls below the one abroad. Who holds the currency then? Only somebody who expects it to **rise** again. For this, it has to fall too far on the first day. This is called **overshooting**.

The exchange rate falls more when prices need more years, and less when the demand for money reacts strongly to the interest rate. So large movements of a currency are no proof that markets are wrong.

The news about money cannot be seen alone in data, so the model has no `country=`. The exchange rates of real countries stand in [`pm.facts.currency_value`](../facts/currency_value.qmd).""",
    [
        ("Too far on the first day", "The currency falls at once, and then it rises for three years. Prices at home wait.", "pm.overshooting().plot()"),
        ("Prices that never wait", "With n = 0, prices adjust on the first day, and the exchange rate has no reason to overshoot.", "pm.overshooting().change(n=0).plot(steps=True)"),
        ("A strong demand for money", "A small fall of the interest rate is now enough, so the currency falls less.", "pm.overshooting().change(psi=4).plot(steps=True)"),
        ("The speed of prices", "The more years prices need, the lower the point of the first day.", 'pm.overshooting().plot("speed of prices")'),
    ],
)
TRIED["overshooting"] = Try(
    "m=4, n=3, psi=2",
    "n=5",
    "Prices now need five years, and not three. Does the currency lose more in the end, or only on the first day?",
    "Only on the first day: ⟦-new['e_today'] : 0⟧ percent, and not ⟦-old['e_today'] : 0⟧. In the end, it loses ⟦-new['e_end'] : 0⟧ percent in both cases, because the additional money is the same.",
)
LEARNED["overshooting"] = Learn(
    """m = 4                      # additional money (percent)
n = 3                      # years until prices have adjusted
psi = 2                    # reaction of the demand for money
i = -m / psi               # interest rate until then (points)
e_end = -m                 # exchange rate in the end (percent)
e_today = -m (1 + n / psi) # exchange rate on the first day (percent)""",
    "psi = 6",
    "The demand for money reacts more strongly to the interest rate. How far does the currency fall on the first day?",
    "By ⟦-new['e_today'] : 0⟧ percent, and not by ⟦-old['e_today'] : 0⟧. The interest rate falls less, so the currency has to rise less later.",
    "e_today = -m (1 - n / psi)",
    "The fall of the first day is the one of the long run and more. The years with a low interest rate are added, so the sign is a plus.",
)

PAGES["speculative_attack"] = Page(
    "Crisis 1: a speculative attack",
    "Why do reserves disappear in one day, before they are gone?",
    """The government borrows from its central bank, so domestic credit grows and reserves fall. Everybody can see that the fixed rate will end. When?

Think of the **shadow rate**: the exchange rate that would hold if the fixed rate ended today. As long as it is above the fixed rate, an attack would bring a loss. On the day when both are equal, waiting becomes dangerous, because one day later everybody would sell. So all people buy the remaining reserves on this day, and the fixed rate is gone.

The attack is not the cause of the crisis. The cause is the growth of credit, and people only see it in advance. This is the first model of currency crises, by Krugman, and by Flood and Garber.

No data measure these numbers before a real crisis, so the model has no `country=`. The reserves of real countries, and a simple forecast of their end, stand in [`pm.facts.international_reserves`](../facts/international_reserves.qmd).""",
    [
        ("The attack", "At the left side, reserves fall slowly and then in one day. At the right side, the exchange rate follows the shadow rate after the attack, without a jump.", "pm.speculative_attack().plot()"),
        ("Credit grows faster", "The attack comes earlier, and people take more reserves on this day.", "pm.speculative_attack().change(g_DC=0.25).plot(steps=True)"),
        ("Nobody reacts to a weaker currency", "Without a fall of the demand for money, nobody returns money on one day. The reserves just run out.", "pm.speculative_attack().change(psi=0).plot()"),
        ("Only the reserves", "The dotted line is the path without an attack. The vertical part is the day on which everybody comes.", 'pm.speculative_attack().plot("reserves")'),
        ("Only the exchange rate", "The fixed rate and the shadow rate meet on the day of the attack. For this reason, the rate does not jump.", 'pm.speculative_attack().plot("exchange rate")'),
        ("The date for every growth rate", "Very fast credit ends the fixed rate on the first day.", 'pm.speculative_attack().plot("date")'),
    ],
)
TRIED["speculative_attack"] = Try(
    "M=100, DC=40, g_DC=0.15, psi=2",
    "psi=4",
    "People react twice as strongly when the currency begins to lose value. Does the attack come earlier or later?",
    "Earlier: after ⟦new['T'] : 1⟧ years, and not after ⟦old['T'] : 1⟧. People return more money on this day, so the attack needs more reserves, and these exist only earlier.",
)
LEARNED["speculative_attack"] = Learn(
    """M = 100                    # money before the attack
DC = 40                    # domestic credit in year 0
g_DC = 0.15                # growth rate of domestic credit
psi = 2                    # fall of the demand for money for each point
T_end = ln(M / DC) / g_DC  # end of the reserves without an attack
T = max(0, T_end - psi)    # date of the attack
lost = M - DC exp(g_DC T)  # reserves that leave on this day""",
    "g_DC = 0.1",
    "Credit grows by 10 percent a year, and not by 15. When does the attack come?",
    "After ⟦new['T'] : 1⟧ years, and not after ⟦old['T'] : 1⟧.",
    "T = max(0, T_end + psi)",
    "People do not wait until the reserves are gone. The attack comes before this date, so psi needs a minus.",
)

PAGES["defend_or_quit"] = Page(
    "Crisis 2: defend or quit",
    "Can fear alone end a fixed exchange rate?",
    """A government can always defend its fixed rate with a high interest rate. The question is whether it **wants** to. A high rate lowers output, and giving up costs trust. So the government compares the two.

Now add beliefs. When people trust the rate, the interest rate is normal and the defense is cheap. When they fear a devaluation of 5 percent, they ask for 5 points more interest. This makes the defense expensive, and the government may give up. Then the fear was right.

So there are three zones:

- **safe**: the government keeps the rate even when people are afraid
- **doomed**: it gives up even when people trust it
- **fragile**: both can happen, and beliefs decide

This is the second model of currency crises, by Obstfeld. It explains why a crisis can come as a surprise although the budget is in order. It does not say what changes the beliefs.

No data measure fear and the cost of a broken promise, so the model has no `country=`. The numbers around real crises stand in [`pm.facts.currency_crises`](../facts/currency_crises.qmd).""",
    [
        ("Three zones", "Islandia has a small recession. With trust it keeps the rate, and with fear it gives up. Move **a** through the zones.", "pm.defend_or_quit().plot()"),
        ("Demand is back to normal", "The same fear does no harm now.", "pm.defend_or_quit().change(a=0).plot(steps=True)"),
        ("A smaller fear", "People fear a devaluation of 2 percent. The fragile zone becomes smaller.", "pm.defend_or_quit().change(delta=2).plot(steps=True)"),
        ("A promise that costs more", "A government that loses more when it quits can defend the rate in a deeper recession.", "pm.defend_or_quit().change(q=8).plot(steps=True)"),
    ],
)
TRIED["defend_or_quit"] = Try(
    "a=-3, delta=5, q=5, b_i=1, b_y=0.25",
    "a=-1",
    "The recession is smaller: demand is 1 percent below normal, and not 3. Can fear still end the fixed rate?",
    "No. With fear, output would be ⟦new['Y_fear'] : 1⟧ percent, and the government accepts everything above −5 percent. The fixed rate is safe above a demand of ⟦new['safe'] : 2⟧ percent.",
)
LEARNED["defend_or_quit"] = Learn(
    """a = -3                     # change in demand (percent)
delta = 5                  # devaluation that people fear (percent)
q = 5                      # cost of quitting (percent of output)
b_i = 1, b_y = 0.25
Y_trust = a / (1 + b_y)    # output when people trust the rate
Y_fear = (a - b_i delta) / (1 + b_y)   # output when they are afraid
doomed = -(1 + b_y) q      # below this demand, the rate is lost
safe = doomed + b_i delta  # above this demand, the rate is safe""",
    "delta = 10",
    "People fear a devaluation of 10 percent. How large does demand have to be now, so that the rate is safe?",
    "Above ⟦new['safe'] : 2⟧ percent, and not above ⟦old['safe'] : 2⟧. With a large fear, even a small boom is not enough.",
    "Y_fear = (a + b_i delta) / (1 + b_y)",
    "Fear raises the interest rate, and a higher interest rate lowers output. So delta needs a minus.",
)

PAGES["sudden_stop"] = Page(
    "Crisis 3: a sudden stop",
    "What happens when foreign lenders leave from one day to the next?",
    """A country with a deficit in its current account needs new foreign loans each year. When lenders stop, the deficit has to disappear at once: net exports have to rise by the whole amount. There are only two ways:

- With a **fixed** rate, prices of foreign goods stay. So people have to become poorer until they buy fewer imports. When only a small part of income goes to imports, a very deep recession is needed.
- With a **flexible** rate, the currency falls. Foreign goods become expensive, and exports become cheap.

In this model, a flexible rate even raises output. Real sudden stops are different: they come with deep recessions, also after a large depreciation. One reason is debts in foreign money, and the [next model](debt_in_foreign_money.qmd) adds them.""",
    [
        ("One stop and three rules", "Foreign loans of 3 percent of output end. The blue bars are output, and the others are the exchange rate.", "pm.sudden_stop().plot()"),
        ("A more open country", "People spend one half of additional income on imports. Then a smaller recession is enough.", "pm.sudden_stop().change(b_y=0.5).plot(steps=True)"),
        ("Openness and the recession", "The curve shows the recession with a fixed rate, for every openness.", 'pm.sudden_stop().plot("openness")'),
        ("Other lenders come", "Some foreigners bring money when the interest rate is high enough. They fill a part of the gap.", "pm.sudden_stop().change(b_k=0.5).plot(steps=True)"),
    ],
)
TRIED["sudden_stop"] = Try(
    "s=3, b_y=0.25, b_k=0, b_e=1/3, b_i=1, psi=2",
    "s=6",
    "Foreign loans of 6 percent of output end, and not of 3. How deep is the recession with a fixed rate?",
    "Output falls by ⟦-new['Y_fixed'] : 0⟧ percent, and not by ⟦-old['Y_fixed'] : 0⟧. The model is linear, so a stop of twice the size has twice the effect.",
)
LEARNED["sudden_stop"] = Learn(
    """s = 3                      # foreign lending that stops (percent of output)
b_y = 0.25                 # reaction of imports to output
b_k = 0                    # reaction of other lenders
b_e = 1/3, b_i = 1, psi = 2
Y_fixed = -s / (b_y + b_k (1 + b_y) / b_i)   # output with a fixed rate
Y_money = s / (1 + (b_i + b_k) / psi)        # output with a flexible rate""",
    "b_y = 0.4",
    "Imports react more to income. Is the recession with a fixed rate deeper or less deep?",
    "Less deep: ⟦new['Y_fixed'] : 1⟧ percent, and not ⟦old['Y_fixed'] : 0⟧. Each percent of lost output saves more imports.",
    "Y_fixed = s / (b_y + b_k (1 + b_y) / b_i)",
    "Net exports have to rise, and with a fixed rate only lower imports can do this. So output falls, and the number needs a minus.",
)

PAGES["required_depreciation"] = Page(
    "How far does a currency have to fall?",
    "Why would the same stop hurt Argentina more than Chile?",
    """When foreign lending stops, people have to buy fewer **traded goods**: goods that a country exports or imports. What they produce themselves they can still buy. Only the part that lenders paid has to disappear.

The share ω is the part of traded goods that people pay with their own income. In Chile, ω was 0.81 in 1998, and in Argentina 0.66. So in Argentina a larger part had to disappear. For this, traded goods have to become much more expensive than haircuts and rents, and this is a fall in the **real exchange rate**.

The strength of the reaction is 0.4, the lowest estimate that Calvo, Izquierdo, and Talvi found. With a stronger reaction, a smaller change is enough, so read the numbers as an upper limit.""",
    [
        ("Five countries in 1998", "The squares are the numbers that the authors publish, and the line is the equation of the book.", "pm.required_depreciation().plot()"),
        ("Argentina, as open as Chile", "How much smaller would the fall be?", "pm.required_depreciation().change(omega=0.81).plot(steps=True)"),
        ("A stronger reaction", "The whole curve moves down.", "pm.required_depreciation().change(strength=0.8).plot(steps=True)"),
    ],
)
TRIED["required_depreciation"] = Try(
    "omega=0.66, strength=0.4",
    "omega=0.9",
    "People pay 90 percent of their traded goods with their own income. How far does the real exchange rate have to fall?",
    "By ⟦new['fall'] : 0⟧ percent, and not by ⟦old['fall'] : 0⟧. Foreign lending paid for less, so less has to disappear.",
)
LEARNED["required_depreciation"] = Learn(
    """omega = 0.66               # share of traded goods paid with own income
strength = 0.4             # reaction of demand to the price of traded goods
x = (1 - omega) / strength # rise of the relative price
fall = 100 x / (1 + x)     # fall in the real exchange rate (percent)""",
    "strength = 0.8",
    "Demand reacts twice as strongly. Is the fall half as large?",
    "No. It is ⟦new['fall'] : 0⟧ percent, and before it was ⟦old['fall'] : 0⟧. The relative price rises half as much, but the fall is measured from the old price, so it does not shrink by one half.",
    "x = omega / strength",
    "Only the part that foreign lenders paid has to disappear. This part is 1 minus omega.",
)

PAGES["debt_in_foreign_money"] = Page(
    "Crisis 4: debts in foreign money",
    "When does a weaker currency hurt a country?",
    """A weaker currency helps exporters. But when firms and banks owe **dollars** and earn the own currency, it also makes their debts larger. They become poorer and cut their spending.

It can become worse. Lenders see the losses and ask for a higher risk premium. A higher premium makes the currency weaker, and the losses grow again. When the debt is large enough, each percent of fall brings more than one percent of further fall, until the premium cannot rise any more. So the same country can have a **calm outcome** and a **crisis**.

Two limits of the debt are important:

- Above **d\\***, exporters gain less than debtors lose, even when lenders stay calm.
- With frightened lenders, a much smaller debt is enough.

This is the third generation of crisis models, and it was written after the crises in Asia in 1997. The parameters show how the circle works. They do not describe a real country, so the model has no `country=`. For real crises, use [`pm.facts.currency_crises`](../facts/currency_crises.qmd).""",
    [
        ("Fear that feeds itself", "The curve is the fall that follows from the fall that people see. Where it crosses the dotted line, a fall produces exactly itself: calm, or a crisis. The square between them is the border.", "pm.debt_in_foreign_money().plot()"),
        ("A smaller debt", "With a debt of 20 percent of GDP, only the calm outcome is left.", "pm.debt_in_foreign_money().change(d=0.2).plot(steps=True)"),
        ("Defend with a higher interest rate", "The crisis is not possible any more, but the calm outcome costs more output.", "pm.debt_in_foreign_money().change(i=1.5).plot(steps=True)"),
        ("From help into harm", "Each line is output in the worst outcome. A large shock helps a country without foreign debts, and it hurts one with many.", 'pm.debt_in_foreign_money().plot("debt")'),
    ],
)
TRIED["debt_in_foreign_money"] = Try(
    "d=0.6, z=2, i=0, beta=0.75, phi=0.75, h=3, f_max=8, n=3, b_e=1/3, b_i=1, b_y=0.25",
    "h=6",
    "Firms can now carry losses of 6 percent of GDP before lenders notice, and not of 3. Is the crisis still possible?",
    "No. In the calm outcome, the currency loses ⟦-new['e_calm'] : 0⟧ percent. Only a fall of more than ⟦-new.change(f_max=99)['e_middle'] : 0⟧ percent would feed itself, and the highest premium cannot bring the currency that far.",
)
LEARNED["debt_in_foreign_money"] = Learn(
    """d = 0.6                    # debt in foreign money (share of GDP)
z = 2                      # outside shock to the exchange rate (percent)
i = 0                      # change of the interest rate (points)
beta = 0.75, phi = 0.75, h = 3, f_max = 8
n = 3, b_e = 1/3, b_i = 1, b_y = 0.25
e_crisis = n (i - f_max) - z   # exchange rate in the crisis (percent)
Y_crisis = (-b_i (i + f_max) - (b_e - beta d) e_crisis) / (1 + b_y)   # output
critical = b_e / beta      # debt above which a small fall hurts""",
    "b_e = 0.6",
    "Exports react more strongly to the exchange rate. How large can the foreign debt be before a small fall of the currency hurts?",
    "⟦100 * new['critical'] : 0⟧ percent of GDP, and not ⟦100 * old['critical'] : 0⟧ percent. Exporters gain more, so the country can carry more debt.",
    "critical = beta / b_e",
    "The limit is high when exporters react strongly, so b_e has to stand above the line.",
)
