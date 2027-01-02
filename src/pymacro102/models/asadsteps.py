"""The steps of the AS/AD framework: one curve shifts, and the economy moves along the other one, year after year.

On the axes: short-run output Ỹ and inflation π. What moves a curve:
  AS  π = past π + ν Ỹ + o                o and past π shift it up or down, and ν turns it around Ỹ = 0
      With a credible central bank, past π becomes π_e, a mix of past π and the target, so π_bar shifts both curves.
  AD  Ỹ = a − b f − b m (π − π_bar)       a, f, and π_bar shift it to the side, and m and b turn it around π = π_bar
Both curves are straight, so they have one crossing when m, ν, and b are not negative. The slopes are told first and the
shifts after them, so each round is a pure turn or a pure shift.

These steps compare two equilibria of year 1. The model is dynamic, so the next years are told as years: past π is the
inflation of the year before, so the AS curve shifts again every year, and the AD curve shifts when its shock ends. When
only one of them shifts, the economy moves along the other one. When both shift, no curve holds both points, and the
steps say so.
"""

from __future__ import annotations

from pymacro102._live import CLOCK, calc, if_positive, words
from pymacro102._look import GAP, INK, PALE, QUIET
from pymacro102._steps import IN_ORDER, Steps, both, change, differ, goes, moves, neither, one_or_more, points, size

DUST = 1e-6


def DEMAND(d) -> str:  # noqa: N802
    """The shift of the AD curve: the demand shock, and the risk premium of a financial crisis, or what comes from abroad."""
    return d.model.demand or ("a − b f" if "f" in d.now_numbers else "a")


def EXPECTED(d) -> str:  # noqa: N802
    """The inflation that firms expect: the one of last year, or a mix of it and the target when people trust the central bank."""
    return "π_e" if "credibility" in d.now_numbers else "past π"


def wants_of(model) -> tuple[str, str]:
    """Why people want to buy more, or less. The graph of the bill from abroad has its own reason."""
    usual = "Households, firms, the government, or foreigners want to buy more", "Households, firms, the government, or foreigners want to buy less"
    return getattr(model, "words_of_a", usual)


def below_zero(d, years: int) -> tuple[dict, dict, dict]:
    """The rule can ask for a nominal rate below zero: a test, in how many years, and the lowest rate.
    A rate that is shown as zero is no reason to speak of it."""
    rates = d.years(years, "i")
    many, lowest = calc("sum", calc("above", -0.005, rates)), calc("min", rates)
    return calc("-", -0.05, lowest), words(many, if_positive(calc("-", many, 1), " years", " year")), lowest


def several(d, letters: list[str], one: object, more: object) -> object:
    """Two forms of a sentence: for one changed number, and for several, after "Both changes together" or "All changes together"."""
    count: object = 0
    for i in letters:
        if i in d.now_numbers:
            count = calc("+", count, if_positive(differ(d.now(i), d.start(i), 1e-9), 1, 0))
    return if_positive(calc("-", count, 2.5), words("All changes together: ", more), if_positive(calc("-", count, 1.5), words("Both changes together: ", more), one))


