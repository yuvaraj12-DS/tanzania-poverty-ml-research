
from pathlib import Path
from collections import defaultdict
import json
import time

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# --------------------------------------------------
# Configuration
# --------------------------------------------------

BASE_URL = "https://unstats.un.org/SDGAPI/v1/sdg"

COUNTRY_CODE = 834
COUNTRY_NAME = "United Republic of Tanzania"

BATCH_SIZE = 10
PAGE_SIZE = 1000

RAW_DIR = Path("data/raw/un_sdg")
RESPONSE_DIR = RAW_DIR / "series_api_responses"
OUTPUT_DIR = Path("data/processed/un_sdg")

RESPONSE_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# API session
# --------------------------------------------------

session = requests.Session()

retry = Retry(
    total=5,
    backoff_factor=2,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"],
)

adapter = HTTPAdapter(max_retries=retry)
session.mount("https://", adapter)


def get_json(url, params=None):
    response = session.get(
        url,
        params=params,
        timeout=120,
    )
    response.raise_for_status()
    return response.json()


# --------------------------------------------------
# Step 1: Read existing indicator catalogue
# --------------------------------------------------

catalogue_file = RAW_DIR / "sdg_indicator_catalogue.json"

if not catalogue_file.exists():
    raise FileNotFoundError(
        f"Catalogue not found: {catalogue_file}"
    )

with open(catalogue_file, encoding="utf-8") as f:
    catalogue_payload = json.load(f)


if isinstance(catalogue_payload, list):
    indicators = catalogue_payload
elif isinstance(catalogue_payload, dict):
    indicators = next(
        (
            catalogue_payload[key]
            for key in ["data", "indicators", "results"]
            if isinstance(catalogue_payload.get(key), list)
        ),
        None,
    )
else:
    indicators = None

if indicators is None:
    raise ValueError("Unexpected indicator catalogue structure.")


# --------------------------------------------------
# Step 2: Build unique series list and mapping
# --------------------------------------------------

mapping = []
series_codes = set()

for indicator in indicators:

    indicator_code = indicator.get("code")
    indicator_description = indicator.get("description")

    for item in indicator.get("series", []):

        code = item.get("code")

        if not code:
            continue

        code = str(code)
        series_codes.add(code)

        mapping.append({
            "indicator_code": indicator_code,
            "indicator_description": indicator_description,
            "series_code": code,
            "series_description": item.get("description"),
        })


series_codes = sorted(series_codes)

if not series_codes:
    raise ValueError("No unique series codes found.")

mapping_df = pd.DataFrame(mapping)

mapping_df.to_csv(
    OUTPUT_DIR / "tanzania_sdg_indicator_series_mapping.csv",
    index=False,
    encoding="utf-8-sig",
)

print(f"Indicators in catalogue: {len(indicators)}")
print(f"Unique series codes: {len(series_codes)}")


# --------------------------------------------------
# Step 3: Retrieve each unique series once
# --------------------------------------------------

url = f"{BASE_URL}/Series/Data"

batches = [
    series_codes[i:i + BATCH_SIZE]
    for i in range(0, len(series_codes), BATCH_SIZE)
]

all_records = []
download_log = []

for batch_number, batch in enumerate(batches, start=1):

    print(f"\nBatch {batch_number}/{len(batches)}")

    page = 1

    while True:

        params = [
            ("seriesCode", code)
            for code in batch
        ]

        params.extend([
            ("areaCode", COUNTRY_CODE),
            ("page", page),
            ("pageSize", PAGE_SIZE),
        ])

        payload = get_json(url, params=params)

        if not isinstance(payload, dict):
            raise ValueError("Unexpected Series/Data API response.")

        records = payload.get("data")

        if not isinstance(records, list):
            raise ValueError(
                f"No observation list in batch {batch_number}, "
                f"page {page}. Check the API response."
            )

        raw_file = (
            RESPONSE_DIR /
            f"series_batch_{batch_number:03d}_page_{page:03d}.json"
        )

        with open(raw_file, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)

        all_records.extend(records)

        download_log.append({
            "batch": batch_number,
            "page": page,
            "records": len(records),
            "response_file": str(raw_file),
        })

        print(f"  Page {page}: {len(records)} records")

        total_pages = payload.get("totalPages")

        if total_pages is not None:
            if page >= int(total_pages):
                break
        elif len(records) < PAGE_SIZE:
            break

        page += 1
        time.sleep(0.3)

    time.sleep(0.3)


