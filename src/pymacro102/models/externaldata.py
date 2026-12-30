"""A run on short-term debt and a sudden stop with the numbers of a real country: Appendices J and K."""

from __future__ import annotations

import numpy as np
import pandas as pd

from pymacro102._data import BANK, _file
from pymacro102._facts import Fact, Real, find, world
from pymacro102._live import THE_NAME, Graph, pick, words
from pymacro102._look import BLUE, SHIFT
from pymacro102._words import show, the
from pymacro102.models.truedata import lines_of_country

SINCE = 1980
BOLIVIA_GOLD = "Banco Central de Bolivia, press release 5 of 2026 (gold)"


def accounts() -> pd.DataFrame:
    return _file("external.csv")


def _year(year: object) -> None:
    if year is not None and (isinstance(year, bool) or not isinstance(year, (int, np.integer))):
        raise ValueError(f"year is one year, such as year=2001, and not {year!r}.")


def debt_numbers(kind: type, country: str | None, year: int | None, gold: bool, name: str | None):
    """Reserves at the end of the year, the short-term debt of that day, and the current account of the same year."""
    _year(year)
    if country is None:
        raise ValueError('year chooses a year of the data, so it needs a country too, such as country="Bolivia".')
    me = find(country, world())
    column = "reserves_with_gold" if gold else "reserves"
    needed = [column, "short_term_debt", "current_account"]
    t = accounts()
    t = t[t.country == me].dropna(subset=needed)
    if t.empty:
        raise ValueError(f"The data have no short-term debt of {the(me)}. The World Bank collects it only for countries with a low or a middle income. For another country, type your own FX, STD, and CA.")
    years = [int(i) for i in t.year]
    if year is not None and year not in years:
        raise ValueError(f"The data have all three numbers of {the(me)} from {years[0]} to {years[-1]}{'' if years[-1] - years[0] + 1 == len(years) else ', with gaps'}, and not for {year}. Choose one of these years with year=.")
    at = years[-1] if year is None else int(year)
    row = t[t.year == at].iloc[0]
    source = f"{BANK}; {BOLIVIA_GOLD}" if gold and me == "Bolivia" and at == 2025 else BANK

    def fact(column: str, what: str) -> Fact:
        return Fact(float(f"{row[column]:.4g}"), what, (at, at), 1, (), source if column.startswith("reserves") else BANK)

    facts = {
        "FX": fact(column, f"the reserves at the end of {at}, {'with' if gold else 'without'} gold, in billions of US dollars"),
        "STD": fact("short_term_debt", f"the short-term foreign debt at the end of {at}, in billions of US dollars"),
        "CA": fact("current_account", f"the current account of {at}, in billions of US dollars"),
    }  # fmt: skip
    made = kind.make(name or me, **facts)
    other = row["reserves" if gold else "reserves_with_gold"]
    more = f" {'Without' if gold else 'With'} gold, reserves were {show(float(f'{other:.4g}'))} billion{'' if gold else ', and gold=True uses this number'}." if pd.notna(other) and abs(other / row[column] - 1) > 0.005 else ""
    real = Real(me, None, None, least=1)
    return real.tell(made, facts, f"The model asks about the next year, and it takes the current account of {at} as a guess for it.{more} The debt has an original term of up to one year.")


# A sudden stop ----------------------------------------------------------------------------------------


def _currents(data: object, country: str | None) -> tuple[Real, pd.DataFrame, str]:
    """The current account in percent of GDP, and growth when there is one: from the World Bank, or from the table of the student."""
    if data is not None:
        real = Real(country, None, None, data, since=1950, least=1)
        real.need("current_account")
        t = real.all.set_index("year")
        return real, t[[c for c in ("current_account", "growth") if c in t and real.has(c)]].dropna(subset=["current_account"]), real.source("current_account")
    real = Real(country, None, None, since=1950, least=1)
    t = accounts()
    t = t[t.country == real.country].set_index("year")[["current_account_gdp", "growth"]].rename(columns={"current_account_gdp": "current_account"})
    return real, t.dropna(subset=["current_account"]), BANK


