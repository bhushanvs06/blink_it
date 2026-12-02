"""Generate a noisy, hourly Blinkit dark-store dataset with nulls, outliers, and messy categories."""

from pathlib import Path
import numpy as np
import pandas as pd

from catalog import DARK_STORES, SKUS, WEATHER_CONDITIONS, FESTIVAL_EVENTS


def _hour_multiplier(hour: int, category: str, store_id: str, sku_id: str) -> float:
    """Realistic quick-commerce time-of-day demand curve by category, SKU, and locality."""
    is_nightlife_hub = store_id in ("BLR-KRM-01", "BLR-IND-02", "MUM-BND-01", "DEL-HKZ-02", "GGN-DLF-03")
    is_residential = store_id in ("BLR-HSR-03", "BLR-WFD-04", "DEL-SKT-01", "HYD-JBH-01")

    # Subtle locality-SKU affinity so different dark stores have distinct #1 winners
    locality_sku_boost = 1.0
    if store_id in ("BLR-KRM-01", "BLR-IND-02") and sku_id in ("SKU-303", "SKU-304", "SKU-402"):
        locality_sku_boost = 1.32  # Red Bull, Cold Brew, Idli Batter in Koramangala/Indiranagar
    elif store_id in ("MUM-BND-01", "MUM-AND-02") and sku_id in ("SKU-302", "SKU-403", "SKU-306"):
        locality_sku_boost = 1.30  # Coke Zero, McCain Fries, Bisleri in Bandra/Andheri
    elif store_id in ("DEL-SKT-01", "DEL-HKZ-02", "GGN-DLF-03") and sku_id in ("SKU-401", "SKU-305", "SKU-105"):
        locality_sku_boost = 1.32  # Maggi, Haldiram's Bhujia, Curd in Delhi/NCR
    elif store_id in ("BLR-HSR-03", "BLR-WFD-04", "HYD-JBH-01") and sku_id in ("SKU-101", "SKU-202", "SKU-404"):
        locality_sku_boost = 1.28  # Milk, Tomato, Poha in HSR/Whitefield/Hyderabad

    if 6 <= hour <= 10:
        if category == "Dairy & Breakfast":
            base = 1.75 if is_residential else 1.55
        elif category == "Fresh Produce":
            base = 1.40
        elif sku_id in ("SKU-402", "SKU-404"):  # Idli Batter & Poha Cup in morning
            base = 1.55
        else:
            base = 0.60
    elif 11 <= hour <= 15:
        if sku_id in ("SKU-306", "SKU-302", "SKU-304"):  # Water & cold drinks midday
            base = 1.45
        elif category in ("Staples", "Personal Care"):
            base = 1.25
        else:
            base = 0.85
    elif 16 <= hour <= 21:
        if category in ("Fresh Produce", "Snacks & Beverages", "Instant Food"):
            base = 1.60
        else:
            base = 1.30
    elif hour >= 22 or hour <= 2:
        if sku_id in ("SKU-401", "SKU-303", "SKU-302", "SKU-403", "SKU-305"):
            base = 1.85 if is_nightlife_hub else 1.25
        elif category in ("Snacks & Beverages", "Instant Food"):
            base = 1.45 if is_nightlife_hub else 1.05
        else:
            base = 0.25
    else:
        # 3..5 AM deep night
        if category in ("Snacks & Beverages", "Instant Food"):
            base = 0.35 if is_nightlife_hub else 0.15
        else:
            base = 0.08

    return base * locality_sku_boost


