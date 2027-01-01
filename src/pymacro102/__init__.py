"""pymacro102: the models of intermediate macroeconomics, to learn and to simulate.

The companion library of the book "Data Science and Macroeconomic Models" (Macro 102).

Learn: type the numbers and the equations in normal mathematics.

    import pymacro102 as pm

    islandia = pm.learn.solow('''
        s = 0.4, d = 0.1, A = 1, k0 = 2.7
        y = A k^(1/3)         # output per person
        Δk = s y - d k        # net investment
    ''')
    islandia.plot()           # the graph of your own equations

Simulate: get the same results in one line.

    pm.solow(k0=2.7).plot()

Begin with .plot(), the graph with sliders. .table() shows the exact numbers.
"""

from pymacro102 import learn
from pymacro102._look import save
from pymacro102._table import data, table
from pymacro102.models.abroad import currency_peg, exchange_rate, open_economy
from pymacro102.models.accounts import development_accounting, growth_accounting
from pymacro102.models.asad import as_ad, deflationary_spiral
from pymacro102.models.businesscycle import business_cycle
from pymacro102.models.catchup import augmented_solow, convergence
from pymacro102.models.crises import (
    debt_in_foreign_money,
    defend_or_quit,
    required_depreciation,
    speculative_attack,
    sudden_stop,
)
from pymacro102.models.debt import foreign_debt, government_debt
from pymacro102.models.dsge import dsge
from pymacro102.models.estimates import estimates
from pymacro102.models.external import (
    balance_of_payments,
    currency_market,
    current_account,
    debt_run,
    exchange_rate_regime,
    reserves_and_credit,
)
from pymacro102.models.fixedcost import fixed_cost
from pymacro102.models.ideas import romer, solow_romer
from pymacro102.models.identities import gdp_expenditure, saving_and_investment
from pymacro102.models.institutions import institutions
from pymacro102.models.labor import bathtub, labor_market
from pymacro102.models.lifecycle import life_cycle
from pymacro102.models.micro import consumption, investment, stock_price
from pymacro102.models.money import fisher, growth, quantity_theory, seigniorage
from pymacro102.models.moneymarket import money_market
from pymacro102.models.mundell import is_lm, mundell_fleming, overshooting
from pymacro102.models.prices import purchasing_power
from pymacro102.models.production import production
from pymacro102.models.profile import country_profile
from pymacro102.models.relationship import relationship
from pymacro102.models.shortrun import is_curve, is_mp, okun_law, phillips_curve
from pymacro102.models.slowdown import mistaken_recession
from pymacro102.models.solow import solow
from pymacro102.models.taylor import taylor_rule
from pymacro102.models.trade import trade

__version__ = "0.10.0"
from pymacro102 import facts  # noqa: E402

__all__ = ["facts", "as_ad", "augmented_solow", "balance_of_payments", "bathtub", "business_cycle", "consumption", "convergence", "country_profile", "currency_market", "currency_peg", "current_account", "data", "debt_in_foreign_money", "debt_run", "defend_or_quit", "deflationary_spiral", "development_accounting", "dsge", "estimates", "exchange_rate", "exchange_rate_regime", "fisher", "fixed_cost", "foreign_debt", "gdp_expenditure", "government_debt", "growth", "growth_accounting", "institutions", "investment", "is_curve", "is_lm", "is_mp", "labor_market", "learn", "life_cycle", "mistaken_recession", "money_market", "mundell_fleming", "okun_law", "open_economy", "overshooting", "phillips_curve", "production", "purchasing_power", "quantity_theory", "relationship", "required_depreciation", "reserves_and_credit", "romer", "save", "saving_and_investment", "seigniorage", "solow", "solow_romer", "speculative_attack", "stock_price", "sudden_stop", "table", "taylor_rule", "trade"]


def __getattr__(word: str):
    """Python asks here only for a name that the library does not have, such as pm.solwo."""
    if word.startswith("_"):
        raise AttributeError(f"module 'pymacro102' has no attribute {word!r}")
    from pymacro102._words import suggest

    known = " It has: " + ", ".join(__all__) + "."
    raise AttributeError(f"The library has no {word!r}." + (suggest(word, __all__) or known))


def __dir__() -> list[str]:
    return [*__all__, "__version__"]  # a notebook suggests only these names
