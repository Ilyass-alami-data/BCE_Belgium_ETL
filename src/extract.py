import os
import pandas as pd

RAW_DIR = "data/raw"
TARGET_NACE_PREFIXES = ("41", "42", "43", "68")


def extract_brussels_addresses(raw_dir: str = RAW_DIR) -> pd.DataFrame:
    """Load registered office (REGO) addresses located in Brussels (Zipcode 1000-1299)."""
    path = os.path.join(raw_dir, "address.csv")
    df_addr = pd.read_csv(
        path,
        usecols=["EntityNumber", "TypeOfAddress", "CountryFR", "Zipcode", "MunicipalityFR"],
        dtype=str,
    )
    is_belgium = df_addr["CountryFR"].isna()
    is_brussels = df_addr["Zipcode"].str.fullmatch(r"1[0-2]\d{2}", na=False)
    return df_addr[(df_addr["TypeOfAddress"] == "REGO") & is_belgium & is_brussels].copy()


def extract_target_activities(raw_dir: str, brussels_ids: set[str]) -> pd.DataFrame:
    """Stream activity.csv in chunks and keep Brussels MAIN NACE 2025 Construction & Real Estate."""
    path = os.path.join(raw_dir, "activity.csv")
    matched_chunks = []

    chunks = pd.read_csv(
        path,
        usecols=["EntityNumber", "ActivityGroup", "NaceVersion", "NaceCode", "Classification"],
        dtype=str,
        chunksize=500_000,
    )

    for chunk in chunks:
        mask = (
            (chunk["Classification"] == "MAIN")
            & (chunk["NaceVersion"] == "2025")
            & (chunk["EntityNumber"].isin(brussels_ids))
            & (chunk["NaceCode"].str.startswith(TARGET_NACE_PREFIXES, na=False))
        )
        filtered = chunk[mask]
        if not filtered.empty:
            matched_chunks.append(filtered)

    return pd.concat(matched_chunks, ignore_index=True)

def extract_enterprises(raw_dir: str, target_ids: set[str]) -> pd.DataFrame:
    """Load enterprise records matching our target Brussels Construction & Real Estate IDs."""
    path = os.path.join(raw_dir, "enterprise.csv")
    df_ent = pd.read_csv(
        path,
        usecols=["EnterpriseNumber", "Status", "JuridicalSituation", "TypeOfEnterprise", "JuridicalForm", "StartDate"],
        dtype=str,
    )
    return df_ent[df_ent["EnterpriseNumber"].isin(target_ids)].copy()

def extract_denominations(raw_dir: str, target_ids: set[str]) -> pd.DataFrame:
    """Load official names (TypeOfDenomination == '001') for our target enterprises."""
    path = os.path.join(raw_dir, "denomination.csv")
    df_den = pd.read_csv(
        path,
        usecols=["EntityNumber", "Language", "TypeOfDenomination", "Denomination"],
        dtype=str,
    )
    mask = (df_den["EntityNumber"].isin(target_ids)) & (df_den["TypeOfDenomination"] == "001")
    return df_den[mask].copy()

def extract_codes_fr(raw_dir: str = RAW_DIR) -> pd.DataFrame:
    """Load the French reference dictionary from code.csv."""
    path = os.path.join(raw_dir, "code.csv")
    df_code = pd.read_csv(path, dtype=str)
    return df_code[df_code["Language"] == "FR"].copy()


if __name__ == "__main__":
    df_addr = extract_brussels_addresses()
    brussels_ids = set(df_addr["EntityNumber"])
    print(f"Step 1 - Brussels REGO addresses: {len(df_addr):,} rows ({len(brussels_ids):,} unique enterprises)")

    df_act = extract_target_activities(RAW_DIR, brussels_ids)
    target_ids = set(df_act["EntityNumber"])
    print(f"Step 2 - Target activities (NACE 2025): {len(df_act):,} rows ({len(target_ids):,} unique enterprises)")

    df_ent = extract_enterprises(RAW_DIR, target_ids)
    print(f"Step 3 - Target enterprises: {len(df_ent):,} rows")

    df_den = extract_denominations(RAW_DIR, target_ids)
    print(f"Step 4 - Official denominations (001): {len(df_den):,} rows ({df_den['EntityNumber'].nunique():,} unique enterprises)")

    df_code = extract_codes_fr(RAW_DIR)
    print(f"Step 5 - French reference codes: {len(df_code):,} rows")