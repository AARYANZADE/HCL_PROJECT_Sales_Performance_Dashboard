"""Data generation, loading, and SQLite persistence for the Sales Performance Dashboard."""

import sqlite3
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

from config import (
    DB_PATH,
    PROCESSED_DATA_DIR,
    RANDOM_SEED,
    RAW_CSV_PATH,
    RAW_DATA_DIR,
    TARGET_ROW_COUNT,
    setup_logging,
)

logger = setup_logging()

REGIONS = {
    "West": {
        "Maharashtra": ["Mumbai", "Pune", "Nagpur"],
        "Gujarat": ["Ahmedabad", "Surat"],
        "Rajasthan": ["Jaipur", "Udaipur"],
    },
    "East": {
        "West Bengal": ["Kolkata", "Siliguri"],
        "Odisha": ["Bhubaneswar", "Cuttack"],
        "Assam": ["Guwahati", "Dibrugarh"],
    },
    "Central": {
        "Madhya Pradesh": ["Indore", "Bhopal"],
        "Uttar Pradesh": ["Lucknow", "Noida", "Kanpur"],
        "Delhi": ["New Delhi", "Dwarka"],
    },
    "South": {
        "Karnataka": ["Bengaluru", "Mysuru"],
        "Tamil Nadu": ["Chennai", "Coimbatore"],
        "Telangana": ["Hyderabad", "Warangal"],
    },
}

# Intentional performance multipliers so insights and regional analysis are realistic
REGION_WEIGHTS = {"West": 0.34, "East": 0.28, "Central": 0.22, "South": 0.16}

PRODUCTS = [
    # (product_id, product_name, category, sub_category, unit_price, cost_ratio, popularity_weight)
    ("TEC-PH-01", "Apex Pro Smartphone", "Technology", "Phones", 14999.0, 0.62, 1.8),
    ("TEC-PH-02", "Nova Lite 5G", "Technology", "Phones", 9999.0, 0.64, 1.3),
    ("TEC-LA-01", "ZenBook Ultra 14", "Technology", "Laptops", 24999.0, 0.66, 1.6),
    ("TEC-LA-02", "WorkMate 15 Laptop", "Technology", "Laptops", 17999.0, 0.68, 1.1),
    ("TEC-AC-01", "Pulse Wireless Headset", "Technology", "Accessories", 1499.0, 0.48, 1.5),
    ("TEC-AC-02", "ErgoTrack Mouse", "Technology", "Accessories", 599.0, 0.45, 1.2),
    ("FUR-CH-01", "ErgoMax Office Chair", "Furniture", "Chairs", 5499.0, 0.58, 1.4),
    ("FUR-CH-02", "Studio Mesh Chair", "Furniture", "Chairs", 3499.0, 0.61, 1.0),
    ("FUR-TA-01", "Standing Desk Pro", "Furniture", "Tables", 7999.0, 0.65, 1.1),
    ("FUR-TA-02", "Compact Oak Table", "Furniture", "Tables", 4299.0, 0.72, 0.6),
    ("FUR-BO-01", "Modular Bookcase", "Furniture", "Bookcases", 2999.0, 0.70, 0.7),
    ("OFF-ST-01", "Heavy-Duty File Cabinet", "Office Supplies", "Storage", 2499.0, 0.60, 0.9),
    ("OFF-PA-01", "Premium Copy Paper (Case)", "Office Supplies", "Paper", 449.0, 0.52, 1.7),
    ("OFF-BI-01", "Executive Binder Pack", "Office Supplies", "Binders", 299.0, 0.44, 1.5),
    ("OFF-AR-01", "Archival Gel Pen Set", "Office Supplies", "Art", 199.0, 0.42, 1.3),
    ("OFF-AP-01", "Smart Laser Printer", "Office Supplies", "Appliances", 6499.0, 0.63, 1.0),
]

SEGMENTS = ["Consumer", "Corporate", "Home Office"]
SEGMENT_WEIGHTS = [0.50, 0.32, 0.18]

