"""The world economy: trade, the accounts with other countries, and the value of currencies."""

from __future__ import annotations

from dataclasses import replace

import pandas as pd

from pymacro102._data import PENN as PENN_RATES
from pymacro102._facts import find, listed, match, world
from pymacro102._groups import members
from pymacro102._live import Graph
from pymacro102._look import axis
from pymacro102._words import capital, show, suggest, the
from pymacro102.facts._ask import What
from pymacro102.facts._files import File, Library, bolivia
from pymacro102.facts._lines import Lines
from pymacro102.facts._sources import BEA, FED, PENN, WDI, WEO

US = "United States"


def _penn_balance(t: pd.DataFrame) -> pd.DataFrame:
    """The trade balance as what is left of GDP after consumption, investment, and government, all at international prices."""
    own = 100 * (1 - t.csh_c - t.csh_i - t.csh_g)
    us = t[t.iso3 == "USA"].set_index("year").cgdpo
    return t.assign(own=own, of_us=own * t.cgdpo / t.year.map(us))


def _value(t: pd.DataFrame) -> pd.DataFrame:
    """Dollars for one unit of the currency. The series of Zimbabwe joins three currencies, so it has no meaning over the years."""
    return _with_dollar(t[t.iso3 != "ZWE"].assign(value=1 / t.per_usd_eop), "year", "value")


def _with_dollar(t: pd.DataFrame, time: str, column: str) -> pd.DataFrame:
    """One dollar costs one dollar, so that the dollar can stand against the other currencies too."""
    if US in set(t.country):
        return t
    return pd.concat([t, pd.DataFrame({"country": US, time: sorted(t[time].unique()), column: 1.0})], ignore_index=True)


def _monthly(t: pd.DataFrame) -> pd.DataFrame:
    return _with_dollar(t, "date", "per_usd")


