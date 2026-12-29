"""Lines over the years, and bars for chosen years: one for each country, each group of countries, or each variable of one country."""

from __future__ import annotations

import math
import re
from collections.abc import Callable
from dataclasses import dataclass, replace

import numpy as np
import pandas as pd

from pymacro102._facts import OWN, listed, match, world
from pymacro102._groups import groups
from pymacro102._live import NAME, Graph, pick, words
from pymacro102._look import ALONG, BLUE, GAP, GUESS, INK, SHIFT, axis
from pymacro102._study import said
from pymacro102._table import Table
from pymacro102._words import capital, clean, suggest, the
from pymacro102.facts._ask import What, by_of, choose, form_of, in_file, time_of, when, who, without, years_of
from pymacro102.facts._core import Facts, digits, once
from pymacro102.facts._own import own_table, small
from pymacro102.models.truedata import numbers
from pymacro102.models.yearlines import paper, ratio_ticks

COLORS = (BLUE, ALONG, SHIFT, INK, GUESS, GAP, "#5a7d9a", "#b0413e", "#7a5195", "#3f7f3f")
MANY = 8  # more countries are gray lines around their middle
FEWEST = 3  # countries for the middle of a group
COVER = 0.9
NAMED = 30  # more bars have no names below them
PALE = "#c9c9c9"
LONGEST = 46  # letters that fit beside the vertical axis
RECESSIONS = (  # of the United States, the first and the last month: National Bureau of Economic Research
    ("1929-09", "1933-03"), ("1937-06", "1938-06"), ("1945-03", "1945-10"), ("1948-12", "1949-10"), ("1953-08", "1954-05"), ("1957-09", "1958-04"), ("1960-05", "1961-02"), ("1970-01", "1970-11"),
    ("1973-12", "1975-03"), ("1980-02", "1980-07"), ("1981-08", "1982-11"), ("1990-08", "1991-03"), ("2001-04", "2001-11"), ("2008-01", "2009-06"), ("2020-03", "2020-04"),
)  # fmt: skip


@dataclass(frozen=True)
class Beside:
    """A line that belongs to another one: the average of all years, or growth of 2 percent a year."""

    name: str
    make: Callable[[pd.Series], pd.Series]
    forms: tuple[str, ...] = ("level", "log")


def slope(names: list[str]) -> int:
    """The names below bars stand at an angle when a phone has no room for them side by side."""
    return -45 if len(names) * max(len(i) for i in names) > 36 else 0


AVERAGE = Beside("average of these years", lambda s: pd.Series(s.mean(), s.index), ("level",))