def shock_steps(d, buys, sells, spans: tuple, years: int) -> None:
    """d is the drawing of pm.shocks(), `buys` its AD curve, and `sells` its AS curve."""
    at = {"year": 1}
    x0, p0, x1, p1 = d.start("Y_tilde", **at), d.start("π", **at), d.now("Y_tilde", **at), d.now("π", **at)
    s = Steps(d, ("Y_tilde", "π"), "", 1, hide=("tags",))
    far = calc("-", calc("+", size(calc("-", x1, x0)), size(calc("-", p1, p0))), DUST)
    answers = calc("*", d.now("b"), d.now("m"))  # how much less people buy when inflation is one point higher
    old = {"old": ("point",), "hide": ("was", "name")}
    again = "Now the next change."

    def place(ends: tuple, share: float) -> object:
        return calc("+", ends[0], calc("*", calc("-", ends[1], ends[0]), share))

    wide, tall = sells.ends, buys.ends  # the picture: from left to right, and from low to high

    def here(text: str = "old point") -> None:
        """The names of the lines and of the old point: to its right, both lines leave a free place."""
        s.names(sells, place(wide, 0.97), place(wide, 0.7), (place(tall, 0.1), place(tall, 0.9)))
        s.names(buys, place(tall, 0.2), place(tall, 0.1), (place(wide, 0.08), place(wide, 0.7)), -1)
        d.note(x0, p0, text, INK, xanchor="left", yanchor="middle", xshift=13, yshift=0)

    with s.drawn():
        here("equilibrium")
    s.start("Start: the equilibrium", words("AS and AD cross at an inflation of ", p0, " percent and a short-run output of ", x0, " percent. This is the equilibrium of year 1 without a change. The next steps compare it with year 1 after a change.", IN_ORDER, " After that, the steps go on year by year."), hide=("was", "name"))  # fmt: skip

    # The next years: which line moves in year 2, and why
    a_ends, e_ends = differ(d.now(DEMAND(d)), d.now(DEMAND(d), year=2)), calc("-", size(d.now("o")), DUST)
    trust = "credibility" in d.now_numbers
    supply_goes = differ(d.now("π_e", year=2), d.now("π_e + o", **at), 1e-2) if trust else differ(p1, calc("+", d.now("past π"), d.now("o")), 1e-2)  # a smaller move cannot be seen
    goes_on = calc("most", a_ends, supply_goes)
    lasts = both(calc("-", size(d.now(DEMAND(d))), DUST), calc("-", d.now("years of a"), 1.5)) if "years of a" in d.now_numbers else -1
    after = if_positive(
        goes_on,
        "This is year 1 only. The next step is year 2.",
        if_positive(
            lasts, words("This is year 1. Year 2 looks the same. The AD curve moves back when the demand shock ends, after year ", d.now("years of a") if "years of a" in d.now_numbers else 1, "."),
            if_positive(e_ends, "This is year 1. The inflation shock ends, but firms expect the inflation of last year, so the next years look the same.", "The next years look the same."),
        ),
    )  # fmt: skip
    other = getattr(d.model, "words_of_more", "But you changed something else too.")
    there = words("an inflation of ", p1, " percent and a short-run output of ", x1, " percent.")

    def gone(line: str, told: object, did: dict, none: object) -> None:
        """The numbers changed, and the line is where it was."""
        with s.drawn():
            here("equilibrium")
        s.step("plain", f"The {line} curve stays", words(told, none, f", so the {line} curve does not move. Inflation and output stay as they are."), neither(did["moves"]), hide=("was", "name"), again=again, last=after, more=other)  # fmt: skip

    def still(line: str, did: dict) -> None:
        with s.drawn():
            here("equilibrium")
        s.step("plain", "The equilibrium stays", f"The {line} curve turned around the point where the economy already was. This point is still on both lines, so inflation and output stay as they are. Only the answer to a shock is different now.", both(neither(far), did["moves"]), hide=("was", "name"), last=after, more=other)  # fmt: skip

    def end() -> None:
        with s.drawn():
            d.dot(x0, p0, color=INK, hollow=True, hover="the old point")
            here("old")
            d.note(x1, p1, "new equilibrium", INK, xanchor="left", yanchor="middle", xshift=13, yshift=0)
        s.step(
            "end", "New equilibrium",
            "", far, hide=("was", "name"),
            last=words("The economy arrives at a new equilibrium for year 1: ", there, " Both lines cross here. ", after),
            more=words("With the changes so far, the new equilibrium would be ", there, " ", other),
        )  # fmt: skip

    abroad = (", and output falls.", ", and output rises.")
    quiet = -1  # positive when the interest rate abroad changed, and net exports do not react to it
    if "R_w" in d.model.shifting:
        trades = calc("-", d.now("b_nx"), 1e-9)
        abroad = [if_positive(trades, b, a) for a, b in zip(abroad, (", the currency becomes stronger, and net exports fall. Output falls.", ", the currency becomes weaker, and net exports rise. Output rises."), strict=True)]
        quiet = both(differ(d.now("R_w"), d.start("R_w")), neither(trades))

    def supply_round(letters: list[str], kind: str, told: object, none: object, did: dict) -> None:
        """Supply moves, and the economy moves along the AD curve."""
        s.round(letters)
        gone("AS", told, did, none)
        with s.drawn():
            s.shifts(sells, tall)
            here()
        moved = words(several(d, letters, "The whole AS curve shifts ", "the whole AS curve shifts "), did["goes"], " by ", points(did["jump"]), ".") if kind == "shift" else words("The AS curve turns around the point where short-run output is zero, and ", did["tilts"], ".")  # fmt: skip
        s.step(kind, f"{kind.capitalize()} of the AS curve", words(told, moved, " The AD curve stays."), did["moves"], again=again, **old)  # fmt: skip
        still("AS", did)

        asks = sells.at("now", x0)
        with s.drawn():
            d.line([x0, x0], [p0, asks], GAP, "", width=5)
            here()
        s.step("gap", "The old point is no equilibrium", words("At the old short-run output of ", x0, " percent, ", if_positive(calc("+", calc("least", asks, p0), 1e-9), words("firms would now raise prices by ", asks, " percent, and not by ", p0), words("inflation would now be ", asks, " percent, and not ", p0)), ". The old point is not on the new AS curve, so the economy cannot stay there."), far, **old)  # fmt: skip

        up = calc("-", p1, p0)
        same = "so spending is as high as before. The AD curve is upright, and only inflation changes."
        along = if_positive(
            calc("-", answers, 1e-9),
            words(
                if_positive(up, words("Inflation rises. The central bank answers with a higher interest rate, so firms invest less", abroad[0]), words("Inflation falls. The central bank answers with a lower interest rate, so firms invest more", abroad[1])),
                if_positive(calc("-", d.now("ν"), 1e-9), words(if_positive(up, " Lower output also slows inflation down", " Higher output also pushes inflation up"), ", so inflation is ", p1, " percent, and not ", asks, "."), ""),
            ),
            words(if_positive(up, "Inflation rises. ", "Inflation falls. "), if_positive(calc("-", 1e-9, d.now("m")), "This central bank does not react (m = 0), ", "The central bank answers, but spending does not react to the interest rate (b = 0), "), same),
        )  # fmt: skip
        with s.drawn():
            s.arrow([x0, x1], [p0, p1], "along", width=5)
            here()
        s.step("along", "Movement along the AD curve", along, far, **old)
        end()

    def demand_round(letters: list[str], kind: str, told: object, none: object, did: dict) -> None:
        """Demand moves, and the economy moves along the AS curve."""
        s.round(letters)
        gone("AD", told, did, none)
        with s.drawn():
            s.shifts(buys, wide)
            here()
        moved = words(if_positive(calc("-", answers, 1e-9), several(d, letters, "The whole AD curve shifts ", "the whole AD curve shifts "), "The whole AD curve shifts "), did["goes"], " by ", points(did["jump"]), ".") if kind == "shift" else words(if_positive(demand["shifts"], "The AD curve shifts and turns, and ", "The AD curve turns around the point where inflation is on target, and "), did["tilts"], ".")  # fmt: skip
        s.step(kind, f"{kind.capitalize()} of the AD curve", words(told, moved, " The AS curve stays."), did["moves"], again=again, **old)  # fmt: skip
        still("AD", did)

        wants = buys.at("now", p0)
        bank = calc("most", differ(d.now("m"), d.start("m")), differ(d.now("π_bar"), d.start("π_bar")))  # it has another rule
        people = calc("most", differ(d.now(DEMAND(d)), d.start(DEMAND(d))), differ(d.now("b"), d.start("b")))
        only_bank = both(bank, neither(people))
        with s.drawn():
            d.line([x0, wants], [p0, p0], GAP, "", width=5)
            here()
        s.step("gap", "The old point is no equilibrium", words("At the old inflation of ", p0, " percent, ", if_positive(only_bank, if_positive(calc("-", wants, x0), "the central bank now sets a lower interest rate, so firms want to invest more", "the central bank now sets a higher interest rate, so firms want to invest less"), if_positive(calc("-", wants, x0), "spending would now be higher", "spending would now be lower")), ": short-run output would be ", wants, " percent, and not ", x0, ". The old point is not on the new AD curve, so the economy cannot stay there."), far, **old)  # fmt: skip

        more = calc("-", x1, x0)
        part = words(" So output changes by ", points(more), ", and not by the full ", size(calc("-", wants, x0)), ".")
        help_ = if_positive(
            calc("-", calc("*", answers, d.now("ν")), 1e-9),
            words(
                if_positive(
                    neither(bank),
                    if_positive(more, " The central bank answers with a higher interest rate.", " The central bank answers with a lower interest rate."),
                    if_positive(
                        only_bank,
                        if_positive(more, " As inflation rises, the central bank takes back a part of its lower interest rate.", " As inflation falls, the central bank takes back a part of its higher interest rate."),
                        if_positive(more, " The higher inflation is, the higher is the interest rate of the central bank.", " The lower inflation is, the lower is the interest rate of the central bank."),
                    ),
                ),
                if_positive(more, " This takes back a part of the new demand.", " This brings back a part of the lost demand."), part,
            ),
            "",
        )  # fmt: skip
        along = if_positive(
            calc("-", d.now("ν"), 1e-9),
            words(if_positive(more, "Spending is higher, so output rises, and firms with more buyers than they expected raise their prices faster: inflation rises too.", "Spending is lower, so output falls, and firms with fewer buyers than they expected raise their prices more slowly: inflation falls too."), help_),
            words(if_positive(more, "Spending is higher, so output rises.", "Spending is lower, so output falls."), " Prices do not react to short-run output (nu = 0), so the AS curve is flat, and inflation stays."),
        )  # fmt: skip
        with s.drawn():
            s.arrow([x0, x1], [p0, p1], "along", width=5)
            here()
        s.step("along", "Movement along the AS curve", along, far, **old)
        end()

    def new_target(letters: list[str]) -> None:
        """A target that people believe moves both lines: the central bank answers, and firms expect another inflation."""
        s.round(letters)
        both_move = both(supply["moves"], demand["moves"])
        told = words(
            moves(d, "π_bar", words("The central bank accepts a higher inflation: ", change(d, "π_bar"), ". "), words("The central bank wants a lower inflation: ", change(d, "π_bar"), ". ")),
            if_positive(demand["moves"], words("It sets another interest rate at every inflation, so the AD curve shifts ", demand["goes"], ". "), "It does not answer to inflation, so the AD curve stays. "),
            if_positive(supply["moves"], words("People trust the new target, and the inflation that they expect goes from ", d.start("π_e", **at), " to ", d.now("π_e", **at), " percent, so the AS curve shifts ", supply["goes"], " too. "), "Nobody trusts the new target, so people expect the inflation of last year, and the AS curve stays. "),
            if_positive(both_move, "Both lines move, so this is no movement along one line.", ""),
        )  # fmt: skip
        with s.drawn():
            s.shifts(buys, wide)
            s.shifts(sells, tall)
            here()
        s.step("shift", if_positive(both_move, "Both lines shift", if_positive(demand["moves"], "Shift of the AD curve", "Shift of the AS curve")), told, calc("most", demand["moves"], supply["moves"]), again=again, **old)
        end()

    if "years of a" in d.now_numbers:
        _length(s, d, here)

    cancel = "The changes cancel out"
    supply, demand = sells.did(0, spans[1]), buys.did(d.now("π_bar"), spans[0])
    supply_round(["ν"], "turn", moves(d, "ν", words("Prices react more strongly to short-run output: ", change(d, "ν"), ". "), words("Prices react less strongly to short-run output: ", change(d, "ν"), ". ")), "", supply)  # fmt: skip

    deaf = if_positive(calc("-", 1e-9, calc("most", d.now("m"), d.start("m"))), "But the central bank does not react to inflation (m = 0)", if_positive(calc("-", 1e-9, calc("most", d.now("b"), d.start("b"))), "But spending does not react to the interest rate (b = 0)", if_positive(calc("-", 1e-9, answers), "But inflation does not change spending", cancel)))  # fmt: skip
    less = "bove the target, spending is now lower at the same inflation, and below the target, it is higher. "
    more = "bove the target, spending is now higher at the same inflation, and below the target, it is lower. "
    pure = both(demand["turns"], neither(demand["shifts"]))  # around the target
    swing = if_positive(pure, if_positive(calc("-", answers, calc("*", d.start("b"), d.start("m"))), less, more), "")
    demand_round(["m", "b", *d.model.turning], "turn", words(
        *(moves(d, i, words(up, ": ", change(d, i), ". "), words(down, ": ", change(d, i), ". ")) for i, (up, down) in d.model.turning.items()),
        moves(d, "m", words("The central bank reacts more strongly to inflation: ", change(d, "m"), ". "), words("The central bank reacts less strongly to inflation: ", change(d, "m"), ". ")),
        moves(d, "b", words("Investment reacts more strongly to the interest rate: ", change(d, "b"), ". "), words("Investment reacts less strongly to the interest rate: ", change(d, "b"), ". ")),
        if_positive(pure, several(d, ["m", "b", *d.model.turning], "A", "a"), ""), swing,
    ), deaf, demand)  # fmt: skip

    believed = moves(d, "credibility", words("People trust the target of the central bank more: ", change(d, "credibility"), ". "), words("People trust the target of the central bank less: ", change(d, "credibility"), ". "))
    supply_round(["o", "past π", "credibility"], "shift", words(
        believed,
        moves(d, "o", words("Firms face higher costs, for example for fuel: ", change(d, "o"), ". "), words("Firms face lower costs, for example for fuel: ", change(d, "o"), ". ")),
        moves(d, "past π", words("Firms expect a higher inflation, because it was higher last year: ", change(d, "past π"), ". "), words("Firms expect a lower inflation, because it was lower last year: ", change(d, "past π"), ". ")),
        if_positive(supply["shifts"], one_or_more(d, ["o", "past π", "credibility"], if_positive(supply["jump"], "Firms raise their prices more at every short-run output. ", "Firms raise their prices less at every short-run output. "), ""), ""),
    ), cancel if not trust else if_positive(differ(d.now("credibility"), d.start("credibility"), 1e-9), "But the inflation of last year was the same as the target, and people expect the same as before", if_positive(differ(d.now("past π"), d.start("past π"), 1e-9), "But people trust the target, and not the inflation of last year", cancel)), supply)  # fmt: skip

    # a new target does nothing when nobody answers to inflation, and then only a moves the line
    idle = moves(d, "a", *[if_positive(calc("-", 1e-9, d.now("m")), "But it does not react to inflation (m = 0), so the new target changes nothing here. ", "But spending does not react to the interest rate (b = 0), so the new target changes nothing here. ")] * 2)
    if trust:
        new_target(["π_bar"])
    demand_round(["a", "f", *([] if trust else ["π_bar"]), *d.model.shifting], "shift", words(
        *(moves(d, i, words(if_positive(quiet, "The interest rate abroad is higher", up), ": ", change(d, i), ". "), words(if_positive(quiet, "The interest rate abroad is lower", down), ": ", change(d, i), ". ")) for i, (up, down) in d.model.shifting.items()),
        moves(d, "f", words("Banks are afraid of losses and add a larger risk premium to every loan: ", change(d, "f"), ". "), words("Banks are less afraid and add a smaller risk premium: ", change(d, "f"), ". ")),
        moves(d, "a", *(words(i, ": ", change(d, "a"), ". ") for i in wants_of(d.model))),
        moves(d, "π_bar", words("The central bank accepts a higher inflation: ", change(d, "π_bar"), ". ", if_positive(answers, "At every inflation, the interest rate is lower than before, so firms invest more. ", idle)), words("The central bank wants a lower inflation: ", change(d, "π_bar"), ". ", if_positive(answers, "At every inflation, the interest rate is higher than before, so firms invest less. ", idle))),
    ), one_or_more(d, ["a", "f", "π_bar", *d.model.shifting], if_positive(quiet, "But net exports do not react to interest rates (b_nx = 0)", deaf), cancel), demand)  # fmt: skip

    s.round([], whole=True)
    _next_years(s, d, buys, sells, wide, tall, answers, goes_on, years)
    least = 0
    for i in ("m", "b", "ν"):
        least = calc("least", least, calc("least", d.now(i), d.start(i)))
    s.finish(calc("+", least, 1e-9), "The steps need m, nu, and b of zero or more.")