TRADE_US = File("ch19/fig19-1.csv", {"exports_share": "exports", "imports_share": "imports"}, BEA, country=US)
TRADE = File("ch19/wdi_trade.csv", {"exports": "exports", "imports": "imports", "trade_balance": "trade_balance"}, WDI)
EXPORTS_AND_IMPORTS = {
    "exports": What("exports", "exports", "percent of GDP", (TRADE_US, TRADE)),
    "imports": What("imports", "imports", "percent of GDP", (TRADE_US, TRADE)),
}
PENN_TRADE = File("ch19/pwt_trade_world.csv", {"own": "balance_own", "of_us": "balance_us"}, PENN, shape=_penn_balance)
LEFT = "It is what is left of GDP after consumption, investment, and government, at the international prices of the Penn World Table."
BALANCE = {
    "national prices": What("trade_balance", "trade balance", "percent of GDP", (File("ch19/fig19-2.csv", {"trade_balance_pct_gdp": "trade_balance"}, BEA, country=US), TRADE), note="The trade balance is exports minus imports, and a number below zero is a deficit."),
    "international prices": What("balance_own", "trade balance at international prices", "percent of GDP, of its own GDP", (PENN_TRADE,), label="share of its own GDP", note=f"A number below zero is a deficit. {LEFT}"),
    "GDP of the United States": What("balance_us", "trade balance in percent of the GDP of the United States", "percent of GDP, of the United States", (PENN_TRADE,), label="share of the GDP of the United States", note=f"A number below zero is a deficit. {LEFT}"),
}  # fmt: skip
DEFICITS_US = File("ch19/fig19-5.csv", {"budget_deficit_pct_gdp": "budget_deficit", "trade_deficit_pct_gdp": "trade_deficit", "investment_pct_gdp": "investment"}, BEA, country=US, note="The budget is the one of the federal government, and investment is private.")
DEFICITS_WORLD = File("ch19/twin_deficits_world.csv", {"budget_deficit": "budget_deficit", "trade_deficit": "trade_deficit", "investment": "investment"}, f"{WEO}; {WDI}", note="The budget is about all levels of government, and investment is private and public.")
ABOVE = "A deficit is above zero here, and a surplus is below zero."
DEFICITS = {
    "budget deficit": What("budget_deficit", "budget deficit", "percent of GDP", (DEFICITS_US, DEFICITS_WORLD), note=ABOVE),
    "trade deficit": What("trade_deficit", "trade deficit", "percent of GDP", (DEFICITS_US, DEFICITS_WORLD), note=ABOVE),
    "investment": What("investment", "investment", "percent of GDP", (DEFICITS_US, DEFICITS_WORLD)),
}
CURRENT_ACCOUNT = What("current_account", "current account", "percent of GDP", (File("ch20/current_account_imf.csv", {"ca_gdp": "current_account"}, WEO),), note="A number below zero is a deficit: the country borrows from other countries, or it sells assets to them.")  # fmt: skip
NET_ASSETS = What("net_foreign_assets", "net foreign assets", "percent of GDP", (
    File("ch19/fig19-6.csv", {"niip_pct_gdp": "net_foreign_assets"}, BEA, country=US),
    File("ch19/niip_world.csv", {"niip": "net_foreign_assets"}, "External Wealth of Nations (Lane and Milesi-Ferretti)", kept=False),
), note="This is what a country owns abroad minus what it owes, at the end of the year. Below zero, the country is a net debtor.")  # fmt: skip
CURRENCY = {
    "price": What("price", "price of one US dollar", "national currency for one US dollar", (
        File("ch20/fx_monthly.csv", {"per_usd": "price"}, FED, shape=_monthly, note="Each number is the average of a month."),
        File("ch20/fig20-6.csv", {"gbp_per_usd": "price"}, "MeasuringWorth, dollar-pound exchange rate", kept=False, country="United Kingdom"),
        bolivia("ch20", {"fx_monthly": "price"}, "Banco Central de Bolivia, through the IMF"),
        Library({"exchange_rate": "price"}, PENN_RATES, note="Each number is the average of a year."),
        File("ch20/fx_history.csv", {"per_usd": "price"}, "Macrohistory Database (Jordà, Schularick, and Taylor)", kept=False),
    ), "amount"),
    "value": What("value", "value of the currency", "US dollars for one unit of the currency", (
        File("ch20/fx_crises.csv", {"value": "value"}, "International Monetary Fund, exchange rates", kept=False, shape=_value, note="Each number is the rate at the end of a year."),
    ), "amount"),
}  # fmt: skip
OTHERS = {"us dollar": US, "dollar": US, "euro": "Euro area", "yen": "Japan", "pound": "United Kingdom", "yuan": "China", "renminbi": "China", "won": "South Korea", "real": "Brazil", "rupee": "India", "swiss franc": "Switzerland", "franc": "Switzerland", "boliviano": "Bolivia"}
REAL_RATE = What("real_exchange_rate", "real exchange rate", "United States = 1", (File("ch20/rer_pwt.csv", {"rer": "real_exchange_rate"}, PENN),), "ratio", note="This is the price of the same goods in the country, compared with their price in the United States. A higher number means that the country is more expensive.")  # fmt: skip


def exports_and_imports(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, data=None) -> Lines:
    """Exports and imports of goods and services, in percent of GDP.

    measure: "exports" or "imports" alone, to compare countries.

    pm.facts.exports_and_imports("Bolivia")
    pm.facts.exports_and_imports(["Bolivia", "Chile", "Japan"], measure="exports", start=1990)
    pm.facts.exports_and_imports("all", measure="imports", by="region", start=1990)
    """
    return Lines("exports_and_imports", locals(), EXPORTS_AND_IMPORTS, [US], 1950, several=list(EXPORTS_AND_IMPORTS), topic="exports and imports", model='open_economy(country="Bolivia")', story="When did imports pass exports?" if measure is None else "How much does the country trade with others, and when did that change?")


