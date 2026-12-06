
# Data Source Register

## 1. World Bank – World Development Indicators

**Source:** World Bank, World Development Indicators (WDI)

**Country:** Tanzania (TZA)

**API:** https://api.worldbank.org/v2

**Source ID:** 2 (World Development Indicators)

**Collection period:** 1970–2025

**Collection date:** 5 December 2026

**Access method:** World Bank API V2

**Raw data location:** `data/raw/world_bank/`

**Processed data location:** `data/processed/world_bank/`

### Indicators collected

| Indicator code | Indicator | Available years |
|---|---|---|
| NY.GDP.MKTP.KD.ZG | GDP growth (annual %) | 1970–2025 |
| NY.GDP.PCAP.KD.ZG | GDP per capita growth (annual %) | 1970–2025 |
| NY.GDP.MKTP.KD | GDP (constant US$) | 1970–2025 |
| FP.CPI.TOTL.ZG | Inflation, consumer prices (annual %) | 1970–2025 |
| BX.KLT.DINV.WD.GD.ZS | FDI net inflows (% of GDP) | 1970–2025 |
| NE.TRD.GNFS.ZS | Trade (% of GDP) | 1990–2025 |
| SL.UEM.TOTL.ZS | Unemployment, total (% of labour force) | 1991–2025 |
| SI.POV.NAHC | Poverty headcount ratio at national poverty lines | 1991, 2000, 2007, 2011, 2018 |
| SI.POV.GINI | Gini index | 1991, 2000, 2007, 2011, 2018 |

### Collection and quality audit

- Total records: 504
- Indicators: 9
- Duplicate records: 0
- Country consistency: Passed
- Year range: Passed
- Numeric values: Passed
- Missing values: 143
- Source values modified: No

### Research use

The WDI dataset will support national-level descriptive analysis of Tanzania's economic growth and macroeconomic trends.

The poverty headcount and Gini indicators will be retained as survey-year observations. Missing years will not be interpolated.

WDI monetary poverty estimates will not be treated as equivalent to the Alkire–Foster multidimensional poverty measure.

The WDI dataset will not be merged directly with household survey records for household-level machine learning.

### Limitations and pending checks

1. Verify indicator definitions and measurement units using official World Bank metadata.
2. Investigate the unusually negative GDP and GDP per capita growth observations in 1970.
3. Verify the status and data vintage of 2025 observations.
4. Confirm the definition and source of the unemployment series.
5. Retain survey-year poverty and inequality observations without interpolation.

### Reproducibility

Collection script: `scripts/download_world_bank.py`

Quality audit script: `scripts/audit_world_bank.py`

Processed long-format file: `tanzania_wdi_long.csv`

Processed wide-format file: `tanzania_wdi_wide.csv`

### UNCTAD trade and FDI data

Collection date: 5 December 2026

Source: UNCTAD

Datasets collected:
- Merchandise exports
- Merchandise imports
- FDI inflows
- FDI outflows

Country extracted: United Republic of Tanzania

Coverage:
- Merchandise exports and imports: 1948–2025
- FDI inflows and outflows: 1990–2025

Units:
- Merchandise trade: Millions of US dollars at current prices
- FDI: Millions of dollars

Processing:
Original all-country downloads are preserved in `data/raw/unctad/`.
Tanzania-only datasets were extracted into `data/processed/unctad/`.

Quality audit:
All four extracted series have complete annual records for their
reported periods, with no missing values. The extraction audit is
available at `data/processed/unctad/unctad_extraction_audit.csv`.

Limitations:
Completeness checks do not independently validate the reported
values. FDI outflow values, particularly zero observations, require
further review before interpretation.
### UN Global SDG Indicators Database

Collection date: 6 December 2026

Source: United Nations Statistics Division
Database: https://unstats.un.org/sdgs/indicators/en/
API: https://unstats.un.org/SDGAPI/v1/sdg

Country: United Republic of Tanzania
M49 country code: 834

Catalogue:
- 251 indicators
- 713 unique series requested
- 513 series returned observations
- 200 series without observations for Tanzania

Coverage: 1980–2026

Data preparation:
- Original series-level API observations: 13,782
- Unique observations after separating indicator associations: 12,394
- Indicator-to-series mapping records: 564
- Missing values in prepared observations: 435
- Conflicting measurement fields in repeated observation groups: 0

Candidate screening:
- 76 candidate series
- 41 candidate indicators
- Selected using relevant poverty, nutrition, health, education,
  water, sanitation, energy, employment and inequality targets.

Files:
- Raw catalogue: data/raw/un_sdg/
- Raw API responses: data/raw/un_sdg/series_api_responses/
- Prepared observations: data/processed/un_sdg/tanzania_sdg_unique_observations.csv
- Indicator mapping: data/processed/un_sdg/tanzania_sdg_indicator_mapping.csv
- Preparation audit: data/processed/un_sdg/tanzania_sdg_preparation_audit.csv
- Candidate shortlist: data/processed/un_sdg/tanzania_sdg_candidate_shortlist.csv

Limitations:
The observations have varying coverage and frequency. Candidate
indicators require individual review before analytical use. Some
series overlap with World Bank WDI indicators. National SDG
observations are contextual data and must not be treated as
household-level variables.
