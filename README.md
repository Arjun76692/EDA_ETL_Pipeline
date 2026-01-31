# E-Commerce Vendor Analytics ETL Pipeline

## What This Does

Built an end-to-end automated pipeline that takes messy CSV files with millions of transaction records, cleans them, calculates business metrics, and loads everything into a MySQL database ready for analysis.

Think of it as going from "pile of receipts" → "clean database with profit margins, inventory levels, and vendor performance metrics" without touching Excel.

## The Problem I Solved

Had the Iowa Liquor Sales dataset (2.7M+ transactions) and wanted to answer business questions like:
- Which vendors are most profitable?
- Who's sitting on unsold inventory?
- What's the actual profit margin after freight costs?
- Which products have high turnover vs. dead stock?

But the raw data was spread across 4 CSV files with duplicate columns, missing values, and inconsistent vendor names. Manual cleaning would've taken days.

## How It Works

### Pipeline Architecture

```
CSV Files → Data Ingestion → SQL Cleaning & Joins → Feature Engineering → Final Fact Table
   ↓              ↓                    ↓                      ↓                  ↓
4 files     injest.py           cleaning.py              KPIs           fact_sales_summary
           (load raw)        (CTEs + joins)       (profit, margins)      (ready to query)
```

**Orchestration**: `Main.py` runs the whole thing with error handling and logging

### What Each Script Does

**1. injest.py** - Data Loading
- Reads all CSVs from `/data` folder
- Loads into MySQL as raw tables
- Logs time taken and row counts
- Handles file-not-found errors

**2. cleaning.py** - The Heavy Lifting
- **SQL Joins**: Uses 3 CTEs to combine purchases, sales, and invoice data
- **Data Cleaning**: 
  - Strips whitespace from vendor names
  - Converts volume to float
  - Handles missing values
- **Feature Engineering**: Calculates business KPIs:
  - Gross profit = Sales - Purchase cost
  - Profit margin % = (Gross profit / Sales) × 100
  - Stock turnover = Sales qty / Purchase qty
  - Unit purchase price = Total dollars / Total qty
  - Unsold inventory value = (Purchase qty - Sales qty) × Unit price
- **Null Handling**: Replaces infinities and nulls with 0
- **Output**: Creates `fact_sales_summary` table

**3. Main.py** - Orchestrator
- Runs scripts in sequence
- Captures stdout/stderr for debugging
- Has timeout protection (5 min max per step)
- Logs everything to `pipeline_execution.log`
- Exits if any step fails

## Tech Stack

- **Python**: Pandas (data manipulation), SQLAlchemy (database connections)
- **SQL**: MySQL with CTEs, window functions, aggregations
- **Database**: MySQL 8.0
- **Logging**: Python's logging module

## Dataset

**Source**: Iowa Liquor Sales (Kaggle)  
**Size**: 2.7M+ transaction records  
**Files**:
- `purchases.csv` - What vendors bought
- `sales.csv` - What customers purchased
- `purchase_prices.csv` - Pricing info
- `vendor_invoice.csv` - Freight and invoicing

## Key Metrics Calculated

For each vendor + brand combination:

| Metric | Formula | Business Value |
|--------|---------|----------------|
| Gross Profit | Sales $ - Purchase $ | Raw profitability |
| Profit Margin % | (Profit / Sales) × 100 | Efficiency metric |
| Stock Turnover | Sales qty / Purchase qty | Inventory management |
| Unsold Inventory $ | (Unsold qty) × (Unit cost) | Capital tied up |

## Sample Output

The final `fact_sales_summary` table looks like:

| Vendor | Brand | Purchase $ | Sales $ | Gross Profit | Margin % | Turnover | Unsold Value |
|--------|-------|------------|---------|--------------|----------|----------|--------------|
| ABC Liquor | Jack Daniel's | $50,000 | $75,000 | $25,000 | 33.3% | 1.2 | $5,000 |
| XYZ Wines | Barefoot | $30,000 | $42,000 | $12,000 | 28.6% | 0.9 | $8,500 |

Analyzed 50+ vendors across hundreds of brands.

## How to Run

```bash
# 1. Setup database
mysql -u root -p
CREATE DATABASE kafk_assignment;

# 2. Put your CSV files in a /data folder

# 3. Install dependencies
pip install pandas sqlalchemy pymysql numpy

# 4. Update database credentials in the scripts
# (Look for create_engine lines)

# 5. Run the pipeline
python Main.py
```

**Output**: Check `pipeline_execution.log` for status

## What I Learned

**SQL**:
- CTEs make complex joins way more readable than subqueries
- `ANY_VALUE()` in MySQL GROUP BY is useful but needs careful handling
- Star schema design (fact table + dimension tables concept)

**Python**:
- subprocess module for orchestration
- Error handling with try/except isn't optional for pipelines
- Logging is crucial (saved me hours of debugging)

**Data Engineering**:
- Idempotency matters (pipeline should work if run twice)
- Replace infinities before doing math (division by zero is real)
- Automation >>> manual work (this pipeline runs in ~2 minutes)

## Challenges I Hit

1. **Duplicate vendor names**: "ABC Liquor " vs "ABC Liquor" (trailing space)  
   → Fixed with `.str.strip()`

2. **Division by zero**: Some vendors had purchases but no sales  
   → Used `.replace(0, np.nan)` before division

3. **Memory issues**: 2.7M rows crashed on first try  
   → Switched to chunk-based processing (not shown in current version)

## Future Improvements

- **Incremental loading**: Currently replaces entire tables (not scalable)
- **Data validation**: Add checks for negative profits, impossible margins
- **Partitioning**: Partition by date for faster queries
- **Airflow integration**: Schedule daily runs
- **Data quality dashboard**: Track null rates, duplicate counts over time
- **Add more KPIs**: 
  - Days of inventory remaining
  - Vendor payment terms analysis
  - Seasonal sales trends
- **Config file**: Hard-coded DB credentials are bad practice

## Why This Matters

This is basically what every e-commerce company does:
- Ingest transaction data (from Shopify, WooCommerce, etc.)
- Join with vendor/pricing data
- Calculate business metrics
- Load into warehouse (Snowflake, BigQuery)

Just smaller scale and local MySQL instead of cloud.

The skills (ETL design, SQL optimization, error handling) transfer directly to production data pipelines.

---

**Dataset**: Iowa Liquor Sales (Kaggle)  
**Records Processed**: 2.7M+ transactions  
**Vendors Analyzed**: 50+  
**Pipeline Runtime**: ~2 minutes  
**Date**: February - April 2025
