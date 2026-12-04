import os
import pandas as pd

RAW_DIR = "data/raw"

# 1. Count exact rows in every CSV without loading big files into RAM
print("=== ROW COUNTS PER FILE ===")
for filename in sorted(os.listdir(RAW_DIR)):
    if not filename.endswith(".csv"):
        continue
    path = os.path.join(RAW_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        row_count = sum(1 for _ in f) - 1  # subtract 1 for the header row
    print(f"{filename}: {row_count:,} rows")

# 2. Display all columns and 3 sample rows of address.csv
print("\n=== ADDRESS.CSV COLUMNS & SAMPLE ===")
df_addr = pd.read_csv(os.path.join(RAW_DIR, "address.csv"), dtype=str, nrows=3)
print("Columns:", list(df_addr.columns))
print(df_addr.T)  # .T transposes rows/columns so nothing gets hidden with "..."

# 3. Inspect categories inside code.csv (our reference dictionary)
print("\n=== CODE.CSV CATEGORIES ===")
df_code = pd.read_csv(os.path.join(RAW_DIR, "code.csv"), dtype=str)
print(df_code["Category"].value_counts())