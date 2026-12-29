"""The words of the reference notebooks. build_reference_notebooks.py puts them beside the graphs of site_content.py.

Each number in an answer has a test in tests/test_reference.py.
"""

from dataclasses import dataclass

from model_pages import LEARNED, TRIED
from shapes import Learn, Try

TRY = {
    "solow": Try(
        "s=0.4, d=0.1, A=1, k0=8",
        "s=0.6",
        "The investment rate rises from 40 to 60 percent. Does output per person rise at once? And does this growth go on "
        "forever?",
        "Two times no. In year 0, output per person is still 2, because the capital is the same. Then it rises, because "
        "investment is larger than depreciation. After 20 years, it is 2.34. The new steady state is at 2.45, and there "
        "growth ends again.",
    ),
} | TRIED


LEARN = {
    "solow": Learn(
        """s = 0.4                 # investment rate
d = 0.1                 # depreciation rate
A = 1                   # productivity
k0 = 2.7                # capital per person in year 0
y = A k^(1/3)           # output per person
Δk = s y - d k          # net investment
k* = (s A / d)^(3/2)    # capital per person in the steady state""",
        "d = 0.05",
        "Capital lasts longer: 5 percent of it wears out each year, and not 10. Which line moves, and does the economy "
        "converge to a higher output per person?",
        "The depreciation line turns down, and the investment curve stays where it is. The two lines now cross at k* = 22.6, "
        "and not at 8. So output per person converges to 2.83, and not to 2.",
        "Δk = s y + d k",
        "Depreciation takes capital away, so it needs a minus. With a plus, capital per person would grow without an end.",
        (
            "With population growth",
            "Add one number and one letter. New people need capital too, so n stands beside d.",
            """s = 0.4, d = 0.08, A = 1, k0 = 2.7
n = 0.02                      # population growth rate
y = A k^(1/3)                 # output per person
Δk = s y - (n + d) k          # change in capital per person
k* = (s A / (n + d))^(3/2)    # capital per person in the steady state""",
        ),
    ),
} | LEARNED
OWN = Learn(
    """A = 1                 # productivity
s = 0.4               # investment rate
d = 0.1               # depreciation rate
g = 0.02              # growth rate of productivity
k = 1                 # capital per person
y = A k^(1/3)         # output per person
Δk = s y - d k        # net investment
ΔA = g A              # productivity grows""",
    "g = 0",
    "Productivity stops growing. Does output per person still grow after 50 years?",
    "Almost not. Without growth of productivity, this is the Solow model, and output per person converges to 2. Capital "
    "accumulation alone cannot make growth last.",
    "",
    "",
)


@dataclass
class Guide:
    """A command of every model, or a function that is not a model: small cells, and what it takes."""

    words: str  # what it is for
    cells: list[tuple[str, str, str]]  # a heading, a few words, and the code
    takes: list[tuple[str, str]]  # what stands between the parentheses
    know: list[str]  # good to know, and what goes wrong
    yours: str  # a small task for the student


ISLAND = "islandia = pm.solow(k0=2.7)"
MINE = 'mine = pm.learn.solow("""\n    s = 0.4, d = 0.1, A = 1, k0 = 2.7\n    y = A k^(1/3)        # output per person\n    Δk = s y - d k       # net investment\n""")'

