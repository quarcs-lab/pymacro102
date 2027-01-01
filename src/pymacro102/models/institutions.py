"""Institutions and income, Appendix G: why a simple regression misleads, and how an instrument finds the true effect."""

from __future__ import annotations

from functools import lru_cache

import numpy as np

from pymacro102._draw import Drawing
from pymacro102._live import Graph, calc, if_positive, level, words
from pymacro102._look import ALONG, BLUE, GRAY, INK, axis
from pymacro102._say import first_of, hundredth, tenth
from pymacro102._steps import Steps, because, both, goes
from pymacro102.models._make import Book

SAMPLES = 1000  # the archipelagos of the graph "samples"
ISLANDS = 64  # the number of countries in Acemoglu, Johnson, and Robinson (2001)
SOURCE = f"{ISLANDS} imaginary islands, built without any correlation by chance: each estimate is the one of a very large sample"
OTHER = 0.8  # the part of institutions that no other number explains, so its variance is 0.64
WEAK = 10  # the rule of thumb of Staiger and Stock (1997) for the F statistic of the first stage
WHY = {
    "φ": ("Institutions raise productivity more", "Institutions raise productivity less", "The true effect changes, and the instrument follows it."),
    "ψ": ("Institutions raise investment more", "Institutions raise investment less", "The true effect changes, and the instrument follows it."),
    "confound": ("The omitted factor shapes institutions more", "The omitted factor shapes institutions less", "The simple regression gives the credit for the omitted factor to institutions. The true effect is the same."),
    "noise": ("Institutions are measured with more error", "Institutions are measured with less error", "An error in the measure makes the line of the simple regression flatter. The true effect is the same."),
    "strength": ("The old fevers moved institutions more", "The old fevers moved institutions less",
                 "The true institutions now differ more between the islands, so an omitted factor and an error of measurement distort the simple regression less. The true effect is the same.",
                 "The true institutions now differ less between the islands, so an omitted factor and an error of measurement distort the simple regression more. The true effect is the same."),
}  # fmt: skip
# The graph "instrument" shows the first stage and the reduced form, and not the simple regression.
SAME = "The first stage stays. The same difference in institutions now makes another difference in income, so the reduced form changes."
SLOPES = {
    "φ": SAME,
    "ψ": SAME,
    "confound": "The omitted factor is not related to the old fevers, so both slopes stay.",
    "noise": "The error is not related to the old fevers, so both slopes stay.",
    "strength": "Both slopes change in the same proportion, so their ratio stays.",
}


@lru_cache
def archipelago() -> dict[str, list[float]]:
    """Five random numbers for each island. They have a mean of zero, a variance of one, and no correlation, so the
    estimates of these 64 islands are the ones of the formulas in the book."""
    draws = np.random.default_rng(102).normal(size=(ISLANDS, 5))
    draws -= draws.mean(axis=0)
    draws = np.linalg.qr(draws)[0] * np.sqrt(ISLANDS - 1)
    return {i: [round(float(v), 4) for v in draws[:, k]] for k, i in enumerate(("fever", "other", "own", "luck", "error"))}


