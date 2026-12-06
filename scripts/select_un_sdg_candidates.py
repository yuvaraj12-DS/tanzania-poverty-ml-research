
from pathlib import Path
import json
import pandas as pd

folder = Path("data/processed/un_sdg")

mapping = pd.read_csv(
    folder / "tanzania_sdg_indicator_mapping.csv"
)

observations = pd.read_csv(
    folder / "tanzania_sdg_unique_observations.csv",
    low_memory=False
)

# Target areas relevant to the research
target_roots = [
    "1.1", "1.2", "1.3", "1.4",
    "2.1", "2.2",
    "3.1", "3.2", "3.3", "3.4", "3.8",
    "4.1", "4.2", "4.3",
    "6.1", "6.2",
    "7.1",
    "8.1", "8.2", "8.5", "8.6",
    "10.1", "10.2", "10.4",
]


def parse_codes(value):
    if pd.isna(value):
        return []

    try:
        result = json.loads(value)
    except (ValueError, TypeError):
        result = value

    if isinstance(result, list):
        return [str(x) for x in result]

    return [str(result)]


# Expand indicator relationships
records = []

for _, row in mapping.iterrows():
    goals = parse_codes(row["goal"])
    targets = parse_codes(row["target"])
    indicators = parse_codes(row["indicator"])

    for goal in goals:
        for target in targets:
            for indicator in indicators:
                records.append({
                    "goal": goal,
                    "target": target,
                    "indicator": indicator,
                    "series": row["series"],
                    "description": row.get("seriesDescription"),
                })

candidates = pd.DataFrame(records)

# Select relevant targets
candidates = candidates[
    candidates["target"].apply(
        lambda x: any(
            x == root or x.startswith(root + ".")
            for root in target_roots
        )
    )
].copy()

# Summarise actual Tanzania data availability
observations["timePeriodStart"] = pd.to_numeric(
    observations["timePeriodStart"], errors="coerce"
)

observations["value"] = pd.to_numeric(
    observations["value"], errors="coerce"
)

coverage = (
    observations.groupby("series")
    .agg(
        first_year=("timePeriodStart", "min"),
        last_year=("timePeriodStart", "max"),
        observations=("value", "size"),
        available_values=("value", "count"),
    )
    .reset_index()
)

candidates = candidates.merge(
    coverage,
    on="series",
    how="left"
)

candidates = candidates.drop_duplicates(
    subset=["goal", "target", "indicator", "series"]
)

candidates = candidates.sort_values(
    ["goal", "target", "indicator", "series"]
)

output = folder / "tanzania_sdg_candidate_shortlist.csv"

candidates.to_csv(
    output,
    index=False,
    encoding="utf-8-sig"
)

print("\nUN SDG CANDIDATE SHORTLIST")
print("=" * 55)
print("Candidate relationships:", len(candidates))
print("Unique candidate series:", candidates["series"].nunique())
print("Unique candidate indicators:", candidates["indicator"].nunique())

print("\nCANDIDATES BY TARGET")
print(
    candidates.groupby("target")
    .agg(
        indicators=("indicator", "nunique"),
        series=("series", "nunique"),
    )
    .to_string()
)

print("\nSAMPLE CANDIDATES")
print(
    candidates[
        ["target", "indicator", "series",
         "description", "first_year", "last_year",
         "available_values"]
    ].head(20).to_string(index=False)
)

print("\nFull shortlist saved to:", output)
print("AUDIT COMPLETED")
