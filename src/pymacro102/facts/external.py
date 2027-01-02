"""The external accounts: reserves of the central bank, the balance of payments, short-term foreign debt, and currency crises (Appendices J and K)."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd

from pymacro102._facts import OWN, find, listed, world
from pymacro102._live import Graph
from pymacro102._look import ALONG, BLUE, GRAY, INK, SHIFT, axis
from pymacro102._table import Table
from pymacro102._words import capital, suggest, the
from pymacro102.facts._ask import What, plain_year
from pymacro102.facts._careful import Careful, asked_of
from pymacro102.facts._core import Facts, digits, fine, once
from pymacro102.facts._files import File
from pymacro102.facts._lines import COLORS, MANY, Lines
from pymacro102.facts._own import own_table
from pymacro102.facts._sources import WDI
from pymacro102.models.truedata import numbers
from pymacro102.models.yearlines import paper

GOLD = "#dcae1d"
MEASURES = ("without gold", "with gold")
GOLD_NOTE = "Gold counts at its price at the end of the year, so reserves with gold can change although the central bank buys and sells nothing. For Bolivia in 2025, gold comes from its central bank."
ACCOUNTS = "external.csv"
BOOK_FOUR = {"Mexico": 1994, "Thailand": 1997, "Argentina": 2001, "Bolivia": 2025}  # the last year-end before the regime ended, Fig. J.1
WINDOW = 12


def _file(columns: dict[str, str], note: str = "") -> File:
    return File(ACCOUNTS, columns, WDI, library=True, note=note)


def _ratios(t: pd.DataFrame) -> pd.DataFrame:
    return t.assign(plain=100 * t.short_term_debt / t.reserves, gold=100 * t.short_term_debt / t.reserves_with_gold)


# Two measures side by side ----------------------------------------------------------------------------


class Panels(Facts):
    """The same lines for two measures, one panel for each: reserves without gold, and with gold."""

    graphs = {"over time": "_draw"}
    tables = {"years": "_years_table"}

    def __init__(self, function: str, typed: dict, frames: dict[str, pd.DataFrame], *, title: str, unit: str, text: str, story: str, source: str, x: str = "Year", model: str = "", what: str = "", level: float | None = None):
        self.function, self.typed, self.model, self.frames, self.title = function, typed, model, frames, title
        self.unit, self.text, self.story, self.source, self.x, self.what, self.level = unit, text, story, source, x, what, level
        self.data = pd.concat({k: v for k, v in frames.items()}, axis=1, names=["measure", "country"])

    def _sources(self) -> list[dict]:
        years = self.data.index
        return [{"variable": f"{self.what} {k}", "what it is": f"{capital(self.what)} {k}", "unit": self.unit, "years": f"{years[0]} to {years[-1]}", "source": self.source} for k in self.frames]

    def _years_table(self, every: int | None = None) -> Table:
        one = len(self.frames) == 1
        t = pd.concat([v.rename(columns=lambda i, k=k: i if one else f"{i} ({k})") for k, v in self.frames.items()], axis=1)
        t.index.name = "years before the end" if self.x != "Year" else "year"
        return Table(self.title, t.map(digits), self.text, every=every, note=f"{capital(self.unit)}. Data: {self.source}")

    def _beside(self, other: Facts) -> Table:
        a, b = self._names_of_two(other)
        rows = {}
        for n, f in ((a, self), (b, other)):
            parts = f.frames if isinstance(f, Panels) else {"": f.path}
            for k, v in parts.items():
                for i in v:
                    s = v[i].dropna()
                    rows[f"{i} {k} ({n})".replace("  ", " ")] = {"first": digits(s.iloc[0]), "last": digits(s.iloc[-1]), "smallest": digits(s.min()), "largest": digits(s.max())}
        t = pd.DataFrame(rows).T
        t.index.name = "line"
        return Table(f"{capital(self.what)}: {a}, and {b}", t, note=f"{capital(self.unit)}. Data: {self.source}")

    def _draw(self) -> Graph:
        d, _ = paper("one", ["one"])
        d.legend = []
        names = list(dict.fromkeys(i for v in self.frames.values() for i in v))
        low = min(0.0, *(float(v.min().min()) for v in self.frames.values()))
        high = max([float(v.max().max()) for v in self.frames.values()] + ([self.level] if self.level else []))
        first, last = int(min(v.index[0] for v in self.frames.values())), int(max(v.index[-1] for v in self.frames.values()))
        room = max(0.5, 0.03 * (last - first))
        notes = []
        for n, (k, v) in enumerate(self.frames.items()):
            panel = "" if n == 0 else str(n + 1)
            for c, i in enumerate(names):
                if i not in v:
                    continue
                s, color = v[i], COLORS[c % len(COLORS)]
                d.data.append({"type": "scatter", "mode": "lines+markers" if len(v) < 25 else "lines", "x": [int(j) for j in v.index], "y": numbers(s), "line": {"color": color, "width": 2.4}, "marker": {"size": 6, "color": color}, "connectgaps": True, "xaxis": "x" + panel, "yaxis": "y" + panel, "hovertemplate": f"<b>{i}</b>, {'year' if self.x != 'Year' else ''} %{{x}}<br>{k}: %{{y:.4~g}}<extra></extra>".replace(",  ", ", ")})
            more = {"anchor": "y" + panel} if panel else {}
            d.layout["xaxis" + panel] = axis(self.x, range=[round(first - room, 1), round(last + room, 1)], zeroline=False, **more)
            d.layout["yaxis" + panel] = axis(capital(self.unit) if not panel else "", range=[digits(1.06 * low), digits(1.08 * high)], tickformat=",", **({"anchor": "x" + panel} if panel else {}))
            if self.level:
                d.data.append({"type": "scatter", "mode": "lines", "x": [round(first - room, 1), round(last + room, 1)], "y": [self.level] * 2, "line": {"color": INK, "width": 1.2, "dash": "dot"}, "hoverinfo": "skip", "xaxis": "x" + panel, "yaxis": "y" + panel})
            notes.append({"x": 0.5, "y": 1.02, "xref": f"x{panel} domain", "yref": f"y{panel} domain", "text": f"<b>{k}</b>", "showarrow": False, "yanchor": "bottom", "font": {"size": 13}})
        for c, i in enumerate(names):
            d.legend.append({"mark": "line", "text": i, "color": COLORS[c % len(COLORS)], "traces": [n for n, t in enumerate(d.data) if f"<b>{i}</b>" in t.get("hovertemplate", "")]})
        if len(self.frames) == 2:
            d.two_panels()
        d.layout["annotations"] = notes
        d.layout["margin"] |= {"r": 20, "t": 34}
        d.source = f"Data: {self.source}"
        return d.finish(self.title, d.story([], [], self.story, [], self.text), [], [], "", height=440)


def _peaks(frame: pd.DataFrame) -> pd.DataFrame:
    return 100 * frame / frame.max()


def _both_measures(make, typed: dict, function: str, *, title: str, unit: str, what: str, model: str, story: str, notes: str, level: float | None = None) -> Panels:
    """Two answers of the same function, one for each measure, in one graph."""
    parts: dict[str, Lines] = {k: make(typed | {"measure": k}) for k in MEASURES}
    text = once(*(f"{capital(what)} {k}. {' '.join(p._lines_said())}" for k, p in parts.items()), notes)
    text = " ".join(dict.fromkeys([text]))
    made = Panels(function, typed, {k: p.path for k, p in parts.items()}, title=title + next(iter(parts.values()))._years_asked, unit=unit or next(iter(parts.values())).unit, text=text, story=story, source=next(iter(parts.values())).source, model=model, what=what, level=level)
    made.parts = parts
    return made


def _how_many(typed: dict) -> tuple[bool, bool]:
    """Is the call about one country, and is it about more countries than fit into a graph with names?"""
    from pymacro102.facts._careful import names_of

    if typed.get("data") is not None:
        t = typed["data"]
        n = pd.DataFrame(t)["country"].nunique() if "country" in pd.DataFrame(t).columns and typed.get("country") is None and typed.get("countries") is None else 1
        return n == 1, n > MANY
    names, group = names_of(typed)
    if typed.get("by") in ("region", "income"):
        return False, False
    if group:
        return False, True
    return len(names) == 1, len(names) > MANY


# Reserves ---------------------------------------------------------------------------------------------

RESERVES = {
    k: What(c, f"reserves {k}", "billions of US dollars", (_file({"reserves": "reserves", "reserves_with_gold": "reserves_with_gold"}, note={"reserves_with_gold": GOLD_NOTE}),), "amount", label=k)
    for k, c in zip(MEASURES, ("reserves", "reserves_with_gold"), strict=True)
}  # fmt: skip
PEAK = "percent of peak"
PEAKS = ("percent of peak", "percent of the peak", "peak", "percent of highest value")


def when_in(date: float) -> str:
    """2022.9 is late 2022."""
    part = date % 1
    return f"{'early' if part < 1 / 3 else 'the middle of' if part < 2 / 3 else 'late'} {int(date)}"


class Reserves(Careful):
    """Reserves over the years, also as a share of their largest value, and with a straight line that forecasts their end."""

    def __init__(self, *args: object, peak: bool = False, trend: tuple[int, int] | None = None, **more: object):
        self.peak, self.trend, self.ends = peak, trend, {}
        super().__init__(*args, **more)
        if trend:
            self._fit()

    def _formed(self, wide: pd.DataFrame, names: list[str], first: object, exact: bool = False) -> pd.DataFrame:
        w = super()._formed(wide, names, first, exact)
        if not self.peak:
            return w
        a, b = self._ends(wide, *self.asked_ends)
        return 100 * w / w.loc[a:b].max()

    @property
    def unit(self) -> str:
        return "percent of the highest value" if self.peak else super().unit

    @property
    def _back(self) -> str:
        return " percent" if self.peak else super()._back

    def _number(self, v: float) -> str:
        return f"{fine(v)} percent" if self.peak else super()._number(v)

    def _notes_said(self) -> str:
        return once("Each number is compared with the highest value of the same country in these years." if self.peak else "", super()._notes_said())

    @property
    def title(self) -> str:
        t = super().title
        return t.replace("Reserves", "Reserves in percent of their highest value", 1) if self.peak else t

    def _fit(self) -> None:
        a, b = self.trend
        for name in self.path:
            s = self.levels[name].loc[a:b].dropna() if name in self.levels else self.path[name].loc[a:b].dropna()
            if len(s) < 3:
                raise ValueError(f"A straight line needs at least three years with data, and trend=({a}, {b}) has {len(s)} of them.")
            slope_, start = np.polyfit(s.index.astype(float), s.to_numpy(float), 1)
            self.ends[name] = (float(slope_), float(start))
        told = []
        for name, (slope_, start) in self.ends.items():
            which = f"reserves {small(name)}" if len(self.path.columns) > 1 or self.lines_of == "variables" else "reserves"
            if slope_ >= 0:
                told.append(f"From {a} to {b}, {which} did not fall on average, so the line never reaches zero.")
            else:
                told.append(f"From {a} to {b}, {which} fell by {fine(-slope_)} billion dollars a year on average. If this had gone on, they would have ended in {when_in(-start / slope_ + 1)}.")
        told.append("The line is a simple forecast that uses only these years. It is not a prediction of a crisis: gold can be sold, credit lines can help, and people can attack a currency earlier.")
        self.text = once(self.text, " ".join(told))

    def _few(self) -> Graph:
        g = super()._few()
        if not self.trend:
            return g
        p, last = g._picture, int(self.path.index[-1])
        until = last
        for n, (name, (slope_, start)) in enumerate(self.ends.items()):
            end = -start / slope_ if slope_ < 0 else last
            end = min(max(end, self.trend[1]), last + 15) if slope_ < 0 else last
            until = max(until, math.ceil(end))
            p.data.append({"type": "scatter", "mode": "lines", "x": [self.trend[0], round(end, 2)], "y": [digits(start + slope_ * self.trend[0]), digits(start + slope_ * end)], "line": {"color": COLORS[n], "width": 1.8, "dash": "dot"}, "hovertemplate": f"line through {self.trend[0]} to {self.trend[1]}, {small(name)}<br>year %{{x:.1f}}: %{{y:.3~g}}<extra></extra>"})
            p.legend.append({"mark": "dots", "text": f"line of {self.trend[0]} to {self.trend[1]}" + (f", {small(name)}" if len(self.ends) > 1 else ""), "color": COLORS[n], "traces": [len(p.data) - 1]})
        if until > last:
            p.layout["xaxis"]["range"] = [p.layout["xaxis"]["range"][0], until + 1]
        return g


def small(name: str) -> str:
    return name[:1].lower() + name[1:] if name.lower().startswith("with") else name


def _before_the_end(typed: dict, measure: object) -> Panels:
    """Fig. J.1: four countries in the twelve years before they gave up their fixed rate."""
    t = RESERVES["with gold"].files[0].table()
    chosen = MEASURES if measure is None else [measure]
    frames, billions = {}, {}
    for k in chosen:
        lines = {}
        for i, year in BOOK_FOUR.items():
            s = t[(t.country == i) & t.time.between(year - WINDOW, year)].set_index("time")[RESERVES[k].column]
            billions[k, i] = s
            lines[i] = (100 * s / s.max()).set_axis(s.index - year)
        frames[k] = pd.DataFrame(lines).reindex(range(-WINDOW, 1))
    years = listed([f"{i} at the end of {y}" for i, y in BOOK_FOUR.items()])
    told = [f"Year 0 is the last end of a year with the old exchange rate, or the one of the crisis: {years}."]
    for k in chosen:
        left = listed([f"{i} {fine(float(frames[k][i].dropna().iloc[-1]))}" for i in BOOK_FOUR])
        told.append(f"Reserves {k} in year 0, in percent of their highest value in these years: {left}.")
    told.append("Mexico lost most of its reserves in one year, and Bolivia over a decade.")
    told.append(GOLD_NOTE if "with gold" in chosen else "")
    return Panels(
        "international_reserves", typed, frames, title="Reserves before four countries gave up their exchange rate", unit="percent of the highest value", text=" ".join(i for i in told if i),
        story="Which reserves fell slowly, so that everybody could see it, and which ones fell within a year?", source=WDI, x="Years before the end", model="reserves_and_credit()", what="reserves",
    )  # fmt: skip


def _measure(typed: object, known: tuple[str, ...] = MEASURES) -> str | None:
    if typed is None or isinstance(typed, (list, tuple)) and len(typed) == len(known):
        return None
    typed = typed[0] if isinstance(typed, (list, tuple)) and len(typed) == 1 else typed
    word = " ".join(str(typed).lower().replace("_", " ").split()).removeprefix("reserves ")
    if word not in known:
        raise ValueError(f"There is no measure {typed!r} here.{suggest(word, list(known))} You can choose: {', '.join(repr(k) for k in known)}. Without measure=, you get both.")
    return word


def _years_of_trend(trend: object, form: object) -> tuple[int, int] | None:
    if trend is None:
        return None
    pair = plain_year(tuple(trend)) if isinstance(trend, (list, tuple)) and len(trend) == 2 else None
    if pair is None or not all(isinstance(i, int) and not isinstance(i, bool) for i in pair) or pair[0] >= pair[1]:
        raise ValueError(f"trend has the first and the last year of the line, such as trend=(2014, 2019), and not {trend!r}.")
    if form not in (None, "level"):
        raise ValueError(f'The line of trend= needs reserves in dollars, so it works with form="level", and not with form={form!r}.')
    return pair


def international_reserves(countries=None, *, country=None, start=None, end=None, year=None, form=None, by=None, measure=None, average=None, trend=None, data=None) -> Lines | Panels:
    """The international reserves of the central bank at the end of each year: foreign money, with gold and without it.

    Without arguments, you get four countries in the twelve years before they gave up their fixed exchange rate, in percent of the highest value.

    measure: "without gold" or "with gold". Without it, you get both, side by side.
    form: "level" in billions of US dollars, "percent of peak" for the share of the highest value in the chosen years, or "growth", "log", "index", and "relative"
    trend: two years, such as trend=(2014, 2019). A straight line through these years shows when the reserves would end. It needs one country.
    data: your own table with the columns country, year, reserves, and reserves_with_gold, in billions of US dollars. With measure=, one of the two is enough.

    pm.facts.international_reserves("Bolivia", start=2011, trend=(2014, 2019))
    pm.facts.international_reserves(["Argentina", "Bolivia", "Mexico"], start=2000, form="percent of peak")
    pm.facts.international_reserves("all", country="Bolivia", year=2024, measure="with gold", form="log")
    """
    typed = locals()
    which = _measure(measure)
    free = all(typed[i] is None for i in ("countries", "country", "start", "end", "year", "by", "average", "trend", "data"))
    word = None if form is None else " ".join(str(form).lower().replace("_", " ").split())
    peak = word in PEAKS
    if free and (form is None or peak):
        return _before_the_end(typed, which)
    years = _years_of_trend(trend, word)
    if peak and (year is not None or average is not None):
        raise ValueError(f'form="{PEAK}" compares the years of a country, so it needs a period with start= and end=, and not {"year=" if year is not None else "average="}.')
    one, crowd = _how_many(typed)
    if years and not one:
        raise ValueError('trend= draws a line for one country. Choose it, such as country="Bolivia".')
    if years and year is not None:
        raise ValueError("trend= needs a period with start= and end=, and not year=.")
    usual = list(BOOK_FOUR)
    story = "How much foreign money did each central bank have, and is it much for the size of the country?" if year is not None else "In which years did the central bank lose foreign money, and how fast?"
    if years:
        story = "Compare the lines with what happened. Which measure of reserves gives the better forecast?"

    def make(t: dict) -> Reserves:
        kept = dict(t)
        t = t | {"form": "level" if peak or form is None else form}
        made = Reserves("international_reserves", t, RESERVES, usual, 1980, peak=peak, trend=years, several=list(MEASURES), topic="international reserves", model="reserves_and_credit()", story=asked_of(story, t), shade=False)
        made.typed = kept
        return made

    if which is not None:
        return make(typed | {"measure": which})
    if one or year is not None and not crowd and isinstance(plain_year(year), (int, tuple)):  # one country, or one year of some countries: both measures fit into one graph
        return make(typed)
    if crowd:
        made = make(typed | {"measure": "without gold"})
        made.text = once(made.text, 'These are reserves without gold. For the others, write measure="with gold".')
        made.typed = typed
        return made
    label = "Reserves in percent of their highest value" if peak else {"growth": "Growth of reserves", "relative": "Reserves, compared with the United States"}.get(word or "", "Reserves")
    if word == "log":
        raise ValueError('With form="log", choose one measure for several countries, such as measure="without gold".')
    if by == "decade":
        raise ValueError('With by="decade", choose one measure for several countries, such as measure="without gold".')
    if year is not None:
        raise ValueError('For several years of several countries, choose one measure, such as measure="without gold".')
    return _both_measures(make, typed, "international_reserves", title=f"{label}, without and with gold{' by ' + {'region': 'region', 'income': 'income group'}[by] if by else ''}", unit="", what="reserves", model="reserves_and_credit()", story=story, notes=("Each number is compared with the highest value of the same country in these years. " if peak else "") + GOLD_NOTE)


# The balance of payments ------------------------------------------------------------------------------

CURRENT, CAPITAL, FINANCIAL, ERRORS = "current account", "capital account", "financial account", "errors and omissions"
ITEMS = {  # the measure, its column, its account, and what it is
    "goods": ("goods", CURRENT, "exports minus imports of goods"),
    "services": ("services", CURRENT, "exports minus imports of services"),
    "income": ("primary_income", CURRENT, "wages, interest, and profits from abroad, minus the ones that go abroad"),
    "transfers": ("secondary_income", CURRENT, "money that workers abroad and governments send, minus what goes abroad"),
    CAPITAL: ("capital_account", CAPITAL, "debts that are forgiven, and other transfers of capital"),
    "direct investment": ("direct_investment", FINANCIAL, "companies and factories: what the country buys abroad minus what foreigners buy at home"),
    "other lending": ("other_lending", FINANCIAL, "loans, bonds, and deposits: what the country lends minus what it borrows"),
    "reserves": ("reserves_and_related", FINANCIAL, "the change of the reserves of the central bank, minus loans of the International Monetary Fund and similar help"),
    ERRORS: ("errors", ERRORS, "what the statistics did not see"),
}  # fmt: skip
TOTALS = {CURRENT: ("current_account", "trade in goods and services, income, and transfers"), FINANCIAL: ("financial_account", "what the country buys abroad minus what foreigners buy at home, with reserves")}
OF_ACCOUNT = {CURRENT: BLUE, CAPITAL: SHIFT, FINANCIAL: ALONG, ERRORS: GRAY}
SIGNS = "In the current account, a number above zero brings foreign money into the country. In the financial account, a number above zero means that the country buys more abroad than foreigners buy at home, and for reserves, that the central bank gained foreign money."
IDENTITY = "The current account, the capital account, and the errors add up to the financial account."


def _as_share(t: pd.DataFrame) -> pd.DataFrame:
    """Every item also in percent of GDP."""
    return t.assign(**{f"{c}_gdp": 100 * t[c] / t.gdp for c in [*(v[0] for v in ITEMS.values()), *(v[0] for v in TOTALS.values())]})


_COLUMNS = {k: v[0] for k, v in (ITEMS | TOTALS).items()}
_ALL = {c: c for c in _COLUMNS.values()}
BALANCE = {
    "level": {k: What(c, k, "billions of US dollars", (_file(_ALL, note=SIGNS),), label=k) for k, c in _COLUMNS.items()},
    "percent of GDP": {k: What(f"{c}_share", k, "percent of GDP", (File(ACCOUNTS, {f"{i}_gdp": f"{i}_share" for i in _ALL}, WDI, library=True, shape=_as_share, note=SIGNS),), label=k) for k, c in _COLUMNS.items()},
}  # fmt: skip


class Accounts(Careful):
    """The balance of payments. One country in one year has a bar for each item, with a color for each account."""

    @property
    def _ledger(self) -> bool:
        return bool(self.years) and self.lines_of == "variables" and self.path.shape[1] == 1 and len(self.path) > 1

    @property
    def _items(self) -> pd.Series:
        """The items in the order of the accounts, and not by size."""
        s = self.path.iloc[:, 0].rename(index=lambda i: i[:1].lower() + i[1:])
        return s.reindex([i for i in [*ITEMS, *TOTALS] if i in s.index])

    @staticmethod
    def _adds_up(s: pd.Series) -> bool:
        """In a few years, the sources leave a gap, such as a debt that was forgiven and counted in another place."""
        all_ = {a: sum(v for i, v in s.items() if i in ITEMS and ITEMS[i][1] == a) for a in OF_ACCOUNT}
        return set(ITEMS) - {CAPITAL} <= set(s.index) and abs(all_[CURRENT] + all_[CAPITAL] + all_[ERRORS] - all_[FINANCIAL]) <= 0.02 * s.abs().max()

    def _bars_said(self) -> list[str]:
        if not self._ledger:
            return super()._bars_said()
        s, where = self._items, the(self.levels_of[0])
        unit = " percent of GDP" if self.what.unit == "percent of GDP" else " billion dollars"
        by = {}
        for i, v in s.items():
            by.setdefault(ITEMS[i][1] if i in ITEMS else i, {})[i] = v
        parts = [f"{capital(where)}, {self.path.columns[0]}."]
        for account, items in by.items():
            total = sum(items.values())
            told = f"{capital(account)}: {fine(total)}{unit}"
            parts.append(told + (f", with {listed([f'{i} {fine(v)}' for i, v in items.items()])}." if len(items) > 1 else "."))
        if len(by) >= 3 and self._adds_up(s):
            parts.append(IDENTITY)
        return parts

    def _draw_bars(self, country: str | None = None) -> Graph:
        if not self._ledger:
            return super()._draw_bars(country)
        s = self._items
        d, _ = paper("one", ["one"])
        d.legend, accounts = [], [ITEMS[i][1] if i in ITEMS else i for i in s.index]
        for account in dict.fromkeys(accounts):
            here = [i for i, a in zip(s.index, accounts, strict=True) if a == account]
            d.data.append({"type": "bar", "orientation": "h", "y": [capital(i) for i in here], "x": numbers(s[here]), "text": [fine(v) for v in s[here]], "textposition": "outside", "cliponaxis": False, "marker": {"color": OF_ACCOUNT.get(account, INK)}, "hovertemplate": f"<b>%{{y}}</b><br>{account}<br>%{{x:.3~g}}<extra></extra>"})
            d.legend.append({"mark": "bar", "text": account, "color": OF_ACCOUNT.get(account, INK), "traces": [len(d.data) - 1]})
        low, high = min(0.0, float(s.min())), max(0.0, float(s.max()))
        room = 0.16 * (high - low)
        d.layout["xaxis"] = axis(capital(self.what.unit), range=[digits(low - (room if low < 0 else 0)), digits(high + (room if high > 0 else 0))], zerolinewidth=1.6)
        d.layout["yaxis"] = axis("", type="category", categoryorder="array", categoryarray=[capital(i) for i in s.index][::-1], range=[-0.6, len(s) - 0.4], showgrid=False, automargin=True)
        d.layout["margin"] |= {"r": 24, "l": 130}
        d.source = f"Data: {self.source}"
        return d.finish(f"{self.title}, {self.path.columns[0]}", d.story([], [], self.story, [], self._front), [], [], "", height=max(300, 120 + 40 * len(s)))


def balance_of_payments(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines:
    """The balance of payments: where the foreign money of a country came from, and where it went.

    year: one year shows every item of the accounts. Without arguments, you get Mexico in 1982.
    start, end: the main accounts over the years
    form: "level" in billions of US dollars, or "percent of GDP". "change" compares each year with the one before.
    measure: one account or one item, or a list of them: "current account", "capital account", "financial account", "errors and omissions", "goods", "services", "income",
        "transfers", "direct investment", "other lending", and "reserves". For one country in one year, "current account" and "financial account" show their items.
    data: your own table with the columns country, year, and one column for each measure that you name

    pm.facts.balance_of_payments("Mexico", year=1982)
    pm.facts.balance_of_payments("Bolivia", start=2000, form="percent of GDP")
    pm.facts.balance_of_payments(["Bolivia", "Chile", "Peru"], start=1990, measure="current account", form="percent of GDP")

    A deficit of the current account is below zero. The country then borrows from other countries, sells assets to them, or loses reserves.
    """
    typed = locals()
    word = " ".join(str(form or "level").lower().replace("_", " ").split())
    share = word in ("percent of gdp", "share of gdp", "percent")
    whats = BALANCE["percent of GDP" if share else "level"]
    usual = all(typed[i] is None for i in ("countries", "country", "start", "end", "year", "by", "average", "data"))
    one, _ = _how_many(typed)
    single = usual or year is not None and isinstance(plain_year(year), int)
    seen = dict(typed) | {"form": "level" if share else word}
    asked = " ".join(str(measure).lower().replace("_", " ").split()) if isinstance(measure, str) else measure
    if (one or usual) and single and data is None and asked in TOTALS:
        seen["measure"] = [k for k, v in ITEMS.items() if v[1] == asked]
    several = list(ITEMS) if single else [CURRENT, FINANCIAL, ERRORS]
    if measure is None and not (one or usual):
        seen["measure"] = CURRENT  # the accounts of several countries need one measure
    story = "Which items bring foreign money into the country, and through which ones does it leave?" if (one or usual) and single else "Which countries have a deficit, and which ones a surplus?" if year is not None else "In which years did the country lose foreign money, and in which account did it start?"
    made = Accounts("balance_of_payments", seen, whats, ["Mexico"], year=1982, several=several, topic="balance of payments", model='current_account(country="Mexico")', story=asked_of(story, typed), shade=False)
    made.typed = typed
    if measure is None and not (one or usual):
        made.text = once(made.text, 'This is the current account. For another account of these countries, write measure="financial account".')
    return made


# Short-term debt --------------------------------------------------------------------------------------

COVER_NOTE = "Above 100, the debts that have to be paid within a year are larger than the reserves. Then a country can pay only if its lenders renew a part of the debts."
WIDE = "Short-term debt is the one of all borrowers in the country, with an original term of up to one year."
RATIO_FILE = File(ACCOUNTS, {"plain": "without_gold", "gold": "with_gold"}, WDI, library=True, shape=_ratios, note=WIDE)
DEBT = {k: What(c, f"short-term foreign debt, compared with reserves {k}", "percent of reserves", (RATIO_FILE,), label=k, note=COVER_NOTE) for k, c in zip(MEASURES, ("without_gold", "with_gold"), strict=True)}
PAPER = "Corsetti, Pesenti, and Roubini (1998), Table 36"
CASES = File("appJ/short_term_debt.csv", {"debt_to_reserves": "without gold", "debt_to_with_gold": "with gold"}, f"{WDI}; {PAPER}")
LINE = 100.0


class ShortTerm(Careful):
    """Short-term debt in percent of reserves, with a line at 100."""

    def _with_line(self, g: Graph) -> Graph:
        g._picture.layout.setdefault("shapes", [])
        g._picture.layout["shapes"] = [*g._picture.layout["shapes"], {"type": "line", "xref": "paper", "x0": 0, "x1": 1, "yref": "y", "y0": LINE, "y1": LINE, "line": {"color": INK, "width": 1.4, "dash": "dot"}}]
        return g

    def _draw(self, country: str | None = None) -> Graph:
        return self._with_line(super()._draw(country)) if self.form == "level" else super()._draw(country)

    def _draw_bars(self, country: str | None = None) -> Graph:
        return self._with_line(super()._draw_bars(country)) if self.form == "level" else super()._draw_bars(country)


class Cases(Facts):
    """Short-term debt in percent of reserves one year before nine crises."""

    graphs = {"cases": "_draw"}
    tables = {"cases": "_table"}
    model = "debt_run()"
    title = "Short-term foreign debt before nine crises, in percent of reserves"

    def __init__(self, typed: dict, measure: str | None):
        self.function, self.typed, self.source = "short_term_debt_and_reserves", typed, CASES.said
        t = _cases()
        self.data = t[list(MEASURES) if measure is None else [measure]].sort_values(list(t)[0] if measure is None else measure, ascending=False)
        self.data.index.name = "case"
        self.renew = (100 * (1 - 100 / self.data)).clip(lower=0)
        above = {k: int((self.data[k] > LINE).sum()) for k in self.data}
        told = listed([f"{n} of {len(self.data)} countries {k}" for k, n in above.items()])
        self.text = (
            f"Short-term debt is larger than reserves in {told}. {COVER_NOTE} The four numbers of 1981 are from the World Bank and count all short-term debt. "
            f"The five numbers of 1996 count only debt to foreign banks ({PAPER}), so compare the size only within one of the two years."
        )  # fmt: skip

    def _sources(self) -> list[dict]:
        return [{"variable": f"debt, reserves {k}", "what it is": f"Short-term foreign debt compared with reserves {k}", "unit": "percent of reserves", "years": "1981 and 1996", "source": self.source} for k in self.data]

    def _table(self) -> Table:
        both = self.data.rename(columns=lambda k: f"debt, reserves {k}").join(self.renew.rename(columns=lambda k: f"must renew, {k}"))
        return Table(self.title, both.round(1), self.text, note=f"Percent of reserves, and the share of the debt in percent that lenders have to renew when the current account is zero. Data: {self.source}")

    def _beside(self, other: Facts) -> Table:
        if not isinstance(other, Cases):
            raise ValueError("The nine cases stand alone, because they mix two years and two sources. Compare two answers with countries or years, such as pm.facts.short_term_debt_and_reserves(year=1981).")
        both = [f.data.rename(columns=lambda k: f"debt, reserves {k}") for f in (self, other)]
        t = both[0].join(both[1][[c for c in both[1] if c not in both[0]]])
        return Table(self.title, t.round(1), note=f"Percent of reserves. Data: {self.source}")

    def _draw(self) -> Graph:
        d, _ = paper("one", ["one"])
        d.legend, names = [], list(self.data.index)
        for k in self.data:
            color = GOLD if k == "with gold" else BLUE
            d.data.append({"type": "bar", "orientation": "h", "y": names, "x": numbers(self.data[k]), "marker": {"color": color}, "hovertemplate": f"<b>%{{y}}</b><br>reserves {k}: %{{x:.0f}} percent<extra></extra>"})
            d.legend.append({"mark": "bar", "text": f"reserves {k}", "color": color, "traces": [len(d.data) - 1]})
        d.layout["barmode"] = "group"
        d.layout["shapes"] = [{"type": "line", "yref": "paper", "y0": 0, "y1": 1, "xref": "x", "x0": LINE, "x1": LINE, "line": {"color": INK, "width": 1.4, "dash": "dot"}}]
        d.layout["xaxis"] = axis("Short-term foreign debt (percent of reserves)", range=[0, digits(1.06 * float(self.data.max().max()))], zeroline=False)
        d.layout["yaxis"] = axis("", type="category", categoryorder="array", categoryarray=names[::-1], range=[-0.6, len(names) - 0.4], showgrid=False, automargin=True)
        d.layout["margin"] |= {"r": 24, "l": 130}
        d.source = f"Data: {self.source}"
        return d.finish(self.title, d.story([], [], "Which countries could not pay all of their short-term debts from their reserves? For which country does gold change the answer?", [], self.text), [], [], "to the right of the dotted line, the debt is larger than the reserves", height=480)


def _cases() -> pd.DataFrame:
    from pymacro102.facts._files import by_code, raw

    t = by_code(raw(CASES.path))
    t.index = t.country + " " + t.year.astype(str)
    return t.rename(columns=CASES.columns)[list(MEASURES)]


def short_term_debt_and_reserves(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines | Panels | Cases:
    """Short-term foreign debt in percent of reserves. Above 100, a country needs lenders who renew its debts, and this makes a run possible.

    Without arguments, you get nine countries one year before a crisis: four in 1981 and five in 1996.

    measure: "without gold" or "with gold", for the reserves. Without it, you get both, side by side.
    form: "level", or "change" for the change in percentage points from one year to the next
    data: your own table with the columns country, year, without_gold, and with_gold, in percent of reserves. With measure=, one of the two is enough.

    pm.facts.short_term_debt_and_reserves(year=1981)
    pm.facts.short_term_debt_and_reserves("Bolivia", start=1975)
    pm.facts.short_term_debt_and_reserves(["Bolivia", "Mexico", "Turkey"], start=2000, measure="without gold")

    The World Bank has short-term debt only for countries with a low or a middle income, so rich countries have no numbers.
    """
    typed = locals()
    which = _measure(measure)
    if all(typed[i] is None for i in ("countries", "country", "start", "end", "year", "by", "average", "data")) and form in (None, "level"):
        return Cases(typed, which)
    one, crowd = _how_many(typed)
    usual = ["Mexico", "Argentina", "Brazil", "Bolivia"]
    story = "Which countries owe more within a year than their central banks have?" if year is not None else "In which years was the short-term debt larger than the reserves, and what happened then?"

    def make(t: dict) -> ShortTerm:
        return ShortTerm("short_term_debt_and_reserves", t, DEBT, usual, 1975, several=list(MEASURES), topic="short-term foreign debt and reserves", model='debt_run(country="Bolivia")', story=asked_of(story, t), shade=False)

    if which is not None:
        return make(typed | {"measure": which})
    if one or year is not None and not crowd and isinstance(plain_year(year), (int, tuple)):
        return make(typed)
    if crowd or by == "decade" or year is not None:
        made = make(typed | {"measure": "without gold"})
        made.text = once(made.text, 'These are reserves without gold. For the others, write measure="with gold".')
        made.typed = typed
        return made
    changes = str(form).lower().startswith("change")
    return _both_measures(make, typed, "short_term_debt_and_reserves", title=f"{'Change of short-term' if changes else 'Short-term'} foreign debt in percent of reserves, without and with gold", unit="", what="short-term debt, reserves", model='debt_run(country="Bolivia")', story=story, notes=COVER_NOTE, level=None if changes else LINE)


# Currency crises --------------------------------------------------------------------------------------

GMD = "Global Macro Database (Müller, Xu, Lehbib, and Chen 2025)"
BOOK_CRISES = {  # country, crisis: the first and the last year of the figure in the book
    ("Mexico", 1982): (1979, 1987), ("Chile", 1982): (1979, 1987), ("Mexico", 1994): (1990, 1998), ("Thailand", 1997): (1993, 2001), ("South Korea", 1997): (1993, 2001), ("Indonesia", 1997): (1993, 2001),
    ("Malaysia", 1997): (1993, 2001), ("Philippines", 1997): (1993, 2001), ("Argentina", 2001): (1992, 2006), ("Bolivia", 2026): (2011, 2026),
}  # fmt: skip
CRISES = File("appK/crises.csv", {"reserves_bn": "reserves", "with_gold_bn": "reserves_with_gold", "ca_gdp": "current_account", "growth": "growth", "balance_gdp": "budget_balance", "per_usd": "exchange_rate"}, f"{WDI}; {GMD}", kept=False)
BEFORE = File("appK/short_term_debt.csv", {"debt_to_reserves": "without gold", "debt_to_with_gold": "with gold"}, f"{WDI}; {PAPER}", shape=lambda t: t.assign(country=t.iso3))
ROWS = {"current_account": ("current account", "percent of GDP"), "budget_balance": ("budget balance", "percent of GDP"), "reserves": ("reserves without gold", "billions of US dollars"), "reserves_with_gold": ("reserves with gold", "billions of US dollars"), "growth": ("growth of output", "percent a year"), "value": ("value of the currency", "index, the year before the crisis = 100")}
FROM_LIBRARY = "World Bank, World Development Indicators, CC BY 4.0 (current account and reserves); International Monetary Fund, World Economic Outlook, October 2026 (growth and budget); Penn World Table 11.0, CC BY 4.0 (exchange rate)"


def _library_table() -> pd.DataFrame:
    """The same columns for all countries, from the tables of the library."""
    a = File(ACCOUNTS, {"reserves": "reserves", "reserves_with_gold": "reserves_with_gold", "current_account_gdp": "current_account"}, WDI, library=True, shape=lambda t: t.drop(columns="current_account")).table()
    b = world()[["country", "year", "growth", "budget_balance", "exchange_rate"]].rename(columns={"year": "time"})
    return a.merge(b, on=["country", "time"], how="outer")


class Crisis(Facts):
    """The numbers around one currency crisis: five panels, and a table that compares it with the crises of the book."""

    graphs = {"panels": "_draw"}
    tables = {"crises": "_crises_table", "years": "_years_table"}

    def __init__(self, typed: dict, table: pd.DataFrame, country: str, year: int, first: int, last: int, source: str, book: bool, own: bool = False):
        self.function, self.typed, self.model, self.source, self.year, self.country, self.book, self.own = "currency_crises", typed, 'debt_run(country="Bolivia")', source, year, country, book, own
        t = table[table.country == country].set_index("time").sort_index()
        t = t[[c for c in ROWS if c in t] + (["exchange_rate"] if "exchange_rate" in t else [])]
        t = t.reindex(range(first, last + 1))
        if "exchange_rate" in t and pd.notna(t.exchange_rate.get(year - 1)):
            t["value"] = 100 * t.exchange_rate[year - 1] / t.exchange_rate
        else:
            t["value"] = np.nan
        t = t[[c for c in ROWS if c in t]]
        t.index.name = "year"
        if t.dropna(how="all").shape[0] < 3:
            raise ValueError(f"The data have too few numbers about {the(country)} around {year}. Choose another year, or your own table with data=.")
        self.data = t
        self.owed = _owed(country, year, book) if not own else None
        self.title = f"{country} {year}"
        self.text = self._said()

    # Words

    def _said(self) -> str:
        t, y = self.data, self.year
        parts = [f"{capital(the(self.country))}, {t.index[0]} to {t.index[-1]}, with the crisis of {y}."]

        def at(c: str, k: int) -> float:
            return float(t[c].get(k, np.nan)) if c in t else np.nan

        before = [f"the {ROWS[c][0]} was {fine(at(c, y - 1))} percent of GDP" for c in ("current_account", "budget_balance") if pd.notna(at(c, y - 1))]
        parts.append(f"In {y - 1}, {listed(before)}." if before else "")
        r = t.reserves.loc[: y - 1].dropna() if "reserves" in t else pd.Series(dtype=float)
        if len(r):
            gold = at("reserves_with_gold", int(r.index[-1]))
            parts.append(f"At the end of {r.index[-1]}, the central bank had reserves of {fine(float(r.iloc[-1]))} billion dollars without gold" + (f", and {fine(gold)} with gold." if pd.notna(gold) else "."))
        parts.append(self._debt_said())
        g = t.growth.reindex([y, y + 1]).dropna() if "growth" in t else pd.Series(dtype=float)
        if len(g):
            parts.append(f"{'Growth in ' + str(g.index[0]) + ' was' if len(g) == 1 else 'The lowest growth of ' + str(y) + ' and ' + str(y + 1) + ' was'} {fine(float(g.min()))} percent.")
        fall, until = _fall(t.value, y)
        if pd.notna(fall):
            parts.append(f"From {y - 1} to {until}, the currency lost {fine(fall)} percent of its value in US dollars." if fall > 0 else f"From {y - 1} to {until}, the currency did not lose value on average.")
        parts.append("Reserves are the ones at the end of a year, and the exchange rate is the average of a year.")
        if not self.book and not self.own:
            parts.append("This crisis is not in the book. Its numbers come from other sources than the ten crises of the book, so a small difference has no meaning.")
        return " ".join(i for i in parts if i)

    def _debt_said(self) -> str:
        if self.owed is None:
            return "" if self.own else f"The short-term foreign debt of {self.year - 1} is unknown."
        a, b = self.owed
        return f"Its short-term foreign debt was {a:.0f} percent of reserves without gold" + (f", and {b:.0f} percent of reserves with gold." if pd.notna(b) else ".")

    def _sources(self) -> list[dict]:
        return [{"variable": n, "what it is": capital(n), "unit": u, "years": f"{self.data.index[0]} to {self.data.index[-1]}", "source": self.source} for c, (n, u) in ROWS.items() if c in self.data]

    # Tables

    def _row(self) -> dict:
        return _signs(self.data, self.year, self.owed)

    def _crises_table(self) -> Table:
        """The ten crises of the book, and this one when it is another one."""
        if self.own:
            t = pd.DataFrame([self._row()], index=[self.title])
        else:
            t = ten_crises()
            if self.title not in t.index:
                t = pd.concat([t, pd.DataFrame([self._row()], index=[self.title])])
        t.index.name = "crisis"
        note = "The current account and the budget (percent of GDP) and the debt (percent of reserves) are from the year before the crisis. Worst growth is the lower one of the crisis year and the next one. The fall of the currency goes from the average of the year before the crisis to the one of the year after it."
        return Table("Currency crises compared", t.astype(float).round(1), "Which number was already bad before each crisis? No number is bad in all of them.", note=f"{note} Data: {self.source}")

    def _years_table(self, every: int | None = None) -> Table:
        return Table(self.title, self.data.rename(columns={c: n for c, (n, _) in ROWS.items()}).map(digits), self.text, every=every or 1, note=f"The accounts: percent of GDP. Reserves: billions of US dollars. Value of the currency: {self.year - 1} = 100. Data: {self.source}")

    def _beside(self, other: Facts) -> Table:
        if not isinstance(other, Crisis):
            raise ValueError("Compare two crises with each other.")
        t = pd.DataFrame({self.title: self._row(), other.title: other._row()}).T
        t.index.name = "crisis"
        return Table(f"{self.title}, and {other.title}", t.astype(float).round(1), note=f"Data: {'; '.join(dict.fromkeys([self.source, other.source]))}")

    # The graph

    def _draw(self) -> Graph:
        t, y = self.data, self.year
        d, _ = paper("one", ["one"])
        d.legend = []
        x = [int(i) for i in t.index]
        panels = [("current_account", "Current account<br>(percent of GDP)", BLUE), ("budget_balance", "Budget balance<br>(percent of GDP)", GRAY), ("reserves", "Reserves<br>(billions of dollars)", ALONG), ("growth", "Growth of output<br>(percent)", "#3f7f3f"), ("value", f"Value of the currency<br>({y - 1} = 100)", SHIFT)]
        notes, shapes = [], []
        for k, (c, name, color) in enumerate(panels):
            panel = "" if k == 0 else str(k + 1)
            row, col = k // 2, k % 2
            wide, high = ([0, 0.44], [0.56, 1])[col], ([0.74, 0.95], [0.38, 0.59], [0.02, 0.23])[row]
            s = t[c] if c in t else pd.Series(np.nan, t.index)
            seen = s
            place = {"xaxis": "x" + panel, "yaxis": "y" + panel}
            if c == "value":
                d.data.append({"type": "scatter", "mode": "lines+markers", "x": x, "y": numbers(s), "line": {"color": color, "width": 2.4}, "marker": {"size": 6, "color": color}, "hovertemplate": "%{x}: %{y:.3~g}<extra></extra>", **place})
            else:
                d.data.append({"type": "bar", "x": x, "y": numbers(s), "marker": {"color": color}, "hovertemplate": "%{x}: %{y:.3~g}<extra></extra>", **place})
            if c == "reserves" and "reserves_with_gold" in t:
                gold = (t.reserves_with_gold - t.reserves).clip(lower=0)
                d.data.append({"type": "bar", "x": x, "y": numbers(gold), "marker": {"color": GOLD}, "hovertemplate": "gold, %{x}: %{y:.3~g}<extra></extra>", **place})
                seen = t.reserves_with_gold.fillna(t.reserves)
            low, top = min(0.0, float(np.nanmin(seen)) if seen.notna().any() else 0), max(0.0, float(np.nanmax(seen)) if seen.notna().any() else 1)
            d.layout["xaxis" + panel] = axis("", range=[x[0] - 0.7, x[-1] + 0.7], zeroline=False, domain=wide, anchor="y" + panel, nticks=4, tickangle=0)
            d.layout["yaxis" + panel] = axis("", range=[digits(1.1 * low), digits(1.1 * top) or 1], domain=high, anchor="x" + panel, nticks=5)
            notes.append({"x": 0, "y": 1.03, "xref": f"x{panel} domain", "yref": f"y{panel} domain", "xanchor": "left", "yanchor": "bottom", "align": "left", "text": f"<b>{name.split('<br>')[0]}</b><br>{name.split('<br>')[1]}", "showarrow": False, "font": {"size": 12}})
            if s.isna().all():
                notes.append({"x": 0.5, "y": 0.5, "xref": f"x{panel} domain", "yref": f"y{panel} domain", "text": "no data", "showarrow": False, "font": {"size": 12}})
            shapes.append({"type": "line", "xref": "x" + panel, "yref": f"y{panel} domain", "x0": y, "x1": y, "y0": 0, "y1": 1, "line": {"color": INK, "width": 1.1, "dash": "dot"}})
        if not self.own:
            told = "<b>unknown</b>" if self.owed is None else f"<b>{self.owed[0]:.0f}</b> without gold" + (f"<br><b>{self.owed[1]:.0f}</b> with gold" if pd.notna(self.owed[1]) else "")
            notes.append({"x": 0.78, "y": 0.12, "xref": "paper", "yref": "paper", "xanchor": "center", "yanchor": "middle", "text": f"Short-term debt in {y - 1},<br>percent of reserves:<br>{told}", "showarrow": False, "font": {"size": 13}})
        d.legend = [{"mark": "bar", "text": "reserves without gold", "color": ALONG, "traces": [2]}, *([{"mark": "bar", "text": "gold", "color": GOLD, "traces": [3]}] if "reserves_with_gold" in t else []), {"mark": "dots", "text": "year of the crisis", "color": INK, "show": True}]
        d.layout |= {"annotations": notes, "shapes": shapes, "barmode": "stack"}
        d.layout["margin"] |= {"r": 16, "t": 30}
        d.source = f"Data: {self.source}"
        story = "Which of the numbers were bad before the crisis, and which ones only after it?"
        return d.finish(self.title, d.story([], [], story, [], self.text), [], [], "", height=700)


def _fall(value: pd.Series, year: int) -> tuple[float, int]:
    """How much value the currency lost until the year after the crisis, or until the crisis year when the data end there."""
    for k in (year + 1, year):
        if pd.notna(value.get(k, np.nan)):
            return 100 - float(value[k]), k
    return np.nan, year


def _owed(country: str, year: int, book: bool) -> tuple[float, float] | None:
    """Short-term debt one year before the crisis, in percent of reserves without and with gold."""
    if book:
        t = BEFORE.table()
        t = t[(t.country == country) & (t.time == year - 1)]
        if len(t):
            return float(t["without gold"].iloc[0]), float(t["with gold"].iloc[0])
        if (country, year) in BOOK_CRISES:
            return None  # unknown in the book too
    t = RATIO_FILE.table()
    t = t[(t.country == country) & (t.time == year - 1)].dropna(subset=["without_gold"])
    return (float(t.without_gold.iloc[0]), float(t.with_gold.iloc[0])) if len(t) else None


def _signs(t: pd.DataFrame, year: int, owed: tuple[float, float] | None) -> dict:
    def at(c: str) -> float:
        return float(t[c].get(year - 1, np.nan)) if c in t else np.nan

    return {
        "current account": at("current_account"), "budget": at("budget_balance"), "short-term debt, without gold": owed[0] if owed else np.nan, "short-term debt, with gold": owed[1] if owed else np.nan,
        "worst growth": float(t.growth.reindex([year, year + 1]).min()) if "growth" in t else np.nan, "fall of the currency": _fall(t.value, year)[0],
    }  # fmt: skip


def ten_crises() -> pd.DataFrame:
    """The table of the book: ten crises, and the numbers of the year before each one."""
    whole, rows = _book_table(), {}
    for (country, year), (first, last) in BOOK_CRISES.items():
        t = whole[whole.country == country].set_index("time").sort_index().reindex(range(first, last + 1))
        t["value"] = 100 * t.exchange_rate[year - 1] / t.exchange_rate
        rows[f"{country} {year}"] = _signs(t, year, _owed(country, year, True))
        rows[f"{country} {year}"]["fall of the currency"] = 100 - float(t.value[year + 1]) if pd.notna(t.value.get(year + 1, np.nan)) else np.nan  # the year after the crisis, as in the book
    return pd.DataFrame(rows).T


def _book_table() -> pd.DataFrame:
    return CRISES.table()


def currency_crises(countries=None, *, country=None, year=None, before=None, after=None, data=None) -> Crisis:
    """The numbers around a currency crisis: the current account, the budget, reserves, growth, and the value of the currency.

    The graph has one crisis, and the table compares the ten crises of the book: Mexico 1982, Chile 1982, Mexico 1994, Thailand, South Korea,
    Indonesia, Malaysia, and the Philippines 1997, Argentina 2001, and Bolivia 2026. Without arguments, you get Mexico 1982.

    countries: one of these countries, or any other country with a year
    country: the same, for example the name of your own country beside data=
    year: the year of the crisis, such as 1994
    before, after: how many years the graph shows before and after this year. Without them, the years of the book, or 4 and 4.
    data: your own table with the columns country, year, current_account, budget_balance (percent of GDP), reserves (billions of US dollars), growth (percent), and exchange_rate
        (national currency for one US dollar). A missing column leaves its panel empty.

    pm.facts.currency_crises("Mexico", year=1994)
    pm.facts.currency_crises("Bolivia", before=8)
    pm.facts.currency_crises("Turkey", year=2001, before=5, after=5)
    pm.facts.currency_crises().table()

    The ten crises are read from the data folder of the book, because one of their sources allows no copy, so they need internet. All other crises use the tables of the library.
    In the graph, a fall of the last line means that the currency becomes weaker.
    """
    typed = locals()
    if isinstance(countries, (list, tuple)):
        if len(countries) != 1:
            raise ValueError("One graph has one crisis, so choose one country. For two crises, use pm.facts.currency_crises(\"Mexico\", year=1994).compare(pm.facts.currency_crises(\"Argentina\")), and for all ten crises .table().")
        countries = countries[0]
    if countries is not None and country is not None:
        raise ValueError(f"Choose the country once, such as pm.facts.currency_crises({countries!r}).")
    country = countries if country is None else country
    for name, v in (("before", before), ("after", after)):
        if v is not None and (isinstance(v, bool) or not isinstance(v, int) or not (1 if name == "before" else 0) <= v <= 30):
            raise ValueError(f"{name} is a number of years from {1 if name == 'before' else 0} to 30, such as {name}=5, and not {v!r}.")
    year = plain_year(year)
    if year is not None and (isinstance(year, bool) or not isinstance(year, int)):
        raise ValueError(f"year is the year of the crisis, such as year=1994, and not {year!r}.")
    if data is not None:
        if year is None:
            raise ValueError("With your own table, write the year of the crisis too, such as year=2001.")
        table = _own_crisis(data, country)
        names = list(dict.fromkeys(table.country))
        me = names[0] if country is None and len(names) == 1 else next((i for i in names if str(i).lower() == str(country).lower()), None)
        if me is None:
            raise ValueError(f"Choose one country of your table: {listed([str(i) for i in names[:8]])}.")
        return Crisis(typed, table, me, year, year - (before or 4), year + (4 if after is None else after), OWN, False, True)
    if country is None and year is None:
        country, year = "Mexico", 1982
    elif country is None:
        mine = [i for i, y in BOOK_CRISES if y == year]
        if len(mine) != 1:
            raise ValueError(f"Choose the country too, such as pm.facts.currency_crises({(mine or ['Turkey'])[0]!r}, year={year})." + (f" The book has these crises of {year}: {listed(mine)}." if mine else ""))
        country = mine[0]
    me = find(country, world())
    known = [y for i, y in BOOK_CRISES if i == me]
    if year is None:
        if len(known) != 1:
            raise ValueError(f"{capital(the(me))} has the crises of {listed([str(i) for i in known])} in the book. Choose one, such as year={known[-1]}." if known else f"The book has no crisis of {the(me)}. Choose the year of a crisis, such as year=2001. The ten crises of the book are: {listed([f'{i} {y}' for i, y in BOOK_CRISES])}.")
        year = known[0]
    book = (me, year) in BOOK_CRISES
    first, last = BOOK_CRISES[me, year] if book else (year - 4, year + 4)
    first, last = first if before is None else year - before, last if after is None else year + after
    if book:
        whole = _book_table()
        return Crisis(typed, whole, me, year, first, min(last, max(year, int(whole[whole.country == me].time.max()))), CRISES.said, True)
    whole = _library_table()
    if year > 2025 or year < 1971:
        raise ValueError(f"These data have the years 1970 to 2025, so a crisis of {year} has nothing to show. Choose a year from 1971 to 2025.")
    return Crisis(typed, whole, me, year, max(first, 1970), min(last, 2025), FROM_LIBRARY, False)


def _own_crisis(data: object, country: str | None) -> pd.DataFrame:
    t = pd.DataFrame(data).copy()
    t.columns = [str(c).strip().lower().replace(" ", "_") for c in t.columns]
    here = [c for c in ("current_account", "budget_balance", "reserves", "reserves_with_gold", "growth", "exchange_rate") if c in t]
    if not here:
        raise ValueError(f"Your table needs at least one of these columns: current_account, budget_balance, reserves, growth, exchange_rate. It has: {', '.join(t.columns)}.")
    return own_table(t[[c for c in ("country", "year") if c in t] + here], country, [What(c, c.replace("_", " "), "the unit of your table", ()) for c in here])


__all__ = ["balance_of_payments", "currency_crises", "international_reserves", "short_term_debt_and_reserves"]
