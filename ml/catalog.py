"""Catalog of Blinkit-style dark stores (with coordinates) and diverse SKUs."""

DARK_STORES = [
    {"id": "BLR-KRM-01", "name": "Koramangala 4th Block", "city": "Bengaluru", "lat": 12.9352, "lng": 77.6245, "demand_multiplier": 1.25},
    {"id": "BLR-IND-02", "name": "Indiranagar 100ft Rd", "city": "Bengaluru", "lat": 12.9784, "lng": 77.6408, "demand_multiplier": 1.22},
    {"id": "BLR-HSR-03", "name": "HSR Layout Sector 2", "city": "Bengaluru", "lat": 12.9116, "lng": 77.6389, "demand_multiplier": 1.18},
    {"id": "BLR-WFD-04", "name": "Whitefield ITPL", "city": "Bengaluru", "lat": 12.9698, "lng": 77.7500, "demand_multiplier": 1.15},
    {"id": "MUM-BND-01", "name": "Bandra West", "city": "Mumbai", "lat": 19.0596, "lng": 72.8295, "demand_multiplier": 1.32},
    {"id": "MUM-AND-02", "name": "Andheri Lokhandwala", "city": "Mumbai", "lat": 19.1422, "lng": 72.8260, "demand_multiplier": 1.26},
    {"id": "DEL-SKT-01", "name": "Saket District", "city": "New Delhi", "lat": 28.5245, "lng": 77.2066, "demand_multiplier": 1.16},
    {"id": "DEL-HKZ-02", "name": "Hauz Khas Village", "city": "New Delhi", "lat": 28.5494, "lng": 77.2001, "demand_multiplier": 1.20},
    {"id": "GGN-DLF-03", "name": "DLF Phase 4", "city": "Gurugram", "lat": 28.4680, "lng": 77.0827, "demand_multiplier": 1.35},
    {"id": "HYD-JBH-01", "name": "Jubilee Hills", "city": "Hyderabad", "lat": 17.4326, "lng": 78.4071, "demand_multiplier": 1.08},
]

