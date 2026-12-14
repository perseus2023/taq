import wrds
import os
import random as rnd
db = wrds.Connection(wrds_username="deeperquant")

import pandas as pd
# example of saving one file
# table_name='mastm_20051202'
mast_dir='Z:/us_data/taq/mastm/'
trade_dir='Z:/us_data/taq/quotes_minute/'
#trade_dir='Z:/us_data/taq/trades/'

etf_file='Z:/us_data/taq_document/etf.xlsx'
etf_tickers=pd.read_excel(etf_file,dtype=str,sheet_name='Sheet2')['symbol_15'].tolist()
#if os.path.exists(quote_dir) == False:
#    os.makedirs(quote_dir)
if os.path.exists(trade_dir) == False:
    os.makedirs(trade_dir)
tickers=etf_tickers  # example tickers, replace with your list of tickers
print("total tickers:", len(tickers))
begin_date='20200101'
end_date='20261231'

table_file="Z:/us_data/taq_document/taqmsec_tables"
table_names=pd.read_excel(table_file+".xlsx",dtype=str)
# remove rows that are not in the format 'mastm_YYYYMMDD'
table_names = table_names[table_names['table_name'].str.match(r'cqm_\d{8}')]
# sort table_names in ascending order
table_names = table_names.sort_values(by='table_name')

#column_list="time_m,time_m_nano,ex,tr_scond,size,price,tr_corr,tr_seqnum,tr_id"
column_list='time_m,time_m_nano,ex,bid,bidsiz,ask,asksiz,qu_cond,qu_seqnum,qu_cancel,ssr,secstat_ind,qu_source'
#column_list='*'
for ticker in tickers:
    output_dir=os.path.join(trade_dir, ticker)
    if os.path.exists(output_dir) == False:
        try:
            os.makedirs(output_dir)
        except Exception as e:
            print("Error creating directory:", output_dir, "Error:", e)
            if os.path.exists(output_dir) == False:
                print("Failed to create directory:", output_dir)
                continue
            else:
                print("Directory created successfully:", output_dir)
    for it in rnd.sample(range(len(table_names['table_name'])), len(table_names['table_name'])):
        table_name = table_names['table_name'].iloc[it]
#    for table_name in table_names['table_name']:
        table_date=table_name.replace('cqm_','')
        if table_date < begin_date:
            print("Skipping table (before begin_date):", table_name)
            continue
        if table_date > end_date:
            print("Skipping table (after end_date):", table_name)
            continue
        if os.path.exists(os.path.join(output_dir, table_name+".parquet")):
            print("Skipping table (file already exists):", table_name)
            continue
        print("Processing table: "+ticker+" ", table_name)
        sqlstr="select "+column_list+" from (select "+column_list+", row_number() over (partition by ex, floor(extract(epoch from time_m)/60) order by time_m desc, time_m_nano desc nulls last, qu_seqnum desc nulls last) as minute_rank from taqmsec."+table_name+" where SYM_ROOT='"+ticker+"') as ranked_quotes where minute_rank=1 order by time_m,time_m_nano,qu_seqnum"
        table_data=db.raw_sql(sqlstr)
        try:
            print("Number of rows in table_data:", len(table_data))
            table_data.to_parquet(os.path.join(output_dir, table_name+".parquet"), index=False)
        except Exception as e:
            print("Error processing table:", table_name, "Error:", e)
            
   #     sqlstr="select "+column_list+" from taqmsec."+table_name+" where SYM_ROOT='"+ticker+"' LIMIT 400"
    #    table_data2=db.raw_sql(sqlstr)
db.close()

