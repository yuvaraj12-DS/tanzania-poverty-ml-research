
from pathlib import Path
import pandas as pd

# --------------------------------------------------
# Configuration
# --------------------------------------------------

INPUT = Path(
    "data/processed/un_sdg/tanzania_sdg_observations.csv"
)

OUTPUT_DIR = Path("data/processed/un_sdg")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT, low_memory=False)

# --------------------------------------------------
# Identify important columns
# --------------------------------------------------

def find_column(candidates):
    for col in candidates:
        if col in df.columns:
            return col
    return None


series_col = find_column(["series", "indicator"])
year_col = find_column(["timePeriodStart", "timePeriod"])
value_col = find_column(["value"])
country_col = find_column(["geoAreaName"])
country_code_col = find_column(["geoAreaCode"])
unit_col = find_column(["units", "unit"])
description_col = find_column(
    ["seriesDescription", "indicatorDescription"]
)
dimensions_col = find_column(["dimensions"])

print("=" * 60)
print("UN SDG TANZANIA DATA QUALITY AUDIT")
print("=" * 60)

print(f"Rows: {len(df):,}")
print(f"Columns: {len(df.columns)}")
print("\nAvailable columns:")
print(", ".join(df.columns.astype(str)))

# --------------------------------------------------
# Basic validation
# --------------------------------------------------

if series_col is None or year_col is None or value_col is None:
    raise ValueError(
        "Required series, year or value column not found. "
        "Review the available columns printed above."
    )

df[year_col] = pd.to_numeric(df[year_col], errors="coerce")
df[value_col] = pd.to_numeric(df[value_col], errors="coerce")

print("\nYEAR COVERAGE")
print(f"First year: {df[year_col].min()}")
print(f"Last year:  {df[year_col].max()}")
print(f"Missing years: {df[year_col].isna().sum()}")

print("\nSERIES INFORMATION")
print(f"Unique series: {df[series_col].nunique()}")
print(f"Missing series codes: {df[series_col].isna().sum()}")

print("\nVALUE INFORMATION")
print(f"Non-missing values: {df[value_col].notna().sum()}")
print(f"Missing values: {df[value_col].isna().sum()}")

if country_col:
    print("\nCOUNTRY CHECK")
    print(df[country_col].value_counts(dropna=False).head(10))

if country_code_col:
    print("\nCOUNTRY CODES")
    print(df[country_code_col].value_counts(dropna=False).head(10))

# --------------------------------------------------
# Duplicate checks
# --------------------------------------------------

duplicate_keys = [
    col for col in [
        series_col,
        country_code_col,
        year_col,
        dimensions_col,
    ]
    if col is not None
]

duplicates = df.duplicated(
    subset=duplicate_keys,
    keep=False,
)

print("\nDUPLICATE CHECK")
print(f"Duplicate records: {duplicates.sum()}")

if duplicates.any():
    df.loc[duplicates].to_csv(
        OUTPUT_DIR / "sdg_duplicate_records.csv",
        index=False,
        encoding="utf-8-sig",
    )

# --------------------------------------------------
# Series-level coverage audit
# --------------------------------------------------

group_columns = [series_col]

if dimensions_col:
    group_columns.append(dimensions_col)

audit = (
    df.groupby(group_columns, dropna=False)
    .agg(
        first_year=(year_col, "min"),
        last_year=(year_col, "max"),
        observations=(value_col, "size"),
        nonmissing_values=(value_col, "count"),
    )
    .reset_index()
)

audit["missing_values"] = (
    audit["observations"] - audit["nonmissing_values"]
)

if description_col:
    descriptions = (
        df.groupby(series_col)[description_col]
        .first()
        .reset_index()
    )
    audit = audit.merge(descriptions, on=series_col, how="left")

if unit_col:
    units = (
        df.groupby(series_col)[unit_col]
        .first()
        .reset_index()
    )
    audit = audit.merge(units, on=series_col, how="left")

audit.to_csv(
    OUTPUT_DIR / "tanzania_sdg_series_audit.csv",
    index=False,
    encoding="utf-8-sig",
)

# --------------------------------------------------
# Indicator summary
# --------------------------------------------------

summary = {
    "total_records": len(df),
    "unique_series": df[series_col].nunique(),
    "first_year": df[year_col].min(),
    "last_year": df[year_col].max(),
    "missing_values": int(df[value_col].isna().sum()),
    "duplicate_records": int(duplicates.sum()),
}

pd.DataFrame([summary]).to_csv(
    OUTPUT_DIR / "tanzania_sdg_audit_summary.csv",
    index=False,
    encoding="utf-8-sig",
)

# --------------------------------------------------
# Review unusual values and latest years
# --------------------------------------------------

latest_year_records = df.loc[
    df[year_col] >= 2024
].copy()

latest_year_records.to_csv(
    OUTPUT_DIR / "tanzania_sdg_latest_years_review.csv",
    index=False,
    encoding="utf-8-sig",
)

print("\nSERIES AUDIT")
print(f"Series/disaggregation combinations: {len(audit)}")
print(f"Missing observations: {df[value_col].isna().sum()}")
print(f"Duplicate records: {duplicates.sum()}")

print("\nOUTPUT FILES")
print("tanzania_sdg_series_audit.csv")
print("tanzania_sdg_audit_summary.csv")
print("tanzania_sdg_latest_years_review.csv")

if duplicates.any():
    print("sdg_duplicate_records.csv")

print("\nAUDIT COMPLETED")
print("=" * 60)
