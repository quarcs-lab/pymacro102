"""The learning group: you type the numbers and the equations in normal mathematics.

    islandia = pm.learn.solow('''
        s = 0.4                 # investment rate
        d = 0.1                 # depreciation rate
        A = 1                   # productivity
        k0 = 2.7                # capital per person in year 0
        y = A k^(1/3)           # output per person
        Δk = s y - d k          # net investment
        k* = (s A / d)^(3/2)    # capital per person in the steady state
    ''')
    islandia.steps()            # each equation with its numbers
    islandia.plot()             # the graph of your own equations, with a slider for each number
    islandia.check()            # do you agree with pm.solow?
    islandia.python()           # the same calculation in Python

The function without `learn`, such as pm.solow(k0=2.7), gives the same results in one line.
"""

from __future__ import annotations

from collections.abc import Callable

from pymacro102 import _equations as eq
from pymacro102._draw import UNNAMED
from pymacro102._facts import Told, keyed, listed, notes, with_data_graph
from pymacro102._model import Model
from pymacro102.models import abroad as _abroad
from pymacro102.models import accounts as _accounts
from pymacro102.models import asad as _asad
from pymacro102.models import catchup as _catchup
from pymacro102.models import crises as _crises
from pymacro102.models import debt as _debt
from pymacro102.models import dsge as _dsge
from pymacro102.models import external as _external
from pymacro102.models import fixedcost as _fixedcost
from pymacro102.models import ideas as _ideas
from pymacro102.models import identities as _identities
from pymacro102.models import institutions as _institutions
from pymacro102.models import labor as _labor
from pymacro102.models import lifecycle as _lifecycle
from pymacro102.models import micro as _micro
from pymacro102.models import money as _money
from pymacro102.models import moneymarket as _moneymarket
from pymacro102.models import mundell as _mundell
from pymacro102.models import prices as _prices
from pymacro102.models import production as _production
from pymacro102.models import shortrun as _shortrun
from pymacro102.models import slowdown as _slowdown
from pymacro102.models import solow as _solow
from pymacro102.models import taylor as _taylor
from pymacro102.models import trade as _trade
from pymacro102.models._make import own_letters

__all__ = ["as_ad", "augmented_solow", "balance_of_payments", "bathtub", "consumption", "convergence", "currency_market", "currency_peg", "current_account", "debt_in_foreign_money", "debt_run", "defend_or_quit", "deflationary_spiral", "development_accounting", "dsge", "exchange_rate", "exchange_rate_regime", "fisher", "fixed_cost", "foreign_debt", "gdp_expenditure", "government_debt", "growth", "growth_accounting", "institutions", "investment", "is_curve", "is_lm", "is_mp", "labor_market", "life_cycle", "mistaken_recession", "model", "money_market", "mundell_fleming", "okun_law", "open_economy", "overshooting", "phillips_curve", "production", "purchasing_power", "quantity_theory", "required_depreciation", "reserves_and_credit", "romer", "saving_and_investment", "seigniorage", "solow", "solow_romer", "speculative_attack", "stock_price", "sudden_stop", "taylor_rule", "trade"]


def __dir__() -> list[str]:
    return __all__  # a notebook suggests only these names


def model(text: str, name: str = UNNAMED) -> Model:
    """Your own model, with any letters.

    Each line is a number (A = 2), an equation (y = A k^(1/3)), or a letter to find (P = ?).
    The words after # say what a letter means. The graph gets a slider for each number.

    A name can have a small letter or a bar: g_k, r_bar. The equations show them as in the book.
    """
    return Model(text, name)


def _typed(kind: type[Model], text: str, name: str, fast: Callable, **real) -> Model:
    """A model of the library, written by a student. With `country`, true data replace the numbers that they measure."""
    made = kind(own_letters(kind, text), name)
    made.only_positive = False
    for i in (*made.parts, *made.limits, *made.positive):
        if i in made._numbers:
            made._number(i, made._numbers[i])

    def short_form(numbers: dict[str, float]) -> Model:
        also = getattr(kind, "also", {})
        known = {also.get(i, i): v for i, v in numbers.items()}
        return fast(name=name, **{kind.arguments.get(i, i): v for i, v in known.items() if i in kind.keywords})

    made._fast = short_form
    if len(made._lines) == len(made._numbers):
        raise eq.EquationError(f"The model has numbers but no equation yet. Add one, for example: {kind.example}")
    if all(v is None for v in real.values()):
        return made
    base = {kind.arguments.get(i, i): made._numbers[i] for i in getattr(kind, "base_of_data", ()) if i in made._numbers}
    return _with_data(made, fast(**real, **base), name)


def _with_data(made: Model, true: Model, name: str) -> Model:
    """The model of a student with the numbers of a real country in the place of the typed ones."""
    facts = {i: v for i, v in true.true.facts.items() if i in made._numbers}
    if not facts:
        letters = listed([true.arguments.get(i, i) for i in true.true.facts])
        raise ValueError(f"The data set {letters}, and your model has no such number. Type a line such as {true.arguments.get(next(iter(true.true.facts)), next(iter(true.true.facts)))} = 0.2 first, and the data replace it.")
    made._numbers |= {i: true._numbers[i] for i in facts}
    made._solve()
    if name in ("Islandia", "Harbor Boatworks"):  # nobody chose this name
        made.name = made.place = true.name
    made.of_data = {i: made._numbers[i] for i in facts}
    others = [i for i in made._numbers if i not in facts and i not in made.quiet]
    kept = {letters: text for letters, text in keyed(true.true.note) if all(i.removeprefix("=") in facts for i in letters)}  # not a text about a number that is typed here
    made.true = Told(true.true.country, facts, [], {}, notes("The other numbers are yours." if others else "", kept), true.true.real)
    return with_data_graph(made)


def _below_zero(kind: type[Model], letter: str, fast: Callable) -> Callable:
    """The short form of a model for a typed economy whose interest rate was a little below zero in the data. A typed number is still checked."""

    def made(name: str | None = None, **numbers) -> Model:
        if numbers.get("country") is None and numbers.get(letter, 0) < 0:
            return kind.make(name, **{next((i for i, v in kind.arguments.items() if v == k), k): v for k, v in numbers.items()})
        return fast(name=name, **numbers)

    return made


