import pandas as pd
from sqlalchemy import  create_engine,text
import os
import logging
import time

#engine for connecting to mysql using sqlalchemy
engine=create_engine('mysql+pymysql://root:1234@localhost:3306/kafk_assignment',
                     echo=False)


#basic ocnfig for logging
logging.basicConfig(
    filename='logs/ingestion_db.log',
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filemode="a"
)

#cursor object
#cursor=engine.connect()
#use only when executing and low level operation irrespive of the logic when alterng the table schema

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

df_tables=pd.read_sql(text('show tables;'),con=engine)
table_name=df_tables.iloc[:,0].tolist()


# for name in table_name:
#     print('*'*50)
#     print(f"count of records for {name} :" ,pd.read_sql(f'select count(*) as count from {name}',con=engine)['count'].values[0])
#     display(pd.read_sql(text(f'select * from {name} limit 5'),con=engine))
#this was donw for initial testing


if __name__=='__main__':
    load_raw_data()