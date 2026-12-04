from pathlib import Path

# --- Paths ---
RAW_DIR = Path("data/raw")
CLEAN_DIR = Path("data/clean")
DB_PATH = Path("data/trip_planner.db")
IMG_DIR = Path("images")

# --- Cities: (latitude, longitude) ---
CITIES = {
    "Paris":     (48.86, 2.35),
    "Barcelona": (41.39, 2.17),
    "Rome":      (41.90, 12.50),
    "Amsterdam": (52.37, 4.90),
    "Prague":    (50.08, 14.44),
    "London":    (51.51, -0.13),
}

CITY_CURRENCY = {
    "Paris": "EUR", "Barcelona": "EUR", "Rome": "EUR",
    "Amsterdam": "EUR", "Prague": "CZK", "London": "GBP",
}

# Eurostat NUTS 2 regions.
CITY_REGION = {
    "Paris": "FR10", "Barcelona": "ES51", "Rome": "ITI4",
    "Amsterdam": "NL32", "Prague": "CZ01",
}

# --- Inside Airbnb ---
AIRBNB_BASE = "https://data.insideairbnb.com"
AIRBNB_PATH = {
    "Paris":     "france/ile-de-france/paris",
    "Barcelona": "spain/catalonia/barcelona",
    "Rome":      "italy/lazio/rome",
    "Amsterdam": "the-netherlands/north-holland/amsterdam",
    "Prague":    "czech-republic/prague/prague",
    "London":    "united-kingdom/england/london",
}
# Snapshots with price data, oldest first.
SNAPSHOTS = {
    "Paris":     ["2026-03-21", "2026-06-16", "2026-09-16"],
    "Barcelona": ["2026-03-21", "2026-06-24", "2026-09-17"],
    "Rome":      ["2026-03-24", "2026-06-20", "2026-09-17"],
    "Amsterdam": ["2026-03-19", "2026-06-15", "2026-09-16"],
    "Prague":    ["2026-06-27", "2026-09-20"],
    "London":    ["2026-03-21", "2026-06-19", "2026-09-17"],
}

# --- Scoring ---
IDEAL_TEMP = 20
WEIGHTS = {
    "temp_score":  0.30,
    "rain_score":  0.20,
    "price_score": 0.25,
    "crowd_score": 0.20,
    "fx_score":    0.05,
}

# --- Checks ---
assert abs(sum(WEIGHTS.values()) - 1) < 1e-9, "WEIGHTS must sum to 1"
assert set(CITY_CURRENCY) == set(CITIES), "Every city needs a currency"
assert set(AIRBNB_PATH) == set(CITIES) == set(SNAPSHOTS), "Every city needs Airbnb settings"
assert set(CITY_REGION) <= set(CITIES), "CITY_REGION has a city not in CITIES"