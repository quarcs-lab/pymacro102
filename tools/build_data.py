"""Make the data files of the library from the public data files of the book.

    python tools/build_data.py path/to/macro102-site/data

The files of Chapters 4 and 5 and of Appendix D come from the Penn World Table 11.0, and the one of Appendix E from version 10.0. The file of Chapter 8 comes from the World Bank, and the
one of Chapter 9 from the statistical agencies of the United States. This script gives countries their usual short names, renames the columns, and keeps every number as it is.
"""

import csv
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parents[1] / "src" / "pymacro102" / "datasets"
NAMES = {
    "Bolivia (Plurinational State of)": "Bolivia",
    "Republic of Korea": "South Korea",
    "Korea": "South Korea",
    "Iran (Islamic Republic of)": "Iran",
    "Venezuela (Bolivarian Republic of)": "Venezuela",
    "U.R. of Tanzania: Mainland": "Tanzania",
    "Viet Nam": "Vietnam",
    "Syrian Arab Republic": "Syria",
    "Russian Federation": "Russia",
    "Turkey": "Türkiye",
    "Republic of Moldova": "Moldova",
    "Lao People's DR": "Laos",
    "Brunei Darussalam": "Brunei",
    "D.R. of the Congo": "Democratic Republic of the Congo",
    "China, Hong Kong SAR": "Hong Kong",
    "China, Macao SAR": "Macao",
    "Czech Republic": "Czechia",
    "Swaziland": "Eswatini",
    "Sint Maarten (Dutch part)": "Sint Maarten",
    "Micronesia, Fed. Sts.": "Micronesia",
    "St. Vincent and the Grenadines": "Saint Vincent and the Grenadines",
}


def short(number: str, digits: int) -> str:
    return f"{float(number):.{digits}g}" if digits and number else number


def copy(source: Path, name: str, columns: dict[str, str], since: int = 0, digits: int = 0) -> None:
    """`since` leaves out earlier years, and `digits` is the number of digits that stay in each number."""
    with source.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    with (HERE / name).open("w", encoding="utf-8", newline="") as file:
        out = csv.writer(file, lineterminator="\n")
        out.writerow(columns.values())
        for row in rows:
            row["country"] = NAMES.get(row["country"], row["country"])
            if int(row.get("year") or since) >= since:
                out.writerow([short(row[c], digits) if columns[c] not in ("country", "code", "year") else row[c] for c in columns])


