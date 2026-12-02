import { useEffect, useMemo, useState } from "react";
import {
  PackageCheck,
  ShoppingCart,
  TrendingUp,
  AlertTriangle,
  Download,
  Layers,
  Zap,
  MapPin,
} from "lucide-react";
import LiveMapAnalytics from "./components/LiveMapAnalytics";
import type {
  BatchPredictionResult,
  HealthResponse,
  MetadataResponse,
  PredictionResult,
} from "./types";

const DAYS = [
  { value: 0, label: "Monday" },
  { value: 1, label: "Tuesday" },
  { value: 2, label: "Wednesday" },
  { value: 3, label: "Thursday" },
  { value: 4, label: "Friday" },
  { value: 5, label: "Saturday" },
  { value: 6, label: "Sunday" },
];

export default function App() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [meta, setMeta] = useState<MetadataResponse | null>(null);
  const [activeTab, setActiveTab] = useState<"map" | "single" | "batch">("map");
  const [error, setError] = useState<string | null>(null);

  // Single SKU form state
  const [storeId, setStoreId] = useState("BLR-KRM-01");
  const [skuId, setSkuId] = useState("SKU-101");
  const [currentStock, setCurrentStock] = useState(45);
  const [hourOfDay, setHourOfDay] = useState(19);
  const [dayOfWeek, setDayOfWeek] = useState(5);
  const [weather, setWeather] = useState("Rainy");
  const [event, setEvent] = useState("WeekendRush");
  const [discountPct, setDiscountPct] = useState(10);
  const [isPayday, setIsPayday] = useState(false);
  const [competitorOos, setCompetitorOos] = useState(false);

  const [singleResult, setSingleResult] = useState<PredictionResult | null>(null);
  const [singleLoading, setSingleLoading] = useState(false);

  // Batch planner state
  const [batchStoreId, setBatchStoreId] = useState("BLR-KRM-01");
  const [batchHour, setBatchHour] = useState(19);
  const [batchWeather, setBatchWeather] = useState("Rainy");
  const [batchEvent, setBatchEvent] = useState("MatchNight");
  const [batchDay, setBatchDay] = useState(5);
  const [batchDiscount, setBatchDiscount] = useState(10);
  const [batchFillRatio, setBatchFillRatio] = useState(0.5);
  const [categoryFilter, setCategoryFilter] = useState("All");
  const [batchResult, setBatchResult] = useState<BatchPredictionResult | null>(null);
  const [batchLoading, setBatchLoading] = useState(false);

  useEffect(() => {
    async function init() {
      try {
        const [hRes, mRes] = await Promise.all([
          fetch("/api/health"),
          fetch("/api/metadata"),
        ]);
        if (!hRes.ok || !mRes.ok) {
          throw new Error("Backend API returned an error");
        }
        const hData: HealthResponse = await hRes.json();
        const mData: MetadataResponse = await mRes.json();
        setHealth(hData);
        setMeta(mData);
        if (mData.skus.length > 0 && !mData.skus.some((s) => s.sku_id === skuId)) {
          setSkuId(mData.skus[0].sku_id);
        }
      } catch (err) {
        setError(
          err instanceof Error
            ? `Cannot reach FastAPI backend (${err.message}). Make sure uvicorn is running on port 8000.`
            : "Failed to connect to backend."
        );
      }
    }
    init();
  }, []);

  const selectedSku = useMemo(
    () => meta?.skus.find((s) => s.sku_id === skuId) ?? null,
    [meta, skuId]
  );

  const categories = useMemo(() => {
    if (!meta) return ["All"];
    return ["All", ...Array.from(new Set(meta.skus.map((s) => s.category)))];
  }, [meta]);

  async function runSinglePrediction(e?: React.FormEvent) {
    if (e) e.preventDefault();
    setSingleLoading(true);
    setError(null);
    try {
      const res = await fetch("/api/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          store_id: storeId,
          sku_id: skuId,
          current_stock: Number(currentStock),
          hour: Number(hourOfDay),
          day_of_week: Number(dayOfWeek),
          is_payday: isPayday,
          weather,
          event,
          discount_pct: Number(discountPct),
          competitor_oos: competitorOos,
        }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data: PredictionResult = await res.json();
      setSingleResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Prediction failed");
    } finally {
      setSingleLoading(false);
    }
  }

  async function runBatchPrediction(e?: React.FormEvent) {
    if (e) e.preventDefault();
    setBatchLoading(true);
    setError(null);
    try {
      const res = await fetch("/api/predict/batch", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          store_id: batchStoreId,
          hour: Number(batchHour),
          day_of_week: Number(batchDay),
          weather: batchWeather,
          event: batchEvent,
          discount_pct: Number(batchDiscount),
          stock_fill_ratio: Number(batchFillRatio),
        }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data: BatchPredictionResult = await res.json();
      setBatchResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Batch prediction failed");
    } finally {
      setBatchLoading(false);
    }
  }

  // Run initial prediction once metadata loads
  useEffect(() => {
    if (meta && !singleResult) {
      runSinglePrediction();
    }
    if (meta && !batchResult) {
      runBatchPrediction();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [meta]);

  function exportBatchCsv() {
    if (!batchResult) return;
    const headers = [
      "SKU ID",
      "SKU Name",
      "Category",
      "Current Stock",
      "Predicted Daily Demand",
      "Horizon Demand",
      "Safety Stock",
      "Recommended Buy Qty",
      "PO Cost (INR)",
      "Risk",
      "Action",
    ];
    const rows = batchResult.items.map((item) => [
      item.sku_id,
      `"${item.sku_name}"`,
      `"${item.category}"`,
      item.current_stock,
      item.predicted_daily_demand,
      item.horizon_demand,
      item.safety_stock,
      item.recommended_buy_qty,
      item.estimated_po_cost,
      item.stockout_risk,
      `"${item.action_label}"`,
    ]);
    const csv = [headers.join(","), ...rows.map((r) => r.join(","))].join("\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `blinkit_po_${batchResult.store_id}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  }

  const filteredBatchItems = useMemo(() => {
    if (!batchResult) return [];
    if (categoryFilter === "All") return batchResult.items;
    return batchResult.items.filter((i) => i.category === categoryFilter);
  }, [batchResult, categoryFilter]);

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <div className="brand-badge">blinkit OPS</div>
          <div className="brand-title">
            <h1>Dark Store Inventory Predictor</h1>
            <p>
              ML-driven demand forecasting &amp; purchase-order sizing for 10-minute
              dark stores
            </p>
          </div>
        </div>

        {health && (
          <div className="telemetry-pill">
            <div className="telemetry-item">
              <span>Model:</span>
              <strong>{health.model_name}</strong>
            </div>
            <div className="telemetry-item">
              <span>R²:</span>
              <strong>{health.metrics.r2}</strong>
            </div>
            <div className="telemetry-item">
              <span>MAE:</span>
              <strong>±{health.metrics.mae} units</strong>
            </div>
            <div className="telemetry-item">
              <span>RMSE:</span>
              <strong>{health.metrics.rmse}</strong>
            </div>
          </div>
        )}
      </header>

      {error && <div className="error-banner">{error}</div>}

      <div className="tabs">
        <button
          className={`tab-btn ${activeTab === "map" ? "active" : ""}`}
          onClick={() => setActiveTab("map")}
        >
          <MapPin size={16} />
          Live Demand Map &amp; Time Slider
        </button>
        <button
          className={`tab-btn ${activeTab === "single" ? "active" : ""}`}
          onClick={() => setActiveTab("single")}
        >
          <Zap size={16} />
          Single SKU Replenishment
        </button>
        <button
          className={`tab-btn ${activeTab === "batch" ? "active" : ""}`}
          onClick={() => setActiveTab("batch")}
        >
          <Layers size={16} />
          Dark Store Bulk PO Planner
        </button>
      </div>

      {activeTab === "map" && <LiveMapAnalytics meta={meta} />}

      {activeTab === "single" && (
        <div className="grid-2">
          <form className="card" onSubmit={runSinglePrediction}>
            <div className="card-header">
              <div className="card-title">
                <ShoppingCart size={18} color="#f8cb46" />
                Dark Store &amp; SKU Inputs
              </div>
            </div>

            <div className="form-grid">
              <div className="field full">
                <label>Dark Store</label>
                <select
                  value={storeId}
                  onChange={(e) => setStoreId(e.target.value)}
                >
                  {meta?.stores.map((s) => (
                    <option key={s.id} value={s.id}>
                      {s.name} ({s.city}) — {s.id}
                    </option>
                  ))}
                </select>
              </div>

              <div className="field full">
                <label>Product SKU</label>
                <select value={skuId} onChange={(e) => setSkuId(e.target.value)}>
                  {meta?.skus.map((sku) => (
                    <option key={sku.sku_id} value={sku.sku_id}>
                      {sku.name} [{sku.category}] — ₹{sku.unit_price}
                    </option>
                  ))}
                </select>
              </div>

              <div className="field">
                <label>Current Stock on Shelf (Units)</label>
                <input
                  type="number"
                  min={0}
                  max={5000}
                  value={currentStock}
                  onChange={(e) => setCurrentStock(Number(e.target.value))}
                />
              </div>

              <div className="field">
                <label>Day of Week</label>
                <select
                  value={dayOfWeek}
                  onChange={(e) => setDayOfWeek(Number(e.target.value))}
                >
                  {DAYS.map((d) => (
                    <option key={d.value} value={d.value}>
                      {d.label}
                    </option>
                  ))}
                </select>
              </div>

              <div className="field">
                <label>Weather Forecast</label>
                <select
                  value={weather}
                  onChange={(e) => setWeather(e.target.value)}
                >
                  {meta?.weather_conditions.map((w) => (
                    <option key={w} value={w}>
                      {w}
                    </option>
                  ))}
                </select>
              </div>

              <div className="field">
                <label>Demand Event</label>
                <select value={event} onChange={(e) => setEvent(e.target.value)}>
                  {meta?.festival_events.map((ev) => (
                    <option key={ev} value={ev}>
                      {ev}
                    </option>
                  ))}
                </select>
              </div>

              <div className="field full">
                <label>Hour of Day: {String(hourOfDay).padStart(2, "0")}:00</label>
                <input
                  type="range"
                  min={0}
                  max={23}
                  value={hourOfDay}
                  onChange={(e) => setHourOfDay(Number(e.target.value))}
                />
              </div>

              <div className="field full">
                <label>Promo Discount: {discountPct}%</label>
                <input
                  type="range"
                  min={0}
                  max={40}
                  step={5}
                  value={discountPct}
                  onChange={(e) => setDiscountPct(Number(e.target.value))}
                />
              </div>

              <div className="field full">
                <div className="toggle-row">
                  <label className="checkbox-pill">
                    <input
                      type="checkbox"
                      checked={isPayday}
                      onChange={(e) => setIsPayday(e.target.checked)}
                    />
                    Payday Window (1st–5th / 28th–31st)
                  </label>
                  <label className="checkbox-pill">
                    <input
                      type="checkbox"
                      checked={competitorOos}
                      onChange={(e) => setCompetitorOos(e.target.checked)}
                    />
                    Competitor Out-of-Stock
                  </label>
                </div>
              </div>
            </div>

            {selectedSku && (
              <p
                style={{
                  fontSize: "12px",
                  color: "var(--muted)",
                  marginTop: "14px",
                }}
              >
                SKU Metadata: Shelf Life{" "}
                <strong>{selectedSku.shelf_life_days}d</strong> • Lead Time{" "}
                <strong>{selectedSku.lead_time_days}d</strong> • Unit Cost{" "}
                <strong>₹{selectedSku.unit_cost}</strong> • MRP{" "}
                <strong>₹{selectedSku.unit_price}</strong>
              </p>
            )}

            <button
              type="submit"
              className="primary-btn"
              disabled={singleLoading}
            >
              <TrendingUp size={18} />
              {singleLoading
                ? "Running ML Model..."
                : "Predict Demand & Buy Quantity"}
            </button>
          </form>

          <div className="card">
            <div className="card-header">
              <div className="card-title">
                <PackageCheck size={18} color="#16a34a" />
                Purchase Order Recommendation
              </div>
              {singleResult && (
                <span className={`badge badge-${singleResult.stockout_risk}`}>
                  <AlertTriangle size={12} />
                  {singleResult.stockout_risk} RISK
                </span>
              )}
            </div>

            {singleResult ? (
              <>
                <div className="hero-buy-box">
                  <div>
                    <div
                      style={{
                        fontSize: "12px",
                        fontWeight: 700,
                        textTransform: "uppercase",
                        color: "var(--muted)",
                      }}
                    >
                      Recommended Qty to Buy
                    </div>
                    <div className="hero-buy-qty">
                      {singleResult.recommended_buy_qty} units
                    </div>
                    <div className="hero-buy-sub">
                      {singleResult.action_label} • Covers{" "}
                      {singleResult.effective_horizon_days} day(s)
                      {singleResult.perishability_capped &&
                        " (capped by shelf life)"}
                    </div>
                  </div>
                  <div style={{ textAlign: "right" }}>
                    <div style={{ fontSize: "12px", color: "var(--muted)" }}>
                      Est. PO Cost
                    </div>
                    <div style={{ fontSize: "22px", fontWeight: 800 }}>
                      ₹{singleResult.estimated_po_cost.toLocaleString("en-IN")}
                    </div>
                  </div>
                </div>

                <div className="kpi-grid">
                  <div className="kpi-box">
                    <div className="kpi-label">Hourly Sales @ {String(hourOfDay).padStart(2, "0")}:00</div>
                    <div className="kpi-value" style={{ color: "var(--blinkit-yellow)" }}>
                      {singleResult.predicted_hourly_demand} / hr
                    </div>
                  </div>
                  <div className="kpi-box">
                    <div className="kpi-label">Predicted Daily Sales</div>
                    <div className="kpi-value">
                      {singleResult.predicted_daily_demand} / day
                    </div>
                  </div>
                  <div className="kpi-box">
                    <div className="kpi-label">Horizon Demand</div>
                    <div className="kpi-value">
                      {singleResult.horizon_demand} units
                    </div>
                  </div>
                  <div className="kpi-box">
                    <div className="kpi-label">Safety Buffer</div>
                    <div className="kpi-value">
                      +{singleResult.safety_stock} units
                    </div>
                  </div>
                  <div className="kpi-box">
                    <div className="kpi-label">Current Stock</div>
                    <div className="kpi-value">
                      {singleResult.current_stock} units
                    </div>
                  </div>
                  <div className="kpi-box">
                    <div className="kpi-label">Projected Revenue</div>
                    <div className="kpi-value">
                      ₹{singleResult.projected_revenue.toLocaleString("en-IN")}
                    </div>
                  </div>
                  <div className="kpi-box">
                    <div className="kpi-label">Shelf Life / Lead</div>
                    <div className="kpi-value">
                      {singleResult.shelf_life_days}d /{" "}
                      {singleResult.lead_time_days}d
                    </div>
                  </div>
                </div>

                <div>
                  <div
                    style={{
                      fontSize: "12px",
                      fontWeight: 600,
                      color: "var(--muted)",
                      textTransform: "uppercase",
                    }}
                  >
                    Model Demand Drivers
                  </div>
                  <div className="drivers-list">
                    {singleResult.drivers.map((d) => (
                      <span key={d} className="driver-chip">
                        {d}
                      </span>
                    ))}
                  </div>
                </div>
              </>
            ) : (
              <p style={{ color: "var(--muted)" }}>
                Select parameters and click Predict to generate an inventory
                order.
              </p>
            )}
          </div>
        </div>
      )}

      {activeTab === "batch" && (
        <div className="card">
          <div className="card-header" style={{ flexWrap: "wrap", gap: "12px" }}>
            <div className="card-title">
              <Layers size={18} color="#f8cb46" />
              Dark Store Full-Catalog Purchase Order Planner
            </div>
            {batchResult && (
              <button className="secondary-btn" onClick={exportBatchCsv}>
                <Download size={15} />
                Export PO CSV
              </button>
            )}
          </div>

          <form
            onSubmit={runBatchPrediction}
            className="form-grid"
            style={{
              gridTemplateColumns: "repeat(auto-fit, minmax(170px, 1fr))",
              marginBottom: "16px",
            }}
          >
            <div className="field">
              <label>Dark Store</label>
              <select
                value={batchStoreId}
                onChange={(e) => setBatchStoreId(e.target.value)}
              >
                {meta?.stores.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.name} ({s.city})
                  </option>
                ))}
              </select>
            </div>

            <div className="field">
              <label>Hour ({String(batchHour).padStart(2, "0")}:00)</label>
              <input
                type="range"
                min={0}
                max={23}
                value={batchHour}
                onChange={(e) => setBatchHour(Number(e.target.value))}
              />
            </div>

            <div className="field">
              <label>Day</label>
              <select
                value={batchDay}
                onChange={(e) => setBatchDay(Number(e.target.value))}
              >
                {DAYS.map((d) => (
                  <option key={d.value} value={d.value}>
                    {d.label}
                  </option>
                ))}
              </select>
            </div>

            <div className="field">
              <label>Weather</label>
              <select
                value={batchWeather}
                onChange={(e) => setBatchWeather(e.target.value)}
              >
                {meta?.weather_conditions.map((w) => (
                  <option key={w} value={w}>
                    {w}
                  </option>
                ))}
              </select>
            </div>

            <div className="field">
              <label>Event</label>
              <select
                value={batchEvent}
                onChange={(e) => setBatchEvent(e.target.value)}
              >
                {meta?.festival_events.map((ev) => (
                  <option key={ev} value={ev}>
                    {ev}
                  </option>
                ))}
              </select>
            </div>

            <div className="field">
              <label>Promo Discount %</label>
              <input
                type="number"
                min={0}
                max={40}
                step={5}
                value={batchDiscount}
                onChange={(e) => setBatchDiscount(Number(e.target.value))}
              />
            </div>

            <div className="field">
              <label>Opening Stock Ratio ({Math.round(batchFillRatio * 100)}%)</label>
              <input
                type="range"
                min={0.1}
                max={1.5}
                step={0.1}
                value={batchFillRatio}
                onChange={(e) => setBatchFillRatio(Number(e.target.value))}
              />
            </div>

            <div className="field" style={{ justifyContent: "flex-end" }}>
              <button
                type="submit"
                className="primary-btn"
                style={{ marginTop: 0 }}
                disabled={batchLoading}
              >
                {batchLoading ? "Generating..." : "Generate Store PO"}
              </button>
            </div>
          </form>

          {batchResult && (
            <>
              <div className="summary-bar">
                <div className="kpi-box">
                  <div className="kpi-label">Total Units to Buy</div>
                  <div className="kpi-value" style={{ color: "var(--blinkit-yellow)" }}>
                    {batchResult.total_units_to_buy.toLocaleString("en-IN")}
                  </div>
                </div>
                <div className="kpi-box">
                  <div className="kpi-label">Urgent / Critical SKUs</div>
                  <div className="kpi-value" style={{ color: "#fca5a5" }}>
                    {batchResult.urgent_skus} / {batchResult.total_skus}
                  </div>
                </div>
                <div className="kpi-box">
                  <div className="kpi-label">Total PO Budget</div>
                  <div className="kpi-value">
                    ₹{batchResult.total_po_cost.toLocaleString("en-IN")}
                  </div>
                </div>
                <div className="kpi-box">
                  <div className="kpi-label">Projected Revenue</div>
                  <div className="kpi-value" style={{ color: "#86efac" }}>
                    ₹{batchResult.total_projected_revenue.toLocaleString("en-IN")}
                  </div>
                </div>
              </div>

              <div
                style={{
                  display: "flex",
                  gap: "8px",
                  flexWrap: "wrap",
                  marginBottom: "14px",
                }}
              >
                {categories.map((cat) => (
                  <button
                    key={cat}
                    className={`secondary-btn`}
                    style={{
                      borderColor:
                        categoryFilter === cat
                          ? "var(--blinkit-yellow)"
                          : "var(--border)",
                      color:
                        categoryFilter === cat
                          ? "var(--blinkit-yellow)"
                          : "var(--muted)",
                    }}
                    onClick={() => setCategoryFilter(cat)}
                  >
                    {cat}
                  </button>
                ))}
              </div>

              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>SKU</th>
                      <th>Category</th>
                      <th>On Hand</th>
                      <th>Hourly @ {String(batchHour).padStart(2, "0")}:00</th>
                      <th>Daily Demand</th>
                      <th>Buy Qty</th>
                      <th>PO Cost</th>
                      <th>Risk</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredBatchItems.map((item) => (
                      <tr key={item.sku_id}>
                        <td>
                          <strong>{item.sku_name}</strong>
                          <div style={{ fontSize: "11px", color: "var(--muted)" }}>
                            {item.sku_id} • Shelf {item.shelf_life_days}d
                          </div>
                        </td>
                        <td>{item.category}</td>
                        <td>{item.current_stock}</td>
                        <td style={{ color: "var(--blinkit-yellow)", fontWeight: 700 }}>
                          {item.predicted_hourly_demand}/hr
                        </td>
                        <td>{item.predicted_daily_demand}/day</td>
                        <td>
                          <strong style={{ color: "var(--blinkit-yellow)", fontSize: "15px" }}>
                            {item.recommended_buy_qty}
                          </strong>
                        </td>
                        <td>₹{item.estimated_po_cost.toLocaleString("en-IN")}</td>
                        <td>
                          <span className={`badge badge-${item.stockout_risk}`}>
                            {item.stockout_risk}
                          </span>
                        </td>
                        <td>{item.action_label}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}
        </div>
      )}
    </div>
  );
}
