import os
import random as rnd
import re
import tempfile
import time

import pandas as pd
import wrds


trade_dir='Z:/us_data/taq/quotes_minute/'
etf_file='Z:/us_data/taq_document/etf.xlsx'
table_file='Z:/us_data/taq_document/taqmsec_tables.xlsx'
begin_date='20200101'
end_date='20261231'
batch_size=3

column_list='time_m,time_m_nano,ex,bid,bidsiz,ask,asksiz,qu_cond,qu_seqnum,qu_cancel,ssr,secstat_ind,qu_source'
column_names=column_list.split(',')
sort_columns=['time_m', 'time_m_nano', 'qu_seqnum']


def minute_sql(table_name):
    if not re.fullmatch(r'cqm_\d{8}', table_name):
        raise ValueError("Invalid quotes table: "+table_name)
    # Return the sequence as text so pandas cannot round it in a batch with NULLs.
    output_columns=column_list.replace('qu_seqnum', 'qu_seqnum::text as qu_seqnum')
    return f"""
        select sym_root, {output_columns}
        from (
            select sym_root, {column_list},
                   row_number() over (
                       partition by sym_root, ex, floor(extract(epoch from time_m)/60)
                       order by time_m desc, time_m_nano desc nulls last,
                                qu_seqnum desc nulls last
                   ) as minute_rank
            from taqmsec.{table_name}
            where sym_root in %(tickers)s
        ) as ranked_quotes
        where minute_rank=1
    """


def split_quotes(table_data):
    table_data['qu_seqnum']=pd.array(table_data['qu_seqnum'], dtype='Int64')
    symbols=table_data['sym_root'].str.rstrip()
    return {
        ticker: ticker_data[column_names].sort_values(sort_columns)
        for ticker, ticker_data in table_data.groupby(symbols, sort=False)
    }


def save_quotes(ticker_data, output_file):
    # Stage next to the destination. On Windows rename refuses to replace an existing file.
    with tempfile.NamedTemporaryFile(dir=os.path.dirname(output_file), suffix='.tmp', delete=False) as temp_file:
        temp_path=temp_file.name
    try:
        ticker_data.to_parquet(temp_path, index=False)
        os.rename(temp_path, output_file)
    except FileExistsError:
        print("Skipping file (already exists):", output_file)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


def download_quotes(db, tickers, table_names):
    output_dirs={}
    existing_files={}
    failed=0
    for ticker in tickers:
        output_dir=os.path.join(trade_dir, ticker)
        try:
            os.makedirs(output_dir, exist_ok=True)
            with os.scandir(output_dir) as entries:
                existing_files[ticker]={entry.name for entry in entries if entry.name.endswith('.parquet')}
            output_dirs[ticker]=output_dir
        except OSError as e:
            failed+=1
            print("Error opening directory:", output_dir, "Error:", e)

    for table_name in rnd.sample(table_names, len(table_names)):
        file_name=table_name+".parquet"
        missing=[ticker for ticker in output_dirs if file_name not in existing_files[ticker]]
        if not missing:
            continue

        sqlstr=minute_sql(table_name)
        for start in range(0, len(missing), batch_size):
            ticker_batch=missing[start:start+batch_size]
            print("Processing table:", table_name, ticker_batch, flush=True)
            start_time=time.perf_counter()
            try:
                table_data=db.raw_sql(sqlstr, params={'tickers': tuple(ticker_batch)}, chunksize=None)
                query_time=time.perf_counter()
                ticker_tables=split_quotes(table_data)
                empty=table_data[column_names].iloc[:0]
            except Exception as e:
                failed+=len(ticker_batch)
                print("Error querying table:", table_name, ticker_batch, "Error:", e)
                continue

            for ticker in ticker_batch:
                output_file=os.path.join(output_dirs[ticker], file_name)
                try:
                    save_quotes(ticker_tables.get(ticker, empty), output_file)
                except Exception as e:
                    failed+=1
                    print("Error saving file:", output_file, "Error:", e)
            save_time=time.perf_counter()-query_time
            print(f"Rows: {len(table_data)}, query/download: {query_time-start_time:.2f}s, split/save: {save_time:.2f}s", flush=True)
    return failed


if __name__ == '__main__':
    etf_tickers=pd.read_excel(etf_file, dtype=str, sheet_name='Sheet2')['symbol_15']
    tickers=etf_tickers.dropna().str.strip()
    tickers=tickers[tickers.ne('')].drop_duplicates().tolist()
    print("total tickers:", len(tickers))

    table_names=pd.read_excel(table_file, dtype=str)['table_name']
    table_names=table_names[table_names.str.fullmatch(r'cqm_\d{8}', na=False)]
    table_dates=table_names.str[4:]
    table_names=table_names[table_dates.between(begin_date, end_date)]
    table_names=table_names.drop_duplicates().sort_values().tolist()

    db=wrds.Connection(wrds_username="deeperquant")
    try:
        failed=download_quotes(db, tickers, table_names)
    finally:
        db.close()
    if failed:
        raise SystemExit(f"{failed} failed entries. Rerun to retry missing files.")
