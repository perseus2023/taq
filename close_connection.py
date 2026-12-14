# -*- coding: utf-8 -*-
"""
Created on Thu Dec 10 03:53:03 2026

@author: Huang
"""

import wrds
import os
import random as rnd
db = wrds.Connection(wrds_username="deeperquant")

sessions = db.raw_sql("""
    SELECT
        pid,
        application_name,
        client_addr,
        backend_start,
        state,
        state_change,
        pg_backend_pid() = pid AS is_current,
        LEFT(query, 100) AS query
    FROM pg_stat_activity
    WHERE usename = current_user
    ORDER BY backend_start
""")

print(sessions.to_string(index=False))


result = db.raw_sql("""
    SELECT pid, pg_terminate_backend(pid) AS terminated
    FROM pg_stat_activity
    WHERE usename = current_user
      AND pid IN (2536346, 2537387, 2537495, 2537548)
      AND pid <> pg_backend_pid()
""")

print(result)