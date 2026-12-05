"""Prepare Tanzania's selected series from the IMF October 2026 WEO workbook.

Run from the research project root:
    python scripts/download_imf_weo.py

Supports both the pre-October-2025 WEO column layout (WEO Subject Code / ISO)
 and the newer IMF Data Portal layout (INDICATOR.ID / COUNTRY.ID).
The original workbook is retained unchanged.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

import pandas as pd
import requests

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "imf"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed" / "imf"
WORKBOOK_PATH = RAW_DIR / "WEOOct2026all.xlsx"

SOURCE_URL = (
    "https://data.imf.org/-/media/iData/External-Storage/Documents/"
    "0FA3DC49A04D446E9D69DBEB29979E1C/en/WEOOct2026all.xlsx"
)
SOURCE_PAGE = "https://data.imf.org/datasets/WEO"
SOURCE_VINTAGE = "October 2026 World Economic Outlook"
COUNTRY_ISO3 = "TZA"
START_YEAR = 1980
END_YEAR = 2025

# Selected to complement and cross-check WDI, not to duplicate every WDI series.
# These are the WEO indicator IDs (formerly called WEO Subject Codes).
SELECTED_SERIES = {
    "NGDP_RPCH": "Real GDP growth",
    "NGDPD": "GDP, current prices",
    "NGDPDPC": "GDP per capita, current prices",
    "PCPIPCH": "Inflation rate, average consumer prices",
    "PCPIEPCH": "Inflation rate, end-of-period consumer prices",
    "BCA_NGDPD": "Current account balance, percent of GDP",
    "LUR": "Unemployment rate",
    "GGXCNL_NGDP": "General government net lending/borrowing, percent of GDP",
    "GGXWDG_NGDP": "General government gross debt, percent of GDP",
}


def normalized_name(value: object) -> str:
    return re.sub(r"[^a-z0-9]", "", str(value).lower())


def find_column(columns: Iterable[object], candidates: Iterable[str]) -> object | None:
    lookup = {normalized_name(c): c for c in columns}
    for candidate in candidates:
        found = lookup.get(normalized_name(candidate))
        if found is not None:
            return found
    return None


def download_workbook() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if WORKBOOK_PATH.exists() and WORKBOOK_PATH.stat().st_size > 100_000:
        print(f"Existing IMF workbook found: {WORKBOOK_PATH}")
        return

    print("Downloading the IMF October 2026 WEO workbook...")
    response = requests.get(
        SOURCE_URL,
        timeout=120,
        headers={"User-Agent": "Mozilla/5.0 (compatible; TanzaniaResearchDataDownloader/1.0)"},
    )
    response.raise_for_status()
    if not response.content.startswith(b"PK"):
        raise RuntimeError(
            "The IMF response was not an XLSX file. Download the workbook manually "
            "from the official WEO page and save it as "
            f"{WORKBOOK_PATH.name} in {RAW_DIR}."
        )
    WORKBOOK_PATH.write_bytes(response.content)
    print(f"Saved original workbook: {WORKBOOK_PATH}")


def prepare_data() -> None:
    if not WORKBOOK_PATH.exists():
        raise FileNotFoundError(
            f"IMF workbook not found: {WORKBOOK_PATH}. Download the October 2026 "
            "WEO Entire Dataset in Excel and save it at this location."
        )

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    try:
        excel = pd.ExcelFile(WORKBOOK_PATH)
    except Exception as exc:
        raise RuntimeError(f"Cannot read the IMF workbook at {WORKBOOK_PATH}: {exc}") from exc

    sheet_name = next((s for s in excel.sheet_names if normalized_name(s) == "countries"), None)
    if sheet_name is None:
        raise RuntimeError(
            f"Expected a 'Countries' sheet. Workbook sheets found: {excel.sheet_names}"
        )

    df = pd.read_excel(WORKBOOK_PATH, sheet_name=sheet_name)
    if df.empty:
        raise RuntimeError("The IMF Countries sheet is empty.")

    # IMF changed its WEO workbook schema from October 2025 onward:
    # WEO Subject Code -> INDICATOR.ID; ISO -> COUNTRY.ID.
    iso_col = find_column(df.columns, ["COUNTRY.ID", "ISO", "ISO3", "ISO Code", "Country ISO Code"])
    country_col = find_column(df.columns, ["COUNTRY", "Country Name", "Economy"])
    code_col = find_column(df.columns, ["INDICATOR.ID", "WEO Subject Code", "Subject Code"])
    label_col = find_column(df.columns, ["INDICATOR", "Subject Descriptor", "Series Name"])
    description_col = find_column(df.columns, ["INDICATOR.Description", "Indicator Description"])
    unit_col = find_column(df.columns, ["UNIT", "Units", "Unit"])
    scale_col = find_column(df.columns, ["SCALE", "Scale"])
    latest_actual_col = find_column(
        df.columns, ["LATEST_ACTUAL_ANNUAL_DATA", "Estimates Start After"]
    )
    series_id_col = find_column(df.columns, ["SERIES_CODE"])
    frequency_col = find_column(df.columns, ["FREQUENCY", "Frequency"])

    if code_col is None:
        raise RuntimeError(
            "Could not identify the WEO indicator-code column. Expected INDICATOR.ID "
            "or the older WEO Subject Code column. Columns found: "
            f"{list(df.columns)}"
        )

    # The new workbook uses COUNTRY.ID (ISO3); older files use ISO.
    country_df = pd.DataFrame()
    if iso_col is not None:
        iso_values = df[iso_col].astype("string").str.strip().str.upper()
        country_df = df[iso_values.eq(COUNTRY_ISO3)].copy()

    if country_df.empty and country_col is not None:
        country_mask = df[country_col].astype("string").str.contains(
            r"Tanzania", case=False, na=False
        )
        country_df = df[country_mask].copy()

    if country_df.empty:
        raise RuntimeError(
            "No Tanzania rows were found. Check COUNTRY.ID/ISO and COUNTRY columns "
            "in the workbook."
        )

    country_df[code_col] = country_df[code_col].astype("string").str.strip()
    selected = country_df[country_df[code_col].isin(SELECTED_SERIES)].copy()

    year_columns: dict[object, int] = {}
    for col in df.columns:
        match = re.fullmatch(r"(19|20)\d{2}", str(col).strip())
        if match:
            year = int(str(col).strip())
            if START_YEAR <= year <= END_YEAR:
                year_columns[col] = year

    if not year_columns:
        raise RuntimeError(
            f"No annual columns from {START_YEAR} to {END_YEAR} were identified."
        )

    if selected.empty:
        present_codes = sorted(country_df[code_col].dropna().astype(str).unique().tolist())
        raise RuntimeError(
            "None of the selected WEO indicator IDs were found for Tanzania. "
            f"Available IDs include: {present_codes[:60]}"
        )

    # Preserve the source metadata that helps interpret each series and the WEO vintage.
    metadata_candidates = [
        series_id_col,
        country_col,
        iso_col,
        code_col,
        label_col,
        description_col,
        frequency_col,
        unit_col,
        scale_col,
        latest_actual_col,
        find_column(df.columns, ["COUNTRY_UPDATE_DATE"]),
        find_column(df.columns, ["PUBLICATION_DATE"]),
        find_column(df.columns, ["UPDATE_DATE"]),
        find_column(df.columns, ["METHODOLOGY.ID"]),
        find_column(df.columns, ["METHODOLOGY_NOTES"]),
        find_column(df.columns, ["HISTORICAL_DATA_SOURCE"]),
        find_column(df.columns, ["BASE_YEAR"]),
        find_column(df.columns, ["START_END_MONTHS_OF_REPORTING_YEAR"]),
        find_column(df.columns, ["BASIS_OF_PROJECTIONS"]),
        find_column(df.columns, ["VALUATION"]),
        find_column(df.columns, ["PRIMARY_DOMESTIC_CURRENCY"]),
    ]
    id_vars = []
    for col in metadata_candidates:
        if col is not None and col in selected.columns and col not in id_vars:
            id_vars.append(col)

    long_df = selected[id_vars + list(year_columns.keys())].melt(
        id_vars=id_vars,
        value_vars=list(year_columns.keys()),
        var_name="year_column",
        value_name="value",
    )
    year_lookup = {str(k).strip(): v for k, v in year_columns.items()}
    long_df["year"] = long_df["year_column"].astype(str).str.strip().map(year_lookup)
    long_df["value"] = pd.to_numeric(long_df["value"], errors="coerce")
    long_df["indicator_id"] = long_df[code_col].astype("string")
    long_df["series_label"] = long_df["indicator_id"].map(SELECTED_SERIES)
    long_df["source_vintage"] = SOURCE_VINTAGE
    long_df["downloaded_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")

    if latest_actual_col is not None:
        latest_actual = pd.to_numeric(long_df[latest_actual_col], errors="coerce")
        long_df["latest_actual_annual_data"] = latest_actual
        long_df["observation_status"] = "not_classified"
        valid = latest_actual.notna() & long_df["year"].notna()
        long_df.loc[valid & (long_df["year"] <= latest_actual), "observation_status"] = (
            "at_or_before_latest_actual_year"
        )
        long_df.loc[valid & (long_df["year"] > latest_actual), "observation_status"] = (
            "after_latest_actual_year_estimate_or_projection"
        )
    else:
        long_df["latest_actual_annual_data"] = pd.NA
        long_df["observation_status"] = "not_classified_by_workbook_metadata"

    rename_map = {code_col: "source_indicator_id"}
    if series_id_col is not None:
        rename_map[series_id_col] = "imf_series_code"
    if country_col is not None:
        rename_map[country_col] = "country"
    if iso_col is not None:
        rename_map[iso_col] = "iso3"
    if label_col is not None:
        rename_map[label_col] = "imf_indicator"
    if description_col is not None:
        rename_map[description_col] = "indicator_description"
    if unit_col is not None:
        rename_map[unit_col] = "unit"
    if scale_col is not None:
        rename_map[scale_col] = "scale"
    long_df = long_df.rename(columns=rename_map)

    long_df = long_df.sort_values(["indicator_id", "year"]).reset_index(drop=True)
    long_path = PROCESSED_DIR / "tanzania_weo_oct2026_selected_long.csv"
    long_df.to_csv(long_path, index=False)

    wide_df = long_df.pivot_table(
        index="year", columns="indicator_id", values="value", aggfunc="first"
    ).reset_index()
    wide_df.columns.name = None
    wide_path = PROCESSED_DIR / "tanzania_weo_oct2026_selected_wide.csv"
    wide_df.to_csv(wide_path, index=False)

    coverage_rows = []
    for (indicator_id, series_label), group in long_df.groupby(
        ["indicator_id", "series_label"], dropna=False
    ):
        valid = group.loc[group["value"].notna(), "year"]
        coverage_rows.append(
            {
                "indicator_id": indicator_id,
                "series_label": series_label,
                "first_year": int(valid.min()) if not valid.empty else pd.NA,
                "last_year": int(valid.max()) if not valid.empty else pd.NA,
                "non_missing": int(group["value"].notna().sum()),
                "missing": int(group["value"].isna().sum()),
            }
        )
    coverage = pd.DataFrame(coverage_rows)
    coverage_path = PROCESSED_DIR / "tanzania_weo_oct2026_coverage.csv"
    coverage.to_csv(coverage_path, index=False)

    found_codes = set(selected[code_col].dropna().astype(str).unique())
    expected_missing = sorted(set(SELECTED_SERIES) - found_codes)
    metadata = {
        "source": "International Monetary Fund, World Economic Outlook",
        "vintage": SOURCE_VINTAGE,
        "official_source_page": SOURCE_PAGE,
        "direct_workbook_url": SOURCE_URL,
        "country": "United Republic of Tanzania",
        "iso3": COUNTRY_ISO3,
        "year_filter": [START_YEAR, END_YEAR],
        "selected_series": SELECTED_SERIES,
        "series_not_found": expected_missing,
        "workbook_schema": "October 2025 onward IMF Data Portal schema" if normalized_name(code_col) == "indicatorid" else "legacy WEO workbook schema",
        "original_file": str(WORKBOOK_PATH.relative_to(PROJECT_ROOT)),
        "outputs": [
            str(long_path.relative_to(PROJECT_ROOT)),
            str(wide_path.relative_to(PROJECT_ROOT)),
            str(coverage_path.relative_to(PROJECT_ROOT)),
        ],
        "retrieved_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "important_note": (
            "Preserve the WEO vintage and the latest-actual-year metadata. Years after "
            "LATEST_ACTUAL_ANNUAL_DATA are IMF estimates or projections; do not treat "
            "them as observed historical outcomes. Values may differ from WDI because "
            "of source definitions, country-desk estimates, revisions and publication vintage."
        ),
    }
    metadata_path = PROCESSED_DIR / "tanzania_weo_oct2026_metadata.json"
    with metadata_path.open("w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    print("\nIMF WEO preparation complete.")
    print(f"Tanzania rows in source workbook: {len(country_df):,}")
    print(f"Selected series found: {len(found_codes)} / {len(SELECTED_SERIES)}")
    if expected_missing:
        print("Selected indicator IDs not found:", ", ".join(expected_missing))
    print(f"Year range requested: {START_YEAR}-{END_YEAR}")
    print(f"Long data: {long_path}")
    print(f"Wide data: {wide_path}")
    print(f"Coverage: {coverage_path}")
    print(f"Metadata: {metadata_path}")
    print("Review coverage and observation_status before using these data.")


def main() -> int:
    try:
        download_workbook()
        prepare_data()
        return 0
    except Exception as exc:
        print(f"\nERROR: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
