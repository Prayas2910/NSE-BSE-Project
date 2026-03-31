import { useEffect, useMemo, useState } from "react";
import { compare, getCompanies, getData, getMovers, getPrediction, getSummary } from "./api";
import StockChart from "./components/StockChart";

const DAY_FILTERS = [30, 90, 180];

function fmtNum(value, digits = 2) {
  return Number(value || 0).toFixed(digits);
}

export default function App() {
  const [companies, setCompanies] = useState([]);
  const [mode, setMode] = useState("single");
  const [days, setDays] = useState(30);
  const [symbol, setSymbol] = useState("INFY");
  const [symbol2, setSymbol2] = useState("TCS");
  const [rows, setRows] = useState([]);
  const [summary, setSummary] = useState(null);
  const [cmp, setCmp] = useState(null);
  const [movers, setMovers] = useState({ top_gainers: [], top_losers: [] });
  const [showPrediction, setShowPrediction] = useState(false);
  const [prediction, setPrediction] = useState([]);
  const [predictionLoading, setPredictionLoading] = useState(false);

  useEffect(() => {
    async function init() {
      const list = await getCompanies();
      setCompanies(list);
      if (list.length > 0) {
        setSymbol(list[0].symbol);
        setSymbol2(list[1]?.symbol || list[0].symbol);
      }
    }
    init();
  }, []);

  useEffect(() => {
    if (!symbol) return;
    async function fetchSingle() {
      const [d, s, m] = await Promise.all([getData(symbol, days), getSummary(symbol), getMovers(days)]);
      setRows(d);
      setSummary(s);
      setMovers(m);
    }
    if (mode === "single") fetchSingle();
  }, [symbol, days, mode]);

  useEffect(() => {
    if (!symbol || !symbol2) return;
    async function fetchCompare() {
      const result = await compare(symbol, symbol2, days);
      setCmp(result);
    }
    if (mode === "compare") fetchCompare();
  }, [symbol, symbol2, days, mode]);

  useEffect(() => {
    if (mode !== "single") {
      setShowPrediction(false);
      setPrediction([]);
      return;
    }
    if (!showPrediction) {
      setPrediction([]);
      return;
    }
    let cancelled = false;
    async function fetchPred() {
      setPredictionLoading(true);
      try {
        const res = await getPrediction(symbol, 7, 60);
        if (!cancelled) setPrediction(res?.predictions || []);
      } finally {
        if (!cancelled) setPredictionLoading(false);
      }
    }
    fetchPred();
    return () => {
      cancelled = true;
    };
  }, [symbol, showPrediction, mode]);

  const singleChart = useMemo(() => {
    const predLen = showPrediction ? prediction.length : 0;
    const predLabels = predLen ? prediction.map((p) => p.date) : [];
    const labels = [...rows.map((r) => r.date), ...predLabels];

    const nullPad = new Array(predLen).fill(null);
    const nullPadBefore = new Array(rows.length).fill(null);

    const closeData = [...rows.map((r) => r.close), ...nullPad];
    const ma7Data = [...rows.map((r) => r.ma7), ...nullPad];
    const high52Data = [...rows.map((r) => r.high52), ...nullPad];
    const low52Data = [...rows.map((r) => r.low52), ...nullPad];

    const predictionData = [
      ...nullPadBefore,
      ...(predLen ? prediction.map((p) => p.predicted_close) : [])
    ];

    const datasets = [
      {
        label: "Close",
        data: closeData,
        borderColor: "#2f80ed",
        tension: 0.25
      },
      {
        label: "7-day MA",
        data: ma7Data,
        borderColor: "#27ae60",
        tension: 0.25
      },
      {
        label: "52W High",
        data: high52Data,
        borderColor: "#9b51e0",
        borderDash: [6, 3],
        tension: 0.25
      },
      {
        label: "52W Low",
        data: low52Data,
        borderColor: "#eb5757",
        borderDash: [6, 3],
        tension: 0.25
      }
    ];

    if (showPrediction && predLen > 0) {
      datasets.push({
        label: "ML Prediction (Next 7 days)",
        data: predictionData,
        borderColor: "#f5c542",
        borderDash: [10, 5],
        tension: 0.25
      });
    }

    return { labels, datasets };
  }, [rows, showPrediction, prediction]);

  const compareChart = useMemo(() => {
    const series = cmp?.series || [];
    return {
      labels: series.map((r) => r.date),
      datasets: [
        {
          label: `${cmp?.symbol1 || "Stock 1"} (Normalized)`,
          data: series.map((r) => r.symbol1_normalized),
          borderColor: "#2f80ed",
          tension: 0.25
        },
        {
          label: `${cmp?.symbol2 || "Stock 2"} (Normalized)`,
          data: series.map((r) => r.symbol2_normalized),
          borderColor: "#f2994a",
          tension: 0.25
        }
      ]
    };
  }, [cmp]);

  const compareOptions = useMemo(() => {
    const opts = companies.filter((c) => c.symbol !== symbol);
    return opts.length > 0 ? opts : companies;
  }, [companies, symbol]);

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <h2>Top 10 Stocks</h2>
        <div className="control">
          <label>Mode</label>
          <select value={mode} onChange={(e) => setMode(e.target.value)}>
            <option value="single">Single Stock</option>
            <option value="compare">Compare Two Stocks</option>
          </select>
        </div>
        <div className="control">
          <label>Primary Symbol</label>
          <select value={symbol} onChange={(e) => setSymbol(e.target.value)}>
            {companies.map((c) => (
              <option key={c.symbol} value={c.symbol}>
                {c.symbol} - {c.name}
              </option>
            ))}
          </select>
        </div>
        {mode === "compare" && (
          <div className="control">
            <label>Compare With</label>
            <select value={symbol2} onChange={(e) => setSymbol2(e.target.value)}>
              {compareOptions.map((c) => (
                  <option key={c.symbol} value={c.symbol}>
                    {c.symbol} - {c.name}
                  </option>
              ))}
            </select>
          </div>
        )}
        <div className="control">
          <label>Range</label>
          <select value={days} onChange={(e) => setDays(Number(e.target.value))}>
            {DAY_FILTERS.map((d) => (
              <option key={d} value={d}>
                Last {d} days
              </option>
            ))}
          </select>
        </div>

        <div className="control">
          <label style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 10 }}>
            <span>Prediction</span>
            <input
              type="checkbox"
              checked={mode === "single" && showPrediction}
              onChange={(e) => setShowPrediction(e.target.checked)}
              disabled={mode !== "single"}
            />
          </label>
          {mode === "single" && showPrediction && (
            <p style={{ margin: "8px 0 0", color: "#94a3b8", fontSize: 12 }}>
              {predictionLoading ? "Generating forecast..." : "Next 7 business days"}
            </p>
          )}
        </div>
      </aside>

      <main className="main-panel">
        {mode === "single" ? (
          <>
            <div className="cards">
              <div className="card">
                <h4>52W High</h4>
                <p>{fmtNum(summary?.high_52_week)}</p>
              </div>
              <div className="card">
                <h4>52W Low</h4>
                <p>{fmtNum(summary?.low_52_week)}</p>
              </div>
              <div className="card">
                <h4>52W Position</h4>
                <div className="progress">
                  <div
                    className="progress-inner"
                    style={{ width: `${Math.round((summary?.position_52w || 0) * 100)}%` }}
                  />
                </div>
                <p style={{ marginTop: 8 }}>{fmtNum((summary?.position_52w || 0) * 100, 1)}%</p>
              </div>
              <div className="card">
                <h4>Trend Strength</h4>
                <p>{fmtNum((summary?.latest_trend_strength || 0) * 100, 2)}%</p>
              </div>
              <div className="card">
                <h4>Volatility Level</h4>
                <div className={`badge ${String(summary?.volatility_level || "Low").toLowerCase()}`}>
                  {summary?.volatility_level || "Low"}
                </div>
              </div>
              <div className="card">
                <h4>Avg Close</h4>
                <p>{fmtNum(summary?.average_close)}</p>
              </div>
              <div className="card">
                <h4>Sentiment Index</h4>
                <p>{fmtNum(summary?.latest_sentiment_index, 4)}</p>
              </div>
            </div>
            <StockChart
              labels={singleChart.labels}
              datasets={singleChart.datasets}
              title={`${symbol} Price, MA7 and 52W Bands`}
            />
          </>
        ) : (
          <>
            <div className="cards">
              <div className="card">
                <h4>Correlation</h4>
                <p>{fmtNum(cmp?.correlation, 4)}</p>
              </div>
              <div className="card">
                <h4>Beta ({cmp?.symbol1} vs {cmp?.symbol2})</h4>
                <p>{fmtNum(cmp?.beta_symbol1_vs_symbol2, 4)}</p>
              </div>
              <div className="card">
                <h4>Max Drawdown ({cmp?.symbol1})</h4>
                <p>{fmtNum((cmp?.max_drawdown_symbol1 || 0) * 100, 2)}%</p>
              </div>
              <div className="card">
                <h4>{cmp?.symbol1} Outperformed</h4>
                <p>{cmp?.outperformance_days_symbol1 || 0} days</p>
              </div>
            </div>
            <StockChart
              labels={compareChart.labels}
              datasets={compareChart.datasets}
              title={`${symbol} vs ${symbol2} (Normalized = 100)`}
            />
          </>
        )}

        <section className="movers">
          <h3>Top Movers ({days} days)</h3>
          <div className="mover-columns">
            <div>
              <h4>Top Gainers</h4>
              <ul>
                {movers.top_gainers.map((m) => (
                  <li key={m.symbol}>
                    {m.symbol}: {(m.performance * 100).toFixed(2)}%
                  </li>
                ))}
              </ul>
            </div>
            <div>
              <h4>Top Losers</h4>
              <ul>
                {movers.top_losers.map((m) => (
                  <li key={m.symbol}>
                    {m.symbol}: {(m.performance * 100).toFixed(2)}%
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}
