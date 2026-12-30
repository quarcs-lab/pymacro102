"""The accounts between a country and the rest of the world, and the two regimes of the exchange rate: Appendix J.

E is the price of the home money in foreign money, as in Chapter 20. So a depreciation is a fall of E.
"""

from __future__ import annotations

import pandas as pd

from pymacro102._draw import Drawing
from pymacro102._facts import Usual, refuse
from pymacro102._live import Graph, calc, if_positive, level, pick, words
from pymacro102._look import ALONG, BLUE, GAP, GRAY, INK, QUIET, SHIFT, axis
from pymacro102._say import first_of, minus, tenth
from pymacro102._steps import Steps, both, change, differ, goes, moves, size
from pymacro102._words import show
from pymacro102.models._make import Book, bar
from pymacro102.models.diagram import AGAIN, Line, cross
from pymacro102.models.identities import Part, bridge, one_year, saving_over_the_years, signed
from pymacro102.models.identities import Told as Cause

DUST = 5e-4


def points(x: object) -> dict:
    """1 percentage point, 2 percentage points. The number is a size, so it has no sign."""
    return words(size(x), if_positive(calc("-", 1e-9, size(calc("-", size(x), 1))), " percentage point", " percentage points"))


def moved_by(what: str, x: object, unit: str = " percent", still: str = "stays the same") -> dict:
    """output rises by 4 percent, output falls by 2 percent, or output stays the same"""
    return first_of(
        (calc("-", x, DUST), words(f"{what} rises by ", tenth(x), unit)),
        (calc("-", minus(x), DUST), words(f"{what} falls by ", tenth(size(x)), unit)),
        otherwise=f"{what} {still}",
    )  # fmt: skip


# The balance of payments ---------------------------------------------------------------------------

ACCOUNTS = ("CA", "KA", "assets", "liabilities", "reserves")
LEDGER = {  # the eight transactions of Islandia, in millions of dollars: the amount, and its sign in each account
    "boats": ("boats sold abroad", 100, {"CA": 1, "assets": 1}, "Islandia sells more boats abroad", "Islandia sells fewer boats abroad"),
    "food": ("food imported on credit", 60, {"CA": -1, "liabilities": 1}, "Islandia imports more food, and pays later", "Islandia imports less food"),
    "tourist": ("a tourist pays by card", 20, {"CA": 1, "assets": 1}, "The tourist spends more", "The tourist spends less"),
    "interest": ("interest paid on foreign debt", 15, {"CA": -1, "assets": -1}, "Islandia pays more interest to other countries", "Islandia pays less interest to other countries"),
    "worker": ("a worker abroad sends money", 10, {"CA": 1, "assets": 1}, "The worker abroad sends more money", "The worker abroad sends less money"),
    "factory": ("a firm from Mainland buys a factory", 50, {"assets": 1, "liabilities": 1}, "The firm from Mainland pays more for the factory", "The firm from Mainland pays less for the factory"),
    "forgiven": ("Mainland forgives part of a loan", 5, {"KA": 1, "liabilities": -1}, "Mainland forgives a larger part of the loan", "Mainland forgives a smaller part of the loan"),
    "euros": ("the central bank buys euros", 40, {"assets": -1, "reserves": 1}, "The central bank buys more euros", "The central bank buys fewer euros"),
}  # fmt: skip
ONE_SIDE = "Both sides of the account change by the same amount, because each transaction has two entries."


def ledger_rows(entries: dict[str, dict[str, float]], counted: bool) -> list[str]:
    """The equations of the accounts. `counted` has only the first transactions, and `transactions` says how many."""
    names = list(entries)

    def added(account: str) -> str:
        said = ""
        for k, name in enumerate(names, 1):
            sign = entries[name].get(account, 0)
            if not sign:
                continue
            term = f"{'' if abs(sign) == 1 else show(abs(sign)) + ' '}{name}{f' done_{k}' if counted else ''}"
            said += (" − " if sign < 0 else " + " if said else "") + term
        if not said:  # an account that no transaction touches
            return f"0 {names[0]}"
        return said.strip().replace("− ", "−", 1) if said.startswith(" −") else said

    first = [f"done_{k} = min(1, max(0, transactions − {k - 1}))" for k in range(1, len(names) + 1)] if counted else []
    totals = [f"{i} = {added(i)}" for i in ACCOUNTS]
    return [*first, *totals, "private = assets − liabilities", "FA = private + reserves", "EO = FA − CA − KA"]


class BalanceOfPayments(Book):
    """The ledger of a country: every transaction with other countries has two entries, so the accounts always balance."""

    entries = {i: v[2] for i, v in LEDGER.items()}
    told = {i: v[0] for i, v in LEDGER.items()}
    causes = {i: v[3:] for i, v in LEDGER.items()}
    keywords = tuple(LEDGER)
    optional = {"transactions": 8.0}
    whole = ("transactions",)
    limits = {i: (0, None, "The amount of a transaction is zero or more. Its sign in each account follows from what it is.") for i in LEDGER} | {"transactions": (0, 8, "The ledger has eight transactions.")}
    example = "CA = boats − food + tourist − interest + worker"
    meaning = {i: f"{v[0]} (millions of dollars)" for i, v in LEDGER.items()} | {
        "transactions": "number of transactions that are recorded",
        "CA": "current account", "KA": "capital account", "assets": "rise of foreign assets, without reserves", "liabilities": "rise of foreign liabilities",
        "reserves": "rise of the reserves of the central bank", "private": "financial account without reserves", "FA": "financial account", "EO": "errors and omissions",
    }  # fmt: skip
    hidden = tuple(f"done_{k}" for k in range(1, 60))
    axes = (("boats", "CA"), ("euros", "reserves"), ("factory", "assets"))
    reach = {"boats": (0.0, 200.0), "food": (0.0, 150.0), "tourist": (0.0, 60.0), "interest": (0.0, 60.0), "worker": (0.0, 40.0), "factory": (0.0, 100.0), "forgiven": (0.0, 40.0), "euros": (0.0, 100.0), "transactions": (0.0, 8.0)}
    graphs = {"ledger": "_draw_ledger"}
    main = "FA"
    shape = "line"

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        return ledger_rows(cls.entries, "transactions" in letters)

    def _draw_ledger(self) -> Graph:
        """The two sides of the balance of payments, after the first transactions or after all of them: Figure J.2."""
        m = self._with({"transactions"})
        names = list(self.entries)
        parts = [
            Part("Current<br>account<br>CA", "CA", "0", BLUE, "the current account"),
            Part("Capital<br>account<br>KA", "KA", "CA", SHIFT, "the capital account"),
            Part("Sum<br>CA + KA", "CA + KA", "0", INK, "the sum of the current and the capital account"),
            Part("Assets<br>minus<br>liabilities", "private", "0", ALONG, "the financial account without reserves"),
            Part("Reserves", "reserves", "private", GAP, "the change of the reserves"),
            Part("Financial<br>account<br>FA", "FA", "0", INK, "the financial account"),
        ]
        causes = {"transactions": Cause("More transactions are recorded", "Fewer transactions are recorded", ["CA", "KA", "private", "reserves"], ONE_SIDE)}
        for i in names:
            touched = {"private" if a in ("assets", "liabilities") else a for a in self.entries[i]}
            same = i == "factory"
            causes[i] = Cause(*self.causes[i], [p.size for p in parts if p.size in touched], "Foreign assets and foreign liabilities rise by the same amount, so no account changes." if same else ONE_SIDE)

        def told(d: Drawing) -> object:
            ca, ka, fa, fx, gap = (d.now(i) for i in ("CA", "KA", "FA", "reserves", "EO"))
            if "transactions" in d.now_numbers:
                last = pick(d.now("max(0, transactions − 1)"), d.table("names", [self.told[i] for i in names]))
                begin = if_positive(d.now("transactions"), words("After ", d.now("transactions"), if_positive(calc("-", d.now("transactions"), 1.5), " transactions", " transaction"), " (the last one: ", last, "), "), "Before the first transaction, ")
            else:
                begin = ""
            closes = first_of(
                (calc("-", size(gap), DUST), words("The two sides differ by ", gap, ". This is the item called errors and omissions, so an entry is missing or wrong.")),
                (calc("-", size(fx), DUST), words("The two sides are equal. Of the financial account, ", fx, " are a change of the reserves of the central bank.")),
                otherwise="The two sides are equal.",
            )  # fmt: skip
            return words(begin, "CA + KA = ", ca, signed(ka), " = ", d.now("CA + KA"), ", and FA = ", fa, ". ", closes)

        return bridge(m, parts, causes, title="The balance of payments of ", still="Move the number of transactions from 1 to 8. Which account does each one change, and why do the two sides stay equal?", told=told, result=("FA", "the financial account"), axis_title="Millions of dollars" if type(self) is BalanceOfPayments else "In the unit of your ledger", equations=["FA", "EO"], apart=(2,))  # fmt: skip


