"""The business cycle of a country: real GDP, its trend, and the distance between the two. Chapters 9 and 15 of the book."""

from __future__ import annotations

from functools import cache

import numpy as np
import pandas as pd

from pymacro102._data import SMOOTH, VARIABLES
from pymacro102._facts import OWN, Real, find, listed, span
from pymacro102._live import THE_NAME, Graph, calc, pick, words
from pymacro102._look import ALONG, BLUE, GAP, GRAY, INK, axis
from pymacro102._say import tenth
from pymacro102._study import Study, rounded, small_numbers, source_row
from pymacro102._study import said as num
from pymacro102._table import Table
from pymacro102._words import clean, show, the
from pymacro102.models.truedata import numbers, real_gdp, trend
from pymacro102.models.yearlines import ZERO, Line, lines_over_years, paper, ratio_ticks

ENOUGH = 15  # a trend of fewer years says little
LATER = 5  # so many later years make the number of a year settle
GRID = [SMOOTH * 2.0 ** (k / 2) for k in range(-14, 15)]  # the trends in the page. For a number between two of them, the page takes a point between two trends
MOST_LEFT_OUT = 10


@cache
def _matrix(n: int, smooth: float) -> np.ndarray:
    """The trend is this matrix times the data, so many countries with the same number of years need it only once."""
    return np.column_stack([trend(one, smooth) for one in np.eye(n)])


def signed(value: float, above: str = "above", below: str = "below") -> str:
    """3.6 percent below its trend"""
    size = num(abs(value))
    return "at its trend" if size == "0" else f"{size} percent {above if value > 0 else below} its trend"


def falls(gdp: pd.Series) -> list[tuple[int, int, float, int | None]]:
    """The times in which real GDP fell year after year: the first and the last year of the fall, its size in percent, and the
    year in which GDP was again as high as before, or None."""
    found, years, v = [], list(gdp.index), gdp.to_numpy()
    n = 1
    while n < len(v):
        if v[n] < v[n - 1]:
            before = n - 1
            while n + 1 < len(v) and v[n + 1] < v[n]:
                n += 1
            back = next((int(years[k]) for k in range(n + 1, len(v)) if v[k] >= v[before]), None)
            found.append((int(years[before + 1]), int(years[n]), 100 * (v[n] / v[before] - 1), back))
        n += 1
    return found