def stop_numbers(country: str | None, year: int | None, data: object) -> tuple[Real, dict[str, Fact], str]:
    """How much the current account rose from the year before to this one."""
    _year(year)
    if country is None and data is None:
        raise ValueError('year chooses a year of the data, so it needs a country too, such as country="Mexico", or your own table with data=.')
    real, t, source = _currents(data, country)
    where = the(real.country)
    rise = t.current_account.reindex(range(int(t.index.min()), int(t.index.max()) + 1)).diff().dropna() if len(t) else pd.Series(dtype=float)
    if rise.empty:
        raise ValueError(f"The data have no current account of {where} for two years in a row.")
    if year is None:
        later = rise.loc[SINCE:] if data is None else rise
        year = int((later if len(later) else rise).idxmax())
    elif year not in rise.index:
        raise ValueError(f"The data have the change of the current account of {where} from {int(rise.index[0])} to {int(rise.index[-1])}, and not for {year}. Choose one of these years with year=.")
    s = round(float(rise[year]), 2)
    if s <= 0:
        better = [int(i) for i in rise.sort_values(ascending=False).index[:3] if rise[i] > 0]
        raise ValueError(f"In {year}, the current account of {where} did not rise ({show(s)} points of GDP), so foreign lending did not stop. It rose the most in {', '.join(map(str, better)) or 'no year'}.")
    before, after = (show(round(float(t.current_account[k]), 1)) for k in (year - 1, year))
    facts = {"s": Fact(s, f"the rise of the current account from {year - 1} to {year}, in percent of GDP", (year - 1, year), 2, (), source)}
    growth = t.growth.get(year, np.nan) if "growth" in t else np.nan
    grew = f" Output {'grew' if growth >= 0 else 'fell'} by {show(round(abs(float(growth)), 1))} percent in {year}." if pd.notna(growth) else ""
    real.stop_year = real.chosen = year
    return real, facts, f"The current account of {where} went from {before} percent of GDP in {year - 1} to {after} in {year}.{grew} It can also rise because exports grow, so this is a stop only when lenders left. The reactions of trade and investment are not estimated for this country: they are the numbers of the book, or yours."


def stop_beside_data(model, country: str | None = None) -> Graph:
    """The current account and growth over the years, for every country."""
    real = model.true.real if model.true is not None else None
    t = accounts().rename(columns={"current_account_gdp": "account"})
    wide = {c: t.dropna(subset=["account"]).pivot(index="year", columns="country", values=c) for c in ("account", "growth")}
    own = real is not None and real.country in real.mine
    if own:
        mine = real.all.set_index("year")
        for c, name in (("account", "current_account"), ("growth", "growth")):
            wide[c] = wide[c].drop(columns=real.country, errors="ignore").join(mine[name].rename(real.country) if name in real.own else pd.Series(np.nan, mine.index, name=real.country), how="outer")
    enough = [i for i in wide["account"] if i in wide["growth"] and wide["account"][i].notna().sum() >= 5 and wide["growth"][i].notna().sum() >= 5 or own and i == real.country and wide["growth"].get(i, pd.Series(dtype=float)).notna().any()]
    wide = {c: v[enough].dropna(how="all") for c, v in wide.items()}
    rows = {}
    for i in enough:
        rise = wide["account"][i].diff().loc[SINCE:].dropna()
        y = int(rise.idxmax()) if len(rise) else None
        chosen = getattr(real, "stop_year", None) if real is not None and i == real.country else None
        y = chosen or y
        g = wide["growth"][i].get(y, np.nan)
        rows[i] = (f"In {y}, the current account of {the(i)} rose by {show(round(float(wide['account'][i].diff()[y]), 1))} points of GDP{', the largest rise since ' + str(SINCE) if not chosen else ''}, and output {'grew' if g >= 0 else 'fell'} by {show(round(abs(float(g)), 1))} percent." if y and pd.notna(g) else f"The data of {the(i)} have few years.")

    def first(d, names: list[str]) -> object:
        return words(pick(d.now("me"), d.table("told", [rows[i] for i in names])), " A sudden stop has both: the current account jumps up, and output falls. When exports boom, the current account also rises, but output grows.")

    me = country or (real.country if real is not None else "Mexico")
    if me not in enough and find(me, world()) in enough:
        me = find(me, world())
    if own and me == real.country and me not in enough:
        raise ValueError("The graph \"data\" also needs a column growth in your table, with the growth rate of real GDP in percent.")
    table = t if not own else pd.concat([t, pd.DataFrame({"country": [real.country]})])
    return lines_of_country(
        table, {"current account": (wide["account"], BLUE), "growth of output": (wide["growth"], SHIFT)}, me, title=words("Sudden stops in ", THE_NAME, "?"), axis_title="Percent of GDP, and growth in percent", bars=("current account",),
        still="Find a year in which the current account jumped up and output fell. What happened to foreign lending in this year?", first=first,
        source=f"The current account is in percent of GDP, and growth is the one of real GDP. Data: {'your table for ' + the(real.country) + '; the other countries: ' if own else ''}{BANK}",
    )  # fmt: skip


__all__ = ["debt_numbers", "stop_beside_data", "stop_numbers"]