def generate_noisy_dataset(n_days: int = 25, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.date_range(end="2026-11-27", periods=n_days, freq="D")

    records = []
    for store in DARK_STORES:
        for sku in SKUS:
            # Base hourly demand ~ base_daily_demand / 14 active-equivalent hours
            base_hourly = (sku["base_daily_demand"] * store["demand_multiplier"]) / 14.0
            prev_hourly = []

            for dt in dates:
                dow = int(dt.dayofweek)
                is_weekend = 1 if dow >= 5 else 0
                is_payday = 1 if (dt.day <= 5 or dt.day >= 28) else 0

                weather = str(rng.choice(WEATHER_CONDITIONS, p=[0.48, 0.20, 0.14, 0.18]))
                if is_weekend:
                    event = str(rng.choice(FESTIVAL_EVENTS, p=[0.35, 0.40, 0.10, 0.15]))
                else:
                    event = str(rng.choice(FESTIVAL_EVENTS, p=[0.78, 0.02, 0.08, 0.12]))

                discount_pct = float(rng.choice([0, 0, 5, 10, 15, 20, 25], p=[0.45, 0.10, 0.12, 0.12, 0.10, 0.07, 0.04]))
                competitor_oos = int(rng.random() < 0.14)

                for hour in range(24):
                    mult = _hour_multiplier(hour, sku["category"], store["id"], sku["sku_id"])
                    if is_weekend:
                        mult *= 1.18
                    if is_payday and sku["category"] in ("Staples", "Personal Care"):
                        mult *= 1.22
                    if weather == "Rainy" and sku["category"] in ("Instant Food", "Snacks & Beverages"):
                        mult *= 1.35
                    elif weather == "Heatwave" and sku["category"] == "Snacks & Beverages":
                        mult *= 1.32
                    if event == "MatchNight" and sku["category"] in ("Snacks & Beverages", "Instant Food"):
                        mult *= 1.45
                    elif event == "Festival":
                        mult *= 1.28

                    mult *= 1.0 + 0.012 * discount_pct
                    if competitor_oos:
                        mult *= 1.16

                    expected = base_hourly * mult
                    actual_demand = max(1, int(round(expected * rng.normal(1.0, 0.12))))

                    r7 = float(np.mean(prev_hourly[-168:])) if prev_hourly else float(base_hourly)
                    r14 = float(np.mean(prev_hourly[-336:])) if prev_hourly else float(base_hourly)
                    current_stock = max(0, int(round(expected * rng.uniform(0.3, 2.5))))
                    prev_hourly.append(actual_demand)

                    records.append({
                        "date": dt.strftime("%Y-%m-%d"),
                        "hour": hour,
                        "store_id": store["id"],
                        "store_name": store["name"],
                        "city": store["city"],
                        "lat": store["lat"],
                        "lng": store["lng"],
                        "sku_id": sku["sku_id"],
                        "category": sku["category"],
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
                        "rolling_7d_avg": round(r7, 2),
                        "rolling_14d_avg": round(r14, 2),
                        "current_stock": current_stock,
                        "actual_demand": actual_demand,
                    })

    df = pd.DataFrame(records)

    # --- Inject realistic noise, missing values, messy strings, and outliers ---
    n = len(df)

    # 1. Missing values / NaNs
    df.loc[rng.random(n) < 0.04, "weather"] = np.nan
    df.loc[rng.random(n) < 0.03, "event"] = np.nan
    df.loc[rng.random(n) < 0.05, "rolling_7d_avg"] = np.nan
    df.loc[rng.random(n) < 0.05, "rolling_14d_avg"] = np.nan
    df.loc[rng.random(n) < 0.04, "discount_pct"] = np.nan
    df.loc[rng.random(n) < 0.03, "current_stock"] = np.nan

    # 2. Messy categorical casing & whitespace
    messy_weather_mask = (rng.random(n) < 0.06) & df["weather"].notna()
    df.loc[messy_weather_mask, "weather"] = (
        df.loc[messy_weather_mask, "weather"].str.lower() + " "
    )
    messy_event_mask = (rng.random(n) < 0.05) & df["event"].notna()
    df.loc[messy_event_mask, "event"] = (
        " " + df.loc[messy_event_mask, "event"].str.upper()
    )

    # 3. Corrupted outliers & negative glitches
    outlier_high_mask = rng.random(n) < 0.008
    df.loc[outlier_high_mask, "actual_demand"] = rng.integers(800, 3500, size=outlier_high_mask.sum())

    outlier_neg_mask = rng.random(n) < 0.006
    df.loc[outlier_neg_mask, "actual_demand"] = rng.integers(-30, -1, size=outlier_neg_mask.sum())

    bad_discount_mask = (rng.random(n) < 0.01) & df["discount_pct"].notna()
    df.loc[bad_discount_mask, "discount_pct"] = -10.0

    # 4. Duplicate ~1% of rows
    dup_sample = df.sample(frac=0.01, random_state=seed)
    df = pd.concat([df, dup_sample], ignore_index=True)
    df = df.sample(frac=1.0, random_state=seed).reset_index(drop=True)

    return df


if __name__ == "__main__":
    out_dir = Path(__file__).resolve().parent / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "blinkit_noisy_raw.csv"
    df = generate_noisy_dataset()
    df.to_csv(out_path, index=False)
    print(f"Generated noisy dataset: {len(df)} rows -> {out_path}")
