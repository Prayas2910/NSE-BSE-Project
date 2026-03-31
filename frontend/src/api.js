const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000";

export async function getCompanies() {
  const res = await fetch(`${API_BASE}/companies`);
  return res.json();
}

export async function getData(symbol, days = 30) {
  const res = await fetch(`${API_BASE}/data/${symbol}?days=${days}`);
  return res.json();
}

export async function getSummary(symbol) {
  const res = await fetch(`${API_BASE}/summary/${symbol}`);
  return res.json();
}

export async function compare(symbol1, symbol2, days = 90) {
  const query = new URLSearchParams({ symbol1, symbol2, days: String(days) });
  const res = await fetch(`${API_BASE}/compare?${query.toString()}`);
  return res.json();
}

export async function getMovers(days = 30) {
  const res = await fetch(`${API_BASE}/insights/top-movers?days=${days}`);
  return res.json();
}

export async function getPrediction(symbol, horizon = 7, trainDays = 60) {
  const query = new URLSearchParams({
    horizon: String(horizon),
    train_days: String(trainDays)
  });
  const res = await fetch(`${API_BASE}/prediction/${symbol}?${query.toString()}`);
  return res.json();
}
