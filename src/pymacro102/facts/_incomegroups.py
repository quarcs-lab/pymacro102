"""Growth of income from the poorest to the richest people. The axis has people in the order of their income, and not years."""

from __future__ import annotations

import re

import pandas as pd

from pymacro102._facts import listed
from pymacro102._look import axis
from pymacro102._table import Table
from pymacro102._words import capital, the
from pymacro102.facts._ask import What, by_of, who, without, years_of
from pymacro102.facts._core import Facts, digits
from pymacro102.facts._lines import Lines

ROWS = (10, 25, 50, 75, 90, 95, 99, 99.9, 99.99, 99.999)
FIRST = 5  # below it, incomes near zero make the growth rates jump
FIRST_ELSEWHERE = 10
OF_BOLIVIA = "For Bolivia, the database has no estimate before 2000. It repeats the one of 2000 for earlier years, so a part of this growth rests on an assumption."


class IncomeGroups(Lines):
    """A line for each period of one country, or a line for each country."""

    graphs = {"income groups": "_draw"}
    tables = {"income groups": "_groups_table"}
    rows = "percentiles"

    def __init__(self, function: str, typed: dict, what: What, *, story: str):
        self.function, self.typed, self.story, self.model, self.topic = function, typed, story, "", ""
        self.what, self.whats, self.form, self.average, self.years = what, [what], "level", None, None
        self.by = by_of(typed.get("by"))
        if self.by == "decade":
            raise ValueError('by is "region" or "income" here. The periods are in year=, such as year=(1980, 2014).')
        country, countries, own = typed.get("country"), typed.get("countries"), typed.get("data")
        periods = self._periods(typed)
        self.own = own is not None
        if self.own:
            table = self._own(own, country)
        else:
            alone = country is None and countries is None or country in ("United States", "USA") and countries is None or countries in ("United States", "USA", ["United States"], ["USA"]) and country is None
            after = what.files[0]
            self.file = after if alone and (periods is None or set(periods) <= set(after.table().period)) else what.files[1]
            table = self.file.table()
        everyone = list(dict.fromkeys(table.country))
        self.people = who(country, countries, everyone if self.own else ["United States"], table)
        if "Bolivia" in self.people.names and not self.own:
            self.file = what.files[2] if self.people.names == ["Bolivia"] else what.files[3]
            table = self.file.table()
        names = [i for i in self.people.names if i in set(table.country)]
        self.missing = [i for i in self.people.asked if i not in names]
        if not names:
            raise ValueError(f"The data have no {what.name.removeprefix('the ')} for {listed([the(i) for i in self.people.names[:3]])}. They have {table.country.nunique()} countries, such as {listed([the(i) for i in everyone[:3]])}.")
        table = table[table.country.isin(names)]
        known = sorted(set(table.period))
        periods = known if periods is None else periods
        if gone := [i for i in periods if i not in known]:
            raise ValueError(f"There are no numbers for {gone[0][0]} to {gone[0][1]}. The periods are {listed([f'year=({a}, {b})' for a, b in known])}.")
        self.lines_of, self.levels_of = "periods" if len(names) == 1 else "countries", names
        if len(names) > 1 and len(periods) > 1:
            periods = periods[:1] if typed.get("year") is None and typed.get("start") is None else periods
        if len(names) > 1 and len(periods) > 1:
            raise ValueError(f"For {len(names)} countries, choose one period, such as year=({periods[0][0]}, {periods[0][1]}).")
        self.periods = periods
        self.first = 0 if self.own else FIRST if self.file is what.files[0] else FIRST_ELSEWHERE
        t = table[(table.time >= self.first) & table.period.isin(periods)]
        label = t.period.map(lambda p: f"{p[0]} to {p[1]}") if len(names) == 1 else t.country
        self.path = t.assign(label=label).pivot(index="time", columns="label", values=what.column).sort_index()
        self.path = self.path[[f"{a} to {b}" for a, b in periods] if len(names) == 1 else [i for i in names if i in self.path]]
        self.dated, self.step, self.wide, self.levels = False, 1, self.path, self.path
        if self.by:
            self.path = self._middles(self.path)
        self.path.index.name, self.path.columns.name = "percentile", None
        self.start, self.end = periods[0][0], periods[-1][1]
        self.shade, self.beside, self.data = False, {}, self.path.copy()
        self.worlds = ("income groups",) if self._crowd else ()
        self.text = self._said()

    @staticmethod
    def _periods(typed: dict) -> list[tuple[int, int]] | None:
        year, start, end = (typed.get(i) for i in ("year", "start", "end"))
        if year is not None and (start is not None or end is not None):
            raise ValueError("Choose a period with year=(1980, 2014), or with start=1980 and end=2014, and not both.")
        if start is not None or end is not None:
            if start is None or end is None:
                raise ValueError("A period needs both ends, such as start=1980 and end=2014.")
            year = years_of((start, end))
        if year is None:
            return None
        found = years_of(year)
        if any(a == b for a, b in found):
            raise ValueError(f"Growth needs a period in round brackets, such as year=(1980, 2014), and not one year such as {found[0][0]}.")
        return found

    def _own(self, data: object, country: str | None) -> pd.DataFrame:
        from pymacro102.models.relationship import _own

        t = pd.DataFrame(data) if not isinstance(data, str) else pd.read_csv(data)
        t.columns = [str(c).strip().lower().replace(" ", "_") for c in t]
        if not {"percentile", "growth"} <= set(t):
            raise ValueError(f"Your table needs the columns percentile and growth, for one country and one period. With a column country, it can have more countries. It has: {', '.join(t)}.")
        names = t.country if "country" in t else country or "My data"
        t = _own(t.assign(country=names)[["country", "growth"]].assign(year=range(len(t))), country).assign(time=pd.to_numeric(t.percentile).to_numpy(dtype=float))
        first, last = (self.typed.get(i) for i in ("start", "end"))
        return t.assign(period=[(first or 0, last or 1)] * len(t)).rename(columns={"growth": self.what.column})[["country", "time", "period", self.what.column]]

    # Words ---------------------------------------------------------------------------------------------

    def _time(self, t: object, long: bool = True) -> str:
        return f"{float(t):.6g}"

    def _line_said(self, i: str) -> str:
        s = self.path[i].dropna()
        near = {k: s.iloc[abs(s.index - k).argmin()] for k in (10, 50, 99)}
        name = i if self.lines_of == "periods" or self.by else capital(the(i))
        front = "" if self.lines_of == "periods" and len(self.periods) == 1 else f"{name}: "  # the first sentence has the one period already
        return f"{front}{self._number(near[10])} a year for people with low incomes (percentile 10), {self._number(near[50])} in the middle, and {self._number(near[99])} for people at percentile 99."

    def _said(self) -> str:
        names = [self.people.marked] if self.people.marked in self.path and self.lines_of == "countries" else list(self.path)[: 6 if self.by else 3]
        when = "" if self.own else f", {self.periods[0][0]} to {self.periods[0][1]}" if len(self.periods) == 1 else ""
        parts = [f"{capital(self._countries_said())}{when}.", *(self._line_said(i) for i in names)]
        if self.by:
            parts.append("Each number is the one of the median country of a group, and every country counts the same.")
        notes = "" if self.own else self.file.notes
        if (1946, 1980) not in self.periods:  # one sentence is about the line of this period
            notes = re.sub(r" ?The line of 1946 to 1980[^.]*\.", "", notes)
        mine = not self.own and "Bolivia" in self.levels_of and ("Bolivia" in self.people.asked or len(self.levels_of) == 1)
        parts += [i for i in (notes, OF_BOLIVIA if mine else "", without(self.missing)) if i]
        return " ".join(parts)

    def _countries_said(self) -> str:
        return super()._countries_said().replace(" with data for almost all of these years", "")

    @property
    def title(self) -> str:
        where = f" in {the(self.levels_of[0])}" if len(self.levels_of) == 1 else ""
        return f"Growth of income, from the poorest to the richest people{where}" + {"region": ", by region", "income": ", by income of the country"}.get(self.by or "", "")

    def _sources(self) -> list[dict]:
        years = ", ".join(f"{a} to {b}" for a, b in self.periods)
        return [{"variable": self.what.short, "what it is": capital(self.what.name), "unit": self.what.unit, "years": "" if self.own else years, "source": self.source}]

    # The table and the graph ---------------------------------------------------------------------------

    def _groups_table(self) -> Table:
        path = self.path[[*([self.people.marked] if self.people.marked in self.path else []), *[i for i in self.path if i != self.people.marked]][:6]]
        rows = [path.index[abs(path.index - k).argmin()] for k in ROWS]
        t = path.loc[list(dict.fromkeys(rows))].map(digits)
        t.index = [self._time(i) for i in t.index]
        t.index.name = "percentile"
        more = f"{self.path.shape[1]} countries, and the table shows {t.shape[1]} of them. " if self.path.shape[1] > t.shape[1] else ""
        return Table(self.title, t, self.text, note=self._note(f"{more}Percentile 90: 90 percent of the people have a smaller income. .data has all percentiles{'' if self.own else f' from {self.first} on'}. "))

    def _beside(self, other: Facts) -> Table:
        a, b = self._names_of_two(other)
        t = pd.concat([f.path.add_suffix(f" ({n})") for n, f in ((a, self), (b, other))], axis=1)
        rows = [t.index[abs(t.index - k).argmin()] for k in ROWS]
        t = t.loc[list(dict.fromkeys(rows))].iloc[:, :8].map(digits)
        t.index = [self._time(i) for i in t.index]
        t.index.name = "percentile"
        return Table(f"{capital(self.what.name)}: {a}, and {b}", t, note=f"{capital(self.unit)}. Data: {'; '.join(dict.fromkeys([self.source, other.source]))}")

    def _x(self, index: pd.Index) -> list:
        return [digits(float(i)) if i < 99 else float(i) for i in index]

    def _x_axis(self, d) -> None:
        d.layout["xaxis"] = axis("People in the order of their income (percentile)", range=[0, 101.5], zeroline=False)

    def _hover(self, name: str) -> str:
        return super()._hover(name).replace("%{x}<br>", "percentile %{x}<br>")


__all__ = ["IncomeGroups"]