def own_ledger(data: object) -> tuple[type[BalanceOfPayments], dict[str, float]]:
    """The ledger of a student: one row for each transaction, with the columns transaction, CA, KA, assets, liabilities, and reserves."""
    t = pd.DataFrame(data).copy()
    t.columns = [{"ca": "CA", "ka": "KA"}.get(str(c).strip().lower(), str(c).strip().lower()) for c in t.columns]
    if "transaction" not in t or not set(t.columns) & set(ACCOUNTS):
        raise ValueError(f"Your ledger needs the column transaction, with the name of each one, and the accounts that it changes: {', '.join(ACCOUNTS)}. It has: {', '.join(t.columns)}.")
    if unknown := [c for c in t.columns if c not in ("transaction", *ACCOUNTS)]:
        raise ValueError(f"The ledger does not know the column {unknown[0]!r}. Its accounts are {', '.join(ACCOUNTS)}.")
    if not 1 <= len(t) <= 20:
        raise ValueError(f"The graph has room for 1 to 20 transactions, and your ledger has {len(t)}.")
    entries, amounts, told = {}, {}, {}
    for k, row in enumerate(t.to_dict("records"), 1):
        try:
            values = {a: float(row.get(a, 0) or 0) for a in ACCOUNTS}
        except (TypeError, ValueError):
            raise ValueError(f"Row {k} of your ledger has something that is not a number.") from None
        values = {a: 0.0 if v != v else v for a, v in values.items()}
        amount = max(abs(v) for v in values.values())
        name = f"entry_{k}"
        entries[name] = {a: v / amount for a, v in values.items() if v} if amount else {"CA": 1.0}
        amounts[name], told[name] = amount, str(row["transaction"])
    n = len(entries)
    limits = {i: (0, None, "The amount of a transaction is zero or more. Its sign in each account stays as in your ledger.") for i in entries} | {"transactions": (0, n, f"Your ledger has {n} transactions.")}
    kind = type("OwnLedger", (BalanceOfPayments,), {
        "entries": entries, "told": told, "causes": {i: (f"More of this transaction: {told[i]}", f"Less of this transaction: {told[i]}") for i in entries}, "keywords": tuple(entries),
        "optional": {"transactions": float(n)}, "limits": limits, "reach": {"transactions": (0.0, float(n))}, "example": f"CA = {next(iter(entries))}",
        "meaning": {i: told[i] for i in entries} | {i: v for i, v in BalanceOfPayments.meaning.items() if i not in LEDGER},
        "axes": ((next(iter(entries)), "FA"),),
    })  # fmt: skip
    return kind, amounts


def balance_of_payments(
    boats: float = 100, food: float = 60, tourist: float = 20, interest: float = 15, worker: float = 10, factory: float = 50, forgiven: float = 5, euros: float = 40,
    transactions: int | None = None, name: str = "Islandia", data: object = None,
) -> BalanceOfPayments:  # fmt: skip
    """The balance of payments, Appendix J: every transaction with other countries has two entries, so CA + KA + EO = FA.

    pm.balance_of_payments().plot()                              the eight transactions of Islandia
    pm.balance_of_payments(transactions=1).plot()                only the first one. The slider adds the others
    pm.balance_of_payments().change(interest=60).plot()          more interest on foreign debt
    pm.balance_of_payments().table()                             every account

    With your own ledger, one row for each transaction:

    pm.balance_of_payments(data={"transaction": ["cars sold abroad", "oil bought abroad"], "CA": [80, -50], "assets": [80, -50]}).plot()

    The first eight numbers are amounts in millions of dollars. Each one has its fixed place and sign in the accounts:

    boats: boats sold abroad. The current account and foreign assets rise.
    food: food imported on credit. The current account falls, and foreign liabilities rise.
    tourist: a tourist from Mainland pays by card
    interest: interest paid on foreign debt
    worker: money that a worker abroad sends home
    factory: a firm from Mainland buys a factory. Foreign assets and foreign liabilities rise together.
    forgiven: Mainland forgives a part of a loan. This is the only entry in the capital account.
    euros: euros that the central bank buys. Other foreign assets fall, and the reserves rise.
    transactions: how many of them are recorded, in this order. Without it, all of them.
    name: the name of the economy
    data: your own ledger, with the column transaction, and the columns CA, KA, assets, liabilities, and reserves that you need.
        A positive number is a rise. When the two entries of a row do not agree, the difference is in EO, errors and omissions.

    The graph is "ledger". For the accounts of a real country, use pm.facts.balance_of_payments.
    """
    if data is not None:
        kind, amounts = own_ledger(data)
        return kind.make(name, **amounts, transactions=transactions)
    return BalanceOfPayments.make(name, boats=boats, food=food, tourist=tourist, interest=interest, worker=worker, factory=factory, forgiven=forgiven, euros=euros, transactions=transactions)


# The current account -------------------------------------------------------------------------------

BASE_RATE = 2.0


