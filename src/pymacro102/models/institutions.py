"""Institutions and income, Appendix G: why a simple regression misleads, and how an instrument finds the true effect."""

from __future__ import annotations

from functools import lru_cache

import numpy as np

from pymacro102._draw import Drawing
from pymacro102._live import Graph, calc, if_positive, level, words
from pymacro102._look import ALONG, BLUE, GRAY, axis
from pymacro102._say import hundredth
from pymacro102._steps import Steps, change, goes, moves
from pymacro102.models._make import Book

ISLANDS = 64  # the number of countries in Acemoglu, Johnson, and Robinson (2001)
WHY = {
    "φ": ("Institutions raise productivity more", "Institutions raise productivity less", "The true effect changes, and the instrument follows it."),
    "ψ": ("Institutions raise investment more", "Institutions raise investment less", "The true effect changes, and the instrument follows it."),
    "confound": ("The omitted factor shapes institutions more", "The omitted factor shapes institutions less", "The simple regression gives the credit for the omitted factor to institutions. The true effect is the same."),
    "noise": ("Institutions are measured with more error", "Institutions are measured with less error", "An error in the measure makes the line of the simple regression flatter. The true effect is the same."),
    "strength": ("The old fevers moved institutions more", "The old fevers moved institutions less", "The instrument explains another part of the differences in institutions. The true effect is the same."),
}  # fmt: skip


@lru_cache
def archipelago() -> dict[str, list[float]]:
    """Five random numbers for each island. They have a mean of zero, a variance of one, and no correlation, so the
    estimates of these 64 islands are the ones of the formulas in the book."""
    draws = np.random.default_rng(102).normal(size=(ISLANDS, 5))
    draws -= draws.mean(axis=0)
    draws = np.linalg.qr(draws)[0] * np.sqrt(ISLANDS - 1)
    return {i: [round(float(v), 4) for v in draws[:, k]] for k, i in enumerate(("fever", "other", "own", "luck", "error"))}


