import pandas as pd
from sqlalchemy import  create_engine,text
import os
import logging
import time
import numpy as np



#engine for connecting to mysql using sqlalchemy


#basic ocnfig for logging
logging.basicConfig(
    filename='logs/ingestion_db.log',
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filemode="a"
)

def create_vendor_summary(engine):
    vendor_sales_summary = pd.read_sql_query('''
        WITH Purchase_summary AS (
            SELECT 
                p.VendorNumber,
                p.VendorName,
                p.Brand,
                p.PurchasePrice,
                p.Description,
                SUM(p.Quantity) AS totalpurchasequantity,
                pp.Volume,
                pp.Price AS actual_price,
                SUM(p.Dollars) AS total_purchaseddollars
            FROM purchases p
            JOIN purchase_prices pp
                ON p.Brand = pp.Brand
            WHERE p.PurchasePrice > 0
            GROUP BY p.VendorNumber, p.VendorName, p.Brand, p.PurchasePrice, p.Description, pp.Volume, pp.Price
            ORDER BY total_purchaseddollars DESC
        ),
        Freight_summary AS (
            SELECT 
                VendorNumber,
                SUM(Freight) AS freight_cost 
            FROM vendor_invoice
            GROUP BY VendorNumber
        ),
        Sales_summary AS (
            SELECT 
                vendorno,
                brand,
                SUM(salesdollars) AS totaldollarsales,
                SUM(salesprice) AS totalsalesprice,
                SUM(salesquantity) AS totalsalesquantity,
                SUM(excisetax) AS totalexcisetax
            FROM sales
            GROUP BY vendorno, brand
        )
        SELECT 
            ps.VendorName,
            ps.VendorNumber,
            ps.Brand,
            ps.Description,
            ps.PurchasePrice,
            ps.actual_price,
            ps.Volume,
            ps.totalpurchasequantity,
            ps.total_purchaseddollars,
            ss.totaldollarsales,
            ss.totalsalesprice,
            ss.totalsalesquantity,
            ss.totalexcisetax,
            fs.freight_cost
        FROM Purchase_summary ps
        LEFT JOIN Sales_summary ss
            ON ps.VendorNumber = ss.vendorno   
            AND ps.Brand = ss.brand
        LEFT JOIN Freight_summary fs
            ON fs.VendorNumber = ps.VendorNumber
        ORDER BY ps.total_purchaseddollars DESC;
        ''',con=engine)
    return vendor_sales_summary


def clean_data(vendor_sales_summary):
    vendor_sales_summary['Volume']=vendor_sales_summary['Volume'].astype('float64')
    vendor_sales_summary['VendorName']=vendor_sales_summary['VendorName'].str.strip()
    vendor_sales_summary.fillna(0,inplace=True)
    vendor_sales_summary['gross_profit']=vendor_sales_summary['totaldollarsales']-vendor_sales_summary['total_purchaseddollars']
    vendor_sales_summary['profitmargin']=(vendor_sales_summary['gross_profit']/vendor_sales_summary['totaldollarsales'])*100
    vendor_sales_summary['stock_turnover']=vendor_sales_summary['totalsalesquantity']-vendor_sales_summary['totalpurchasequantity']
    vendor_sales_summary['salespurchaseratio']=vendor_sales_summary['totaldollarsales']/vendor_sales_summary['total_purchaseddollars']
    vendor_sales_summary.replace([np.inf, -np.inf], 0, inplace=True)
    vendor_sales_summary.fillna(0, inplace=True)

    return vendor_sales_summary

#function for injesting into db using df.to_sql using th table name and eon=engine
def injest_db(df,table_name,engine):
    df.to_sql(table_name,con=engine,if_exists='replace',index=False)


def load_raw_data():
    start=time.time()
    for file in os.listdir(path='C:\\Users\\Arjun\\Desktop\\EDA_ETL_PIPELINE\\data'):
        if '.csv' in file:
            df=pd.read_csv('C:/Users/Arjun/Desktop/EDA_ETL_PIPELINE/data/'+file)
            logging.info(f'ingesting {file} in database')
            injest_db(df,file[:-4],engine)
    end=time.time()
    total_time=(end-start)/60
    logging.info('ingestion complete')
    logging.info(f'total time taken: {total_time}')

# df_tables=pd.read_sql(text('show tables;'),con=engine)
# table_name=df_tables.iloc[:,0].tolist()

if __name__=='__main__':
    engine=create_engine('mysql+pymysql://root:1234@localhost:3306/kafk_assignment',
                     echo=False)
    con=engine

    logging.info('creating vendor sumary table>>>>>>>')
    summary_df=create_vendor_summary(con)
    logging.info(summary_df.head())

    logging.info('cleaning data>>>>>>>')
    clean_df=clean_data(summary_df)
    logging.info(clean_df.head())

    logging.info('ingesting data>>>>>')
    injest_db(clean_df,'vendor_sales_summary',con)
    logging.info('injestion complete>>>>>>')