class CurrentAccount(Book):
    """Saving minus investment gives the current account, and the real exchange rate makes trade agree with it."""

    function = "current_account"
    keywords = ("deficit", "f", "R_w", "terms", "S_bar", "I_bar", "z", "c")
    example = "CA = S − I"
    positive = ("c",)
    meaning = {
        "deficit": "rise of the budget deficit (percent of GDP)",
        "f": "risk premium (percent)",
        "R_w": "real interest rate abroad (percent)",
        "terms": "gain or loss in the terms of trade (percent of GDP)",
        "S_bar": "national saving at a real interest rate of zero (percent of GDP)",
        "I_bar": "investment at a real interest rate of zero (percent of GDP)",
        "z": "current account at the real exchange rate of the base year (percent of GDP)",
        "c": "fall of the current account for each point of the real exchange rate",
        "R": "real interest rate at home (percent)",
        "S": "national saving (percent of GDP)",
        "I": "investment (percent of GDP)",
        "CA": "current account (percent of GDP)",
        "RER": "real exchange rate (base year = 100)",
    }
    shown = {"R_w": (r"\bar{R}^w", "R\u0304<sup>w</sup>"), "S_bar": bar("S"), "I_bar": bar("I"), "z": bar("z"), "c": bar("c")}
    rows = ["R = R_w + f", "S = S_bar + R − deficit", "I = I_bar − 1.5 R", "CA = S − I", "RER = 100 + (z + terms − CA) / c"]
    axes = (("deficit", "CA"), ("f", "CA"), ("R_w", "CA"), ("terms", "RER"), ("deficit", "RER"))
    reach = {"deficit": (-4.0, 6.0), "f": (0.0, 4.0), "R_w": (0.0, 6.0), "terms": (-4.0, 4.0), "S_bar": (5.0, 40.0), "I_bar": (10.0, 45.0), "z": (-6.0, 6.0), "c": (0.1, 1.0)}
    graphs = {"diagram": "_draw_diagram", "data": "_draw_data"}
    worlds = ("data",)
    real_letters = ("S_bar", "I_bar", "z")
    main = "CA"
    shape = "line"

    def _draw_data(self, country: str | None = None) -> Graph:
        """Saving, investment, and the current account of a real country over the years."""
        real = self.true and self.true.real
        if real and real.country in real.mine and country in (None, real.country):
            missing = [c for c in ("national_saving", "total_investment", "current_account", "budget_balance") if c not in real.own]
            if missing:
                raise ValueError(f"The graph \"data\" also needs {' and '.join(missing)} in your table, in percent of GDP.")
        return saving_over_the_years(country or (real.country if real else "United States"), real)

    def _draw_diagram(self) -> Graph:
        """Saving and investment on the left, and the real exchange rate on the right: Figure J.4."""
        d = Drawing(self)
        d.brief = True
        top = level(6, calc("*", calc("most", d.now("R"), d.start("R")), 1.2))
        ends_ = [f(i, at={"R_w": r, "f": 0}) for f in (d.now, d.start) for i in ("S", "I") for r in (0, top)]
        left, right = calc("-", calc("min", ends_), 1), calc("+", calc("max", ends_), 1)
        lines = (("S_bar + R − deficit", BLUE, "saving", 0.93, 1), ("I_bar − 1.5 R", INK, "investment", 0.13, 1))
        for source, color, name, place, side in lines:
            pair = d.pair("", source, source, "R", (0, top), calc("-", right, left), color, name, f"{name}: %{{x:.3~g}} percent of GDP<br>real interest rate: %{{y:.3~g}} percent", turned=True, pivot=d.now("R"), rides=False)
            d.beside(pair, calc("*", top, place), side=side)
        gap = [d.now("S"), d.now("I")]
        d.old([left, right], [d.start("R")] * 2, [d.now("R")] * 2, GRAY)
        d.line([left, right], [d.now("R")] * 2, GRAY, "the interest rate that the world asks: %{y:.3~g} percent", width=1.6)
        d.line(gap, [d.now("R")] * 2, GAP, "the current account", width=7)
        d.dot(gap[0], d.now("R"), color=BLUE, hover=words("saving: ", gap[0], " percent of GDP"))
        d.dot(gap[1], d.now("R"), color=INK, hover=words("investment: ", gap[1], " percent of GDP"))
        d.layout["xaxis"] = axis("Percent of GDP", range=[left, right], zeroline=False)
        d.layout["yaxis"] = axis("Real interest rate, R (percent)", range=[0, top])

        cause = {
            "deficit": ("The government borrows more, so national saving is lower", "The government borrows less, so national saving is higher"),
            "f": ("Foreign lenders ask for a larger risk premium, so people save more and firms invest less", "Foreign lenders ask for a smaller risk premium, so people save less and firms invest more"),
            "R_w": ("The interest rate abroad is higher, so people save more and firms invest less", "The interest rate abroad is lower, so people save less and firms invest more"),
            "S_bar": ("The country saves more at every interest rate", "The country saves less at every interest rate"),
            "I_bar": ("Firms invest more at every interest rate", "Firms invest less at every interest rate"),
        }  # fmt: skip
        flow = Line("S − I", "S − I", BLUE, cause, ("Saving minus investment is the same, so the current account cannot change. The currency becomes stronger in real terms, until exports fall and imports rise by enough.", "Saving minus investment is the same, so the current account cannot change. The currency becomes weaker in real terms, until exports rise and imports fall by enough."), turned=True, tag=0.07, word="line of saving minus investment")
        trade = Line(
            "trade", "100 + (z + terms − CA) / c", INK, {
                "terms": ("The prices of exports rise compared with the prices of imports, so the country earns more at every real exchange rate", "The prices of exports fall compared with the prices of imports, so the country earns less at every real exchange rate"),
                "z": ("The country sells more abroad at every real exchange rate", "The country sells less abroad at every real exchange rate"),
                "c": ("Trade reacts more strongly to prices", "Trade reacts less strongly to prices"),
            },
            ("Goods of this country become more expensive compared with foreign goods. Exports fall, and imports rise.", "Goods of this country become cheaper compared with foreign goods. Exports rise, and imports fall."),
            word="trade line", tag=0.95, pivot="z + terms",
        )  # fmt: skip
        most = calc("most", *(calc("most", size(f("CA")), size(f("z + terms"))) for f in (d.now, d.start)))
        side = level(8, calc("*", most, 1.3))
        far = calc("most", *(size(calc("-", f("RER"), 100)) for f in (d.now, d.start)))
        up = level(40, calc("*", far, 1.25))
        cross(
            d, "CA", "RER", [trade, flow], ((minus(side), side), (calc("-", 100, up), calc("+", 100, up))), ("the current account", "the real exchange rate"), (" percent of GDP", ""), panel="2",
            titles=("Current account (percent of GDP)", "Real exchange rate, RER"), guides=False,
        )  # fmt: skip
        d.two_panels()
        ca, rer = d.now("CA"), d.now("RER")
        lends = first_of(
            (calc("-", minus(ca), DUST), words("The country invests ", tenth(size(ca)), " percent of GDP more than it saves, so it borrows this amount from other countries.")),
            (calc("-", ca, DUST), words("The country saves ", tenth(ca), " percent of GDP more than it invests, so it lends this amount to other countries.")),
            otherwise="The country saves exactly what it invests.",
        )  # fmt: skip
        gap_ = calc("-", rer, 100)
        agrees = first_of(
            (calc("-", gap_, 0.05), words(" Trade agrees with this only after a real appreciation: the real exchange rate is ", tenth(gap_), " percent above the base year.")),
            (calc("-", minus(gap_), 0.05), words(" Trade agrees with this only after a real depreciation: the real exchange rate is ", tenth(size(gap_)), " percent below the base year.")),
            otherwise=" Trade agrees with this at the real exchange rate of the base year.",
        )  # fmt: skip
        first = words("Saving is ", tenth(d.now("S")), " percent of GDP and investment ", tenth(d.now("I")), " percent. ", lends, agrees)
        letters = [i for i in self.keywords if i in d.now_numbers]
        still = "The government cuts taxes: move deficit to 3. What happens to the current account, and to the real exchange rate?"
        return d.finish(words("Saving, investment, and the real exchange rate of ", d.place()), d.story([d.outcome("CA"), d.outcome("RER")], letters, still, [], first), d.sliders(letters), [*d.equation("CA"), *d.equation("RER")])  # fmt: skip


def current_account(
    deficit: float = 0, f: float = 0, R_w: float = 2, terms: float = 0, S_bar: float = Usual(20), I_bar: float = Usual(26), z: float = Usual(-1), c: float = 0.25,
    name: str | None = None, country: str | None = None, year: int | None = None, data: object = None,
) -> CurrentAccount:  # fmt: skip
    """The current account and the real exchange rate, Appendix J: CA = S − I, and the real exchange rate that makes trade agree with it.

    pm.current_account().plot()                        saving, investment, and the real exchange rate
    pm.current_account().change(deficit=3).plot()      a tax cut: the current account falls, and the currency becomes stronger in real terms
    pm.current_account().change(f=2).plot()            foreign lenders ask for a risk premium
    pm.current_account().change(terms=-2).plot()       the prices of exports fall

    With true data:

    bolivia = pm.current_account(country="Bolivia")    saving, investment, and the current account of the last year with data
    bolivia.change(deficit=3).plot()                   the same tax cut in this country
    bolivia.plot("data")                               saving, investment, and the current account over the years
    bolivia.sources()                                  where each number comes from

    All numbers are in percent of GDP or in percent: 3 is 3 percent.

    deficit: a rise of the budget deficit. It lowers national saving by the same amount. A negative number is a smaller deficit.
    f: risk premium that foreign lenders ask from this country, in points
    R_w: real interest rate abroad
    terms: a gain (+) or a loss (−) in the terms of trade that lasts, such as −2 when the prices of exports fall
    S_bar: national saving when the real interest rate is zero. Saving is S = S_bar + R − deficit.
    I_bar: investment when the real interest rate is zero. Investment is I = I_bar − 1.5 R.
    z: the current account at the real exchange rate of the base year, which is 100
    c: the fall of the current account for each point of the real exchange rate
    name: the name of the economy
    country: a real country, such as "Japan" or "JPN". Then the data set S_bar, I_bar, and z, so that the model starts at the investment and
        the current account of the year, with a real exchange rate of 100. The reactions to the interest rate and c stay the ones of the book.
    year: the year of the data, such as 2010. Without it, the last year with data.
    data: your own table, with the columns year, total_investment, and current_account (percent of GDP), and also national_saving and budget_balance
        for the graph "data"

    A rise of RER is a real appreciation: the goods of the country become more expensive compared with foreign goods.
    The graphs are "diagram" and "data".
    """
    if country is not None or data is not None or year is not None:
        refuse(country, data, S_bar=S_bar, I_bar=I_bar, z=z)
        real, year = one_year(country, year, data, "total_investment", "current_account")
        real.need("total_investment", "current_account")
        invested, account = (round(float(real.rows[i].iloc[0]), 2) for i in ("total_investment", "current_account"))
        rate = R_w + f
        said = show(rate)
        facts = {
            "S_bar": real.fact(round(invested + account - rate, 6), f"investment plus the current account of {year}, minus the interest rate of {said} percent, so that saving starts at the number of the data", [year], "total_investment", "current_account"),
            "I_bar": real.fact(round(invested + 1.5 * rate, 6), f"investment of {year} plus 1.5 times the interest rate of {said} percent, so that investment starts at the number of the data", [year], "total_investment"),
            "z": real.fact(account, f"the current account of {year}", [year], "current_account"),
        }  # fmt: skip
        made = CurrentAccount.make(name or real.country, deficit=deficit, f=f, R_w=R_w, terms=terms, **facts, c=c)
        return real.tell(made, facts, "National saving is investment plus the current account, so the model starts at the current account of the data. The reactions to the interest rate and to the real exchange rate are not estimated for this country: they are the numbers of the book, or yours.")
    return CurrentAccount.make(name or "Islandia", deficit=deficit, f=f, R_w=R_w, terms=terms, S_bar=S_bar, I_bar=I_bar, z=z, c=c)