def _chosen(kind: type[Model], text: str, *letters: str) -> set[str]:
    """Which of these letters the student typed as a number, and not as an equation."""
    return {i for i in letters if i in kind(own_letters(kind, text), UNNAMED)._numbers}


def solow(text: str, name: str = "Islandia", country: str | None = None, start: int | None = None, end: int | None = None, data: object = None) -> Model:
    """The Solow growth model, typed by you.

    pm.learn.solow('''
        s = 0.4, d = 0.1, A = 1, k0 = 2.7
        y = A k^(1/3)
        Δk = s y - d k
    ''').plot()

    With population growth, add n = 0.02, and write Δk = s y - (n + d) k.
    More lines give more graphs. `.check()` compares each of them with pm.solow:

        k* = (s A / d)^(3/2)
        y* = (s / d)^(1/2) × A^(3/2)
        c* = (1 - s) × y*

    With country="Bolivia", the data replace your numbers for s and n. `.sources()` lists them, and `.plot("data")`
    compares the model with the income in the data. start, end, and data choose the years or your own table, as in pm.solow.
    """
    return _typed(_solow.Solow, _solow.typed_text(text), name, _solow.solow, country=country, start=start, end=end, data=data)

# The models of the other chapters ------------------------------------------------------------------


def growth(text: str, name: str = "Islandia", country: str | None = None, start: int | None = None, end: int | None = None, data: object = None) -> Model:
    """The constant growth rule, typed by you.

    pm.learn.growth('''
        g = 0.02, y0 = 6
        Δy = g y
    ''').plot()

    `.check()` compares each line with pm.growth. Another line gives the doubling time: t_double = ln(2) / ln(1 + g)

    With country="Japan", the data replace your numbers for g and y0. `.plot("data")` compares constant growth with GDP per person in the
    data, and `.sources()` says where each number comes from. start, end, and data work as in pm.growth.
    """
    return _typed(_money.Growth, text, name, _money.growth, country=country, start=start, end=end, data=data)


def production(text: str, name: str = "Islandia", country: str | None = None, year: int | None = None, data: object = None) -> Model:
    """The production model, typed by you.

    pm.learn.production('''
        A = 1, K = 8, L = 64
        Y* = A K^(1/3) L^(2/3)
        r* = 1/3 × Y* / K
        w* = 2/3 × Y* / L
    ''').plot()

    `.check()` compares each line with pm.production. With another share of capital, add alpha = 0.4, and write it in the place of 1/3.

    With country="Bolivia", the data replace your numbers for A, K, and L: everything is per person and compared with the United States.
    `.plot("data")` shows the prediction beside the income in the data. year and data work as in pm.production.
    """
    return _typed(_production.Production, text, name, _production.production, country=country, year=year, data=data)


def fixed_cost(text: str, name: str = "the firm") -> Model:
    """A fixed cost and increasing returns, typed by you.

    pm.learn.fixed_cost('''
        F = 2.5, b = 100, X = 7.2, p = 0.02
        Y = b max(0, X - F)
        AP = Y / X
        Y_even = F / (p - 1/b)
    ''').plot()

    `.check()` compares each line with pm.fixed_cost. Below the fixed cost there is no output, and max(0, ...) says this.
    """
    return _typed(_fixedcost.FixedCost, text, name, _fixedcost.fixed_cost)


def romer(text: str, name: str = "Islandia") -> Model:
    """The Romer model, typed by you.

    pm.learn.romer('''
        z = 1, l = 0.1, gamma = 0.6, n = 0.05, N0 = 1, A0 = 2
        y = (1 - l) A^gamma
        ΔA = z l N
        ΔN = n N
    ''').plot()

    `.check()` compares each line with pm.romer. The growth rate on the balanced growth path is one more line: g_y* = gamma n
    No data measure these numbers for one country. `.plot("data", country="Japan")` shows whether a real country grows at a constant rate.
    """
    return _typed(_ideas.Romer, text, name, _ideas.romer)


def solow_romer(text: str, name: str = "Islandia", country: str | None = None, start: int | None = None, end: int | None = None, data: object = None) -> Model:
    """The Solow and the Romer model in one, typed by you.

    pm.learn.solow_romer('''
        s = 0.05, d = 0.02, z = 1, l = 0.1, gamma = 2/3, n = 0.03, N0 = 1, A0 = 3.33, K0 = 3
        Y = A^gamma K^(1/3) ((1 - l) N)^(2/3)
        y = Y / N
        ΔK = s Y - d K
        ΔA = z l N
        ΔN = n N
    ''').plot()

    `.check()` compares each line with pm.solow_romer.

    With country="Bolivia", the data replace your numbers for s and n. A0 and K0 stay yours, so the economy can start away from its balanced
    growth path. `.plot("data")` shows GDP per person beside the model. start, end, and data work as in pm.solow_romer.
    """
    return _typed(_ideas.SolowRomer, text, name, _ideas.solow_romer, country=country, start=start, end=end, data=data)


def labor_market(text: str, name: str = "Islandia") -> Model:
    """The labor market, typed by you.

    pm.learn.labor_market('''
        a_d = 100, b_d = 1, a_s = 10, b_s = 1
        L* = (a_d - a_s) / (b_d + b_s)
        w* = a_d - b_d L*
    ''').plot()

    `.check()` compares each line with pm.labor_market.
    """
    return _typed(_labor.LaborMarket, text, name, _labor.labor_market)


def bathtub(text: str, name: str = "Islandia", country: str | None = None, start: int | None = None, end: int | None = None, data: object = None) -> Model:
    """The bathtub model of unemployment, typed by you.

    pm.learn.bathtub('''
        s = 0.01, f = 0.2, u0 = 0.1
        Δu = s (1 - u) - f u
        u* = s / (s + f)
    ''').plot()

    `.check()` compares each line with pm.bathtub.

    With country="Bolivia", the data replace your numbers for u0. `.plot("data")` compares the unemployment rates of the country with the natural rate of your model,
    and `.sources()` says where each number comes from. start, end, and data work as in pm.bathtub.
    """
    return _typed(_labor.Bathtub, text, name, _labor.bathtub, country=country, start=start, end=end, data=data)


