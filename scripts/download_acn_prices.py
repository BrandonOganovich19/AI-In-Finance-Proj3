"""Download ACN month-end adjusted closes for the Project 2 risk window; save the raw response.

Same source, method and checks as Project 2 (download_prices.py, Labs 14-15): Yahoo Finance
chart API, field adjclose, last available daily close of each completed month, Oct 2021 to
Sep 2026 (60 prices, 59 returns). No filling, interpolation or synthetic data: the script
refuses to write the CSV if any month is missing or its month-end date differs from
Project 2's prices.csv.

It also records the unadjusted close on 2026-10-16 so the Edition B price ($229.68) can be
cross-checked. Standard library only.

Run:  python scripts/download_acn_prices.py
"""
import csv
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "yahoo_acn"
OUT = ROOT / "data" / "acn_prices.csv"
P2_PRICES = ROOT / "data" / "prices.csv"   # Project 2 prices, copied unchanged
FIRST, LAST = "2021-10", "2026-09"


def main():
    start = int(datetime(2021, 10, 1, tzinfo=timezone.utc).timestamp())
    end = int(datetime(2026, 11, 1, tzinfo=timezone.utc).timestamp())
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/ACN?period1={start}"
           f"&period2={end}&interval=1d&events=div%2Csplits")
    with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as response:
        body = response.read()
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / "ACN.json").write_bytes(body)
    data = json.loads(body)
    if not data or not data.get("chart") or not data["chart"].get("result"):
        raise ValueError(f"Unexpected Yahoo response: {data.get('chart', {}).get('error') if data else data}")
    chart = data["chart"]["result"][0]
    adjusted = chart["indicators"]["adjclose"][0]["adjclose"]
    closes = chart["indicators"]["quote"][0]["close"]

    monthly, daily_close = {}, {}
    for stamp, adj, close in zip(chart["timestamp"], adjusted, closes):
        date = datetime.fromtimestamp(stamp, ZoneInfo("America/New_York")).date().isoformat()
        if close is not None:
            daily_close[date] = close
        if adj is not None and math.isfinite(adj) and adj > 0 and FIRST <= date[:7] <= LAST:
            monthly[date[:7]] = (date, adj)

    expected = [f"{y}-{m:02}" for y in range(2021, 2027) for m in range(1, 13)
                if FIRST <= f"{y}-{m:02}" <= LAST]
    if sorted(monthly) != expected:
        missing = sorted(set(expected) - set(monthly))
        raise ValueError(f"ACN: incomplete monthly coverage, missing {missing}; refusing CSV export.")

    with P2_PRICES.open(encoding="utf-8") as f:
        p2_dates = [row["Date"] for row in csv.DictReader(f)]
    acn_dates = [monthly[m][0] for m in expected]
    if acn_dates != p2_dates:
        bad = [(a, b) for a, b in zip(acn_dates, p2_dates) if a != b]
        raise ValueError(f"ACN month-end dates differ from Project 2 prices.csv: {bad[:5]}")

    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Date", "ACN"])
        for m in expected:
            w.writerow([monthly[m][0], f"{monthly[m][1]:.6f}"])

    dividends = sorted(
        (datetime.fromtimestamp(int(k), ZoneInfo("America/New_York")).date().isoformat(), v["amount"])
        for k, v in chart.get("events", {}).get("dividends", {}).items())
    meta = {
        "downloaded_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": url, "field": "adjclose", "currency": "USD",
        "sampling": "last available daily adjusted close of each completed month",
        "rows": len(expected), "first_date": acn_dates[0], "last_date": acn_dates[-1],
        "close_2026_10_16_unadjusted": daily_close.get("2026-10-16"),
        "dividends_ex_date_amount": dividends,
        "raw_sha256": hashlib.sha256(body).hexdigest(),
        "csv_sha256": hashlib.sha256(OUT.read_bytes()).hexdigest(),
        "note": ("Adjusted closes are rescaled by Yahoo after every later dividend. A rescale "
                 "multiplies every earlier price by the same factor, so monthly returns in the "
                 "window do not change; the price levels in this file are not comparable to "
                 "Project 2's, which were downloaded 2026-10-20/22."),
    }
    (RAW / "metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