SALES_REPS = {
    "West": ["Aarav Deshmukh", "Priya Kulkarni", "Rohan Joshi"],
    "East": ["Ananya Chatterjee", "Vikram Sen", "Meera Das"],
    "Central": ["Aditya Sharma", "Neha Verma", "Kabir Malhotra"],
    "South": ["Karthik Reddy", "Divya Nair", "Siddharth Iyer"],
}


def generate_synthetic_sales(
    n_rows: int = TARGET_ROW_COUNT,
    seed: int = RANDOM_SEED,
    output_path: Optional[Path] = None,
) -> pd.DataFrame:
    """Generate realistic synthetic sales order lines with seasonality and data-quality issues."""
    rng = np.random.default_rng(seed)
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    out_file = output_path or RAW_CSV_PATH

    # Date range: 2 full years (2024-01-01 to 2025-12-31) with festive/year-end peaks
    all_dates = pd.date_range("2024-01-01", "2025-12-31", freq="D")
    month_seasonality = {
        1: 0.78, 2: 0.75, 3: 0.92, 4: 0.88, 5: 0.95, 6: 1.02,
        7: 0.96, 8: 1.00, 9: 1.08, 10: 1.15, 11: 1.42, 12: 1.55,
    }
    date_weights = np.array([
        month_seasonality[d.month] * (1.12 if d.year == 2025 else 1.0)
        for d in all_dates
    ])
    date_weights /= date_weights.sum()

    chosen_dates = rng.choice(all_dates, size=n_rows, p=date_weights)

    # Customers (~1,400 unique customers so repeat-customer analysis is meaningful)
    n_customers = 1400
    cust_ids = [f"CUST-{i:04d}" for i in range(1, n_customers + 1)]
    first_names = [
        "Aarav", "Vivaan", "Aditya", "Ananya", "Diya", "Priya", "Rohan", "Sneha",
        "Kabir", "Meera", "Arjun", "Kavya", "Siddharth", "Neha", "Rahul", "Pooja",
    ]
    last_names = [
        "Sharma", "Verma", "Patel", "Reddy", "Iyer", "Nair", "Gupta", "Singh",
        "Joshi", "Kulkarni", "Mehta", "Chatterjee", "Rao", "Malhotra", "Das", "Kapoor",
    ]
    cust_names = {
        cid: f"{rng.choice(first_names)} {rng.choice(last_names)}"
        for cid in cust_ids
    }
    cust_segments = {
        cid: rng.choice(SEGMENTS, p=SEGMENT_WEIGHTS)
        for cid in cust_ids
    }
    chosen_custs = rng.choice(cust_ids, size=n_rows)

    # Regions, states, cities, and reps
    region_names = list(REGION_WEIGHTS.keys())
    region_probs = list(REGION_WEIGHTS.values())
    chosen_regions = rng.choice(region_names, size=n_rows, p=region_probs)

    states, cities, reps = [], [], []
    for reg in chosen_regions:
        state = rng.choice(list(REGIONS[reg].keys()))
        city = rng.choice(REGIONS[reg][state])
        rep = rng.choice(SALES_REPS[reg])
        states.append(state)
        cities.append(city)
        reps.append(rep)

    # Products
    prod_weights = np.array([p[6] for p in PRODUCTS], dtype=float)
    prod_weights /= prod_weights.sum()
    prod_indices = rng.choice(len(PRODUCTS), size=n_rows, p=prod_weights)

    quantities = rng.integers(1, 8, size=n_rows)
    discounts = rng.choice([0.0, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40], size=n_rows, p=[0.35, 0.15, 0.20, 0.12, 0.10, 0.05, 0.03])

    rows = []
    for i in range(n_rows):
        pid, pname, cat, subcat, price, cost_ratio, _ = PRODUCTS[prod_indices[i]]
        reg = chosen_regions[i]
        # South has slightly higher discounting to model margin pressure
        disc = float(discounts[i])
        if reg == "South" and disc < 0.20 and rng.random() < 0.25:
            disc += 0.10
        qty = int(quantities[i])
        unit_cost = round(price * cost_ratio, 2)
        target = round(qty * price * rng.uniform(0.90, 1.15), 2)
        cid = chosen_custs[i]

        rows.append({
            "order_id": f"ORD-{pd.Timestamp(chosen_dates[i]).year}-{100000 + i}",
            "order_date": pd.Timestamp(chosen_dates[i]).strftime("%Y-%m-%d"),
            "customer_id": cid,
            "customer_name": cust_names[cid],
            "segment": cust_segments[cid],
            "region": reg,
            "state": states[i],
            "city": cities[i],
            "product_id": pid,
            "product_name": pname.strip(),
            "category": cat,
            "sub_category": subcat,
            "quantity": qty,
            "unit_price": price,
            "discount": round(disc, 2),
            "cost": unit_cost,
            "sales_rep": reps[i],
            "target": target,
        })

    df = pd.DataFrame(rows)

    # Inject realistic data-quality issues for the cleaning pipeline to catch:
    # 1. Missing values (~0.4% in discount, customer_name, city)
    miss_idx_disc = rng.choice(df.index, size=45, replace=False)
    df.loc[miss_idx_disc, "discount"] = np.nan
    miss_idx_city = rng.choice(df.index, size=25, replace=False)
    df.loc[miss_idx_city, "city"] = np.nan
    miss_idx_cname = rng.choice(df.index, size=20, replace=False)
    df.loc[miss_idx_cname, "customer_name"] = np.nan

    # 2. Exact duplicate rows (35 duplicates)
    dup_rows = df.sample(n=35, random_state=seed)
    df = pd.concat([df, dup_rows], ignore_index=True)

    # 3. A couple of extreme quantity outliers
    df.loc[rng.choice(df.index, size=2, replace=False), "quantity"] = [85, 110]

    df.to_csv(out_file, index=False)
    logger.info("Generated synthetic dataset with %d rows at %s", len(df), out_file)
    return df