def quantity_theory(text: str, name: str = "Islandia", country: str | None = None, start: int | None = None, end: int | None = None, data: object = None) -> Model:
    """The quantity theory of money, typed by you.

    pm.learn.quantity_theory('''
        M = 100, V = 2, Y = 200
        P* = M V / Y
    ''').plot()

    `.check()` compares each line with pm.quantity_theory. With growth rates in percent: g_M = 5, g_Y = 3, g_V = 0, and pi* = g_M + g_V - g_Y

    With country="Bolivia", the data replace your numbers for g_M and g_Y. `.plot("data")` compares the inflation of the model with actual inflation,
    and `.sources()` says where each number comes from. start, end, and data work as in pm.quantity_theory.
    """
    return _typed(_money.QuantityTheory, text, name, _money.quantity_theory, country=country, start=start, end=end, data=data)


def seigniorage(text: str, name: str = "Islandia", country: str | None = None, start: int | None = None, end: int | None = None, data: object = None) -> Model:
    """Seigniorage of Chapter 8, from equations that you type.

    pm.learn.seigniorage('''
        sigma = 3, V = 12, g_Y = 3
        g_M = 100 sigma V / (100 - sigma V)
    ''').plot()

    `.check()` compares each line with pm.seigniorage. The deficit sigma and all rates are in percent.

    With country="Bolivia", the data replace your numbers for sigma, V, and g_Y, where they have them. `.plot("data")` shows many countries: their deficits and their inflation,
    and `.sources()` says where each number comes from. start, end, and data work as in pm.seigniorage.
    """
    return _typed(_money.Seigniorage, text, name, _money.seigniorage, country=country, start=start, end=end, data=data)


def fisher(text: str, name: str = "Islandia", country: str | None = None, start: int | None = None, end: int | None = None, data: object = None) -> Model:
    """The Fisher equation, typed by you.

    pm.learn.fisher('''
        i = 4, pi = 2
        R = i - pi
    ''').plot()

    `.check()` compares each line with pm.fisher.

    With country="Bolivia", the data replace your numbers for i and pi. `.plot("data")` shows the nominal rate, inflation, and the real rate over the years,
    and `.sources()` says where each number comes from. start, end, and data work as in pm.fisher.
    """
    return _typed(_money.Fisher, text, name, _money.fisher, country=country, start=start, end=end, data=data)


def is_curve(text: str, name: str = "Islandia") -> Model:
    """The IS curve, typed by you.

    pm.learn.is_curve('''
        R = 5, a = 0, b = 2, r_bar = 5
        Y_tilde = a - b (R - r_bar)
    ''').plot()

    `.check()` compares each line with pm.is_curve.
    """
    return _typed(_shortrun.ISCurve, text, name, _shortrun.is_curve)


def is_mp(text: str, name: str = "Islandia", country: str | None = None, year: int | None = None, data: object = None) -> Model:
    """The IS/MP diagram, typed by you.

    pm.learn.is_mp('''
        i = 7, pi = 2, a = 0, b = 2, r_bar = 5
        R = i - pi
        Y_tilde = a - b (R - r_bar)
    ''').plot()

    `.check()` compares each line with pm.is_mp.

    With country="Japan", the data replace your numbers for i and pi. `.plot("data")` compares the prediction for every year with
    short-run output in the data, and `.sources()` says where each number comes from. year and data work as in pm.is_mp.
    """
    return _typed(_shortrun.ISMP, text, name, _below_zero(_shortrun.ISMPBelowZero, "i", _shortrun.is_mp), country=country, year=year, data=data)


def phillips_curve(text: str, name: str = "Islandia", country: str | None = None, start: int | None = None, end: int | None = None, data: object = None) -> Model:
    """The Phillips curve, typed by you.

    pm.learn.phillips_curve('''
        Y_tilde = 2, nu = 0.5, o = 0, past pi = 2
        pi = past pi + nu Y_tilde + o
    ''').plot()

    `.check()` compares each line with pm.phillips_curve. `past pi` is the inflation of last year, which people expect to continue.
    Output stays away from potential in every year. To end this after five years, as pm.phillips_curve does, add the line: years of Y_tilde = 5

    With country="Bolivia", the data replace your numbers for Y_tilde and past pi. `.plot("data")` shows the years of the country with the line of your nu,
    and `.sources()` says where each number comes from. start, end, and data work as in pm.phillips_curve.
    """
    return _typed(_shortrun.PhillipsCurve, text, name, _shortrun.phillips_curve, country=country, start=start, end=end, data=data)


def okun_law(text: str, name: str = "Islandia", country: str | None = None, start: int | None = None, end: int | None = None, data: object = None) -> Model:
    """The law of Okun, typed by you.

    pm.learn.okun_law('''
        Y_tilde = -2, u_bar = 5
        u = u_bar - 1/2 × Y_tilde
    ''').plot()

    `.check()` compares each line with pm.okun_law.

    With country="Bolivia", the data replace your numbers for Y_tilde, u_bar, and slope. `.plot("data")` shows the years of the country with the line of the law,
    and `.sources()` says where each number comes from. start, end, and data work as in pm.okun_law.
    """
    return _typed(_shortrun.OkunLaw, text, name, _shortrun.okun_law, country=country, start=start, end=end, data=data)


def life_cycle(text: str, name: str = "a household") -> Model:
    """The life-cycle model of consumption, typed by you.

    pm.learn.life_cycle('''
        y_low = 1, y_high = 7.5, retire = 65, T = 80
        Y_life = y_low T + (y_high - y_low) (retire - 37.5)
        C = Y_life / T
    ''').plot()

    `.check()` compares each line with pm.life_cycle. Income rises from age 20 to 50, which is as good as the highest income from age 35 on, and it
    falls in the last five years of work, which costs 2.5 years. 35 + 2.5 is 37.5.
    """
    return _typed(_lifecycle.LifeCycle, text, name, _lifecycle.life_cycle)


