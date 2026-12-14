import wrds
import os
db = wrds.Connection(wrds_username="deeperquant")
import pandas as pd
# table_name='ctm_20181002'
# output_dir='Z:/us_data/taq/trials/'
# if os.path.exists(output_dir) == False:
#     os.makedirs(output_dir)
# column_list="time_m,time_m_nano,ex,tr_scond,size,price,tr_corr,tr_seqnum,tr_id"
# sqlstr="select "+column_list+" from taqmsec."+table_name+" where SYM_ROOT='AAPL'"
# #sqlstr="select "+column_list+" from taqmsec."+table_name
# table_data=db.raw_sql(sqlstr)
# table_data.to_csv(os.path.join(output_dir, table_name+".csv"), index=False)

table_name='cqm_20181002'
output_dir='Z:/us_data/taq/trials/'
if os.path.exists(output_dir) == False:
    os.makedirs(output_dir)
#column_list="time_m,time_m_nano,ex,tr_scond,size,price,tr_corr,tr_seqnum,tr_id"
#column_list='*'
column_list='time_m,time_m_nano,ex,bid,bidsiz,ask,asksiz,qu_cond,qu_seqnum,qu_cancel,ssr,secstat_ind,qu_source'
sqlstr="select "+column_list+" from taqmsec."+table_name+" where SYM_ROOT='AAPL' LIMIT 100"
#sqlstr="select "+column_list+" from taqmsec."+table_name
table_data=db.raw_sql(sqlstr)
table_data.to_csv(os.path.join(output_dir, table_name+".csv"), index=False)
db.close()
