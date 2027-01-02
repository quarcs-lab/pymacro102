"""Two lines that cross, for every model with an equilibrium in one period: demand and supply, IS and MP, AS and AD.

A model describes each line once: its height, its color, the parameters that shift it, and what people do when the economy
moves along it. This file draws the lines before and now, and tells a change step by step:

  1. a parameter that is not on the axes shifts or turns one line, and the other line stays
  2. the old point is no equilibrium any more
  3. the economy moves along the line that stayed
  4. it arrives at a new equilibrium

When two parameters changed, they are told one after the other, so each movement is a movement along one line that stays.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

from pymacro102._draw import Drawing, Pair
from pymacro102._equations import readable
from pymacro102._live import Graph, calc, if_positive, level, when, words
from pymacro102._look import BLUE, GAP, INK, axis
from pymacro102._say import counted
from pymacro102._steps import Steps, both, capital, change, differ, goes, moves, neither, size, together
from pymacro102._steps import instead as compared

AGAIN = "Now the next change."
ORDER = " The steps follow the order of the explanation, and not an order in time."
HELD = {"old": ("point",), "hide": ("was",)}


@dataclass
class Line:
    """One line of a diagram.

    of: its height, with the letter of the horizontal axis. For an upright line (`turned`), its place on the horizontal axis.
    causes: for each parameter in this line, the words for a rise and for a fall
    along: why the economy moves along this line, when the number on the vertical axis rises, and when it falls
    gap: a sentence about the old point when this line has moved. It gets the place on the line at the old height.
    way: "side" when the words say that it shifts to the right or to the left, and "up" when it shifts up or down
    """

    name: str
    of: str
    color: str = BLUE
    causes: dict[str, tuple[str, str]] = field(default_factory=dict)
    along: tuple[object, object] = ("", "")
    gap: Callable | None = None
    way: str = "side"
    falls: bool = True
    turned: bool = False
    straight: bool = True
    inverse: str = ""  # its place at a height, for a curve: the height has the name `level`
    tag: float = 0.97  # where its name stands, as a part of the axis
    side: int = 1  # the side of its name when it does not move: 1 is above, or to the right of an upright line
    word: str = ""  # its name in a sentence: the labor demand curve
    pivot: str = ""  # where a straight line turns when only its slope changes, when this is not the equilibrium
    by: str = "y"  # `along` looks at the number on the vertical axis, or with "x" at the one on the horizontal axis

    def __post_init__(self) -> None:
        self.word = self.word or f"{self.name} curve"


def window(d: Drawing, source: str, base: float, *more: str, room: float = 1.12) -> dict:
    """The end of an axis: `base`, or more when a number of now needs it."""
    need = calc("size", d.now(source))
    for i in more:
        need = calc("most", need, calc("size", d.now(i)))
    return level(base, calc("*", need, room))


def cross(
    d: Drawing, x: str, y: str, lines: list[Line], box: tuple[tuple, tuple], names: tuple[str, str], unit: tuple[str, str] = ("", ""),
    titles: tuple[str, str] | None = None, panel: str = "", start: object = "", end: object = None, guides: bool = True,
    point: str = "equilibrium", steps: bool = True, labels: bool = True, at: dict | None = None, whole: object = None,
    on: tuple[str, str] | None = None,
) -> list[Pair]:  # fmt: skip
    """Draws the lines and the equilibrium, and writes the steps. `names` are the words for x and y: ("employment", "the wage").

    x and y are the letters of the equilibrium, such as L* and w*, and `on` has the letters on the axes, such as L and w.
    """
    across, up = on or (x, y)
    (left, right), (low, high) = box
    span = {False: calc("-", high, low), True: calc("-", right, left)}
    at = at or {}
    pairs = []
    for line in lines:
        ends = (low, high) if line.turned else (left, right)
        hover = f"{line.name}<br>{readable(across)} = %{{x:.3~g}}<br>{readable(up)} = %{{y:.3~g}}"
        pivot = d.now(line.pivot) if line.pivot else d.now(y, **at) if line.turned else d.now(x, **at)
        pairs.append(d.pair(panel, line.of, line.of, up if line.turned else across, ends, span[line.turned], line.color, line.name, hover, line.turned, pivot, line.straight, at=at, even=line.straight, ways=_ways(line)))  # fmt: skip
    if labels:
        with d.part("tags"):
            for line, pair in zip(lines, pairs, strict=True):
                name_lines(d, line, pair, (left, right), (low, high))
    now, old = (d.now(x, **at), d.now(y, **at)), (d.start(x, **at), d.start(y, **at))
    with d.part("was"):
        d.old_dot(*old, now, panel=panel, hover=words(f"{readable(x)} = ", old[0], f"<br>{readable(y)} = ", old[1]))
    if guides:
        with d.part("guides"):
            for one in (([now[0]] * 2, [low, now[1]]), ([left, now[0]], [now[1]] * 2)):
                d.line(*one, INK, "", panel, width=1.1, dash="dot")
            d.note(now[0], low, words(f"{_html(d, x)} = ", now[0]), INK, panel, yanchor="bottom", yshift=3, xanchor="left", xshift=4)  # fmt: skip
            d.note(left, now[1], words(f"{_html(d, y)} = ", now[1]), INK, panel, xanchor="left", xshift=4, yanchor="bottom", yshift=2)  # fmt: skip
    with d.part("point"):
        d.dot(*now, panel=panel, hover=words(f"<b>{point}</b><br>{readable(x)} = ", now[0], f"<br>{readable(y)} = ", now[1]))
    titles = titles or (d.axis(across), d.axis(up))
    more = ({"anchor": "y" + panel}, {"anchor": "x" + panel}) if panel else ({}, {})
    d.layout["xaxis" + panel] = axis(titles[0], range=[left, right], **more[0])
    d.layout["yaxis" + panel] = axis(titles[1], range=[low, high], **more[1])
    d.layout["margin"] = d.layout["margin"] | {"r": 24}
    if steps:
        cross_steps(d, x, y, lines, pairs, box, names, unit, start, end, panel, whole)
    return pairs


def _ways(line: Line) -> tuple:
    """A rise of a falling curve is a shift to the right, and a rise of a rising one is a shift to the left."""
    if line.way != "side" or line.turned:
        return ()
    return ("to the right", "to the left") if line.falls else ("to the left", "to the right")


def name_lines(d: Drawing, line: Line, pair: Pair, across: tuple, up: tuple) -> None:
    """The names of a line now and before, each on the side away from the other one, and on the side where the line leaves room.

    Above a falling line, the free place is on the right, and below it on the left. For a rising line, it is the other way round.
    """
    low, high = up if not line.turned else across
    inside = [calc("+", low, calc("*", calc("-", high, low), i)) for i in ((0.07, 0.88) if not line.turned else (0.03, 0.8))]
    first, last = pair.ends

    def part(share: float) -> dict:
        return calc("+", first, calc("*", calc("-", last, first), share))

    for key in ("now", "old"):
        away = calc("*", if_positive(pair.moved, pair.gap(part(0.8)), line.side), 1 if key == "now" else -1)
        text = d.names_of(pair, ("<br>" if len(pair.name) > 11 else " ") + d.word)[key == "old"]  # a long name needs two lines on a phone
        if line.turned:
            spot = [pair.at(key, part(line.tag)), part(line.tag)]
            more = {"xanchor": if_positive(away, "left", "right"), "yanchor": "middle", "xshift": if_positive(away, 6, -6)}
        else:
            climbs = calc("-", pair.at(key, last), pair.at(key, first))
            flat = calc("-", calc("*", calc("-", high, low), 0.05), calc("size", climbs))
            free = calc("*", away, climbs)  # positive: above a rising line, or below a falling one
            place = if_positive(flat, part(line.tag), if_positive(free, part(line.tag), part(0.7)))
            spot = [{"$": "spot", "line": pair.trees[key], "x": pair.free, "ends": list(pair.ends), "place": place, "inside": inside, "part": i} for i in (0, 1)]
            more = {"xanchor": if_positive(flat, "right", if_positive(free, "right", "left")), "yanchor": if_positive(away, "bottom", "top"), "xshift": if_positive(flat, 0, if_positive(free, -3, 3)), "yshift": if_positive(away, 2, -2)}  # fmt: skip
        if key == "now":
            d.note(*spot, text, pair.color, pair.panel, **more)
        else:
            d.old_name(pair.of, *spot, text, pair.color, pair.panel, **more)


def _html(d: Drawing, letter: str) -> str:
    from pymacro102 import _equations as eq

    return eq.write(eq.Name(letter), "html", None, d.model.shown)


def place_at(pair: Pair, line: Line, d: Drawing, height: object) -> object:
    """Where a line is at this height."""
    if line.turned:
        return pair.at("now", height)
    if line.inverse:
        return d.now(line.inverse, at={"level": height})
    low, high = pair.ends
    first, last = pair.at("now", low), pair.at("now", high)
    return calc("+", low, calc("*", calc("-", high, low), calc("/", calc("-", height, first), calc("-", last, first))))


def cross_steps(d, x, y, lines, pairs, box, names, unit, start="", end=None, panel="", whole=None) -> None:
    x0, x1, y0, y1 = d.start(x), d.now(x), d.start(y), d.now(y)
    (left, right), _ = box
    s = Steps(d, (x, y), panel or None)
    s.start("Start: the equilibrium", words(start or words("The two lines cross at the equilibrium: ", names[0], " is ", x0, unit[0], ", and ", names[1], " is ", y0, unit[1], "."), ORDER))  # fmt: skip
    moved = calc("most", differ(x1, x0), differ(y1, y0))
    arrives = end or words("The two lines cross at a new equilibrium. From the old equilibrium to the new one, ", goes(names[0], x0, x1, unit[0]), ", and ", goes(names[1], y0, y1, unit[1]), ".")  # fmt: skip
    causes = [(k, letter, why) for k, line in enumerate(lines) for letter, why in line.causes.items() if letter in d.now_numbers]
    order = list(d.model.asked)  # .change(i=5, a=-3) tells i first
    causes.sort(key=lambda c: order.index(c[1]) if c[1] in order else len(order))
    letters = [letter for _, letter, _ in causes]
    for k, letter, why in causes:
        line, pair, other, stays = lines[k], pairs[k], lines[1 - k], pairs[1 - k]
        s.round([letter])
        up, down = why[0], why[1]
        reason = words(moves(d, letter, words(up, ": ", change(d, letter), ". "), words(down, ": ", change(d, letter), ". ")))
        did = pair.did(y0 if line.turned else x0, calc("-", pair.ends[1], pair.ends[0]) if not line.turned else calc("-", right, left))  # fmt: skip
        goes_ = did["goes"]
        if line.way == "side" and not line.turned:
            goes_ = if_positive(did["jump"], *(("to the right", "to the left") if line.falls else ("to the left", "to the right")))
        own = d.model.arguments.get(letter, letter)
        off = f"{own} is not on the axes, so the whole {line.word} "
        if line.of == letter:  # the letter is the place of the whole line
            off = f"The supply is fixed at {own}, so the whole {line.word} " if line.turned else f"The height of this line is {own}, so the whole {line.word} "
        keeps = f" The {other.word} stays."
        s.step("shift", f"Shift of the {line.word}", words(reason, off, "shifts ", goes_, ".", keeps), both(did["moves"], neither(did["forms"])) if not line.straight else both(did["shifts"], neither(did["turns"])), again=AGAIN, **HELD)  # fmt: skip
        if not line.straight:
            here = if_positive(did["shifts"], words(" At the old equilibrium, it is ", if_positive(did["jump"], "higher", "lower"), " than before."), "")
            s.step("form", f"Another form of the {line.word}", words(reason, f"{own} is not on the axes, and the {line.word} gets another form: it is higher than before in one part of the picture, and lower in another part.", here, keeps), did["forms"], again=AGAIN, **HELD)  # fmt: skip
        if line.straight:
            s.step("turn", f"Turn of the {line.word}", words(reason, off, "turns and ", did["tilts"], ".", keeps), did["turns"], again=AGAIN, **HELD)  # fmt: skip
        if line.gap:
            here = calc("most", left, calc("least", right, place_at(pair, line, d, y0)))
            seen = both(moved, differ(here, x0), -1 if line.turned and other.turned else 1)
            with s.drawn():
                if line.falls or line.turned or line.way == "side":
                    d.line([x0, here], [y0, y0], GAP, "", panel, width=6)
            s.step("gap", "The old point is no equilibrium", line.gap(place_at(pair, line, d, y0)), seen, hide=("was", "point", "guides"))  # fmt: skip
        n = 20
        free = {"$": "sweep", "x": stays.free, "from": y0 if other.turned else x0, "to": y1 if other.turned else x1, "n": n, "even": True}
        across, up_ = {**free, **stays.trees["now"], "of": stays.free}, {**free, **stays.trees["now"]}
        with s.drawn():
            s.arrow(*((up_, across) if other.turned else (across, up_)), "along", n, 5)
        far = calc("-", y1, y0) if other.by == "y" else calc("-", x1, x0)
        s.step("along", f"Movement along the {other.word}", if_positive(far, *other.along), moved, **HELD)
        s.step("end", "New equilibrium", arrives, moved)
        s.step("plain", "The equilibrium stays", words(reason, f"But the {line.word} still goes through the old equilibrium, so nothing else changes."), neither(moved), again=if_positive(did["moves"], "", AGAIN))  # fmt: skip
    if len(letters) > 1:
        together(s, d, letters, whole or words(goes(names[0], x0, x1, unit[0]), ", and ", goes(names[1], y0, y1, unit[1])))
    s.finish()


def path_steps(d, y: str, years: int, what: str, rounds: list[tuple], rest: object = None, old_rest: object = None, unit: str = "", begin: object = "", panel: str | None = None, goal: str = "its steady state") -> None:  # fmt: skip
    """The steps of a path over the years. The dashed line is the same year without the change, so nothing here "rises" when
    it is only higher than the dashed line.

    A round is (letter, words for a rise, words for a fall, what happens over the years).
    """
    time = d.model.time
    s = Steps(d, (), panel)
    now = f"{capital_(what)} is "
    calm = words(f" It is at {goal}, so the path is flat." if goal != "its steady state" else " It is in its steady state, so the path is flat.") if rest is not None else ""
    s.start("Start", words(now, d.now(y), unit, f" in {time} 0.", if_positive(differ(rest, d.now(y), 5e-4), words(f" It converges to {goal}, ", rest, unit, "."), calm) if rest is not None else "", words(" ", begin) if begin else ""))  # fmt: skip

    def arrow(t: int) -> None:
        with s.drawn():
            s.arrow([t, t], [d.start(y, year=t), d.now(y, year=t)], "shift")

    for letter, up, down, later in rounds:
        if letter not in d.now_numbers:
            continue
        s.round([letter])
        reason = moves(d, letter, words(up, ": ", change(d, letter), ". "), words(down, ": ", change(d, letter), ". "))
        jump = differ(d.now(y), d.start(y), 1e-6)
        arrow(0)
        s.step("plain", "At once", words(reason, if_positive(jump, words(compared(f"In {time} 0, {what}", d.start(y), d.now(y), unit), "."), f"In {time} 0, {what} does not change.")), again=AGAIN)  # fmt: skip
        arrow(years)
        s.step("end", f"After {counted(years, time)}", words(compared(f"After {counted(years, time)}, {what}", d.start(y, year=years), d.now(y, year=years), unit), ". ", later))  # fmt: skip
    letters = [r[0] for r in rounds if r[0] in d.now_numbers]
    if len(letters) > 1:
        from pymacro102._steps import one_or_more

        s.round([], whole=True)
        s.step("end", "All changes together", words(compared(f"After {counted(years, time)}, {what}", d.start(y, year=years), d.now(y, year=years), unit), ". The dashed line shows the path without the changes."), one_or_more(d, letters, -1, 1))  # fmt: skip
    s.finish()


def before_and_after(*moves_: tuple) -> dict:
    """The first sentence of a graph after a change: employment falls from 1 to 0.92, and the real wage falls from 0.67 to 0.62."""
    told = []
    for k, (name, old, new, unit) in enumerate(moves_):
        told += [", and " if k else "", goes(name if k else capital_(name), old, new, unit)]
    return if_positive(when("any", 1, -1), words(*told, ". "), "")


def capital_(text: str) -> str:
    return text[:1].upper() + text[1:]


def outcomes(d: Drawing, *letters: str) -> list[dict]:
    return [d.outcome(i) for i in letters]


__all__ = ["Line", "cross", "cross_steps", "outcomes", "path_steps", "place_at", "window", "Graph", "capital", "size", "when"]
