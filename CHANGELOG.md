# Changes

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
