"""The world economy: trade, the accounts with other countries, and the value of currencies."""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pandas as pd

from pymacro102._data import PENN as PENN_RATES
from pymacro102._facts import find, listed, match, world
from pymacro102._groups import members
from pymacro102._live import Graph
from pymacro102._look import axis
from pymacro102._words import capital, show, suggest, the
from pymacro102.facts._ask import What
from pymacro102.facts._careful import EURO_AREA, Careful, asked_of
from pymacro102.facts._files import File, Library, bolivia
from pymacro102.facts._lines import Lines
from pymacro102.facts._sources import BEA, FED, PENN, WDI, WEO
from pymacro102.models.truedata import numbers
from pymacro102.models.yearlines import ratio_ticks

US = "United States"


def _penn_balance(t: pd.DataFrame) -> pd.DataFrame:
    """The trade balance as what is left of GDP after consumption, investment, and government, all at international prices."""
    own = 100 * (1 - t.csh_c - t.csh_i - t.csh_g)
    us = t[t.iso3 == "USA"].set_index("year").cgdpo
    return t.assign(own=own, of_us=own * t.cgdpo / t.year.map(us))


NEW_MONEY = {"Ecuador": (2000, 25000.0, "US dollar", "sucre"), "El Salvador": (2001, 8.75, "US dollar", "colón"), "San Marino": (1999, 1936.27, "euro", "lira")}  # the year of the change, and the fixed number of old units for one new unit


