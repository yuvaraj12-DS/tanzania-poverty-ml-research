
"""
Download selected World Bank indicators for Tanzania.

Period: 1970-2025
Source: World Development Indicators (WDI), source ID 2

Outputs:
    data/raw/world_bank/
    data/processed/world_bank/
"""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# ---------------------------------------------------------
# 1. Project configuration
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_DIR = PROJECT_ROOT / "data" / "raw" / "world_bank"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed" / "world_bank"

RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

COUNTRY_CODE = "TZA"
START_YEAR = 1970
END_YEAR = 2025

BASE_URL = "https://api.worldbank.org/v2"

INDICATORS = {
    "NY.GDP.MKTP.KD.ZG": "GDP growth (annual %)",
    "NY.GDP.PCAP.KD.ZG": "GDP per capita growth (annual %)",
    "NY.GDP.MKTP.KD": "GDP (constant US$)",
    "FP.CPI.TOTL.ZG": "Inflation, consumer prices (annual %)",
    "BX.KLT.DINV.WD.GD.ZS": "Foreign direct investment, net inflows (% of GDP)",
    "NE.TRD.GNFS.ZS": "Trade (% of GDP)",
    "SL.UEM.TOTL.ZS": "Unemployment, total (% of labour force)",
    "SI.POV.NAHC": "Poverty headcount ratio at national poverty lines",
    "SI.POV.GINI": "Gini index",
}


# ---------------------------------------------------------
# 2. Logging and HTTP session
# ---------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

session = requests.Session()

retry_strategy = Retry(
    total=4,
    backoff_factor=2,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"],
)

adapter = HTTPAdapter(max_retries=retry_strategy)

session.mount("https://", adapter)

session.headers.update({
    "User-Agent": "Tanzania-Poverty-Research/1.0"
})


# ---------------------------------------------------------
# 3. Download one indicator with pagination
# ---------------------------------------------------------

def download_indicator(indicator_code):

    url = (
        f"{BASE_URL}/country/{COUNTRY_CODE}/"
        f"indicator/{indicator_code}"
    )

    page = 1
    total_pages = 1

    all_records = []
    page_responses = []

    while page <= total_pages:

        params = {
            "format": "json",
            "date": f"{START_YEAR}:{END_YEAR}",
            "source": 2,
            "per_page": 20000,
            "page": page,
            "footnote": "y",
            "ctrycode": "y",
        }

        response = session.get(
            url,
            params=params,
            timeout=60,
        )

        response.raise_for_status()

        payload = response.json()

        if not isinstance(payload, list) or len(payload) < 2:
            raise ValueError(
                f"Unexpected API response for {indicator_code}: "
                f"{payload}"
            )

        metadata = payload[0]
        records = payload[1] or []

        total_pages = int(metadata.get("pages", 1))

        page_responses.append(payload)
        all_records.extend(records)

        logging.info(
            "%s | Page %s of %s | Records: %s",
            indicator_code,
            page,
            total_pages,
            len(records),
        )

        page += 1

    return all_records, page_responses


# ---------------------------------------------------------
# 4. Collect all indicators
# ---------------------------------------------------------

all_data = []
collection_log = []

retrieved_at = datetime.now(timezone.utc).isoformat()

for indicator_code, expected_name in INDICATORS.items():

    logging.info("Downloading %s", indicator_code)

    try:

        records, raw_pages = download_indicator(indicator_code)

        # Preserve original API responses.
        raw_output = {
            "country": COUNTRY_CODE,
            "indicator_code": indicator_code,
            "expected_indicator_name": expected_name,
            "date_range": f"{START_YEAR}-{END_YEAR}",
            "retrieved_at_utc": retrieved_at,
            "api_pages": raw_pages,
        }

        raw_file = RAW_DIR / f"{indicator_code}.json"

        with open(raw_file, "w", encoding="utf-8") as file:
            json.dump(
                raw_output,
                file,
                ensure_ascii=False,
                indent=2,
            )

        for record in records:

            all_data.append({
                "country_code": record.get("countryiso3code"),
                "country_name": record.get("country", {}).get("value"),
                "year": record.get("date"),
                "indicator_code": indicator_code,
                "indicator_name": record.get("indicator", {}).get(
                    "value", expected_name
                ),
                "value": record.get("value"),
                "unit": record.get("unit"),
                "obs_status": record.get("obs_status"),
                "decimal": record.get("decimal"),
                "footnote": record.get("footnote"),
            })

        collection_log.append({
            "indicator_code": indicator_code,
            "expected_indicator_name": expected_name,
            "records_returned": len(records),
            "status": "success",
            "error": None,
        })

        logging.info(
            "Completed %s: %s records",
            indicator_code,
            len(records),
        )

    except Exception as error:

        logging.exception(
            "Failed to download %s",
            indicator_code,
        )

        collection_log.append({
            "indicator_code": indicator_code,
            "expected_indicator_name": expected_name,
            "records_returned": 0,
            "status": "failed",
            "error": str(error),
        })


