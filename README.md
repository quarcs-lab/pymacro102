# pymacro102

Models of intermediate macroeconomics, in Python. This library is the companion of the book [Data Science and Macroeconomic Models](https://quarcs-lab.github.io/macro102-site/) (Macro 102) by Carlos Mendez. Its functions carry the names of the models in the book, and its parameters are the ones in the code of the book.

Every graph has a slider for each parameter, so you can move an economy and watch what happens.

```python
import pymacro102 as pm

pm.solow(k0=2.7).plot()
```

Every model comes in two forms that give the same numbers and the same graphs:

- **Learn:** type the equations in normal mathematics, and see each step.
- **Simulate:** get the results in one line, with just a few arguments.

This is the first version. It holds the Solow growth model of Chapter 5. The other chapters follow, and names can still change.

The website is [quarcs-lab.github.io/pymacro102](https://quarcs-lab.github.io/pymacro102/), with a live graph for every model.

## Open it in Google Colab

There is nothing to install on your computer.

- [The Solow growth model](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/ch05-the-solow-growth-model.ipynb), the notebook of Chapter 5: the Solow diagram, the steady state, comparative statics, transition dynamics, and real data.
- One notebook for each function, in [notebooks/reference](notebooks/reference). Begin with these two:
  - [`pm.solow()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/solow.ipynb), the model in one line
  - [`pm.learn.solow()`](https://colab.research.google.com/github/quarcs-lab/pymacro102/blob/main/notebooks/reference/learn-solow.ipynb), the model that you type yourself

## Install

```bash
pip install git+https://github.com/quarcs-lab/pymacro102
```

You need Python 3.11 or newer. In Google Colab, put `%pip install -q` in the place of `pip install`.

## The Solow growth model

`pm.solow(s=0.4, d=0.1, A=1)` is Islandia, the example of the book. Its steady state is k* = 8, y* = 2, and c* = 1.2.

- `s` is the investment rate.
- `d` is the depreciation rate.
- `A` is productivity.
- `k0` is capital per person in year 0. Without it, the economy starts in its steady state.
- `n` is the population growth rate. With it, you get the extended model of the chapter.

Its graphs:

- `.plot()` draws the Solow diagram beside output per person over the years. **Play** lets the years pass.
- `.plot("output")` adds the output curve, with consumption as the gap between output and investment.
- `.plot("transition")` follows output per person to the new steady state.
- `.plot("growth")` shows the principle of transition dynamics: growth is fastest far below the steady state.
- `.plot("golden rule")` finds the investment rate with the highest consumption in the steady state.
- `.plot("capital output")` compares the model with the capital-output ratios of 110 countries.
- `.plot("convergence", country="Bolivia")` asks if poor countries catch up.
- `.plot("investment")` compares the investment rates of South Korea, the Philippines, and the United States.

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
pm.data("growth")                              # GDP per person and investment in 185 countries
pm.save(islandia.plot(), "solow.html")         # a web page that keeps the sliders
```

The data come from the [Penn World Table 11.0](https://doi.org/10.34894/FABVLR) (CC BY 4.0). [The notes on the data](src/pymacro102/datasets/README.md) name every source and every change.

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

- `src/pymacro102/models/` holds one file for each model, and `src/pymacro102/datasets/` holds the data.
- `tools/build_notebook.py` writes the notebooks of the chapters. `tools/build_reference_notebooks.py` writes one notebook for each function. Change these scripts and not the notebooks.
- `tools/edition.py` names the version that every notebook loads, so a graph shows the same numbers next year.
- `tools/build_site.py` and `quarto render docs` build the website. `tools/check_site.py` tests its links.

## License and citation

The code has the [MIT license](LICENSE), and the data keep [their own licenses](src/pymacro102/datasets/README.md). If you use pymacro102 in your work, please [cite it](CITATION.cff).
