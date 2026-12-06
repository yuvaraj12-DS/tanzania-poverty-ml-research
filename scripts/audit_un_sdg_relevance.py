
from pathlib import Path
import json
import re
import pandas as pd

folder = Path("data/processed/un_sdg")

observations = pd.read_csv(
    folder / "tanzania_sdg_unique_observations.csv",
    low_memory=False
)

mapping = pd.read_csv(
    folder / "tanzania_sdg_indicator_mapping.csv",
    low_memory=False
)

# Convert catalogue codes stored as JSON arrays into readable text.
def clean_code(value):
    if pd.isna(value):
        return ""

    try:
        parsed = json.loads(value)
    except (ValueError, TypeError):
        parsed = value

    if isinstance(parsed, list):
        return "; ".join(str(x) for x in parsed)

    return str(parsed)


mapping["goal"] = mapping["goal"].apply(clean_code)
mapping["target"] = mapping["target"].apply(clean_code)
mapping["indicator"] = mapping["indicator"].apply(clean_code)

mapping["goal_code"] = mapping["goal"].str.extract(
    r"(\d+)"
)

# Summarize actual data availability by series.
observations["timePeriodStart"] = pd.to_numeric(
    observations["timePeriodStart"],
    errors="coerce"
)

observations["value"] = pd.to_numeric(
    observations["value"],
    errors="coerce"
)

stats = (
    observations.groupby("series")
    .agg(
        first_year=("timePeriodStart", "min"),
        last_year=("timePeriodStart", "max"),
        observation_count=("series", "size"),
        available_values=("value", "count"),
        missing_values=("value", lambda x: x.isna().sum()),
        distinct_sources=("source", "nunique"),
        distinct_attribute_profiles=("attributes", "nunique"),
    )
    .reset_index()
)

inventory = mapping.merge(
    stats,
    on="series",
    how="left"
)

# Research areas to review first.
primary_goals = {
    "1", "2", "3", "4", "6", "7", "8", "9", "10"
}

secondary_goals = {
    "5", "11", "13", "16", "17"
}

def classify(goal):
    if goal in primary_goals:
        return "Primary research relevance"
    if goal in secondary_goals:
        return "Secondary/contextual relevance"
    return "Other SDG area"

inventory["research_relevance"] = (
    inventory["goal_code"].apply(classify)
)

inventory = inventory.sort_values(
    ["research_relevance", "goal_code", "indicator", "series"]
)

inventory.to_csv(
    folder / "tanzania_sdg_research_indicator_inventory.csv",
    index=False,
    encoding="utf-8-sig"
)

# Goal-level summary.
goal_summary = (
    inventory.groupby(
        ["goal_code", "research_relevance"],
        dropna=False
    )
    .agg(
        indicator_relationships=("indicator", "nunique"),
        unique_series=("series", "nunique"),
        available_observations=("observation_count", "sum"),
        earliest_year=("first_year", "min"),
        latest_year=("last_year", "max"),
    )
    .reset_index()
    .sort_values("goal_code")
)

goal_summary.to_csv(
    folder / "tanzania_sdg_goal_relevance_summary.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nUN SDG RESEARCH RELEVANCE AUDIT")
print("=" * 55)

print("Inventory rows:", len(inventory))
print("Unique series:", inventory["series"].nunique())

print("\nGOAL-LEVEL SUMMARY")
print(goal_summary.to_string(index=False))

print("\nPRIMARY RESEARCH SERIES:",
      inventory.loc[
          inventory["research_relevance"] ==
          "Primary research relevance",
          "series"
      ].nunique())

print("\nFiles created:")
print("tanzania_sdg_research_indicator_inventory.csv")
print("tanzania_sdg_goal_relevance_summary.csv")

print("\nAUDIT COMPLETED")