# A run on short-term debt --------------------------------------------------------------------------

RENEW, LEAVE, LEFT = 1.06, 1.0, 0.10  # what a lender gets back for each dollar: with a renewed loan, without it, and in a default


class DebtRun(Book):
    """Short-term foreign debt compared with the foreign money at hand: the share that lenders must renew, and when a run is possible."""

    function = "debt_run"
    keywords = ("FX", "STD", "CA")
    example = "x_min = max(0, 1 − (FX + CA) / STD)"
    positive = ("STD",)
    limits = {"FX": (0, None, "Reserves are zero or more.")}
    meaning = {
        "FX": "reserves in foreign money (billions)",
        "STD": "short-term foreign debt (billions)",
        "CA": "current account (billions)",
        "cover": "foreign money at hand for each unit of short-term debt",
        "x_min": "share of the short-term debt that lenders must renew",
        "missing": "foreign money that is missing when no lender renews (billions)",
    }
    shown = {"x_min": (r"x_{\min}", "x<sub>min</sub>"), "cover": (r"\text{cover}", "cover"), "missing": (r"\text{missing}", "missing")}
    rows = ["cover = (FX + CA) / STD", "x_min = max(0, 1 − (FX + CA) / STD)", "missing = max(0, STD − FX − CA)"]
    axis_names = {"x_min": "Share that lenders must renew"}
    axes = (("FX", "x_min"), ("CA", "x_min"), ("STD", "x_min"), ("FX", "cover"))
    reach = {"FX": (0.0, 60.0), "STD": (5.0, 60.0), "CA": (-10.0, 10.0)}
    graphs = {"renewal": "_draw_renewal", "run": "_draw_run"}
    real_letters = keywords
    main = "x_min"

    def _state(self, d: Drawing) -> object:
        """Is a run possible with these numbers? The words of equation (15) of Appendix K."""
        cover = d.now("cover")
        return first_of(
            (calc("+", calc("-", cover, 1), 1e-9), "All of the debt is covered, so no lender has a reason to leave first, and a run cannot start."),
            (calc("-", cover, LEFT), "Two outcomes are possible. If the others renew, a lender earns more by renewing too. If the others leave, it loses less by leaving too."),
            otherwise="Almost nothing is left for anybody, so the example of the book has no meaning here.",
        )  # fmt: skip

    def _draw_renewal(self) -> Graph:
        """The share of the debt that must be renewed, for every amount of reserves: equation (5) of Appendix J."""
        d = Drawing(self)
        x = d.now("x_min")
        needs = first_of(
            (calc("-", x, 1 + 1e-9), "Even full renewal is not enough, so the country needs new loans. "),
            (calc("-", x, DUST), words("Lenders must renew at least ", tenth(calc("*", x, 100)), " percent of the debt. ")),
            otherwise="The country can pay all of the debt without a new loan. ",
        )  # fmt: skip
        first = words("The country has ", d.now("FX + CA"), " billion in foreign money at hand, and ", d.now("STD"), " billion of its debt is due within a year. ", needs, self._state(d))
        right = level(max(40.0, 1.5 * d.start_values("STD")), calc("*", calc("most", d.now("FX"), d.now("STD − CA")), 1.15))
        high = level(1.1, calc("*", d.now("x_min", at={"FX": 0}), 1.08))
        return d.curve(
            "FX", "x_min", ends=(0, right), height=[0, high], title=words("The debt that lenders must renew in ", d.place()), first=first, still="Move FX to the point where no renewal is needed. How large are the reserves there?",
            reasons={
                "said": "the share that lenders must renew",
                "FX": ("The central bank has more reserves", "The central bank has fewer reserves", "More of the debt can be paid without the lenders.", "Less of the debt can be paid without the lenders."),
                "STD": ("More debt is due within a year", "Less debt is due within a year", "The same reserves cover a smaller part of the debt.", "The same reserves cover a larger part of the debt."),
                "CA": ("The current account brings in more foreign money", "The current account brings in less foreign money, or it takes some away", "This money can pay a part of the debt.", "The reserves have to pay for the current account too."),
            },
        )  # fmt: skip

    def _draw_run(self) -> Graph:
        """What a lender gets when all other lenders leave: equation (15) of Appendix K, and its game."""
        d = Drawing(self)
        cover, was = (calc("most", 0, f("cover")) for f in (d.now, d.start))
        right = level(1.5, calc("*", calc("most", cover, was), 1.1))
        d.line([0, 1, right], [0, LEAVE, LEAVE], BLUE, "the others leave, and you leave too<br>cover: %{x:.3~g}<br>you get %{y:.3~g}")
        d.line([0, 1, 1, right], [LEFT, LEFT, RENEW, RENEW], INK, "the others leave, and you renew<br>cover: %{x:.3~g}<br>you get %{y:.3~g}")
        d.note(0.5, LEFT, "you renew", INK, yanchor="bottom", yshift=3)
        d.note(0.45, 0.45, "you leave", BLUE, xanchor="right", xshift=-8)
        for at in (LEFT, 1):
            d.line([at, at], [0, 1.25], GRAY, "", width=1.2, dash="dot")
        for x, y, text in ((calc("/", 1 + LEFT, 2), 1.18, "a run is possible"), (calc("/", calc("+", right, 1), 2), 1.18, "no run")):
            d.note(x, y, text, GAP)

        def leave(c: object) -> object:
            return calc("least", c, LEAVE)

        def renew(c: object) -> object:
            return if_positive(calc("+", calc("-", c, 1), 1e-9), RENEW, LEFT)

        for of, color, word in ((leave, BLUE, "you leave"), (renew, INK, "you renew")):
            d.old_dot(was, of(was), (cover, of(cover)), color)
            d.dot(cover, of(cover), color=color, hover=words(f"<b>{word}</b>, and the others leave<br>cover: ", cover, "<br>you get ", of(cover)))
        d.layout["xaxis"] = axis("Cover: foreign money for each unit of short-term debt", range=[0, right])
        d.layout["yaxis"] = axis("What a lender gets back, for each unit lent", range=[0, 1.25])
        d.layout["margin"] |= {"r": 24}
        first = words("The cover is ", d.now("cover"), ". If all other lenders leave, you get ", leave(cover), " when you leave too, and ", renew(cover), " when you renew. If the others renew, you get 1.06 when you renew, and 1 when you leave. ", self._state(d))
        s = Steps(d, ())
        s.start("Start", words("The cover is ", d.start("cover"), "."))
        letters = [i for i in self.keywords if i in d.now_numbers]
        cause = {"FX": ("The central bank has more reserves", "The central bank has fewer reserves"), "STD": ("More debt is due within a year", "Less debt is due within a year"), "CA": ("The current account brings in more foreign money", "The current account brings in less foreign money, or it takes some away")}
        for i in letters:
            s.round([i])
            s.step("plain", "The cover", words(moves(d, i, words(cause[i][0], ": ", change(d, i), ". "), words(cause[i][1], ": ", change(d, i), ". ")), goes("The cover", d.start("cover"), d.now("cover")), "."), again=AGAIN)
            s.step("end", "The choice of a lender", self._state(d))
        s.finish()
        return d.finish(words("Can a run start in ", d.place(), "?"), d.story([d.outcome("cover", name="cover")], letters, "Move FX up until a run cannot start any more. Where is this point?", [], first), d.sliders(letters), [*d.equation("cover"), *d.equation("x_min")])  # fmt: skip


