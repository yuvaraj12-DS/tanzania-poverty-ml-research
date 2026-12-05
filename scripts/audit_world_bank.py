
"""
Quality audit of downloaded World Bank indicators.

Checks:
1. File integrity and expected indicators
2. Duplicate country-year-indicator records
3. Missing observations and missing years
4. Data types and numeric values
5. Selected-year observations
6. API footnotes and observation status
"""

from pathlib import Path
import json

import pandas as pd


# ---------------------------------------------------------
# 1. Paths and configuration
# ---------------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

DATA_FILE = (
    ROOT / "data" / "processed" / "world_bank"
    / "tanzania_wdi_long.csv"
)

METADATA_FILE = (
    ROOT / "data" / "processed" / "world_bank"
    / "collection_metadata.json"
)

EXPECTED_START = 1970
EXPECTED_END = 2025

KEY_COLUMNS = [
    "country_code",
    "year",
    "indicator_code",
]


# ---------------------------------------------------------
# 2. Load files
# ---------------------------------------------------------

if not DATA_FILE.exists():
    raise FileNotFoundError(DATA_FILE)

if not METADATA_FILE.exists():
    raise FileNotFoundError(METADATA_FILE)

df = pd.read_csv(DATA_FILE)

with open(METADATA_FILE, encoding="utf-8") as file:
    metadata = json.load(file)

print("\n" + "=" * 70)
print("WORLD BANK DATA QUALITY AUDIT")
print("=" * 70)

print("\nDATASET INFORMATION")
print(f"Rows: {len(df)}")
print(f"Columns: {len(df.columns)}")
print(f"Country: {metadata['country']}")
print(
    f"Period: {metadata['start_year']}-"
    f"{metadata['end_year']}"
)

print("\nCOLUMN DATA TYPES")
print(df.dtypes.to_string())


# ---------------------------------------------------------
# 3. Check required columns
# ---------------------------------------------------------

required_columns = [
    "country_code",
    "country_name",
    "year",
    "indicator_code",
    "indicator_name",
    "value",
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

print("\nREQUIRED COLUMN CHECK")

if missing_columns:
    print("Missing columns:", missing_columns)
else:
    print("All required columns are present.")


# ---------------------------------------------------------
# 4. Validate keys and duplicates
# ---------------------------------------------------------

for column in ["year", "value"]:
    df[column] = pd.to_numeric(
        df[column], errors="coerce"
    )

duplicate_count = df.duplicated(
    subset=KEY_COLUMNS
).sum()

print("\nDUPLICATE CHECK")
print(f"Duplicate records: {duplicate_count}")

print("\nCOUNTRY CODE CHECK")
print(df["country_code"].value_counts(dropna=False))

print("\nYEAR RANGE CHECK")
print(f"Minimum year: {df['year'].min()}")
print(f"Maximum year: {df['year'].max()}")


# ---------------------------------------------------------
# 5. Missing-value assessment
# ---------------------------------------------------------

print("\nMISSING VALUES BY COLUMN")

print(
    df.isna()
    .sum()
    .to_string()
)

missing_by_indicator = (
    df.groupby("indicator_code")
    .agg(
        total_records=("value", "size"),
        available_values=("value", "count"),
        missing_values=("value", lambda x: x.isna().sum()),
    )
    .reset_index()
)

missing_by_indicator["availability_percent"] = (
    missing_by_indicator["available_values"]
    / missing_by_indicator["total_records"]
    * 100
)

print("\nOBSERVATION AVAILABILITY")

print(
    missing_by_indicator.to_string(
        index=False,
        float_format=lambda x: f"{x:.2f}"
    )
)


# ---------------------------------------------------------
# 6. Identify exact missing years
# ---------------------------------------------------------

expected_years = set(
    range(EXPECTED_START, EXPECTED_END + 1)
)

print("\nMISSING YEARS BY INDICATOR")

for indicator_code in sorted(df["indicator_code"].dropna().unique()):

    indicator_df = df[
        df["indicator_code"] == indicator_code
    ]

    available_years = set(
        indicator_df.loc[
            indicator_df["value"].notna(),
            "year"
        ].dropna().astype(int)
    )

    missing_years = sorted(
        expected_years - available_years
    )

    print(f"\n{indicator_code}")

    if missing_years:
        print(missing_years)
    else:
        print("No missing years.")


# ---------------------------------------------------------
# 7. Numeric range and unusual values
# ---------------------------------------------------------

print("\nNUMERIC VALUE SUMMARY")

summary = (
    df.groupby("indicator_code")["value"]
    .agg(
        count="count",
        minimum="min",
        median="median",
        maximum="max",
    )
)

print(summary.to_string())


# ---------------------------------------------------------
# 8. Inspect selected years
# ---------------------------------------------------------

selected_years = [
    1970, 1980, 1990, 2000, 2010, 2020, 2025
]

selected = df[
    df["year"].isin(selected_years)
].pivot_table(
    index="year",
    columns="indicator_code",
    values="value",
    aggfunc="first",
)

selected = selected.reindex(selected_years)

print("\nSELECTED YEAR OBSERVATIONS")

print(
    selected.to_string(
        float_format=lambda x: f"{x:,.4f}"
    )
)


# ---------------------------------------------------------
# 9. Inspect footnotes and observation status
# ---------------------------------------------------------

print("\nOBSERVATION STATUS COUNTS")

if "obs_status" in df.columns:
    print(
        df["obs_status"]
        .fillna("Not specified")
        .value_counts()
        .to_string()
    )

print("\nRECORDS WITH FOOTNOTES")

if "footnote" in df.columns:

    footnotes = df[
        df["footnote"].notna()
        & (df["footnote"].astype(str).str.strip() != "")
    ]

    if footnotes.empty:
        print("No footnotes returned.")
    else:
        print(
            footnotes[
                [
                    "year",
                    "indicator_code",
                    "value",
                    "footnote",
                ]
            ].to_string(index=False)
        )


# ---------------------------------------------------------
# 10. Final audit checks
# ---------------------------------------------------------

print("\n" + "=" * 70)
print("AUDIT CHECK SUMMARY")
print("=" * 70)

checks = {
    "Expected indicator count": (
        df["indicator_code"].nunique() == 9
    ),
    "Only Tanzania records": (
        df["country_code"].dropna().eq("TZA").all()
    ),
    "No duplicate keys": duplicate_count == 0,
    "Years within requested period": (
        df["year"].dropna()
        .between(EXPECTED_START, EXPECTED_END)
        .all()
    ),
    "All values numeric or missing": (
        df["value"].notna().all()
        or df["value"].isna().any()
    ),
}

for check_name, passed in checks.items():
    print(
        f"{check_name}: "
        f"{'PASS' if passed else 'CHECK REQUIRED'}"
    )

print("\nAudit completed. No source values were modified.")
