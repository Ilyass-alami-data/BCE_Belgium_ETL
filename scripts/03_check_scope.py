import os
import pandas as pd

RAW_DIR = "data/raw"

# 1. Decode key reference tables in French from code.csv
df_code = pd.read_csv(os.path.join(RAW_DIR, "code.csv"), dtype=str)
df_code_fr = df_code[df_code["Language"] == "FR"]

for cat in ["TypeOfEnterprise", "TypeOfAddress", "TypeOfDenomination", "Classification"]:
    print(f"\n=== {cat} (FR) ===")
    print(df_code_fr[df_code_fr["Category"] == cat][["Code", "Description"]].to_string(index=False))

# 2. Find enterprises with a registered office (REGO) in Brussels (Zipcode 1000-1299)
print("\n=== BRUSSELS ENTERPRISES (REGO) ===")
df_addr = pd.read_csv(
    os.path.join(RAW_DIR, "address.csv"),
    usecols=["EntityNumber", "TypeOfAddress", "CountryFR", "Zipcode", "MunicipalityFR"],
    dtype=str,
)
is_belgium = df_addr["CountryFR"].isna()
is_brussels_zip = df_addr["Zipcode"].str.fullmatch(r"1[0-2]\d{2}", na=False)
df_bxl = df_addr[(df_addr["TypeOfAddress"] == "REGO") & is_belgium & is_brussels_zip]

bxl_entities = set(df_bxl["EntityNumber"])
print(f"Unique Brussels enterprises (REGO): {len(bxl_entities):,}")
print("\nTop 10 Brussels municipalities:")
print(df_bxl["MunicipalityFR"].value_counts().head(10))

# 3. Scan activity.csv (34M rows) in chunks for Brussels MAIN activities
print("\n=== SCANNING ACTIVITY.CSV IN CHUNKS (takes ~20-30s) ===")
nace_versions = {}
construction_2025, real_estate_2025 = set(), set()
construction_2008, real_estate_2008 = set(), set()

chunks = pd.read_csv(
    os.path.join(RAW_DIR, "activity.csv"),
    usecols=["EntityNumber", "NaceVersion", "NaceCode", "Classification"],
    dtype=str,
    chunksize=500_000,
)

for chunk in chunks:
    sub = chunk[(chunk["Classification"] == "MAIN") & (chunk["EntityNumber"].isin(bxl_entities))]
    if sub.empty:
        continue

    for ver, grp in sub.groupby("NaceVersion"):
        nace_versions.setdefault(ver, set()).update(grp["EntityNumber"])

    sub_2025 = sub[sub["NaceVersion"] == "2025"]
    construction_2025.update(sub_2025[sub_2025["NaceCode"].str.startswith(("41", "42", "43"), na=False)]["EntityNumber"])
    real_estate_2025.update(sub_2025[sub_2025["NaceCode"].str.startswith("68", na=False)]["EntityNumber"])

    sub_2008 = sub[sub["NaceVersion"] == "2008"]
    construction_2008.update(sub_2008[sub_2008["NaceCode"].str.startswith(("41", "42", "43"), na=False)]["EntityNumber"])
    real_estate_2008.update(sub_2008[sub_2008["NaceCode"].str.startswith("68", na=False)]["EntityNumber"])

print("\nBrussels enterprises with a MAIN activity by NACE version:")
for ver, ents in sorted(nace_versions.items()):
    print(f"  NACE {ver}: {len(ents):,} enterprises")

print(f"\nNACE 2025 -> Construction (41/42/43): {len(construction_2025):,} | Real Estate (68): {len(real_estate_2025):,}")
print(f"NACE 2008 -> Construction (41/42/43): {len(construction_2008):,} | Real Estate (68): {len(real_estate_2008):,}")