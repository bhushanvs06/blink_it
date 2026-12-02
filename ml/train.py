"""Train the Blinkit dark store demand prediction model and export as pickle."""

from datetime import datetime, timezone
from pathlib import Path
import pickle

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from catalog import DARK_STORES, SKUS, WEATHER_CONDITIONS, FESTIVAL_EVENTS
from generate_data import generate_dataset

CATEGORICAL_FEATURES = [
    "store_id",
    "city",
    "sku_id",
    "category",
    "weather",
    "event",
]

NUMERIC_FEATURES = [
    "unit_price",
    "shelf_life_days",
    "lead_time_days",
    "day_of_week",
    "is_weekend",
    "is_payday",
    "discount_pct",
    "competitor_oos",
    "rolling_7d_avg",
    "rolling_14d_avg",
]

TARGET_COLUMN = "actual_demand"


def train_and_export() -> None:
    ml_dir = Path(__file__).resolve().parent
    project_root = ml_dir.parent
    data_path = ml_dir / "data" / "blinkit_darkstore_inventory.csv"

    if not data_path.exists():
        data_path.parent.mkdir(parents=True, exist_ok=True)
        df = generate_dataset()
        df.to_csv(data_path, index=False)
        print(f"Generated dataset: {len(df)} rows at {data_path}")
    else:
        df = pd.read_csv(data_path)
        print(f"Loaded dataset: {len(df)} rows from {data_path}")

    # Time-based train/test split (last 20% of dates as holdout)
    df = df.sort_values("date").reset_index(drop=True)
    unique_dates = sorted(df["date"].unique())
    split_idx = int(len(unique_dates) * 0.8)
    cutoff_date = unique_dates[split_idx]

    train_df = df[df["date"] < cutoff_date]
    test_df = df[df["date"] >= cutoff_date]

    features = CATEGORICAL_FEATURES + NUMERIC_FEATURES
    X_train, y_train = train_df[features], train_df[TARGET_COLUMN]
    X_test, y_test = test_df[features], test_df[TARGET_COLUMN]

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL_FEATURES),
            ("num", StandardScaler(), NUMERIC_FEATURES),
        ]
    )

    model = HistGradientBoostingRegressor(
        max_iter=300,
        learning_rate=0.06,
        max_depth=8,
        min_samples_leaf=20,
        random_state=42,
    )

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("regressor", model),
        ]
    )

    pipeline.fit(X_train, y_train)
    preds = np.maximum(0, pipeline.predict(X_test))

    mae = float(mean_absolute_error(y_test, preds))
    rmse = float(np.sqrt(mean_squared_error(y_test, preds)))
    r2 = float(r2_score(y_test, preds))
    mape = float(np.mean(np.abs((y_test - preds) / np.maximum(y_test, 1))) * 100.0)

    metrics = {
        "mae": round(mae, 2),
        "rmse": round(rmse, 2),
        "r2": round(r2, 4),
        "mape_pct": round(mape, 2),
        "train_rows": int(len(train_df)),
        "test_rows": int(len(test_df)),
        "total_rows": int(len(df)),
    }

    print("Evaluation Metrics:", metrics)

    artifact = {
        "pipeline": pipeline,
        "categorical_features": CATEGORICAL_FEATURES,
        "numeric_features": NUMERIC_FEATURES,
        "metrics": metrics,
        "stores": DARK_STORES,
        "skus": SKUS,
        "weather_conditions": WEATHER_CONDITIONS,
        "festival_events": FESTIVAL_EVENTS,
        "model_name": "HistGradientBoostingRegressor",
        "trained_at": datetime.now(timezone.utc).isoformat(),
    }

    artifact_path = project_root / "backend" / "artifacts" / "inventory_model.pkl"
    artifact_path.parent.mkdir(parents=True, exist_ok=True)
    with open(artifact_path, "wb") as f:
        pickle.dump(artifact, f)

    print(f"Saved trained model pickle -> {artifact_path}")


if __name__ == "__main__":
    train_and_export()