COMMANDS = {
    "plot": Guide(
        "`.plot()` draws the graph of a model, with a slider for each parameter. Begin with it: a graph shows the pattern, "
        "and you can move it. Without anything between the parentheses, you get the main graph.",
        [
            (
                "The main graph",
                "Capital per person starts below its steady state. Press **Play**, and then move **s**.",
                f"{ISLAND}\nislandia.plot()",
            ),
            (
                "Another graph of the same model",
                "Each model has several graphs, and each graph has a name. A wrong name gives you the list of all names.",
                'islandia.plot("golden rule")',
            ),
            (
                "A graph of your own",
                "**x** is a number that you can move, and **y** is a result of the model. Several lines stand in square "
                "brackets.",
                'islandia.plot(x="k", y=["s y", "d k"])',
            ),
            ("Only some sliders", "In class, one slider is often enough.", 'islandia.plot("output", sliders=["s"])'),
            (
                "Real countries",
                "Some graphs show data. `country` follows one country, and this graph also takes several of them.",
                'islandia.plot("investment", country=["Japan", "Bolivia"])',
            ),
            (
                "A change, step by step",
                "First change a parameter with `.change()`. Then `steps=True` explains the change in small steps: which line "
                "shifts, how the economy moves year by year, and where the new steady state is. Press **Next**. "
                "**Predict:** which of the two lines will move?",
                "pm.solow().change(d=0.15).plot(steps=True)",
            ),
        ],
        [
            ("graph", 'the name of a graph, such as `.plot("output")`. Without it, you get the main one.'),
            ("x, y", 'your own graph, such as `x="k", y="y"`. Do not write the name of a graph then.'),
            ("sliders", 'the letters that keep a slider, such as `sliders=["s"]`. `sliders=[]` leaves none.'),
            ("country", "a country with a name in a graph with real data"),
            ("steps", "`steps=True` opens the graph with the first step of an explanation. It needs a change."),
            ("guide", "`guide=True` is for a graph that tells a story with a question first. The Solow model has none yet."),
        ],
        [
            "The graph stands on the last line of a cell. Otherwise, the notebook does not show it.",
            "The name of a graph and your own **x** and **y** do not go together.",
            "The sliders also work in a saved web page: see `pm.save`.",
        ],
        'Draw how output per person in the steady state depends on the investment rate. Write `x="s"` and `y="y*"` in your '
        "own `.plot()`.",
    ),
    "table": Guide(
        "`.table()` shows the numbers of a model. Use it when an exact number matters. For a pattern, take `.plot()`.",
        [
            ("Every number", "Each row has a letter, its meaning, and its value.", f"{ISLAND}\nislandia.table()"),
            (
                "The first years",
                "**Predict:** in which year does output per person grow most: in the first one, or later?",
                "islandia.table(years=5)",
            ),
            (
                "One letter, and only some years",
                "This table shows output per person, and only every tenth year.",
                'islandia.table("y", years=60, every=10)',
            ),
            (
                "Several values of one letter",
                "Three economies, one in each row. The third one has three times the investment rate of the first one. Does "
                "it have three times the output per person in the steady state?",
                "islandia.table(s=[0.2, 0.4, 0.6])",
            ),
            (
                "Before and after a change",
                "After `.change()`, the table has two columns: the start and now.",
                "pm.solow().change(s=0.6).table()",
            ),
            (
                "A shock in one year",
                "In year 1, the investment rate is 60 percent. After that, it is 40 percent again.",
                'pm.solow().table("s", "k", years=6, s={1: 0.6})',
            ),
            (
                "All decimals, for your own calculation",
                "`.data` gives you a table of pandas with all decimals.",
                'islandia.simulate(years=60).data["y"].iloc[-1]',
            ),
        ],
        [
            ("letters", 'only these letters, such as `.table("y", "k")`. Without them, you get all.'),
            ("years", "how many years"),
            ("every", "`every=10` shows every tenth year, and `every=1` shows all"),
            (
                "one letter with several values",
                "`s=[0.2, 0.4, 0.6]` for several economies, or `s={1: 0.6}` for a shock in year 1",
            ),
        ],
        [
            "The numbers in the table are rounded. `.data` holds all decimals.",
            "A wrong word, such as `yeers=5`, gives a message with the right ones.",
        ],
        "How high is output per person in year 20 when the investment rate is 0.6? Put `.change(s=0.6)` before `.table(...)`.",
    ),
    "predict": Guide(
        "`.predict()` puts your own guess beside the answer of the model. Write down what you expect, and run the cell. A "
        "wrong guess is useful, because it shows you where the model surprises you.",
        [
            (
                "A number, in the long run",
                "The investment rate rises from 0.4 to 0.6, which is 1.5 times as high. Do you expect 1.5 times the output "
                "per person in the steady state, so 3? Put your own number in the place of 3 before you run the cell.",
                'islandia = pm.solow()\nislandia.predict(s=0.6, y=3, after="steady state")',
            ),
            (
                "Only a direction",
                'Sometimes "up", "down", or "same" is enough. What happens to consumption per person in the steady state?',
                'islandia.predict(s=0.6, c="up", after="steady state")',
            ),
            (
                "After some years",
                "You can also say when you look: here after 20 years.",
                "islandia.predict(s=0.6, y=2.4, after=20)",
            ),
            (
                "A loss of capital",
                "An earthquake destroys half of the capital. Where is output per person in the long run?",
                'islandia.predict(k0=4, y="down", after="steady state")',
            ),
        ],
        [
            ("the change", "one or more parameters of the model, such as `s=0.6`"),
            ("your guess", 'a result, such as `y=3`, or a direction: `y="up"`, `y="down"`, `y="same"`. A direction compares the economy with the change and without it, in the same year.'),
            ("after", '`after=20` for a year, or `after="steady state"` for the long run. This is also the usual choice.'),
        ],
        [
            "A change is a number that you can set, and a guess is a number that the model calculates.",
            "Say your guess aloud before you run the cell. After that, explain the difference in one sentence.",
        ],
        "Productivity doubles from 1 to 2. Predict output per person in the steady state with `islandia.predict(A=2, y=...)`.",
    ),
    "change": Guide(
        "`.change()` makes a copy of the economy with other parameters or with another equation. The first economy stays as "
        "it is, so you can trace the change from before to after. This is how you do comparative statics.",
        [
            (
                "Another parameter",
                "The investment rate rises. **Predict:** does output per person rise at once? The graph shows before and now.",
                "islandia = pm.solow()\nislandia.change(s=0.6).plot()",
            ),
            (
                "The numbers before and after",
                "The table has both columns.",
                "islandia.change(s=0.6).table()",
            ),
            (
                "The first economy stays as it was",
                "`.change()` gives you a new economy. The old one still invests 40 percent.",
                "more = islandia.change(s=0.6)\nislandia.s, more.s",
            ),
            (
                "Another capital stock",
                "An earthquake destroys half of the capital. No line shifts, and only the position of the economy changes.",
                'islandia.change(k0=4).plot("transition")',
            ),
            (
                "Several parameters at once",
                "An earthquake destroys capital, and people invest more after it.",
                "islandia.change(k0=4, s=0.6).plot()",
            ),
            (
                "Another equation",
                "What if capital had weaker diminishing returns? The steady state has other formulas then, so k*, y*, and r* "
                "need new lines too. Equations stand in quotation marks.",
                'islandia.change("y = A k^(1/2)", "k* = (s A / d)^2", "y* = s A^2 / d", "r* = 1/2 × d / s").plot()',
            ),
            (
                "Step by step",
                "The graph explains one change in small steps. Press **Next**.",
                "islandia.change(d=0.15).plot(steps=True)",
            ),
        ],
        [
            ("numbers", "one or more letters with a new value, such as `s=0.6`"),
            ("lines", 'a line as you write it, such as `"s = 0.6"` or `"y = A k^(1/2)"`'),
            ("name", 'a name for the new economy, such as `name="Mainland"`'),
        ],
        [
            "`.change()` alone shows no graph. Add `.plot()` or `.table()`.",
            "Change one parameter at a time. With two changes, you do not know which one did the work.",
        ],
        "Capital lasts longer: change **d** from 0.1 to 0.05. Predict first: is the new steady state higher or lower?",
    ),
    "compare": Guide(
        "`.compare()` puts two or more economies side by side. Use it to ask why one of them is richer, or grows faster.",
        [
            (
                "Two economies in one graph",
                "Both start with the same capital. Mainland is twice as productive.",
                'islandia = pm.solow(k0=2.7)\nmainland = pm.solow(A=2, k0=2.7, name="Mainland")\n'
                "islandia.compare(mainland).plot()",
            ),
            (
                "The same two economies as numbers",
                "One column for each economy. The sentence below the table splits the income ratio into its parts.",
                "islandia.compare(mainland).table()",
            ),
            (
                "Investment or productivity?",
                "This economy has twice the investment rate, and not twice the productivity.",
                'islandia.compare(pm.solow(s=0.8, k0=2.7, name="Investor")).plot()',
            ),
            (
                "Two experiments",
                "Two changes of the same economy. Which of them lasts?",
                'start = pm.solow()\ngift = start.change(k0=16, name="More capital")\n'
                'ideas = start.change(A=1.5, name="More productivity")\ngift.compare(ideas).plot()',
            ),
            (
                "Three economies",
                "With three or more, the graph shows bars of one letter.",
                'islandia.compare(mainland, pm.solow(s=0.2, name="Third island")).plot("y")',
            ),
        ],
        [("others", "one or more economies")],
        [
            'Give each economy a name, such as `name="Mainland"`. Otherwise, you do not know who is who.',
            "With two economies, the graph shows lines. With three or more, it shows bars.",
        ],
        "Make an economy with `s=0.1` and `A=2`, and compare it with Islandia. Which of the two is richer in the steady state?",
    ),
    "simulate": Guide(
        "`.simulate()` runs the model many times: over many years, or for many values of one letter. The result has a graph "
        "and a table.",
        [
            (
                "Sixty years",
                "**Predict:** does output per person grow in a straight line?",
                f"{ISLAND}\nislandia.simulate(years=60).plot()",
            ),
            ("The same years as a table", "Only every tenth year.", "islandia.simulate(years=60).table(every=10)"),
            (
                "Another letter",
                "The graph of a result takes one letter. Here it is capital per person.",
                'islandia.simulate(years=60).plot("k")',
            ),
            (
                "Several values of one letter",
                "Three economies with different investment rates.",
                "pm.solow().simulate(s=[0.2, 0.4, 0.6])",
            ),
            (
                "A shock in one year",
                "The investment rate is 0.6 in year 1, and only there. **Predict:** does the economy stay at a higher level?",
                'pm.solow().simulate(years=30, s={1: 0.6}).plot("k")',
            ),
            (
                "For your own program",
                "`.data` is a table of pandas. This line gives output per person in the last year.",
                'islandia.simulate(years=60).data["y"].iloc[-1]',
            ),
        ],
        [
            ("years", "how many years"),
            ("one letter with several values", "`s=[0.2, 0.4, 0.6]` for several economies"),
            ("a letter with years", "`s={1: 0.6}`: the letter has this value in year 1 only"),
        ],
        [
            "`years=60` shows year 0 and 60 more years.",
            "A shock of one year is over in the next year, but the capital that it adds wears out slowly.",
        ],
        "Follow an economy that starts above its steady state: `pm.solow(k0=16).simulate(years=60).plot()`. Why does output "
        "per person fall?",
    ),
    "steps": Guide(
        "`.steps()` shows how the model gets its result: the equation, the same equation with its numbers, and the answer. "
        "Use it to check a calculation that you did by hand.",
        [
            (
                "The equations of one year",
                "Calculate output per person and net investment on paper first. Then run the cell.",
                f"{MINE}\nmine.steps()",
            ),
            (
                "The steady state",
                "`pm.solow()` also has the formulas of the steady state.",
                "pm.solow().steps()",
            ),
            (
                "After a change",
                "The numbers in the equations change, and the equations stay the same.",
                "mine.change(s=0.6).steps()",
            ),
            (
                "Your own equations",
                "It also works for a model with any letters.",
                'pm.learn.model("""\n    s = 0.4        # investment rate\n    d = 0.1        # depreciation rate\n'
                '    ratio = s / d  # capital-output ratio in the steady state\n""").steps()',
            ),
        ],
        [],
        [
            "`.steps()` shows a calculation. `.plot(steps=True)` is something else: it explains the change of a graph in "
            "small steps.",
            "The numbers are rounded for reading.",
        ],
        "Calculate k* and y* on paper for `s=0.2`, `d=0.05`, and `A=1`. Then check them with `.steps()`.",
    ),
    "equations": Guide(
        "`.equations()` shows the equations of a model, as in the book. Use it before you move a slider, so that you know "
        "which letter stands where.",
        [
            ("The Solow model", "A bar marks a parameter, and a star marks the steady state.", "pm.solow().equations()"),
            (
                "With population growth",
                "Find the letter that is new. In how many lines does it stand?",
                "pm.solow(d=0.08, n=0.02).equations()",
            ),
            (
                "Your own model",
                "You type the equations in normal mathematics, and `.equations()` writes them as in a book.",
                f"{MINE}\nmine.equations()",
            ),
            ("Beside the numbers", "`.steps()` shows the same equations with their numbers.", "mine.steps()"),
        ],
        [],
        [
            "`help(pm.solow)` tells what each parameter means.",
            "Δ means the change from this year to the next one.",
            "In the code, the parameters have no bar: s̄ is `s`.",
        ],
        "Look at the equations of `pm.solow()`, and say each line in words.",
    ),
    "check": Guide(
        "`.check()` compares the equations that you typed with those of the library. It tries many numbers, so it also finds "
        "a mistake that you do not see in one example.",
        [
            ("A right model", "Type the model, and ask if it is right.", f"{MINE}\nmine.check()"),
            (
                "Another equation",
                "With the power 1/2, capital has weaker diminishing returns. `.check()` names the line and shows both curves.",
                'mine.change("y = A k^(1/2)").check()',
            ),
            (
                "A mistake that hides",
                "Here, the wrong line gives the right number, because A is 1. **Predict:** does `.check()` find it?",
                'pm.learn.solow("""\n    s = 0.4, d = 0.1, A = 1, k0 = 2.7\n    y = k^(1/3)\n    Δk = s y - d k\n""").check()',
            ),
            (
                "More than one line",
                "Each line gets its own answer.",
                'pm.learn.solow("""\n    s = 0.4, d = 0.1, A = 1, k0 = 2.7\n    y = A k^(1/3)\n    Δk = s y + d k\n'
                '    k* = (s A / d)^(3/2)\n""").check()',
            ),
        ],
        [],
        [
            "It works for the models that the library knows, and not for `pm.learn.model`.",
            "≈ marks another known form of the same relation, such as an approximation for low rates, and · marks a line that the library does not have.",
            "≠ does not always mean a mistake. Maybe you wanted to try something new.",
        ],
        "Repair the last model, and run `.check()` again until every line has a ✓.",
    ),
    "python": Guide(
        "`.python()` writes the Python program of a model, without this library. So nothing is hidden, and you can take the "
        "program into your own work.",
        [
            (
                "A model with years",
                "The program has a loop: it does the same work once for each year. Compare the line for y with the equation "
                "y = A k^(1/3).",
                f"{ISLAND}\nislandia.python(years=60)",
            ),
            (
                "Copy the program and run it",
                "This cell holds the heart of the program above, with a line that prints the answer.",
                "s, d, A, k = 0.4, 0.1, 1, 2.7\n\nfor year in range(60):\n    y = A * k ** (1 / 3)      # output per person\n"
                '    k = k + s * y - d * k     # go to the next year\n\nprint("Output per person after 60 years:", round(A * k ** (1 / 3), 3))',
            ),
            (
                "The same number from the library",
                "Both ways give the same output per person.",
                'round(islandia.simulate(years=60).data["y"].iloc[-1], 3)',
            ),
            (
                "After a change",
                "**Predict:** which line of the program is different when the investment rate is 0.6?",
                "islandia.change(s=0.6).python(years=60)",
            ),
            ("Your own model", "It also translates equations that you typed.", f"{MINE}\nmine.python(years=30)"),
        ],
        [("years", "how many years the loop runs")],
        ['In Python, `**` means "to the power of", and every multiplication needs a `*`.'],
        "Change the investment rate in the program to 0.6, and run it. Then check your answer with `pm.solow(s=0.6, k0=2.7)`.",
    ),
    "sources": Guide(
        "`.sources()` shows where each number of a model comes from: from the data, with its years and its source, from the book, or from you. "
        "Look at it before you show a result with true data to others.",
        [
            (
                "A real country",
                "With `country`, the data set some of the numbers. The others keep the value of the book.",
                'bolivia = pm.solow(country="Bolivia")\nbolivia.sources()',
            ),
            (
                "Other years",
                "**Predict:** which rows change when the years are 1970 to 1990?",
                'pm.solow(country="Bolivia", start=1970, end=1990).sources()',
            ),
            ("After a change", "Your own number stands beside the one of the data.", "bolivia.change(s=0.3).sources()"),
            ("Without a country", "Then every number comes from the book, or from you.", "pm.solow().sources()"),
        ],
        [],
        [
            "The functions for data analysis, such as `pm.country_profile()`, have the same command.",
            "The source also stands in the last line of each graph with data.",
        ],
        "Choose your own country in the first cell. Which years does the average investment rate have?",
    ),
}

