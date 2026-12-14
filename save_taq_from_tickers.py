import wrds
import os
db = wrds.Connection(wrds_username="deeperquant")

import pandas as pd
# example of saving one file
# table_name='mastm_20051202'
mast_dir='Z:/us_data/taq/mastm/'
quote_dir='Z:/us_data/taq/quotes/'
trade_dir='Z:/us_data/taq/trades/'
if os.path.exists(quote_dir) == False:
    os.makedirs(quote_dir)
if os.path.exists(trade_dir) == False:
    os.makedirs(trade_dir)
tickers=['AAPL', 'MSFT', 'GOOG','VOO']  # example tickers, replace with your list of tickers
begin_date='2020-01-01'
end_date='2026-12-31'

table_file="Z:/us_data/taq_document/taqmsec_tables"
table_names=pd.read_excel(table_file+".xlsx",dtype=str)
# remove rows that are not in the format 'mastm_YYYYMMDD'
table_names = table_names[table_names['table_name'].str.match(r'mastm_\d{8}')]
# sort table_names in ascending order
table_names = table_names.sort_values(by='table_name')

for table_name in table_names['table_name']:
   # only process table_name in the format 'mastm_YYYYMMDD' and after 2020-01-01
    if not table_name.startswith('mastm_'):
        print("Skipping table (does not start with 'mastm_'):", table_name)
        continue
    if len(table_name) != 14:
        print("Skipping table (incorrect length):", table_name)
        continue
    if table_name[6:14] <= '20170101':
        print("Skipping table (before 2020-01-01):", table_name)
        continue
    if os.path.exists(trade_dir+table_name+".xlsx"):
        print("Skipping table (file already exists):", table_name)
        continue
    print("Processing table:", table_name)
    sqlstr="select "+column_list+" from taqmsec."+table_name
    table_data=db.raw_sql(sqlstr)
  #  table_data = table_data.astype(str)
  # only set type of column cusip
    table_data['cusip'] = table_data['cusip'].astype(str)
    table_data.to_excel(trade_dir+table_name+".xlsx",index=False)
