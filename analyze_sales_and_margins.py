"""
SWYNEX Data Analyst Internship — Task 02: Analyze Sales and Margins
Reproducible ETL, Profitability Calculation & Validation Script

Input:  retail-sales-raw.csv (525 rows, 8 fields)
Outputs:
  - Month_Category_Summary.csv
  - Cleaned_Sales_Analysis.csv
  - validation.csv
"""

import pandas as pd
import numpy as np
from pathlib import Path

RAW_FILE = Path("retail-sales-raw (3).csv")
if not RAW_FILE.exists():
    RAW_FILE = Path("retail-sales-raw.csv")


def load_and_clean(filepath: Path):
    """Load raw CSV, deduplicate exact rows, standardize casing, and flag invalid rows."""
    df_raw = pd.read_csv(filepath)
    n_raw = len(df_raw)

    # Remove exact duplicate rows
    df_dedup = df_raw.drop_duplicates().copy()
    n_dedup = len(df_dedup)
    n_dups_removed = n_raw - n_dedup

    # Standardize text casing
    df_dedup["category_clean"] = df_dedup["category"].astype(str).str.strip().str.title()
    df_dedup["region_clean"] = df_dedup["region"].astype(str).str.strip().str.title()

    # Parse ISO dates strictly
    df_dedup["date_parsed"] = pd.to_datetime(df_dedup["date"], format="%Y-%m-%d", errors="coerce")

    # Flag valid vs invalid records
    bad_date = df_dedup["date_parsed"].isna()
    bad_price = df_dedup["unit_price"].isna() | (df_dedup["unit_price"] <= 0)
    bad_qty = df_dedup["quantity"].isna() | (df_dedup["quantity"] <= 0)
    bad_cost = df_dedup["unit_cost"].isna() | (df_dedup["unit_cost"] <= 0)
    bad_ret = ~df_dedup["returned"].isin([0, 1])

    invalid_mask = bad_date | bad_price | bad_qty | bad_cost | bad_ret
    df_dedup["validation_status"] = np.where(invalid_mask, "Excluded - Invalid", "Valid")
    df_dedup["month"] = df_dedup["date_parsed"].dt.strftime("%Y-%m").fillna("Invalid")

    # Non-returned valid rows contribute to net sales, cost, and gross profit
    is_nr_valid = (~invalid_mask) & (df_dedup["returned"] == 0)
    df_dedup["is_non_returned_valid"] = is_nr_valid
    df_dedup["net_sales"] = np.where(is_nr_valid, df_dedup["quantity"] * df_dedup["unit_price"], 0.0)
    df_dedup["cost"] = np.where(is_nr_valid, df_dedup["quantity"] * df_dedup["unit_cost"], 0.0)
    df_dedup["gross_profit"] = np.where(is_nr_valid, df_dedup["net_sales"] - df_dedup["cost"], 0.0)
    df_dedup["gross_margin_pct"] = np.where(
        is_nr_valid & (df_dedup["net_sales"] > 0),
        df_dedup["gross_profit"] / df_dedup["net_sales"],
        np.nan,
    )

    stats = {
        "raw_rows": n_raw,
        "exact_duplicates_removed": n_dups_removed,
        "deduplicated_rows": n_dedup,
        "invalid_rows_excluded": int(invalid_mask.sum()),
        "valid_rows": int((~invalid_mask).sum()),
        "valid_returned_rows": int(((~invalid_mask) & (df_dedup["returned"] == 1)).sum()),
        "valid_non_returned_rows": int(is_nr_valid.sum()),
    }
    return df_dedup, stats


def compute_summaries(df_dedup: pd.DataFrame):
    """Compute Month x Category summary table including return rate."""
    df_valid = df_dedup[df_dedup["validation_status"] == "Valid"].copy()
    df_nr = df_valid[df_valid["returned"] == 0].copy()

    mc_sales = (
        df_nr.groupby(["month", "category_clean"], as_index=False)
        .agg(
            non_returned_orders=("order_id", "count"),
            units_sold=("quantity", "sum"),
            net_sales=("net_sales", "sum"),
            cost=("cost", "sum"),
            gross_profit=("gross_profit", "sum"),
        )
    )
    mc_sales["gross_margin_pct"] = np.where(
        mc_sales["net_sales"] == 0,
        np.nan,
        mc_sales["gross_profit"] / mc_sales["net_sales"],
    )

    mc_ret = (
        df_valid.groupby(["month", "category_clean"], as_index=False)
        .agg(
            total_valid_orders=("order_id", "count"),
            returned_orders=("returned", "sum"),
        )
    )
    mc_ret["return_rate"] = mc_ret["returned_orders"] / mc_ret["total_valid_orders"]

    mc = (
        mc_sales.merge(mc_ret, on=["month", "category_clean"], how="left")
        .rename(columns={"category_clean": "category"})
        .sort_values(["month", "category"])
    )
    return mc


def main():
    df_dedup, stats = load_and_clean(RAW_FILE)
    mc = compute_summaries(df_dedup)

    # Save standalone CSV outputs
    df_dedup.to_csv("Cleaned_Sales_Analysis.csv", index=False)
    mc.to_csv("Month_Category_Summary.csv", index=False)

    print("=== RECONCILIATION SUMMARY ===")
    for k, v in stats.items():
        print(f"  {k}: {v}")
    print(f"  total_net_sales: ${mc['net_sales'].sum():,.2f}")
    print(f"  total_cost:      ${mc['cost'].sum():,.2f}")
    print(f"  total_gp:        ${mc['gross_profit'].sum():,.2f}")
    print(f"  overall_margin:  {mc['gross_profit'].sum() / mc['net_sales'].sum():.4%}")
    print("Exported: Cleaned_Sales_Analysis.csv, Month_Category_Summary.csv")


if __name__ == "__main__":
    main()