def money_market(text: str, name: str = "Islandia") -> Model:
    """The money market, typed by you.

    pm.learn.money_market('''
        M_s = 5, m_0 = 10
        i = m_0 - M_s
    ''').plot()

    With a target for the interest rate, i is a number, and the supply of money is the result: M_s = m_0 - i. `.check()` compares your line with
    pm.money_market.
    """
    made = _typed(_moneymarket.MoneyMarket, text, name, _moneymarket.money_market)
    given = ("i" if "i" in made._numbers else "M_s", "m_0")  # the number that the student typed, and not the result
    made._fast = lambda numbers: _moneymarket.money_market(name=name, **{i: numbers[i] for i in given if i in numbers})
    return made


def mistaken_recession(text: str, name: str = "Islandia") -> Model:
    """A slowdown of potential output that the central bank mistakes for a recession, typed by you.

    pm.learn.mistaken_recession('''
        g_old = 3.5, g_new = 2.5, answer = 0.5, nu = 0.5, past pi = 2, mistake0 = 0
        Δmistake = g_old - g_new
        Y_tilde = answer mistake
        Y_seen = Y_tilde - mistake
        pi = past pi + nu Y_tilde
    ''').plot()

    `.check()` compares each line with pm.mistaken_recession. Δmistake is the change of the mistake from one year to the next, and mistake0 is the
    mistake in year 0.
    """
    kind = _slowdown.MistakenRecession
    made, usual = _typed(kind, text, name, _slowdown.mistaken_recession), _slowdown.mistaken_recession()._numbers
    made._fast = lambda numbers: kind.make(name, **{i: numbers.get(i, v) for i, v in usual.items()})  # the short form begins without a mistake
    return made


def as_ad(text: str, name: str = "Islandia", country: str | None = None, start: int | None = None, end: int | None = None, data: object = None) -> Model:
    """The AS/AD framework, typed by you.

    pm.learn.as_ad('''
        o = 2, a = 0, pi_bar = 2, m = 0.5, nu = 1, b = 2, r_bar = 2, past pi = 2
        Y_tilde = a - b m (pi - pi_bar)
        pi = past pi + nu Y_tilde + o
        R = r_bar + m (pi - pi_bar)
    ''').plot()

    `.check()` compares each line with pm.as_ad. `past pi` is the inflation of last year. The first equation is the AD curve, and the second one is the AS curve.
    When people trust the target, the AS curve has two lines: pi_e = credibility pi_bar + (1 - credibility) past pi, and pi = pi_e + nu Y_tilde + o.

    With country="Japan" and start=1998, the data replace your number for past pi: the inflation of 1997. `.plot("data")` compares
    the loop of the model with the one of the data, and `.sources()` says where each number comes from. start, end, and data work
    as in pm.as_ad.
    """
    return _typed(_asad.ASAD, text, name, _asad.as_ad, country=country, start=start, end=end, data=data)


def deflationary_spiral(text: str, name: str = "Islandia", country: str | None = None, start: int | None = None, end: int | None = None, data: object = None) -> Model:
    """The deflationary spiral, typed by you.

    pm.learn.deflationary_spiral('''
        i_bar = 5, a = -3, b = 1, nu = 0.5, r_bar = 2, past pi = 0
        R = i_bar - past pi
        Y_tilde = a - b (R - r_bar)
        pi = past pi + nu Y_tilde
    ''').plot()

    `.check()` compares each line with pm.deflationary_spiral.

    With country="Japan" and start=1998, the data replace your numbers for i_bar and past pi. `.plot("data")` compares the model with
    inflation and output in the data, and `.sources()` says where each number comes from. start, end, and data work as in
    pm.deflationary_spiral.
    """
    return _typed(_asad.Spiral, text, name, _below_zero(_asad.SpiralBelowZero, "i_bar", _asad.deflationary_spiral), country=country, start=start, end=end, data=data)


def consumption(text: str, name: str = "Islandia", country: str | None = None, start: int | None = None, end: int | None = None, data: object = None) -> Model:
    """The model of consumption, typed by you.

    pm.learn.consumption('''
        y_today = 1, y_future = 5, f_today = 0, R = 0.05, beta = 1
        X = f_today + y_today + y_future / (1 + R)
        c_today = X / (1 + beta)
        c_future = beta (1 + R) c_today
    ''').plot()

    `.check()` compares each line with pm.consumption.

    With country="Japan", the data replace your numbers for y_future and R, for two periods of 10 years. `.plot("data")` shows the growth of income
    and the saving of households in many countries, and `.sources()` says where each number comes from. start, end, and data work as in pm.consumption.
    """
    return _typed(_micro.Consumption, text, name, _micro.consumption, country=country, start=start, end=end, data=data)


def investment(text: str, name: str = "Islandia", country: str | None = None, start: int | None = None, end: int | None = None, data: object = None) -> Model:
    """The model of investment, typed by you.

    pm.learn.investment('''
        R = 0.02, d = 0.08, gpk = 0, A = 0.3, L = 1
        uc = R + d - gpk
        K* = L (A / (3 uc))^(3/2)
    ''').plot()

    `.check()` compares each line with pm.investment.

    With country="Japan", the data replace your numbers for R, tau, and g_K, where they exist. `.plot("data")` shows the user cost of each year beside
    investment, and `.sources()` says where each number comes from. start, end, and data work as in pm.investment.
    """
    return _typed(_micro.Investment, text, name, _micro.investment, country=country, start=start, end=end, data=data)


def stock_price(text: str, name: str = "Harbor Boatworks", country: str | None = None, start: int | None = None, end: int | None = None, data: object = None) -> Model:
    """The price of a share, typed by you.

    pm.learn.stock_price('''
        dividend = 3, R = 0.05, g = 0
        p_s = dividend / (R - g)
    ''').plot()

    `.check()` compares each line with pm.stock_price.

    With country="Japan", the growth rate of real GDP replaces your number for g. `.plot("data")` compares the price of the model with real share prices,
    and `.sources()` says where each number comes from. start, end, and data work as in pm.stock_price.
    """
    return _typed(_micro.StockPrice, text, name, _micro.stock_price, country=country, start=start, end=end, data=data)


