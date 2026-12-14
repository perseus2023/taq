import wrds
import os
db = wrds.Connection(wrds_username="deeperquant")

import pandas as pd
# example of saving one file
# table_name='mastm_20051202'
mast_dir='Z:/us_data/taq/mastm/'
#quote_dir='Z:/us_data/taq/quotes/'
trade_dir='Z:/us_data/taq/trades/'
#if os.path.exists(quote_dir) == False:
#    os.makedirs(quote_dir)
if os.path.exists(trade_dir) == False:
    os.makedirs(trade_dir)
tickers=['AAPL', 'MSFT', 'GOOG','VOO']  # example tickers, replace with your list of tickers
begin_date='20200101'
end_date='20261231'

table_file="Z:/us_data/taq_document/taqmsec_tables"
table_names=pd.read_excel(table_file+".xlsx",dtype=str)
# remove rows that are not in the format 'mastm_YYYYMMDD'
table_names = table_names[table_names['table_name'].str.match(r'ctm_\d{8}')]
# sort table_names in ascending order
table_names = table_names.sort_values(by='table_name')

column_list="time_m,time_m_nano,ex,tr_scond,size,price,tr_corr,tr_seqnum,tr_id"
for ticker in tickers:
    output_dir=os.path.join(trade_dir, ticker)
    if os.path.exists(output_dir) == False:
        os.makedirs(output_dir)
    for table_name in table_names['table_name']:
        table_date=table_name.replace('ctm_','')
        if table_date < begin_date:
            print("Skipping table (before begin_date):", table_name)
            continue
        if table_date > end_date:
            print("Skipping table (after end_date):", table_name)
            continue
        if os.path.exists(os.path.join(output_dir, table_name+".csv")):
            print("Skipping table (file already exists):", table_name)
            continue
        print("Processing table:", table_name)
        sqlstr="select "+column_list+" from taqmsec."+table_name+" where SYM_ROOT='"+ticker+"'"
        table_data=db.raw_sql(sqlstr)
        table_data.to_csv(os.path.join(output_dir, table_name+".csv"), index=False)
db.close()

