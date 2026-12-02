import { useEffect, useState } from "react";
import {
  MapContainer,
  TileLayer,
  CircleMarker,
  Popup,
  Tooltip,
  useMap,
} from "react-leaflet";
import {
  AreaChart,
  Area,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip as RechartsTooltip,
  ResponsiveContainer,
  ReferenceLine,
  Legend,
} from "recharts";
import { Clock, MapPin, Play, Pause, Flame } from "lucide-react";
import type { HourlyMapResponse, MetadataResponse } from "../types";

interface Props {
  meta: MetadataResponse | null;
}

const CITY_VIEWS: Record<string, { center: [number, number]; zoom: number }> = {
  "All India": { center: [21.0, 77.5], zoom: 5 },
  Bengaluru: { center: [12.95, 77.67], zoom: 12 },
  Mumbai: { center: [19.1, 72.83], zoom: 12 },
  "Delhi NCR": { center: [28.51, 77.15], zoom: 11 },
  Hyderabad: { center: [17.4326, 78.4071], zoom: 13 },
};

function MapFlyController({ center, zoom }: { center: [number, number]; zoom: number }) {
  const map = useMap();
  useEffect(() => {
    map.flyTo(center, zoom, { duration: 0.8 });
  }, [map, center, zoom]);
  return null;
}

function formatHourLabel(h: number): string {
  const period = h >= 12 ? "PM" : "AM";
  const hr12 = h % 12 === 0 ? 12 : h % 12;
  return `${hr12}:00 ${period} (${String(h).padStart(2, "0")}:00)`;
}

function getTimePhase(h: number): string {
  if (h >= 6 && h <= 10) return "Morning Breakfast & Produce Rush";
  if (h >= 11 && h <= 15) return "Midday Steady Orders";
  if (h >= 16 && h <= 21) return "Evening Peak Dark-Store Surge";
  if (h >= 22 || h <= 2) return "Late-Night Cravings & Instant Food";
  return "Quiet Pre-Dawn Hours";
}