def _value(t: pd.DataFrame) -> pd.DataFrame:
    """Dollars for one unit of the currency. A country that took another money keeps its old one, at the fixed rate of the change, or the line would jump by thousands of times."""
    t = t.copy()
    for country, (year, units, _, _) in NEW_MONEY.items():
        new = (t.country == country) & (t.year >= year)
        t.loc[new, "per_usd_eop"] = t.per_usd_eop[new] * units
    return _with_dollar(t.assign(value=1 / t.per_usd_eop), "year", "value")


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
BALANCE_ROSE = "Above zero, the balance rose in this time, and below zero, it fell."
BALANCE = {
    "national prices": What("trade_balance", "trade balance", "percent of GDP", (File("ch19/fig19-2.csv", {"trade_balance_pct_gdp": "trade_balance"}, BEA, country=US), TRADE), note="The trade balance is exports minus imports. A number below zero is a deficit.", note_change=f"The trade balance is exports minus imports. {BALANCE_ROSE}"),
    "international prices": What("balance_own", "trade balance at international prices", "percent of GDP, the one of the country itself", (PENN_TRADE,), label="share of its own GDP", note=f"A number below zero is a deficit. {LEFT}", note_change=f"{BALANCE_ROSE} {LEFT}"),
    "GDP of the United States": What("balance_us", "trade balance in percent of the GDP of the United States", "percent of GDP, the one of the United States", (PENN_TRADE,), label="share of the GDP of the United States", note=f"A number below zero is a deficit. {LEFT}", note_change=f"{BALANCE_ROSE} {LEFT}"),
}  # fmt: skip
DEFICITS_US = File("ch19/fig19-5.csv", {"budget_deficit_pct_gdp": "budget_deficit", "trade_deficit_pct_gdp": "trade_deficit", "investment_pct_gdp": "investment"}, BEA, country=US)
DEFICITS_WORLD = File("ch19/twin_deficits_world.csv", {"budget_deficit": "budget_deficit", "trade_deficit": "trade_deficit", "investment": "investment"}, f"{WEO}; {WDI}")
ABOVE = "A deficit is above zero here, and a surplus is below zero."
WORSE = "Above zero, the deficit rose in this time, or the surplus fell."
DEFICITS = {
    "budget deficit": What("budget_deficit", "budget deficit", "percent of GDP", (DEFICITS_US, DEFICITS_WORLD), note=ABOVE, note_change=WORSE),
    "trade deficit": What("trade_deficit", "trade deficit", "percent of GDP", (DEFICITS_US, DEFICITS_WORLD), note=ABOVE, note_change=WORSE),
    "investment": What("investment", "investment", "percent of GDP", (DEFICITS_US, DEFICITS_WORLD)),
}
WHOSE_DEFICIT = {  # file: whose budget, and whose investment
    DEFICITS_US: ("The budget is the one of the federal government.", "Investment is the one of companies and households."),
    DEFICITS_WORLD: ("The budget is about all levels of government.", "Investment is private and public."),
}
CURRENT_ACCOUNT = What("current_account", "current account", "percent of GDP", (File("ch20/current_account_imf.csv", {"ca_gdp": "current_account"}, WEO),), note="A number below zero is a deficit: the country borrows from other countries, or it sells assets to them.", note_change="Above zero, the current account rose in this time, and below zero, it fell.")  # fmt: skip
NET_ASSETS = What("net_foreign_assets", "net foreign assets", "percent of GDP", (
    File("ch19/fig19-6.csv", {"niip_pct_gdp": "net_foreign_assets"}, BEA, country=US),
    File("ch19/niip_world.csv", {"niip": "net_foreign_assets"}, "External Wealth of Nations (Lane and Milesi-Ferretti)", kept=False),
), note="This is what a country owns abroad minus what it owes, at the end of the year. A number below zero means that it owes more than it owns.", note_change="This is what a country owns abroad minus what it owes, at the end of the year. Above zero, it rose in this time, and below zero, it fell.")  # fmt: skip
PENN_PRICES = Library({"exchange_rate": "price"}, PENN_RATES, note="Each number is the average of a year. All years are in the currency of today, also the ones in which the country had another one.")
CURRENCY = {
    "price": What("price", "price of one US dollar", "national currency for one US dollar", (
        File("ch20/fx_monthly.csv", {"per_usd": "price"}, FED, shape=_monthly, note="Each number is the average of a month."),
        File("ch20/fig20-6.csv", {"gbp_per_usd": "price"}, "MeasuringWorth, dollar-pound exchange rate", kept=False, country="United Kingdom", note="Each number is the average of a year."),
        bolivia("ch20", {"fx_monthly": "price"}, "Banco Central de Bolivia, through the IMF", note="Each number is the average of a month. This is the official rate, and it can be far from the one on the street. The years before 1987 are in the bolivianos of today: one of them is one million of the old pesos."),
        PENN_PRICES,
        File("ch20/fx_history.csv", {"per_usd": "price"}, "Macrohistory Database (Jordà, Schularick, and Taylor)", kept=False, note="Since 1971, each number is the rate at the end of a year. Countries with the euro have their own old currency in every year."),
    ), "amount"),
    "value": What("value", "value of the currency", "US dollars for one unit of the currency", (
        File("ch20/fx_crises.csv", {"value": "value"}, "International Monetary Fund, exchange rates", kept=False, shape=_value, note="Each number is the rate at the end of a year."),
    ), "amount"),
}  # fmt: skip
OTHERS = {"us dollar": US, "dollar": US, "euro": "Euro area", "yen": "Japan", "pound": "United Kingdom", "yuan": "China", "renminbi": "China", "won": "South Korea", "real": "Brazil", "rupee": "India", "swiss franc": "Switzerland", "franc": "Switzerland", "boliviano": "Bolivia"}
REAL_RATE = What("real_exchange_rate", "real exchange rate", "United States = 1", (File("ch20/rer_pwt.csv", {"rer": "real_exchange_rate"}, PENN),), "ratio", note="This is the price of the same goods in the country, compared with their price in the United States. A higher number means that the country is more expensive.")  # fmt: skip