def government_debt(text: str, name: str = "Islandia", country: str | None = None, start: int | None = None, end: int | None = None, data: object = None) -> Model:
    """The debt-GDP ratio, typed by you.

    pm.learn.government_debt('''
        b0 = 99.5, i = 0.03, g = 0.04, d = 2
        Δb = (i - g) / (1 + g) × b + d
        b* = (1 + g) d / (g - i)
    ''').plot()

    `.check()` compares each line with pm.government_debt.

    With country="Japan", the data replace your numbers for i, g, d, and b0. `.plot("data")` compares the model with the debt in the data,
    and `.sources()` says where each number comes from. start, end, and data work as in pm.government_debt.
    """
    return _typed(_debt.GovernmentDebt, text, name, _debt.government_debt, country=country, start=start, end=end, data=data)


def foreign_debt(text: str, name: str = "Islandia", country: str | None = None, start: int | None = None, end: int | None = None, data: object = None) -> Model:
    """Net foreign assets, typed by you.

    pm.learn.foreign_debt('''
        f0 = 0, nx = -0.03, g = 0.04, r = 0
        Δf = (r - g) / (1 + g) × f + nx
        f* = (1 + g) nx / (g - r)
    ''').plot()

    `.check()` compares each line with pm.foreign_debt.

    With country="United States", the data replace your numbers for nx, g, and f0. `.plot("data")` compares the model with the data,
    and `.sources()` says where each number comes from. Other countries have no data for f0. start, end, and data work as in pm.foreign_debt.
    """
    return _typed(_debt.ForeignDebt, text, name, _debt.foreign_debt, country=country, start=start, end=end, data=data)


def trade(text: str, name: str = "Islandia") -> Model:
    """The model of trade, typed by you.

    pm.learn.trade('''
        x_n = 160, z_n = 16, L_n = 100, x_s = 100, z_s = 2, L_s = 400
        p_n = x_n / z_n
        p_s = x_s / z_s
        p = max(p_n, min(p_s, L_s x_s / (L_n z_n)))
        w_n = max(x_n, p z_n)
        w_s = max(x_s, p z_s)
    ''').plot()

    `.check()` compares each line with pm.trade.
    """
    return _typed(_trade.Trade, text, name, _trade.trade)


def exchange_rate(text: str, name: str = "Islandia", country: str | None = None, start: int | None = None, end: int | None = None, data: object = None) -> Model:
    """The exchange rate, typed by you.

    pm.learn.exchange_rate('''
        P = 100, P_w = 92, i = 0.06, i_w = 0.05, n = 1
        E_bar = P_w / P
        E = E_bar ((1 + i) / (1 + i_w))^n
    ''').plot()

    `.check()` compares each line with pm.exchange_rate.

    With country="Japan", the data replace your numbers for P, i, i_w, pi, and pi_w. The country abroad is the United States, so type P_w = 100: P is what goods
    for 100 US dollars cost in the other country. `.plot("data")` shows the exchange rate over the years, and `.sources()` says where each number comes from.
    start, end, and data work as in pm.exchange_rate.
    """
    made = _typed(_abroad.ExchangeRate, text, name, _abroad.exchange_rate, country=country, start=start, end=end, data=data)
    if made.true is not None and "P" in made.true.facts and made._numbers.get("P_w", 100) != 100:
        raise ValueError("The price of the data is the one of goods for 100 dollars in the United States, so type P_w = 100.")
    return made


def currency_peg(text: str, name: str = "Islandia", country: str | None = None, start: int | None = None, end: int | None = None, data: object = None) -> Model:
    """A fixed exchange rate of Chapter 20, from equations that you type.

    pm.learn.currency_peg('''
        i_w = 0.05, fall = 0.1, P_w = 92, E_fix = 0.92
        E_e = E_fix (1 - fall)
        i = (1 + i_w) E_fix / E_e - 1
    ''').plot()

    `.check()` compares each line with pm.currency_peg.

    With country="Bolivia", the data replace your numbers for i_w, fall, and E_fix. `.plot("data")` shows both interest rates and the exchange rate over
    the years, and `.sources()` says where each number comes from. start, end, and data work as in pm.currency_peg.
    """
    return _typed(_abroad.CurrencyPeg, text, name, _abroad.currency_peg, country=country, start=start, end=end, data=data)


def open_economy(text: str, name: str = "Islandia", country: str | None = None, partner: str | None = None, start: int | None = None, end: int | None = None, data: object = None) -> Model:
    """The open economy in the AS/AD framework, typed by you.

    pm.learn.open_economy('''
        R_w = 7, a = 0, o = 0, b_nx = 1, b_i = 1, pi_bar = 2, m = 0.5, nu = 1, r_bar = 5, past pi = 2
        Y_tilde = a + b_nx (R_w - r_bar) - (b_i + b_nx) m (pi - pi_bar)
        pi = past pi + nu Y_tilde + o
        R = r_bar + m (pi - pi_bar)
    ''').plot()

    `.check()` compares each line with pm.open_economy.

    With country="Japan" and start=1981, the data replace your numbers for R_w and past pi. R_w is then your r_bar plus
    the change of the real interest rate abroad. `.plot("data")` shows the interest rates and net exports, and
    `.sources()` says where each number comes from. partner, start, end, and data work as in pm.open_economy.
    """
    return _typed(_abroad.OpenEconomy, text, name, _abroad.open_economy, country=country, partner=partner, start=start, end=end, data=data)


def dsge(text: str, name: str = "Islandia", country: str | None = None, year: int | None = None, data: object = None) -> Model:
    """The labor market of a DSGE model, typed by you.

    pm.learn.dsge('''
        A = 1, rho = 0.958, K = 1, l = 0.9, c = 0.6
        L* = (2/3 × A K^(1/3) l / c)^(3/4)
        w* = c L* / l
        Y* = A K^(1/3) L*^(2/3)
        ΔA = (rho - 1) (A - 1)
    ''').plot()

    `.check()` compares each line with pm.dsge. With sticky prices, leave out rho and the last line, and add a number Y_d, the output demanded, and the
    lines L = (Y_d / (A K^(1/3)))^(3/2) and w = c L / l.

    With country="Japan", the data replace your numbers for A and rho. `.plot("data")` shows productivity and real GDP over the years,
    and `.sources()` says where each number comes from. year and data work as in pm.dsge.
    """
    return _typed(_dsge.DSGE, text, name, _dsge.dsge, country=country, year=year, data=data)


