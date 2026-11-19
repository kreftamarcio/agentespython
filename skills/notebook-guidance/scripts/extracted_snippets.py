#!/usr/bin/env python3
"""Snippets Python extraídos da skill notebook-guidance"""

# --- Snippet #1 ---
# Initialize BigFrames and load %%bqsql magics
import bigframes
import bigframes.pandas as bpd
%load_ext bigframes

# --- Snippet #2 ---
%%bqsql df_sample
SELECT * FROM `project.dataset.table` LIMIT 10