export default function LiveMapAnalytics({ meta: _meta }: Props) {
  const [hour, setHour] = useState<number>(22);
  const [isPlaying, setIsPlaying] = useState<boolean>(false);
  const [dayOfWeek, setDayOfWeek] = useState<number>(5);
  const [cityView, setCityView] = useState<string>("Bengaluru");
  const [data, setData] = useState<HourlyMapResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [mapConfig, setMapConfig] = useState<{
    provider: string;
    google_maps_api_key: string;
  }>({ provider: "carto_osm", google_maps_api_key: "" });

  useEffect(() => {
    fetch("/api/config/map")
      .then((r) => (r.ok ? r.json() : null))
      .then((cfg) => {
        if (cfg) setMapConfig(cfg);
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (!isPlaying) return;
    const timer = setInterval(() => {
      setHour((prev) => (prev + 1) % 24);
    }, 1100);
    return () => clearInterval(timer);
  }, [isPlaying]);

  useEffect(() => {
    let cancelled = false;
    async function fetchMapData() {
      setLoading(true);
      try {
        const params = new URLSearchParams({
          hour: String(hour),
          day_of_week: String(dayOfWeek),
          weather: "Clear",
          event: "None",
          discount_pct: "0",
        });
        const res = await fetch(`/api/analytics/hourly-map?${params.toString()}`);
        if (!res.ok) return;
        const json: HourlyMapResponse = await res.json();
        if (!cancelled) {
          setData(json);
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    fetchMapData();
    return () => {
      cancelled = true;
    };
  }, [hour, dayOfWeek]);

  const view = CITY_VIEWS[cityView] ?? CITY_VIEWS["All India"];

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
      {/* Compact Single-Row Time Slider & Controls */}
      <div className="card" style={{ padding: "12px 16px" }}>
        <div
          style={{
            display: "flex",
            flexWrap: "wrap",
            justifyContent: "space-between",
            alignItems: "center",
            gap: "10px",
            marginBottom: "8px",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: "10px", flexWrap: "wrap" }}>
            <Clock size={17} color="#f8cb46" />
            <strong style={{ fontSize: "14px" }}>
              {formatHourLabel(hour)}
            </strong>
            <span style={{ fontSize: "12px", color: "var(--muted)" }}>
              • {getTimePhase(hour)} •{" "}
              <strong style={{ color: "var(--blinkit-yellow)" }}>
                {data ? `${data.total_network_demand.toLocaleString("en-IN")} u/hr` : "..."}
              </strong>
              {loading && " (updating)"}
            </span>
          </div>

          <div style={{ display: "flex", gap: "6px", flexWrap: "wrap", alignItems: "center" }}>
            <button
              type="button"
              className="secondary-btn"
              style={{ padding: "5px 10px", fontSize: "12px", borderColor: isPlaying ? "var(--blinkit-yellow)" : undefined, color: isPlaying ? "var(--blinkit-yellow)" : undefined }}
              onClick={() => setIsPlaying((p) => !p)}
            >
              {isPlaying ? <Pause size={13} /> : <Play size={13} />}
              {isPlaying ? "Pause" : "Play 24h"}
            </button>
            {[
              { label: "3 AM", h: 3 },
              { label: "8 AM", h: 8 },
              { label: "1 PM", h: 13 },
              { label: "7 PM", h: 19 },
              { label: "11 PM", h: 23 },
            ].map((preset) => (
              <button
                key={preset.h}
                type="button"
                className="secondary-btn"
                onClick={() => {
                  setIsPlaying(false);
                  setHour(preset.h);
                }}
                style={{
                  padding: "5px 9px",
                  fontSize: "12px",
                  borderColor: hour === preset.h ? "var(--blinkit-yellow)" : undefined,
                  color: hour === preset.h ? "var(--blinkit-yellow)" : undefined,
                }}
              >
                {preset.label}
              </button>
            ))}
          </div>
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: "12px", flexWrap: "wrap" }}>
          <div style={{ display: "flex", alignItems: "center", gap: "8px", flex: "1.4 1 260px" }}>
            <span style={{ fontSize: "11px", color: "var(--muted)" }}>00:00</span>
            <input
              type="range"
              min={0}
              max={23}
              value={hour}
              onChange={(e) => {
                setIsPlaying(false);
                setHour(Number(e.target.value));
              }}
              style={{ flex: 1, accentColor: "#f8cb46", cursor: "pointer" }}
            />
            <span style={{ fontSize: "11px", color: "var(--muted)" }}>23:00</span>
          </div>

          <div style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
            <select
              value={cityView}
              onChange={(e) => setCityView(e.target.value)}
              style={{ background: "var(--surface-2)", border: "1px solid var(--border)", color: "var(--text)", padding: "5px 8px", borderRadius: "8px", fontSize: "12px" }}
            >
              {Object.keys(CITY_VIEWS).map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
            <select
              value={dayOfWeek}
              onChange={(e) => setDayOfWeek(Number(e.target.value))}
              style={{ background: "var(--surface-2)", border: "1px solid var(--border)", color: "var(--text)", padding: "5px 8px", borderRadius: "8px", fontSize: "12px" }}
            >
              <option value={2}>Weekday</option>
              <option value={5}>Saturday</option>
              <option value={6}>Sunday</option>
            </select>
          </div>
        </div>
      </div>

      {/* Single-View Cockpit Grid: Left = Big Map, Right = All 3 Live Charts/Lists */}
      <div className="cockpit-grid">
        {/* Left: Interactive Map with Permanent Top-Product Labels */}
        <div className="card" style={{ padding: "12px", display: "flex", flexDirection: "column" }}>
          <div className="card-header" style={{ marginBottom: "8px" }}>
            <div className="card-title" style={{ fontSize: "14px" }}>
              <MapPin size={16} color="#f8cb46" />
              Dark Store Locality Demand ({cityView})
            </div>
            <div style={{ display: "flex", gap: "8px", fontSize: "11px", color: "var(--muted)" }}>
              <span>🔵 Quiet</span>
              <span>🟢 Moderate</span>
              <span>🟡 High</span>
              <span>🔴 Surge</span>
            </div>
          </div>

          <div
            style={{
              flex: 1,
              minHeight: "520px",
              width: "100%",
              borderRadius: "12px",
              overflow: "hidden",
              border: "1px solid var(--border)",
            }}
          >
            <MapContainer
              center={view.center}
              zoom={view.zoom}
              style={{ height: "100%", width: "100%", background: "#0b0e14" }}
            >
              <MapFlyController center={view.center} zoom={view.zoom} />
              {mapConfig.provider === "google" && mapConfig.google_maps_api_key ? (
                <TileLayer
                  attribution="&copy; Google Maps"
                  url={`https://mt1.google.com/vt/lyrs=m&x={x}&y={y}&z={z}&key=${mapConfig.google_maps_api_key}`}
                />
              ) : (
                <TileLayer
                  attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
                  url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
                />
              )}
              {data?.localities.map((loc) => {
                // Normalize against fixed 1150 u/hr peak so circles visibly shrink at night/dawn and expand at peak!
                const ratio = Math.min(1, loc.total_demand / 1150);
                const radius = 8 + ratio * 34;
                const color =
                  ratio > 0.72
                    ? "#ef4444"
                    : ratio > 0.48
                      ? "#f8cb46"
                      : ratio > 0.25
                        ? "#16a34a"
                        : "#38bdf8";
                const top1 = loc.top_products[0];

                return (
                  <CircleMarker
                    key={loc.store_id}
                    center={[loc.lat, loc.lng]}
                    radius={radius}
                    pathOptions={{
                      color,
                      fillColor: color,
                      fillOpacity: 0.42,
                      weight: 2.5,
                    }}
                  >
                    <Tooltip
                      permanent
                      direction="bottom"
                      offset={[0, 8]}
                      className="locality-map-label"
                    >
                      <div>
                        <strong>{loc.name.split(" ")[0]}</strong> •{" "}
                        <span style={{ color: "#f8cb46", fontWeight: 700 }}>
                          {loc.total_demand}/hr
                        </span>
                      </div>
                      {top1 && (
                        <div style={{ color: "#cbd5e1", fontSize: "10px" }}>
                          {top1.emoji} {top1.name} ({top1.predicted_demand})
                        </div>
                      )}
                    </Tooltip>
                    <Popup>
                      <div style={{ minWidth: "225px", color: "#111" }}>
                        <div style={{ fontWeight: 800, fontSize: "14px" }}>{loc.name}</div>
                        <div style={{ fontSize: "12px", color: "#555", marginBottom: "6px" }}>
                          {loc.city} • <strong>{loc.total_demand} units/hr</strong> at{" "}
                          {String(hour).padStart(2, "0")}:00
                        </div>
                        <div
                          style={{
                            fontSize: "11px",
                            fontWeight: 700,
                            textTransform: "uppercase",
                            color: "#0c831f",
                            marginBottom: "4px",
                          }}
                        >
                          Highest-Selling Products &amp; Stock:
                        </div>
                        <ul style={{ paddingLeft: "14px", margin: 0, fontSize: "12px" }}>
                          {loc.top_products.map((p) => (
                            <li key={p.sku_id} style={{ marginBottom: "3px" }}>
                              {p.emoji} <strong>{p.name}</strong>: {p.predicted_demand}/hr{" "}
                              <span style={{ color: "#555" }}>(Stock: {p.stock_available})</span>
                            </li>
                          ))}
                        </ul>
                      </div>
                    </Popup>
                  </CircleMarker>
                );
              })}
            </MapContainer>
          </div>
        </div>

        {/* Right: All 3 Live-Updating Views Stacked Without Scrolling */}
        <div className="cockpit-right">
          {/* 1. Top High-Demand Products with Icons & Stock Available */}
          <div className="card" style={{ padding: "12px 14px" }}>
            <div className="card-header" style={{ marginBottom: "8px" }}>
              <div className="card-title" style={{ fontSize: "13px" }}>
                <Flame size={15} color="#ef4444" />
                Top Products &amp; Available Stock @ {String(hour).padStart(2, "0")}:00
              </div>
            </div>
            <div className="product-list-compact">
              {(data?.top_skus_overall.slice(0, 6) ?? []).map((item) => (
                <div key={item.sku_id} className="product-pill">
                  <div className="product-emoji">{item.emoji}</div>
                  <div style={{ minWidth: 0, flex: 1 }}>
                    <div
                      style={{
                        fontSize: "12px",
                        fontWeight: 700,
                        whiteSpace: "nowrap",
                        overflow: "hidden",
                        textOverflow: "ellipsis",
                      }}
                    >
                      {item.name}
                    </div>
                    <div style={{ fontSize: "11px", color: "var(--muted)" }}>
                      <strong style={{ color: "var(--blinkit-yellow)" }}>
                        {item.predicted_demand} u/hr
                      </strong>{" "}
                      • Stock: {item.stock_available}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* 2. 24-Hour Order Curve */}
          <div className="card" style={{ padding: "12px 14px" }}>
            <div className="card-header" style={{ marginBottom: "4px" }}>
              <div className="card-title" style={{ fontSize: "13px" }}>
                24-Hour Order Curve (Time-of-Day Shifts)
              </div>
            </div>
            <div style={{ height: "160px", width: "100%" }}>
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={data?.hourly_curve ?? []} margin={{ top: 6, right: 10, left: -15, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#2a3140" />
                  <XAxis dataKey="label" stroke="#98a2b3" fontSize={10} interval={3} />
                  <YAxis stroke="#98a2b3" fontSize={10} />
                  <RechartsTooltip
                    contentStyle={{
                      backgroundColor: "#171a21",
                      border: "1px solid #2a3140",
                      borderRadius: "8px",
                      color: "#fff",
                      fontSize: "12px",
                    }}
                  />
                  <Legend wrapperStyle={{ fontSize: "10px" }} />
                  <ReferenceLine
                    x={`${String(hour).padStart(2, "0")}:00`}
                    stroke="#ef4444"
                    strokeWidth={2}
                    strokeDasharray="3 3"
                  />
                  <Area type="monotone" dataKey="dairy_produce" name="Dairy & Produce" stackId="1" stroke="#16a34a" fill="#16a34a" fillOpacity={0.35} />
                  <Area type="monotone" dataKey="snacks_instant" name="Snacks & Instant" stackId="1" stroke="#f8cb46" fill="#f8cb46" fillOpacity={0.45} />
                  <Area type="monotone" dataKey="staples_care" name="Staples & Care" stackId="1" stroke="#38bdf8" fill="#38bdf8" fillOpacity={0.3} />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* 3. Categorical Demand Mix */}
          <div className="card" style={{ padding: "12px 14px" }}>
            <div className="card-header" style={{ marginBottom: "4px" }}>
              <div className="card-title" style={{ fontSize: "13px" }}>
                Categorical Demand @ {String(hour).padStart(2, "0")}:00
              </div>
            </div>
            <div style={{ height: "155px", width: "100%" }}>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data?.category_totals ?? []} margin={{ top: 6, right: 10, left: -15, bottom: 16 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#2a3140" />
                  <XAxis
                    dataKey="category"
                    stroke="#98a2b3"
                    fontSize={10}
                    interval={0}
                    angle={-10}
                    textAnchor="end"
                  />
                  <YAxis stroke="#98a2b3" fontSize={10} />
                  <RechartsTooltip
                    contentStyle={{
                      backgroundColor: "#171a21",
                      border: "1px solid #2a3140",
                      borderRadius: "8px",
                      color: "#fff",
                      fontSize: "12px",
                    }}
                  />
                  <Bar dataKey="demand" name="Units / Hr" fill="#16a34a" radius={[5, 5, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