class Lines(Facts):
    """The answer of a function that follows something over the years."""

    graphs = {"over time": "_draw"}
    tables = {"years": "_years_table", "countries": "_countries_table"}
    rows = "years"  # what stands on the horizontal axis
    projected = projection = None

    def __init__(
        self, function: str, typed: dict, what: What | dict[str, What], usual: list[str], start: object = None, end: object = None, *, year: object = None, several: list[str] | None = None, topic: str = "",
        model: str = "", story: str = "", story_one: str = "", beside: tuple[Beside, ...] = (), shade: bool = True, projected: tuple[int, str] | None = None, story_year: str = "",
    ):  # fmt: skip
        """usual, start, end, year: what the figure of the book shows. They count only when the student types no countries and no years.
        several: the measures that stand together in one graph of one country, when the student chooses none.
        projected: the first year that is a projection, and whose projection it is.
        story_year: the question for the bars of year=. Without it, the bars have a neutral question."""
        self.function, self.typed, self.model, self.story, self.topic = function, typed, model, story, topic
        self.whats = self._measures(what, typed.get("measure"), several, typed)
        self.by, self.average = by_of(typed.get("by")), typed.get("average")
        country, countries, own = typed.get("country"), typed.get("countries"), typed.get("data")
        as_book = country is None and countries is None and own is None
        if typed.get("year") is None and typed.get("start") is None and typed.get("end") is None:
            year, start, end = (None if self.by or self.average else year, start, end) if as_book else (None, None, None)
        else:
            year, start, end = typed.get("year"), typed.get("start"), typed.get("end")
        if year is not None and (start is not None or end is not None):
            raise ValueError("Choose years with year=, or a period with start= and end=, and not both.")
        when(start, end)
        self.years = None if year is None else years_of(year)
        if self.years and len(self.years) == 1 and self.years[0][0] == self.years[0][1] and typed["form"] == "index":
            raise ValueError(f"An index compares years, and here is only {self.years[0][0]}. Write two years, such as year=[{self.years[0][0] - 10}, {self.years[0][0]}], and the first one is 100.")
        if self.years and self.by == "decade":
            raise ValueError('by="decade" needs a period with start= and end=, and not year=.')
        if self.average is not None and (isinstance(self.average, bool) or not isinstance(self.average, (int, np.integer)) or self.average < 1):
            raise ValueError(f"average is a number of years, such as average=10, and not {self.average!r}.")
        self.own = own is not None
        early = typed.get("start") if typed.get("start") is not None else min(a for a, _ in self.years) if self.years and not as_book else None
        self.file = None if self.own else self._choose(country, countries, usual, early)
        self.whats = [in_file(w, self.file) for w in self.whats]
        self.what = self.whats[0]
        for w in self.whats:
            self.form = form_of(typed.get("form") or "level", w)
        table = own_table(own, country, self.whats) if self.own else self.file.table()
        if typed.get("measure") is None:  # a stand-in for one country may lack one of them
            self.whats = [w for w in self.whats if w.column in table] or self.whats
        self.people = who(country, countries, list(dict.fromkeys(table.country)) if self.own else usual, table)
        if gone := [w for w in self.whats if w.column not in table]:
            if len(self.whats) == 1 or len(gone[0].files[0].names()) == 1:
                raise ValueError(f"The data have no {gone[0].name} for {listed([the(i) for i in self.people.names[:3]])}. They have it for {listed([the(i) for i in gone[0].files[0].names()[:3]])}.")
            raise ValueError(f"{capital(listed([w.short for w in self.whats]))} come from different sources, so they need two graphs. Choose one measure.")
        self.lines_of = "variables" if len(self.whats) > 1 else "countries"
        if len(self.whats) > 1 and len(self.people.names) > 1 and self.years and len(self.years) == 1 and self.by is None:
            self.lines_of = "both"  # one year: a bar for each measure of each country
        elif len(self.whats) > 1 and len(self.people.names) > 1:
            names = listed([w.short for w in self.whats])
            raise ValueError(f"For one country, this graph shows {names} together. For {len(self.people.names)} countries, choose one of them with measure=, such as measure={self._first_measure!r}, or one year with year=.")
        self.projection = projected if not self.own else None
        self.projected = self.projection if self.years is None and self.by is None else None
        self._read(table, start, end, as_book)
        if self.projected and self.projected[0] > int(self.end if not self.dated else self.end.year):
            self.projected = None
        self.beside = {b.name: b.make(self.path.iloc[:, 0].dropna()) for b in beside if self.years is None and self.by is None and self.path.shape[1] == 1 and self.form in b.forms and self.average is None}
        self.data = self.path.copy()
        self.worlds = (next(iter(self.graphs)),) if self._crowd else ()
        self.shade = shade and self.lines_country == "United States" and self.years is None and self.by is None
        self.text = self._said()
        if story_one and self.lines_country:  # a question for one country, and not for a comparison
            self.story = story_one

    # What the student chose ----------------------------------------------------------------------------

    def _choose(self, country: object, countries: object, usual: list[str], start: object):
        """The file with all measures. A stand-in for one country may lack one of them, when the student chose none."""
        first, end = self.whats[0], self.typed.get("end")
        every = replace(first, files=tuple(dict.fromkeys(f for w in self.whats for f in w.files)))
        found = choose(every, country, countries, usual, start, end, tuple(w.column for w in self.whats))
        one = country if country is not None else countries if isinstance(countries, str) else countries[0] if isinstance(countries, (list, tuple)) and len(countries) == 1 else None
        if len(self.whats) > 1 and self.typed.get("measure") is None and one is not None and one not in found.names() and (other := choose(first, country, countries, usual, start, end)) is not found and not set(other.names()).isdisjoint({one, match(one, world())}):
            return other
        return found

    def _measures(self, what: What | dict[str, What], typed: object, several: list[str] | None, all_typed: dict) -> list[What]:
        if isinstance(what, What):
            return [what]
        self._first_measure = next(iter(what))
        if typed is None:
            return [what[i] for i in several] if several else [what[self._first_measure]]
        names = [typed] if isinstance(typed, str) else list(typed) if isinstance(typed, (list, tuple)) else [str(typed)]
        found = []
        for i in names:
            word = " ".join(str(i).lower().replace("_", " ").split())
            key = next((k for k, w in what.items() if word in (k.lower(), w.name.lower(), w.short.lower())), None)
            if key is None:
                raise ValueError(f"There is no measure {i!r} here.{suggest(word, what)} You can choose: {', '.join(repr(k) for k in what)}.")
            found.append(what[key])
        if len({(w.unit.split(",")[0], w.kind) for w in found}) > 1 and str(all_typed["form"]).lower() not in ("growth", "index"):
            raise ValueError(f"{capital(listed([w.short for w in found]))} have different units, so they need two graphs. Choose one measure.")
        return found

    @property
    def lines_country(self) -> str | None:
        """The one country of the whole graph, or None."""
        return self.levels_of[0] if len(self.levels_of) == 1 else None

    @property
    def _crowd(self) -> bool:
        return self.lines_of == "countries" and self.path.shape[1] > MANY if self.years is None else len(self.path) > NAMED

    # The numbers ---------------------------------------------------------------------------------------

    def _read(self, table: pd.DataFrame, start: object, end: object, as_book: bool) -> None:
        dated = isinstance(table.time.iloc[0], pd.Timestamp)
        names = [i for i in self.people.names if i in set(table.country)]
        if self.lines_of == "both":
            self._bars_of_measures(table, names, as_book)
            return
        if self.lines_of == "variables":
            wide = table[table.country == self.people.names[0]].set_index("time")[[w.column for w in self.whats]].rename(columns={w.column: capital(w.short) for w in self.whats}).sort_index()
            names = list(wide)
        else:
            keep = [*names, *(["United States"] if self.form == "relative" else [])]
            wide = table[table.country.isin(keep)].pivot(index="time", columns="country", values=self.what.column)
        wide = wide.dropna(how="all")
        if wide.empty:
            have = list(dict.fromkeys(table.country))
            alone = "" if self.own else f" These numbers are about {the(have[0])} alone. For another country, use your own table with data=." if len(have) == 1 else f" They have only {listed([the(i) for i in have])}." if len(have) <= 6 else ""
            raise ValueError(f"The data have no {self.what.name.removeprefix('the ')} for {listed([the(i) for i in self.people.names[:3]])}.{alone}")
        if self.form == "relative" and (self.lines_of == "variables" or names == ["United States"]):
            raise ValueError(f'form="relative" compares other countries with the United States. Choose them, such as ["Bolivia", "Japan"]{", and one measure with measure=" if self.lines_of == "variables" else ""}.')
        if self.form == "relative" and "United States" not in wide:
            raise ValueError('form="relative" compares with the United States, and these data do not have it. Try form="index".')
        self.step = 1
        if dated:
            gap = float(np.median(np.diff(wide.index.to_numpy()).astype("timedelta64[D]").astype(float))) if len(wide) > 1 else 365
            self.step = 52 if gap < 10 else 12 if gap < 45 else 4 if gap < 120 else 2 if gap < 250 else 1
            if self.step > 1 and (self.years or self.by or self.lines_of == "countries" and len(names) > MANY):
                wide = self._yearly(wide)
                dated = False
            elif self.step in (4, 12):
                wide = wide.asfreq("QS" if self.step == 4 else "MS")
        if not dated:
            self.step = 1
            wide = wide.reindex(range(int(wide.index.min()), int(wide.index.max()) + 1))
        self.dated = dated
        first, last = self._ends(wide, start, end)
        if self.lines_of == "variables" and self.form == "index" and len(whole := wide.loc[first:last].dropna()):
            first = whole.index[0]  # all variables need the same first year, or their indexes do not fit together
        inside = wide.loc[first:last]
        self.wide = wide
        if self.years:
            self._bars(wide, names, as_book)
            return
        good = [i for i in names if i in wide and inside[i].notna().sum() >= 2]
        self.missing = [i for i in self.people.asked if self.lines_of == "countries" and i not in good]
        if not good:
            raise ValueError(f"The data have no {self.what.name.removeprefix('the ')} for {listed([the(i) for i in self.people.names[:3]])} in these years. They begin in {self._time(wide.index[0])} and end in {self._time(wide.index[-1])}.")
        self.levels = wide[good]
        self.levels_of = good if self.lines_of == "countries" else [self.people.names[0]]
        self.path = self._formed(wide, good, first).loc[first:last].dropna(how="all")
        if self.path.empty:
            raise ValueError(f"There are too few years for this form of {self.what.name}. Choose an earlier start.")
        if self.by == "decade":
            self.path = self._decades(first, last)
        elif self.by:
            self.path = self._middles(self.path)
        self.path = self.path.dropna(axis=1, how="all")
        self.path.index.name = "decade" if self.by == "decade" else {1: "year", 2: "date", 4: "quarter", 12: "month", 52: "week"}[self.step]
        self.path.columns.name = None
        self.start, self.end = self.path.index[0], self.path.index[-1]

    def _yearly(self, wide: pd.DataFrame) -> pd.DataFrame:
        """The average of each year with at least 80 percent of its months."""
        g = wide.groupby(wide.index.year)
        return g.mean().where(g.count() >= 0.8 * self.step) if self.step > 2 else g.mean()

    def _ends(self, wide: pd.DataFrame, start: object, end: object) -> tuple:
        if self.dated:
            return time_of("start", start) or wide.index[0], time_of("end", end, True) or wide.index[-1]
        a, b = (v if v is None or isinstance(v, (int, np.integer)) else time_of(n, v).year for n, v in (("start", start), ("end", end)))
        return wide.index[0] if a is None else a, wide.index[-1] if b is None else b

    def _formed(self, wide: pd.DataFrame, names: list[str], first: object) -> pd.DataFrame:
        w, n = wide[names], self.step * (self.average or 1)
        if self.dated and self.step == 2 and (self.form in ("growth", "change") or self.average):
            raise ValueError("The dates of these numbers are not equally far apart, so a change over one year is not possible. Compare years with year=, such as year=[2005, 2025].")
        if self.form in ("growth", "log", "index", "relative") and (low := w.columns[(w <= 0).any()]).size:
            raise ValueError(f'form="{self.form}" needs numbers above zero, and the numbers of {self.what.name if self.lines_of == "countries" else low[0].lower()} are zero or below in some {"years" if not self.dated else "months"}. Try form="level".')
        if self.form == "growth":  # over one year, or over the years of average=, as a rate for one year
            return 100 * ((w / w.shift(n)) ** (self.step / n) - 1)
        if self.form == "change":
            w = w.diff(self.step)
        elif self.form == "relative":
            w = 100 * w.div(wide["United States"], axis=0)
        elif self.form == "index":
            base = w.loc[first:].bfill().iloc[0]
            w = 100 * w / base
        return w.rolling(n).mean() if self.average and self.average > 1 else w

    def _decades(self, first: int, last: int) -> pd.DataFrame:
        """One number for each ten years: an average, or the constant rate of growth that gives the same rise."""
        rows = {}
        for a in range(first // 10 * 10, last + 1, 10):
            if self.form == "growth":
                w = self.levels.loc[max(a, first) : min(a + 10, last)].dropna(how="all")
                if len(w) >= 5:
                    rows[a] = 100 * ((w.iloc[-1] / w.iloc[0]) ** (1 / (w.index[-1] - w.index[0])) - 1)
            elif len(w := self.path.loc[max(a, first) : min(a + 9, last)]) >= 5:
                rows[a] = w.mean().where(w.notna().sum() >= COVER * len(w))
        if not rows:
            raise ValueError('by="decade" needs at least five years. Choose a longer period.')
        return pd.DataFrame(rows).T

    def _middles(self, t: pd.DataFrame, least: float = COVER) -> pd.DataFrame:
        """The median country of each group, always of the same countries, so that a line does not move because a country comes in."""
        g = groups().set_index("country")
        column = g["region" if self.by == "region" else "income"]
        full = t.dropna(axis=1, thresh=math.ceil(least * len(t)))
        self.count, out = {}, {}
        order = ["high", "upper middle", "lower middle", "low"] if self.by == "income" else sorted(column.dropna().unique())
        for name in order:
            mine = [i for i in full if column.get(i) == name]
            if len(mine) >= FEWEST:
                label = f"{name.capitalize()} income" if self.by == "income" else name
                out[label], self.count[label] = full[mine].median(axis=1), len(mine)
        if not out:
            if not self.own and self.file.country:
                raise ValueError(f"These numbers are about {the(self.file.country)} alone, so there are no groups of countries. Leave out by=.")
            raise ValueError("No group has three countries with data for almost all of these years. Choose a later start, or more countries.")
        return pd.DataFrame(out)

    def _bars(self, wide: pd.DataFrame, names: list[str], as_book: bool) -> None:
        """One number for each country and each year, or for the average of a period."""
        out = {}
        for a, b in self.years:
            key = str(a) if a == b else f"{a} to {b}"
            if a not in wide.index or b not in wide.index:
                raise ValueError(f"The data have the years {self._time(wide.index[0])} to {self._time(wide.index[-1])}, and not {key}.")
            here = [i for i in names if i in wide]
            if self.form == "growth" and a != b:
                out[key] = 100 * ((wide[here].loc[b] / wide[here].loc[a]) ** (1 / (b - a)) - 1)
            elif self.form == "change" and a != b:
                out[key] = wide[here].loc[b] - wide[here].loc[a]
            else:
                t = self._formed(wide, here, wide.index[0] if self.form != "index" else self.years[0][0]).loc[a:b]
                out[key] = t.mean().where(t.notna().sum() >= COVER * len(t))
        t = pd.DataFrame(out)
        t = t.dropna() if self.lines_of == "countries" and len(names) > MANY else t.dropna(how="all")
        if t.empty:
            raise ValueError(f"The data have no {self.what.name.removeprefix('the ')} for {listed([the(i) for i in self.people.names[:3]])} in {listed(list(out))}.")
        self.missing = [i for i in self.people.asked if self.lines_of == "countries" and i not in t.index]
        self.levels_of = list(t.index) if self.lines_of == "countries" else [self.people.names[0]]
        self.levels = wide
        if self.by:
            t = self._middles(t.T, 1.0).T
        elif not as_book:
            t = t.sort_values(t.columns[-1], ascending=False)
        t.index.name, t.columns.name = "group" if self.by else "country" if self.lines_of == "countries" else "", None
        self.path, self.start, self.end = t, self.years[0][0], self.years[-1][1]
        self.graphs, self.tables = {"countries": "_draw_bars"}, {"countries": "_bars_table"}

    def _bars_of_measures(self, table: pd.DataFrame, names: list[str], as_book: bool) -> None:
        """One year, or the average of one period: for each country one number of each measure."""
        out = {}
        whats, people = self.whats, self.people
        for w in whats:
            self.what, self.lines_of = w, "countries"
            self._read(table, None, None, as_book)
            out[capital(w.short)] = self.path.iloc[:, 0]
        self.years_said = self.path.columns[0]
        self.what, self.lines_of = whats[0], "both"
        t = pd.DataFrame(out).dropna(how="all")
        t = t.loc[[i for i in names if i in t.index]] if as_book else t.sort_values(t.columns[0], ascending=False)
        t.index.name, self.levels_of = "country", list(t.index)
        self.missing = [i for i in people.asked if i not in t.index]
        self.path = t

    # Words ---------------------------------------------------------------------------------------------

    def _time(self, t: object, long: bool = True) -> str:
        if not isinstance(t, pd.Timestamp):
            return str(int(t))
        step = self.step
        if step == 4:
            return f"{t.year} Q{t.quarter}"
        if step in (2, 12):
            return f"{t:%B %Y}" if long else f"{t:%Y-%m}"
        return f"{t:%B} {t.day}, {t.year}" if long else f"{t:%Y-%m-%d}"

    @property
    def _last_year(self) -> int:
        return self.end.year if isinstance(self.end, pd.Timestamp) else int(self.end) + (9 if self.by == "decade" else 0)

    @property
    def source(self) -> str:
        return OWN if self.own else self.file.said

    @property
    def unit(self) -> str:
        change = "percentage points" if self.what.unit.startswith("percent") else self.what.unit
        return {"growth": "percent a year", "change": change, "index": f"{self._base} = 100", "relative": "United States = 100"}.get(self.form, self.what.unit)

    @property
    def _base(self) -> str:
        if self.years:
            return str(self.years[0][0])
        first = self.levels.loc[self.path.index[0] :].dropna(how="all").index[0]
        same = self.levels.loc[first].notna().all()
        return self._time(first) if same else "first year of each country"

    @property
    def title(self) -> str:
        one = len(self.whats) == 1
        name = self.what.name if one else self.topic if self.topic and self.typed.get("measure") is None else listed([w.short for w in self.whats])
        if self.form in ("growth", "change"):
            name = name if one or not self.topic else name[:1].lower() + name[1:]
        else:
            name = name.removeprefix("the ")
        t = {"growth": f"Growth of {name}", "change": f"Change of {name}", "relative": f"{capital(name)}, compared with the United States"}.get(self.form, capital(name))
        where = "" if not self.lines_country else " in your data" if self.lines_country == "My data" else f" in {the(self.lines_country)}"
        return t + where + {"region": " by region", "income": " by income group", "decade": " by decade"}.get(self.by or "", "")

    @property
    def _back(self) -> str:
        """What follows a number: percent, points, or nothing."""
        percent = self.what.unit.startswith("percent")
        size = self.what.after or (f" {self._size[0]}" if self._size else "")
        return {"growth": " percent", "change": " points" if percent else size, "index": "", "relative": ""}.get(self.form, " percent" if percent else size)

    @property
    def _size(self) -> tuple[str, str] | None:
        """Of a unit such as millions of people, or trillions of dollars: the word after a number, and the sign in front of it."""
        found = re.match(r"(thousand|million|billion|trillion|year)s? of ((?:US )?dollars)?", self.what.unit)
        return (f"{found[1]}s" if found[1] == "year" else found[1], "$" if found[2] else "") if found else None

    def _number(self, v: float) -> str:
        if v and abs(v) < 0.005 and self.form in ("level", "log"):
            return "almost 0" + self._back
        if self.form in ("level", "log") and self._size and not self.what.after:
            return f"{self._size[1]}{said(v) if abs(v) >= 1 or v == 0 else said(v, 2)}{self._back}"
        if self.form in ("level", "log"):
            text = f"${v:,.0f}" if self.what.money and abs(v) >= 100 else ("$" if self.what.money else "") + said(v, 2 if 0 < abs(v) < 1 or self.what.kind == "ratio" and abs(v) < 10 else 1)
            return text + self._back
        return said(v) + self._back

    def _countries_said(self) -> str:
        if self.by in ("region", "income"):
            return f"{sum(self.count.values())} {self.people.words or 'countries'} with data for almost all of these years"
        n = len(self.levels_of)
        if n > 1 and self.people.words and self.people.marked and self.people.added:
            return f"{n - 1} {self.people.words}, and {the(self.people.marked)}"
        if n > 2 and "Euro area" in self.levels_of:  # it is no country
            return f"{n - 1} {self.people.words or 'countries'} and the euro area"
        return f"{n} {self.people.words or 'countries'}" if n > 1 else the(self.levels_of[0])

    def _line_said(self, i: str) -> str:
        s = self.path[i].dropna()
        a, b = s.index[0], s.index[-1]
        label = f"the {a}s to the {b}s" if self.by == "decade" else f"{self._time(a)} to {self._time(b)}"
        who_ = i if self.by in ("region", "income") or self.lines_of == "variables" else capital(the(i))
        if len(s) == 1:
            return f"{who_}: {self._number(s.iloc[0])} in {self._time(a)}."
        return f"{who_}: from {self._number(s.iloc[0])} to {self._number(s.iloc[-1])}, {label}."

    def _said(self) -> str:
        parts = []
        if self.lines_of == "both":
            parts.append(f"{capital(self._countries_said())}, {self.years_said}.")
            named = [self.people.marked] if self.people.marked in self.path.index else list(self.path.index)[:3]
            for i in named:
                parts.append(f"{capital(the(i))}: {listed([f'{k[:1].lower() + k[1:]} {self._number(v)}' for k, v in self.path.loc[i].dropna().items()])}.")
        elif self.years:
            last = self.path.columns[-1]
            s = self.path[last].dropna().sort_values(ascending=False)
            if len(s) > 1 and self.lines_of == "countries":
                parts.append(f"{capital(self._countries_said())}.")
            named = capital if self.by or self.lines_of == "variables" else lambda i: capital(the(i))
            if self.lines_of == "variables":
                parts += [f"{i}: {listed([f'{self._number(v)} in {k}' for k, v in self.path.loc[i].dropna().items()])}." for i in s.index]
            elif len(s) > 1:
                in_text = (lambda i: i) if self.by else the
                parts.append(f"In {last}, the largest number is the one of {in_text(s.index[0])} with {self._number(s.iloc[0])}, and the smallest is the one of {in_text(s.index[-1])} with {self._number(s.iloc[-1])}.")
            marked = self.people.marked if self.people.marked in s.index else s.index[0] if len(s) == 1 else None
            if marked and self.lines_of == "countries":
                parts.append(f"{named(marked)}: {listed([f'{self._number(v)} in {k}' for k, v in self.path.loc[marked].dropna().items()])}.")
        else:
            names = [self.people.marked] if self.people.marked in self.path and len(self.whats) == 1 else list(self.path)[: 6 if self.lines_of == "variables" else 3]
            if self.by != "decade" and self.path.shape[1] > 1:
                parts.append(f"{capital(self._countries_said())}, {self._time(self.start)} to {self._time(self.end)}.")
            if self.by in ("region", "income"):
                last = self.path.iloc[-1].dropna().sort_values()
                parts.append(f"In {self._time(self.path.index[-1])}, the largest number is the one of {last.index[-1]} with {self._number(last.iloc[-1])}, and the smallest is the one of {last.index[0]} with {self._number(last.iloc[0])}." if len(last) > 1 else self._line_said(names[0]))
            else:
                told = f", {self._time(self.start)} to {self._time(self.end)}."  # said once for all lines
                parts += [self._line_said(i).replace(told, ".") if self.path.shape[1] > 1 and self.by != "decade" else self._line_said(i) for i in names]
            if self.path.shape[1] == 1 and len(s := self.path.iloc[:, 0].dropna()) > 4:
                top, low = s.idxmax(), s.idxmin()
                ends = {s.index[0], s.index[-1]}
                told = [f"{name} number is {self._number(s[k])} {'on' if self.dated and self.step == 52 else 'in'} {'the ' if self.by == 'decade' else ''}{self._time(k)}{'s' if self.by == 'decade' else ''}" for name, k in (("the largest", top), ("the smallest", low)) if k not in ends]
                parts += [f"{capital(' and '.join(told))}."] if told else []
        if self.average and self.average > 1:
            parts.append(f"Each number is the {'growth rate' if self.form == 'growth' else 'average'} of the {self.average} years that end there.")
        if self.by in ("region", "income"):
            parts.append("Each number is the one of the median country of a group, and every country counts the same. The groups are the ones of the World Bank of today.")
        elif self.people.words not in ("", "countries") and len(self.levels_of) > 1:
            parts.append("The group has its members of today in every year.")
        if self.shade and self._span <= 110:
            parts.append("Gray areas are recessions.")
        if self.projected:
            parts.append(f"From {self.projected[0]} on, the dashed {'lines are projections' if self.path.shape[1] > 1 else 'line is a projection'} ({self.projected[1]}).")
        elif self.projection and self._last_year >= self.projection[0]:
            parts.append(f"Numbers for {self.projection[0]} and later years are projections ({self.projection[1]}).")
        if not self.own:  # a table of the student has its own meaning
            parts.append(once(*(w.note for w in self.whats), self.file.notes, *(text for w in self.whats for i, text in w.about.items() if i in self.people.asked)))
        parts += [i for i in (without(self.missing), small(self.levels.reset_index().rename(columns={self.levels.columns[0]: self.what.column}), [self.what]) if self.own and self.lines_of == "countries" else "") if i]
        return " ".join(i for i in parts if i)

    def _sources(self) -> list[dict]:
        years = f"{self._time(self.start)} to {self._time(self.end)}" if not self.years else self.years_said if self.lines_of == "both" else ", ".join(self.path.columns)
        return [{"variable": w.short, "what it is": capital(w.name), "unit": w.unit, "years": years, "source": self.source} for w in self.whats]

    # Tables --------------------------------------------------------------------------------------------

    def _note(self, more: str = "") -> str:
        unit = "natural logarithm" if self.form == "log" else self.unit.split(",")[0] if self.lines_of == "both" else self.unit
        return f"{more}{capital(unit)}. Data: {self.source}"

    def _timed(self, t: pd.DataFrame) -> pd.DataFrame:
        if self.dated:
            name = t.index.name
            t = t.set_axis([self._time(i, long=False) for i in t.index])
            t.index.name = name
        return t

    def _years_table(self, every: int | None = None) -> Table:
        path, n = self.path, self.path.shape[1]
        if n > MANY:
            mark = self.people.marked
            path = path[[*([mark] if mark in path else []), *[i for i in path if i != mark]][:6]]
        t = (np.log(path) if self.form == "log" else path).map(digits)
        for name, line in self.beside.items():
            t[capital(name)] = (np.log(line) if self.form == "log" else line).reindex(t.index).map(digits)
        return Table(self.title, self._timed(t), self.text, every=every, note=self._note(f"{n} countries. This table shows {path.shape[1]} of them, and .data has all. " if n > MANY else ""))

    def _countries_table(self) -> Table:
        rows = {}
        kind = f"{self.path.index.name}" if self.by != "decade" else "decade"
        for i in self.path:
            s = self.path[i].dropna()
            rows[i] = {f"first {kind}": self._time(s.index[0], False), "first": digits(s.iloc[0]), f"last {kind}": self._time(s.index[-1], False), "last": digits(s.iloc[-1]), "average": digits(s.mean()), "smallest": digits(s.min()), "largest": digits(s.max())}
        t = pd.DataFrame(rows).T
        for c in ("first", "last", "average", "smallest", "largest"):
            t[c] = t[c].astype(float)
        return Table(self.title, t, note=f"{capital(self.unit)}. Data: {self.source}")

    def _bars_table(self) -> Table:
        t = (np.log(self.path) if self.form == "log" else self.path).map(digits)
        return Table(self.title, t, self.text, note=self._note())

    def _beside(self, other: Facts) -> Table:
        a, b = self._names_of_two(other)
        if bool(self.years) != bool(other.years):
            raise ValueError("One of the two shows chosen years, and the other one a period. Give both year=, or both start= and end=.")
        if self.years:
            t = pd.concat([f.path.map(digits).add_suffix(f" ({n})") for n, f in ((a, self), (b, other))], axis=1)
        else:
            t = pd.DataFrame({f"{k} ({n})": getattr(f.path, how)().map(digits) for n, f in ((a, self), (b, other)) for k, how in (("average", "mean"), ("smallest", "min"), ("largest", "max"))})
        when_ = {n: f"{f._time(f.start)} to {f._time(f.end)}" if f.start != f.end else f._time(f.start) for n, f in ((a, self), (b, other))}
        units = f"{capital(self.unit)}" if self.unit == other.unit else f"{a}: {self.unit}. {b}: {other.unit}"
        return Table(f"{capital(self.topic if self.topic and len(self.whats) > 1 else self.what.name)}: {a}, and {b}", t, note=f"{'; '.join(f'{n}: {v}' for n, v in when_.items())}. {units}. Data: {'; '.join(dict.fromkeys([self.source, other.source]))}")

    # The graph -----------------------------------------------------------------------------------------

    @property
    def _span(self) -> int:
        return (self.end.year - self.start.year) if self.dated else int(self.end) - int(self.start)

    def _x(self, index: pd.Index) -> list:
        return [f"{i:%Y-%m-%d}" for i in index] if self.dated else [int(i) for i in index]

    def _at(self, s: pd.Series) -> list:
        return numbers(np.log2(s), 5) if self.form == "log" else numbers(s)

    @property
    def _axis_name(self) -> str:
        name = {"growth": "Growth", "change": "Change"}.get(self.form) or capital(self.what.name.removeprefix("the ") if len(self.whats) == 1 else "")
        unit = self.unit.split(",")[0] + (", ratio scale" if self.form == "log" else "")
        whole = f"{name} ({unit})"
        return whole if name and len(whole) <= LONGEST else capital(unit)  # the title of the graph has the name too

    def _y_axis(self, d, seen: pd.DataFrame, zero: bool = True) -> None:
        low, high = float(seen.min().min()), float(seen.max().max())
        if self.form == "log":
            a, b = math.log2(low), math.log2(high)
            room = 0.05 * (b - a) + 0.02
            places, texts = ratio_ticks(2 ** (a - room), 2 ** (b + room), self.what.money)
            d.layout["yaxis"] = axis(self._axis_name, range=[clean(round(a - room, 4)), clean(round(b + room, 4))], tickvals=places, ticktext=texts, zeroline=False)
            return
        room = 0.06 * (high - low) or 1.0
        if zero or low < 0 < high:
            low, high = min(0.0, 1.08 * low), max(0.0, 1.06 * high)
        else:
            low, high = low - room, high + room
        d.layout["yaxis"] = axis(self._axis_name, range=[digits(low), digits(high)], tickprefix="$" if self.what.money and self.form == "level" else "", tickformat=",", zerolinewidth=1.6)

    def _x_axis(self, d) -> None:
        x = self.path.index
        if self.dated:
            room = pd.Timedelta(days=max(8, round(0.015 * (x[-1] - x[0]).days)))
            d.layout["xaxis"] = axis("Year", range=[f"{x[0] - room:%Y-%m-%d}", f"{x[-1] + room:%Y-%m-%d}"], zeroline=False, type="date")
        else:
            room = max(1, round(0.02 * (x[-1] - x[0])))
            d.layout["xaxis"] = axis("Decade" if self.by == "decade" else "Year", range=[int(x[0]) - room, int(x[-1]) + room], zeroline=False)

    def _hover(self, name: str) -> str:
        front = "$" if self.form in ("level", "log") and (self.what.money or self._size and self._size[1]) else ""
        x = {2: "%{x|%B %Y}", 4: "%{x|%Y Q%q}", 12: "%{x|%B %Y}", 52: "%{x|%B %d, %Y}"}.get(self.step if self.dated else 1, "%{x}s" if self.by == "decade" else "%{x}")
        return f"<b>{name}</b>, {x}<br>{front}%{{customdata:,.4~g}}{self._back}<extra></extra>"

    def _recessions(self, d) -> None:
        shapes = []
        for a, b in RECESSIONS:
            a, b = pd.Timestamp(a), pd.Timestamp(b) + pd.offsets.MonthEnd(0)
            if self.dated:
                x0, x1 = max(a, self.start), min(b, self.end)
                ends = (f"{x0:%Y-%m-%d}", f"{x1:%Y-%m-%d}") if x0 < x1 else None
            else:
                x0, x1 = (round(k.year + (k.day_of_year - 183) / 365, 2) for k in (a, b))  # a yearly number stands in the middle of its year
                ends = (max(x0, int(self.start)), min(x1, int(self.end))) if x0 < int(self.end) and x1 > int(self.start) else None
            if ends:
                shapes.append({"type": "rect", "xref": "x", "yref": "paper", "x0": ends[0], "x1": ends[1], "y0": 0, "y1": 1, "fillcolor": "rgba(120,120,120,0.16)", "line": {"width": 0}, "layer": "below"})
        if shapes:
            d.layout["shapes"] = shapes
            d.legend.append({"mark": "square", "text": "recession", "color": "#d3d3d3", "show": True})

    def _draw(self, country: str | None = None) -> Graph:
        return self._crowded(country) if self._crowd else self._few()

    def _few(self) -> Graph:
        names = list(self.path)
        d, _ = paper("one", ["one"])
        x = self._x(self.path.index)
        d.legend = []
        for n, i in enumerate(names):
            s, color = self.path[i], COLORS[n]
            wide = 3.4 if i == self.people.marked and len(names) > 1 else 2.4
            points = self.by == "decade" or s.notna().sum() < 25
            own = s.loc[s.first_valid_index() : s.last_valid_index()]
            thin = own.notna().sum() < 0.6 * len(own)  # one number a year between months
            d.data.append({"type": "scatter", "mode": "lines+markers" if points else "lines", "x": x, "y": self._at(s), "customdata": numbers(s), "line": {"color": color, "width": wide}, "marker": {"size": 7, "color": color}, "connectgaps": self.by is None and (not self.dated or bool(thin)), "hovertemplate": self._hover(i)})
            if len(names) > 1 or self.beside:
                d.legend.append({"mark": "line", "text": i, "color": color, "traces": [n]})
        if self.projected:
            begin = self.projected[0]
            for n, i in enumerate(names):
                s, solid = self.path[i], d.data[n]
                past, later = s.where(self.path.index < begin), s.where(self.path.index >= begin - 1)
                solid |= {"y": self._at(past), "customdata": numbers(past)}
                d.data.append(solid | {"y": self._at(later), "customdata": numbers(later), "mode": "lines", "line": solid["line"] | {"dash": "dash"}, "hovertemplate": self._hover(f"{i} (projection)")})
                for one in d.legend:
                    if one.get("traces") == [n]:
                        one["traces"] = [n, len(d.data) - 1]
        seen = self.path
        for name, line in self.beside.items():
            line = line.reindex(self.path.index)
            d.data.append({"type": "scatter", "mode": "lines", "x": x, "y": self._at(line), "customdata": numbers(line), "line": {"color": INK, "width": 1.8, "dash": "dash"}, "connectgaps": True, "hovertemplate": self._hover(capital(name))})
            d.legend.append({"mark": "dash", "text": name, "color": INK, "traces": [len(d.data) - 1]})
            seen = seen.assign(**{name: line})
        if self.shade and self._span <= 110:
            self._recessions(d)
        self._y_axis(d, seen, zero=float(seen.min().min()) < 0.4 * float(seen.max().max()))
        self._x_axis(d)
        d.layout["margin"] |= {"r": 24}
        d.source = f"{capital(self._countries_said())}. Data: {self.source}"
        return d.finish(self.title, d.story([], [], self.story, [], self.text), [], [], self._form_said(), height=440)

    def _form_said(self) -> str:
        return {"log": "on a ratio scale, a straight line is constant growth", "relative": "the United States is 100 in each year"}.get(self.form, "")

    def _me(self, country: str | None, names: list[str]) -> str:
        if country is None:
            return self.people.marked if self.people.marked in names else "Bolivia" if "Bolivia" in names else names[0]
        from pymacro102._facts import find, world

        return country if country in names else find(country, world(), names)

    def _crowded(self, country: str | None) -> Graph:
        names = list(self.path)
        d, places = paper(self._me(country, names), names)
        me = d.now("me")
        years = self._x(self.path.index)
        x, y = [], []
        for i in names:
            x += [*years, None]
            y += [*self._at(self.path[i]), None]
        d.data.append({"type": "scattergl" if len(x) > 20000 else "scatter", "mode": "lines", "x": x, "y": y, "line": {"color": PALE, "width": 1}, "hoverinfo": "skip"})
        full = self.path.dropna(axis=1, thresh=math.ceil(COVER * len(self.path)))
        d.legend = [{"mark": "line", "text": f"each of {len(names)} countries", "color": PALE, "traces": [0]}]
        if full.shape[1] >= FEWEST:
            middle = full.median(axis=1)
            d.data.append({"type": "scatter", "mode": "lines", "x": years, "y": self._at(middle), "customdata": numbers(middle), "line": {"color": INK, "width": 2.6, "dash": "dash"}, "hovertemplate": self._hover(f"Median of {full.shape[1]} countries")})
            d.legend.append({"mark": "dash", "text": f"median of the {full.shape[1]} countries with almost all {self.rows}", "color": INK, "traces": [1]})
        ys = pick(me, d.table("path", [self._at(self.path[i]) for i in names]))
        d.data.append({"type": "scatter", "mode": "lines", "x": years, "y": ys, "customdata": pick(me, d.table("value", [numbers(self.path[i]) for i in names])), "line": {"color": BLUE, "width": 3.2}, "hovertemplate": words("<b>", NAME, "</b>", self._hover("").replace("<b></b>", "")), "connectgaps": True})
        d.legend.append({"mark": "line", "text": words(NAME), "color": BLUE, "traces": [len(d.data) - 1]})
        all_ = self.path.stack()
        seen = self.path
        cut = False
        if self.form in ("growth", "change") or self.what.kind == "rate" and self.form == "level":  # a few extreme years would hide all other countries
            low, high = all_.quantile(0.01), all_.quantile(0.98)
            mine = self.path[self.people.marked].dropna() if self.people.marked in self.path else all_[:0]
            low, high = min([low, *mine]), max([high, *mine])
            cut = bool((all_ < low).any() or (all_ > high).any())
            seen = self.path.clip(low, high)
        self._y_axis(d, seen, zero=self.what.kind == "rate" or float(seen.min().min()) < 0.4 * float(seen.max().max()))
        self._x_axis(d)
        d.layout["margin"] |= {"r": 24}
        d.source = f"{capital(self._countries_said())}, {self.start} to {self.end}.{' A few extreme numbers lie outside the picture.' if cut else ''} Data: {self.source}"
        told = pick(me, d.table("said", [self._line_said(i) for i in names]))
        return d.finish(self.title, d.story([], [], self.story, [], words(told)), [], [], self._form_said(), places=places, height=460)

    def _draw_bars(self, country: str | None = None) -> Graph:
        t = self.path
        names, crowd = [str(i) for i in t.index], self._crowd
        d, places = paper(self._me(country, names), names) if crowd else paper("one", ["one"])
        d.legend = []
        shades = [BLUE] if t.shape[1] == 1 else [PALE, "#8fb0dc", BLUE][-t.shape[1] :] if t.shape[1] <= 3 else [PALE, "#a9c1e2", "#6d99d3", BLUE, "#123c73", INK][: t.shape[1]] if t.shape[1] <= 6 else [COLORS[n % len(COLORS)] for n in range(t.shape[1])]
        for n, year in enumerate(t):
            if crowd and n < t.shape[1] - 1:
                continue
            s = t[year]
            color = PALE if crowd else shades[n]
            each = color if crowd or self.people.marked not in names or t.shape[1] > 1 else [ALONG if i == self.people.marked else color for i in names]
            d.data.append({"type": "bar", "x": names, "y": self._at(s) if self.form != "log" else numbers(s), "customdata": numbers(s), "name": year, "marker": {"color": each}, "hovertemplate": self._hover("%{x}").replace(", %{x}<br>", f", {f'{self.years_said}: {year[:1].lower() + year[1:]}' if self.lines_of == 'both' else year}<br>")})
            if t.shape[1] > 1 and not crowd:
                d.legend.append({"mark": "bar", "text": year, "color": color, "traces": [n]})
        s = t.iloc[:, -1]
        if crowd:
            me = d.now("me")
            d.data.append({"type": "bar", "x": [pick(me, d.table("name", names))], "y": [pick(me, d.table("mine", numbers(s)))], "marker": {"color": BLUE}, "customdata": [pick(me, d.table("mine", numbers(s)))], "hovertemplate": self._hover("%{x}").replace(", %{x}<br>", f", {t.columns[-1]}<br>")})
            d.legend = [{"mark": "bar", "text": words(NAME), "color": BLUE, "traces": [1]}]
        low, high = min(0.0, float(t.min().min())), max(0.0, float(t.max().max()))
        d.layout["yaxis"] = axis(self._axis_name.replace(", ratio scale", ""), range=[digits(1.08 * low), digits(1.08 * high)], tickprefix="$" if self.what.money and self.form in ("level", "log") else "", tickformat=",", zerolinewidth=1.6)
        d.layout["xaxis"] = axis(f"{len(names)} countries, from the largest number to the smallest" if crowd else "Type" if self.lines_of == "variables" else "Group" if self.by else "Country", zeroline=False, type="category", categoryorder="array", categoryarray=names, showticklabels=not crowd, tickangle=slope(names))
        d.layout["barmode"] = "overlay" if crowd else "group"
        d.layout["margin"] |= {"r": 24}
        when_ = self.years_said if self.lines_of == "both" else listed(list(t.columns))
        d.source = f"{capital(self._countries_said())}, {when_}. Data: {self.source}"
        more = {"places": places} if crowd else {}
        first = self.text
        if crowd:
            rank = s.rank(ascending=False, method="min").astype(int)
            first = words(pick(me, d.table("said", [f"{capital(the(i))}: {self._number(s[i])} in {t.columns[-1]}, number {rank[i]} of {len(s)} countries." for i in names])))
        return d.finish(f"{self.title}, {when_}", d.story([], [], self.story, [], first), [], [], "", height=460, **more)


__all__ = ["AVERAGE", "COLORS", "Beside", "Lines"]