def debt_run(
    FX: float = Usual(15), STD: float = Usual(30), CA: float = Usual(0), name: str | None = None, country: str | None = None, year: int | None = None, gold: bool = False,
) -> DebtRun:  # fmt: skip
    """A run on short-term foreign debt, Appendices J and K: the share that lenders must renew, x_min = max(0, 1 − (FX + CA) / STD).

    pm.debt_run().plot()                         the share that lenders must renew, for every amount of reserves
    pm.debt_run().change(CA=-3).plot()           a deficit in the current account
    pm.debt_run().plot("run")                    what one lender gets when all others leave
    pm.debt_run(FX=35).table()                   reserves that cover all of the debt

    With true data:

    thailand = pm.debt_run(country="Thailand", year=1996)         the year before a crisis
    thailand.plot("run")                                         was a run possible?
    pm.debt_run(country="Bolivia", year=1981, gold=True)          with the gold of the central bank
    thailand.sources()                                           where each number comes from

    All three numbers have the same unit, such as billions of euros.

    FX: reserves of the central bank in foreign money
    STD: short-term foreign debt, which is due within a year
    CA: current account of the year. A deficit is negative, and it needs foreign money too.
    name: the name of the economy
    country: a real country, such as "Bolivia" or "BOL". Then the data set all three numbers, in billions of US dollars, at the end of the year.
    year: the year of the data, such as 1996. Without it, the last year with data.
    gold: True adds the gold of the central bank to the reserves, at its market price. Gold must be sold before it can pay a debt.

    A run is possible when the cover, (FX + CA) / STD, is above 0.1 and below 1. The graphs are "renewal" and "run". For many countries at
    once, use pm.facts.short_term_debt_and_reserves.
    """
    if country is not None or year is not None:
        from pymacro102.models.externaldata import debt_numbers

        refuse(country, None, FX=FX, STD=STD, CA=CA)
        return debt_numbers(DebtRun, country, year, gold, name)
    if gold:
        raise ValueError("gold=True adds the gold of a real central bank, so it needs a country too, such as country=\"Bolivia\".")
    return DebtRun.make(name or "Islandia", FX=FX, STD=STD, CA=CA)


# The market for a currency -------------------------------------------------------------------------


class CurrencyMarket(Book):
    """Demand and supply of the home currency: with a flexible rate its price falls, and with a fixed rate the reserves do."""

    keywords = ("fall", "E_fix", "FX")
    example = "E_float = E_fix − fall / 200"
    positive = ("E_fix",)
    limits = {"FX": (0, None, "Reserves are zero or more."), "fall": (-40, 45, "Demand is 50 million dollars a day before the change, so the fall has to be between −40 and 45.")}
    meaning = {
        "fall": "fall in the demand for dollars (millions a day)",
        "E_fix": "fixed exchange rate, euros for one dollar",
        "FX": "reserves of the central bank (millions of euros)",
        "E_float": "flexible exchange rate, euros for one dollar",
        "traded": "dollars traded with a flexible rate (millions a day)",
        "bought": "dollars that the central bank buys with a fixed rate (millions a day)",
        "lost": "euros that the central bank pays (millions a day)",
        "days": "time until the reserves are gone (days)",
    }
    shown = {"E_fix": (r"E_{\text{fix}}", "E<sub>fix</sub>"), "E_float": (r"E_{\text{float}}", "E<sub>float</sub>"), "fall": (r"\text{fall}", "fall")}
    rows = ["E_float = E_fix − fall / 200", "traded = 50 − fall / 2", "bought = fall", "lost = E_fix bought", "days = FX / max(0, lost)"]
    axes = (("fall", "E_float"), ("fall", "lost"), ("fall", "days"), ("FX", "days"))
    reach = {"fall": (0.0, 40.0), "E_fix": (0.5, 1.5), "FX": (0.0, 5000.0)}
    graphs = {"market": "_draw_market", "reserves": "_draw_reserves"}
    main = "E_float"
    shape = "line"

    def _sentence_of_bank(self, d: Drawing) -> object:
        lost, days = d.now("lost"), d.now("days")
        return first_of(
            (calc("-", lost, DUST), words("With a fixed rate of ", d.now("E_fix"), ", the central bank has to buy ", d.now("bought"), " million dollars a day and pays ", lost, " million euros for them. ", if_positive(calc("-", d.now("FX"), DUST), words("Its reserves of ", d.now("FX"), " million euros last ", tenth(days), " days."), "It has no reserves, so the fixed rate ends today."))),
            (calc("-", minus(lost), DUST), words("With a fixed rate of ", d.now("E_fix"), ", the central bank sells ", size(d.now("bought")), " million dollars a day and receives ", size(lost), " million euros for them, so its reserves grow.")),
            otherwise=words("With a fixed rate of ", d.now("E_fix"), ", the central bank has nothing to buy, and its reserves stay the same."),
        )  # fmt: skip

    def _draw_market(self) -> Graph:
        """Demand and supply of dollars, with a flexible and with a fixed rate: Figure J.6."""
        d = Drawing(self)
        fix = d.now("E_fix")
        want = Line(
            "demand", "E_fix + (50 − fall − Q) / 100", BLUE, {"fall": ("People and firms want fewer dollars at every exchange rate", "People and firms want more dollars at every exchange rate")},
            ("A dollar is more expensive, so foreigners want fewer dollars.", "A dollar is cheaper, so foreigners want more dollars."), gap=lambda q: if_positive(calc("-", 50, q), words("At the old rate, ", calc("-", 50, q), " million more dollars are offered than wanted each day. The rate cannot stay, unless the central bank buys them."), "At the old rate, more dollars are wanted than offered."),
        )  # fmt: skip
        offer = Line("supply", "E_fix + (Q − 50) / 100", INK, {"E_fix": ("The two lines are drawn around another fixed rate", "The two lines are drawn around another fixed rate")}, ("A dollar is more expensive, so its owners offer more dollars.", "A dollar is cheaper, so its owners offer fewer dollars."), falls=False)
        side = level(0.25, calc("*", size(calc("-", d.now("E_float"), fix)), 1.3))
        low, high = calc("-", fix, side), calc("+", fix, side)
        cross(
            d, "traded", "E_float", [want, offer], ((0, 100), (low, high)), ("the number of dollars traded a day, in millions,", "the exchange rate"), on=("Q", "E"), point="flexible rate", labels=True,
            titles=("Dollars a day (millions)", "Exchange rate, E (euros for one dollar)"), steps="fall" in d.now_numbers,
        )  # fmt: skip
        with d.part("guides"):
            d.line([0, 100], [fix, fix], GRAY, "fixed rate: %{y:.3~g} euros for one dollar", width=1.4, dash="dot")
            d.note(100, fix, "fixed rate", QUIET, xanchor="right", yanchor="bottom", yshift=2)
            d.line([d.now("50 − fall"), 50], [fix, fix], ALONG, "bought by the central bank", width=7)
            d.note(d.now("50 − fall / 2"), fix, if_positive(calc("-", d.now("fall"), 4), "bought by the bank", ""), ALONG, yanchor="bottom", yshift=5)
        letters = [i for i in self.keywords if i in d.now_numbers]
        first = words("With a flexible rate, one dollar costs ", d.now("E_float"), " euros. ", self._sentence_of_bank(d))
        return d.finish(words("The market for the dollar of ", d.place()), d.story([], letters, "Move fall to zero, and then up again. What changes with a flexible rate, and what changes with a fixed one?", [], first), d.sliders(letters), [*d.equation("E_float"), *d.equation("lost"), *d.equation("days", never="∞")])  # fmt: skip

    def _draw_reserves(self) -> Graph:
        """The reserves of the central bank, day by day, while it defends the fixed rate."""
        d = Drawing(self)
        letters = [i for i in self.keywords if i in d.now_numbers]
        d.shift = letters
        days = level(150, calc("*", first_of((calc("-", d.now("lost"), DUST), calc("least", d.now("days"), 1000)), otherwise=100), 1.2))
        new, old = d.sweep("t", 0, days, "max(0, FX − lost t)", even=True), d.sweep("t", 0, days, "max(0, FX − lost t)", even=True, start=True)
        x = d.sweep("t", 0, days, "t", even=True)
        hover = "after %{x:.0f} days<br>reserves: %{y:,.0f} million euros"
        of = d.old(x, old, new, BLUE, hover)
        d.line(x, new, BLUE, hover)
        d.ends(days, calc("last", new), calc("last", old), of)
        d.layout["xaxis"] = axis("Days", range=[0, days])
        d.layout["yaxis"] = axis("Reserves (millions of euros)", range=d.range([old], [new, old]))
        cause = {"fall": ("People and firms want fewer dollars", "People and firms want more dollars"), "E_fix": ("Each dollar costs the central bank more euros", "Each dollar costs the central bank fewer euros"), "FX": ("The central bank starts with more reserves", "The central bank starts with fewer reserves")}
        s = Steps(d, ())
        s.start("Start", words("The central bank pays ", d.start("lost"), " million euros a day."))
        for i in letters:
            s.round([i])
            s.step("plain", "One day", words(moves(d, i, words(cause[i][0], ": ", change(d, i), ". "), words(cause[i][1], ": ", change(d, i), ". ")), goes("The loss of euros in one day", d.start("lost"), d.now("lost"), " million"), "."), again=AGAIN)
            s.step("end", "The end of the reserves", self._sentence_of_bank(d))
        s.finish()
        return d.finish(words("How long the reserves of ", d.place(), " last"), d.story([], letters, "Double the reserves. How many more days does the fixed rate last?", [], self._sentence_of_bank(d)), d.sliders(letters), [*d.equation("lost"), *d.equation("days", never="∞")])  # fmt: skip


