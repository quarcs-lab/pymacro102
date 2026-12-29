"""Make the data files of the library from the public data files of the book.

    python tools/build_data.py path/to/macro102-site/data

The files of Chapters 4 and 5 and of Appendix D come from the Penn World Table 11.0, and the one of Appendix E from version 10.0. The file of Chapter 8 comes from the World Bank, and the
one of Chapter 9 from the statistical agencies of the United States. This script gives countries their usual short names, renames the columns, and keeps every number as it is.
"""

import csv
import sys
from pathlib import Path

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


ENOUGH, APART = 20, 5  # years behind each average, and the largest difference between the two numbers of years


def money(ch08: Path) -> None:
    """Average money growth and inflation since 1990, from the World Development Indicators alone: Figure 8.4.

    The book fills missing inflation rates from a second database. This file does not, and it keeps only the countries in which both averages have
    at least 20 years and differ by at most 5 years. This removes the largest mismatches. It compares only the number of years, so the years behind the two
    averages are not always the same.
    """
    usual = {r["code"]: r["country"] for r in read(HERE / "growth.csv")}
    names = {r["iso3"]: r["country"] for r in read(ch08 / "countries.csv")}
    prices: dict[str, list[float]] = {}
    for r in read(ch08 / "inflation_panel.csv"):
        if r["source"] == "WDI" and 1990 <= int(r["year"]) <= 2025:
            prices.setdefault(r["iso3"], []).append(float(r["inflation"]))
    rows = []
    for r in read(ch08 / "fig8-4.csv"):
        code, years = r["iso3"], int(r["n_money_1990_2025"])
        found = prices.get(code, [])
        if min(years, len(found)) >= ENOUGH and abs(years - len(found)) <= APART:
            name = usual.get(code) or NAMES.get(names[code], names[code])
            rows.append({"country": name, "code": code, "money_growth": r["money_growth_1990_2025"], "inflation": round(sum(found) / len(found), 3), "years_of_money": years, "years_of_inflation": len(found)})
    write("money.csv", sorted(rows, key=lambda r: r["country"]))


def united_states(ch09: Path) -> None:
    """Actual and potential GDP since 1929, and output, inflation, and unemployment since 1960: Figures 9.2, 9.7, and 9.8."""
    prices = {r["year"]: r for r in read(ch09 / "fig9-7.csv")}
    jobs = {r["year"]: r for r in read(ch09 / "fig9-8.csv")}
    level = {r["year"]: r["inflation_cpi"] for r in read(ch09 / "fig9-5.csv")}
    rows = []
    for r in read(ch09 / "fig9-2.csv"):
        year, more = r["year"], jobs.get(r["year"], {})
        actual, potential = float(r["gdp_actual"]), float(r["gdp_potential"])
        rows.append({
            "country": "United States", "year": year, "gdp": r["gdp_actual"], "potential_gdp": r["gdp_potential"],
            "short_run_output": more.get("short_run_output") or round(100 * (actual - potential) / potential, 3), "inflation": level.get(year, ""),
            "change_of_inflation": prices.get(year, {}).get("d_inflation", ""), "unemployment": more.get("unrate", ""), "natural_unemployment": more.get("nrou_short_term", ""),
        })  # fmt: skip
    write("united_states.csv", rows)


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
    united_states(data / "ch09")
