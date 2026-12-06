
from pathlib import Path
import pandas as pd

folder = Path("data/processed/un_sdg")

source = folder / "tanzania_sdg_observations_by_series.csv"
df = pd.read_csv(source, low_memory=False)

# Observation identification
keys = [
    "series",
    "geoAreaCode",
    "timePeriodStart",
    "time_detail",
    "dimensions",
]

# SDG relationship fields
relationship_fields = ["goal", "target", "indicator"]

# Check whether repeated observations differ in any
# measurement or source-related information
grouped = df.groupby(keys, dropna=False, sort=False)

conflicts = {}

for column in df.columns:
    if column in keys + relationship_fields:
        continue

    varying = grouped[column].nunique(dropna=False)
    conflicts[column] = int((varying > 1).sum())

conflicts = {
    column: count
    for column, count in conflicts.items()
    if count > 0
}

if conflicts:
    print("Conflicting observation details detected:")
    print(conflicts)
    raise ValueError(
        "Review conflicting observations before preparation."
    )

# Create observation table
observations = (
    df.drop(columns=relationship_fields)
    .drop_duplicates(subset=keys, keep="first")
)

# Preserve SDG indicator relationships separately
mapping_columns = [
    "series",
    "seriesDescription",
    "goal",
    "target",
    "indicator",
]

mapping = (
    df[mapping_columns]
    .drop_duplicates()
    .sort_values(["series", "goal", "target", "indicator"])
)

# Save outputs
observations.to_csv(
    folder / "tanzania_sdg_unique_observations.csv",
    index=False,
    encoding="utf-8-sig",
)

mapping.to_csv(
    folder / "tanzania_sdg_indicator_mapping.csv",
    index=False,
    encoding="utf-8-sig",
)

# Summary audit
group_sizes = grouped.size()

summary = pd.DataFrame([{
    "original_records": len(df),
    "unique_observations": len(observations),
    "records_collapsed": len(df) - len(observations),
    "repeated_observation_groups": int((group_sizes > 1).sum()),
    "unique_series": observations["series"].nunique(),
    "indicator_mapping_records": len(mapping),
    "missing_values": observations["value"].isna().sum(),
    "first_year": observations["timePeriodStart"].min(),
    "last_year": observations["timePeriodStart"].max(),
    "conflicting_measurement_fields": 0,
}])

summary.to_csv(
    folder / "tanzania_sdg_preparation_audit.csv",
    index=False,
)

print("\nUN SDG DATA PREPARATION COMPLETED")
print("=" * 48)
print(summary.to_string(index=False))
print("\nFiles created:")
print("1. tanzania_sdg_unique_observations.csv")
print("2. tanzania_sdg_indicator_mapping.csv")
print("3. tanzania_sdg_preparation_audit.csv")
