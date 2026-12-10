import pandas as pd

enterprise = pd.read_csv("data/raw/enterprise.csv", dtype=str)
address = pd.read_csv("data/raw/address.csv", dtype=str)

natural = enterprise[enterprise["TypeOfEnterprise"] == "1"]
with_address = natural["EnterpriseNumber"].isin(address["EntityNumber"])

print(f"Natural persons: {len(natural):,}")
print(f"...with an address: {with_address.sum():,}")