def trade_balance(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, data=None) -> Lines:
    """The trade balance: exports minus imports, in percent of GDP.

    year: one year, or the average of a period in round brackets, such as year=(2000, 2023).
    measure: "national prices" is the usual one. "international prices" uses the Penn World Table, and "GDP of the United States" compares the size of the balance with one large economy.

    pm.facts.trade_balance(["Bolivia", "Chile", "Peru"], start=1990)
    pm.facts.trade_balance(["China", "Germany", "Bolivia"], year=(2000, 2023), measure="international prices")
    pm.facts.trade_balance(["China", "Germany", "Japan"], year=2023, measure=["international prices", "GDP of the United States"])
    """
    return Lines("trade_balance", locals(), BALANCE, [US], 1950, topic="trade balance", model='open_economy(country="Bolivia")', story="Which years have a surplus, and which ones a deficit?" if year is None else "Which countries have a surplus, and which ones a deficit?")


def budget_and_trade_deficits(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, data=None) -> Lines:
    """The budget deficit of the government and the trade deficit, in percent of GDP.

    measure: "budget deficit", "trade deficit", or "investment", or a list of them. One of them alone can compare countries.

    pm.facts.budget_and_trade_deficits("Bolivia")
    pm.facts.budget_and_trade_deficits(measure=["budget deficit", "trade deficit", "investment"])
    pm.facts.budget_and_trade_deficits(["Bolivia", "Peru"], measure="budget deficit", start=2000)
    """
    return Lines("budget_and_trade_deficits", locals(), DEFICITS, [US], several=["budget deficit", "trade deficit"], topic="budget deficit and trade deficit" if not isinstance(measure, (list, tuple)) else "", model='open_economy(country="Bolivia")', story="In which years do the two deficits move together, and in which ones do they not?")


def current_account(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, data=None) -> Lines:
    """The current account in percent of GDP: trade, income from abroad, and transfers.

    year: one year, a list of years, or averages of periods in round brackets, such as year=[(1993, 1997), (2003, 2007)].

    pm.facts.current_account(["Bolivia", "Chile", "Peru"], start=1990)
    pm.facts.current_account("euro area", country="Greece", year=(2003, 2007))
    """
    return Lines("current_account", locals(), CURRENT_ACCOUNT, ["Greece", "Ireland", "Italy", "Portugal", "Spain", "Germany"], year=[(1993, 1997), (2003, 2007), (2008, 2011), (2021, 2025)], model='open_economy(country="Bolivia")', story="Which countries borrowed from abroad before 2008, and what came after?" if countries is None and country is None else "Does the country lend to others or borrow from them, and since when?")


def net_foreign_assets(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, data=None) -> Lines:
    """What a country owns abroad minus what it owes, in percent of GDP.

    pm.facts.net_foreign_assets(["Bolivia", "Japan"])
    pm.facts.net_foreign_assets("G7", year=2023)
    """
    return Lines("net_foreign_assets", locals(), NET_ASSETS, [US], model='foreign_debt(country="Bolivia")', story="Is the country a creditor or a debtor of the world, and since when?")


def _only(countries: object, country: object) -> str | None:
    """The name of the only country of the call."""
    typed = countries if countries is not None else country
    typed = typed[0] if isinstance(typed, (list, tuple)) and len(typed) == 1 else typed
    return match(typed, world()) if isinstance(typed, str) else None


def _currency(country: str) -> str:
    """The word for one unit: US dollar, euro, yen."""
    word = next((k for k, v in OTHERS.items() if v == country), None)
    return "Swiss franc" if word == "swiss franc" else "US dollar" if country == US else word or f"unit of the currency of {the(country)}"


