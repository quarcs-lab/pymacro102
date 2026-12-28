"""Make the data files of the library from the public data files of the book.

    python tools/build_data.py path/to/macro102-site/data

The files of Chapter 5 come from the Penn World Table 11.0. This script gives countries their usual short names, renames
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


def copy(source: Path, name: str, columns: dict[str, str]) -> None:
    with source.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    with (HERE / name).open("w", encoding="utf-8", newline="") as file:
        out = csv.writer(file, lineterminator="\n")
        out.writerow(columns.values())
        for row in rows:
            row["country"] = NAMES.get(row["country"], row["country"])
            out.writerow([row[c] for c in columns])


if __name__ == "__main__":
    data = Path(sys.argv[1])
    ch05 = data / "ch05"
    first = {"country": "country", "iso3": "code"}
    copy(ch05 / "pwt_panel.csv", "growth.csv", first | {"year": "year", "gdp_pc": "gdp_per_person", "inv_rate": "investment_rate"})
    copy(ch05 / "fig5-3.csv", "capital_output.csv", first | {"inv_rate_avg_1990_2023": "investment_rate", "ky_2023": "capital_output"})
    copy(ch05 / "oecd_members.csv", "oecd.csv", first | {"joined": "joined", "in_textbook": "in_figure"})
