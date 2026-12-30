from figures import Figure

CHOOSE = "In the book, you choose the country from a list. Here, you write its name"
FIGURES = [
    Figure("J.1", "pm.facts.international_reserves()", "reserves of four countries before they gave up their exchange rate, without and with gold"),
    Figure("J.3", "pm.facts.balance_of_payments()", "the balance of payments of Mexico in 1982"),
    Figure("J.5", "pm.facts.short_term_debt_and_reserves()", "short-term debt of nine countries one year before a crisis, in percent of reserves"),
    Figure("J.8", 'pm.facts.currency_value(["Japan", "Hong Kong", "Bolivia", "Ecuador"], measure="value", form="index", start=1990, scale="ratio")', "value of four currencies in dollars, under four regimes"),
    Figure("K.16", "pm.facts.currency_crises()", "Mexico before and after the crisis of 1982", differs=f"{CHOOSE}: `pm.facts.currency_crises(\"Chile\")` is the second country of this figure"),
    Figure("K.17", 'pm.facts.currency_crises("Mexico", year=1994)', "Mexico before and after the crisis of 1994"),
    Figure("K.18", 'pm.facts.currency_crises("Thailand")', "Thailand before and after the crisis of 1997", differs=f"{CHOOSE}: `\"South Korea\"`, `\"Indonesia\"`, `\"Malaysia\"`, or `\"Philippines\"`"),
    Figure("K.19", 'pm.facts.currency_crises("Argentina")', "Argentina from 1992 to 2006, before and after the crisis of 2001"),
    Figure("K.20", 'pm.facts.international_reserves("Bolivia", start=2011, trend=(2014, 2019))', "reserves of Bolivia, and two lines that show when they would end",
           differs="The book also has the exchange rate month by month: `pm.facts.currency_value(\"Bolivia\", measure=\"value\", start=\"2010-01\").plot()`"),
    Figure("K.21", 'pm.facts.currency_crises("Bolivia")', "Bolivia before the end of its fixed rate, one of ten crises", differs="In the book, you choose one of the ten crises. Here, `.table()` puts all ten beside each other"),
]  # fmt: skip
