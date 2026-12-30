"""Read the external accounts of every country from the World Bank: reserves, short-term debt, and the balance of payments.

python tools/fetch_world_bank.py external_raw.csv

The World Development Indicators have the licence CC BY 4.0, so the library may keep a copy. tools/build_external.py makes the file of the library from this one.
"""

from __future__ import annotations

import csv
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

YEARS = "1970:2025"
SERIES = {
    "reserves": "FI.RES.XGLD.CD",  # without gold
    "with_gold": "FI.RES.TOTL.CD",
    "short_debt": "DT.DOD.DSTC.CD",
    "goods": "BN.GSR.MRCH.CD",
    "goods_services": "BN.GSR.GNFS.CD",
    "income": "BN.GSR.FCTY.CD",
    "transfers": "BN.TRF.CURR.CD",
    "current_account": "BN.CAB.XOKA.CD",
    "current_account_gdp": "BN.CAB.XOKA.GD.ZS",
    "capital": "BN.TRF.KOGT.CD",
    "direct": "BN.KLT.DINV.CD",
    "portfolio": "BN.KLT.PTXL.CD",
    "financial": "BN.FIN.TOTL.CD",
    "reserves_and_related": "BN.RES.INCL.CD",
    "errors": "BN.KAC.EOMS.CD",
    "gdp": "NY.GDP.MKTP.CD",
    "imports": "NE.IMP.GNFS.CD",
    "growth": "NY.GDP.MKTP.KD.ZG",
}


def read(url: str) -> list:
    for attempt in range(6):
        try:
            with urllib.request.urlopen(url, timeout=120) as answer:
                return json.load(answer)
        except Exception as why:  # noqa: BLE001  the server of the World Bank is often busy
            print("again:", url, why, flush=True)
            time.sleep(10 * (attempt + 1))
    raise SystemExit(f"No answer from {url}")


def main(target: str) -> None:
    base = "https://api.worldbank.org/v2"
    places = {i["id"]: i["name"] for i in read(f"{base}/country?format=json&per_page=400")[1] if i["region"]["id"] != "NA"}
    rows: dict[tuple[str, str], dict] = {}

    def series(name: str) -> tuple[str, list]:
        found, page, pages = [], 1, 1
        while page <= pages:
            head, body = read(f"{base}/country/all/indicator/{SERIES[name]}?format=json&date={YEARS}&per_page=5000&page={page}")
            pages, page = head["pages"], page + 1
            found += body or []
        print(name, SERIES[name], head.get("lastupdated"), flush=True)
        return name, found

    with ThreadPoolExecutor(4) as pool:
        for name, found in pool.map(series, SERIES):
            for i in found:
                if i["value"] is not None and i["countryiso3code"] in places:
                    rows.setdefault((i["countryiso3code"], i["date"]), {})[name] = i["value"]
    with open(target, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["iso3", "country", "year", *SERIES])
        for (code, year), values in sorted(rows.items()):
            w.writerow([code, places[code], year, *(values.get(i, "") for i in SERIES)])
    print(len(rows), "rows")


if __name__ == "__main__":
    main(sys.argv[1])
