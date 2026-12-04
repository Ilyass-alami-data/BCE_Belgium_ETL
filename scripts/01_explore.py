import os
import pandas as pd

RAW_DIR = "data/raw"

# 1. Quick preview of every CSV file (first 5 rows only to protect RAM)
for filename in sorted(os.listdir(RAW_DIR)):
    if not filename.endswith(".csv"):
        continue
    path = os.path.join(RAW_DIR, filename)
    size_mb = os.path.getsize(path) / (1024 * 1024)
    print(f"\n=== {filename} ({size_mb:.2f} MB) ===")
    df_sample = pd.read_csv(path, dtype=str, nrows=5)
    print(df_sample)

# 2. Full quality check on enterprise.csv (87 MB, fast to load)
print("\n========== DIAGNOSTIC: enterprise.csv ==========")
df_ent = pd.read_csv(os.path.join(RAW_DIR, "enterprise.csv"), dtype=str)
print("Shape (rows, cols):", df_ent.shape)
print("\nMissing values per column:")
print(df_ent.isna().sum())
print("\nUnique values in Status:")
print(df_ent["Status"].value_counts(dropna=False))
print("\nUnique values in TypeOfEnterprise:")
print(df_ent["TypeOfEnterprise"].value_counts(dropna=False))