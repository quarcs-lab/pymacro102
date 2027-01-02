# Changes

## Next version

The short run: the graphs that Chapters 11 to 15 of the book still needed.

```python
pm.money_market().change(M_s=4).plot()                      # less money, and a higher interest rate
pm.money_market(i=5).change(m_0=11).plot()                  # a target for the interest rate
pm.life_cycle().plot()                                      # income and consumption over a life
pm.mistaken_recession().plot()                              # a slowdown that looks like a recession
pm.as_ad(pi_bar=4, credibility=1).change(pi_bar=2).plot()   # a disinflation without a recession
pm.as_ad().change(o=2).plot("aggregate demand")             # the AD curve alone
pm.dsge(Y_d=1).change(Y_d=1.15).plot()                      # more demand with sticky prices
```

- **`pm.money_market()`**, a new model of Chapter 12: the demand for money, and a central bank that chooses the supply of money or the interest rate.
- **`pm.life_cycle()`**, a new model of Chapter 11: income changes over a life, and consumption does not.
- **`pm.mistaken_recession()`**, a new model of Chapter 12: potential output grows more slowly, the central bank does not know it, and inflation rises every year.
- **`pm.as_ad()`** has a new number, `credibility`: how much people trust the inflation target. It also has a new graph, `"aggregate demand"`, with the AD curve alone. Without `credibility`, nothing changed.
- **`pm.dsge()`** has a new number, `Y_d`, the output demanded when prices are sticky. Without it, nothing changed.

The three new models also have a typed form: `pm.learn.money_market()`, `pm.learn.life_cycle()`, and `pm.learn.mistaken_recession()`.

**Your own words in graphs and tables:**

```python
pm.growth(y0=6, g=0.02, what="world population (billions)").plot()
pm.relationship("investment_rate", "gdp_per_person", title="Investment and income").plot()
pm.estimates({"OLS": a, "IV": b}, "avexpr", title="Institutions and income", names={"avexpr": "protection of property"}).plot()
```

- **`pm.growth(what=)`** names the number that grows, on the axis and in the sentences.
- **`pm.relationship(title=)`** is your own title for the graph and the tables. The columns of your own table keep their capital letters, so TFP does not become tfp.
- **`pm.estimates(title=, names=)`** has your own title, and words in place of the names of the variables. The rows keep your order, and a table of regressions names the explained variable.

**Smaller graphs:** a graph in a notebook takes much less room. One graph of `pm.as_ad()` had 1.1 MB, and now it has 0.13 MB. What you see and what the sliders do is the same.

**How graphs, tables, and equations look:**

- **Titles:** with `start=` or `end=`, the years stand in the title, for the functions of `pm.facts` and for `pm.relationship()`. So two graphs with other years have two titles. In print, a long title gets a second line.
- **Ratio scales:** the axis says that it has a ratio scale only while the scale is on. It has enough numbers, also in "Step by step".
- **Equations:** the name of a letter stands below its equation, and a long chain of numbers gets several lines.
- **Tables:** each table has its own name in a web page, and its style does not change other tables. Numbers that you calculate from a table lose the old title and the old units.

**Small corrections:**

- **The order of a change:** "Step by step" follows the order in which you write the numbers. `pm.is_mp().change(i=5, a=-3, pi=-3)` tells first the interest rate, then demand, and then inflation. This works in every graph in which two lines cross.
- **`pm.phillips_curve(nu=)` and `pm.okun_law(slope=)`:** the graph `"united states"` opens with your number, and not always with 0.5.
- **`pm.facts.inflation("Euro area", measure=[...])`:** with two measures, the euro area is one economy, and not its 21 members.
- **Tables with several values:** `pm.is_curve().table(b=[0.5, 1])` was an error at R = r_bar. Now it shows that b changes nothing there, and says why.
- **`pm.taylor_rule()`:** the sentence above the graph speaks of the simple rule of Chapter 13, and not of equation (10).

## 0.10.0

Three additions for the chapters of the book about ideas and about regressions.

```python
pm.fixed_cost().plot()                                              # twice the input gives more than twice the output
pm.fixed_cost(F=100, b=1, p=20).plot("break even")                  # how many copies pay for a program?
pm.estimates({"OLS": (0.52, 0.42, 0.62), "IV": (0.94, 0.60, 1.29)}).plot()    # estimates and their intervals
pm.institutions().plot("samples")                                   # the estimates of 1,000 random archipelagos
```

