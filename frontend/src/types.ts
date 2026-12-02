export interface Store {
  id: string;
  name: string;
  city: string;
  lat: number;
  lng: number;
  demand_multiplier: number;
}

export interface SKU {
  sku_id: string;
  name: string;
  category: string;
  unit_price: number;
  unit_cost: number;
  shelf_life_days: number;
  lead_time_days: number;
  base_daily_demand: number;
  emoji?: string;
}

export interface MetadataResponse {
  stores: Store[];
  skus: SKU[];
  weather_conditions: string[];
  festival_events: string[];
}

export interface HealthResponse {
  status: string;
  model_loaded: boolean;
  model_name: string;
  trained_at: string;
  metrics: {
    mae: number;
    rmse: number;
    r2: number;
    mape_pct: number;
    train_rows: number;
    test_rows: number;
    total_rows: number;
  };
}

export interface PredictionResult {
  store_id: string;
  store_name: string;
  city: string;
  sku_id: string;
  sku_name: string;
  category: string;
  unit_price: number;
  unit_cost: number;
  shelf_life_days: number;
  lead_time_days: number;
  effective_horizon_days: number;
  predicted_hourly_demand: number;
  predicted_daily_demand: number;
  horizon_demand: number;
  safety_stock: number;
  current_stock: number;
  recommended_buy_qty: number;
  estimated_po_cost: number;
  projected_revenue: number;
  stockout_risk: "CRITICAL" | "HIGH" | "MODERATE" | "LOW";
  action_label: string;
  perishability_capped: boolean;
  drivers: string[];
}

export interface BatchPredictionResult {
  store_id: string;
  store_name: string;
  city: string;
  total_skus: number;
  urgent_skus: number;
  total_units_to_buy: number;
  total_po_cost: number;
  total_projected_revenue: number;
  items: PredictionResponse[];
}

export type PredictionResponse = PredictionResult;

export interface TopProductInfo {
  sku_id: string;
  name: string;
  category: string;
  emoji: string;
  predicted_demand: number;
  stock_available: number;
}

export interface LocalityDemandPoint {
  store_id: string;
  name: string;
  city: string;
  lat: number;
  lng: number;
  total_demand: number;
  top_products: TopProductInfo[];
  category_breakdown: Record<string, number>;
}

export interface HourlyCurvePoint {
  hour: number;
  label: string;
  total_orders: number;
  dairy_produce: number;
  snacks_instant: number;
  staples_care: number;
}

export interface CategoryTotal {
  category: string;
  demand: number;
}

export interface HourlyMapResponse {
  selected_hour: number;
  total_network_demand: number;
  localities: LocalityDemandPoint[];
  top_skus_overall: TopProductInfo[];
  category_totals: CategoryTotal[];
  hourly_curve: HourlyCurvePoint[];
}