def exports_and_imports(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines:
    """Exports and imports of goods and services, in percent of GDP.

    measure: "exports" or "imports" alone, to compare countries
    form: "level", or "change" for the change in percentage points from one year to the next
    data: your own table with the columns country, year, exports, and imports, in percent of GDP

    pm.facts.exports_and_imports("Bolivia")
    pm.facts.exports_and_imports(["Bolivia", "Chile", "Japan"], measure="exports", start=1990)
    pm.facts.exports_and_imports("all", measure="imports", by="region", start=1990)
    """
    typed = locals()
    story = "Which countries trade much with others, and are they small or large?" if year is not None else "When did imports pass exports?" if measure is None else "How much does the country trade with others, and when did that change?"
    return Careful("exports_and_imports", typed, EXPORTS_AND_IMPORTS, [US], 1950, several=list(EXPORTS_AND_IMPORTS), topic="exports and imports", model='open_economy(country="Bolivia")', story=asked_of(story, typed))


class Balance(Careful):
    """The same balance as a share of two different GDPs, and the title says what the shares are about."""

    @property
    def title(self) -> str:
        t = super().title
        first = "Share of its own GDP"
        return t.replace(first, "Trade balance as a share of its own GDP") if t.startswith(first) else f"Trade balance as a {t[:1].lower() + t[1:]}" if t.startswith("Share") else t


def trade_balance(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines:
    """The trade balance: exports minus imports, in percent of GDP. Below zero, it is a deficit.

    year: one year, or the average of a period in round brackets, such as year=(2000, 2023)
    measure: "national prices" is the usual one. "international prices" uses the Penn World Table, and "GDP of the United States" compares the size of the balance with one large economy. A list of the last two shows both.
    form: "level", or "change" for the change in percentage points from one year to the next
    data: your own table with the columns country, year, and trade_balance, in percent of GDP

    pm.facts.trade_balance(["Bolivia", "Chile", "Peru"], start=1990)
    pm.facts.trade_balance(["China", "Germany", "Bolivia"], year=(2000, 2023), measure="international prices")
    pm.facts.trade_balance(["China", "Germany", "Japan"], year=2023, measure=["international prices", "GDP of the United States"])
    """
    typed = locals()
    story = "Which years have a surplus, and which ones a deficit?" if year is None else "Which countries have a surplus, and which ones a deficit?"
    return Balance("trade_balance", typed, BALANCE, [US], 1950, topic="trade balance", model='open_economy(country="Bolivia")', story=asked_of(story, typed))


def _whose_deficit(f: Lines) -> str:
    """Whose budget and whose investment, but only for what is in the graph."""
    found = [w.column for w in f.whats]
    return " ".join(text for column, text in zip(("budget_deficit", "investment"), WHOSE_DEFICIT.get(f.file, ("", "")), strict=True) if column in found)


def budget_and_trade_deficits(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines:
    """The budget deficit of the government and the trade deficit, in percent of GDP. A deficit is above zero here.

    measure: "budget deficit", "trade deficit", or "investment", or a list of them. One of them alone can compare countries.
    form: "level", or "change" for the change in percentage points from one year to the next
    data: your own table with the columns country, year, budget_deficit, and trade_deficit, in percent of GDP

    pm.facts.budget_and_trade_deficits("Bolivia")
    pm.facts.budget_and_trade_deficits(measure=["budget deficit", "trade deficit", "investment"])
    pm.facts.budget_and_trade_deficits(["Bolivia", "Peru"], measure="budget deficit", start=2000)
    """
    typed = locals()
    story = "Which countries have a large deficit?" if year is not None or isinstance(measure, str) else "In which years do the two deficits move together, and in which ones do they not?"
    return Careful("budget_and_trade_deficits", typed, DEFICITS, [US], several=["budget deficit", "trade deficit"], topic="budget deficit and trade deficit" if not isinstance(measure, (list, tuple)) else "", model='open_economy(country="Bolivia")', story=story, tell=_whose_deficit)


def current_account(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """The current account in percent of GDP: trade, income from abroad, and transfers. Below zero, the country borrows from others or sells assets to them.

    year: one year, a list of years, or averages of periods in round brackets, such as year=[(1993, 1997), (2003, 2007)]
    form: "level", or "change" for the change in percentage points from one year to the next
    data: your own table with the columns country, year, and current_account, in percent of GDP

    pm.facts.current_account(["Bolivia", "Chile", "Peru"], start=1990)
    pm.facts.current_account("euro area", country="Greece", year=(2003, 2007))
    """
    typed = locals()
    usual = all(i is None for i in (countries, country, start, end, year))
    story = "Which countries borrowed from abroad before 2008, and what came after?" if usual else "Does the country lend to others or borrow from them, and since when?" if year is None else "Which countries lend to others, and which ones borrow from them?"
    return Careful("current_account", typed, CURRENT_ACCOUNT, ["Greece", "Ireland", "Italy", "Portugal", "Spain", "Germany"], year=[(1993, 1997), (2003, 2007), (2008, 2011), (2021, 2025)], model='open_economy(country="Bolivia")', story=asked_of(story, typed))


def net_foreign_assets(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """What a country owns abroad minus what it owes, in percent of GDP. Above zero, the country is a creditor of the world, and below zero a debtor.

    form: "level", or "change" for the change in percentage points from one year to the next
    data: your own table with the columns country, year, and net_foreign_assets, in percent of GDP

    pm.facts.net_foreign_assets(["Bolivia", "Japan"])
    pm.facts.net_foreign_assets("G7", year=2023)
    """
    typed = locals()
    story = "Is the country a creditor or a debtor of the world, and since when?" if year is None else "Which countries are creditors of the world, and which ones are debtors?"
    return Careful("net_foreign_assets", typed, NET_ASSETS, [US], model='foreign_debt(country="Bolivia")', story=asked_of(story, typed))


def _only(countries: object, country: object) -> str | None:
    """The name of the only country of the call."""
    typed = countries if countries is not None else country
    typed = typed[0] if isinstance(typed, (list, tuple)) and len(typed) == 1 else typed
    return match(typed, world()) if isinstance(typed, str) else None


def _currency(country: str) -> str:
    """The word for one unit: US dollar, euro, yen."""
    word = next((k for k, v in OTHERS.items() if v == country), None)
    return "Swiss franc" if word == "swiss franc" else "US dollar" if country == US else word or f"unit of the currency of {the(country)}"


OLD_MONEY = {"Germany": "German marks", "France": "French francs", "Italy": "Italian lire"}  # the Federal Reserve has them until the end of 2001
ZIMBABWE = "Zimbabwe had several currencies one after the other, and these data do not convert them into one: they write a price of 1 in every year, or join three currencies. So a line over the years has no meaning, and it is left out."
MOVED = 1000  # times: the first years of such a currency are a flat line at zero


def _old_or_new(f: Lines) -> str:
    """In which money the old years are, and what to do when hyperinflation hides the rest."""
    parts, first = [], f.start.year if f.dated else int(f.start)
    if f.file is CURRENCY["value"].files[0]:
        for i in f.levels_of:
            if i in NEW_MONEY and int(f.end) >= NEW_MONEY[i][0]:
                year, units, new, old = NEW_MONEY[i]
                parts.append(f"{i} has had the {new} since {year}. Its line keeps the old {old}, at the fixed rate of the change: {show(units)} for one {new}.")
    old = [i for i in f.levels_of if i in OLD_MONEY]
    euro = [i for i in f.levels_of if i in members("euro area")[0]]
    if f.file is CURRENCY["price"].files[0] and old and f.form in ("level", "log"):
        parts.append(f"The currency is the one from before the euro: {listed([OLD_MONEY[i] for i in old])}. The numbers end in 2001, when euro notes and coins came.")
    if f.file is PENN_PRICES and euro and f.form in ("level", "log"):
        parts.append(f"So {the(euro[0])} has euros in all years, also before the euro: the old money is converted at the fixed rate of the change.")
    if f.form == "level" and not f.years and f.by is None:
        s = [i for i in f.path if f.path[i].max() > MOVED * f.path[i].min()]
        if s:
            parts.append(f"The currency of {the(s[0])} lost so much value that the first years are a flat line at zero here. Try form=\"log\", a ratio scale, or a later start than {first}.")
    return " ".join(parts)


class Currency(Careful):
    """The value of a currency against another one."""

    def __init__(self, *args, against: str, measure: str, ratio: bool = False, **more):
        self.other, self.for_value, self.ratio = against, measure == "value", ratio
        if (wrong := str(args[1]["form"]).lower().split(" ")[0]) in ("relative", "change", "changes"):
            why = "a rate has a meaning of its own in each country, so its level does not compare them" if wrong == "relative" else "the size of a change depends on the currency, and growth in percent does not"
            raise ValueError(f'{capital(why)}. Try form="{"index" if wrong == "relative" else "growth"}".')
        super().__init__(*args, **more)

    def _read(self, table: pd.DataFrame, start: object, end: object, as_book: bool) -> None:
        if self.form in ("level", "log") and (self.people.words or self.by in ("region", "income")):
            raise ValueError('One unit is worth very different amounts in different currencies, so the levels of a whole group say nothing. Try form="index" or form="growth".')
        names, column = [i for i in self.people.names if i not in self.out], self.what.column
        if not self.own and len(names) == 1 and (one := table[table.country == names[0]][column]).nunique() == 1 and self.other == US:
            raise ValueError(f"In these data, one US dollar costs {show(float(one.iloc[0]))} in {the(names[0])} in every year. The country has the US dollar today, or its currency has a fixed rate, so there is nothing to follow. Choose another country, or against=\"euro\".")
        if not self.own:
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
        if self.own and self.levels_of == ["My data"]:
            what = f"{'value of the currency' if self.for_value else f'price of one {self._other_word}'} in your data"
            return (f"Growth of the {what}" if self.form == "growth" else f"The {what}") + self._years_asked
        currency = "currency" if len(self.levels_of) == 1 else "currencies"
        name = f"The value of the {currency}" if self.for_value else f"The price of one {self._other_word} in the {currency}"
        t = {"growth": f"Growth of {name[:1].lower() + name[1:]}"}.get(self.form, name)
        places = f" of {listed([the(i) for i in self.levels_of])}" if len(self.levels_of) <= 3 else f" of {len(self.levels_of)} countries"
        return t + places + (f" in {self._other_word}s" if self.for_value else "") + {"region": " by region", "income": " by income group", "decade": " by decade"}.get(self.by or "", "") + self._years_asked

    @property
    def _axis_name(self) -> str:
        more = ", ratio scale" if self.form == "log" or self.ratio else ""
        return capital(self.unit) + more if self.form in ("level", "log") else super()._axis_name + more

    def _y_axis(self, d, seen: pd.DataFrame, zero: bool = True) -> None:
        """With scale="ratio", an index has a ratio scale too, so that a loss of a half has the same height everywhere."""
        if not self.ratio or self.form == "log":
            super()._y_axis(d, seen, zero)
            return
        a, b = math.log2(float(seen.min().min())), math.log2(float(seen.max().max()))
        room = 0.05 * (b - a) + 0.02
        places, texts = ratio_ticks(2 ** (a - room), 2 ** (b + room))
        d.layout["yaxis"] = axis(self._axis_name, range=[round(a - room, 4), round(b + room, 4)], tickvals=places, ticktext=texts, zeroline=False)

    def _at(self, s: pd.Series) -> list:
        return numbers(np.log2(s), 5) if self.ratio else super()._at(s)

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


def currency_value(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure="price", average=None, against="dollar", scale="usual", data=None) -> Lines:
    """The exchange rate over the years. The usual number is the price of one dollar in the currency of the country, so a line that goes up means a weaker currency.

    measure: "price" is the price of one dollar in the currency, and "value" the value of the currency in dollars, at the end of each year. With "value", a line that goes up means a stronger currency.
    form: "level", "growth" in percent over one year, "log" for a ratio scale, or "index" with 100 at the start. A group of countries needs "index" or "growth".
    against: the other currency, "dollar", "euro", "yen", or the name of a country
    scale: "ratio" gives an index or a level a ratio scale, where the same distance is the same change in percent. It shows currencies with small and with very large losses together. The numbers in the table stay the same.
    data: your own table with the columns country, year, and price, in units of the currency for one dollar. With measure="value", the column is value.

    pm.facts.currency_value("Bolivia")
    pm.facts.currency_value(["Japan", "United Kingdom"], against="euro", form="index", start=2000)
    pm.facts.currency_value(["Argentina", "Mexico"], measure="value", form="index", start=1991)
    pm.facts.currency_value(["Japan", "Hong Kong", "Bolivia", "Ecuador"], measure="value", form="index", scale="ratio", start=1990)
    """
    typed = locals()
    ratio = " ".join(str(scale).lower().replace("_", " ").split()) if scale is not None else "usual"
    if ratio not in ("usual", "ratio", "ratio scale", "log"):
        raise ValueError(f'scale is "usual" or "ratio", and not {scale!r}.')
    ratio = ratio != "usual"
    if ratio and (year is not None or str(form).lower().split(" ")[0] == "growth"):
        raise ValueError('scale="ratio" is for lines over the years, with form="index" or form="level".' + (" Leave out year=." if year is not None else " Growth can be below zero, and there a ratio scale has no place."))
    if not isinstance(against, str):
        raise ValueError(f'against is the name of a currency or of a country, such as against="euro", and not {against!r}.')
    word = " ".join(against.lower().split()).removesuffix("s")
    other = OTHERS.get(word) or ("Euro area" if word == "euro area" else find(against, world()))
    if isinstance(countries, str) and " ".join(countries.lower().split()) in EURO_AREA:
        typed["countries"] = ["Euro area"]  # one currency
    kind = "value" if str(measure).lower().strip() == "value" else "price"
    name = _currency(other)
    if data is None and _only(typed["countries"], country) == other:
        better = "yen" if other == "Euro area" else "euro"
        raise ValueError(f'One {name} always costs one {name}, so there is nothing to follow. Try against="{better}", or another country.')
    files = tuple(f for f in CURRENCY["price"].files if other == US or (f.kept or f.country) and other in f.names())  # both currencies have to be in one file
    if not files:
        raise ValueError(f"These data have no currency of {the(other)}. Try against=\"dollar\".")
    whats = {"price": replace(CURRENCY["price"], files=files, name=f"price of one {name}", unit=f"national currency for one {name}"), "value": replace(CURRENCY["value"], unit=f"{name}s for one unit of the currency")}
    story = "When did the currency become weaker, and how fast?" if year is None else "Which currencies became weaker, and which ones stronger?" if str(form).lower() == "growth" else "How much of the currency does one unit of the other one cost in these years?"
    return Currency("currency_value", typed, whats, ["Japan", "Euro area"], 1971, model='exchange_rate(country="Japan")', story=story, shade=False, against=other, measure=kind, ratio=ratio, out={"Zimbabwe": ZIMBABWE}, tell=_old_or_new)


NOT_REAL = {
    "Bermuda": "Bermuda is left out: the source has an error there, and its price level jumps to 1,059 times the one of the United States in 2000.",
    "Turks and Caicos Islands": "The Turks and Caicos Islands are left out: the source has an error there, and their price level jumps to 34 times the one of the United States in 2003.",
    "Venezuela": "Venezuela is left out: its official exchange rate had little to do with the prices in its shops, so the source has a price level of up to 28 times the one of the United States.",
}


def real_exchange_rate(countries=None, *, country=None, start=None, end=None, year=None, form="index", by=None, average=None, data=None) -> Lines:
    """The exchange rate after prices: how expensive a country is, compared with the United States. Up means that the country becomes more expensive.

    form: "index" compares the years of a country, and "level" compares countries, with the United States = 1. One year alone always has the level. "change" and "log" work too.
    data: your own table with the columns country, year, and real_exchange_rate, with the United States = 1

    pm.facts.real_exchange_rate(["Bolivia", "Japan"], start=1990)
    pm.facts.real_exchange_rate("OECD", country="Japan", year=2023, form="level")
    """
    typed = locals()
    if data is None and _only(countries, country) == US:
        raise ValueError("The real exchange rate compares each country with the United States, so the United States is 1 in every year. Choose another country.")
    if year is not None and str(form).lower() == "index" and isinstance(year, (int, tuple)):
        typed["form"] = "level"  # one year has nothing to compare an index with
    story = "When was the country expensive, and when did it become cheaper?" if year is None else "Which countries are expensive, and are they rich?"
    return Careful("real_exchange_rate", typed, REAL_RATE, ["Japan"], 1971, model='exchange_rate(country="Japan")', story=story, out=NOT_REAL)


COINS = {"dollar": ("USD", "United States"), "euro": ("EUR", "Euro area"), "pound": ("GBP", "United Kingdom"), "yen": ("JPY", "Japan"), "yuan": ("CNY", "China")}
BIG_MAC_SOURCE = "The Economist, Big Mac index, CC BY 4.0"
BIG_MAC = File("big_mac.csv", {f"{c}_{k}": f"{c}_{k}" for c, _ in COINS.values() for k in ("raw", "adjusted")} | {"dollar_price": "dollar_price"}, BIG_MAC_SOURCE, library=True,
               shape=lambda t: t.assign(**{i: 100 * t[i] for i in t if i.endswith(("_raw", "_adjusted"))}))  # fmt: skip
NEW_WAY = "Since July 2022, the price of the United States comes from McDonald's itself, and before it was the average of four cities."


SIGN = {
    "raw": "Above zero, a Big Mac costs more than in {home}, so the currency is overvalued against the {coin} by this measure. Below zero, it is undervalued.",
    "adjusted": "Above zero, a Big Mac costs more than one expects from the GDP per person of the country, so the currency is overvalued against the {coin} by this measure. Below zero, it is undervalued.",
}


class BigMac(Careful):
    """The Big Mac index: zero is the same price as in the other country."""

    coin, kind_of_index = "dollar", "raw"

    @property
    def _axis_name(self) -> str:
        return super()._axis_name if self.what.kind != "rate" or self.form != "level" else f"{capital(self.kind_of_index)} index against the {self.coin} (percent)"

    def _draw(self, country: str | None = None) -> Graph:
        return self._with_sign(super()._draw, country)

    def _draw_bars(self, country: str | None = None) -> Graph:
        return self._with_sign(super()._draw_bars, country)

    def _with_sign(self, draw, country: str | None) -> Graph:
        """A graph with a list of countries has no room for the whole text, so its question says what the sign means."""
        usual = self.story
        if self._crowd and self.what.kind == "rate":
            self.story = SIGN[self.kind_of_index].format(coin=self.coin, home=the(COINS[self.coin][1])) if self.form == "level" else "Where did the number rise, and where did it fall?"
        made = draw(country)
        self.story = usual
        return made


def big_mac_index(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure="raw", average=None, against="dollar", data=None) -> Lines:
    """The Big Mac index over the years: how far the price of a Big Mac is from its price in the United States, in percent.

    countries: names, or a group. "euro area" is one number, because it has one price.
    measure: "raw" compares the prices. "adjusted" compares the price with the one that one expects from the GDP per person of the country, because prices are lower in poor countries. "price" is the price in dollars.
    form: "level", or "change" for a group of countries. The price in dollars also has "growth", "log", "index", and "relative". For one country, compare years with year=[2015, 2025], because the dates of the index are not equally far apart.
    against: the currency of the comparison, "dollar", "euro", "pound", "yen", or "yuan"
    data: your own table with the columns country, year, and usd_raw, in percent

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
    if isinstance(countries, str) and " ".join(countries.lower().split()) in EURO_AREA:
        typed["countries"] = ["Euro area"]  # one price for the whole area
    if data is None and word != "price" and _only(typed["countries"], country) == home:
        raise ValueError(f'The index compares each country with {the(home)}, so {the(home)} is zero at every date. Choose another country, or another currency with against=.')
    sign, adjusted = (SIGN[i].format(coin=coin, home=the(home)) for i in ("raw", "adjusted"))
    india = {"India": "In India, the numbers are for a Maharaja Mac, a burger with chicken."}
    whats = {
        "raw": What(f"{code}_raw", "Big Mac index", f"percent, compared with the {coin}", (BIG_MAC,), note=f"This is the raw index. {sign} {NEW_WAY}", note_change=f"This is the raw index. Above zero, a Big Mac became more expensive compared with {the(home)}, and below zero, cheaper. {NEW_WAY}", about=india),
        "adjusted": What(f"{code}_adjusted", "adjusted Big Mac index", f"percent, compared with the {coin}", (BIG_MAC,), note=f"This is the index adjusted for GDP per person. {adjusted} The Economist calculates its history again when the data on GDP change.", note_change="This is the index adjusted for GDP per person. Above zero, a Big Mac became more expensive compared with the price that one expects from the GDP per person of the country, and below zero, cheaper.", about=india),
        "price": What("dollar_price", "price of a Big Mac", "US dollars, at the exchange rate of the day", (BIG_MAC,), "amount", True, note=NEW_WAY, about=india),
    }  # fmt: skip
    made = BigMac.__new__(BigMac)
    made.coin, made.kind_of_index = coin, word
    story = "Which currencies are cheap, and do they become more expensive over the years?" if year is None else "Which currencies are cheap by this measure, and which ones are expensive?"
    made.__init__("big_mac_index", typed | {"measure": word}, whats, ["Switzerland", "Euro area", "United Kingdom", "Japan", "China"], model='exchange_rate(country="Japan")', story=story, shade=False)
    made.typed = typed
    return made


__all__ = ["exports_and_imports", "trade_balance", "budget_and_trade_deficits", "current_account", "net_foreign_assets", "currency_value", "real_exchange_rate", "big_mac_index"]
