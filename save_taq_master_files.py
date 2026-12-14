
import wrds
import os
db = wrds.Connection(wrds_username="deeperquant")

import pandas as pd
# example of saving one file
# table_name='mastm_20051202'
output_dir='Z:/us_data/taq/'
# sqlstr="select * from taqmsec."+table_name
# table_data=db.raw_sql(sqlstr)
# # force every cell to be written as a string
# table_data = table_data.astype(str)
# table_data.to_excel(output_dir+table_name+".xlsx",index=False)
# save all master tables after 2020-01-01
table_file="Z:/us_data/taq_document/taqmsec_tables"
table_names=pd.read_excel(table_file+".xlsx",dtype=str)
# remove rows that are not in the format 'mastm_YYYYMMDD'
table_names = table_names[table_names['table_name'].str.match(r'mastm_\d{8}')]
column_list='date,symbol_15,sec_desc,cusip,sec_type,cta_symbol,uot,round_lot,shares_outstanding'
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
    if os.path.exists(output_dir+table_name+".xlsx"):
        print("Skipping table (file already exists):", table_name)
        continue
    print("Processing table:", table_name)
    sqlstr="select "+column_list+" from taqmsec."+table_name
    table_data=db.raw_sql(sqlstr)
  #  table_data = table_data.astype(str)
  # only set type of column cusip
    table_data['cusip'] = table_data['cusip'].astype(str)
    table_data.to_excel(output_dir+table_name+".xlsx",index=False)