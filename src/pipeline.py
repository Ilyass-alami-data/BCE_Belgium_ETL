import os
import time

from extract import (
    RAW_DIR,
    extract_brussels_addresses,
    extract_codes_fr,
    extract_denominations,
    extract_enterprises,
    extract_target_activities,
)

from transform import (
    build_dim_enterprise,
    build_dim_location,
    build_dim_nace,
    build_fact_enterprise_activity,
)

PROCESSED_DIR = "data/processed"

def run_pipeline() -> None:
    """Run the full ETL: extract raw BCE CSVs, build the star schema, export clean CSVs."""
    start = time.time()

    #1. EXTRACT
    print("[1/3] Extracting raw data...")
    df_addr = extract_brussels_addresses(RAW_DIR)
    brussels_ids = set(df_addr["EntityNumber"])
    df_act = extract_target_activities(RAW_DIR, brussels_ids)
    target_ids = set(df_act["EntityNumber"])
    df_ent = extract_enterprises(RAW_DIR, target_ids)
    df_den = extract_denominations(RAW_DIR, target_ids)
    df_code = extract_codes_fr(RAW_DIR)

    #2. TRANSFORM
    print("[2/3] Building star Schema...")
    tables = {
        "dim_location": build_dim_location(df_addr, target_ids),
        "dim_nace": build_dim_nace(df_act, df_code),
        "dim_enterprise": build_dim_enterprise(df_ent, df_den, df_code),
        "fact_enterprise_activity": build_fact_enterprise_activity(df_act, df_addr)
    }

    #3. LOAD (Export to CSV)
    print("[3/3] Exporting clean tables...")
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    for name, df in tables.items():
        output_path = os.path.join(PROCESSED_DIR, f"{name}.csv")
        df.to_csv(output_path, index=False, encoding="utf-8")
        print(f"  -{name}: {len(df):,} row -> {output_path}")
    elapsed = time.time() - start
    print(f"\nPipeline completed successfully in {elapsed:.1f} seconds.")


if __name__ == "__main__":
    run_pipeline()