class Currency(Lines):
    """The value of a currency against another one."""

    def __init__(self, *args, against: str, measure: str, **more):
        self.other, self.for_value = against, measure == "value"
        if (wrong := str(args[1]["form"]).lower().split(" ")[0]) in ("relative", "change", "changes"):
            why = "a rate has a meaning of its own in each country, so its level does not compare them" if wrong == "relative" else "the size of a change depends on the currency, and growth in percent does not"
            raise ValueError(f'{capital(why)}. Try form="{"index" if wrong == "relative" else "growth"}".')
        super().__init__(*args, **more)

    def _read(self, table: pd.DataFrame, start: object, end: object, as_book: bool) -> None:
        if self.form in ("level", "log") and (self.people.words or self.by in ("region", "income")):
            raise ValueError('One unit is worth very different amounts in different currencies, so the levels of a whole group say nothing. Try form="index" or form="growth".')
        if not self.own:
            column = self.what.column
            base = table[table.country == self.other].set_index("time")[column]
            if self.other != US:
                if base.empty:
                    raise ValueError(f"These data have no currency of {the(self.other)}. For {listed([the(i) for i in self.people.names[:3]])}, try against=\"dollar\".")
                table = table.assign(**{column: table[column] / table.time.map(base)}).dropna(subset=[column])
        super()._read(table, start, end, as_book)

    def _number(self, v: float) -> str:
        if self.form not in ("level", "log"):
            return super()._number(v)
        return show(float(f"{v:.3g}")) if v >= 1e-5 else "less than 0.00001"

    @property
    def _other_word(self) -> str:
        return _currency(self.other)

    @property
    def unit(self) -> str:
        if self.form in ("level", "log"):
            return f"{self._other_word}s for one unit of the currency" if self.for_value else f"national currency for one {self._other_word}"
        return super().unit

    @property
    def title(self) -> str:
        name = "The value of the currency" if self.for_value else f"The price of one {self._other_word} in the currency"
        t = {"growth": f"Growth of {name[:1].lower() + name[1:]}"}.get(self.form, name)
        places = f" of {listed([the(i) for i in self.levels_of])}" if len(self.levels_of) <= 3 else f" of {len(self.levels_of)} countries"
        return t + places + (f" in {self._other_word}s" if self.for_value else "") + {"region": " by region", "income": " by income group", "decade": " by decade"}.get(self.by or "", "")

    @property
    def _axis_name(self) -> str:
        return capital(self.unit) + (", ratio scale" if self.form == "log" else "") if self.form in ("level", "log") else super()._axis_name

    def _said(self) -> str:
        if self.form == "growth":
            return f"{super()._said()} {'Growth below zero' if self.for_value else 'Growth above zero'} means that the currency became weaker."
        meaning = f"A lower number means a weaker currency: it buys fewer {self._other_word}s." if self.for_value else f"A higher number means a weaker currency: one {self._other_word} costs more of it."
        return f"{super()._said()} {meaning}"

    def _few(self) -> Graph:
        """Two currencies of very different size, such as yen and euros, get an axis each."""
        g = super()._few()
        top = self.path.max()
        if self.form != "level" or self.path.shape[1] != 2 or self.by or max(top) < 8 * min(top):
            return g
        p = g._picture
        for n, side in enumerate(("yaxis", "yaxis2")):
            name, color = self.path.columns[n], p.data[n]["line"]["color"]
            more = {"overlaying": "y", "side": "right", "showgrid": False} if n else {}
            p.layout[side] = axis(f"{name}: currency for one {self._other_word}" if not self.for_value else name, range=[0, float(f"{1.06 * top.iloc[n]:.4g}")], tickformat=",.3~g", tickmode="auto", **more)
            p.layout[side]["title"]["font"] = {"color": color}
        p.data[1]["yaxis"] = "y2"
        p.layout["margin"] |= {"r": 64}
        p.subtitle = f"{self.path.columns[0]} on the left axis, and {the(self.path.columns[1])} on the right axis"
        return g