def currency_market(fall: float = 20, E_fix: float = 0.92, FX: float = 1840, name: str = "Islandia") -> CurrencyMarket:
    """The market for the home currency, Appendix J: after a fall in demand, the exchange rate falls, or the reserves do.

    pm.currency_market().plot()                  demand and supply of dollars after a fall in demand
    pm.currency_market(fall=0).change(fall=20).plot(steps=True)    the same fall, step by step
    pm.currency_market().plot("reserves")        the reserves, day by day, while the central bank defends the rate
    pm.currency_market().change(FX=3680).table()  more reserves: more days, and the same loss each day

    In Islandia, the dollar is the home money and the euro is the foreign money. Demand is 50 − fall − 100 (E − E_fix) million dollars a day,
    and supply is 50 + 100 (E − E_fix).

    fall: the fall in the demand for dollars, in millions a day. A negative number is a rise.
    E_fix: the fixed exchange rate, in euros for one dollar. Before the fall, it is also the rate of the market.
    FX: reserves of the central bank, in millions of euros
    name: the name of the economy

    The graphs are "market" and "reserves". The numbers are examples: no data show the demand of a real market at rates that nobody has seen.
    For the exchange rates and the reserves of real countries, use pm.facts.currency_value and pm.facts.international_reserves.
    """
    return CurrencyMarket.make(name, fall=fall, E_fix=E_fix, FX=FX)


# Reserves and domestic credit ----------------------------------------------------------------------


