import pandas as pd 

def build_dim_location(df_addr: pd.DataFrame, target_ids: set[str]) -> pd.DataFrame:
    """Create the location dimension (1 unique row per Brussels Zipcode)."""
    df_loc = df_addr[df_addr["EntityNumber"].isin(target_ids)][["Zipcode", "MunicipalityFR"]].copy()
    df_loc = df_loc.drop_duplicates(subset=["Zipcode"]).sort_values("Zipcode")
    df_loc = df_loc.rename(columns={
        "Zipcode": "zipcode",
        "MunicipalityFR": "municipality_fr",
    })
    df_loc["region"] = "Brussels_Capital"
    return df_loc.reset_index(drop=True)

def build_dim_nace(df_act: pd.DataFrame, df_code: pd.DataFrame) -> pd.DataFrame:
    """Create the NACE 2025 dimension with French labels and business sector."""
    nace_codes = df_act[["NaceCode"]].drop_duplicates().copy()
    nace_labels = df_code[df_code["Category"] == "Nace2025"][["Code", "Description"]].drop_duplicates(subset=["Code"])

    df_nace = nace_codes.merge(
        nace_labels,
        left_on="NaceCode",
        right_on="Code",
        how="left",
    )
    df_nace = df_nace.drop(columns=["Code"]).rename(columns={
        "NaceCode": "nace_code",
        "Description": "nace_label_fr",
    })
    df_nace["division_code"] = df_nace["nace_code"].str[:2]
    df_nace["sector"] = df_nace["nace_code"].apply(
        lambda code: "Real Estate" if code.startswith("68") else "Construction"
    )

    df_nace["nace_label_fr"] = df_nace["nace_label_fr"].fillna("Unkown")
    return df_nace.sort_values("nace_code").reset_index(drop=True)

def build_dim_enterprise(
        df_ent: pd.DataFrame,
        df_den: pd.DataFrame,
        df_code: pd.DataFrame,       
) -> pd.DataFrame:
    """Create the enterprise dimension (1 unique row per enterprise, ISO dates, French labels)."""
    # Keep 1 official name per enterprise, prioritizing French (Language == '1')
    df_den_clean = (
        df_den.assign(is_fr=df_den["Language"] == "1")
        .sort_values("is_fr", ascending=False)
        .drop_duplicates(subset=["EntityNumber"])[["EntityNumber", "Denomination"]]    
    )

    #Extract lookup tables from code.csv
    type_labels = df_code[df_code["Category"] == "TypeOfEnterprise"][["Code", "Description"]].drop_duplicates(subset=["Code"])
    form_labels = df_code[df_code["Category"] == "JuridicalForm"][["Code", "Description"]].drop_duplicates(subset=["Code"])

    # Merge enterprise with name, type label, and juridical form label
    df = (
        df_ent.merge(df_den_clean, left_on="EnterpriseNumber", right_on="EntityNumber", how="left")
         .merge(type_labels, left_on="TypeOfEnterprise", right_on="Code", how="left")
         .rename(columns={"Description": "enterprise_type"})
         .drop(columns=["EntityNumber", "Code"])
         .merge(form_labels, left_on="JuridicalForm", right_on="Code", how="left")
         .rename(columns={"Description": "juridical_form"})
         .drop(columns=["Code"])     
    )

    #Handle structural NULLs for sole proprietors (TypeOfEnterprise == '1')
    df["juridical_form"] = df["juridical_form"].fillna("Personne physique")
    df["Denomination"] = df["Denomination"].fillna("Unknown")

    # Convert StarDate from dd--mm--yyyy text to ISO date YYYY-MM-DD and extract year
    parsed_dates = pd.to_datetime(df["StartDate"], format="%d-%m-%Y", errors="coerce")
    df["start_date"] = parsed_dates.dt.strftime("%Y-%m-%d")
    df["start_year"] = parsed_dates.dt.year.astype("Int64")

    result = df[[
        "EnterpriseNumber",
        "Denomination",
        "enterprise_type",
        "juridical_form",
        "start_date",
        "start_year",
    ]].rename(columns={
        "EnterpriseNumber": "enterprise_number",
        "Denomination": "company_name",
    })
    return result.sort_values("enterprise_number").reset_index(drop=True)

def build_fact_enterprise_activity(df_act: pd.DataFrame, df_addr: pd.DataFrame) -> pd.DataFrame:
    """Create the central fact table linking each enterprise to its Zipcode and NACE 2025 code."""
    df_fact = df_act[["EntityNumber", "NaceCode"]].drop_duplicates().copy()
    df_fact = df_fact.merge(df_addr[["EntityNumber", "Zipcode"]], on="EntityNumber", how="left")
    df_fact = df_fact.rename(columns={
        "EntityNumber": "enterprise_number",
        "Zipcode": "zipcode",
        "NaceCode": "nace_code",
    })
    return df_fact[["enterprise_number", "zipcode", "nace_code"]].reset_index(drop=True)

if __name__ == "__main__":
    from extract import (
        RAW_DIR,
        extract_brussels_addresses,
        extract_codes_fr,
        extract_target_activities,
        extract_denominations,
        extract_enterprises,
    )

    df_addr = extract_brussels_addresses()
    brussels_ids = set(df_addr["EntityNumber"])
    df_act = extract_target_activities(RAW_DIR, brussels_ids)
    target_ids = set(df_act["EntityNumber"])
    df_code = extract_codes_fr(RAW_DIR)

    dim_loc = build_dim_location(df_addr, target_ids)
    dim_nace = build_dim_nace(df_act, df_code)

    print(f"dim_location: {len(dim_loc)} rows")
    print(dim_loc.head(5))
    print(f"\ndim_nace: {len(dim_nace)} rows")
    print(dim_nace.head(5))

    df_ent = extract_enterprises(RAW_DIR, target_ids)
    df_den = extract_denominations(RAW_DIR, target_ids)

    dim_ent = build_dim_enterprise(df_ent, df_den, df_code)
    fact_act = build_fact_enterprise_activity(df_act, df_addr)

    print(f"\ndim_enterprise: {len(dim_ent):,} rows")
    print(dim_ent.head(5))
    print(f"\nfact_enterprise_activity: {len(fact_act):,} rows")
    print(fact_act.head(5))