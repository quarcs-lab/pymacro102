"""Make datasets/big_mac.csv from the full Big Mac index of The Economist.

python tools/build_big_mac.py big-mac-full-index.csv

The file is output-data/big-mac-full-index.csv of https://github.com/TheEconomist/big-mac-data. The data of The Economist are under CC BY 4.0.
The library leaves out the column of GDP per person, because it comes from the International Monetary Fund.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

COINS = ("USD", "EUR", "GBP", "JPY", "CNY")
TARGET = Path(__file__).parents[1] / "src" / "pymacro102" / "datasets" / "big_mac.csv"


def main(file: str) -> None:
    t = pd.read_csv(file).rename(columns={"iso_a3": "iso3", "name": "country"})
    keep = ["date", "iso3", "country", "currency_code", "local_price", "dollar_ex", "dollar_price", *(f"{c}_{k}" for k in ("raw", "adjusted") for c in COINS)]
    t[keep].sort_values(["country", "date"]).to_csv(TARGET, index=False, float_format="%.6g")
    print(len(t), t.date.max())


if __name__ == "__main__":
    main(sys.argv[1])