@lru_cache
def many_archipelagos() -> dict[str, list[float]]:
    """The variances and covariances of 1,000 archipelagos with 64 random islands each, with the random numbers of Appendix G.

    Every estimate is a fraction of sums of these numbers, so the graph follows its sliders without new random numbers.
    """
    names = ("fever", "other", "own", "luck", "error")  # the order in which the book draws them
    draws = np.stack([np.random.default_rng(seed).normal(size=(5, ISLANDS)) for seed in range(SAMPLES)])
    draws -= draws.mean(axis=2, keepdims=True)
    every = np.einsum("rik,rjk->rij", draws, draws) / (ISLANDS - 1)
    return {f"{a} {b}": [round(float(v), 5) for v in every[:, i, j]] for i, a in enumerate(names) for j, b in enumerate(names) if i <= j}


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
    graphs = {"islands": "_draw_islands", "instrument": "_draw_instrument", "bias": "_draw_bias", "samples": "_draw_samples"}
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

        true = add((calc("*", get("strength"), -1), "fever"), (get("confound"), "other"), (OTHER, "own"))
        income = calc("+", calc("*", true, get("β")), add((0.5, "other"), (0.5, "luck")))
        return calc("+", calc("+", true, add((get("noise"), "error"))), 5), income

    def _why(self, d: Drawing) -> dict[str, tuple]:
        """The reasons, and two of them have other words at zero: no omitted factor, and a line that is flat already."""
        more, less, credit = WHY["confound"]
        worse, better, flatter = WHY["noise"]
        none = "The omitted factor is not related to institutions now, so it does not distort the simple regression. The true effect is the same."
        flat = "A line with a slope of zero stays flat, with any error in the measure. The true effect is the same."
        exact = "Without an omitted factor and without an error of measurement, the simple regression finds the true effect with any strength. The true effect is the same."
        slope = calc("+", calc("*", d.now("β"), d.now("Var_R")), calc("*", d.now("confound"), 0.5))
        return WHY | {
            "confound": (more, less, if_positive(calc("-", d.now("confound"), 1e-9), credit, none)),
            "noise": (worse, better, if_positive(calc("-", calc("size", slope), 1e-9), flatter, flat)),
            "strength": (*WHY["strength"][:2], *(if_positive(calc("-", calc("+", d.now("confound"), d.now("noise")), 1e-9), t, exact) for t in WHY["strength"][2:])),
        }  # fmt: skip

    def _half(self, seen: object) -> object:
        """Half of the axis of measured institutions: 5, and more when an island would lie outside of the picture."""
        return level(5, calc("*", calc("max", calc("size", calc("-", seen, 5))), 1.02))

    def _strong(self, d: Drawing) -> tuple[object, object]:
        """The F statistic of the first stage of the 64 islands, and a test that is positive when the instrument is weak."""
        rest = calc("+", calc("+", calc("*", d.now("confound"), d.now("confound")), OTHER**2), calc("*", d.now("noise"), d.now("noise")))
        f = tenth(calc("*", calc("/", calc("*", d.now("strength"), d.now("strength")), rest), ISLANDS - 2))
        return f, calc("-", WEAK - 0.05, f)

    def _told(self, d: Drawing) -> object:
        true, found = hundredth(d.now("β")), hundredth(d.now("OLS"))
        off = calc("-", found, true)  # the difference of the two numbers that the sentence shows
        effect = first_of(
            (calc("-", true, 0.005), words(true, ": one more point of institutions raises log income by this number. ")),
            (calc("-", calc("*", true, -1), 0.005), words(true, ": one more point of institutions lowers log income by ", calc("size", true), ". ")),
            otherwise="0: institutions do not change log income. ",
        )
        verdict = first_of(
            (calc("-", 0.005, calc("size", off)), if_positive(both(d.now("confound"), d.now("noise")), "the true effect, but only by chance: the two mistakes cancel here. ", "the true effect. ")),
            (both(calc("*", true, -1), calc("-", found, 0.005)), "above zero, although the true effect is below zero. "),
            (calc("*", true, -1), "too close to zero. "),  # the mistakes of these islands never make the slope lower than a negative effect
            (off, "too large. "),
            otherwise="too small. ",
        )
        f, weak = self._strong(d)
        return words("The true effect is ", effect, "The simple regression finds ", found, ", which is ", verdict, "The instrument finds ", hundredth(d.now("IV")), ".",
                     if_positive(weak, words(" But it is a weak instrument, because the F statistic of the first stage is only ", f, ". With 64 random islands, its estimate could be far from the truth."), ""))  # fmt: skip

    def _steps(self, d: Drawing, slopes: bool = False) -> None:
        """With `slopes`, the steps tell the first stage and the reduced form, which the graph "instrument" shows."""
        s = Steps(d, ())
        pair = lambda i: (hundredth(d.start(i)), hundredth(d.now(i)))  # noqa: E731
        if slopes:
            s.start("Start", words("The slope of the first stage is ", hundredth(d.start("π")), ", and the slope of the reduced form is ", hundredth(d.start("ρ")), ". Their ratio is ", hundredth(d.start("IV")), "."))
            name, end = "The two slopes", words(goes("The slope of the first stage", *pair("π")), ", and ", goes("the slope of the reduced form", *pair("ρ")), ". ", goes("Their ratio", *pair("IV")), ".")  # fmt: skip
        else:
            s.start("Start", words("The true effect is ", hundredth(d.start("β")), ", and the simple regression finds ", hundredth(d.start("OLS")), "."))
            name, end = "The estimates", words(goes("The slope of the simple regression", *pair("OLS")), ". ", goes("The estimate with the instrument", *pair("IV")), ".")
        for i in self.keywords:
            s.round([i])
            up, down, *more = self._why(d)[i]
            s.step("plain", "The change", words(*because(d, i, up, down, *([SLOPES[i]] if slopes else more))), again="Now the next change.")
            s.step("end", name, end)
        s.finish()

    def _draw_islands(self) -> Graph:
        """The islands, the line of the simple regression, and the line with the true slope."""
        d = Drawing(self)
        letters = list(self.keywords)
        x, y = self._places(d, "now")
        half = self._half(x)
        ends = [calc("-", 5, half), calc("+", 5, half)]
        for source, color, name, dash in (("β", BLUE, "true effect", None), ("OLS", ALONG, "simple regression", None)):
            now, was = ([calc("*", calc("*", half, side), one(source)) for side in (-1, 1)] for one in (d.now, d.start))
            d.old(ends, was, now, color, f"{name}, before")
            d.line(ends, now, color, f"{name}<br>slope: ", dash=dash)
            d.data[-1]["hovertemplate"] = words(f"{name}<br>slope: ", hundredth(d.now(source)), "<extra></extra>")
        d.data.append({"type": "scatter", "mode": "markers", "x": x, "y": y, "marker": {"color": GRAY, "size": 8, "opacity": 0.8, "line": {"color": "white", "width": 1}}, "hovertemplate": "one island<br>measured institutions: %{x:.1f}<br>log income: %{y:.1f}<extra></extra>"})
        d.legend = [{"mark": "line", "text": words("true effect, slope ", hundredth(d.now("β"))), "color": BLUE, "show": True}, {"mark": "line", "text": words("simple regression, slope ", hundredth(d.now("OLS"))), "color": ALONG, "show": True}]
        top = level(5, calc("*", calc("most", calc("max", y), calc("*", calc("min", y), -1)), 1.05))
        d.layout["xaxis"] = axis("Institutions, as measured (average = 5)", range=ends)
        d.layout["yaxis"] = axis("Log income (average island = 0)", range=[calc("*", top, -1), top])
        d.layout["margin"] |= {"r": 24}
        self._steps(d)
        d.source = SOURCE
        off = {i: calc("-", 1e-9, d.now(i)) for i in ("confound", "noise")}  # positive at zero
        still = first_of(
            (both(off["confound"], calc("-", 1e-9, calc("size", d.now("β")))), "Raise confound. Does the simple regression still find the true effect?"),
            (both(*off.values()), "Raise noise or confound. Does the simple regression still find the true effect?"),
            (off["noise"], "Set confound to zero. Does the simple regression find the true effect then?"),
            (off["confound"], "Set noise to zero. Does the simple regression find the true effect then?"),
            otherwise="Set noise to zero, and then confound to zero. When does the simple regression find the true effect?",
        )
        return d.finish("Do better institutions make a country richer?", d.story([], letters, still, [], self._told(d)), d.sliders(letters), [*d.equation("β"), *d.equation("OLS")], height=470)  # fmt: skip

    def _draw_instrument(self) -> Graph:
        """The first stage and the reduced form: the estimate is the ratio of the two slopes."""
        d = Drawing(self)
        letters = list(self.keywords)
        fever = archipelago()["fever"]
        x, y = self._places(d, "now")
        ends, half = [-3, 3], self._half(x)
        top = level(5, calc("*", calc("most", calc("max", y), calc("*", calc("min", y), -1)), 1.05))
        for panel, heights, slope, base, color, name in (("", x, "π", 5, ALONG, "First stage"), ("2", y, "ρ", 0, BLUE, "Reduced form")):
            now, was = ([calc("+", calc("*", e, one(slope)), base) for e in ends] for one in (d.now, d.start))
            d.data.append({"type": "scatter", "mode": "markers", "x": fever, "y": heights, "marker": {"color": GRAY, "size": 7, "opacity": 0.8, "line": {"color": "white", "width": 1}}, "hovertemplate": "one island<br>old fevers: %{x:.1f}<br>%{y:.1f}<extra></extra>"} | ({"xaxis": "x2", "yaxis": "y2"} if panel else {}))
            d.old(ends, was, now, color, "before", panel=panel)
            d.line(ends, now, color, "", panel=panel)
            d.data[-1]["hovertemplate"] = words(f"{name}<br>slope: ", hundredth(d.now(slope)), "<extra></extra>")
            d.note(2.9, calc("+", 5, calc("*", half, 0.92)) if not panel else calc("*", top, 0.92), words("<b>slope ", hundredth(d.now(slope)), "</b>"), color, panel=panel, xanchor="right", yanchor="middle")
        for panel, title, reach in (("", "Institutions, as measured (average = 5)", [calc("-", 5, half), calc("+", 5, half)]), ("2", "Log income (average island = 0)", [calc("*", top, -1), top])):
            d.layout["xaxis" + panel] = axis("Old fevers (average island = 0)", range=ends, zeroline=False, anchor="y" + panel)
            d.layout["yaxis" + panel] = axis(title, range=reach, anchor="x" + panel)
        d.two_panels()
        self._steps(d, slopes=True)
        d.source = SOURCE
        beta, second = d.now("β"), hundredth(d.now("ρ"))
        slope = if_positive(calc("-", calc("size", second), 0.005), words("the second slope is ", second, ". "), words("the second slope is ", if_positive(calc("-", calc("size", beta), 0.005), "close to ", ""), "0. "))
        income = first_of(
            (calc("-", beta, 0.005), "They lowered income too, and only through institutions: "),
            (calc("-", calc("*", beta, -1), 0.005), "They raised income, and only through institutions: "),
            otherwise="They did not change income: ",
        )
        f, weak = self._strong(d)
        first = words("Deadly fevers lowered institutions: the first slope is ", hundredth(d.now("π")), ". ", income, slope, "The ratio, ", hundredth(d.now("IV")), ", is the effect of institutions on log income.",
                      if_positive(weak, words(" The F statistic of the first stage is only ", f, ". Below 10, an instrument is weak: with 64 random islands, the ratio could be far from the truth."), ""))  # fmt: skip
        return d.finish("An instrument: old fevers, institutions, and income", d.story([], letters, "Raise noise and confound. Do the two slopes change?", [], first), d.sliders(letters), [*d.equation("ρ"), *d.equation("IV")], height=430)  # fmt: skip

    def _draw_bias(self) -> Graph:
        """The slope of the simple regression for every error of measurement."""
        d = Drawing(self)
        beta = d.now("β")
        last = max(2, d.start_numbers["noise"])
        end = level(last, d.now("noise"))
        d.line([0, end], [beta, beta], BLUE, "", width=2)
        d.data[-1]["hovertemplate"] = words("true effect, and the estimate with the instrument: ", hundredth(beta), "<extra></extra>")
        d.note(end, beta, "true effect", BLUE, xanchor="right", yanchor="bottom", yshift=3)
        none = calc("-", 1e-9, d.now("confound"))  # positive without an omitted factor
        still = first_of(
            (both(none, calc("-", 1e-9, calc("size", beta))), "Raise confound. Does the simple regression still find the true effect?"),
            (none, "Move noise. For which noise does the simple regression find the true effect?"),
            (calc("-", calc("*", beta, last**2), calc("*", d.now("confound"), 0.5)), "For which noise does the simple regression find the true effect by chance?"),
            otherwise="Move noise to both ends. Does the simple regression find the true effect anywhere?",
        )
        d.source = "The slopes are the ones of a very large sample"
        return d.curve("noise", "OLS", ends=(0, end), title="What the simple regression finds", still=still,
                       reasons=self._why(d))  # fmt: skip

    def _samples(self, d: Drawing, of: str) -> tuple[object, object]:
        """The estimates of the 1,000 archipelagos: the simple regression, and the instrument. They are lists of recipes, so they follow the sliders."""
        get = getattr(d, of)
        known = {name: d.table(name, rows) for name, rows in many_archipelagos().items()}

        def together(one: dict[str, object], two: dict[str, object]) -> object:
            """The covariance of two sums, such as the measured institutions and income."""
            total = None
            for a, x in one.items():
                for b, y in two.items():
                    part = calc("*", known[f"{a} {b}"] if f"{a} {b}" in known else known[f"{b} {a}"], calc("*", x, y))
                    total = part if total is None else calc("+", total, part)
            return total

        true = {"fever": calc("*", get("strength"), -1), "other": get("confound"), "own": OTHER}
        seen = true | {"error": get("noise")}
        income = {i: calc("*", v, get("β")) for i, v in true.items()} | {"other": calc("+", calc("*", get("confound"), get("β")), 0.5), "luck": 0.5}
        fever = {"fever": 1}
        return calc("/", together(seen, income), together(seen, seen)), calc("/", together(fever, income), together(fever, seen))

    def _draw_samples(self) -> Graph:
        """The estimates of 1,000 random archipelagos, without and with the instrument: Figure 1 of Appendix G."""
        d = Drawing(self)
        letters = list(self.keywords)
        beta = d.now("β")
        edges = calc("+", beta, [round(-2 + 0.05 * k, 2) for k in range(81)])
        middles = calc("+", beta, [round(-1.975 + 0.05 * k, 3) for k in range(80)])
        simple, instrument = self._samples(d, "now")
        most, near, out = [], [], None
        for name, color, found in (("simple regression", ALONG, simple), ("instrument", BLUE, instrument)):
            count = calc("count", found, edges)
            d.data.append({
                "type": "bar", "x": middles, "y": count, "width": 0.05, "marker": {"color": color, "opacity": 0.6, "line": {"width": 0}},
                "hovertemplate": f"{name}<br>estimate: about %{{x:.2f}}<br>archipelagos: %{{y}}<extra></extra>",
            })  # fmt: skip
            most.append(calc("max", count))
            near.append(calc("sum", calc("above", 0.25, calc("size", calc("-", found, beta)))))
            out = calc("-", SAMPLES, calc("sum", count))
        top = level(250, calc("*", calc("most", *most), 1.05))
        d.line([beta, beta], [0, top], INK, words("true effect: ", hundredth(beta)), width=1.8, dash="dot")
        d.note(beta, top, "true effect", INK, xanchor="left", yanchor="top", xshift=6)
        d.legend = [{"mark": "bar", "text": f"estimates of the {name}" if name == "simple regression" else f"estimates with the {name}", "color": color, "show": True} for name, color in (("simple regression", ALONG), ("instrument", BLUE))]
        d.layout["barmode"] = "overlay"
        d.layout["xaxis"] = axis("Estimated effect of institutions on log income", range=[calc("-", beta, 2), calc("+", beta, 2)], zeroline=False)
        d.layout["yaxis"] = axis("Number of archipelagos", range=[0, top])
        d.layout["margin"] |= {"r": 24}
        d.source = f"{SAMPLES:,} archipelagos of {ISLANDS} imaginary islands, each with its own random numbers"
        middle = [hundredth(calc("middle", i)) for i in (simple, instrument)]
        share = calc("round", calc("/", out, SAMPLES / 100))
        first = words(
            "The true effect is ", hundredth(beta), f". The middle one of {SAMPLES:,} estimates is ", middle[0], " with the simple regression and ", middle[1], " with the instrument. Of these estimates, ",
            near[0], " of the simple regression and ", near[1], " with the instrument are at most 0.25 away from the truth.",
            if_positive(calc("-", share, 0.5), words(" The picture leaves out ", share, " percent of the estimates with the instrument, because they are too far away."), ""),
        )  # fmt: skip
        was = [hundredth(calc("middle", i)) for i in self._samples(d, "start")]
        tell = [goes("the middle estimate of the simple regression", was[0], middle[0]), goes("the one with the instrument", was[1], middle[1])]
        still = if_positive(calc("-", d.now("strength"), 0.21), "Move strength to 0.2. What happens to the estimates with the instrument?", "Move strength up. What happens to the estimates with the instrument?")
        return d.finish(f"The estimates of {SAMPLES:,} archipelagos", d.story([], letters, still, [], first, tell), d.sliders(letters), [*d.equation("β"), *d.equation("OLS"), *d.equation("IV")], height=430)  # fmt: skip


