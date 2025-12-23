import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
import logging
import sys

# 1. Setup Logging for the Master Script to capture
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def get_engine():
    """Creates a database connection engine."""
    return create_engine("mysql+pymysql://root:1234@localhost:3306/kafk_assignment")

def clean_and_transform():
    engine = get_engine()
    logging.info("Starting Data Transformation and Cleaning...")

    # 2. Advanced SQL Join (Your CTE Logic)
    # This creates a consolidated view of Sales, Purchases, and Invoices
    query = text("""
    WITH cte1 AS (
        SELECT p.vendornumber, p.vendorname, p.brand,
               ANY_VALUE(p.description) AS description,
               ANY_VALUE(p.purchaseprice) AS purchaseprice,
               ANY_VALUE(pp.volume) AS volume,
               ANY_VALUE(pp.price) AS actualprice,
               SUM(p.quantity) AS totalpurchasequantity, 
               SUM(p.dollars) AS totalpurchasedollars
        FROM purchases p
        JOIN purchase_prices pp ON p.brand = pp.brand
        GROUP BY p.vendornumber, p.vendorname, p.brand
    ),
    cte2 AS (                       
        SELECT vendorno, brand,
               SUM(salesdollars) AS totalsalesdollars,
               SUM(salesprice) AS totalsalesprice,
               SUM(salesquantity) AS totalsalesquantity,
               SUM(excisetax) AS totalexcisetax
        FROM sales 
        GROUP BY vendorno, brand
    ),
    cte3 AS (
        SELECT VENDORNUMBER, 
               ANY_VALUE(quantity) AS vendor_quantity,
               ANY_VALUE(dollars) AS vendor_dollar,    
               ANY_VALUE(freight) AS freight
        FROM vendor_invoice 
        GROUP BY vendornumber
    )
    SELECT c1.*, 
           c2.totalsalesdollars, c2.totalsalesprice, c2.totalsalesquantity, c2.totalexcisetax,
           c3.vendor_quantity, c3.vendor_dollar, c3.freight
    FROM cte1 c1 
    JOIN cte2 c2 ON c1.vendornumber = c2.vendorno AND c1.brand = c2.brand
    JOIN cte3 c3 ON c1.vendornumber = c3.vendornumber;
    """)

    try:
        df = pd.read_sql_query(query, con=engine)
        logging.info(f"Successfully joined tables. Initial shape: {df.shape}")

        # 3. Data Cleaning
        df['vendorname'] = df['vendorname'].str.strip()
        df['volume'] = df['volume'].astype('float64')
        
        # 4. Feature Engineering (Business KPIs)
        logging.info("Calculating Business Metrics...")
        df['gross_profit'] = df['totalsalesdollars'] - df['totalpurchasedollars']
        
        # Handling division by zero for ratios
        df['profitmargin'] = (df['gross_profit'] / df['totalsalesdollars'].replace(0, np.nan)) * 100
        df['totalstockturnover'] = df['totalsalesquantity'] / df['totalpurchasequantity'].replace(0, np.nan)
        
        # Inventory Health Metrics
        df['unitpurchaseprice'] = df['totalpurchasedollars'] / df['totalpurchasequantity'].replace(0, np.nan)
        df['unsold_inventory'] = df['totalpurchasequantity'] - df['totalsalesquantity']
        df['unsold_inventory_value'] = df['unsold_inventory'] * df['unitpurchaseprice']

        # 5. Handling Nulls/Infinities after calculations
        df.replace([np.inf, -np.inf], 0, inplace=True)
        df.fillna(0, inplace=True)

        # 6. Save the 'Golden Record' back to SQL
        # This table will be the source for all future BI reports
        logging.info("Exporting cleaned data to 'fact_sales_summary' table...")
        df.to_sql('fact_sales_summary', con=engine, if_exists='replace', index=False)
        
        logging.info("Cleaning and Transformation complete.")
        return True

    except Exception as e:
        logging.error(f"Pipeline failed at Cleaning step: {e}")
        return False

if __name__ == "__main__":
    clean_and_transform()