- **`pm.fixed_cost()`**, a new model of Chapter 6: a fixed cost, increasing returns to scale, and the output at which the revenue pays for all costs. Its typed form is `pm.learn.fixed_cost()`.
- **`pm.estimates()`**, a new function for the results of regressions. It reads fitted models of statsmodels, linearmodels, and pyfixest, or numbers that you type. With the name of a coefficient, it compares this coefficient. Without one, it is the usual table of regressions.
- **`pm.institutions()`** has a new graph, `"samples"`: the estimates of a simple regression and of an instrument in 1,000 archipelagos of 64 random islands, with sliders.

## 0.9.1

The graph of the extra interest that companies pay, `pm.facts.interest_rate_spreads()`, now names the right source. In January 2027, the book changed the data of Figure 14.1, and the library reads the file of the book.

- **The source:** the U.S. Department of the Treasury, High Quality Market corporate bond yield curve, and the Federal Reserve. Before, the library still named the old source.
- **The companies:** they have a high credit rating, A or better. So the extra interest is smaller than before: 1.1 points on average from 1996 to 2007, and at most 4.8 points, in October 2008.
- **The explanations:** the page, the help text, and the question under the graph do not speak of risky borrowers any more.

The text above some graphs is also corrected:

- **Graphs without names on their axes:** the small graphs of a crisis, such as `pm.facts.currency_crises("Mexico", year=1994)`, said "horizontal value on the horizontal axis". Now this text names only an axis that has a name.

No number and no model changed.

## 0.9.0

Two new appendices of the book are in the library: Appendix J, "Balance of Payments and Exchange Rates", and Appendix K, "The Mundell-Fleming Model and Exchange Rate Crises".

```python
pm.mundell_fleming("flexible").change(a=4).plot(steps=True)        # a tax cut that only moves the exchange rate
pm.speculative_attack().plot()                                     # the day on which the reserves disappear
pm.facts.currency_crises("Mexico", year=1994).plot()               # the numbers around a real crisis
pm.facts.international_reserves("Bolivia", start=2005).plot()      # reserves with gold and without it
```

**14 new models**

- **Appendix J:** `balance_of_payments()`, `current_account()`, `debt_run()`, `currency_market()`, `reserves_and_credit()`, and `exchange_rate_regime()`.
- **Appendix K:** `is_lm()`, `mundell_fleming()`, `overshooting()`, `speculative_attack()`, `defend_or_quit()`, `sudden_stop()`, `required_depreciation()`, and `debt_in_foreign_money()`.
- **The exchange rate is the one of the book:** E is the price of the own currency, so a depreciation is a fall in E.
- **Real countries:** `current_account()`, `debt_run()`, `sudden_stop()`, and `required_depreciation()` accept `country=`. No data measure the numbers of the other ten models, and their pages say which function shows real countries.
- **Equations:** each model has a typed form, such as `pm.learn.mundell_fleming()`.

**4 new functions with real data**

- **`pm.facts.international_reserves()`:** with gold and without it. `trend=` shows when the reserves would end.
- **`pm.facts.balance_of_payments()`:** every item of one year, or the accounts over the years.
- **`pm.facts.short_term_debt_and_reserves()`:** the debt that is due within a year, in percent of reserves.
- **`pm.facts.currency_crises()`:** the numbers around a crisis, a table of the ten crises of the book, and any other country and year.

**More**

- **Six lessons** in a new group, "Exchange rates and crises", and a notebook for each of the two appendices.
- **`pm.foreign_debt()`** has a new graph, `"required surplus"`: the trade surplus that a foreign debt requires.
- **`pm.facts.currency_value()`** accepts `scale="ratio"`.

**Corrected**

- **A country that gave up its own currency:** the exchange rates of Ecuador since 2000, El Salvador since 2001, and San Marino since 1999 were the ones of the new money, so the value of the old currency seemed to jump. Now the old currency keeps its last rate.

## 0.8.0

The library now draws the data figures of the book. `pm.facts` has 73 functions, one for each topic. Without an argument, almost every function draws a figure of the book. With arguments, it draws your countries and your years.

```python
pm.facts.inflation().plot()                                         # the figure of the book
pm.facts.inflation(["Bolivia", "Peru", "Japan"], start=1992).plot()  # other countries and years
pm.facts.investment_rate("all", by="region", start=1980).plot()      # the median country of each region
```

**The functions**

