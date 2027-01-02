# pymacro102

Models of intermediate macroeconomics, in Python. This library is the companion of the book [Intermediate Macroeconomics: An Interactive Python Approach](https://quarcs-lab.github.io/macro102-site/) (Macro 102) by Carlos Mendez. Its functions carry the names of the models in the book, and its parameters are the ones in the code of the book.

Every graph has a slider for each parameter, so you can move an economy and watch what happens.

```python
import pymacro102 as pm

pm.solow(k0=2.7).plot()          # the Solow diagram
pm.as_ad().change(o=2).plot()    # an oil shock in the AS/AD framework, year by year
pm.solow(country="Bolivia").plot("data")    # the numbers of a real country, and the model beside the data
```

Every model comes in two forms that give the same numbers and the same graphs:

- **Learn:** type the equations in normal mathematics, and see each step.
- **Simulate:** get the results in one line, with just a few arguments.

The library has 53 models, from Chapter 2 to Chapter 20 and from Appendices D to G, J, and K of the book, and four functions for data analysis and for estimates. Most models accept a real country, with data for 217 countries. Names can still change.

The website is [quarcs-lab.github.io/pymacro102](https://quarcs-lab.github.io/pymacro102/), with a live graph for every model.

## Open it in Google Colab

There is nothing to install on your computer.

**One notebook for each chapter:**

- Chapter 2: [Measuring the macroeconomy](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/ch02-measuring-the-macroeconomy.ipynb)
- Chapter 3: [An overview of long-run economic growth](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/ch03-an-overview-of-long-run-economic-growth.ipynb)
- Chapter 4: [A model of production](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/ch04-a-model-of-production.ipynb)
- Chapter 5: [The Solow growth model](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/ch05-the-solow-growth-model.ipynb)
- Chapter 6: [Growth and ideas](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/ch06-growth-and-ideas.ipynb)
- Chapter 7: [The labor market, wages, and unemployment](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/ch07-the-labor-market-wages-and-unemployment.ipynb)
- Chapter 8: [Inflation](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/ch08-inflation.ipynb)
- Chapter 9: [An introduction to the short run](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/ch09-an-introduction-to-the-short-run.ipynb)
- Chapter 11: [The IS curve](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/ch11-the-is-curve.ipynb)
- Chapter 12: [Monetary policy and the Phillips curve](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/ch12-monetary-policy-and-the-phillips-curve.ipynb)
- Chapter 13: [Stabilization policy and the AS/AD framework](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/ch13-stabilization-policy-and-the-as-ad-framework.ipynb)
- Chapter 14: [Financial crises and the short-run model](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/ch14-financial-crises-and-the-short-run-model.ipynb)
- Chapter 15: [DSGE models: the frontier of business cycle research](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/ch15-dsge-models-the-frontier-of-business-cycle-research.ipynb)
- Chapter 16: [Consumption](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/ch16-consumption.ipynb)
- Chapter 17: [Investment](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/ch17-investment.ipynb)
- Chapter 18: [The government and the macroeconomy](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/ch18-the-government-and-the-macroeconomy.ipynb)
- Chapter 19: [International trade](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/ch19-international-trade.ipynb)
- Chapter 20: [Exchange rates and international finance](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/ch20-exchange-rates-and-international-finance.ipynb)
- Appendix D: [Growth and development accounting](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/appD-growth-and-development-accounting.ipynb)
- Appendix E: [Growth and convergence across countries](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/appE-growth-and-convergence-across-countries.ipynb)
- Appendix F: [The augmented Solow growth model](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/appF-augmented-solow-growth-model.ipynb)
- Appendix G: [Growth and institutions](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/appG-growth-and-institutions.ipynb)
- Appendix J: [Balance of payments and exchange rates](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/appJ-balance-of-payments-and-exchange-rates.ipynb)
- Appendix K: [The Mundell-Fleming model and exchange rate crises](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/appK-the-mundell-fleming-model-and-exchange-rate-crises.ipynb)

**One notebook for each function**, in [notebooks/reference](notebooks/reference). The list of all models below has a link for each of them.

## Lessons that begin with a question

Each lesson begins with a question about the world. You predict, you move the model, and then you open the answer. The equations come at the end. The [website](https://quarcs-lab.github.io/pymacro102/lessons/) shows all lessons with their graphs.

**Start here**

- [Start here: four questions about an economy](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/start-here.ipynb)

**The long run**

- [Capital or productivity: what would make a poor country rich?](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/capital-or-productivity.ipynb)
- [Can a country invest its way to lasting growth?](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/can-investment-keep-growth-going.ipynb)
- [Which disaster leaves a scar?](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/which-disaster-leaves-a-scar.ipynb)
- [Two poor countries: why does only one of them catch up?](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/do-poor-countries-catch-up.ipynb)
- [Machines or schools: where should a country invest?](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/machines-or-schools.ipynb)
- [Why is anybody unemployed in good times?](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/why-is-anybody-unemployed.ipynb)
- [Who pays when a government prints money?](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/who-pays-when-money-is-printed.ipynb)

**The short run**

- [What does a recession cost, and what does it buy?](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/what-does-a-recession-buy.ipynb)
- [You set the interest rate](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/you-set-the-interest-rate.ipynb)
- [One oil shock, three central banks](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/one-oil-shock-three-central-banks.ipynb)
- [What can a central bank do at a rate of zero?](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/what-can-a-bank-do-at-zero.ipynb)
- [Which shock was it?](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/which-shock-was-it.ipynb)

**Decisions and policy**

- [Would you spend a tax rebate?](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/would-you-spend-a-tax-rebate.ipynb)
- [How far does an interest rate reach?](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/how-far-does-an-interest-rate-reach.ipynb)
- [Can a government borrow forever?](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/can-a-government-borrow-forever.ipynb)
- [Who gains when a country opens its borders?](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/who-gains-from-trade.ipynb)
- [Should a country fix its exchange rate?](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/should-a-country-fix-its-exchange-rate.ipynb)

**Exchange rates and crises**

- [Where did the dollars go?](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/where-did-the-dollars-go.ipynb)
- [How long can a central bank keep its promise?](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/how-long-can-a-central-bank-keep-its-promise.ipynb)
- [Who pays for a tax cut when money crosses borders?](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/who-pays-for-a-tax-cut-when-money-crosses-borders.ipynb)
- [Can fear alone break a currency?](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/can-fear-alone-break-a-currency.ipynb)
- [Is a weaker currency good news?](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/is-a-weaker-currency-good-news.ipynb)
- [Which crisis was it?](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/which-crisis-was-it.ipynb)

**Evidence, and the whole economy**

- [Do good laws make a country rich?](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/do-good-laws-make-a-country-rich.ipynb)
- [One crisis, from the first day to the last decade](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/lessons/one-crisis-from-start-to-end.ipynb)

## Install

```bash
pip install git+https://github.com/quarcs-lab/pymacro102
```

You need Python 3.11 or newer. In Google Colab, put `%pip install -q` in the place of `pip install`.

## The models

Each name opens the notebook of the function in Google Colab. The [website](https://quarcs-lab.github.io/pymacro102/models/) shows every model with live graphs.

**Chapter 2: Measuring the macroeconomy**

- [`pm.gdp_expenditure()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/gdp_expenditure.ipynb): the expenditure on GDP

**Chapter 3: An overview of long-run economic growth**

- [`pm.growth()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/growth.ipynb): constant growth

**Chapter 4: A model of production**

- [`pm.production()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/production.ipynb): the production model

**Chapter 5: The Solow growth model**

- [`pm.solow()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/solow.ipynb): the Solow growth model

**Chapter 6: Growth and ideas**

- [`pm.fixed_cost()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/fixed_cost.ipynb): a fixed cost and increasing returns
- [`pm.romer()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/romer.ipynb): the Romer model
- [`pm.solow_romer()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/solow_romer.ipynb): the Solow and Romer model

**Chapter 7: The labor market, wages, and unemployment**

- [`pm.labor_market()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/labor_market.ipynb): the labor market
- [`pm.bathtub()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/bathtub.ipynb): the bathtub model of unemployment

**Chapter 8: Inflation**

- [`pm.quantity_theory()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/quantity_theory.ipynb): the quantity theory of money
- [`pm.seigniorage()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/seigniorage.ipynb): seigniorage and the inflation tax
- [`pm.fisher()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/fisher.ipynb): the Fisher equation

**Chapter 9: An introduction to the short run**

- [`pm.okun_law()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/okun_law.ipynb): the law of Okun
- [`pm.phillips_curve()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/phillips_curve.ipynb): the Phillips curve

**Chapter 11: The IS curve**

- [`pm.is_curve()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/is_curve.ipynb): the IS curve
- [`pm.life_cycle()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/life_cycle.ipynb): the life-cycle model of consumption

**Chapter 12: Monetary policy and the Phillips curve**

- [`pm.is_mp()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/is_mp.ipynb): monetary policy in the IS/MP diagram
- [`pm.money_market()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/money_market.ipynb): the money market, and a target for the interest rate
- [`pm.mistaken_recession()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/mistaken_recession.ipynb): a slowdown of potential output that looks like a recession

**Chapter 13: Stabilization policy and the AS/AD framework**

- [`pm.as_ad()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/as_ad.ipynb): the AS/AD framework
- [`pm.taylor_rule()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/taylor_rule.ipynb): the policy rule of a central bank

**Chapter 14: Financial crises and the short-run model**

- [`pm.deflationary_spiral()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/deflationary_spiral.ipynb): the deflationary spiral

**Chapter 15: DSGE models: the frontier of business cycle research**

- [`pm.dsge()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/dsge.ipynb): a simple DSGE model

**Chapter 16: Consumption**

- [`pm.consumption()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/consumption.ipynb): the model of consumption

**Chapter 17: Investment**

- [`pm.investment()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/investment.ipynb): the model of investment
- [`pm.stock_price()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/stock_price.ipynb): the price of a share

**Chapter 18: The government and the macroeconomy**

- [`pm.government_debt()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/government_debt.ipynb): government debt

**Chapter 19: International trade**

- [`pm.trade()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/trade.ipynb): the model of trade
- [`pm.saving_and_investment()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/saving_and_investment.ipynb): saving, investment, and the trade balance
- [`pm.foreign_debt()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/foreign_debt.ipynb): trade deficits and foreign debt

**Chapter 20: Exchange rates and international finance**

- [`pm.exchange_rate()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/exchange_rate.ipynb): the exchange rate
- [`pm.purchasing_power()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/purchasing_power.ipynb): prices in two countries, and the real exchange rate
- [`pm.currency_peg()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/currency_peg.ipynb): a fixed exchange rate
- [`pm.open_economy()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/open_economy.ipynb): the open economy in the short run

**Appendix D: Growth and development accounting**

- [`pm.growth_accounting()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/growth_accounting.ipynb): growth accounting
- [`pm.development_accounting()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/development_accounting.ipynb): development accounting

**Appendix E: Growth and convergence across countries**

- [`pm.convergence()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/convergence.ipynb): the speed of convergence

**Appendix F: The augmented Solow growth model**

- [`pm.augmented_solow()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/augmented_solow.ipynb): the Solow model with human capital

**Appendix G: Growth and institutions**

- [`pm.institutions()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/institutions.ipynb): institutions and income

**Appendix J: Balance of payments and exchange rates**

- [`pm.balance_of_payments()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/balance_of_payments.ipynb): the accounts of a country with the world
- [`pm.current_account()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/current_account.ipynb): saving, investment, and the real exchange rate
- [`pm.debt_run()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/debt_run.ipynb): short-term debt and reserves
- [`pm.currency_market()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/currency_market.ipynb): demand and supply of a currency
- [`pm.reserves_and_credit()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/reserves_and_credit.ipynb): the balance sheet of a central bank with a fixed exchange rate
- [`pm.exchange_rate_regime()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/exchange_rate_regime.ipynb): a fixed or a flexible exchange rate

**Appendix K: The Mundell-Fleming model and exchange rate crises**

- [`pm.is_lm()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/is_lm.ipynb): output and the interest rate
- [`pm.mundell_fleming()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/mundell_fleming.ipynb): the Mundell-Fleming model, with a fixed or a flexible exchange rate
- [`pm.overshooting()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/overshooting.ipynb): why exchange rates overshoot
- [`pm.speculative_attack()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/speculative_attack.ipynb): an attack on the reserves
- [`pm.defend_or_quit()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/defend_or_quit.ipynb): a government that can give up its fixed rate
- [`pm.sudden_stop()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/sudden_stop.ipynb): foreign lending that stops
- [`pm.required_depreciation()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/required_depreciation.ipynb): how far a currency has to fall
- [`pm.debt_in_foreign_money()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/debt_in_foreign_money.ipynb): fear that feeds itself

Chapters 1, 10, and 21 have no model of their own, so they have no function.

**Data analysis**

These functions have no equations. They show what the data say, for any country:

- [`pm.country_profile()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/country_profile.ipynb): income, growth, inflation, unemployment, spending, debt, and the current account of one country
- [`pm.business_cycle()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/business_cycle.ipynb): real GDP, its trend, and short-run output, also for countries without an official estimate
- [`pm.relationship()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/relationship.ipynb): two variables, a line, and how sure we can be about its slope
- [`pm.estimates()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/estimates.ipynb): the estimates of your own regressions side by side, as a graph with intervals or as a table

```python
pm.country_profile("Bolivia")                                                    # the key numbers beside the United States
pm.business_cycle("Bolivia").plot("last years")                                  # the end of a trend is not reliable
pm.relationship("investment_rate", "gdp_per_person", year=2019, log="y").plot()  # each point is a country
```

## Real data in the models

Name a country, and the data set some numbers of the model. All others keep the value of the book.

```python
bolivia = pm.solow(country="Bolivia")            # investment and population growth of Bolivia since 1990
bolivia.plot()                                   # the Solow diagram with these numbers
bolivia.plot("data")                             # the model beside the data of 149 countries
bolivia.sources()                                # where each number comes from
bolivia.change(s=0.29).plot()                    # what if Bolivia invested as much as Japan?

pm.growth(country="Japan", start=1970, end=1990).plot("data")    # other years
pm.gdp_expenditure(country="Bolivia", year=2000).table()         # one year
pm.taylor_rule(country="United States").plot("data")             # the central bank beside the rule
pm.government_debt(country="Japan").plot("data")                 # the debt beside the budget constraint
```

Your own table works too, with the names and the units of `pm.data("variables")`:

```python
my_region = {
    "year": [2015, 2016, 2017, 2018, 2019, 2020],
    "investment_rate": [21.0, 22.5, 22.0, 23.1, 24.0, 19.5],   # percent of GDP
    "population": [1.50, 1.52, 1.55, 1.57, 1.60, 1.62],        # millions of people
}
pm.solow(data=my_region, country="My region").sources()        # also a DataFrame, or the name of a CSV file

pm.data("country list")    # the names of all countries, and their years
pm.data("variables")       # 43 variables with their units and sources
```

- [Real data in the models](https://quarcs-lab.github.io/pymacro102/data.html) explains all of this step by step, with live graphs.
- [Models with real data](https://quarcs-lab.github.io/pymacro102/models-with-data.html) says what the data set in each model, and what its graph "data" shows.

## The data figures of the book

`pm.facts` has 77 functions, one for each topic. Without an argument, almost every function draws a figure of the book. With arguments, it draws your countries and your years.

```python
pm.facts.inflation().plot()                                              # the figure of the book
pm.facts.inflation(["Bolivia", "Peru", "Japan"], start=1992).plot()      # three countries since 1992
pm.facts.inflation("OECD", country="Japan", start=2000).plot()           # one country in a group
pm.facts.income_per_person(["South Korea", "Bolivia"], form="log").plot()    # a ratio scale
pm.facts.investment_rate("all", by="region", start=1980).plot()          # the median country of each region
pm.facts.government_debt_ratio(["Bolivia", "Japan"], year=2023).table()  # one year, as a table
pm.facts.big_mac_index(["Japan", "Switzerland"]).plot()                  # is a currency cheap or expensive?
pm.facts.international_reserves("Bolivia", start=2005).plot()             # reserves with gold and without it
pm.facts.currency_crises("Mexico", year=1994).plot()                     # the numbers around a crisis
```

- [The gallery](https://quarcs-lab.github.io/pymacro102/facts/gallery.html) shows the data figures of the book, each with its line of code.
- [Countries, years, and forms](https://quarcs-lab.github.io/pymacro102/choose-data.html) explains the arguments that all functions share.
- [All functions](https://quarcs-lab.github.io/pymacro102/facts/) by topic. Each one has a page and a notebook.

## Comparative statics, traced from before to after

```python
islandia = pm.solow()

islandia.change(s=0.6).plot()                      # the investment rate rises from 40 to 60 percent
islandia.change(s=0.6).plot(steps=True)            # the same change, step by step and year by year
islandia.change(d=0.15).plot("transition")         # capital depreciates faster
islandia.change(k0=4).plot()                       # an earthquake destroys half of the capital
islandia.change(n=0.02).plot()                     # the population begins to grow
islandia.predict(s=0.6, y=3, after="steady state") # say first what you expect
```

The same commands work with every model:

```python
pm.labor_market(w_bar=55).change(a_d=80).plot(steps=True)   # labor demand falls, and the wage cannot fall
pm.is_mp().change(i=8).plot(steps=True)                     # the central bank raises its interest rate
pm.as_ad(years=9).change(a=2).plot(steps=True)              # a demand shock that lasts nine years
pm.government_debt().change(i=0.05).plot()                  # an interest rate above the growth of GDP
pm.open_economy().change(R_w=7).plot("path")                # a higher interest rate abroad
pm.mundell_fleming("flexible").change(a=4).plot(steps=True) # a tax cut that only moves the exchange rate
```

With **Step by step**, a graph tells one change in the order of the explanation. The investment curve shifts, investment is now larger than depreciation, and capital per person grows. Year after year, the economy moves along the curves, until it arrives at a new steady state.

## Type the equations yourself

```python
islandia = pm.learn.solow("""
    s = 0.4                 # investment rate
    d = 0.1                 # depreciation rate
    A = 1                   # productivity
    k0 = 2.7                # capital per person in year 0
    y = A k^(1/3)           # output per person
    Δk = s y - d k          # net investment
    k* = (s A / d)^(3/2)    # capital per person in the steady state
""")

islandia.equations()                   # as in the book, with bars over the parameters
islandia.steps()                       # each equation with its numbers
islandia.plot()                        # the graph of your own equations
islandia.check()                       # does the library agree with each line?
islandia.change("y = A k^(1/2)").plot() # another equation
islandia.python()                      # the same calculation in plain Python
```

- **Multiply** with a space or with ×: `A k` is A times k, and `AK` is one name.
- **Powers** use ^ with parentheses: `k^(1/3)`.
- **Time:** `Δk` is the change of k until the next year.
- **Bars:** the code says `s`, and a displayed equation says s̄. A name such as `r_bar` works too.
- **Words after #** say what a letter means.

`pm.learn.model()` does the same for a model of your own, with any letters.

## Numbers and data

Begin with a graph, and use a table when the exact numbers matter.

```python
islandia = pm.solow(k0=2.7)

islandia.table()                               # every number, with its meaning
islandia.table(years=5)                        # the first five years
islandia.simulate(years=60).plot("k")          # capital per person over 60 years
islandia.simulate(s=[0.2, 0.4, 0.6]).table()   # three investment rates
islandia.compare(pm.solow(A=2, name="Mainland")).table()

pm.data()                                      # the list of data tables
pm.data("countries")                           # the table behind country=, one row for each country and year
pm.save(islandia.plot(), "solow.html")         # a web page that keeps the sliders
```

The library holds a copy of the data, so every graph keeps its numbers and works without the internet. `pm.data("countries", latest=True)` reads newer ones from the website of the book. The data come from these sources:

- **Income, capital, and productivity:** the Penn World Table, versions [11.0](https://doi.org/10.34894/FABVLR) and [10.0](https://doi.org/10.15141/S5Q94M) (CC BY 4.0).
- **Prices, money, the parts of GDP, and trade:** the [World Development Indicators](https://datacatalog.worldbank.org/search/dataset/0037712) of the World Bank (CC BY 4.0).
- **Growth, unemployment, the government, and the current account:** the [World Economic Outlook](https://data.imf.org/en/datasets/IMF.RES:WEO). Source: International Monetary Fund, World Economic Outlook Database, October 2026. Commercial reuse of these data needs the permission of the IMF.
- **Short-run output, interest rates, core inflation, share prices, household saving, and corporate taxes:** the [OECD](https://data-explorer.oecd.org/), with a citation.
- **Policy rates of central banks:** the [Bank for International Settlements](https://data.bis.org/topics/CBPOL), with a citation.
- **The United States since 1929:** the Bureau of Economic Analysis, the Congressional Budget Office, the Bureau of Labor Statistics, and the Federal Reserve, through [FRED](https://fred.stlouisfed.org/series/GDPC1).

[The notes on the data](src/pymacro102/datasets/README.md) name every source and every change.

## How it relates to pymacro101

[pymacro101](https://github.com/quarcs-lab/pymacro101) is the library of the introductory course. The two libraries work in the same way, and they are independent of each other. pymacro102 uses the terms and the notation of an intermediate course. [ENGINE.md](ENGINE.md) says which parts the two have in common.

## How the library is checked

All checks run on our own computer before every push, and not on GitHub. The two workflows on GitHub do the same work, and they start only by hand.

- **Tests:** the numbers and the figures of the book, and the graph in the browser against the calculation in Python, at many positions of the sliders.
- **Notebooks:** every cell of every notebook runs.
- **Website:** all code of the pages runs, and every link inside the site leads somewhere.

```bash
uv sync
uv run ruff check
uv run pytest
uv run python tools/build_reference_notebooks.py --check --run
uv run python tools/build_notebook.py --check
uv run python tools/build_site.py && quarto render docs && uv run python tools/check_site.py
uv run python tools/publish_site.py    # puts the website on the branch gh-pages
```

## How the repository is organized

- `src/pymacro102/models/` holds the models, one file for each topic, and `src/pymacro102/datasets/` holds the data.
- `tools/build_notebook.py` writes the notebooks of the chapters and of the lessons. The words of the lessons are in `tools/lessons.py`. `tools/build_reference_notebooks.py` writes one notebook for each function. Change these scripts and not the notebooks.
- `tools/edition.py` names the version that every notebook loads, so a graph shows the same numbers next year.
- `tools/build_site.py` and `quarto render docs` build the website. `tools/check_site.py` tests its links.

## License and citation

The code has the [MIT license](LICENSE), and the data keep [their own licenses](src/pymacro102/datasets/README.md). If you use pymacro102 in your work, please [cite it](CITATION.cff).