class ReservesAndCredit(Book):
    """The balance sheet of a central bank with a fixed rate: when its credit grows faster than money, its reserves fall."""

    keywords = ("M", "DC", "g_DC", "g_M")
    also = {"M0": "M", "DC0": "DC"}
    example = "FX = M − DC"
    positive = ("M", "DC")
    limits = {
        "g_DC": (-0.5, 1, "It is a growth rate as a fraction, so 15 percent is g_DC=0.15."),
        "g_M": (-0.5, 1, "It is a growth rate as a fraction, so 3 percent is g_M=0.03."),
    }
    meaning = {
        "M": "money, which is what people want to hold",
        "DC": "domestic credit of the central bank",
        "g_DC": "growth rate of domestic credit",
        "g_M": "growth rate of the money that people want to hold",
        "FX": "reserves, in home money",
        "ΔM": "new money in one year",
        "ΔDC": "new domestic credit in one year",
        "years_left": "time until the reserves are gone (years)",
    }
    shown = {"g_DC": ("g_{DC}", "g<sub>DC</sub>"), "g_M": ("g_M", "g<sub>M</sub>"), "years_left": (r"\text{years left}", "years left")}
    starts = {"M": ("M_0", "M<sub>0</sub>"), "DC": ("DC_0", "DC<sub>0</sub>")}
    rows = ["FX = max(0, M − DC)", "ΔM = (exp(g_M) − 1) M", "ΔDC = (exp(g_DC) − 1) DC", "years_left = ln(max(1, M / DC)) / max(0, g_DC − g_M)"]
    axis_names = {"years_left": "Years until the reserves are gone"}
    axes = (("g_DC", "years_left"), ("DC", "FX"), ("g_M", "years_left"), ("M", "FX"))
    reach = {"M": (50.0, 200.0), "DC": (10.0, 100.0), "g_DC": (0.0, 0.4), "g_M": (0.0, 0.15)}
    graphs = {"balance sheet": "_draw_sheet", "path": "_draw_path", "years left": "_draw_left"}
    years = 10
    when = 5
    main = "FX"
    columns = ("FX",)

    def _read(self, text: str) -> None:
        super()._read(text)
        if self._values.get("DC", 0) > self._values.get("M", 1) * (1 + 1e-9):
            raise ValueError(f"Domestic credit ({show(self._values['DC'])}) is larger than money ({show(self._values['M'])}), so the central bank would have no reserves at the start. Choose a smaller DC.")

    def _shown(self, models: list) -> tuple[list, str]:
        never = any(m._values.get("years_left") != m._values.get("years_left") for m in models)
        return models, "Credit does not grow faster than money, so the reserves never end, and years_left is empty." if never else ""

    def _ends_when(self, d: Drawing) -> object:
        """The sentence about the end of the reserves."""
        faster = calc("-", d.now("g_DC"), d.now("g_M"))
        return first_of(
            (calc("-", faster, 1e-9), words("Credit grows faster than money, so the central bank loses reserves every year. They are gone after ", tenth(d.now("years_left")), " years, and the fixed rate cannot last longer than that.")),
            (calc("-", minus(faster), 1e-9), "Money grows faster than credit, so the central bank gains reserves, and the fixed rate can last."),
            otherwise="Credit and money grow at the same rate, so the reserves do not run out.",
        )  # fmt: skip

    def _letters_of(self, d: Drawing) -> list[str]:
        return [i for i in self.keywords if i in d.now_numbers]

    WHY = {
        "M": ("People want to hold more money", "People want to hold less money", "With the same credit, the rest of the money is backed by reserves."),
        "DC": ("The central bank has given more credit at home", "The central bank has given less credit at home", "With the same money, more credit means fewer reserves."),
        "g_DC": ("The central bank gives new credit faster", "The central bank gives new credit more slowly", "People do not want to hold the new money. They bring it to the central bank and ask for foreign money, so each unit of new credit takes away one unit of reserves."),
        "g_M": ("People want to hold more money every year", "The demand for money grows more slowly", "The central bank can give this much new credit without a loss of reserves."),
    }  # fmt: skip

    def _draw_sheet(self) -> Graph:
        """Domestic credit and reserves, one bar for each year: Figure J.7."""
        d, n = Drawing(self), self.years
        letters, t = self._letters_of(d), list(range(n + 1))
        d.timed, d.shift = True, letters
        credit, was_credit = d.years(n, "min(DC, M)"), d.years(n, "min(DC, M)", start=True)
        reserves, was = d.years(n, "FX"), d.years(n, "FX", start=True)
        d.data.append({"type": "bar", "x": t, "y": credit, "width": 0.66, "marker": {"color": GRAY, "opacity": 0.55}, "hovertemplate": "year %{x}<br>domestic credit: %{y:.3~g}<extra></extra>"})
        d.data.append({"type": "bar", "x": t, "y": reserves, "base": credit, "width": 0.66, "marker": {"color": SHIFT, "opacity": 0.88}, "hovertemplate": "year %{x}<br>reserves: %{customdata:.3~g}<extra></extra>", "customdata": reserves})
        d.frame(t, was, reserves, base=was_credit, now_base=credit, width=0.8)
        d.layout["barmode"] = "overlay"
        top = level(1.15 * max(d.value_of(d.years(n, "M", start=True))), calc("*", calc("max", d.years(n, "M")), 1.1))
        d.layout["xaxis"] = axis("Year", range=[-0.6, n + 0.6], zeroline=False, showgrid=False, dtick=1)
        d.layout["yaxis"] = axis("Assets of the central bank", range=[0, top])
        d.layout["margin"] |= {"r": 24}
        s = Steps(d, ())
        s.start("Start", words("In year 0, credit is ", d.start("DC"), " and reserves are ", d.start("FX"), ". Together they are the money of ", d.start("M"), "."))
        for i in letters:
            s.round([i])
            up, down, lesson = self.WHY[i]
            s.step("plain", "One year", words(moves(d, i, words(up, ": ", change(d, i), ". "), words(down, ": ", change(d, i), ". ")), lesson), again=AGAIN)
            s.step("end", "The end of the reserves", self._ends_when(d))
        s.finish()
        first = words("Money is ", d.now("M"), ". Of this, ", d.now("DC"), " is credit that the central bank gave at home, and ", d.now("FX"), " is backed by reserves. ", self._ends_when(d))
        made = d.finish(words("Credit and reserves of the central bank of ", d.place()), d.story([], letters, "Move g_DC to zero. How long do the reserves last now?", [], first), d.sliders(letters), [*d.equation("FX"), *d.equation("years_left", never="∞")])  # fmt: skip
        made._picture.legend = [{"mark": "bar", "text": name, "color": color, "show": True} for name, color in (("reserves", SHIFT), ("domestic credit", GRAY))] + made._picture.legend
        return made

    def _draw_path(self) -> Graph:
        """The reserves over the years."""
        d = Drawing(self)
        from pymacro102.models.diagram import path_steps

        path_steps(d, "FX", self.years, "the amount of reserves", [(i, up, down, lesson) for i, (up, down, lesson) in self.WHY.items()])
        return d.path("FX", self.years, title=words("Reserves of the central bank of ", d.place()), first=self._ends_when(d), still="At which growth rate of credit do the reserves stay constant?")

    def _draw_left(self) -> Graph:
        """The years until the reserves are gone, for every growth rate of credit."""
        d = Drawing(self)
        high = level(20, calc("*", first_of((calc("-", d.now("g_DC − g_M"), 0.001), calc("least", d.now("years_left"), 60)), otherwise=10), 1.2))
        reasons = {i: (up, down, lesson) for i, (up, down, lesson) in self.WHY.items()} | {"said": "the time until the reserves are gone", "unit": " years", "never": ("the reserves never end", "the reserves never ended")}
        return d.curve("g_DC", "years_left", ends=(0.02, level(0.4, calc("*", d.now("g_DC"), 1.05))), height=[0, high], title=words("How long the reserves of ", d.place(), " last"), first=self._ends_when(d), still="Move g_DC from 0.15 to 0.05. How many more years does the fixed rate have?", reasons=reasons)


def reserves_and_credit(M: float = 100, DC: float = 40, g_DC: float = 0.15, g_M: float = 0, name: str = "Islandia") -> ReservesAndCredit:
    """The balance sheet of a central bank with a fixed rate, Appendix J: money is domestic credit plus reserves, M = DC + FX / E.

    pm.reserves_and_credit().plot()                      credit and reserves, one bar for each year
    pm.reserves_and_credit().change(g_DC=0.25).plot()    faster credit: the reserves end sooner
    pm.reserves_and_credit().change(g_M=0.15).plot()     the demand for money grows as fast as credit
    pm.reserves_and_credit().plot("years left")          how long the reserves last, for every growth rate of credit
    pm.reserves_and_credit().table(years=6)              the numbers of each year

    Rates are fractions: 0.15 is 15 percent a year. Money and credit grow all the time, so after t years credit is DC × exp(g_DC × t).

    M: money in year 0, which is what people want to hold
    DC: domestic credit of the central bank in year 0. The rest of the money is backed by reserves.
    g_DC: growth rate of domestic credit
    g_M: growth rate of the money that people want to hold
    name: the name of the economy

    FX is the value of the reserves in home money. In the book, this is FX / E, with E fixed.
    The graphs are "balance sheet", "path", and "years left". The next step is pm.speculative_attack, where people do not wait for the last euro.
    For the reserves of real countries, use pm.facts.international_reserves.
    """
    return ReservesAndCredit.make(name, M=M, DC=DC, g_DC=g_DC, g_M=g_M)


# Two regimes ---------------------------------------------------------------------------------------


