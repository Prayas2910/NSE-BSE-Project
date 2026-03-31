from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pandas as pd

from .config import TOP_COMPANIES


DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "bhavcopy"


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    rename_map = {
        "SYMBOL": "symbol",
        "OPEN": "open",
        "HIGH": "high",
        "LOW": "low",
        "CLOSE": "close",
        "TOTTRDQTY": "volume",
        "TIMESTAMP": "date",
        "DATE1": "date",
        "DATE": "date",
    }
    for col in list(df.columns):
        if col.upper() in rename_map:
            df = df.rename(columns={col: rename_map[col.upper()]})
    return df


def _load_single_csv(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df = _normalize_columns(df)

    required = {"symbol", "open", "high", "low", "close", "volume", "date"}
    missing = required.difference(set(df.columns))
    if missing:
        raise ValueError(f"{path.name} is missing required columns: {sorted(missing)}")

    df["symbol"] = df["symbol"].astype(str).str.strip().str.upper()
    df["date"] = pd.to_datetime(df["date"], errors="coerce", dayfirst=True)
    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["date", "open", "high", "low", "close"])
    df = df[df["open"] > 0]
    return df[["date", "symbol", "open", "high", "low", "close", "volume"]]


def load_bhavcopy_data() -> pd.DataFrame:
    csv_files = sorted(DATA_DIR.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(
            f"No bhavcopy CSV files found in {DATA_DIR}. Add CSV files to continue."
        )

    frames: List[pd.DataFrame] = [_load_single_csv(path) for path in csv_files]
    data = pd.concat(frames, ignore_index=True)
    data = data.drop_duplicates(subset=["date", "symbol"]).sort_values(["symbol", "date"])
    return data


def companies_catalog() -> List[Dict[str, str]]:
    return TOP_COMPANIES