class BusinessCycle(Study):
    """What `pm.business_cycle` gives back."""

    graphs = {"output": "_draw_output", "short run": "_draw_short_run", "growth": "_draw_growth", "smoothness": "_draw_smoothness", "last years": "_draw_last_years"}
    tables = {"summary": "_summary", "years": "_years", "recessions": "_recessions"}
    worlds = ("output", "short run", "growth")

    def __init__(self, country: str, smooth: float, start: int | None, end: int | None, data: object):
        if isinstance(smooth, bool) or not isinstance(smooth, (int, float, np.integer, np.floating)) or not 1 <= smooth <= 10000:
            raise ValueError(f"smooth is a number from 1 to 10,000, and not {smooth!r}. The usual number for yearly data is 100.")
        self.smooth = float(smooth)
        self.real = real = Real(country, start, end, data, least=ENOUGH)
        if real.own and not {"real_gdp", "growth"} & set(real.own):
            raise ValueError("The business cycle needs the column real_gdp or growth in your table.")
        self.country = real.country
        self._sensible()
        self.title = f"The business cycle of {the(self.country)}"
        self._known: dict[str, pd.Series] = {}
        gdp = self._gdp(self.country)
        if len(gdp) < ENOUGH:
            raise ValueError(self._short(gdp))
        out = self._gap(self.country)
        self.data = pd.DataFrame({"real_gdp": gdp, "trend": gdp / (1 + out / 100), "growth": 100 * gdp.pct_change(), "short_run_output": out})
        self.official = self._official(self.country)
        if len(self.official):
            self.data["official_estimate"] = self.official.reindex(gdp.index)
        self.data.index.name = "year"
        self.falls = falls(gdp)
        self.then = self._as_seen_then()
        self.text = self._said(self.country, short=False)

    # The numbers --------------------------------------------------------------------------------------------

    def _sensible(self) -> None:
        """A table of the student can have numbers that GDP cannot have."""
        t = self.real.table
        t = t[t.country.isin(self.real.mine)]
        for column, least, why in (("real_gdp", 0, "real GDP is above zero"), ("growth", -100, "output cannot fall by 100 percent or more")):
            if column in self.real.own and len(bad := t[(t[column] <= least) | np.isinf(t[column])]):
                one = bad.iloc[0]
                raise ValueError(f"The column {column} of your table has {show(one[column])} in {one.year}, but {why}. Correct this number, or leave it empty.")

    def _short(self, gdp: pd.Series) -> str:
        whole = real_gdp(self.real.table, self.country)
        have = f" The data have {whole.index[0]} to {whole.index[-1]}." if len(whole) else " The data have no real GDP of this country."
        return f"A trend needs at least {ENOUGH} years without a gap, and here are {len(gdp)}.{have}"

    def _gdp(self, country: str) -> pd.Series:
        """Real GDP of these years, first year = 100."""
        if country in self._known:
            return self._known[country]
        gdp = real_gdp(self.real.table, country)
        if self.real.start is not None:
            gdp = gdp[gdp.index >= self.real.start]
        if self.real.end is not None:
            gdp = gdp[gdp.index <= self.real.end]
        self._known[country] = 100 * gdp / gdp.iloc[0] if len(gdp) else gdp
        return self._known[country]

    def _gap(self, country: str, smooth: float | None = None, until: int | None = None) -> pd.Series:
        """Real GDP compared with its trend, in percent, with only the years until `until`."""
        gdp = self._gdp(country)
        gdp = gdp if until is None else gdp[gdp.index <= until]
        logs = np.log(gdp)
        return 100 * np.expm1(logs - _matrix(len(gdp), self.smooth if smooth is None else smooth) @ logs)

    def _official(self, country: str) -> pd.Series:
        t = self.real.table
        found = t[t.country == country].set_index("year").output_gap.dropna()
        years = self._gdp(country).index
        return found[(found.index >= years[0]) & (found.index <= years[-1])] if len(years) else found.iloc[:0]

    def _as_seen_then(self) -> pd.Series:
        """Short-run output of each year when it was the last year of the data: the trend knows no later year."""
        years = self.data.index[ENOUGH - 1 :]
        return pd.Series([float(self._gap(self.country, until=y).iloc[-1]) for y in years], index=years)

    @property
    def correction(self) -> float | None:
        """The average distance between the number of a year when it was the last one, and its number with all years."""
        settled = self.then.iloc[:-LATER]
        return float((settled - self.data.short_run_output[settled.index]).abs().mean()) if len(settled) >= 5 else None

    def _who(self, country: str) -> str:
        return OWN if "output_gap" in self.real.own and country in self.real.mine else "the Congressional Budget Office" if country == "United States" else "the OECD"

    def _said(self, country: str, short: bool = True) -> str:
        gdp, out = self._gdp(country), self._gap(country)
        years, all_falls = gdp.index, falls(gdp)
        rate = 100 * ((gdp.iloc[-1] / gdp.iloc[0]) ** (1 / (years[-1] - years[0])) - 1)
        down = sum(b - a + 1 for a, b, *_ in all_falls)
        when = listed([span((a, b)) for a, b, *_ in all_falls]) if len(all_falls) <= 12 else ""
        last = f"In {years[-1]}, it was {signed(out.iloc[-1])}."
        parts = [f"From {years[0]} to {years[-1]}, real GDP of {the(country)} {'grew' if rate >= 0 else 'fell'} by {num(abs(rate))} percent a year on average."]
        parts.append(f"It fell in {down} of {len(gdp) - 1} years{': ' + when if when else ''}." if down else "It did not fall in any year.")
        parts.append(last)
        if short:
            return " ".join(parts)
        if (moved := self.correction) is not None:
            parts.append(f"Do not trust the last years too much: when a year was the last one of the data, its number was on average {num(moved)} points away from the number that all years give.")
        if len(self.official):
            y = int(self.official.index[-1])
            parts.append(f"The official estimate of {self._who(country)} for {y} is {num(self.official.iloc[-1])} percent of potential GDP, and the trend of this library says {num(out[y])} percent.")
        if "growth" in self.real.own and (small := small_numbers({"growth": self.real.all.growth})):
            parts.append(small)
        return " ".join(parts)

    def _source(self, country: str, *more: str) -> str:
        own = [c for c in ("growth", "real_gdp") if c in self.real.own]
        used = list(dict.fromkeys([VARIABLES["growth"].source + " (growth since 1980)", VARIABLES["real_gdp"].source + " (before 1980)", *more]))
        return f"{OWN} for {listed([the(i) for i in self.real.mine])}; the other countries: {'; '.join(used)}" if own else "; ".join(used)

    def _sources(self) -> list[dict]:
        t = self.real.all.set_index("year")
        here = self.data.index
        rows = []
        for c in ("growth", "real_gdp", *(("output_gap",) if len(self.official) else ())):
            own = c in self.real.own
            if self.real.own and self.country in self.real.mine and not own and c != "output_gap":
                continue
            years = t[c].dropna().index if c in t else []
            years = [y for y in years if y in here]
            if c == "real_gdp" and not own:  # the growth rates of the IMF come first
                years = [y for y in years if y <= (t.growth.dropna().index.min() if t.growth.notna().any() else 9999)]
            if years:
                rows.append(source_row(c, self.country, self.real.table, own, years))
        return rows

    # The tables ---------------------------------------------------------------------------------------------

    def _summary(self) -> Table:
        t, out = self.data, self.data.short_run_output
        years, n = (int(t.index[0]), int(t.index[-1])), len(t) - 1
        rate = 100 * ((t.real_gdp.iloc[-1] / t.real_gdp.iloc[0]) ** (1 / n) - 1)
        rows = [
            ("average growth", f"of real GDP, percent a year, {span(years)}", rate),
            ("years of falling GDP", f"of {n} years", float((t.growth < 0).sum())),
            ("usual distance", "of real GDP from its trend, percent (standard deviation)", float(out.std(ddof=0))),
            ("highest", f"short-run output, percent of the trend, in {out.idxmax()}", float(out.max())),
            ("lowest", f"short-run output, percent of the trend, in {out.idxmin()}", float(out.min())),
            ("last year", f"short-run output, percent of the trend, in {years[1]}", float(out.iloc[-1])),
        ]
        if self.correction is not None:
            rows.append(("later correction", f"of the number of a last year, points, average of {self.then.index[0]} to {self.then.index[-1 - LATER]}", self.correction))
        if len(self.official) >= 5:
            both = t.dropna(subset=["official_estimate"])
            rows.append(("official estimate", f"short-run output, percent of potential GDP, in {both.index[-1]}", float(both.official_estimate.iloc[-1])))
            rows.append(("official and own", f"average distance between the two, points, {span((int(both.index[0]), int(both.index[-1])))}", float((both.official_estimate - both.short_run_output).abs().mean())))
            rows.append(("correlation", f"of the two, {span((int(both.index[0]), int(both.index[-1])))}", float(both.official_estimate.corr(both.short_run_output))))
        made = pd.DataFrame({"meaning": [r[1] for r in rows], "value": [rounded(r[2], 2) for r in rows]}, index=[r[0] for r in rows])
        return Table(self.title, made, self.text, note=f"The trend has smooth = {show(self.smooth)}. Data: {'; '.join(dict.fromkeys(r['source'] for r in self._sources()))}")

    def _years(self, every: int | None = None) -> Table:
        heads = {
            "real_gdp": f"first year = 100, {self.data.index[0]}", "trend": f"smooth = {show(self.smooth)}", "growth": "percent a year",
            "short_run_output": "percent of the trend", "official_estimate": "percent of potential GDP",
        }  # fmt: skip
        return Table(f"Real GDP of {the(self.country)} and its trend", self.data, every=every, meaning=heads, main="short_run_output", decimals=1)

    def _recessions(self) -> Table:
        rows = [{"years": span((a, b)), "fall": rounded(size), "as_high_again": "not yet" if back is None else str(back)} for a, b, size, back in self.falls]
        if not rows:
            return Table(f"Years of falling GDP in {the(self.country)}", pd.DataFrame({"years": ["none"], "fall": [0.0], "as_high_again": [""]}).set_index("years"))
        heads = {"fall": "of real GDP, percent", "as_high_again": "the year in which GDP was again as high as before"}
        note = "These are yearly data. A recession that begins and ends within a few quarters can be missing, and the official dates of a country can differ."
        return Table(f"Years of falling GDP in {the(self.country)}", pd.DataFrame(rows).set_index("years"), meaning=heads, note=note)

    # The graphs ---------------------------------------------------------------------------------------------

    def _names(self) -> list[str]:
        """All countries with enough years for a trend."""
        if "names" not in self.__dict__:
            t = self.real.table
            every = t[t.growth.notna() | t.real_gdp.notna()].country.unique()
            self.names = [i for i in sorted(every) if len(self._gdp(i)) >= ENOUGH]
        return self.names

    def _me(self, country: str | None) -> str:
        return self.country if country is None else find(country, self.real.table, self._names(), " for a trend")

    def _draw_output(self, country: str | None = None) -> Graph:
        names = self._names()
        gdp = {i: self._gdp(i) for i in names}
        paths = {i: gdp[i] / (1 + self._gap(i) / 100) for i in names}
        return lines_over_years(
            self._me(country), names, [Line("the trend", paths, INK, dash="dash", width=2), Line("real GDP", gdp, BLUE)], {i: self._said(i) for i in names},
            title=words("Real GDP and its trend in ", THE_NAME), axis_title="Real GDP (first year = 100, ratio scale)", unit="", ratio=True, narrow=True,
            still="When was real GDP below its trend, and for how long?",
            source=f"The trend is the one of Hodrick and Prescott with smooth = {show(self.smooth)}. On a ratio scale, a straight line is a constant growth rate. Data: {self._source(self.country)}",
        )  # fmt: skip

    def _draw_short_run(self, country: str | None = None) -> Graph:
        names = self._names()
        own, official = {i: self._gap(i) for i in names}, {i: self._official(i) for i in names}
        said = {}
        for i in names:
            low, high, last = own[i].idxmin(), own[i].idxmax(), own[i].index[-1]
            said[i] = f"In {the(i)}, short-run output was lowest in {low}, at {num(own[i][low])} percent, and highest in {high}, at {num(own[i][high])} percent. In {last}, it was {num(own[i][last])} percent."
            if len(official[i]) >= 5:
                both = pd.concat([own[i], official[i]], axis=1).dropna()
                said[i] += f" The official estimate differs from the trend by {num(float((both.iloc[:, 0] - both.iloc[:, 1]).abs().mean()))} points on average."
            else:
                said[i] += " There is no official estimate for this country."
        return lines_over_years(
            self._me(country), names, [Line("compared with the trend", own, BLUE), Line("official estimate", official, ALONG, width=2)], said,
            title=words("Short-run output in ", THE_NAME), axis_title="Short-run output, Ỹ (percent)", unit=" percent", least=3, narrow=True,
            still="Below zero, the economy produces less than usual. Do both lines tell the same story?",
            source=f"The trend has smooth = {show(self.smooth)}. The numbers of the last years can still change much. Official estimates compare GDP with potential GDP, which is not the same as a trend. Data: {self._source(self.country, VARIABLES['output_gap'].source, 'U.S. Congressional Budget Office, via FRED (United States)')}",
        )  # fmt: skip

    def _draw_growth(self, country: str | None = None) -> Graph:
        names = self._names()
        rates = {i: (100 * self._gdp(i).pct_change()).dropna() for i in names}
        up, down = ({i: r.where(r >= 0) if good else r.where(r < 0) for i, r in rates.items()} for good in (True, False))
        said = {}
        for i in names:
            times = falls(self._gdp(i))
            deep = min(times, key=lambda x: x[2]) if times else None
            said[i] = self._said(i).rsplit(" In ", 1)[0] + (f" The deepest fall was {'from ' + str(deep[0]) + ' to ' + str(deep[1]) if deep[0] != deep[1] else 'in ' + str(deep[0])}, by {num(-deep[2])} percent{' in total' if deep[0] != deep[1] else ''}." if deep else "")
        return lines_over_years(
            self._me(country), names, [Line("real GDP grew", up, BLUE, "bar"), Line("real GDP fell", down, ALONG, "bar")], said,
            title=words("Growth of real GDP in ", THE_NAME), axis_title="Growth of real GDP (percent a year)", unit=" percent", least=3, narrow=True,
            still="In which years did output fall?", source=f"These are yearly data, so a short recession can be missing. Data: {self._source(self.country)}",
        )  # fmt: skip

    def _draw_smoothness(self) -> Graph:
        """One country, with a slider for the smoothness of its trend."""
        gdp, years = self.data.real_gdp, [int(y) for y in self.data.index]
        gaps = [self._gap(self.country, s) for s in GRID]
        d, _ = paper(self.country, [self.country], {"smooth": self.smooth})
        place = calc("*", calc("log2", calc("/", d.now("smooth"), GRID[0])), 2)
        low = calc("least", calc("round", calc("-", place, 0.49999)), len(GRID) - 2)
        far = calc("-", place, low)

        def between(name: str, rows: list) -> dict:
            t = d.table(name, rows)
            a, b = pick(low, t), pick(calc("+", low, 1), t)
            return calc("+", a, calc("*", calc("-", b, a), far))

        logs = numbers(np.log2(gdp), 5)
        path = between("trend", [[round(float(v), 4) for v in np.log2(gdp / (1 + g / 100))] for g in gaps])
        gap = between("gap", [[round(float(v), 3) for v in g] for g in gaps])
        last, usual = between("last", [round(float(g.iloc[-1]), 3) for g in gaps]), between("usual", [round(float(g.std(ddof=0)), 3) for g in gaps])
        d.shift = ["smooth"]
        d.line(years, path, INK, "%{x}<br>the trend", width=2, dash="dash")
        d.line(years, logs, BLUE, "%{x}<br>real GDP: %{customdata:.4~g}", customdata=numbers(gdp))
        d.data.append({"type": "bar", "x": years, "y": gap, "xaxis": "x2", "yaxis": "y2", "width": 0.8, "marker": {"color": GAP}, "hovertemplate": "%{x}<br>short-run output: %{y:.1f} percent<extra></extra>"})
        d.legend = [{"mark": m, "text": t, "color": c, "show": True} for m, t, c in (("line", "real GDP", BLUE), ("dash", "the trend", INK), ("bar", "short-run output", GAP))]
        a, b = float(np.log2(gdp.min())), float(np.log2(gdp.max()))
        room = 0.06 * (b - a) + 0.03
        ticks = ratio_ticks(2 ** (a - room), 2 ** (b + room))
        wide = max(3.0, 1.12 * max(float(g.abs().max()) for g in gaps[: GRID.index(1600.0) + 1]))
        ends = [years[0] - 1, years[-1] + 1]
        d.layout["xaxis"] = axis("Year", range=ends, zeroline=False, anchor="y")
        d.layout["yaxis"] = axis("Real GDP (first year = 100, ratio scale)", range=[a - room, b + room], tickvals=ticks[0], ticktext=ticks[1], zeroline=False, anchor="x")
        d.layout["xaxis2"] = axis("Year", range=ends, zeroline=False, showgrid=False, anchor="y2")
        d.layout["yaxis2"] = axis("Short-run output, Ỹ (percent)", range=[-round(wide, 1), round(wide, 1)], anchor="x2", **ZERO)
        d.two_panels()
        d.layout["margin"] |= {"r": 20}
        slider = d.sliders(["smooth"])
        slider[0] |= {"values": sorted({self.smooth} | {v for v in GRID[::2] if 1 <= v <= 10000}), "least": 1, "most": 10000}
        first = words("With smooth = ", d.now("smooth"), ", real GDP is usually ", tenth(usual), " percent away from its trend (one standard deviation), and short-run output in ", str(years[-1]), " is ", tenth(last), " percent.")
        d.source = f"The usual number for yearly data is 100, a choice and not a fact. Data: {self._source(self.country)}"
        return d.finish(
            f"How smooth is the trend of {the(self.country)}?",
            d.story([], [], "Move smooth to the left: the trend follows every turn of GDP, and the cycle gets small. Move it to the right: the trend becomes a straight line.", [], first), slider, height=420,
        )  # fmt: skip

    @staticmethod
    def _two_answers(cut: pd.Series, whole: pd.Series) -> str:
        """What the trend says about a year when it is the last one, and with all years."""
        year, last = int(cut.index[-1]), int(whole.index[-1])
        if year == last:
            return f"With all years, real GDP of {year} was {signed(whole[year])}."
        return f"With the data until {year}, real GDP of {year} was {signed(cut[year])}. With the data until {last}, it was {signed(whole[year])}."

    def _draw_last_years(self) -> Graph:
        """One country: what the trend says when the last years are not known yet."""
        years, whole = [int(y) for y in self.data.index], self.data.short_run_output
        most = min(MOST_LEFT_OUT, len(years) - ENOUGH)
        if most < 1:
            raise ValueError(f"This graph leaves out years at the end, so it needs more than {ENOUGH} years.")
        cut = [self._gap(self.country, until=years[-1] - k) for k in range(most + 1)]
        d, _ = paper(self.country, [self.country], {"left_out": float(min(5, most))})
        k = d.now("left_out")
        d.shift = ["left_out"]
        d.line(years, numbers(whole), BLUE, "%{x}<br>with all years: %{y:.1f} percent")
        d.line(years, pick(k, d.table("cut", [numbers(g.reindex(years)) for g in cut])), INK, "%{x}<br>without the last years: %{y:.1f} percent", width=2, dash="dash")
        d.data.append({"type": "scatter", "mode": "markers", "x": [int(y) for y in self.then.index], "y": numbers(self.then), "marker": {"color": GRAY, "size": 6}, "hovertemplate": "%{x}, when it was the last year: %{y:.1f} percent<extra></extra>"})
        year = pick(k, d.table("year", [years[-1] - n for n in range(most + 1)]))
        seen = pick(k, d.table("seen", [clean(round(float(g.iloc[-1]), 3)) for g in cut]))
        told = pick(k, d.table("told", [self._two_answers(g, whole) for g in cut]))
        d.dot(year, seen, color=INK, hover="the last year that the trend knows")
        d.legend = [{"mark": m, "text": t, "color": c, "show": True} for m, t, c in (("line", "all years", BLUE), ("dash", "without the last years", INK), ("point", "each year when it was the last one", GRAY))]
        every = np.concatenate([whole, self.then, *cut])
        d.layout["xaxis"] = axis("Year", range=[years[0] - 1, years[-1] + 1], zeroline=False)
        d.layout["yaxis"] = axis("Short-run output, Ỹ (percent)", range=[round(1.1 * float(every.min()), 1), round(1.1 * float(every.max()), 1)], **ZERO)
        d.layout["margin"] |= {"r": 24}
        first = words(told, "" if self.correction is None else f" On average over {self.then.index[0]} to {self.then.index[-1 - LATER]}, the two numbers differ by {num(self.correction)} points.")
        slider = d.sliders(["left_out"])
        slider[0] |= {"values": [float(n) for n in range(most + 1)], "least": 0, "most": most}
        d.source = f"The data are the ones of today for every line, so revisions of GDP itself come on top. Data: {self._source(self.country)}"
        return d.finish(
            f"The ends of a trend are unreliable: {the(self.country)}",
            d.story([], [], "Leave out more years. A policymaker sees only the dashed line: when would it have been wrong?", [], first), slider, height=440,
        )  # fmt: skip