class ExchangeRateRegime(Book):
    """The loss of a country with a fixed and with a flexible exchange rate, for each size of the shocks at home."""

    keywords = ("shock", "k", "w", "ν", "partner")
    arguments = {"ν": "nu"}
    example = "loss_flexible = (w k / ν)^2 + w k^2 + shock^2 × w ν^2 / (ν^2 + w)"
    positive = ("w", "ν")
    limits = {
        "shock": (0, None, "It is the typical size of a shock, so it is zero or more."), "partner": (0, None, "It is the typical size of a shock, so it is zero or more."),
        "k": (0, None, "It is the output above normal that the central bank would like, so it is zero or more."),
    }  # fmt: skip
    meaning = {
        "shock": "typical size of the shocks to output at home (percent)",
        "k": "output above normal that the central bank would like (percent)",
        "w": "weight of output in the loss",
        "ν": "sensitivity of inflation to short-run output",
        "partner": "typical size of the inflation shocks abroad (percent)",
        "inflation": "average inflation with a flexible rate (percent)",
        "loss_flexible": "average loss with a flexible rate",
        "loss_fixed": "average loss with a fixed rate",
        "equal": "size of the shocks at which both regimes are equal (percent)",
    }
    axis_names = {"equal": "Shocks that make both equal (percent)"}
    shown = {
        "w": bar("w"), "ν": bar("ν"), "loss_flexible": (r"\text{loss}_{\text{flexible}}", "loss<sub>flexible</sub>"), "loss_fixed": (r"\text{loss}_{\text{fixed}}", "loss<sub>fixed</sub>"),
        "shock": (r"\text{shock}", "shock"), "partner": (r"\text{partner}", "partner"), "inflation": (r"\text{inflation}", "inflation"), "equal": (r"\text{equal}", "equal"),
    }  # fmt: skip
    rows = [
        "inflation = w k / ν",
        "loss_flexible = (w k / ν)^2 + w k^2 + shock^2 × w ν^2 / (ν^2 + w)",
        "loss_fixed = partner^2 + w (partner^2 / ν^2 + shock^2 + k^2)",
        "equal = sqrt(max(0, ((w k / ν)^2 − partner^2 × (1 + w / ν^2)) (ν^2 + w))) / w",
    ]
    axes = (("shock", "loss_flexible"), ("shock", "loss_fixed"), ("k", "equal"), ("partner", "equal"), ("k", "inflation"))
    reach = {"shock": (0.0, 8.0), "k": (0.0, 8.0), "w": (0.05, 1.0), "ν": (0.1, 2.0), "partner": (0.0, 3.0)}
    graphs = {"losses": "_draw_losses", "turning point": "_draw_equal"}
    main = "loss_flexible"

    WHY = {
        "shock": ("The shocks at home are larger", "The shocks at home are smaller", "With a flexible rate, the central bank can soften them. With a fixed rate it cannot, so its loss changes by more."),
        "k": ("The central bank is more tempted to create a surprise", "The central bank is less tempted to create a surprise", "People expect this, so the temptation changes only inflation. This loss exists only with a flexible rate."),
        "w": ("Output counts more in the loss", "Output counts less in the loss", "The temptation and the cost of shocks both depend on this weight."),
        "ν": ("Inflation reacts more strongly to output", "Inflation reacts less strongly to output", "A surprise then brings less output for each point of inflation when the reaction is strong, so the temptation is smaller."),
        "partner": ("The country abroad has larger inflation shocks", "The country abroad has smaller inflation shocks", "With a fixed rate, inflation abroad becomes inflation at home."),
    }  # fmt: skip

    def _which(self, d: Drawing) -> object:
        flexible, fixed, equal = d.now("loss_flexible"), d.now("loss_fixed"), d.now("equal")
        far = calc("-", flexible, fixed)
        better = first_of(
            (calc("-", far, 0.05), "The fixed rate is better: "), (calc("-", minus(far), 0.05), "The flexible rate is better: "), otherwise="Both regimes are almost equal: ",
        )  # fmt: skip
        turning = if_positive(calc("-", equal, DUST), words(" With these numbers, the fixed rate is better as long as a typical shock at home is below ", tenth(equal), " percent."), " With these numbers, the flexible rate is better for every size of the shocks.")
        return words(better, "the average loss is ", tenth(fixed), " with a fixed rate and ", tenth(flexible), " with a flexible one.", turning)

    def _draw_losses(self) -> Graph:
        """The loss with a fixed and with a flexible rate, for every size of the shocks: the anchor argument of Section J.9."""
        d = Drawing(self)
        letters = [i for i in self.keywords if i in d.now_numbers]
        d.shift = [i for i in letters if i != "shock"]
        right = level(8, calc("*", calc("most", d.now("shock"), calc("least", d.now("equal"), 20)), 1.15))
        olds, news = [], []
        for y, color, name in (("loss_flexible", BLUE, "flexible"), ("loss_fixed", INK, "fixed")):
            hover = f"{name} exchange rate<br>typical shock: %{{x:.3~g}} percent<br>loss: %{{y:.3~g}}"
            old, new, x = d.sweep("shock", 0, right, y, start=True), d.sweep("shock", 0, right, y), d.sweep("shock", 0, right, "shock")
            d.old(x, old, new, color, hover)
            d.line(x, new, color, hover)
            d.old_dot(d.start("shock"), d.start(y), (d.now("shock"), d.now(y)), color)
            d.dot(d.now("shock"), d.now(y), color=color, hover=words(f"<b>{name} exchange rate</b><br>loss: ", d.now(y)))
            d.note(right, d.now(y, at={"shock": right}), name, color, xanchor="left", xshift=6)
            olds.append(old)
            news.append(new)
        meet = if_positive(both(calc("-", d.now("equal"), DUST), calc("-", right, d.now("equal"))), True, False)
        d.mark(d.now("equal"), d.now("loss_fixed", at={"shock": d.now("equal")}), color=GAP, hover=words("both regimes are equal<br>typical shock: ", d.now("equal"), " percent"), visible=meet)
        d.layout["xaxis"] = axis("Typical shock to output at home (percent)", range=[0, right])
        d.layout["yaxis"] = axis("Average loss of one year", range=[0, level(20, calc("*", calc("most", d.now("loss_fixed", at={"shock": right}), d.now("loss_flexible", at={"shock": right})), 1.06))])
        d.layout["margin"] |= {"r": 76}
        s = Steps(d, ("shock",))
        s.start("Start", words("With a typical shock of ", d.start("shock"), " percent, the loss is ", tenth(d.start("loss_fixed")), " with a fixed rate and ", tenth(d.start("loss_flexible")), " with a flexible one."))
        for i in letters:
            s.round([i])
            up, down, lesson = self.WHY[i]
            why = words(moves(d, i, words(up, ": ", change(d, i), ". "), words(down, ": ", change(d, i), ". ")))
            for y, name in (("loss_flexible", "flexible"), ("loss_fixed", "fixed")):
                s.step("along" if i == "shock" else "shift", f"The loss with a {name} rate", words(why, goes(f"The loss with a {name} rate", tenth(d.start(y)), tenth(d.now(y))), "."), differ(d.now(y), d.start(y)), again=AGAIN)
                why = ""
            s.step("end", "Which regime is better", words(lesson, " ", self._which(d)))
        s.finish()
        still = "People trust the central bank more: move k from 4 to 2. Which regime is better now?" if self._numbers.get("k") == 4 else "Move shock. At which size do the two regimes change places?"
        return d.finish(words("A fixed or a flexible rate for ", d.place()), d.story([], letters, still, [], self._which(d)), d.sliders(letters, ("shock",)), [*d.equation("inflation"), *d.equation("loss_flexible"), *d.equation("loss_fixed")])  # fmt: skip

    def _draw_equal(self) -> Graph:
        """The size of the shocks at which both regimes are equal, for every temptation."""
        d = Drawing(self)
        reasons = {i: v for i, v in self.WHY.items()} | {"said": "the size of the shocks at which both regimes are equal", "unit": " percent"}
        end = level(8, calc("*", d.now("k"), 1.05))
        high = level(12, calc("*", calc("most", d.now("equal", at={"k": end}), d.start("equal", at={"k": end})), 1.15))
        return d.curve("k", "equal", ends=(0, end), height=[0, high], title=words("Where the two regimes are equal in ", d.place()), first=self._which(d), reasons=reasons, still="Below the curve the fixed rate is better, and above it the flexible rate. What does a central bank gain when people trust it?")


def exchange_rate_regime(shock: float = 3, k: float = 4, w: float = 0.25, nu: float = 0.5, partner: float = 1, name: str = "Islandia") -> ExchangeRateRegime:
    """Fixed or flexible, Appendix J: a fixed rate ends the temptation to create inflation, and it takes away the answer to shocks.

    pm.exchange_rate_regime().plot()                        the loss of both regimes, for every size of the shocks
    pm.exchange_rate_regime().change(k=2).plot()            a central bank that people trust more
    pm.exchange_rate_regime().change(partner=0.5).plot()    a more stable country abroad
    pm.exchange_rate_regime().plot("turning point")         the size of the shocks at which both are equal
    pm.exchange_rate_regime().simulate(shock=[1, 2, 3, 4, 5, 6]).table()    the table of the book

    The central bank dislikes inflation and output below k: its loss in one year is π² + w (Ỹ − k)². With a flexible rate it reacts to
    shocks, but people expect inflation of w k / ν. With a fixed rate, inflation is the one of the country abroad.

    shock: typical size of the shocks to output at home, a standard deviation in percent
    k: how far above normal the central bank would like output to be, in percent. This is the temptation.
    w: weight of output in the loss
    nu: sensitivity of inflation to short-run output, as in the Phillips curve
    partner: typical size of the inflation shocks of the country abroad, in percent
    name: the name of the economy

    The losses are exact averages, and not a simulation. The graphs are "losses" and "turning point". No data measure the temptation and the
    shocks of a real country, so this model has no country=. For what currencies did under different regimes, use pm.facts.currency_value.
    """
    return ExchangeRateRegime.make(name, shock=shock, k=k, w=w, ν=nu, partner=partner)


__all__ = ["balance_of_payments", "currency_market", "current_account", "debt_run", "exchange_rate_regime", "reserves_and_credit"]
