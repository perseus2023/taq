# -*- coding: utf-8 -*-
"""
Created on Tue Mar  3 12:17:41 2026

@author: Huang
"""

import wrds
db = wrds.Connection(wrds_username="deeperquant")
output_dir="Z:/us_data/taq_document"
# 看你账号能访问哪些 library/schema


# 列出 taqmsec 下所有表
tables = db.list_tables(library="taqmsec")
print(tables)
# save as excel 
import pandas as pd
tables_df=pd.DataFrame(tables,columns=['table_name'])
tables_df.to_excel(output_dir+"/taqmsec_tables.xlsx",index=False)
db.close()

table_name='mastm_20051208'
#sqlstr="select * from taqmsec."+table_name+" LIMIT 1"
sqlstr="select count (*) from taqmsec."+table_name+" LIMIT 1"
table_data=db.raw_sql(sqlstr)

#col_list = cols['column_name'].tolist()
#tables2 = [table for table in tables if not table[-4:].isdigit()]
