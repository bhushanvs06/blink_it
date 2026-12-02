"""FastAPI server for Blinkit-style dark store inventory prediction & hourly map analytics."""

import math
import os
from pathlib import Path
import pickle
from typing import Any, Dict, List

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import numpy as np
import pandas as pd

from app.schemas import (
    BatchPredictionRequest,
    BatchPredictionResponse,
    CategoryTotal,
    HourlyCurvePoint,
    HourlyMapResponse,
    LocalityDemandPoint,
    PredictionRequest,
    PredictionResponse,
    TopProductInfo,
)

ARTIFACT_PATH = Path(__file__).resolve().parent.parent / "artifacts" / "inventory_model.pkl"
ENV_PATH = Path(__file__).resolve().parent.parent / ".env"


def _load_env_file() -> None:
    """Load key=value pairs from backend/.env into os.environ if present."""
    if not ENV_PATH.exists():
        return
    for raw_line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value

app = FastAPI(
    title="Blinkit Dark Store Inventory Predictor API",
    description="ML-powered quick-commerce demand forecasting, hourly locality map, and PO optimization.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_BUNDLE: Dict[str, Any] = {}
STORES_BY_ID: Dict[str, Dict[str, Any]] = {}
SKUS_BY_ID: Dict[str, Dict[str, Any]] = {}


def load_model_bundle() -> None:
    if not ARTIFACT_PATH.exists():
        raise FileNotFoundError(
            f"Model pickle not found at {ARTIFACT_PATH}. Execute ml/blinkit_inventory_pipeline.ipynb first."
        )
    with open(ARTIFACT_PATH, "rb") as f:
        bundle = pickle.load(f)

    MODEL_BUNDLE.clear()
    MODEL_BUNDLE.update(bundle)

    STORES_BY_ID.clear()
    for s in bundle["stores"]:
        STORES_BY_ID[s["id"]] = s

    SKUS_BY_ID.clear()
    for sku in bundle["skus"]:
        SKUS_BY_ID[sku["sku_id"]] = sku


@app.on_event("startup")
def startup_event() -> None:
    _load_env_file()
    load_model_bundle()


def _build_feature_row(
    store: Dict[str, Any],
    sku: Dict[str, Any],
    hour: int,
    day_of_week: int,
    is_payday: bool,
    weather: str,
    event: str,
    discount_pct: float,
    competitor_oos: bool,
    rolling_7d_avg: float | None = None,
    rolling_14d_avg: float | None = None,
) -> Dict[str, Any]:
    price = float(sku["unit_price"])
    cost = float(sku["unit_cost"])
    margin = round(((price - cost) / max(price, 1.0)) * 100.0, 2)
    return {
        "mapped_store_id": store["id"],
        "city": store["city"],
        "category": sku["category"],
        "hour": hour,
        "day_of_week": day_of_week,
        "is_weekend": 1 if day_of_week >= 5 else 0,
        "avg_price": price,
        "avg_mrp": round(price * 1.12, 2),
        "avg_margin": margin,
        "avg_shelf_life": float(sku["shelf_life_days"]),
        "avg_min_stock": 15.0,
        "avg_max_stock": 85.0,
        "avg_stock_received": float(sku.get("base_daily_demand", 30)) / 10.0,
    }


def _build_drivers(req: PredictionRequest, sku: Dict[str, Any]) -> List[str]:
    drivers: List[str] = []
    if req.hour >= 22 or req.hour <= 2:
        drivers.append("Late-night craving & instant-food window")
    elif 6 <= req.hour <= 10:
        drivers.append("Morning breakfast & dairy rush")
    elif 16 <= req.hour <= 21:
        drivers.append("Evening peak dark-store rush")
    if req.day_of_week >= 5:
        drivers.append("Weekend demand surge")
    if req.is_payday:
        drivers.append("Payday window boost")
    if req.weather == "Rainy":
        drivers.append("Rainy weather delivery spike")
    elif req.weather == "Heatwave":
        drivers.append("Heatwave beverage/dairy lift")
    if req.event != "None":
        drivers.append(f"{req.event} event multiplier")
    if req.discount_pct >= 10:
        drivers.append(f"{int(req.discount_pct)}% promotional discount")
    if req.competitor_oos:
        drivers.append("Competitor stockout spillover")
    if sku["shelf_life_days"] <= 3:
        drivers.append(f"Short {sku['shelf_life_days']}d shelf-life cap applied")
    if not drivers:
        drivers.append("Baseline steady dark-store velocity")
    return drivers


def _predict_single(req: PredictionRequest) -> PredictionResponse:
    if req.store_id not in STORES_BY_ID:
        raise HTTPException(status_code=404, detail=f"Unknown store_id: {req.store_id}")
    if req.sku_id not in SKUS_BY_ID:
        raise HTTPException(status_code=404, detail=f"Unknown sku_id: {req.sku_id}")

    store = STORES_BY_ID[req.store_id]
    sku = SKUS_BY_ID[req.sku_id]
    pipeline = MODEL_BUNDLE["pipeline"]

    # Predict selected hour + all 24 hours in one vectorized batch to get exact daily demand
    rows = [
        _build_feature_row(
            store=store,
            sku=sku,
            hour=h,
            day_of_week=req.day_of_week,
            is_payday=req.is_payday,
            weather=req.weather,
            event=req.event,
            discount_pct=req.discount_pct,
            competitor_oos=req.competitor_oos,
            rolling_7d_avg=req.rolling_7d_avg,
            rolling_14d_avg=req.rolling_14d_avg,
        )
        for h in range(24)
    ]
    preds = np.maximum(0.0, pipeline.predict(pd.DataFrame(rows)))
    hourly_demand = max(1, int(round(float(preds[req.hour]))))
    daily_demand = max(1, int(round(float(preds.sum()))))

    requested_horizon = req.horizon_days if req.horizon_days is not None else (sku["lead_time_days"] + 1)
    effective_horizon = min(requested_horizon, max(1, sku["shelf_life_days"]))
    horizon_demand = daily_demand * effective_horizon

    safety_factor = 0.25 if (req.event != "None" or req.weather in ("Rainy", "Heatwave")) else 0.15
    safety_stock = max(2, int(math.ceil(daily_demand * safety_factor)))

    needed_qty = max(0, horizon_demand + safety_stock - req.current_stock)
    max_sellable_before_expiry = max(0, (daily_demand * sku["shelf_life_days"]) - req.current_stock)
    perishability_capped = needed_qty > max_sellable_before_expiry
    recommended_buy_qty = min(needed_qty, max_sellable_before_expiry)

    estimated_po_cost = round(recommended_buy_qty * sku["unit_cost"], 2)
    projected_revenue = round(min(req.current_stock + recommended_buy_qty, horizon_demand) * sku["unit_price"], 2)

    if req.current_stock < daily_demand * 0.5:
        stockout_risk = "CRITICAL"
        action_label = "Urgent Restock"
    elif req.current_stock < daily_demand:
        stockout_risk = "HIGH"
        action_label = "Restock Today"
    elif recommended_buy_qty > 0:
        stockout_risk = "MODERATE"
        action_label = "Routine Replenishment"
    else:
        stockout_risk = "LOW"
        action_label = "Hold Order (Sufficient Stock)"

    return PredictionResponse(
        store_id=store["id"],
        store_name=store["name"],
        city=store["city"],
        sku_id=sku["sku_id"],
        sku_name=sku["name"],
        category=sku["category"],
        unit_price=sku["unit_price"],
        unit_cost=sku["unit_cost"],
        shelf_life_days=sku["shelf_life_days"],
        lead_time_days=sku["lead_time_days"],
        effective_horizon_days=effective_horizon,
        predicted_hourly_demand=hourly_demand,
        predicted_daily_demand=daily_demand,
        horizon_demand=horizon_demand,
        safety_stock=safety_stock,
        current_stock=req.current_stock,
        recommended_buy_qty=recommended_buy_qty,
        estimated_po_cost=estimated_po_cost,
        projected_revenue=projected_revenue,
        stockout_risk=stockout_risk,
        action_label=action_label,
        perishability_capped=perishability_capped,
        drivers=_build_drivers(req, sku),
    )


@app.get("/api/health")
def health() -> Dict[str, Any]:
    return {
        "status": "ok",
        "model_loaded": bool(MODEL_BUNDLE),
        "model_name": MODEL_BUNDLE.get("model_name"),
        "trained_at": MODEL_BUNDLE.get("trained_at"),
        "metrics": MODEL_BUNDLE.get("metrics", {}),
        "artifact_path": str(ARTIFACT_PATH),
    }


@app.get("/api/metadata")
def metadata() -> Dict[str, Any]:
    return {
        "stores": MODEL_BUNDLE.get("stores", []),
        "skus": MODEL_BUNDLE.get("skus", []),
        "weather_conditions": MODEL_BUNDLE.get("weather_conditions", []),
        "festival_events": MODEL_BUNDLE.get("festival_events", []),
    }


@app.get("/api/config/map")
def map_config() -> Dict[str, Any]:
    api_key = os.environ.get("GOOGLE_MAPS_API_KEY", "").strip()
    provider = os.environ.get("MAP_PROVIDER", "auto").strip().lower()
    use_google = bool(api_key) and provider in ("auto", "google")
    return {
        "provider": "google" if use_google else "carto_osm",
        "google_maps_api_key": api_key if use_google else "",
        "requires_api_key": False,
    }


@app.post("/api/predict", response_model=PredictionResponse)
def predict(req: PredictionRequest) -> PredictionResponse:
    return _predict_single(req)


@app.post("/api/predict/batch", response_model=BatchPredictionResponse)
def predict_batch(req: BatchPredictionRequest) -> BatchPredictionResponse:
    if req.store_id not in STORES_BY_ID:
        raise HTTPException(status_code=404, detail=f"Unknown store_id: {req.store_id}")

    store = STORES_BY_ID[req.store_id]
    items: List[PredictionResponse] = []

    for sku in MODEL_BUNDLE["skus"]:
        sim_stock = max(0, int(round(sku["base_daily_demand"] * store["demand_multiplier"] * req.stock_fill_ratio)))
        single_req = PredictionRequest(
            store_id=req.store_id,
            sku_id=sku["sku_id"],
            current_stock=sim_stock,
            hour=req.hour,
            day_of_week=req.day_of_week,
            is_payday=req.is_payday,
            weather=req.weather,
            event=req.event,
            discount_pct=req.discount_pct,
            competitor_oos=req.competitor_oos,
        )
        items.append(_predict_single(single_req))

    risk_order = {"CRITICAL": 0, "HIGH": 1, "MODERATE": 2, "LOW": 3}
    items.sort(key=lambda x: (risk_order.get(x.stockout_risk, 4), -x.recommended_buy_qty))

    return BatchPredictionResponse(
        store_id=store["id"],
        store_name=store["name"],
        city=store["city"],
        total_skus=len(items),
        urgent_skus=sum(1 for i in items if i.stockout_risk in ("CRITICAL", "HIGH")),
        total_units_to_buy=sum(i.recommended_buy_qty for i in items),
        total_po_cost=round(sum(i.estimated_po_cost for i in items), 2),
        total_projected_revenue=round(sum(i.projected_revenue for i in items), 2),
        items=items,
    )


@app.get("/api/analytics/hourly-map", response_model=HourlyMapResponse)
def hourly_map_analytics(
    hour: int = Query(22, ge=0, le=23),
    day_of_week: int = Query(5, ge=0, le=6),
    weather: str = Query("Clear"),
    event: str = Query("None"),
    discount_pct: float = Query(0.0, ge=0.0, le=60.0),
) -> HourlyMapResponse:
    """Return locality-level demand circles, top products, and 24-hour curves for the map & graphs."""
    stores = MODEL_BUNDLE["stores"]
    skus = MODEL_BUNDLE["skus"]
    pipeline = MODEL_BUNDLE["pipeline"]

    # Build all (24 hours x 10 stores x 20 SKUs) = 4800 rows in one vectorized prediction
    rows = []
    meta_keys = []
    for h in range(24):
        for store in stores:
            for sku in skus:
                rows.append(
                    _build_feature_row(
                        store=store,
                        sku=sku,
                        hour=h,
                        day_of_week=day_of_week,
                        is_payday=False,
                        weather=weather,
                        event=event,
                        discount_pct=discount_pct,
                        competitor_oos=False,
                    )
                )
                meta_keys.append((h, store["id"], sku["sku_id"], sku["category"]))

    preds = np.maximum(0.0, pipeline.predict(pd.DataFrame(rows)))

    # Aggregate 24-hour curve
    hourly_buckets: Dict[int, Dict[str, int]] = {
        h: {"total": 0, "dairy_produce": 0, "snacks_instant": 0, "staples_care": 0}
        for h in range(24)
    }

    # Selected-hour locality & SKU breakdowns
    locality_sku_demand: Dict[str, Dict[str, int]] = {s["id"]: {} for s in stores}
    locality_cat_demand: Dict[str, Dict[str, int]] = {s["id"]: {} for s in stores}
    sku_overall: Dict[str, int] = {sku["sku_id"]: 0 for sku in skus}
    cat_overall: Dict[str, int] = {}

    for (h, sid, sku_id, cat), pred_val in zip(meta_keys, preds):
        qty = max(1, int(round(float(pred_val))))
        hourly_buckets[h]["total"] += qty
        if cat in ("Dairy & Breakfast", "Fresh Produce", "Fruits & Vegetables"):
            hourly_buckets[h]["dairy_produce"] += qty
        elif cat in ("Snacks & Beverages", "Instant Food", "Snacks & Munchies", "Cold Drinks & Juices", "Instant & Frozen Food"):
            hourly_buckets[h]["snacks_instant"] += qty
        else:
            hourly_buckets[h]["staples_care"] += qty

        if h == hour:
            locality_sku_demand[sid][sku_id] = qty
            locality_cat_demand[sid][cat] = locality_cat_demand[sid].get(cat, 0) + qty
            sku_overall[sku_id] += qty
            cat_overall[cat] = cat_overall.get(cat, 0) + qty

    localities: List[LocalityDemandPoint] = []
    for store in stores:
        sid = store["id"]
        sku_map = locality_sku_demand[sid]
        top_sku_ids = sorted(sku_map.keys(), key=lambda k: sku_map[k], reverse=True)[:4]
        top_products = [
            TopProductInfo(
                sku_id=k,
                name=SKUS_BY_ID[k]["name"],
                category=SKUS_BY_ID[k]["category"],
                emoji=SKUS_BY_ID[k].get("emoji", "📦"),
                predicted_demand=sku_map[k],
                stock_available=max(5, int(round(SKUS_BY_ID[k]["base_daily_demand"] * store["demand_multiplier"] * 0.45))),
            )
            for k in top_sku_ids
        ]
        localities.append(
            LocalityDemandPoint(
                store_id=sid,
                name=store["name"],
                city=store["city"],
                lat=store["lat"],
                lng=store["lng"],
                total_demand=sum(sku_map.values()),
                top_products=top_products,
                category_breakdown=locality_cat_demand[sid],
            )
        )

    top_overall_ids = sorted(sku_overall.keys(), key=lambda k: sku_overall[k], reverse=True)[:8]
    top_skus_overall = [
        TopProductInfo(
            sku_id=k,
            name=SKUS_BY_ID[k]["name"],
            category=SKUS_BY_ID[k]["category"],
            emoji=SKUS_BY_ID[k].get("emoji", "📦"),
            predicted_demand=sku_overall[k],
            stock_available=sum(
                max(5, int(round(SKUS_BY_ID[k]["base_daily_demand"] * s["demand_multiplier"] * 0.45)))
                for s in stores
            ),
        )
        for k in top_overall_ids
    ]

    category_totals = [
        CategoryTotal(category=k, demand=v)
        for k, v in sorted(cat_overall.items(), key=lambda item: item[1], reverse=True)
    ]

    hourly_curve = [
        HourlyCurvePoint(
            hour=h,
            label=f"{h:02d}:00",
            total_orders=hourly_buckets[h]["total"],
            dairy_produce=hourly_buckets[h]["dairy_produce"],
            snacks_instant=hourly_buckets[h]["snacks_instant"],
            staples_care=hourly_buckets[h]["staples_care"],
        )
        for h in range(24)
    ]

    return HourlyMapResponse(
        selected_hour=hour,
        total_network_demand=sum(l.total_demand for l in localities),
        localities=localities,
        top_skus_overall=top_skus_overall,
        category_totals=category_totals,
        hourly_curve=hourly_curve,
    )