def load_raw_data(path: Optional[Path] = None) -> pd.DataFrame:
    """Load raw CSV data, generating it first if it does not exist."""
    csv_path = path or RAW_CSV_PATH
    try:
        if not csv_path.exists():
            logger.warning("Raw CSV not found at %s. Generating synthetic dataset.", csv_path)
            return generate_synthetic_sales(output_path=csv_path)
        df = pd.read_csv(csv_path)
        logger.info("Loaded raw data: %d rows, %d columns from %s", len(df), df.shape[1], csv_path)
        return df
    except Exception as exc:
        logger.error("Failed to load raw data from %s: %s", csv_path, exc)
        raise


def save_to_sqlite(df: pd.DataFrame, db_path: Optional[Path] = None, table_name: str = "sales") -> Path:
    """Persist cleaned DataFrame to SQLite database."""
    target_db = db_path or DB_PATH
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    try:
        with sqlite3.connect(target_db) as conn:
            df.to_sql(table_name, conn, if_exists="replace", index=False)
            conn.execute(f"CREATE INDEX IF NOT EXISTS idx_order_date ON {table_name} (order_date)")
            conn.execute(f"CREATE INDEX IF NOT EXISTS idx_region ON {table_name} (region)")
            conn.execute(f"CREATE INDEX IF NOT EXISTS idx_category ON {table_name} (category)")
        logger.info("Saved %d rows to SQLite at %s (table=%s)", len(df), target_db, table_name)
        return target_db
    except Exception as exc:
        logger.error("Failed to save to SQLite %s: %s", target_db, exc)
        raise


def load_from_sqlite(db_path: Optional[Path] = None, table_name: str = "sales") -> pd.DataFrame:
    """Load cleaned sales data from SQLite."""
    target_db = db_path or DB_PATH
    try:
        with sqlite3.connect(target_db) as conn:
            df = pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
        df["order_date"] = pd.to_datetime(df["order_date"])
        return df
    except Exception as exc:
        logger.error("Failed to load from SQLite %s: %s", target_db, exc)
        raise
