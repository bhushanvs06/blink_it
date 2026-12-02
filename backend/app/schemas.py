"""Pydantic schemas for the Blinkit Dark Store Inventory Prediction API."""

from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    store_id: str = Field(..., description="Dark store ID, e.g. BLR-KRM-01")
    sku_id: str = Field(..., description="SKU ID, e.g. SKU-101")
    current_stock: int = Field(..., ge=0, description="Current units on shelf in dark store")
    hour: int = Field(19, ge=0, le=23, description="Hour of day (0-23)")
    day_of_week: int = Field(5, ge=0, le=6, description="0=Monday .. 6=Sunday")
    is_payday: bool = Field(False, description="Whether date falls in payday window")
    weather: str = Field("Clear", description="Clear, Rainy, Heatwave, Pleasant")
    event: str = Field("None", description="None, WeekendRush, Festival, MatchNight")
    discount_pct: float = Field(0.0, ge=0.0, le=60.0, description="Active promo discount %")
    competitor_oos: bool = Field(False, description="Whether nearby competitor is out of stock")
    rolling_7d_avg: Optional[float] = Field(None, ge=0.0, description="7-day avg hourly sales")
    rolling_14d_avg: Optional[float] = Field(None, ge=0.0, description="14-day avg hourly sales")
    horizon_days: Optional[int] = Field(None, ge=1, le=14, description="Days of demand to cover")


class PredictionResponse(BaseModel):
    store_id: str
    store_name: str
    city: str
    sku_id: str
    sku_name: str
    category: str
    unit_price: float
    unit_cost: float
    shelf_life_days: int
    lead_time_days: int
    effective_horizon_days: int
    predicted_hourly_demand: int
    predicted_daily_demand: int
    horizon_demand: int
    safety_stock: int
    current_stock: int
    recommended_buy_qty: int
    estimated_po_cost: float
    projected_revenue: float
    stockout_risk: str
    action_label: str
    perishability_capped: bool
    drivers: List[str]


class BatchPredictionRequest(BaseModel):
    store_id: str
    hour: int = Field(19, ge=0, le=23)
    day_of_week: int = Field(5, ge=0, le=6)
    is_payday: bool = False
    weather: str = "Clear"
    event: str = "None"
    discount_pct: float = Field(0.0, ge=0.0, le=60.0)
    competitor_oos: bool = False
    stock_fill_ratio: float = Field(0.55, ge=0.0, le=2.0)


class BatchPredictionResponse(BaseModel):
    store_id: str
    store_name: str
    city: str
    total_skus: int
    urgent_skus: int
    total_units_to_buy: int
    total_po_cost: float
    total_projected_revenue: float
    items: List[PredictionResponse]


class TopProductInfo(BaseModel):
    sku_id: str
    name: str
    category: str
    emoji: str = "📦"
    predicted_demand: int
    stock_available: int = 0


class LocalityDemandPoint(BaseModel):
    store_id: str
    name: str
    city: str
    lat: float
    lng: float
    total_demand: int
    top_products: List[TopProductInfo]
    category_breakdown: Dict[str, int]


class HourlyCurvePoint(BaseModel):
    hour: int
    label: str
    total_orders: int
    dairy_produce: int
    snacks_instant: int
    staples_care: int


class CategoryTotal(BaseModel):
    category: str
    demand: int


class HourlyMapResponse(BaseModel):
    selected_hour: int
    total_network_demand: int
    localities: List[LocalityDemandPoint]
    top_skus_overall: List[TopProductInfo]
    category_totals: List[CategoryTotal]
    hourly_curve: List[HourlyCurvePoint]