def growth_accounting(text: str, name: str = "Islandia", country: str | None = None, start: int | None = None, end: int | None = None, labor: str | None = None, data: object = None) -> Model:
    """Growth accounting, typed by you.

    pm.learn.growth_accounting('''
        g_Y = 3, g_K = 3, g_L = 1.5, alpha = 1/3
        g_A = g_Y - alpha g_K - (1 - alpha) g_L
    ''').plot()

    `.check()` compares each line with pm.growth_accounting.

    With country="China", the data replace your three growth rates. `.sources()` lists them, and `.plot("data")` shows each decade.
    start, end, labor, and data work as in pm.growth_accounting.
    """
    return _typed(_accounts.GrowthAccounting, text, name, _accounts.growth_accounting, country=country, start=start, end=end, labor=labor, data=data)


def development_accounting(text: str, name: str = "Islandia", country: str | None = None, year: int | None = None, data: object = None) -> Model:
    """Development accounting, typed by you.

    pm.learn.development_accounting('''
        y = 0.25, KY = 0.8, h = 0.7, alpha = 1/3
        TFP = y / (KY^(alpha / (1 - alpha)) h)
    ''').plot()

    `.check()` compares each line with pm.development_accounting.

    With country="Mexico", the data replace your numbers for y, KY, and h. `.sources()` lists them, and `.plot("data")` shows all countries.
    year and data work as in pm.development_accounting.
    """
    return _typed(_accounts.DevelopmentAccounting, text, name, _accounts.development_accounting, country=country, year=year, data=data)


def convergence(text: str, name: str = "Islandia", country: str | None = None, period: tuple[int, int] | None = None, data: object = None) -> Model:
    """The speed of convergence, typed by you.

    pm.learn.convergence('''
        alpha = 1/3, n = 0.01, g = 0.02, d = 0.05
        beta = (1 - alpha) (n + g + d)
        half_life = ln(2) / beta
    ''').plot()

    `.check()` compares each line with pm.convergence.

    With country="Japan", the data replace your number for n. `.plot("data")` shows Japan among 84 countries. period and data work as in
    pm.convergence.
    """
    return _typed(_catchup.Convergence, text, name, _catchup.convergence, country=country, period=period, data=data)


def augmented_solow(text: str, name: str = "Islandia", country: str | None = None, start: int | None = None, end: int | None = None, data: object = None) -> Model:
    """The Solow model with human capital, typed by you.

    pm.learn.augmented_solow('''
        s_K = 0.2, s_H = 0.1, n = 0.01, g = 0.02, d = 0.03, alpha = 1/3, beta = 1/3, k0 = 10, h0 = 5
        y = k^alpha h^beta
        Δk = s_K y - (n + g + d) k
        Δh = s_H y - (n + g + d) h
    ''').plot()

    `.check()` compares each line with pm.augmented_solow.

    With country="Bolivia", the data replace your numbers for s_K, s_H, and n. `.plot("data")` compares the model with the income in the data,
    and `.sources()` says where each number comes from. start, end, and data work as in pm.augmented_solow.
    """
    return _typed(_catchup.AugmentedSolow, text, name, _catchup.augmented_solow, country=country, start=start, end=end, data=data)


def institutions(text: str, name: str = "the islands") -> Model:
    """Institutions and income, typed by you.

    pm.learn.institutions('''
        phi = 0.5, psi = 0.5, confound = 0.5, noise = 1, strength = 0.6
        beta = 3/2 phi + 1/2 psi
        Var_R = strength^2 + confound^2 + 0.64
        OLS = (beta Var_R + 0.5 confound) / (Var_R + noise^2)
    ''').plot()

    `.check()` compares each line with pm.institutions.
    """
    return _typed(_institutions.Institutions, text, name, _institutions.institutions)


# Accounts that always add up, a policy rule, and the prices of two countries ---------------------------


def gdp_expenditure(text: str, name: str = "Islandia", country: str | None = None, year: int | None = None, data: object = None) -> Model:
    """GDP as expenditure, typed by you.

    pm.learn.gdp_expenditure('''
        C = 70, I = 20, G = 15, NX = -5
        Y = C + I + G + NX
    ''').plot()

    `.check()` compares each line with pm.gdp_expenditure. Another line gives a share: share_C = 100 C / Y

    With country="Japan", the data replace your four numbers. year and data choose the year or your own table, as in pm.gdp_expenditure.
    """
    return _typed(_identities.Expenditure, text, name, _identities.gdp_expenditure, country=country, year=year, data=data)


def saving_and_investment(text: str, name: str = "Islandia", country: str | None = None, year: int | None = None, data: object = None) -> Model:
    """Saving, investment, and net exports, typed by you.

    pm.learn.saving_and_investment('''
        Y = 100, C = 70, I = 20, G = 15, T = 12
        S_private = Y - T - C
        S_government = T - G
        S = S_private + S_government
        NX = S - I
    ''').plot()

    `.check()` compares each line with pm.saving_and_investment.

    The data have no number for T. So with country="Japan", begin with the two parts of saving:
    S_private = 18, S_government = -3, I = 20. The data replace these three numbers. year and data work as in pm.saving_and_investment.
    """

    def fast(**numbers) -> Model:
        """With Y, C, G, and T, the two parts of saving are results and not numbers."""
        if {"Y", "C", "G", "T"} & {i for i, v in numbers.items() if v is not None}:
            numbers = {i: v for i, v in numbers.items() if i not in ("S_private", "S_government")}
        return _identities.saving_and_investment(**numbers)

    made = _typed(_identities.SavingAndInvestment, text, name, fast)
    if (country is not None or year is not None or data is not None) and not {"S_private", "S_government", "I"} <= made._numbers.keys():
        raise ValueError("The data set S_private, S_government, and I. Type these three as numbers, such as S_private = 18, S_government = -3, I = 20, and leave out Y, C, G, and T.")
    return _typed(_identities.SavingAndInvestment, text, name, fast, country=country, year=year, data=data)