def currency_value(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure="price", against="dollar", data=None) -> Lines:
    """The exchange rate over the years: how much of the currency one dollar costs.

    measure: "price" is the price of one dollar in the currency, and "value" the value of the currency in dollars, at the end of each year.
    against: the other currency, "dollar", "euro", "yen", or the name of a country.

    pm.facts.currency_value("Bolivia")
    pm.facts.currency_value(["Japan", "United Kingdom"], against="euro", form="index", start=2000)
    pm.facts.currency_value(["Argentina", "Mexico"], measure="value", form="index", start=1991)
    """
    typed = locals()
    if not isinstance(against, str):
        raise ValueError(f'against is the name of a currency or of a country, such as against="euro", and not {against!r}.')
    word = " ".join(against.lower().split()).removesuffix("s")
    other = OTHERS.get(word) or ("Euro area" if word == "euro area" else find(against, world()))
    if isinstance(countries, str) and countries.lower().strip() in ("euro area", "eurozone", "euro"):
        typed["countries"] = ["Euro area"]  # one currency
    kind = "value" if str(measure).lower().strip() == "value" else "price"
    if other == US and _only(countries, country) == US:
        raise ValueError('One dollar always costs one dollar. Try against="euro".')
    name = _currency(other)
    files = tuple(f for f in CURRENCY["price"].files if other == US or (f.kept or f.country) and other in f.names())  # both currencies have to be in one file
    if not files:
        raise ValueError(f"These data have no currency of {the(other)}. Try against=\"dollar\".")
    whats = {"price": replace(CURRENCY["price"], files=files, name=f"price of one {name}", unit=f"national currency for one {name}"), "value": replace(CURRENCY["value"], unit=f"{name}s for one unit of the currency")}
    return Currency("currency_value", typed, whats, ["Japan", "Euro area"], 1971, model='exchange_rate(country="Japan")', story="When did the currency become weaker, and how fast?", shade=False, against=other, measure=kind)


def real_exchange_rate(countries=None, *, country=None, start=None, end=None, year=None, form="index", by=None, data=None) -> Lines:
    """The exchange rate after prices: how expensive a country is, compared with the United States.

    form: "index" compares the years of a country, and "level" compares countries, with the United States = 1. One year alone always has the level.

    pm.facts.real_exchange_rate(["Bolivia", "Japan"], start=1990)
    pm.facts.real_exchange_rate("OECD", country="Japan", year=2023, form="level")
    """
    typed = locals()
    if year is not None and str(form).lower() == "index" and isinstance(year, (int, tuple)):
        typed["form"] = "level"  # one year has nothing to compare an index with
    return Lines("real_exchange_rate", typed, REAL_RATE, ["Japan"], 1971, model='exchange_rate(country="Japan")', story="When was the country expensive, and when did it become cheaper?" if year is None else "Which countries are expensive, and are they rich?")


COINS = {"dollar": ("USD", "United States"), "euro": ("EUR", "Euro area"), "pound": ("GBP", "United Kingdom"), "yen": ("JPY", "Japan"), "yuan": ("CNY", "China")}
BIG_MAC_SOURCE = "The Economist, Big Mac index, CC BY 4.0"
BIG_MAC = File("big_mac.csv", {f"{c}_{k}": f"{c}_{k}" for c, _ in COINS.values() for k in ("raw", "adjusted")} | {"dollar_price": "dollar_price"}, BIG_MAC_SOURCE, library=True,
               shape=lambda t: t.assign(**{i: 100 * t[i] for i in t if i.endswith(("_raw", "_adjusted"))}))  # fmt: skip
NEW_WAY = "Since July 2022, the price of the United States comes from McDonald's itself, and before it was the average of four cities."


class BigMac(Lines):
    """The Big Mac index: zero is the same price as in the other country."""

    coin, kind_of_index = "dollar", "raw"

    @property
    def _axis_name(self) -> str:
        return super()._axis_name if self.what.kind != "rate" else f"{capital(self.kind_of_index)} index against the {self.coin} (percent)"

    def _draw(self, country: str | None = None) -> Graph:
        return self._with_sign(super()._draw, country)

    def _draw_bars(self, country: str | None = None) -> Graph:
        return self._with_sign(super()._draw_bars, country)

    def _with_sign(self, draw, country: str | None) -> Graph:
        """A graph with a list of countries has no room for the whole text, so its question says what the sign means."""
        usual = self.story
        if self._crowd and self.what.kind == "rate":
            self.story = f"Above zero, a currency is overvalued against the {self.coin} by this measure, and below zero, it is undervalued."
        made = draw(country)
        self.story = usual
        return made