class Institutions(Book):
    """Many islands, with better and worse institutions."""

    keywords = ("φ", "ψ", "confound", "noise", "strength")
    arguments = {"φ": "phi", "ψ": "psi"}
    example = "β = 3/2 φ + 1/2 ψ"
    positive = ("strength",)
    limits = {
        "confound": (0, 5, "It is the effect of the omitted factor on institutions, and it cannot be below zero here."),
        "noise": (0, 5, "It is the size of the error in the measure of institutions, so it cannot be below zero."),
        "strength": (0.05, 5, "The instrument must move institutions, so it is above zero."),
    }
    meaning = {
        "φ": "effect of institutions on log productivity",
        "ψ": "effect of institutions on the log investment rate",
        "confound": "effect of the omitted factor on institutions",
        "noise": "error in the measure of institutions",
        "strength": "effect of the old fevers on institutions",
        "β": "true effect of institutions on log income",
        "Var_R": "variance of the true institutions",
        "OLS": "slope of the simple regression",
        "π": "slope of the first stage",
        "ρ": "slope of the reduced form",
        "IV": "estimate with the instrument",
    }
    shown = {"φ": (r"\bar{\phi}", '<span style="text-decoration:overline">φ</span>'), "ψ": (r"\bar{\psi}", '<span style="text-decoration:overline">ψ</span>'), "β": (r"\beta", "β"), "Var_R": (r"\text{Var}(R)", "Var(R)"), "OLS": (r"\hat{b}_{OLS}", "b̂<sub>OLS</sub>"), "IV": (r"\hat{b}_{IV}", "b̂<sub>IV</sub>"), "π": (r"\pi", "π"), "ρ": (r"\rho", "ρ"), "confound": (r"\text{confound}", "confound"), "noise": (r"\text{noise}", "noise"), "strength": (r"\text{strength}", "strength")}  # fmt: skip
    rows = [
        "β = 3/2 φ + 1/2 ψ",
        "Var_R = strength^2 + confound^2 + 0.64",
        "OLS = (β Var_R + 0.5 confound) / (Var_R + noise^2)",
        "π = 0 − strength",
        "ρ = β π",
        "IV = ρ / π",
    ]
    axes = (("noise", "OLS"), ("confound", "OLS"), ("strength", "OLS"), ("φ", "β"), ("ψ", "β"), ("φ", "OLS"), ("strength", "π"), ("φ", "IV"))
    reach = {"φ": (0.0, 1.0), "ψ": (0.0, 1.0), "confound": (0.0, 1.5), "noise": (0.0, 2.0), "strength": (0.1, 1.2)}
    graphs = {"islands": "_draw_islands", "instrument": "_draw_instrument", "bias": "_draw_bias"}
    main = "OLS"
    shape = "curve"

    def _places(self, d: Drawing, of: str) -> tuple:
        """The institutions as measured, and log income, of every island. Log income is a difference from the average."""
        get = getattr(d, of)
        z = archipelago()

        def add(*parts: tuple) -> object:
            total = None
            for size, i in parts:
                one = calc("*", z[i], size)
                total = one if total is None else calc("+", total, one)
            return total

        true = add((calc("*", get("strength"), -1), "fever"), (get("confound"), "other"), (0.8, "own"))
        income = calc("+", calc("*", true, get("β")), add((0.5, "other"), (0.5, "luck")))
        return calc("+", calc("+", true, add((get("noise"), "error"))), 5), income

    def _told(self, d: Drawing) -> object:
        off = calc("-", d.now("OLS"), d.now("β"))
        return words("The true effect is ", hundredth(d.now("β")), ": one more point of institutions raises log income by this number. The simple regression finds ", hundredth(d.now("OLS")), ", which is ",
                     if_positive(calc("-", calc("size", off), 0.005), if_positive(off, "too large. ", "too small. "), "the true effect. "), "The instrument finds ", hundredth(d.now("IV")), ".")  # fmt: skip

    def _steps(self, d: Drawing) -> None:
        s = Steps(d, ())
        s.start("Start", words("The true effect is ", hundredth(d.start("β")), ", and the simple regression finds ", hundredth(d.start("OLS")), "."))
        for i in self.keywords:
            s.round([i])
            s.step("plain", "The change", words(moves(d, i, words(WHY[i][0], ": ", change(d, i), ". "), words(WHY[i][1], ": ", change(d, i), ". ")), WHY[i][2]), again="Now the next change.")
            s.step("end", "The estimates", words(goes("The slope of the simple regression", hundredth(d.start("OLS")), hundredth(d.now("OLS"))), ". ", goes("The estimate with the instrument", hundredth(d.start("IV")), hundredth(d.now("IV"))), "."))
        s.finish()

    def _draw_islands(self) -> Graph:
        """The islands, the line of the simple regression, and the line with the true slope."""
        d = Drawing(self)
        letters = list(self.keywords)
        x, y = self._places(d, "now")
        ends = [0, 10]
        for source, color, name, dash in (("β", BLUE, "true effect", None), ("OLS", ALONG, "simple regression", None)):
            now, was = ([calc("*", e - 5, one(source)) for e in ends] for one in (d.now, d.start))
            d.old(ends, was, now, color, f"{name}, before")
            d.line(ends, now, color, f"{name}<br>slope: ", dash=dash)
            d.data[-1]["hovertemplate"] = words(f"{name}<br>slope: ", hundredth(d.now(source)), "<extra></extra>")
        d.data.append({"type": "scatter", "mode": "markers", "x": x, "y": y, "marker": {"color": GRAY, "size": 8, "opacity": 0.8, "line": {"color": "white", "width": 1}}, "hovertemplate": "one island<br>measured institutions: %{x:.1f}<br>log income: %{y:.1f}<extra></extra>"})
        d.legend = [{"mark": "line", "text": words("true effect, slope ", hundredth(d.now("β"))), "color": BLUE, "show": True}, {"mark": "line", "text": words("simple regression, slope ", hundredth(d.now("OLS"))), "color": ALONG, "show": True}]
        top = level(5, calc("*", calc("most", calc("max", y), calc("*", calc("min", y), -1)), 1.05))
        d.layout["xaxis"] = axis("Institutions, as measured", range=ends)
        d.layout["yaxis"] = axis("Log income (average island = 0)", range=[calc("*", top, -1), top])
        d.layout["margin"] |= {"r": 24}
        self._steps(d)
        d.source = f"{ISLANDS} imaginary islands"
        return d.finish("Do better institutions make a country richer?", d.story([], letters, "Set noise to zero, and then confound to zero. When does the simple regression find the true effect?", [], self._told(d)), d.sliders(letters), [*d.equation("β"), *d.equation("OLS")], height=470)  # fmt: skip

    def _draw_instrument(self) -> Graph:
        """The first stage and the reduced form: the estimate is the ratio of the two slopes."""
        d = Drawing(self)
        letters = list(self.keywords)
        fever = archipelago()["fever"]
        x, y = self._places(d, "now")
        ends = [-3, 3]
        top = level(5, calc("*", calc("most", calc("max", y), calc("*", calc("min", y), -1)), 1.05))
        for panel, heights, slope, base, color, name in (("", x, "π", 5, ALONG, "First stage"), ("2", y, "ρ", 0, BLUE, "Reduced form")):
            now, was = ([calc("+", calc("*", e, one(slope)), base) for e in ends] for one in (d.now, d.start))
            d.data.append({"type": "scatter", "mode": "markers", "x": fever, "y": heights, "marker": {"color": GRAY, "size": 7, "opacity": 0.8, "line": {"color": "white", "width": 1}}, "hovertemplate": "one island<br>old fevers: %{x:.1f}<br>%{y:.1f}<extra></extra>"} | ({"xaxis": "x2", "yaxis": "y2"} if panel else {}))
            d.old(ends, was, now, color, "before", panel=panel)
            d.line(ends, now, color, "", panel=panel)
            d.data[-1]["hovertemplate"] = words(f"{name}<br>slope: ", hundredth(d.now(slope)), "<extra></extra>")
            d.note(2.9, 9.6 if not panel else calc("*", top, 0.92), words("<b>slope ", hundredth(d.now(slope)), "</b>"), color, panel=panel, xanchor="right", yanchor="middle")
        for panel, title, reach in (("", "Institutions, as measured", [0, 10]), ("2", "Log income (average island = 0)", [calc("*", top, -1), top])):
            d.layout["xaxis" + panel] = axis("Old fevers (average island = 0)", range=ends, zeroline=False, anchor="y" + panel)
            d.layout["yaxis" + panel] = axis(title, range=reach, anchor="x" + panel)
        d.two_panels()
        self._steps(d)
        d.source = f"{ISLANDS} imaginary islands"
        first = words("Deadly fevers lowered institutions: the first slope is ", hundredth(d.now("π")), ". They lowered income only through institutions: the second slope is ", hundredth(d.now("ρ")), ". The ratio, ", hundredth(d.now("IV")), ", is the effect of institutions on log income.")
        return d.finish("An instrument: old fevers, institutions, and income", d.story([], letters, "Raise noise and confound. Do the two slopes change?", [], first), d.sliders(letters), [*d.equation("ρ"), *d.equation("IV")], height=430)  # fmt: skip

    def _draw_bias(self) -> Graph:
        """The slope of the simple regression for every error of measurement."""
        d = Drawing(self)
        beta = d.now("β")
        d.line([0, 2], [beta, beta], BLUE, "", width=2)
        d.data[-1]["hovertemplate"] = words("true effect, and the estimate with the instrument: ", hundredth(beta), "<extra></extra>")
        d.note(2, beta, "true effect", BLUE, xanchor="right", yanchor="bottom", yshift=3)
        return d.curve("noise", "OLS", ends=(0, 2), title="What the simple regression finds", still="For which noise does the simple regression find the true effect by chance?",
                       reasons={i: WHY[i] for i in self.keywords})  # fmt: skip


def institutions(phi: float = 0.5, psi: float = 0.5, confound: float = 0.5, noise: float = 1, strength: float = 0.6, name: str = "the islands") -> Institutions:
    """Institutions and income, Appendix G: 64 imaginary islands show why a simple regression misleads.

    pm.institutions().plot()                          the simple regression and the true effect
    pm.institutions().change(noise=0).plot()          institutions measured without error
    pm.institutions().change(confound=0).plot()       no omitted factor
    pm.institutions().plot("instrument")              the estimate with an instrument, as the ratio of two slopes
    pm.institutions().plot("bias")

    phi: effect of institutions on log productivity
    psi: effect of institutions on the log investment rate
    confound: effect of an omitted factor, such as a healthy climate, on institutions. It also raises income.
    noise: size of the error in the measure of institutions
    strength: effect of the old fevers, the instrument, on institutions
    name: the name of the group of islands

    The graphs are "islands", "instrument", and "bias".
    """
    return Institutions.make(name, φ=phi, ψ=psi, confound=confound, noise=noise, strength=strength)


__all__ = ["Institutions", "institutions"]