def taylor_rule(text: str, name: str = "Islandia", country: str | None = None, year: int | None = None, inflation: str | None = None, data: object = None) -> Model:
    """The policy rule of a central bank, typed by you.

    pm.learn.taylor_rule('''
        pi = 4, Y_tilde = 0
        r_bar = 2, pi_bar = 2, m = 0.5, x = 0.5
        R = r_bar + m (pi - pi_bar) + x Y_tilde
        i = R + pi
    ''').plot()

    `.check()` compares each line with pm.taylor_rule.

    With country="United States", the data replace your numbers for pi and Y_tilde. year, inflation, and data work as in pm.taylor_rule.
    """
    return _typed(_taylor.TaylorRule, text, name, _taylor.taylor_rule, country=country, year=year, inflation=inflation, data=data)


def purchasing_power(text: str, name: str = "Islandia", country: str | None = None, year: int | None = None, data: object = None) -> Model:
    """Purchasing power parity and the real exchange rate, typed by you.

    pm.learn.purchasing_power('''
        P = 100, P_w = 92, E = 1
        RER = E P / P_w
        E_bar = P_w / P
    ''').plot()

    `.check()` compares each line with pm.purchasing_power.

    With country="Bolivia", the data replace your numbers for P and E. Then P_w = 100 is a basket for 100 dollars in the United States.
    year and data work as in pm.purchasing_power.
    """
    made = _typed(_prices.PurchasingPower, text, name, _prices.purchasing_power, country=country, year=year, data=data)
    if made.true is not None and made["P_w"] != 100:
        raise ValueError("The price of the data is the one of a basket for 100 dollars in the United States, so type P_w = 100.")
    return made


def balance_of_payments(text: str, name: str = "Islandia") -> Model:
    """The balance of payments, typed by you.

    pm.learn.balance_of_payments('''
        boats = 100, food = 60, tourist = 20, interest = 15, worker = 10    # current account
        factory = 50, forgiven = 5, euros = 40
        CA = boats - food + tourist - interest + worker
        KA = forgiven
        FA = (boats + tourist - interest + worker - factory - euros) - (food - factory - forgiven) + euros
    ''').plot()

    `.check()` compares each line with pm.balance_of_payments, where CA + KA = FA in every case.
    """
    return _typed(_external.BalanceOfPayments, text, name, _external.balance_of_payments)


def current_account(text: str, name: str = "Islandia", country: str | None = None, year: int | None = None, data: object = None) -> Model:
    """The current account and the real exchange rate, typed by you.

    pm.learn.current_account('''
        deficit = 3, f = 0, R_w = 2, terms = 0      # a tax cut, the premium, the interest rate abroad, the terms of trade
        S_bar = 20, I_bar = 26, z = -1, c = 0.25
        R = R_w + f
        S = S_bar + R - deficit
        I = I_bar - 1.5 R
        CA = S - I
        RER = 100 + (z + terms - CA) / c
    ''').plot()

    `.check()` compares each line with pm.current_account.

    With country="Bolivia", the data replace your numbers for S_bar, I_bar, and z, and `.sources()` says where they come from.
    year and data work as in pm.current_account.
    """
    return _typed(_external.CurrentAccount, text, name, _external.current_account, country=country, year=year, data=data)


def debt_run(text: str, name: str = "Islandia", country: str | None = None, year: int | None = None) -> Model:
    """A run on short-term debt, typed by you.

    pm.learn.debt_run('''
        FX = 15, STD = 30, CA = 0                   # reserves, short-term debt, current account
        cover = (FX + CA) / STD
        x_min = max(0, 1 - (FX + CA) / STD)         # share of the debt that lenders must renew
    ''').plot()

    `.check()` compares each line with pm.debt_run.

    With country="Bolivia", the data replace your three numbers, with reserves without gold. year works as in pm.debt_run.
    """
    return _typed(_external.DebtRun, text, name, _external.debt_run, country=country, year=year)


def currency_market(text: str, name: str = "Islandia") -> Model:
    """The market for a currency, typed by you.

    pm.learn.currency_market('''
        fall = 20, E_fix = 0.92, FX = 1840          # fall in demand, fixed rate, reserves
        E_float = E_fix - fall / 200
        bought = fall
        lost = E_fix bought                         # reserves that leave in one day
        days = FX / lost
    ''').plot()

    `.check()` compares each line with pm.currency_market.
    """
    return _typed(_external.CurrencyMarket, text, name, _external.currency_market)


def reserves_and_credit(text: str, name: str = "Islandia") -> Model:
    """The balance sheet of a central bank, typed by you.

    pm.learn.reserves_and_credit('''
        M = 100, DC = 40, g_DC = 0.15, g_M = 0      # money, domestic credit, and their growth rates
        FX = max(0, M - DC)
        ΔM = (exp(g_M) - 1) M
        ΔDC = (exp(g_DC) - 1) DC
        years_left = ln(max(1, M / DC)) / max(0, g_DC - g_M)
    ''').plot()

    `.check()` compares each line with pm.reserves_and_credit.
    """
    return _typed(_external.ReservesAndCredit, text, name, _external.reserves_and_credit)


def exchange_rate_regime(text: str, name: str = "Islandia") -> Model:
    """A fixed or a flexible exchange rate, typed by you: the regime with the smaller loss is the better one.

    pm.learn.exchange_rate_regime('''
        shock = 3, k = 4, w = 0.25, nu = 0.5, partner = 1
        inflation = w k / nu
        loss_flexible = inflation^2 + w k^2 + shock^2 × w nu^2 / (nu^2 + w)
        loss_fixed = partner^2 + w (partner^2 / nu^2 + shock^2 + k^2)
    ''').plot()

    `.check()` compares each line with pm.exchange_rate_regime.
    """
    return _typed(_external.ExchangeRateRegime, text, name, _external.exchange_rate_regime)


