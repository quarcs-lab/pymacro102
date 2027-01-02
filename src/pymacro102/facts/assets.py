"""Interest rates and the prices of assets."""

from __future__ import annotations

import re
from dataclasses import replace

import numpy as np
import pandas as pd

from pymacro102._facts import OWN, find, listed, match, world
from pymacro102._groups import members
from pymacro102._live import Graph
from pymacro102._look import ALONG, BLUE, INK, axis
from pymacro102._table import Table
from pymacro102._words import capital, clean, the
from pymacro102.facts._ask import What, Who
from pymacro102.facts._careful import Careful, whole_area
from pymacro102.facts._core import Facts, digits
from pymacro102.facts._files import File, bolivia, raw
from pymacro102.facts._lines import AVERAGE, COLORS, Lines
from pymacro102.facts._sources import BIS, BLS, FED, OECD, SHILLER, WDI
from pymacro102.models.truedata import numbers
from pymacro102.models.yearlines import paper

US = ["United States"]


def _abroad(typed: dict) -> bool:
    """True when the student asks for another country than the United States, or for a group."""
    asked = typed.get("countries")
    asked = [] if asked is None else [asked] if isinstance(asked, str) else list(asked) if isinstance(asked, (list, tuple, set)) else [asked]
    asked += [] if typed.get("country") is None else [typed["country"]]
    return any(not isinstance(i, str) or match(i, world()) != "United States" for i in asked) or typed.get("by") in ("region", "income")


# The rate of the central bank -------------------------------------------------------------------------------

BANK_OF_BOLIVIA = "Banco Central de Bolivia, through the International Monetary Fund"
POLICY_RATE = What("policy_rate", "policy interest rate", "percent a year", (
    File("ch12/fig12-2.csv", {"fedfunds": "policy_rate"}, FED, country="United States", note="The rate of the United States is the federal funds rate, the average of each month."),
    File("ch12/policy_rates_monthly.csv", {"policy_rate": "policy_rate"}, f"{BIS}, central bank policy rates; for the United States, {FED}"),
    replace(bolivia("ch12", {"money_market": "policy_rate"}, BANK_OF_BOLIVIA, note="The central bank of Bolivia has no policy rate in these data. This is the interest rate for one day between banks."), name="interest rate for one day between banks"),
))  # fmt: skip


def _of_policy(f: Lines) -> str:
    """What the numbers of these countries mean, because central banks have different rates."""
    if f.file is not POLICY_RATE.files[1]:
        return ""
    names, euro = f.levels_of, [i for i in f.levels_of if i in members("euro area")[0]]
    parts = []
    if len(names) > 1 and "United States" in names:
        parts.append("The rate of the United States is the average of each month, and the other ones are from its last day.")
    elif len(names) == 1 and names != US or len(names) > 1:
        parts.append("The numbers are from the last day of each month.")
    if "Euro area" in names and f.start < pd.Timestamp("2024-09-01") <= f.end if f.dated else "Euro area" in names and f._last_year >= 2024:
        parts.append("Since September 2024, the rate of the euro area is the one that banks get for their deposits at the central bank, and before it was the one that they pay for a loan. So the fall in that month looks larger than it was.")
    if euro:
        parts.append(f"{listed([capital(the(euro[0])), *(the(i) for i in euro[1:])]) if len(euro) <= 3 else 'The members of the euro area'} {'has' if len(euro) == 1 else 'have'} the rate of the euro area since {'it' if len(euro) == 1 else 'they'} adopted the euro, so {'its' if len(euro) == 1 else 'their'} own numbers end before. Write \"Euro area\" for the later years.")
    return " ".join(parts)