def business_cycle(country: str = "Bolivia", smooth: float = SMOOTH, start: int | None = None, end: int | None = None, data: object = None) -> BusinessCycle:
    """The business cycle of a country: real GDP, its trend, and short-run output. Chapters 9 and 15 of the book.

    pm.business_cycle("Bolivia")                                    the main numbers
    pm.business_cycle("Bolivia").plot()                             real GDP and its trend, with a list of countries
    pm.business_cycle("Japan").plot("short run")                    the distance from the trend, and the official estimate
    pm.business_cycle("Bolivia").table("recessions")                the years in which real GDP fell
    pm.business_cycle("Bolivia", smooth=400, start=1990)            a smoother trend, with fewer years

    The trend is the one of Hodrick and Prescott, as in the book: it follows real GDP, but it does not like to change its
    growth rate. Short-run output is the distance between real GDP and this trend, in percent. A trend is a calculation and
    not a measure of potential GDP, and its last years are not reliable.

    country: the name of a country, such as "Bolivia", or its code, such as "BOL".
    smooth: how smooth the trend is, from 1 to 10,000. With a small number, the trend follows real GDP closely. With a large
        one, it is almost a straight line. The usual number for yearly data is 100.
    start, end: the first and the last year. Without them, all years since 1970. The trend knows only these years.
    data: your own table with the columns year and real_gdp, or year and growth, or a newer table of the library.

    Its graphs are .plot("output"), .plot("short run"), .plot("growth"), .plot("smoothness"), .plot("last years").
    Its tables are .table("summary"), .table("years"), .table("recessions").
    """
    return BusinessCycle(country, smooth, start, end, data)


__all__ = ["BusinessCycle", "business_cycle"]