def is_lm(text: str, name: str = "Islandia") -> Model:
    """The IS-LM model, typed by you.

    pm.learn.is_lm('''
        a = 4, m = 0, u = 0, e = 0                  # demand, money, demand for money, exchange rate
        b_i = 1, b_e = 1/3, b_y = 0.25, psi = 2
        Y_tilde = (a - b_e e + (b_i / psi) (m - u)) / (1 + b_y + b_i / psi)
        i = (Y_tilde - m + u) / psi
    ''').plot()

    With a central bank that keeps its interest rate, type i = 0 as a number, and find Y_tilde and the money that this needs:

        Y_tilde = (a - b_i i - b_e e) / (1 + b_y)
        m = Y_tilde - psi i + u

    `.check()` compares each line with pm.is_lm.
    """

    typed = _chosen(_mundell.ISLM, text, "m", "i")

    def fast(**numbers) -> Model:
        """The central bank chooses the one that is a number here, and the other one is a result."""
        return _mundell.is_lm(bank="fixed rate" if "i" in typed else "fixed money", **{i: v for i, v in numbers.items() if i not in ("m", "i") or i in typed})

    return _typed(_mundell.ISLM, text, name, fast)


def mundell_fleming(text: str, name: str = "Islandia") -> Model:
    """The Mundell-Fleming model, typed by you.

    pm.learn.mundell_fleming('''
        a = 4, e = 0, u = 0, i_w = 0, f = 0, e_e = 0    # e is a number: a fixed exchange rate
        b_i = 1, b_e = 1/3, b_y = 0.25, psi = 2
        i = i_w + f - e_e
        Y_tilde = (a - b_i i - b_e e) / (1 + b_y)
        m = Y_tilde - psi i + u                         # the central bank has to supply this money
    ''').plot()

    With a flexible exchange rate, type m = 0 as a number, and find e:

        i = i_w + f - e_e
        Y_tilde = m - u + psi i
        e = (a - b_i i - (1 + b_y) Y_tilde) / b_e

    `.check()` compares each line with pm.mundell_fleming.
    """

    typed = _chosen(_mundell.MundellFleming, text, "m", "i", "e")

    def fast(**numbers) -> Model:
        """A typed exchange rate is a fixed one, and a letter that the text finds is no number for the short form."""
        return _mundell.mundell_fleming("fixed" if "e" in typed else "flexible", **{i: v for i, v in numbers.items() if i not in ("m", "i", "e") or i in typed})

    return _typed(_mundell.MundellFleming, text, name, fast)


def overshooting(text: str, name: str = "Islandia") -> Model:
    """The exchange rate overshoots, typed by you.

    pm.learn.overshooting('''
        m = 4, n = 3, psi = 2                       # more money, years until prices adjust, sensitivity of the demand for money
        i = -m / psi
        e_end = -m
        e_today = -m (1 + n / psi)
        too_much = e_today - e_end
    ''').plot()

    `.check()` compares each line with pm.overshooting.
    """
    return _typed(_mundell.Overshooting, text, name, _mundell.overshooting)


def speculative_attack(text: str, name: str = "Islandia") -> Model:
    """A speculative attack, typed by you.

    pm.learn.speculative_attack('''
        M = 100, DC = 40, g_DC = 0.15, psi = 2
        T_end = ln(M / DC) / g_DC                   # when the reserves would end without an attack
        T = max(0, T_end - psi)                     # when the attack comes
        lost = M - DC exp(g_DC T)
    ''').plot()

    `.check()` compares each line with pm.speculative_attack.
    """
    return _typed(_crises.SpeculativeAttack, text, name, _crises.speculative_attack)


def defend_or_quit(text: str, name: str = "Islandia") -> Model:
    """A government that defends its fixed exchange rate or gives it up, typed by you.

    pm.learn.defend_or_quit('''
        a = -3, delta = 5, q = 5, b_i = 1, b_y = 0.25
        Y_trust = a / (1 + b_y)
        Y_fear = (a - b_i delta) / (1 + b_y)
        doomed = -(1 + b_y) q
        safe = doomed + b_i delta
    ''').plot()

    `.check()` compares each line with pm.defend_or_quit.
    """
    return _typed(_crises.DefendOrQuit, text, name, _crises.defend_or_quit)


def sudden_stop(text: str, name: str = "Islandia", country: str | None = None, year: int | None = None, data: object = None) -> Model:
    """A sudden stop of foreign lending, typed by you.

    pm.learn.sudden_stop('''
        s = 3, b_y = 0.25, b_k = 0, b_e = 1/3, b_i = 1, psi = 2
        Y_fixed = -s / (b_y + b_k (1 + b_y) / b_i)  # output with a fixed exchange rate
        Y_money = s / (1 + (b_i + b_k) / psi)       # output with a flexible one, and fixed money
        e_money = -(1 + b_y + b_i / psi) Y_money / b_e
    ''').plot()

    `.check()` compares each line with pm.sudden_stop.

    With country="Mexico" and year=1995, the data replace your number for s. year and data work as in pm.sudden_stop.
    """
    return _typed(_crises.SuddenStop, text, name, _crises.sudden_stop, country=country, year=year, data=data)


def required_depreciation(text: str, name: str = "Islandia", country: str | None = None) -> Model:
    """The real depreciation that a sudden stop requires, typed by you.

    pm.learn.required_depreciation('''
        omega = 0.66, strength = 0.4
        x = (1 - omega) / strength
        fall = 100 x / (1 + x)
    ''').plot()

    `.check()` compares each line with pm.required_depreciation. With country="Chile", the published number replaces yours for omega.
    """
    return _typed(_crises.RequiredDepreciation, text, name, _crises.required_depreciation, country=country)


def debt_in_foreign_money(text: str, name: str = "Islandia") -> Model:
    """Debts in foreign money, typed by you.

    pm.learn.debt_in_foreign_money('''
        d = 0.6, z = 2, i = 0, beta = 0.75, phi = 0.75, h = 3, f_max = 8
        n = 3, b_e = 1/3, b_i = 1, b_y = 0.25
        e_calm = n i - z
        Y_calm = (-b_i i - (b_e - beta d) e_calm) / (1 + b_y)
        e_crisis = n (i - f_max) - z
        Y_crisis = (-b_i (i + f_max) - (b_e - beta d) e_crisis) / (1 + b_y)
        critical = b_e / beta
    ''').plot()

    `.check()` compares each line with pm.debt_in_foreign_money.
    """
    return _typed(_crises.DebtInForeignMoney, text, name, _crises.debt_in_foreign_money)
