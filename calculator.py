import pandas as pd
from typing import Tuple

def calculate_costs(
    shipments: pd.DataFrame,
    rates: pd.DataFrame,
) -> Tuple[pd.DataFrame, list]:

    warnings = []

    # Remove extra spaces from column names
    shipments = shipments.rename(columns=lambda c: str(c).strip())
    rates = rates.rename(columns=lambda c: str(c).strip())

    # Rename rate card columns
    rates = rates.rename(columns={
        "Rates at Per Kg Level": "RatePerKg",
        "LR Charges": "LRCharges"
    })

    # Convert Pincode to string in both tables
    shipments["Pincode"] = shipments["Pincode"].astype(str).str.strip()
    rates["Pincode"] = rates["Pincode"].astype(str).str.strip()

    # Convert numeric columns
    shipments["WeightKg"] = pd.to_numeric(
        shipments["WeightKg"], errors="coerce"
    )
    rates["RatePerKg"] = pd.to_numeric(
        rates["RatePerKg"], errors="coerce"
    )
    rates["LRCharges"] = pd.to_numeric(
        rates["LRCharges"], errors="coerce"
    )

    # Required columns
    required_ship = {"ShipmentID", "Pincode", "WeightKg"}
    required_rate = {"Pincode", "RatePerKg", "LRCharges"}

    missing_ship = required_ship - set(shipments.columns)
    missing_rate = required_rate - set(rates.columns)

    if missing_ship:
        raise ValueError(f"Shipment data missing columns: {missing_ship}")

    if missing_rate:
        raise ValueError(f"Rate card missing columns: {missing_rate}")

    # Merge
    merged = shipments.merge(
        rates,
        on="Pincode",
        how="left"
    )

    # Valid rows
    valid_mask = (
        merged["WeightKg"].notna()
        & merged["RatePerKg"].notna()
        & merged["LRCharges"].notna()
    )

    # Warnings
    for idx, row in merged.loc[~valid_mask].iterrows():
        warnings.append(
            f"Row {idx + 2} (ShipmentID={row['ShipmentID']}) has no matching pincode or missing values."
        )

    # Keep valid rows
    merged = merged.loc[valid_mask].copy()

    # Calculate cost
    merged["CalculatedCost"] = (
        merged["WeightKg"] * merged["RatePerKg"]
        + merged["LRCharges"]
    )

    # Drop helper columns if desired
    result_df = merged.drop(
        columns=["RatePerKg", "LRCharges"],
        errors="ignore"
    ).reset_index(drop=True)

    return result_df, warnings