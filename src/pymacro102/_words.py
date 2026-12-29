"""Numbers and names, written for a person."""

from __future__ import annotations

import difflib
import math
import re
from collections.abc import Iterable
from decimal import ROUND_HALF_UP, Context, Decimal
from fractions import Fraction

HUGE = 1e15  # from here on, a person reads 2.5 × 10^15 and not the zeros


def clean(value: float) -> float:
    """Take away the dust of computer arithmetic: 400.00000000000006 becomes 400.0."""
    number = float(f"{float(value):.12g}")
    return 0.0 if abs(number) < 1e-14 else number


def nice(value: float) -> float:
    """The round number just below: 12 becomes 10, and 7 becomes 5."""
    if not value > 0:
        return 1.0
    ten = 10.0 ** math.floor(math.log10(value) + 1e-9)
    return clean(next(f * ten for f in (5, 2, 1) if f * ten <= value * (1 + 1e-9)))


def typed(value: float) -> str:
    """A number as a student types it: 1/3 and not 0.333333333333, and 20000000000000 and not 2e+13."""
    part = Fraction(value).limit_denominator(12)
    if part.denominator in (3, 6, 7, 9, 11, 12) and abs(float(part) - value) < 1e-9:
        return f"{part.numerator}/{part.denominator}"
    return f"{Decimal(repr(clean(value))).normalize():f}"


def show(value: object, places: int | None = None) -> str:
    """Write a number for a person: 400, 2.67, or 0.167. With places=2, it is 400.00."""
    if isinstance(value, str):
        return value
    number = clean(value)  # type: ignore[arg-type]
    if number != number:
        return ""
    if number in (float("inf"), float("-inf")):
        return "∞" if number > 0 else "−∞"
    exact = Decimal(repr(number))  # 1.125 becomes 1.13, and 2.025 becomes 2.03, as students learn it
    if abs(number) >= HUGE:
        size = exact.adjusted()
        text = f"{show(float(exact.scaleb(-size)))} × 10^{size}"
        return text if places is None else text.replace("-", "−")
    if places is not None:
        return f"{exact.quantize(Decimal(1).scaleb(-places), ROUND_HALF_UP):,}".replace("-", "−")
    if abs(number) >= 1:
        text = f"{exact.quantize(Decimal('0.01'), ROUND_HALF_UP):,}"
    else:
        small = Context(prec=3, rounding=ROUND_HALF_UP).plus(exact) if abs(number) >= 1e-6 else Decimal(0)
        text = f"{small:f}"
    return text.rstrip("0").rstrip(".") if "." in text else text


def suggest(word: object, options: Iterable[str]) -> str:
    """A hint for a typing mistake, or an empty text."""
    if str(word).strip().lower() in ("eu", "european union") and "Euro area" in (options := list(options)):
        return ' The library has the euro area, which is a smaller group than the European Union: "Euro area".'
    by_small = {option.lower(): option for option in options}
    close = difflib.get_close_matches(str(word).lower(), by_small, n=1)
    return f" Did you mean {by_small[close[0]]!r}?" if close else ""


def capital(words: str) -> str:
    """Start with a capital letter and keep the rest."""
    return words[:1].upper() + words[1:]


def many(what: str) -> bool:
    """Exports fall, and the wage falls. The first noun decides: people rise in number, and the number of people rises."""
    first = re.split(r" (?:of|per|for|from|in|on|to|at|that|with|by|after|minus|who|which|as) ", f"{what} ")[0].split()
    return bool(first) and (first[-1] == "people" or first[-1].endswith("s")) and not first[-1].endswith(("ss", "us", "is", "ics", "news"))


PLAIN = ("output", "capital", "consumption", "investment", "depreciation", "employment", "unemployment", "productivity", "net", "labor", "income", "saving")
WITHOUT = ("real GDP", "GDP", "what ", "how ", "short-run output", "nominal GDP", "real GDP", "total GDP", "Tobin's", "net exports", "net investment", "physical capital per", "human capital per",
           "total factor productivity", "research productivity", "total wealth", "financial wealth", "labor income", "labor supply at", "labor demand at", "desired capital", "expected inflation", "new money")  # fmt: skip


def with_article(what: str) -> str:
    """the wage, the output gap, the investment rate, but only output per person, capital per person, and inflation"""
    first, _, after = what.partition(" ")
    return (
        what
        if many(what)
        or re.fullmatch(r"\S{1,2}|Δ\S+|\S*[_*]\S*", what)  # a letter such as y, Δk, k*, or g_k
        or first.lower() in PLAIN and (not after or after.split(" ")[0] in ("per", "in", "of", "after", "today"))
        or what.startswith(WITHOUT)
        or what.startswith("inflation")
        and not what.startswith("inflation target")
        else f"the {what}"
    )


def the(name: str) -> str:
    """Some countries need an article inside a sentence: the United States."""
    needs = (
        "United ",
        "Netherlands",
        "Philippines",
        "Bahamas",
        "Gambia",
        "Maldives",
        "Dominican Republic",
        "Democratic Republic",
        "Central African",
        "State of",
        "Comoros",
    )
    if name == "Euro area":
        return "the euro area"
    return f"the {name}" if name.startswith(needs) or name.endswith(" Islands") else name
