from __future__ import annotations

from functools import lru_cache
from typing import List

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from .config import TOP_COMPANIES
from .data_loader import load_bhavcopy_data
from .metrics import add_metrics, compare_stocks, make_summary, predict_next_close

app = FastAPI(
    title="NSE/BSE Stock Insights API",
    description="Assignment-ready API using bhavcopy CSV ingestion, analytics, and comparison.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@lru_cache(maxsize=1)
def prepared_data():
    raw = load_bhavcopy_data()
    all_symbols = {item["symbol"] for item in TOP_COMPANIES}
    raw = raw[raw["symbol"].isin(all_symbols)]
    by_symbol = {}
    for symbol, chunk in raw.groupby("symbol"):
        by_symbol[symbol] = add_metrics(chunk)
    return by_symbol


def _get_symbol_df(symbol: str):
    symbol = symbol.upper()
    data = prepared_data()
    if symbol not in data:
        raise HTTPException(status_code=404, detail=f"Symbol {symbol} not found in bhavcopy data")
    return data[symbol]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/companies")
def companies():
    available = set(prepared_data().keys())
    return [c for c in TOP_COMPANIES if c["symbol"] in available]


@app.get("/data/{symbol}")
def data(symbol: str, days: int = Query(default=30, ge=7, le=365)) -> List[dict]:
    df = _get_symbol_df(symbol).tail(days)
    return [
        {
            "date": row.date.strftime("%Y-%m-%d"),
            "symbol": row.symbol,
            "open": float(row.open),
            "high": float(row.high),
            "low": float(row.low),
            "close": float(row.close),
            "volume": float(row.volume),
            "daily_return": float(row.daily_return),
            "ma7": float(row.ma7),
            "high52": float(row.high52),
            "low52": float(row.low52),
            "volatility_score": float(row.volatility_score),
            "sentiment_index": float(row.sentiment_index),
        }
        for row in df.itertuples()
    ]


@app.get("/summary/{symbol}")
def summary(symbol: str):
    df = _get_symbol_df(symbol)
    return make_summary(df)


@app.get("/compare")
def compare(symbol1: str = Query(...), symbol2: str = Query(...), days: int = Query(90, ge=30, le=365)):
    df1 = _get_symbol_df(symbol1).tail(days)
    df2 = _get_symbol_df(symbol2).tail(days)
    return compare_stocks(df1, df2, symbol1.upper(), symbol2.upper())

@app.get("/prediction/{symbol}")
def prediction(symbol: str, horizon: int = Query(7, ge=1, le=30), train_days: int = Query(60, ge=10, le=365)):
    df = _get_symbol_df(symbol)
    preds = predict_next_close(df, horizon=horizon, train_days=train_days)
    return {"symbol": symbol.upper(), "horizon": horizon, "train_days": train_days, "predictions": preds}


@app.get("/insights/top-movers")
def top_movers(days: int = Query(30, ge=7, le=180)):
    movers = []
    for symbol, df in prepared_data().items():
        tail = df.tail(days)
        if len(tail) < 2:
            continue
        performance = (tail["close"].iloc[-1] / tail["close"].iloc[0]) - 1
        movers.append({"symbol": symbol, "performance": float(performance)})
    movers = sorted(movers, key=lambda x: x["performance"], reverse=True)
    return {"top_gainers": movers[:3], "top_losers": list(reversed(movers[-3:]))}
