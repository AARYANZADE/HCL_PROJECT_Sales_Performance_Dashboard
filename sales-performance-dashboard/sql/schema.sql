-- SQLite schema for the cleaned sales table
CREATE TABLE IF NOT EXISTS sales (
    order_id TEXT NOT NULL,
    order_date DATE NOT NULL,
    customer_id TEXT NOT NULL,
    customer_name TEXT,
    segment TEXT,
    region TEXT,
    state TEXT,
    city TEXT,
    product_id TEXT NOT NULL,
    product_name TEXT,
    category TEXT,
    sub_category TEXT,
    quantity INTEGER NOT NULL,
    unit_price REAL NOT NULL,
    discount REAL NOT NULL,
    cost REAL NOT NULL,
    sales_rep TEXT,
    target REAL,
    revenue REAL,
    total_cost REAL,
    profit REAL,
    margin_pct REAL,
    year INTEGER,
    quarter TEXT,
    month TEXT,
    month_num INTEGER,
    month_name TEXT,
    weekday TEXT
);

CREATE INDEX IF NOT EXISTS idx_order_date ON sales (order_date);
CREATE INDEX IF NOT EXISTS idx_region ON sales (region);
CREATE INDEX IF NOT EXISTS idx_category ON sales (category);