def big_mac_index(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure="raw", against="dollar", data=None) -> Lines:
    """The Big Mac index over the years: how far the price of a Big Mac is from its price in the United States, in percent.

    measure: "raw" compares the prices, "adjusted" also takes into account that prices are lower in poor countries, and "price" is the price in dollars.
    against: the currency of the comparison, "dollar", "euro", "pound", "yen", or "yuan".

    pm.facts.big_mac_index(["Japan", "South Korea", "Argentina"])
    pm.facts.big_mac_index(["Japan", "South Korea"], measure="adjusted", start=2010)
    pm.facts.big_mac_index("all", year=2026)
    """
    typed = locals()
    coin = " ".join(str(against).lower().split()).removesuffix("s")
    coin = {i.lower(): k for k, v in COINS.items() for i in v}.get(coin, coin)
    if coin not in COINS:
        raise ValueError(f"The index compares with five currencies, and {against!r} is none of them.{suggest(coin, COINS)} You can choose: {', '.join(repr(i) for i in COINS)}.")
    code, home = COINS[coin]
    word = " ".join(str(measure).lower().split())
    word = {"adjusted index": "adjusted", "raw index": "raw", "dollar price": "price"}.get(word, word)
    if word == "price" and coin != "dollar":
        raise ValueError(f'measure="price" is a price in dollars, so it goes without against=. For a comparison with {the(home)}, use measure="raw" or measure="adjusted".')
    asked = [i for i in ([countries] if isinstance(countries, str) else list(countries) if isinstance(countries, (list, tuple)) else []) + [country] if isinstance(i, str) and members(i) is None]
    here = {i.lower() for i in BIG_MAC.names()}
    if data is None and (gone := [k for i in asked if (k := match(i, world())) and k.lower() not in here]):
        if gone[0] in members("euro area")[0]:
            raise ValueError(f'The Big Mac index has one price for the whole euro area, and not one for {the(gone[0])}. Write "Euro area".')
        raise ValueError(f"The Big Mac index has no price for {listed([the(i) for i in dict.fromkeys(gone)])}. It has {len(here) - 1} countries and the euro area. pm.purchasing_power(country={gone[0]!r}) compares the prices of all goods, also for {the(gone[0])}.")
    if isinstance(countries, str) and countries.lower().strip() in ("euro area", "eurozone", "euro"):
        typed["countries"] = ["Euro area"]  # one price for the whole area
    sign = f"Above zero, a Big Mac costs more than in {the(home)}, so the currency is overvalued against the {coin} by this measure. Below zero, it is undervalued."
    india = {"India": "In India, the numbers are for a Maharaja Mac, a burger with chicken."}
    whats = {
        "raw": What(f"{code}_raw", "Big Mac index", f"percent, compared with the {coin}", (BIG_MAC,), note=f"This is the raw index. {sign} {NEW_WAY}", about=india),
        "adjusted": What(f"{code}_adjusted", "adjusted Big Mac index", f"percent, compared with the {coin}", (BIG_MAC,), note=f"This is the index adjusted for GDP per person. {sign} The Economist calculates its history again when the data on GDP change.", about=india),
        "price": What("dollar_price", "price of a Big Mac", "US dollars, at the exchange rate of the day", (BIG_MAC,), "amount", True, note=NEW_WAY, about=india),
    }  # fmt: skip
    made = BigMac.__new__(BigMac)
    made.coin, made.kind_of_index = coin, word
    made.__init__("big_mac_index", typed | {"measure": word}, whats, ["Switzerland", "Euro area", "United Kingdom", "Japan", "China"], model='exchange_rate(country="Japan")', story="Which currencies are cheap, and do they become more expensive over the years?", shade=False)
    made.typed = typed
    return made


__all__ = ["exports_and_imports", "trade_balance", "budget_and_trade_deficits", "current_account", "net_foreign_assets", "currency_value", "real_exchange_rate", "big_mac_index"]