def _length(s: Steps, d, here) -> None:
    """The number of years changed. Year 1 is the same, and the next years are not, when there is a shock that lasts longer."""
    s.round(["years of a"])
    with s.drawn():
        here("equilibrium")
    shock = calc("-", size(d.now(DEMAND(d))), DUST)
    s.step(
        "plain", "Year 1 stays", words(moves(d, "years of a", words("The shock to demand lasts longer: ", change(d, "years of a"), ". "), words("The shock to demand is shorter: ", change(d, "years of a"), ". "))),
        hide=("was", "name"),
        last=if_positive(shock, "Year 1 is the same as before, because the shock begins in this year in both cases. The difference comes in later years.", "But there is no such shock here, so nothing changes."),
        more="This changes nothing in year 1. But you changed something else too.",
    )  # fmt: skip


def _next_years(s: Steps, d, buys, sells, wide: tuple, tall: tuple, answers: object, goes_on: object, years: int) -> None:
    """Year 2, year 3, and where the way leads. In each year, the dashed line is the line of the year before."""
    before = calc("-", CLOCK, 1)
    at, was = {"year": CLOCK}, {"year": before}
    (x0, p0), (x1, p1) = ((d.now("Y_tilde", **t), d.now("π", **t)) for t in (was, at))
    demand, supply = (type(i)({"now": i.trees["now"], "old": {**i.trees["now"], **was}}, i.free, i.ends, span, i.name, i.color, i.panel, i.turned) for i, span in ((buys, calc("-", wide[1], wide[0])), (sells, calc("-", tall[1], tall[0]))))  # fmt: skip
    did_d, did_s = demand.did(d.now("π_bar"), calc("-", wide[1], wide[0])), supply.did(0, calc("-", tall[1], tall[0]))
    d_moves, s_moves = did_d["shifts"], differ(d.now(f"{EXPECTED(d)} + o", **at), d.now(f"{EXPECTED(d)} + o", **was), 1e-2)
    two = both(d_moves, s_moves)

    def place(ends: tuple, share: float) -> object:
        return calc("+", ends[0], calc("*", calc("-", ends[1], ends[0]), share))

    def lines() -> None:
        for one, high, low, inside, side in ((supply, 0.97, 0.7, (place(tall, 0.1), place(tall, 0.9)), 1), (demand, 0.2, 0.1, (place(wide, 0.08), place(wide, 0.7)), -1)):
            ends = {"$": "sweep", "x": one.free, "from": one.ends[0], "to": one.ends[1], "n": 1, "even": True}
            for key in ("old", "now"):
                across, up = {**ends, **one.trees[key], "of": one.free}, {**ends, **one.trees[key]}
                style = {"width": 2, "dash": "dash", "visible": if_positive(one.moved, True, False)} if key == "old" else {"width": 2.4}
                d.line(*((up, across) if one.turned else (across, up)), PALE[one.color] if key == "old" else one.color, **style)
            s.names(one, place(one.ends, high), place(one.ends, low), inside, side, now=words(", year ", CLOCK), old=words("year ", before))

    old = {"past π": d.now(EXPECTED(d), **was), "o": d.now("o", **was), "a": d.now("a", **was)} | ({"f": d.now("f", **was)} if "f" in d.now_numbers else {})
    over = lambda letter, name: if_positive(both(differ(d.now(letter, **at), old[letter], DUST), calc("-", DUST, size(d.now(letter, **at)))), f"The {name} shock is over: {letter} is 0 again. ", "")  # noqa: E731  # fmt: skip
    past, e_gone = d.now(EXPECTED(d), **at), calc("-", d.now("o", **at), old["o"])
    more = calc("-", past, old["past π"])
    learnt = words("irms now expect an inflation of " if "credibility" in d.now_numbers else "irms now start from the inflation of last year, ", past, " percent and not ", old["past π"])
    up = lambda x: if_positive(x, "up", "down")  # noqa: E731
    supply_told = if_positive(
        s_moves,
        if_positive(
            both(calc("-", size(e_gone), DUST), differ(past, old["past π"], 5e-4)),
            words("The inflation shock is over: this takes the AS curve ", up(e_gone), " by ", points(e_gone), ". ", if_positive(calc("*", calc("*", e_gone, more), -1), "But f", "And f"), "irms now start from an inflation of ", past, " percent and not ", old["past π"], ": ", up(more), " by ", points(more), ". Together, the"),
            words(over("o", "inflation"), if_positive(differ(past, old["past π"], 5e-4), words("F", learnt, ". So the"), "The")),
        ),
        "",
    )  # fmt: skip
    shift_s = words(" AS curve shifts ", did_s["goes"], " by ", points(did_s["jump"]), ". ")
    shift_d = words("The AD curve shifts ", did_d["goes"], " by ", points(did_d["jump"]), ". ")
    to = words(goes("inflation", p0, p1, " percent"), ", and ", goes("short-run output", x0, x1, " percent"), ".")
    for t in range(2, years + 1):  # after year 3, only the year in which the demand shock ends
        with s.drawn():
            lines()
            s.shifts(supply, tall)
            s.shifts(demand, wide)
            s.arrow([x0, x1], [p0, p1], "along", width=5)
            s.d.data[-1] |= {"visible": if_positive(two, False, True)}
            d.arrow([x0, x1], [p0, p1], QUIET, 1, visible=if_positive(two, True, False))
            s.d.data[-1]["line"] = {"color": QUIET, "width": 2, "dash": "dot"}
            s.d.data[-1]["marker"] |= {"size": [0, 11]}
            d.dot(x0, p0, color=INK, hollow=True, hover=words("year ", before))
            d.dot(x1, p1, color=INK, hover=words("year ", CLOCK))
            d.note(x1, p1, words("year ", CLOCK), INK, xanchor="left", yanchor="middle", xshift=13, yshift=0)
        s.step(
            "year", words("Year ", CLOCK, ": ", if_positive(two, "both lines shift", if_positive(s_moves, "the AS curve shifts", "the AD curve shifts"))),
            words(
                over("a", "demand"), over("f", "financial") if "f" in old else "", d.model.over(d, at, was), supply_told, if_positive(s_moves, shift_s, ""), if_positive(d_moves, shift_d, ""),
                if_positive(two, "Both lines move, so this is no movement along one line. The new crossing: ", if_positive(s_moves, "The AD curve stays, and the economy moves along it: ", "The AS curve stays, and the economy moves along it: ")),
                to,
            ),
            calc("most", d_moves, s_moves) if t < 4 else d_moves, hide="all", year=t,
        )  # fmt: skip

    last_p = d.now("π", **at)
    under, many, _ = below_zero(d, years)
    path = [d.years(years, i) for i in ("Y_tilde", "π")]
    for one in path:
        one["first"] = 1
    still = calc("-", size(d.now(DEMAND(d), **at)), DUST)  # the demand shock has no end in this picture
    calm = calc("-", DUST, size(calc("-", d.now(DEMAND(d), year=1), d.now(DEMAND(d), **at))))  # demand never moved after year 1
    last_year = if_positive(size(d.now(DEMAND(d), year=1)), d.now("years of a"), 1) if "years of a" in d.now_numbers else 1  # the last year with a shock
    ended = d.now("π", year=last_year)
    at_once = calc("-", DUST, size(calc("-", d.now("π", year=calc("+", last_year, 1)), d.now("π_bar")))) if "credibility" in d.now_numbers else -1  # everybody believes the target
    flat = calc("-", 1e-9, d.now("ν"))
    with s.drawn():
        for one in (supply, demand):
            ends = {"$": "sweep", "x": one.free, "from": one.ends[0], "to": one.ends[1], "n": 1, "even": True, **one.trees["now"]}
            d.line(*((ends, {**ends, "of": one.free}) if one.turned else ({**ends, "of": one.free}, ends)), one.color, width=2.4)
        s.names(supply, place(wide, 0.97), place(wide, 0.97), (place(tall, 0.1), place(tall, 0.9)), 1, now="", old="")
        s.names(demand, place(tall, 0.1), place(tall, 0.1), (place(wide, 0.08), place(wide, 0.7)), -1, now="", old="")
        d.line(*path, QUIET, width=1.4, dash="dot")
        d.data[-1] |= {"mode": "lines+markers", "marker": {"size": 8, "color": INK}}
        for t in (1, 2):
            d.note(d.now("Y_tilde", year=t), d.now("π", year=t), f"year {t}", INK, xanchor="left", yanchor="middle", xshift=11, yshift=0)
    why = if_positive(calc("-", 1e-9, d.now("m")), "The central bank does not react (m = 0)", if_positive(calc("-", 1e-9, d.now("b")), "Spending does not react to the interest rate (b = 0)", "Prices do not react to short-run output (nu = 0)"))  # fmt: skip
    s.step("end", "The years after", words(
        "Each point is one year. ",
        if_positive(calm, "The AD curve did not move after year 1, so all points lie on it, and the economy moves along it. ", if_positive(flat, "The AS curve did not move after year 1, so all points lie on it. ", "Both lines moved, so the points do not lie on one line. ")),
        if_positive(
            still, words("The demand shock is still there in year ", CLOCK, "."),
            if_positive(
                calc("most", both(calc("-", answers, 1e-9), neither(flat)), calc("-", d.now("credibility"), 1e-9)) if "credibility" in d.now_numbers else both(calc("-", answers, 1e-9), neither(flat)),
                if_positive(
                    differ(ended, d.now("π_bar"), 5e-4),
                    words(if_positive(both(calm, calc("-", DUST, size(d.now("o", year=1)))), "Year after year", "Once the shock is over"), if_positive(at_once, ", inflation is on its target of ", ", inflation comes closer and closer to the target of "), d.now("π_bar"), if_positive(at_once, " percent again, and short-run output is zero, because people trust the target.", " percent, and short-run output to zero."),
                          if_positive(under, words(" This needs a nominal interest rate below zero in ", many, ". At the zero lower bound, the economy would not come back in this way."), "")),
                    words("The shock leaves nothing behind. Inflation is on its target of ", d.now("π_bar"), " percent, and short-run output is zero."),
                ),
                words(why, if_positive(differ(last_p, d.now("π_bar"), 5e-4), ", so nothing brings inflation back to the target. It stays at ", ", but inflation is on its target. It stays at "), last_p, " percent."),
            ),
        ),
    ), goes_on, hide="all", year=years)  # fmt: skip