SKUS = [
    # Dairy & Breakfast
    {"sku_id": "SKU-101", "name": "Amul Taaza Milk (1L)", "category": "Dairy & Breakfast", "unit_price": 56.0, "unit_cost": 48.0, "shelf_life_days": 2, "lead_time_days": 1, "base_daily_demand": 185, "emoji": "🥛"},
    {"sku_id": "SKU-102", "name": "Harvest Gold Bread (400g)", "category": "Dairy & Breakfast", "unit_price": 45.0, "unit_cost": 36.0, "shelf_life_days": 3, "lead_time_days": 1, "base_daily_demand": 145, "emoji": "🍞"},
    {"sku_id": "SKU-103", "name": "Farm Fresh Eggs (6 pcs)", "category": "Dairy & Breakfast", "unit_price": 68.0, "unit_cost": 52.0, "shelf_life_days": 7, "lead_time_days": 1, "base_daily_demand": 125, "emoji": "🥚"},
    {"sku_id": "SKU-104", "name": "Amul Salted Butter (100g)", "category": "Dairy & Breakfast", "unit_price": 60.0, "unit_cost": 50.0, "shelf_life_days": 30, "lead_time_days": 2, "base_daily_demand": 95, "emoji": "🧈"},
    {"sku_id": "SKU-105", "name": "Mother Dairy Curd (400g)", "category": "Dairy & Breakfast", "unit_price": 35.0, "unit_cost": 27.0, "shelf_life_days": 5, "lead_time_days": 1, "base_daily_demand": 140, "emoji": "🥣"},

    # Fresh Produce
    {"sku_id": "SKU-201", "name": "Coriander & Mint (200g)", "category": "Fresh Produce", "unit_price": 25.0, "unit_cost": 14.0, "shelf_life_days": 2, "lead_time_days": 1, "base_daily_demand": 145, "emoji": "🌿"},
    {"sku_id": "SKU-202", "name": "Hybrid Tomato (1kg)", "category": "Fresh Produce", "unit_price": 42.0, "unit_cost": 28.0, "shelf_life_days": 3, "lead_time_days": 1, "base_daily_demand": 175, "emoji": "🍅"},
    {"sku_id": "SKU-203", "name": "Red Onion (1kg)", "category": "Fresh Produce", "unit_price": 48.0, "unit_cost": 34.0, "shelf_life_days": 10, "lead_time_days": 2, "base_daily_demand": 155, "emoji": "🧅"},
    {"sku_id": "SKU-204", "name": "Robusta Banana (6 pcs)", "category": "Fresh Produce", "unit_price": 39.0, "unit_cost": 25.0, "shelf_life_days": 3, "lead_time_days": 1, "base_daily_demand": 138, "emoji": "🍌"},
    {"sku_id": "SKU-205", "name": "Fresh Baby Spinach (250g)", "category": "Fresh Produce", "unit_price": 32.0, "unit_cost": 19.0, "shelf_life_days": 2, "lead_time_days": 1, "base_daily_demand": 105, "emoji": "🥬"},

    # Snacks & Beverages
    {"sku_id": "SKU-301", "name": "Lay's Classic Chips (50g)", "category": "Snacks & Beverages", "unit_price": 20.0, "unit_cost": 14.5, "shelf_life_days": 90, "lead_time_days": 2, "base_daily_demand": 125, "emoji": "🥔"},
    {"sku_id": "SKU-302", "name": "Coca-Cola Zero (750ml)", "category": "Snacks & Beverages", "unit_price": 45.0, "unit_cost": 33.0, "shelf_life_days": 120, "lead_time_days": 2, "base_daily_demand": 135, "emoji": "🥤"},
    {"sku_id": "SKU-303", "name": "Red Bull Energy (250ml)", "category": "Snacks & Beverages", "unit_price": 125.0, "unit_cost": 92.0, "shelf_life_days": 180, "lead_time_days": 3, "base_daily_demand": 118, "emoji": "⚡"},
    {"sku_id": "SKU-304", "name": "Blue Tokai Cold Brew", "category": "Snacks & Beverages", "unit_price": 110.0, "unit_cost": 78.0, "shelf_life_days": 90, "lead_time_days": 2, "base_daily_demand": 92, "emoji": "☕"},
    {"sku_id": "SKU-305", "name": "Haldiram's Aloo Bhujia", "category": "Snacks & Beverages", "unit_price": 55.0, "unit_cost": 40.0, "shelf_life_days": 120, "lead_time_days": 2, "base_daily_demand": 132, "emoji": "🥨"},
    {"sku_id": "SKU-306", "name": "Bisleri Water (1L)", "category": "Snacks & Beverages", "unit_price": 20.0, "unit_cost": 12.0, "shelf_life_days": 180, "lead_time_days": 2, "base_daily_demand": 165, "emoji": "💧"},
    {"sku_id": "SKU-307", "name": "Cadbury Oreo Pack", "category": "Snacks & Beverages", "unit_price": 35.0, "unit_cost": 25.0, "shelf_life_days": 150, "lead_time_days": 2, "base_daily_demand": 110, "emoji": "🍪"},

    # Instant Food
    {"sku_id": "SKU-401", "name": "Maggi Masala Noodles", "category": "Instant Food", "unit_price": 60.0, "unit_cost": 48.0, "shelf_life_days": 180, "lead_time_days": 2, "base_daily_demand": 160, "emoji": "🍜"},
    {"sku_id": "SKU-402", "name": "iD Idli & Dosa Batter", "category": "Instant Food", "unit_price": 95.0, "unit_cost": 72.0, "shelf_life_days": 5, "lead_time_days": 1, "base_daily_demand": 118, "emoji": "🥞"},
    {"sku_id": "SKU-403", "name": "McCain French Fries", "category": "Instant Food", "unit_price": 125.0, "unit_cost": 94.0, "shelf_life_days": 180, "lead_time_days": 3, "base_daily_demand": 105, "emoji": "🍟"},
    {"sku_id": "SKU-404", "name": "MTR Poha Cup", "category": "Instant Food", "unit_price": 45.0, "unit_cost": 32.0, "shelf_life_days": 120, "lead_time_days": 2, "base_daily_demand": 88, "emoji": "🍚"},

    # Staples
    {"sku_id": "SKU-501", "name": "Aashirvaad Atta (5kg)", "category": "Staples", "unit_price": 245.0, "unit_cost": 205.0, "shelf_life_days": 90, "lead_time_days": 3, "base_daily_demand": 78, "emoji": "🌾"},
    {"sku_id": "SKU-502", "name": "Fortune Sunlite Oil (1L)", "category": "Staples", "unit_price": 145.0, "unit_cost": 122.0, "shelf_life_days": 180, "lead_time_days": 3, "base_daily_demand": 92, "emoji": "🫗"},
    {"sku_id": "SKU-503", "name": "Tata Tea Gold (500g)", "category": "Staples", "unit_price": 275.0, "unit_cost": 225.0, "shelf_life_days": 180, "lead_time_days": 3, "base_daily_demand": 82, "emoji": "🍵"},
    {"sku_id": "SKU-504", "name": "India Gate Basmati (1kg)", "category": "Staples", "unit_price": 165.0, "unit_cost": 130.0, "shelf_life_days": 365, "lead_time_days": 3, "base_daily_demand": 86, "emoji": "🍚"},

    # Personal Care
    {"sku_id": "SKU-601", "name": "Dettol Handwash (750ml)", "category": "Personal Care", "unit_price": 119.0, "unit_cost": 88.0, "shelf_life_days": 365, "lead_time_days": 3, "base_daily_demand": 58, "emoji": "🧴"},
    {"sku_id": "SKU-602", "name": "Colgate MaxFresh (150g)", "category": "Personal Care", "unit_price": 110.0, "unit_cost": 82.0, "shelf_life_days": 365, "lead_time_days": 3, "base_daily_demand": 68, "emoji": "🪥"},
    {"sku_id": "SKU-603", "name": "Nivea Soft Cream (200ml)", "category": "Personal Care", "unit_price": 199.0, "unit_cost": 145.0, "shelf_life_days": 365, "lead_time_days": 3, "base_daily_demand": 54, "emoji": "✨"},
]

WEATHER_CONDITIONS = ["Clear", "Rainy", "Heatwave", "Pleasant"]
FESTIVAL_EVENTS = ["None", "WeekendRush", "Festival", "MatchNight"]