- **The names are the topics:** `income_per_person()`, `unemployment_rate()`, `government_debt_ratio()`, `trade_balance()`, and many more. When a figure of the book gets another number, the code stays the same. [The list](https://quarcs-lab.github.io/pymacro102/facts/) has all of them.
- **Countries:** one name, a list, a group such as `"OECD"`, `"South Asia"`, or `"low income"`, or `"all"`. `country=` marks one country in a group.
- **Years:** `start=`, `end=`, and `year=`. `year=(2003, 2007)` is the average of a period, and `year=[2000, 2020]` compares two years.
- **Forms:** `form="growth"`, `"log"`, `"index"`, `"relative"`, or `"change"`, where they make sense.
- **Groups and decades:** `by="region"`, `by="income"`, or `by="decade"`.
- **The same commands for all of them:** `.plot()`, `.table()`, `.change()`, `.compare()`, `.sources()`, `.python()`, `.data`, and `.text`.
- **`data=`:** your own table.
- **`pm.facts.big_mac_index()`:** the price of a Big Mac in 55 countries and the euro area since 2000, compared with the United States. It also has the index that takes GDP per person into account, and other base currencies.

**The website**

- [A gallery](https://quarcs-lab.github.io/pymacro102/facts/gallery.html) of the data figures of the book, chapter by chapter, with the line of code for each one.
- [Countries, years, and forms](https://quarcs-lab.github.io/pymacro102/choose-data.html), a guide to the arguments that all functions share.
- A page and a notebook for each function, and a notebook with the data figures of each chapter.

**Good to know**

- **Two topics have a model with a real country already,** so they have no second function: `pm.gdp_expenditure()` and `pm.taylor_rule()`.
- **Three figures of the book are not here,** or only in part, because they show results of regressions: Figures F.9 and G.5, and two of the three pictures of Figure F.6.
- **Some data are read from the internet.** Their owners do not allow a copy, or do not say so. The function then reads the public data folder of the book. It says so when there is no connection.
- **Money growth of the United Kingdom in 1992, Switzerland in 2000, and Japan in 2001 is left out now,** also in the models. The statistics changed their definition of money in these years. The average growth of money in Japan since 1990 is 2.7 percent, and it was 2.1 percent in version 0.7.0.
- **`pm.data("groups")`** has the region and the income level of each country, and the clubs that it belongs to.

## 0.7.0

Real data can now set the numbers of a model. Name a country, and look at the model beside the data. The website explains it in [Real data in the models](https://quarcs-lab.github.io/pymacro102/data.html), and [Models with real data](https://quarcs-lab.github.io/pymacro102/models-with-data.html) lists what the data do in each model.

**Real data in the models**

- **`country=`:** 30 models accept a real country, such as `pm.solow(country="Bolivia")`. The data set some numbers, and all others keep the value of the book.
- **`start=`, `end=`, and `year=`** choose the years. In `pm.convergence()`, the years have the name `period=`, because `start` means something else there.
- **`data=`:** your own table, as a dictionary, a table of pandas, or the name of a CSV file. The library checks the names of the columns and their units.
- **The graph "data":** 34 models show the model beside the data, with sliders. Four of them, `pm.romer()`, `pm.labor_market()`, `pm.is_curve()`, and `pm.trade()`, have this graph without `country=` in the function, because no data measure their numbers.
- **`.sources()`:** a table that says which numbers come from the data, which ones from the book, and which ones follow from the others.
- **When you move a slider,** the title and the texts say which number is yours and no longer the one of the data.

**Four new models**

- **`pm.gdp_expenditure()`**, Chapter 2: consumption, investment, government consumption, and net exports.
- **`pm.taylor_rule()`**, Chapter 13: the policy rule beside the interest rate of a real central bank.
- **`pm.saving_and_investment()`**, Chapter 19: saving, investment, and the trade balance.
- **`pm.purchasing_power()`**, Chapter 20: the price of the same basket in two countries.

**Three functions for data analysis**

- **`pm.country_profile()`:** the key numbers of one country beside another one.
- **`pm.business_cycle()`:** real GDP, its trend, and short-run output, also for countries without an official estimate.
- **`pm.relationship()`:** two variables, a line, and how sure we can be about its slope.

**Data**

- **`pm.data("countries")`:** 43 variables for 217 countries, from the Penn World Table 11.0, the World Development Indicators, the World Economic Outlook of October 2026, the OECD, and the Bank for International Settlements. `latest=True` reads the newest files of the book.
- **`pm.data("variables")`** has the unit and the source of each variable, `pm.data("country list")` has the names of the countries and their years, and `pm.data("schooling")` has the data of Appendix F.
- The notes on the data name the license of each file. The data of the International Monetary Fund need its permission for commercial reuse.

**Lessons and notebooks**

- Almost every chapter notebook has a part with real data and a task about your own country.

## 0.6.0

Eleven choices after the audit. Six of them make the library go further than the book, and each page, graph, or table says so where a student meets it. Each choice has a test in `tests/test_choices.py`. Issue 26 has the reasons.

**Models**

- **`pm.dsge()`:** a sticky wage now catches up. In each quarter, the share `xi` of the nominal wages stays the same, and the others change to the level that clears the market. The default of 0.74 is the estimate of Smets and Wouters in Appendix I of the book. Quarter 0 is the same as before, and later quarters are different. `xi=1` gives the wage that never changes. The graph "impulse response" measures every variable from its steady state.
- **`pm.investment()`:** Tobin's q takes the tax into account, q = ((1 − τ) MPK − d) / R. So q is one at the desired capital, with a tax too. Without a tax, nothing changes.
- **`pm.labor_market()`:** a tax shows how much of it firms pay (`by_firms`), how much workers pay (`by_workers`), and the tax revenue (`revenue`), also as an area in the diagram. The new graph "tax revenue" shows the revenue for every tax rate.
- **`pm.development_accounting()`:** shares of the gap in logs (`log_TFP`, `log_K`, `log_h`) stand beside the shares of the book.

**Statistics**

- **`pm.convergence().plot("dispersion")`:** a paired test (Pitman and Morgan) compares the two years, because both hold the same countries. The fall of the spread since 2006 is clear in this test (p = 0.035), and the fall since 2000 is not (p = 0.21).
- **`pm.data("money growth")` and `pm.quantity_theory().plot("countries")`:** both averages of a country now use the same years. The table has 147 countries, and before it had 128. It has the columns `years`, `first_year`, and `last_year`, and no longer `years_of_money` and `years_of_inflation`.

**Words**

- The omitted factor of the page about institutions is fertile soil, and no longer a healthy climate, because fewer fevers are almost the same as a healthy climate.
- `r*` is the marginal product of capital, before depreciation. The yearly equation for capital per person is a close approximation. The OECD countries were not chosen by chance. The nominal rate of `pm.as_ad()` uses the inflation of the same year.

## 0.5.0

An audit of all functions: economics, code, statistics, and explanations. Nine separate readings compared each model with the book and with own calculations. The equations and the simulated numbers were correct. Most errors were sentences that became false when a slider moved. Each correction has a test in `tests/test_audit_*.py`.

**Economics**

- **`pm.solow()`:** with population growth, net investment at the steady state is not zero. It equips the new people. The graph of the capital-output ratio no longer explains the scatter of countries with depreciation, because these data use 5 percent for all countries.
- **`pm.convergence()`:** the half of the gap is measured in logs, and the graph says so.
- **`pm.as_ad()` with a risk premium:** `R` is now the rate that firms pay, and the new `R_ff` is the rate of the central bank, as in `pm.is_mp()`.
- **`pm.consumption()`:** saving is income minus consumption. The wealth that goes into the future has its own name, `f_future`.
- **`pm.labor_market()`:** a wage that falls to its floor no longer "stays", and a rigid wage is not a move along labor supply.
- **`pm.government_debt()` and `pm.foreign_debt()`:** there is no steady state when the interest rate is not below the growth rate, so none is shown.
- **`pm.trade()`:** the gains follow the ratio of the prices, and the graph says when the comparative advantage is reversed.
- **`pm.exchange_rate()`, `pm.currency_peg()`, `pm.open_economy()`, `pm.is_mp()`, `pm.investment()`, `pm.stock_price()`, `pm.dsge()`:** the sentences now fit each direction and each size of a change.

**Statistics**

- A slope that is not significant is no longer read as "poorer countries did not grow faster".
- Averages of several periods use the number of years as weights.
- The change of the spread of incomes stands beside its 95 percent interval. Growth accounting for countries uses 112 countries.
- `pm.institutions()` no longer says that old fevers lowered incomes when the effect is zero.

**Code**

- The programs of `.python()` for `pm.as_ad()` run for every combination of shocks.
- Four commands of `pm.seigniorage()` no longer stop, and a graph no longer changes the model.
- `.predict()` separates slower growth from a fall.
- `.compare()` shows the names of the economies, and `.check()` marks a result as equal, approximate, or different.
- Sliders reach the values that the lessons ask for, and points and names stay inside the picture.

**Texts:** the chapters, lessons, notebooks, pages of the website, and the file for AI assistants show the corrected numbers and sentences.

## Lessons and website, December 29, 2026

The library itself did not change, so the version is still 0.4.0.

- **20 lessons** that begin with a question, each with its own notebook. Together they use all 31 models.
- **Home page:** a picture with the Solow model, and an entrance by question.
- **Phones:** tables, cards, and the list of functions fit a small screen.
- **Website:** a page for teachers, chapters and models in the order of the parts of the book, and lessons on the page of each model and each chapter.

## 0.4.0

Real data for Chapters 4, 8, and 9. Each graph names its source and its last year.

- **`pm.production().plot("predicted income")`**, **`"capital and income"`**, and **`"productivity"`** (Chapter 4): 110 countries from 1980 to 2023. Capital alone predicts incomes that are too high, and total factor productivity explains the rest.
- **`pm.quantity_theory().plot("countries")`** (Chapter 8): average money growth and inflation in 128 countries since 1990, beside the quantity theory.
- **`pm.phillips_curve().plot("united states")`** and **`pm.okun_law().plot("united states")`** (Chapter 9): one point for each year since 1960, and a line that you fit yourself.
- **`pm.okun_law().plot("actual and potential")`** (Chapter 9): GDP of the United States since 1929, and its short-run output.
- New tables: `pm.data("production")`, `pm.data("money growth")`, and `pm.data("united states")`.
- New sections with these graphs in the notebooks of Chapters 4, 8, and 9.

## 0.3.1

Better sentences: all notebooks and all texts of the graphs were read once more against the book.

- A reason now fits the direction and the place of each change. For example, a fall of research productivity has its own words, a household that cannot borrow no longer "spreads" its income, and a line that falls and then rises is not called steeper.
- When one parameter does nothing, the graph says why, for example the interest rate abroad with `b_nx=0`.
- `.change(pi_start=...)` works, as the graphs say.
- `pm.open_economy().change(...).plot("is curve")` shows the curve before and after the change.
- Several hidden answers in the notebooks are more exact.

## 0.3.0

The last graphs of the plan.

- **`pm.seigniorage()`** (Chapter 8): how much inflation a government needs to pay for a deficit with new money, and why this revenue has a ceiling.
- **`pm.currency_peg()`** (Chapter 20): the interest rate and the price level that a fixed exchange rate allows, also when investors do not trust it.
- **`pm.okun_law().plot("cycle")`** (Chapter 9): actual and potential output, and unemployment, over a business cycle.
- **`pm.convergence().plot("dispersion")`** (Appendix E): the spread of incomes across 84 countries since 1960, and what catching up alone would do.

## 0.2.0

All chapters of the book with a model, from Chapter 3 to Chapter 20, and Appendices D to G.

- **Growth in the long run:** `growth()`, `production()`, `romer()`, and `solow_romer()`.
- **Labor and money:** `labor_market()`, `bathtub()`, `quantity_theory()`, and `fisher()`.
- **The short run:** `okun_law()`, `phillips_curve()`, `is_curve()`, `is_mp()`, `as_ad()`, and `deflationary_spiral()`. In a dynamic model, each shock is traced year by year.
- **Households, firms, and the government:** `dsge()`, `consumption()`, `investment()`, `stock_price()`, and `government_debt()`.
- **The open economy:** `trade()`, `foreign_debt()`, `exchange_rate()`, and `open_economy()`.
- **The appendices:** `growth_accounting()` and `development_accounting()` with the data of real countries, `convergence()`, `augmented_solow()`, and `institutions()`.
- Every new model has both forms, a page on the website, and its own notebooks. Each chapter has a notebook too.
- New data: `pm.data("accounting")` for growth and development accounting, and `pm.data("catching up")` for 84 countries since 1960.
- `.check()` finds more mistakes with a letter that stands at zero.

## 0.1.0

The first version, with the Solow growth model of Chapter 5.

- `pm.solow()` opens the model in one line, and `pm.learn.solow()` reads the equations that a student types.
- Eight graphs: the Solow diagram, the diagram with output, the transition of output per person, transition dynamics, the golden rule, and three graphs with real data (the capital-output ratio, convergence, and investment).
- Population growth is part of the same function: `pm.solow(d=0.08, n=0.02)`.
- `pm.learn.model()` reads a model with any letters.
- Displayed equations use the notation of the book: a bar marks a parameter, a star marks a steady state, and t is the year. In the code, the names stay short: `s`, `d`, `A`, `n`, `k0`.
- `pm.data()` holds the data of Figures 5.3, 5.8, 5.9, and 5.10.
- The engine comes from pymacro101. ENGINE.md says which version, and what is different here.
- All checks run on our own computer before every push. The workflows on GitHub start only by hand.