TOOLS = {
    "data": Guide(
        "`pm.data()` loads the tables of real countries behind the figures of the book. Here you can use them yourself.",
        [
            ("Which tables are there?", "Without a name, you get the list.", "pm.data()"),
            (
                "One table",
                "GDP per person and the investment rate, one row for each country and year.",
                'growth = pm.data("growth")\ngrowth.table()',
            ),
            (
                "One country over the years",
                "This line keeps only one country, and draws its investment rate.",
                'growth[growth.country == "South Korea"].plot("investment_rate")',
            ),
            (
                "Bars for some countries",
                "**Predict:** does the country with the highest investment rate also have the most capital for each unit of "
                "output?",
                'capital = pm.data("capital output")\ncapital.sort_values("investment_rate").tail(8).plot("investment_rate", "capital_output")',
            ),
            (
                "The highest and the lowest",
                "A table of the library is also a table of pandas, so all commands of pandas work.",
                'capital.sort_values("capital_output", ascending=False).head(5).table()',
            ),
            (
                "Where do the numbers come from?",
                "Name the source when you show the data to others.",
                'growth.attrs["source"]',
            ),
        ],
        [("name", 'the name of a table, such as `"growth"`. Without a name, you get the list of all tables.')],
        [
            "`.table()` shows the first 12 rows. `.table(every=1)` shows all.",
            "`.plot()` takes the names of the columns. `.columns` lists them.",
        ],
        'Choose another country in the line with `"South Korea"`, and look at its investment rate since 1950.',
    ),
    "table": Guide(
        "`pm.table()` makes a table of your own numbers, in the look of the library. The table of a model is something else: "
        "`pm.solow().table()`.",
        [
            (
                "A name and a number",
                "The curly brackets hold pairs: a name, and its number.",
                'pm.table({"Islandia": 0.4, "Mainland": 0.2}, title="Investment rate")',
            ),
            (
                "Columns",
                "Each name has a list of numbers in square brackets.",
                'pm.table({"year": [1, 2, 3], "output": [100, 103, 107]})',
            ),
            (
                "Rows with their own numbers",
                "The years 0 and 1 are the rows. Capital and output are the columns.",
                'pm.table({"capital": {0: 2.7, 1: 2.99}, "output": {0: 1.39, 1: 1.44}})',
            ),
            (
                "Fewer or more decimals",
                "`decimals` says how many places stand after the point.",
                'pm.table({"one third": 1 / 3, "two thirds": 2 / 3}, decimals=4)',
            ),
            (
                "Results of several models",
                "You can put numbers of different economies side by side.",
                'pm.table(\n    {\n        "s = 0.4": pm.solow()["y*"],\n        "s = 0.6": pm.solow(s=0.6)["y*"],\n    },\n'
                '    title="Output per person in the steady state",\n)',
            ),
        ],
        [
            ("numbers", "names with one number each, names with a list each, or a table of pandas"),
            ("title", "words above the table"),
            ("decimals", "how many places after the decimal point. Without it, the table chooses."),
        ],
        ["Every list needs the same length.", "`pm.save(table, \"table.tex\")` writes the table for LaTeX."],
        "Calculate y* on paper for three investment rates, and show your numbers in a table.",
    ),
    "save": Guide(
        "`pm.save()` writes a graph or a table into a file. A web page keeps the sliders, so you can share an interactive "
        "graph with somebody who has no Python.",
        [
            (
                "A web page with sliders",
                "The file appears in the folder of this notebook. In Colab, open the folder at the left side to download it.",
                'graph = pm.solow(k0=2.7).plot()\npm.save(graph, "solow.html")',
            ),
            (
                "A table as a web page",
                "The same works for a table.",
                'pm.save(pm.solow().table(), "steady-state.html")',
            ),
            (
                "A table for LaTeX",
                "This file fits into a paper or a printed book.",
                'file = pm.save(pm.solow().table(), "steady-state.tex")\nprint(file.read_text()[:300])',
            ),
        ],
        [
            ("graph or table", "what you want to save, such as `pm.solow().plot()`"),
            ("file", "the name of the file. Its ending says the kind: .html, .pdf, .svg, .png, or .tex"),
            ("height", "for a picture: the height in inches. Without it, 3.6"),
        ],
        [
            "A picture (.pdf, .svg, .png) needs Google Chrome and two more packages: `pip install \"pymacro102[print]\"`.",
            "A web page needs the internet once, to load the drawing library.",
        ],
        "Change the investment rate, and save the graph with the change as a web page. Do the steps still work in it?",
    ),
}