import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
import logging
import sys

# 1. Setup Logging for the Master Script to capture
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def get_engine():
    """Creates a database connection engine."""
    return create_engine("mysql+pymysql://root:1234@localhost:3306/kafk_assignment")

def clean_and_transform():
    engine = get_engine()
    logging.info("Starting Data Transformation and Cleaning...")

    # 2. Advanced SQL Join (Your CTE Logic)
    # This creates a consolidated view of Sales, Purchases, and Invoices
    query = text("""
    WITH cte1 AS (
        SELECT p.vendornumber, p.vendorname, p.brand,
               ANY_VALUE(p.description) AS description,
               ANY_VALUE(p.purchaseprice) AS purchaseprice,
               ANY_VALUE(pp.volume) AS volume,
               ANY_VALUE(pp.price) AS actualprice,
               SUM(p.quantity) AS totalpurchasequantity, 
               SUM(p.dollars) AS totalpurchasedollars
        FROM purchases p
        JOIN purchase_prices pp ON p.brand = pp.brand
        GROUP BY p.vendornumber, p.vendorname, p.brand
    ),
    cte2 AS (                       
        SELECT vendorno, brand,
               SUM(salesdollars) AS totalsalesdollars,
               SUM(salesprice) AS totalsalesprice,
               SUM(salesquantity) AS totalsalesquantity,
               SUM(excisetax) AS totalexcisetax
        FROM sales 
        GROUP BY vendorno, brand
    ),
    cte3 AS (
        SELECT VENDORNUMBER, 
               ANY_VALUE(quantity) AS vendor_quantity,
               ANY_VALUE(dollars) AS vendor_dollar,    
               ANY_VALUE(freight) AS freight
        FROM vendor_invoice 
        GROUP BY vendornumber
    )
    SELECT c1.*, 
           c2.totalsalesdollars, c2.totalsalesprice, c2.totalsalesquantity, c2.totalexcisetax,
           c3.vendor_quantity, c3.vendor_dollar, c3.freight
    FROM cte1 c1 
    JOIN cte2 c2 ON c1.vendornumber = c2.vendorno AND c1.brand = c2.brand
    JOIN cte3 c3 ON c1.vendornumber = c3.vendornumber;
    """)

    try:
        df = pd.read_sql_query(query, con=engine)
        logging.info(f"Successfully joined tables. Initial shape: {df.shape}")

        # 3. Data Cleaning
        df['vendorname'] = df['vendorname'].str.strip()
        df['volume'] = df['volume'].astype('float64')
        
        # 4. Feature Engineering (Business KPIs)
        logging.info("Calculating Business Metrics...")
        df['gross_profit'] = df['totalsalesdollars'] - df['totalpurchasedollars']
        
        # Handling division by zero for ratios
        df['profitmargin'] = (df['gross_profit'] / df['totalsalesdollars'].replace(0, np.nan)) * 100
        df['totalstockturnover'] = df['totalsalesquantity'] / df['totalpurchasequantity'].replace(0, np.nan)
        
        # Inventory Health Metrics
        df['unitpurchaseprice'] = df['totalpurchasedollars'] / df['totalpurchasequantity'].replace(0, np.nan)
        df['unsold_inventory'] = df['totalpurchasequantity'] - df['totalsalesquantity']
        df['unsold_inventory_value'] = df['unsold_inventory'] * df['unitpurchaseprice']

        # 5. Handling Nulls/Infinities after calculations
        df.replace([np.inf, -np.inf], 0, inplace=True)
        df.fillna(0, inplace=True)

        # 6. Save the 'Golden Record' back to SQL
        # This table will be the source for all future BI reports
        logging.info("Exporting cleaned data to 'fact_sales_summary' table...")
        df.to_sql('fact_sales_summary', con=engine, if_exists='replace', index=False)
        
        logging.info("Cleaning and Transformation complete.")
        return True

    except Exception as e:
        logging.error(f"Pipeline failed at Cleaning step: {e}")
        return False

if __name__ == "__main__":
    clean_and_transform()