def policy_interest_rate(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """The interest rate of the central bank, in each month since 1960. A central bank changes it to make loans cheaper or more expensive.

    countries: names, or a group. "euro area" is the rate of the European Central Bank.
    start, end: a year, or a month such as "2008-06"
    form: "level", or "change" for the change in percentage points over one year
    data: your own table with the columns country, year, and policy_rate, in percent a year

    pm.facts.policy_interest_rate(["United States", "Euro area", "Japan"], start=2000)
    pm.facts.policy_interest_rate(start=2000)
    pm.facts.policy_interest_rate("Bolivia")
    """
    typed = locals()
    story = "When did the central bank change the rate fast, and what happened to the economy at that time?" if year is None else "Which central banks had a high rate, and was inflation high there too?"
    return Careful("policy_interest_rate", whole_area(typed), POLICY_RATE, US, model='taylor_rule(country="Japan")', story=story, tell=_of_policy)


PATHS = File("ch14/fig14-10.csv", {"fed_funds": "policy_rate"} | {f"expected_{y}_06": f"June {y}" for y in range(2008, 2027)}, f"{FED}; the forecasts are calculated from the interest rates of U.S. Treasury bonds", country="United States")
EXPECTED = What("policy_rate", "policy interest rate", "percent a year", (PATHS,))


class Forecasts(Careful):
    """What happened, and what people expected at different dates."""

    graphs = {"over time": "_draw"}
    tables = {"forecasts": "_forecasts_table", "years": "_years_table"}

    def __init__(self, typed: dict, **more):
        self.chosen = self._dates(typed["dates"])
        super().__init__("policy_interest_rate_forecasts", typed, EXPECTED, US, **more)

    @staticmethod
    def _dates(typed: object) -> list[int]:
        every = range(2008, 2027)
        if typed is None:
            return list(every)
        years = [typed] if isinstance(typed, (int, np.integer, str)) else list(typed) if isinstance(typed, (list, tuple, range)) else [typed]
        found = []
        for i in years:
            text = re.fullmatch(r"\s*(\d{4})(-0?6)?\s*", str(i))
            if text is None or int(text[1]) not in every:
                raise ValueError(f"dates chooses the forecasts by their year, from 2008 to 2026, such as dates=[2009, 2015], and not {i!r}. Each forecast is from the end of June.")
            found.append(int(text[1]))
        return sorted(set(found))

    def _read(self, table: pd.DataFrame, start: object, end: object, as_book: bool) -> None:
        if self.own:
            super()._read(table, start, end, as_book)
            self.graphs, self.tables = {"over time": "_draw"}, {"years": "_years_table", "countries": "_countries_table"}
            return
        names = [f"June {y}" for y in self.chosen]
        if self.people.names != US:
            raise ValueError(f"The data have these forecasts only for the United States, and not for {listed([the(i) for i in self.people.names if i != US[0]][:3])}.")
        self.step, self.dated, self.missing, self.levels_of, self.lines_of = 12, True, [], US, "variables"
        t = table.set_index("time").drop(columns="country").rename(columns={"policy_rate": "What happened"})
        first, last = self._ends(t, start, end)
        self.wide = self.levels = t
        self.path = t[["What happened", *names]].loc[first:last].dropna(how="all").dropna(axis=1, how="all")
        if self.path.empty or "What happened" not in self.path:
            raise ValueError(f"The data begin in {self._time(t.index[0])}, and the forecasts end in {self._time(t.index[-1])}. Choose other years.")
        self.path.index.name, self.path.columns.name = "month", None
        if self.path.shape[1] == 1:
            raise ValueError(f"The forecasts of {listed([str(i) for i in self.chosen][:6])} end before {self._time(self.path.index[0])}, because each one is about the next two and a half years. Choose an earlier start, or later dates.")
        self.start, self.end = self.path.index[0], self.path.index[-1]
        self.lines_of = "countries"

    @property
    def title(self) -> str:
        return super().title if self.own else f"Policy interest rate in the United States: forecasts, and what happened{self._years_asked}"

    @property
    def _crowd(self) -> bool:
        return self.own and super()._crowd

    def _misses(self) -> pd.DataFrame:
        """The end of each forecast, and the true rate of that month."""
        true = self.wide["What happened"].dropna()
        rows = {}
        for i in self.path:
            if i == "What happened":
                continue
            s = self.wide[i].dropna()
            k = s.index[-1]
            month = pd.Timestamp(k.year, k.month, 1)
            now = true.get(month, np.nan)
            rows[i] = {"for": f"{k:%Y-%m}", "expected": s.iloc[-1], "what happened": now, "difference": now - s.iloc[-1]}
        return pd.DataFrame(rows).T.astype({"expected": float, "what happened": float, "difference": float}) if rows else pd.DataFrame(columns=["for", "expected", "what happened", "difference"])

    def _said(self) -> str:
        if self.own:
            return super()._said()
        t = self._misses().dropna()
        true = self.path["What happened"].dropna()
        parts = [f"The United States, {self._time(true.index[0])} to {self._time(true.index[-1])}. Each dashed line is what the bond market expected at the end of June of one year, for the next two and a half years."]
        if len(t):
            above = int((t.difference < 0).sum())
            parts.append(f"{above} of {len(t)} forecasts were higher than the rate that came at their end." if len(t) > 1 else f"The forecast of {t.index[0]} was {self._number(t.expected.iloc[0])} for {t['for'].iloc[0]}, and the rate was {self._number(t['what happened'].iloc[0])}.")
        return " ".join([*parts, "The forecasts come from the interest rates of bonds, so they include a small extra for the risk of a long wait."])

    def _forecasts_table(self) -> Table:
        if self.own:
            return self._years_table()
        t = self._misses()
        for c in ("expected", "what happened", "difference"):
            t[c] = t[c].map(digits)
        t.index.name = "forecast of"
        return Table(self.title, t, self.text, note=self._note("The last month of each forecast. "))

    def _few(self) -> Graph:
        if self.own:
            return super()._few()
        d, _ = paper("one", ["one"])
        d.legend = []
        names = [i for i in self.path if i != "What happened"]
        few = len(names) <= 6
        for n, i in enumerate(names):
            s = self.path[i].dropna()
            color = [c for c in COLORS if c != BLUE][n] if few else ALONG
            d.data.append({"type": "scatter", "mode": "lines", "x": self._x(s.index), "y": numbers(s), "customdata": numbers(s), "line": {"color": color, "width": 2 if few else 1.4, "dash": "dash"}, "hovertemplate": self._hover(f"Expected in {i}")})
            if few:
                d.legend.append({"mark": "dash", "text": f"expected in {i}", "color": color, "traces": [n]})
        if not few:
            d.legend.append({"mark": "dash", "text": "expected at the end of June of each year", "color": ALONG, "traces": list(range(len(names)))})
        s = self.path["What happened"].dropna()
        d.data.append({"type": "scatter", "mode": "lines", "x": self._x(s.index), "y": numbers(s), "customdata": numbers(s), "line": {"color": BLUE, "width": 3.2}, "hovertemplate": self._hover("What happened")})
        d.legend.insert(0, {"mark": "line", "text": "what happened", "color": BLUE, "traces": [len(d.data) - 1]})
        self._y_axis(d, self.path)
        self._x_axis(d)
        d.layout["margin"] |= {"r": 24}
        d.source = f"The United States. Data: {self.source}"
        return d.finish(self.title, d.story([], [], self.story, [], self.text), [], [], "", height=440)


def policy_interest_rate_forecasts(countries=None, *, start=None, end=None, dates=None, data=None) -> Forecasts:
    """What the market expected for the interest rate of the central bank of the United States, and what happened.

    dates: the years of the forecasts, such as dates=[2009, 2015]. Each forecast is from the end of June, for the next two and a half years. Without it, you see all of them.
    data: your own table with the columns country, year, and policy_rate, in percent a year. It has no forecasts, so you see only the rates.

    pm.facts.policy_interest_rate_forecasts(dates=[2009, 2012, 2021])
    pm.facts.policy_interest_rate_forecasts(start=2015)
    """
    return Forecasts(locals(), model='taylor_rule(country="United States")', shade=False, story="Did the market expect the rate to rise earlier than it did?")


# Nominal and real -------------------------------------------------------------------------------------------

REAL_US = File("ch08/fig8-5.csv", {"nominal_tbill_3m": "nominal_rate", "real_rate": "real_rate", "inflation_cpi": "inflation"}, f"{FED}, three-month Treasury bills; and {BLS}, consumer prices", country="United States", note="The nominal rate is the one of a three-month loan to the government.")
REAL_WORLD = File("ch08/interest_rates_panel.csv", {"short_rate": "nominal_rate", "real_rate": "real_rate", "inflation": "inflation"}, f"OECD, Economic Outlook and financial market statistics; {WDI}; and World Bank, Global Database of Inflation", kept=False, note="The nominal rate is the one of three-month loans in the money market, and in the United States of three-month Treasury bills.")
REAL_BOLIVIA = bolivia("ch08", {"interbank_rate": "nominal_rate", "real_rate": "real_rate", "inflation": "inflation"}, f"{BANK_OF_BOLIVIA}; and {WDI}", note="The nominal rate of Bolivia is the one for one day between banks.")
REAL = "The real rate is the nominal rate minus the inflation of the same year."
NOMINAL_AND_REAL = {
    "nominal": What("nominal_rate", "nominal interest rate", "percent a year", (REAL_US, REAL_WORLD, REAL_BOLIVIA), label="nominal interest rate"),
    "real": What("real_rate", "real interest rate", "percent a year", (REAL_US, REAL_WORLD, REAL_BOLIVIA), label="real interest rate", note=REAL),
    "inflation": What("inflation", "inflation", "percent a year", (REAL_US, REAL_WORLD, REAL_BOLIVIA), label="inflation"),
}  # fmt: skip


HIGH = 20  # percent of inflation, from which the difference is far from the exact real rate


def _exact(f: Lines) -> str:
    """The nominal rate minus inflation is a good rule only when inflation is low."""
    if "real_rate" not in [w.column for w in f.whats] or f.form != "level" or f.by:
        return ""
    t = f.file.table()
    t = t[t.country.isin(f.levels_of) & t.time.between(f.start, f.end)].dropna(subset=["nominal_rate", "real_rate"])
    t = t[(t.nominal_rate - t.real_rate) > HIGH]
    if f.years:
        t = t[[any(a <= k <= b for a, b in f.years) for k in t.time]]
    if t.empty:
        return ""
    r = t.loc[(t.nominal_rate - t.real_rate).idxmax()]
    exact = 100 * ((1 + r.nominal_rate / 100) / (1 + (r.nominal_rate - r.real_rate) / 100) - 1)
    return f"With inflation above {HIGH} percent, this simple difference is far from the exact real rate, which divides and does not subtract. In {the(r.country)} in {int(r.time)}, the difference is {f._number(r.real_rate)}, and the exact rate is {f._number(exact)}."


def nominal_and_real_interest_rates(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines:
    """The interest rate of short loans, and the same rate after inflation.

    measure: "nominal", "real", or "inflation", or a list of them for one country. Several countries need one of them.
    form: "level", or "change" for the change in percentage points from one year to the next
    data: your own table with the columns country, year, nominal_rate, and real_rate, in percent a year

    pm.facts.nominal_and_real_interest_rates("Bolivia")
    pm.facts.nominal_and_real_interest_rates(["Japan", "United Kingdom"], measure="real", start=1970)
    pm.facts.nominal_and_real_interest_rates(measure=["nominal", "inflation"])
    """
    typed = locals()
    story = "In which years was the real rate below zero? Then a loan was paid back with less than it was worth." if year is None else "In which countries was the rate high, and was it high after inflation too?"
    return Careful("nominal_and_real_interest_rates", typed, NOMINAL_AND_REAL, US, several=["nominal", "real"], topic="nominal and real interest rates" if measure is None else "", model='fisher(country="Bolivia")', story=story, tell=_exact)


# Interest rates of different maturities ---------------------------------------------------------------------

LENGTHS = {1: "1 month", 3: "3 months", 6: "6 months", 12: "1 year", 24: "2 years", 36: "3 years", 60: "5 years", 84: "7 years", 120: "10 years", 240: "20 years", 360: "30 years"}
CURVES = File("ch12/fig12-6.csv", {}, "U.S. Department of the Treasury, daily par yield curve rates", country="United States")
CURVES_OF_MONTHS = File("ch12/yield_curves_monthly.csv", {}, "U.S. Department of the Treasury, daily par yield curve rates", country="United States")


def _curves() -> pd.DataFrame:
    """One row for each maturity in months, and one column for each day."""
    a = raw(CURVES.path).set_index("date").T
    a.index = [int(re.search(r"\d+", i)[0]) for i in a.index]
    b = raw(CURVES_OF_MONTHS.path).pivot(index="months", columns="date", values="yield")
    return pd.concat([a, b[[i for i in b if i not in a]]], axis=1).sort_index(axis=1).sort_index()


class Curve(Lines):
    """The interest rate of each length of a loan, one line for each day."""

    graphs = {"maturities": "_draw"}
    tables = {"maturities": "_years_table", "days": "_countries_table"}

    def __init__(self, typed: dict):
        self.function, self.typed, self.model = "interest_rates_by_maturity", typed, 'is_mp(country="United States")'
        self.story, self.topic = "Is the line rising or falling? A falling line means that long loans have a lower rate than short ones.", ""
        self.form, self.by, self.average, self.years, self.beside, self.shade = "level", None, None, None, {}, False
        self.own, self.file, self.lines_of, self.missing, self.step, self.dated = typed["data"] is not None, CURVES, "variables", [], 1, False
        self.what = What("rate", "interest rate", "percent a year", (CURVES,))
        self.whats = [self.what]
        asked = typed["countries"]
        for i in [] if asked is None else [asked] if isinstance(asked, str) or not isinstance(asked, (list, tuple, set)) else asked:
            if find(i, world()) != "United States":
                raise ValueError(f"The data have the rates of all maturities only for the United States, and not for {the(find(i, world()))}. pm.facts.government_bond_rates({i!r}) has the rate of ten years.")
        self.people, self.levels_of = Who(US, asked=US), ["My data"] if self.own else US
        whole = self._mine(typed["data"]) if self.own else _curves()
        self.path = whole[self._days(typed["dates"], list(whole))]
        self.path.index.name, self.path.columns.name = "months", None
        self.levels = self.wide = self.path
        self.names = {k: LENGTHS.get(k, f"{k} months") for k in self.path.index}
        self.start, self.end = self.path.index[0], self.path.index[-1]
        self.data = self.path.copy()
        self.worlds = ()
        self.text = self._said()

    @staticmethod
    def _mine(data: object) -> pd.DataFrame:
        try:
            t = pd.DataFrame(data).copy()
        except (ValueError, TypeError):
            t = pd.DataFrame()
        t.columns = [str(c).strip().lower() for c in t.columns]
        if not {"months", "rate"} <= set(t) or t.empty:
            raise ValueError('Your table needs a column months with the length of the loan, a column rate in percent a year, and for several days a column date: data={"months": [3, 120], "rate": [4.1, 4.5]}.')
        t["date"] = t["date"].astype(str) if "date" in t else "my data"
        for c in ("months", "rate"):
            t[c] = pd.to_numeric(t[c], errors="coerce")
        if t[["months", "rate"]].isna().any(axis=None) or t.duplicated(["date", "months"]).any():
            raise ValueError("Each row of your table needs a number of months and a rate, and each day has every length only once.")
        return t.astype({"months": int}).pivot(index="months", columns="date", values="rate")

    def _days(self, typed: object, days: list[str]) -> list[str]:
        if typed is None:
            return days if self.own else list(self._book())
        asked = [typed] if isinstance(typed, (str, int, np.integer)) else list(typed) if isinstance(typed, (list, tuple, range)) else [typed]
        found = []
        for i in asked:
            text = str(i).strip()
            fits = [k for k in days if k == text or re.fullmatch(r"\d{4}(-\d{2})?", text) and k.startswith(text)]
            if not fits:
                years = sorted({k[:4] for k in days})
                raise ValueError(f'dates needs days or months, such as dates=["2022-01", "2023-04"], and not {i!r}. The data have one day of every month in {listed(years)}.')
            found.append(fits[0])
        if len(found) > len(COLORS):
            raise ValueError(f"A graph with {len(found)} lines is hard to read. Choose at most {len(COLORS)} dates.")
        return list(dict.fromkeys(found))

    @staticmethod
    def _book() -> list[str]:
        return list(raw(CURVES.path).date)

    @staticmethod
    def _day(i: str) -> str:
        t = pd.to_datetime(i, errors="coerce")
        return i if pd.isna(t) else f"{t:%B} {t.day}, {t.year}"

    @property
    def title(self) -> str:
        return "Interest rates of loans to the government of the United States, by maturity" if not self.own else "Interest rates by maturity in my data"

    def _said(self) -> str:
        parts = []
        short, long = (3 if 3 in self.path.index else self.path.index[0]), (120 if 120 in self.path.index else self.path.index[-1])
        for i in list(self.path)[:4]:
            a, b = self.path.loc[short, i], self.path.loc[long, i]
            parts.append(f"{capital(self._day(i))}: {self._number(a)} for {self.names[short]}, and {self._number(b)} for {self.names[long]}" + (", so short loans have the higher rate." if a > b else "."))
        return " ".join([*parts, "Rates of the government of the United States, on one day each." if not self.own else ""]).strip()

    def _sources(self) -> list[dict]:
        return [{"variable": "interest rate", "what it is": "Interest rate of government bonds with different maturities", "unit": self.what.unit, "years": ", ".join(self.path), "source": self.source}]

    def _timed(self, t: pd.DataFrame) -> pd.DataFrame:
        t = t.set_axis([self.names[k] for k in t.index])
        t.index.name = "maturity"
        return t.rename(columns=self._day)

    def _countries_table(self) -> Table:
        t = pd.DataFrame({self._day(i): {"shortest": digits(self.path[i].iloc[0]), "longest": digits(self.path[i].iloc[-1]), "long minus short": digits(self.path[i].iloc[-1] - self.path[i].iloc[0])} for i in self.path}).T
        return Table(self.title, t, note=f"{self.names[self.start].capitalize()} and {self.names[self.end]}. {self._note()}")

    def _beside(self, other: Facts) -> Table:
        a, b = self._names_of_two(other)
        t = pd.concat([f._timed(f.path.map(digits)).add_suffix(f" ({n})") for n, f in ((a, self), (b, other))], axis=1)
        return Table("Interest rates by maturity, side by side", t, note=self._note())

    def _few(self) -> Graph:
        d, _ = paper("one", ["one"])
        d.legend = []
        at = np.arange(len(self.path)) + 0.0
        names = [self.names[k] for k in self.path.index]
        for n, i in enumerate(self.path):
            s = self.path[i]
            d.data.append({"type": "scatter", "mode": "lines+markers", "x": [clean(v) for v in at], "y": numbers(s), "customdata": numbers(s), "text": names, "line": {"color": COLORS[n], "width": 2.6}, "marker": {"size": 7, "color": COLORS[n]}, "hovertemplate": f"<b>{self._day(i)}</b>, %{{text}}<br>%{{y:,.4~g}} percent<extra></extra>"})
            d.legend.append({"mark": "line", "text": self._day(i), "color": COLORS[n], "traces": [n]})
        self._y_axis(d, self.path)
        d.layout["xaxis"] = axis("Maturity of the loan", tickvals=[clean(v) for v in at], ticktext=names, range=[-0.4, len(at) - 0.6], zeroline=False, tickangle=-45)
        d.layout["margin"] |= {"r": 24}
        d.source = f"{'' if self.own else 'The distances on the axis are not in proportion to time. '}Data: {OWN if self.own else CURVES.said}"
        return d.finish(self.title, d.story([], [], self.story, [], self.text), [], [], "", height=440)


def interest_rates_by_maturity(countries=None, *, dates=None, data=None) -> Curve:
    """Interest rates of loans from one month to thirty years to the government of the United States, on one line for each day.

    dates: days or months, such as dates=["2022-01", "2023-04"]. The data have the first trading day of every month of 2022, 2023, and 2026.
    data: your own table with the columns months for the length of the loan, rate in percent a year, and date for several days

    pm.facts.interest_rates_by_maturity(dates=["2022-01", "2022-07", "2023-04"])
    pm.facts.interest_rates_by_maturity(dates="2026-10")
    """
    return Curve(locals())


# The extra interest of companies and banks ------------------------------------------------------------------

BANKS = File("ch10/fig10-3.csv", {"ted_spread": "libor", "cp_tbill_spread": "commercial_paper"}, "Federal Reserve Bank of St. Louis, TED spread; and Board of Governors of the Federal Reserve System, commercial paper, through FRED", kept=False, country="United States")
SPREADS = {
    "companies": What("companies", "extra interest of companies", "percentage points", (File("ch14/fig14-1.csv", {"spread": "companies"}, "U.S. Department of the Treasury, High Quality Market corporate bond yield curve; and Board of Governors of the Federal Reserve System, through FRED", kept=False, country="United States"),), label="companies", note="The rate of ten-year bonds of companies with a high credit rating (A or better), minus the rate of government bonds of ten years. Companies with a lower rating pay more."),
    "banks": What("libor", "extra interest of banks", "percentage points", (BANKS,), label="loans between banks (LIBOR)", note="The rate of three-month loans between banks, minus the one of three-month loans to the government. LIBOR ended in January 2022, and the commercial paper of banks goes on."),
    "commercial paper": What("commercial_paper", "extra interest of commercial paper", "percentage points", (BANKS,), label="commercial paper of banks", note="Commercial paper is a loan for a few months that a bank takes by selling a paper. Its extra interest is its rate minus the one of the government for the same time."),
    "money market": What("money_market", "extra interest of three months in the money market", "percentage points", (File("ch10/interbank_spreads_panel.csv", {"spread": "money_market"}, f"{OECD}, financial market statistics"),), label="money market", note="The rate of three-month loans between banks, minus the one of loans for one day. It also moves when people expect a new policy rate."),
}  # fmt: skip


def interest_rate_spreads(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines:
    """The extra interest that companies and banks pay, in percentage points more than a safe loan. In a crisis, it rises fast, because lenders are afraid to lose their money.

    countries: names, or a group. "euro area" is the money market of the whole area.
    measure: "companies" for bonds of companies with a high credit rating (A or better), "banks" for loans between banks and their commercial paper, "commercial paper" alone, or "money market". Other countries than the United States have only the money market. A list such as ["banks", "commercial paper"] shows both for one country.
    form: "level", or "change" for the change in percentage points over one year
    data: your own table with the columns country, year, and companies, in percentage points

    pm.facts.interest_rate_spreads(measure="banks", start=2005, end=2010)
    pm.facts.interest_rate_spreads(["Japan", "Euro area"], measure="money market", start=2005)
    pm.facts.interest_rate_spreads(start="2007-01", end="2010-12")
    """
    typed = locals()
    ask = whole_area(typed)
    word = str(measure).lower().strip() if measure is not None else None
    if data is None and measure is None and _abroad(typed):
        ask = ask | {"measure": "money market"}
    elif data is None and word == "banks":
        ask = ask | {"measure": ["banks", "commercial paper"]}
    story = "When did lenders ask for much more interest than in quiet years?" if year is None else "Where did banks pay much more interest for a longer loan?"
    made = Careful("interest_rate_spreads", ask, SPREADS, US, topic="extra interest of banks", model="is_mp()", story=story)
    made.typed = typed
    return made


# Long rates -------------------------------------------------------------------------------------------------

BOND_RATES = What("bond_rate", "interest rate of ten-year government bonds", "percent a year", (
    File("ch20/fig20-9.csv", {"": "bond_rate"}, "OECD, Main Economic Indicators, through FRED", wide={"yield_de": "Germany", "yield_es": "Spain", "yield_it": "Italy"}),
    File("ch20/yields_monthly.csv", {"yield": "bond_rate"}, "OECD, Main Economic Indicators, through FRED; and Eurostat"),
))  # fmt: skip


def government_bond_rates(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """The interest rate that governments pay for ten years, in each month since 1990 or later.

    countries: names, or a group. "euro area" is the group of its members, because each government has its own rate.
    form: "level", or "change" for the change in percentage points over one year
    data: your own table with the columns country, year, and bond_rate, in percent a year

    pm.facts.government_bond_rates(["Germany", "Greece", "Portugal"], start=2005)
    pm.facts.government_bond_rates("OECD", country="Japan", start=2000)
    pm.facts.government_bond_rates(["Germany", "Italy"], year=[1995, 2005, 2012])
    """
    typed = locals()
    story = "When were the rates of these countries almost the same, and when did they move apart?" if year is None else "Which governments pay a high rate, and do they have much debt?"
    none = {"Euro area": 'Each government of the euro area has its own rate, so there is no number for the whole area. Write countries="euro area" for all members, or ["Germany", "Italy"] for some of them.'}
    return Careful("government_bond_rates", typed, BOND_RATES, ["Germany", "Spain", "Italy"], model='government_debt(country="Italy")', story=story, out=none)


# The central bank and the banks -----------------------------------------------------------------------------

FED_ASSETS = File("ch14/fig14-9.csv", {i: i for i in ("long_term_treasuries", "mbs_agency_debt", "short_term_treasuries", "credit_market_facilities", "lending_and_other", "total_assets")}, FED, country="United States")
ASSETS_WORLD = File("ch14/cb_assets_world.csv", {"assets_gdp": "assets"}, f"{BIS}, central bank total assets; for Bolivia, {BANK_OF_BOLIVIA}, and {WDI}")
LAYERS = {
    "long-term bonds": ("long_term_treasuries", "long-term government bonds"),
    "mortgages": ("mbs_agency_debt", "mortgage bonds"),
    "short-term bonds": ("short_term_treasuries", "short-term government bonds"),
    "credit programs": ("credit_market_facilities", "credit programs in a crisis"),
    "other": ("lending_and_other", "loans to banks and other assets"),
}
ASSETS = {k: What(c, name, "billions of US dollars", (FED_ASSETS,), kind="amount", money=True, label=name) for k, (c, name) in LAYERS.items()} | {
    "total": What("total_assets", "assets of the central bank", "billions of US dollars", (FED_ASSETS,), kind="amount", money=True, label="all assets"),
    "percent of GDP": What("assets", "assets of the central bank", "percent of GDP", (ASSETS_WORLD,), label="all assets"),
}  # fmt: skip


LAYER_COLORS = (COLORS[0], COLORS[1], COLORS[2], COLORS[4], COLORS[5])  # without black, which is the line of the total


class Layers(Careful):
    """Parts that lie on each other, so that the top is their sum."""

    def _line_said(self, i: str) -> str:
        """A part that begins and ends at zero says nothing with its ends: the credit programs of a crisis."""
        s = self.path[i].dropna()
        if self.lines_of == "variables" and self.form == "level" and len(s) > 2 and max(s.iloc[0], s.iloc[-1]) < 0.01 * s.max():
            return f"{i}: almost nothing at the start and at the end, and at most {self._number(s.max())} {self._on(s.idxmax())}."
        return super()._line_said(i)

    def _few(self) -> Graph:
        g = super()._few()
        if len(self.whats) < 2 or self.form != "level":
            return g
        d, top = g._picture, self.path.fillna(0).cumsum(axis=1)
        for n, i in enumerate(self.path):
            t = d.data[n]
            color = LAYER_COLORS[n % len(LAYER_COLORS)]
            t |= {"y": numbers(top[i]), "customdata": numbers(self.path[i]), "fill": "tonexty" if n else "tozeroy", "mode": "lines", "fillcolor": _pale(color), "line": {"color": color, "width": 1}, "connectgaps": True}
            for k in d.legend:
                if k.get("traces") == [n]:
                    k["color"] = color
        one = self.path.sum(axis=1)
        d.data.append({"type": "scatter", "mode": "lines", "x": self._x(one.index), "y": numbers(one), "customdata": numbers(one), "line": {"color": INK, "width": 2}, "hovertemplate": self._hover("All together")})
        d.layout["yaxis"]["range"] = [0, digits(1.06 * float(one.max()))]
        for k in d.legend:
            k["mark"] = "square" if k["mark"] == "line" else k["mark"]
        d.legend.append({"mark": "line", "text": "all together", "color": INK, "traces": [len(d.data) - 1]})
        return g


def _pale(color: str) -> str:
    r, g, b = (int(color[k : k + 2], 16) for k in (1, 3, 5))
    return f"rgba({r},{g},{b},0.45)"


def central_bank_assets(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Layers:
    """What the central bank owns: the parts for the United States in each week, and the total in percent of GDP for other countries.

    measure: "total", "percent of GDP", or a part: "long-term bonds", "mortgages", "short-term bonds", "credit programs", "other", or a list of parts
    form: "level", or "change" with measure="percent of GDP". The billions of dollars have "level", "growth", "log", "index", and no "change".
    data: your own table with the columns country, year, and assets, in percent of GDP

    pm.facts.central_bank_assets(["Japan", "Euro area", "United States"])
    pm.facts.central_bank_assets("Bolivia")
    pm.facts.central_bank_assets(measure="total", start=2019)
    """
    typed = locals()
    ask = whole_area(typed) | ({"measure": "percent of GDP"} if measure is None and (_abroad(typed) or data is not None) else {})
    story = "When did the central bank buy many bonds, and which ones?" if ask["measure"] is None else "When did the central bank buy many bonds?" if year is None else "Which central banks own much compared with the GDP of their countries?"
    made = Layers("central_bank_assets", ask, ASSETS, US, several=list(LAYERS), topic="assets of the central bank", model='is_mp(country="United States")', story=story)
    made.typed = typed
    return made


def _loans(t: pd.DataFrame) -> pd.DataFrame:
    """The series of the financial database ends in 2021, and the one of the World Development Indicators goes on."""
    return t.assign(lending=t.bank_credit.where(t.year <= 2021, t.private_credit))


LENDING = What("lending", "bank loans to households and companies", "percent of GDP", (File("ch20/credit_wdi.csv", {"lending": "lending"}, f"World Bank, Global Financial Development Database, CC BY 4.0; and {WDI}", shape=_loans),))
LAST = 2021  # the last year of the first database
FAR = 5  # points between the two databases


def _two_databases(f: Lines) -> str:
    """How far the second database is from the first one, in the last year that both have."""
    if f._last_year <= LAST:
        return ""
    names = {code: i for i, code in world().drop_duplicates("country").set_index("country").code.items() if i in f.levels_of}
    t = raw(LENDING.files[0].path)
    t = t[(t.year == LAST) & t.iso3.isin(list(names))].dropna(subset=["bank_credit", "private_credit"]).assign(gap=lambda d: d.private_credit - d.bank_credit)
    first = f"The numbers come from one database until {LAST}, and from another one after it."
    change = f" A change from {LAST} to {LAST + 1} would mix the two, so it is left out." if f.form == "change" else ""
    if t.empty:
        return first + change
    if len(f.levels_of) > 8:
        far = int((t.gap.abs() > FAR).sum())
        return f"{first} In {LAST}, the two differ by more than {FAR} points in {far} of the {len(t)} countries that both have.{change}"
    rows = [(names[i], a, b) for i, a, b, gap in zip(t.iso3, t.bank_credit, t.private_credit, t.gap, strict=True) if abs(gap) >= 1]
    near = "" if len(rows) == len(t) else (" The other ones differ by less than 1 point." if rows else f" In {LAST}, the two differ by less than 1 point here.")
    told = f" In {LAST}, the first one has {listed([f'{a:.0f} percent for {the(i)}' if n == 0 else f'{a:.0f} for {the(i)}' for n, (i, a, _) in enumerate(rows)])}, and the second one has {listed([f'{b:.0f}' for *_, b in rows])}." if rows else ""
    return first + told + near + change


class Loans(Careful):
    """No change over a year goes from the first database to the second one."""

    def _formed(self, wide: pd.DataFrame, names: list[str], first: object, *more: object) -> pd.DataFrame:
        t = super()._formed(wide, names, first, *more)
        if self.form == "change" and not self.own:
            t.loc[(t.index > LAST) & (t.index <= LAST + (self.average or 1))] = np.nan
        return t

    def _read(self, table: pd.DataFrame, start: object, end: object, as_book: bool) -> None:
        super()._read(table, start, end, as_book)
        if self.form == "change" and not self.years and self.by != "decade":
            name = self.path.index.name
            self.path = self.path.reindex(range(int(self.path.index[0]), int(self.path.index[-1]) + 1)).rename_axis(name)

    def _few(self) -> Graph:
        g = super()._few()
        if self.form == "change":  # the year between the two databases stays open
            for t in g._picture.data:
                t["connectgaps"] = False
        return g

    def _bars(self, wide: pd.DataFrame, names: list[str], as_book: bool) -> None:
        if self.form == "change" and not self.own and any(a <= LAST < b or a == b == LAST + 1 for a, b in self.years):
            raise ValueError(f"The numbers until {LAST} and the ones after it come from two databases, so a change from one to the other says nothing. Choose years until {LAST}, or years after it.")
        super()._bars(wide, names, as_book)


def bank_lending(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """Bank loans to households and companies, in percent of GDP. Without years, you see 1998, 2002, 2007, and 2023.

    form: "level", or "change" for the change in percentage points from one year to the next
    data: your own table with the columns country, year, and lending, in percent of GDP

    pm.facts.bank_lending(["Bolivia", "Chile", "Peru"], start=1990)
    pm.facts.bank_lending(["Ireland", "Spain", "Germany"], year=[2002, 2007, 2012])
    pm.facts.bank_lending("Latin America and Caribbean", country="Bolivia", year=2020)
    """
    typed = locals()
    usual = countries is None and country is None and start is None and end is None and year is None
    story = "In which countries did loans grow much faster than GDP before 2007?" if usual else "When did loans grow much faster than GDP?" if year is None else "Where do households and companies owe much to banks?"
    return Loans("bank_lending", typed, LENDING, ["Greece", "Ireland", "Portugal", "Spain", "Italy", "Germany"], year=[1998, 2002, 2007, 2023], model='is_mp(country="United States")', story=story, tell=_two_databases)


# Prices of assets -------------------------------------------------------------------------------------------

SHARES = {
    "S&P 500": What("share_price", "real share prices", "index, in prices of September 2026", (File("ch04/fig4-3.csv", {"sp500_real": "share_price"}, f"S&P 500 index: {SHILLER}, and FRED; consumer prices: {BLS}", kept=False, country="United States"),), kind="index", note="The index is the S&P 500, about 500 large companies of the United States, after inflation. Before 1957 it had fewer companies. Dividends are not in it."),
    "all shares": What("share_price", "real share prices", "index, average of 2015 = 100", (
        File("ch04/share_prices.csv", {"real_index": "share_price"}, f"OECD, Main Economic Indicators, share prices, through FRED; and {BIS}, consumer prices"),
        File("ch10/share_prices_panel.csv", {"real_share_price": "share_price"}, f"{OECD}, share prices; and International Monetary Fund, consumer prices"),
    ), kind="index", note="Each country has its own index, after inflation, so the lines compare growth and not levels. Dividends are not in it.", about={"United States": "For the United States, this is the index of the New York Stock Exchange. Many large technology companies are at another exchange, and this index grew less than the S&P 500."}),
}  # fmt: skip


def share_prices(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines:
    """Real share prices in each month: the prices of shares after inflation. A share is a part of a company.

    measure: "S&P 500" for the large companies of the United States since 1920, or "all shares" for the index of the OECD, which has all companies at the main exchange of each country
    form: "level", "growth" in percent over one year, "log" for a ratio scale, or "index" with 100 at the start
    data: your own table with the columns country, year, and share_price, as an index above zero

    pm.facts.share_prices(["United States", "Japan", "Germany"], start=1985, form="index")
    pm.facts.share_prices(form="log")
    pm.facts.share_prices(start=1990)
    """
    typed = locals()
    _one_index(measure, SHARES)
    ask = typed | ({"measure": "all shares"} if measure is None and (_abroad(typed) or data is not None) else {})
    story = "When did share prices fall by a large part, and how long did they need to come back?" if year is None else "Where did share prices rise most?"
    made = Careful("share_prices", ask, SHARES, US, model='stock_price(country="United States")', story=story)
    made.typed = typed
    return made


def _one_index(measure: object, known: dict[str, What]) -> None:
    """Two indexes from two sources have two bases, so they do not belong on one axis."""
    if isinstance(measure, (list, tuple)) and len(measure) > 1:
        a, b = known
        raise ValueError(f'"{a}" and "{b}" come from different sources, and each index has its own base, so one graph cannot show both. Choose one measure, and compare the growth of the two: facts.compare(facts.change(measure="{b}", form="growth")).')


PRICE_EARNINGS = What("price_earnings", "price-earnings ratio of shares", "years of profits", (File("ch14/fig14-7.csv", {"cape": "price_earnings"}, SHILLER, kept=False, country="United States"),), kind="ratio", note="The price of the S&P 500 divided by the average profit of the ten years before, both after inflation.")


def share_prices_and_earnings(countries=None, *, start=None, end=None, form="level", data=None) -> Lines:
    """The price of shares divided by the yearly profits of the companies, in the United States in each month since 1881.

    The number says for how many years of profits a buyer pays. The dashed line is the average of all months in the graph.

    form: "level", "change" over one year, "log" for a ratio scale, or "index" with 100 at the start
    data: your own table with the columns country, year, and price_earnings, in years of profits

    pm.facts.share_prices_and_earnings(start=1990)
    pm.facts.share_prices_and_earnings(start=1920, end=1940)
    """
    return Careful("share_prices_and_earnings", locals(), PRICE_EARNINGS, US, beside=(AVERAGE,), shade=False, model='stock_price(country="United States")', story="When were shares expensive compared with profits, and what came after it?")


HOUSES = {
    "Case-Shiller": What("house_price", "real house prices", "index, average of 1953 = 100", (File("ch10/fig10-1.csv", {"real_home_price_index": "house_price"}, f"{SHILLER.replace('stock market data', 'home price data')}, and S&P CoreLogic Case-Shiller index", kept=False, country="United States"),), kind="index", note="House prices after inflation."),
    "BIS": What("house_price", "real house prices", "index, 2010 = 100", (
        File("ch10/house_prices_panel.csv", {"real_house_price": "house_price"}, f"{BIS}, residential property prices"),
    ), kind="index", note="Inflation is taken out of these prices. Each country has its own index, so the lines compare growth and not levels."),
}  # fmt: skip


def house_prices(countries=None, *, country=None, start=None, end=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines:
    """Real house prices: the prices of houses after inflation, in the United States since 1953 and in 57 other countries.

    measure: "Case-Shiller" for the United States in each month, or "BIS" for the index of each quarter that all countries have, from the Bank for International Settlements
    form: "level", "growth" in percent over one year, "log" for a ratio scale, or "index" with 100 at the start
    data: your own table with the columns country, year, and house_price, as an index above zero

    pm.facts.house_prices(["United States", "Japan", "Spain"], start=1980, form="index")
    pm.facts.house_prices("OECD", country="Japan", start=2000, form="index")
    pm.facts.house_prices(form="growth")
    """
    typed = locals()
    _one_index(measure, HOUSES)
    ask = typed | ({"measure": "BIS"} if measure is None and (_abroad(typed) or data is not None) else {})
    story = "When did house prices rise much faster than other prices, and when did they fall?" if year is None else "Where did house prices rise most?"
    made = Careful("house_prices", ask, HOUSES, US, model='investment(country="United States")', story=story)
    made.typed = typed
    return made


__all__ = [
    "policy_interest_rate", "policy_interest_rate_forecasts", "nominal_and_real_interest_rates", "interest_rates_by_maturity", "interest_rate_spreads", "government_bond_rates", "central_bank_assets", "bank_lending",
    "share_prices", "share_prices_and_earnings", "house_prices",
]  # fmt: skip