# ---------------------------------------------------------
# 5. Create the combined long-format dataset
# ---------------------------------------------------------

columns = [
    "country_code",
    "country_name",
    "year",
    "indicator_code",
    "indicator_name",
    "value",
    "unit",
    "obs_status",
    "decimal",
    "footnote",
]

long_df = pd.DataFrame(all_data, columns=columns)

if not long_df.empty:

    long_df["year"] = pd.to_numeric(
        long_df["year"], errors="coerce"
    ).astype("Int64")

    long_df["value"] = pd.to_numeric(
        long_df["value"], errors="coerce"
    )

    long_df = long_df.sort_values(
        ["indicator_code", "year"]
    )

long_file = PROCESSED_DIR / "tanzania_wdi_long.csv"

long_df.to_csv(
    long_file,
    index=False,
)


# ---------------------------------------------------------
# 6. Create the wide-format dataset
# ---------------------------------------------------------

year_frame = pd.DataFrame({
    "year": range(START_YEAR, END_YEAR + 1)
})

wide_df = year_frame.copy()

if not long_df.empty:

    valid_data = long_df.dropna(subset=["year"])

    pivot = valid_data.pivot_table(
        index="year",
        columns="indicator_code",
        values="value",
        aggfunc="first",
    )

    pivot = pivot.reset_index()

    pivot["year"] = pivot["year"].astype(int)

    wide_df = wide_df.merge(
        pivot,
        on="year",
        how="left",
    )

# Ensure all proposed indicators have a column.
for indicator_code in INDICATORS:

    if indicator_code not in wide_df.columns:
        wide_df[indicator_code] = pd.NA

wide_df = wide_df.sort_values("year")

wide_file = PROCESSED_DIR / "tanzania_wdi_wide.csv"

wide_df.to_csv(
    wide_file,
    index=False,
)


# ---------------------------------------------------------
# 7. Generate the coverage report
# ---------------------------------------------------------

coverage_rows = []

for indicator_code, expected_name in INDICATORS.items():

    indicator_data = long_df[
        long_df["indicator_code"] == indicator_code
    ].copy()

    observed = indicator_data.dropna(
        subset=["value", "year"]
    )

    available_years = sorted(
        observed["year"].astype(int).unique().tolist()
    )

    coverage_rows.append({
        "indicator_code": indicator_code,
        "indicator_name": expected_name,
        "observations_returned": len(indicator_data),
        "non_missing_observations": len(observed),
        "first_available_year": (
            min(available_years) if available_years else None
        ),
        "last_available_year": (
            max(available_years) if available_years else None
        ),
        "years_with_values": len(available_years),
        "missing_years_in_period": (
            (END_YEAR - START_YEAR + 1) - len(available_years)
        ),
    })

coverage_df = pd.DataFrame(coverage_rows)

coverage_file = (
    PROCESSED_DIR / "tanzania_wdi_coverage.csv"
)

coverage_df.to_csv(
    coverage_file,
    index=False,
)


# ---------------------------------------------------------
# 8. Save collection log and metadata
# ---------------------------------------------------------

log_df = pd.DataFrame(collection_log)

log_file = PROCESSED_DIR / "download_log.csv"

log_df.to_csv(
    log_file,
    index=False,
)

metadata = {
    "project": "Tanzania Poverty and Economic Growth Research",
    "source": "World Bank World Development Indicators",
    "source_id": 2,
    "country": "Tanzania",
    "country_code": COUNTRY_CODE,
    "start_year": START_YEAR,
    "end_year": END_YEAR,
    "retrieved_at_utc": retrieved_at,
    "api_version": "V2",
    "api_base_url": BASE_URL,
    "indicators": INDICATORS,
    "data_note": (
        "Missing observations are retained as missing. "
        "No interpolation or imputation has been performed."
    ),
}

metadata_file = PROCESSED_DIR / "collection_metadata.json"

with open(metadata_file, "w", encoding="utf-8") as file:

    json.dump(
        metadata,
        file,
        ensure_ascii=False,
        indent=2,
    )


# ---------------------------------------------------------
# 9. Display final summary
# ---------------------------------------------------------

print("\n" + "=" * 65)
print("WORLD BANK DATA COLLECTION SUMMARY")
print("=" * 65)

print(f"Country: Tanzania ({COUNTRY_CODE})")
print(f"Period: {START_YEAR}-{END_YEAR}")
print(f"Indicators requested: {len(INDICATORS)}")
print(f"Indicators successful: {(log_df['status'] == 'success').sum()}")
print(f"Indicators failed: {(log_df['status'] == 'failed').sum()}")
print(f"Total observations returned: {len(long_df)}")

print("\nINDICATOR COVERAGE")
print(coverage_df.to_string(index=False))

print("\nCOLLECTION STATUS")
print(log_df.to_string(index=False))

print("\nOUTPUT FILES")
print(f"Raw responses: {RAW_DIR}")
print(f"Processed data: {PROCESSED_DIR}")

print("\nCollection completed.")