def read(source: Path) -> list[dict[str, str]]:
    with source.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def write(name: str, rows: list[dict]) -> None:
    with (HERE / name).open("w", encoding="utf-8", newline="") as file:
        out = csv.DictWriter(file, rows[0].keys(), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def production(ch04: Path) -> None:
    """Income and capital per person relative to the United States, in the 111 countries with data since 1960: Figures 4.4 to 4.7.

    The capital of the first years depends on a guess for the first stock, so the file starts in 1980, as in the book.
    """
    rows = [r for r in read(ch04 / "pwt_production.csv") if r["in_sample"] == "True" and int(r["year"]) >= 1980]
    write("production.csv", [{"country": NAMES.get(r["country"], r["country"]), "code": r["iso3"], "year": r["year"], "income": r["y_rel"], "capital": r["k_rel"]} for r in rows])


ENOUGH = 20  # years with both rates that a country needs
# The World Bank added or changed these four values after the file of the book was made. Two of them (Grenada) are a break in the series: −91 and +1,169 percent.
LATER = {("GNB", 1990), ("GRD", 2024), ("GRD", 2025), ("LBR", 2025)}
# In these years, the statistics changed their definition of money. The values differ by more than 15 points from the Macrohistory Database: Japan in 2001 has −17 percent here and +3 percent there.
BREAKS = {("GBR", 1992), ("CHE", 2000), ("JPN", 2001)}


def money(ch08: Path) -> None:
    """Average money growth and inflation since 1990, from the World Development Indicators alone: Figure 8.4.

    Both averages of a country use the same years: the ones with a value for money growth and for inflation. A country needs at least 20 of them.
    The book averages each series over all of its own years, and it fills missing inflation rates from a second database. The yearly money growth stands in
    tools/data/broad_money_growth.csv (series FM.LBL.BMNY.ZG, read on December 29, 2026). For 146 of its 150 countries, the average and the number
    of years agree with the file of the book. The other four differ because the World Bank changed its data later, and check_money tests this.
    """
    usual = {r["code"]: r["country"] for r in read(HERE / "growth.csv")}
    names = {r["iso3"]: r["country"] for r in read(ch08 / "countries.csv")}
    prices, growth = {}, {}
    for r in read(ch08 / "inflation_panel.csv"):
        if r["source"] == "WDI" and 1990 <= int(r["year"]) <= 2025:
            prices.setdefault(r["iso3"], {})[int(r["year"])] = float(r["inflation"])
    for r in read(Path(__file__).resolve().parent / "data" / "broad_money_growth.csv"):
        if (r["iso3"], int(r["year"])) not in LATER:
            growth.setdefault(r["iso3"], {})[int(r["year"])] = float(r["money_growth"])
    check_money(growth, {r["iso3"]: r for r in read(ch08 / "fig8-4.csv")})
    for code, year in BREAKS:
        del growth[code][year]
    rows = []
    for code, mine in growth.items():
        years = sorted(set(mine) & set(prices.get(code, {})))
        if len(years) >= ENOUGH:
            name = usual.get(code) or NAMES.get(names[code], names[code])
            mean = {i: round(sum(of[y] for y in years) / len(years), 3) for i, of in (("money_growth", mine), ("inflation", prices[code]))}
            rows.append({"country": name, "code": code, **mean, "years": len(years), "first_year": years[0], "last_year": years[-1]})
    write("money.csv", sorted(rows, key=lambda r: r["country"]))


def check_money(growth: dict[str, dict[int, float]], book: dict[str, dict[str, str]]) -> None:
    """The yearly values have to give the averages in the file of the book, to three decimals. A small later change for Georgia is known."""
    for code, mine in growth.items():
        mean, theirs = sum(mine.values()) / len(mine), book[code]
        if len(mine) != int(theirs["n_money_1990_2025"]) or abs(mean - float(theirs["money_growth_1990_2025"])) > (0.003 if code == "GEO" else 0.0015):
            raise SystemExit(f"{code}: {len(mine)} years with an average of {mean:.3f}, and {theirs['n_money_1990_2025']} years with {theirs['money_growth_1990_2025']} in the file of the book.")


def schooling(appF: Path) -> None:
    """The variables of Mankiw, Romer, and Weil in two periods, rebuilt by the book from the Penn World Table 11.0 and the World Bank: Appendix F."""
    usual = {r["code"]: r["country"] for r in read(HERE / "growth.csv")}
    rows = [
        {"country": usual[r["iso3"]], "code": r["iso3"], "first_year": r["start"], "last_year": r["end"], "first_gdp": r["gdppc_start"], "last_gdp": r["gdppc_end"], "investment_rate": r["s_k"],
         "population_growth": r["n"], "schooling": r["school"], "schooling_years": r["school_years"] if r["school"] else "0", "oil": r["oil"] == "1", "small": r["small"] == "1"}
        for r in read(appF / "pwt_mrw.csv")
    ]  # fmt: skip
    write("schooling.csv", rows)


def groups(data: Path) -> None:
    """The region and the income level of each country (World Bank), and the members of the OECD, the G7, the G20, and the euro area today."""
    usual = {r["code"]: r["country"] for n in ("penn.csv", "world_bank.csv", "imf.csv", "rates.csv") for r in read(HERE / n)}
    euro = {r["iso3"] for r in read(data / "ch20" / "countries.csv") if r["euro_since"]}
    rows = {r["iso3"]: r for r in read(data / "ch01" / "countries.csv")}
    for r in read(data / "ch04" / "regions.csv"):  # two small islands that the first file does not have
        rows.setdefault(r["iso3"], {"region": r["region"], "income": r["income_group"], "oecd": "False", "g7": "False", "g20": "False"})
    found = [
        {"country": usual[code], "code": code, "region": r["region"].replace(" & ", " and "), "income": r["income"].lower().removesuffix(" income"),
         "oecd": r["oecd"], "g7": r["g7"], "g20": r["g20"], "euro": str(code in euro)}
        for code, r in rows.items() if code in usual and usual[code] != "Euro area"
    ]  # fmt: skip
    write("groups.csv", sorted(found, key=lambda r: r["country"]))


def countries(data: Path) -> None:
    """The yearly tables of all countries behind `country=`, one file for each source, with five significant digits."""
    from pymacro102 import _sources

    usual = {r["code"]: r["country"] for r in read(HERE / "growth.csv")}
    grown = pd.read_csv(Path(__file__).resolve().parent / "data" / "broad_money_growth.csv")
    grown = grown[[(c, y) not in LATER | BREAKS for c, y in zip(grown.iso3, grown.year, strict=True)]]

    def file(path: str) -> pd.DataFrame:
        return pd.read_csv(data / path, low_memory=False)

    names = _sources.names_of(file, usual)
    for name, table in {
        "penn.csv": _sources.penn(file, names), "world_bank.csv": _sources.world_bank(file, names, grown), "imf.csv": _sources.imf(file, names), "rates.csv": _sources.rates(file, names),
    }.items():  # fmt: skip
        table.to_csv(HERE / name, index=False, lineterminator="\n")
    _sources.united_states(file).to_csv(HERE / "united_states.csv", index=False, lineterminator="\n")


if __name__ == "__main__":
    data = Path(sys.argv[1])
    ch05 = data / "ch05"
    first = {"country": "country", "iso3": "code"}
    copy(ch05 / "pwt_panel.csv", "growth.csv", first | {"year": "year", "gdp_pc": "gdp_per_person", "inv_rate": "investment_rate"})
    copy(ch05 / "fig5-3.csv", "capital_output.csv", first | {"inv_rate_avg_1990_2023": "investment_rate", "ky_2023": "capital_output"})
    copy(ch05 / "oecd_members.csv", "oecd.csv", first | {"joined": "joined", "in_textbook": "in_figure"})
    accounts = {"rgdpna": "gdp", "rnna": "capital", "emp": "workers", "avh": "hours", "hc": "human_capital", "rgdpo": "output", "cgdpo": "output_now", "cn": "capital_now"}
    copy(data / "appD" / "pwt_accounting.csv", "accounting.csv", first | {"year": "year"} | accounts, 1970, 5)
    copy(data / "appE" / "pwt100_convergence.csv", "catching_up.csv", {"country": "country", "ccode": "code", "year": "year", "gdppc": "gdp_per_person"})
    production(data / "ch04")
    money(data / "ch08")
    schooling(data / "appF")
    countries(data)
    groups(data)
