import pandas as pd
import os
output_dir='Z:/us_data/taq_document/'
stock_file='Z:/us_data/refinitive_qai/datastream/universe/1999-12-31_2025-09-30_total_universe_2025_valid.xlsx'
sp500_file='E:/us_data/stock_lists/2000_2025_500_stocks.xlsx'
master_dir='Z:/us_data/taq/mastm/'
master2020='mastm_20191231.xlsx'
master2021='mastm_20201231.xlsx'
master2022='mastm_20211231.xlsx'
master2023='mastm_20221230.xlsx'
master2024='mastm_20231229.xlsx'
master2025='mastm_20241231.xlsx'

stock_file_data=pd.read_excel(stock_file,dtype=str)
sp500_file_data=pd.read_excel(sp500_file,dtype=str)
master2020_data=pd.read_excel(os.path.join(master_dir, master2020),dtype=str)
master2021_data=pd.read_excel(os.path.join(master_dir, master2021),dtype=str)
master2022_data=pd.read_excel(os.path.join(master_dir, master2022),dtype=str)
master2023_data=pd.read_excel(os.path.join(master_dir, master2023),dtype=str)
master2024_data=pd.read_excel(os.path.join(master_dir, master2024),dtype=str)
master2025_data=pd.read_excel(os.path.join(master_dir, master2025),dtype=str)

all_master=master2020_data[['symbol_15','cusip','sec_type']]
all_master=pd.concat([all_master, master2021_data[['symbol_15','cusip','sec_type']]])
all_master=pd.concat([all_master, master2022_data[['symbol_15','cusip','sec_type']]])
all_master=pd.concat([all_master, master2023_data[['symbol_15','cusip','sec_type']]])
all_master=pd.concat([all_master, master2024_data[['symbol_15','cusip','sec_type']]])
all_master=pd.concat([all_master, master2025_data[['symbol_15','cusip','sec_type']]])
all_master=all_master.drop_duplicates().reset_index(drop=True)
all_master=all_master[all_master['sec_type'].isin(['A'])]

sp500_data=sp500_file_data[['security','begin_year']]
sp500_data=sp500_data[sp500_data['begin_year'].isin(['2020','2021','2022','2023','2024','2025'])]
sp500_data=sp500_data.drop_duplicates().reset_index(drop=True)

sp500_data=pd.merge(sp500_data,stock_file_data[['id','Cusip']],left_on='security',right_on='id',how='left')

sp500_data['cusip8'] = sp500_data['Cusip'].str.strip().str.upper().str[:8]
all_master['cusip8'] = all_master['cusip'].str.strip().str.upper().str[:8]

sp500_data = pd.merge(sp500_data,all_master,on='cusip8',how='left')
sp500_data=sp500_data[['security','symbol_15','cusip']]
#drop rows where 'symbol_15' is NaN
sp500_data=sp500_data.dropna(subset=['symbol_15'])
#sp500_data=pd.merge(sp500_data,all_master,left_on='Cusip',right_on='cusip',how='left')
sp500_data=sp500_data.drop_duplicates().reset_index(drop=True)
sp500_data.to_excel(os.path.join(output_dir, 'sp500_stocks.xlsx'), index=False)

