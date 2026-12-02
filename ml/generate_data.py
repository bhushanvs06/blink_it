"""Generate realistic synthetic Blinkit dark store daily inventory & demand data."""

from pathlib import Path
import numpy as np
import pandas as pd

from catalog import DARK_STORES, SKUS, WEATHER_CONDITIONS, FESTIVAL_EVENTS


def generate_dataset(n_days: int = 130, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.date_range(end="2026-11-25", periods=n_days, freq="D")

    records = []
    for store in DARK_STORES:
        for sku in SKUS:
            # Simulate a continuous time series per (store, sku) so rolling averages are realistic
            prev_sales = []
            base = sku["base_daily_demand"] * store["demand_multiplier"]

            for dt in dates:
                dow = int(dt.dayofweek)  # 0=Mon, 6=Sun
                is_weekend = 1 if dow >= 5 else 0
                day_of_month = int(dt.day)
                is_payday = 1 if (day_of_month <= 5 or day_of_month >= 28) else 0

                weather = rng.choice(WEATHER_CONDITIONS, p=[0.48, 0.20, 0.14, 0.18])
                if is_weekend:
                    event = rng.choice(FESTIVAL_EVENTS, p=[0.35, 0.40, 0.10, 0.15])
                else:
                    event = rng.choice(FESTIVAL_EVENTS, p=[0.78, 0.02, 0.08, 0.12])

                discount_pct = float(rng.choice([0, 0, 0, 5, 10, 15, 20, 25, 30], p=[0.40, 0.10, 0.05, 0.12, 0.12, 0.09, 0.06, 0.04, 0.02]))
                competitor_oos = int(rng.random() < 0.14)

                # Category-specific demand multipliers
                cat = sku["category"]
                mult = 1.0

                if is_weekend:
                    mult *= 1.22 if cat in ("Snacks & Beverages", "Instant Food", "Dairy & Breakfast") else 1.12
                elif dow == 4:  # Friday
                    mult *= 1.12

                if is_payday and cat in ("Staples", "Personal Care"):
                    mult *= 1.24

                if weather == "Rainy":
                    if cat == "Instant Food":
                        mult *= 1.38
                    elif cat in ("Snacks & Beverages", "Fresh Produce"):
                        mult *= 1.20
                    elif sku["sku_id"] == "SKU-503":  # Tea
                        mult *= 1.30
                elif weather == "Heatwave":
                    if cat == "Snacks & Beverages":
                        mult *= 1.36
                    elif cat == "Dairy & Breakfast":
                        mult *= 1.15

                if event == "MatchNight":
                    if cat == "Snacks & Beverages":
                        mult *= 1.48
                    elif cat == "Instant Food":
                        mult *= 1.32
                elif event == "Festival":
                    mult *= 1.32 if cat in ("Snacks & Beverages", "Dairy & Breakfast", "Staples") else 1.15
                elif event == "WeekendRush":
                    mult *= 1.16

                # Promo & competitor spillover
                mult *= 1.0 + 0.013 * discount_pct
                if competitor_oos:
                    mult *= 1.18

                # Smooth store-SKU seasonal drift
                seasonal_wave = 1.0 + 0.08 * np.sin(2 * np.pi * dt.dayofyear / 30.0)
                expected = base * mult * seasonal_wave
                noise = rng.normal(1.0, 0.08)
                actual_demand = max(5, int(round(expected * noise)))

                # Rolling averages from prior days
                if len(prev_sales) >= 14:
                    rolling_7d = float(np.mean(prev_sales[-7:]))
                    rolling_14d = float(np.mean(prev_sales[-14:]))
                elif len(prev_sales) >= 7:
                    rolling_7d = float(np.mean(prev_sales[-7:]))
                    rolling_14d = float(np.mean(prev_sales))
                elif len(prev_sales) > 0:
                    rolling_7d = float(np.mean(prev_sales))
                    rolling_14d = rolling_7d
                else:
                    rolling_7d = float(base)
                    rolling_14d = float(base)

                # Simulated opening stock on hand
                current_stock = max(0, int(round(rolling_7d * rng.uniform(0.25, 1.35))))

                prev_sales.append(actual_demand)

                records.append({
                    "date": dt.strftime("%Y-%m-%d"),
                    "store_id": store["id"],
                    "city": store["city"],
                    "sku_id": sku["sku_id"],
                    "category": cat,
                    "unit_price": sku["unit_price"],
                    "shelf_life_days": sku["shelf_life_days"],
                    "lead_time_days": sku["lead_time_days"],
                    "day_of_week": dow,
                    "is_weekend": is_weekend,
                    "is_payday": is_payday,
                    "weather": weather,
                    "event": event,
                    "discount_pct": discount_pct,
                    "competitor_oos": competitor_oos,
                    "rolling_7d_avg": round(rolling_7d, 2),
                    "rolling_14d_avg": round(rolling_14d, 2),
                    "current_stock": current_stock,
                    "actual_demand": actual_demand,
                })

    df = pd.DataFrame(records)
    return df


if __name__ == "__main__":
    out_dir = Path(__file__).resolve().parent / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "blinkit_darkstore_inventory.csv"
    df = generate_dataset()
    df.to_csv(out_path, index=False)
    print(f"Generated {len(df)} rows -> {out_path}")
