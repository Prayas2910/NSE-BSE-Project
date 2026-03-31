from __future__ import annotations

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

SYMBOLS = [
    "RELIANCE",
    "TCS",
    "HDFCBANK",
    "INFY",
    "ICICIBANK",
    "HINDUNILVR",
    "ITC",
    "SBIN",
    "BHARTIARTL",
    "LT",
]


def main() -> None:
    out_dir = Path(__file__).resolve().parent.parent / "data" / "bhavcopy"
    out_dir.mkdir(parents=True, exist_ok=True)

    random.seed(42)
    dates = []
    current = datetime.today()
    while len(dates) < 300:
        if current.weekday() < 5:
            dates.append(current)
        current -= timedelta(days=1)
    dates.reverse()

    base_prices = {}
    min_price = 250
    max_price = 3200
    step = (max_price - min_price) / (len(SYMBOLS) - 1)
    for idx, symbol in enumerate(SYMBOLS):
        base_prices[symbol] = min_price + (step * idx)
    rows = []
    for dt in dates:
        for symbol in SYMBOLS:
            prev = base_prices[symbol]
            change = random.gauss(0, 0.012)
            close = max(20, prev * (1 + change))
            open_price = max(20, close * (1 + random.gauss(0, 0.004)))
            high = max(open_price, close) * (1 + abs(random.gauss(0.002, 0.003)))
            low = min(open_price, close) * (1 - abs(random.gauss(0.002, 0.003)))
            volume = random.randint(500_000, 5_000_000)
            base_prices[symbol] = close
            rows.append(
                {
                    "SYMBOL": symbol,
                    "OPEN": round(open_price, 2),
                    "HIGH": round(high, 2),
                    "LOW": round(low, 2),
                    "CLOSE": round(close, 2),
                    "TOTTRDQTY": volume,
                    "TIMESTAMP": dt.strftime("%d-%b-%Y"),
                }
            )

    out_file = out_dir / "sample_bhavcopy.csv"
    with out_file.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["SYMBOL", "OPEN", "HIGH", "LOW", "CLOSE", "TOTTRDQTY", "TIMESTAMP"]
        )
        writer.writeheader()
        writer.writerows(rows)
    print(f"Generated {len(rows)} rows at {out_file}")


if __name__ == "__main__":
    main()
