# Blinkit Dark Store — AI Inventory Prediction System

An end-to-end quick-commerce inventory forecasting and purchase-order (PO) optimization system built with **scikit-learn**, **FastAPI**, and **React + Vite**.

## Project Structure
- `ml/catalog.py` — Dark stores (6 metro hubs) and 20 SKUs with prices, costs, shelf life, and lead times.
- `ml/generate_data.py` — Generates 15,600 realistic daily dark-store demand records (`ml/data/blinkit_darkstore_inventory.csv`).
- `ml/train.py` — Trains a `HistGradientBoostingRegressor` pipeline and exports `backend/artifacts/inventory_model.pkl`.
- `backend/app/main.py` — FastAPI server loading the pickle artifact and serving single & batch PO recommendations.
- `frontend/` — React + TypeScript + Vite dashboard for dark-store operators.

## Running Locally

### 1. (Optional) Retrain the ML Model & Regenerate Pickle
```bash
.venv/bin/python ml/train.py
```

### 2. Start the FastAPI Server
```bash
.venv/bin/uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port 8000 --reload
```
API docs are available at `http://localhost:8000/docs`.

### 3. Start the React Frontend
```bash
cd frontend && npm run dev
```
Open `http://localhost:5173` in your browser.
