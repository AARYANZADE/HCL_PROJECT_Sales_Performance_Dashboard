# Data Dictionary & KPI Definitions

## 1. Dataset Overview
The dataset contains ~20,000 synthetic order lines spanning two full calendar years (2024–2025). Synthetic data was generated with a fixed random seed (`42`) to model realistic retail/B2B seasonality (November–December peaks), star products, regional margin pressure, and common data-quality issues (missing values, duplicates, and quantity outliers) for the cleaning pipeline to resolve.

## 2. Column Definitions

| Column | Type | Source | Description |
| :--- | :--- | :--- | :--- |
| `order_id` | TEXT | Raw | Unique order identifier (`ORD-YYYY-XXXXXX`) |
| `order_date` | DATE | Raw | Order placement date (`YYYY-MM-DD`) |
| `customer_id` | TEXT | Raw | Unique customer identifier (`CUST-XXXX`) |
| `customer_name` | TEXT | Raw | Customer full name (missing values filled with `Unknown Customer`) |
| `segment` | TEXT | Raw | Customer segment (`Consumer`, `Corporate`, `Home Office`) |
| `region` | TEXT | Raw | Sales region (`West`, `East`, `Central`, `South`) |
| `state` | TEXT | Raw | US state |
| `city` | TEXT | Raw | City (missing values filled with `Unknown`) |
| `product_id` | TEXT | Raw | Product SKU identifier |
| `product_name` | TEXT | Raw | Product display name |
| `category` | TEXT | Raw | Top-level category (`Technology`, `Furniture`, `Office Supplies`) |
| `sub_category` | TEXT | Raw | Product sub-category |
| `quantity` | INTEGER | Raw | Units ordered (capped at 99.9th percentile during cleaning) |
| `unit_price` | REAL | Raw | List price per unit ($) |
| `discount` | REAL | Raw | Discount rate (`0.00` to `0.80`; missing values filled with `0.0`) |
| `cost` | REAL | Raw | Unit cost ($) |
| `sales_rep` | TEXT | Raw | Assigned sales representative |
| `target` | REAL | Raw | Revenue target for the order line ($) |
| `revenue` | REAL | Derived | Net revenue after discount |
| `total_cost` | REAL | Derived | Total cost of goods sold |
| `profit` | REAL | Derived | Net profit |
| `margin_pct` | REAL | Derived | Profit margin percentage |
| `year` | INTEGER | Derived | Calendar year |
| `quarter` | TEXT | Derived | Calendar quarter (e.g., `2024Q1`) |
| `month` | TEXT | Derived | Year-month (`YYYY-MM`) |

## 3. KPI Definition Table

| KPI | Formula | Interpretation |
| :--- | :--- | :--- |
| **Total Revenue** | `SUM(quantity * unit_price * (1 - discount))` | Net sales after discounts |
| **Total Cost** | `SUM(quantity * cost)` | Direct cost of units sold |
| **Total Profit** | `Total Revenue - Total Cost` | Gross profit earned |
| **Profit Margin %** | `(Total Profit / Total Revenue) * 100` | Profitability per dollar of net sales |
| **Total Orders** | `COUNT(DISTINCT order_id)` | Unique orders placed |
| **Units Sold** | `SUM(quantity)` | Total physical units shipped |
| **Average Order Value (AOV)** | `Total Revenue / Total Orders` | Average revenue per order |
| **Target Attainment %** | `(Total Revenue / SUM(target)) * 100` | Progress against sales quota |
| **MoM Growth %** | `((Current Month - Prior Month) / Prior Month) * 100` | Short-term momentum |
| **YoY Growth %** | `((Current Year - Prior Year) / Prior Year) * 100` | Annual growth rate |