def institutions(phi: float = 0.5, psi: float = 0.5, confound: float = 0.5, noise: float = 1, strength: float = 0.6, name: str = "the islands") -> Institutions:
    """Institutions and income, Appendix G: 64 imaginary islands show why a simple regression misleads.

    pm.institutions().plot()                          the simple regression and the true effect
    pm.institutions().change(noise=0).plot()          institutions measured without error
    pm.institutions().change(confound=0).plot()       no omitted factor
    pm.institutions().plot("instrument")              the estimate with an instrument, as the ratio of two slopes
    pm.institutions().plot("bias")
    pm.institutions().plot("samples")                 both estimates in 1,000 archipelagos of random islands

    phi: effect of institutions on log productivity
    psi: effect of institutions on the log investment rate
    confound: effect of an omitted factor, such as fertile soil, on institutions. It also raises income.
    noise: size of the error in the measure of institutions
    strength: effect of the old fevers, the instrument, on institutions
    name: the name of the group of islands

    The graphs are "islands", "instrument", "bias", and "samples". The 64 islands of the first three have no luck in
    them, so their estimates are the ones of a very large sample. In "samples", every archipelago has other islands, as in real data.
    """
    return Institutions.make(name, φ=phi, ψ=psi, confound=confound, noise=noise, strength=strength)


__all__ = ["Institutions", "institutions"]