if not all_records:
    raise ValueError(
        "No Tanzania observations returned. "
        "Check API response files."
    )


# --------------------------------------------------
# Step 4: Prepare consolidated dataset
# --------------------------------------------------

df = pd.DataFrame(all_records)

# Preserve nested information in the CSV
for column in df.columns:

    if df[column].apply(
        lambda x: isinstance(x, (dict, list))
    ).any():

        df[column] = df[column].apply(
            lambda x: json.dumps(x, ensure_ascii=False)
            if isinstance(x, (dict, list))
            else x
        )


df["country"] = COUNTRY_NAME

year_col = "timePeriodStart"
value_col = "value"

df[year_col] = pd.to_numeric(
    df[year_col], errors="coerce"
)

df[value_col] = pd.to_numeric(
    df[value_col], errors="coerce"
)

output_file = (
    OUTPUT_DIR /
    "tanzania_sdg_observations_by_series.csv"
)

df.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig",
)


# --------------------------------------------------
# Step 5: Audit downloaded observations
# --------------------------------------------------

exact_duplicate_rows = int(
    df.duplicated(keep="first").sum()
)

key_columns = [
    "series",
    "geoAreaCode",
    "timePeriodStart",
    "dimensions",
]

key_columns = [
    col for col in key_columns if col in df.columns
]

key_groups = (
    df.groupby(key_columns, dropna=False)
    .size()
    .reset_index(name="records")
)

remaining_collisions = key_groups[
    key_groups["records"] > 1
]

returned_series = set(
    df["series"].dropna().astype(str)
)

missing_series = (
    set(series_codes) - returned_series
)

audit = {
    "country": COUNTRY_NAME,
    "country_code": COUNTRY_CODE,
    "catalogue_indicators": len(indicators),
    "unique_series_requested": len(series_codes),
    "series_with_observations": len(returned_series),
    "series_without_observations": len(missing_series),
    "observation_records": len(df),
    "first_year": int(df[year_col].min()),
    "last_year": int(df[year_col].max()),
    "missing_values": int(df[value_col].isna().sum()),
    "exact_duplicate_extra_rows": exact_duplicate_rows,
    "repeated_series_year_dimension_groups": len(
        remaining_collisions
    ),
}

pd.DataFrame([audit]).to_csv(
    OUTPUT_DIR / "tanzania_sdg_series_api_audit.csv",
    index=False,
    encoding="utf-8-sig",
)

remaining_collisions.to_csv(
    OUTPUT_DIR / "tanzania_sdg_series_api_collisions.csv",
    index=False,
    encoding="utf-8-sig",
)

pd.DataFrame(download_log).to_csv(
    OUTPUT_DIR / "tanzania_sdg_series_download_log.csv",
    index=False,
    encoding="utf-8-sig",
)

with open(
    OUTPUT_DIR / "tanzania_sdg_series_api_metadata.json",
    "w",
    encoding="utf-8",
) as f:
    json.dump(audit, f, indent=2)


# --------------------------------------------------
# Completion summary
# --------------------------------------------------

print("\n" + "=" * 55)
print("UN SDG SERIES-LEVEL DOWNLOAD COMPLETED")
print("=" * 55)

for key, value in audit.items():
    print(f"{key}: {value}")

print(f"\nOutput: {output_file}")
print("Raw responses preserved:", RESPONSE_DIR)
print("=" * 55)
