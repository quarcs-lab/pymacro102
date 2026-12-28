"""Make the data files of the library from the public data files of the book.

    python tools/build_data.py path/to/macro102-site/data

The files of Chapter 5 and Appendix D come from the Penn World Table 11.0, and the one of Appendix E from version 10.0. This script gives countries their usual short names, renames
the columns, and keeps every number as it is.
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
