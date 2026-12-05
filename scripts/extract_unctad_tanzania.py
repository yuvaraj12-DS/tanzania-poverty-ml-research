"""
Extract United Republic of Tanzania records from the four UNCTAD source files.

Inputs (kept unchanged):
  data/raw/unctad/merchandise_trade/Trade in merchandise-exports.csv
  data/raw/unctad/merchandise_trade/Trade in merchandise-imports.csv
  data/raw/unctad/fdi/fdi_inflows.xlsx
  data/raw/unctad/fdi/fdi_outflows.xlsx

Outputs:
  data/processed/unctad/tanzania_merchandise_trade.csv
  data/processed/unctad/tanzania_fdi.csv
  data/processed/unctad/unctad_extraction_audit.csv

Uses only the Python standard library.
"""

import argparse
import csv
import posixpath
import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path


COUNTRY = "United Republic of Tanzania"

MAIN_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG_REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"


def as_number(value):
    """Convert a source value to a number; leave missing/non-numeric values empty."""
    if value is None:
        return None
    value = str(value).strip()
    if value == "" or value in {"..", "-", "—"}:
        return None
    try:
        number = float(value)
        return int(number) if number.is_integer() else number
    except ValueError:
        return None


def extract_trade_file(path, output_prefix):
    """Read the single Tanzania row from one UNCTAD wide CSV file."""
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames or "Economy_Label" not in reader.fieldnames:
            raise ValueError(f"Economy_Label column not found in {path.name}")

        matches = [
            row for row in reader
            if row.get("Economy_Label", "").strip() == COUNTRY
        ]

    if len(matches) != 1:
        raise ValueError(
            f"Expected exactly one Tanzania row in {path.name}; found {len(matches)}"
        )

    source_row = matches[0]
    annual_fields = {}

    for field in source_row:
        match = re.match(r"^(\d{4})_.*_(Value|Footnote|MissingValue)$", field)
        if match:
            year, field_type = match.groups()
            annual_fields.setdefault(int(year), {})[field_type] = field

    result = {}
    for year, fields in annual_fields.items():
        raw_value = source_row.get(fields.get("Value", ""), "")
        result[year] = {
            f"{output_prefix}_value": as_number(raw_value),
            f"{output_prefix}_footnote": source_row.get(fields.get("Footnote", ""), ""),
            f"{output_prefix}_missing_value_code": source_row.get(
                fields.get("MissingValue", ""), ""
            ),
        }

    return result


def excel_column_index(cell_reference):
    """Convert an Excel cell reference such as AK96 to a zero-based column index."""
    letters = re.match(r"([A-Z]+)", cell_reference.upper()).group(1)
    number = 0
    for letter in letters:
        number = number * 26 + ord(letter) - ord("A") + 1
    return number - 1


def read_first_xlsx_sheet(path):
    """Read basic cell values from the first worksheet of an .xlsx file."""
    with zipfile.ZipFile(path) as workbook:
        shared_strings = []
        if "xl/sharedStrings.xml" in workbook.namelist():
            root = ET.fromstring(workbook.read("xl/sharedStrings.xml"))
            for item in root.findall(f"{{{MAIN_NS}}}si"):
                text = "".join(
                    node.text or ""
                    for node in item.iter(f"{{{MAIN_NS}}}t")
                )
                shared_strings.append(text)

        book_root = ET.fromstring(workbook.read("xl/workbook.xml"))
        first_sheet = book_root.find(
            f".//{{{MAIN_NS}}}sheets/{{{MAIN_NS}}}sheet"
        )
        if first_sheet is None:
            raise ValueError(f"No worksheet found in {path.name}")

        relationship_id = first_sheet.attrib[f"{{{REL_NS}}}id"]
        rel_root = ET.fromstring(workbook.read("xl/_rels/workbook.xml.rels"))
        target = None
        for relation in rel_root.findall(f"{{{PKG_REL_NS}}}Relationship"):
            if relation.attrib.get("Id") == relationship_id:
                target = relation.attrib["Target"]
                break
        if target is None:
            raise ValueError(f"Worksheet relationship not found in {path.name}")

        sheet_path = (
            target.lstrip("/")
            if target.startswith("/")
            else posixpath.normpath(posixpath.join("xl", target))
        )
        sheet_root = ET.fromstring(workbook.read(sheet_path))
        sheet_data = sheet_root.find(f"{{{MAIN_NS}}}sheetData")
        if sheet_data is None:
            raise ValueError(f"No worksheet data found in {path.name}")

        rows = []
        for row_element in sheet_data.findall(f"{{{MAIN_NS}}}row"):
            values = {}
            for cell in row_element.findall(f"{{{MAIN_NS}}}c"):
                col = excel_column_index(cell.attrib["r"])
                cell_type = cell.attrib.get("t")
                value_element = cell.find(f"{{{MAIN_NS}}}v")

                if cell_type == "inlineStr":
                    value = "".join(
                        node.text or ""
                        for node in cell.iter(f"{{{MAIN_NS}}}t")
                    )
                elif value_element is None:
                    value = ""
                else:
                    value = value_element.text or ""
                    if cell_type == "s":
                        value = shared_strings[int(value)]

                values[col] = value
            rows.append(values)

    return rows


def extract_fdi_file(path):
    """Extract Tanzania's annual FDI values from a UNCTAD workbook."""
    rows = read_first_xlsx_sheet(path)

    header = next(
        (row for row in rows if row.get(0, "").strip() == "Region/economy"),
        None,
    )
    country_row = next(
        (row for row in rows if row.get(0, "").strip() == COUNTRY),
        None,
    )

    if header is None or country_row is None:
        raise ValueError(f"Could not find year header or Tanzania row in {path.name}")

    values = {}
    for col, year_text in header.items():
        if col == 0 or not re.fullmatch(r"\d{4}", str(year_text).strip()):
            continue
        year = int(str(year_text).strip())
        values[year] = as_number(country_row.get(col, ""))

    return values


def write_csv(path, rows, fieldnames):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(
        description="Extract Tanzania-only rows from UNCTAD trade and FDI files."
    )
    parser.add_argument(
        "--project-root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Project root (defaults to the parent directory of scripts/).",
    )
    args = parser.parse_args()
    root = args.project_root

    exports_path = root / "data/raw/unctad/merchandise_trade/Trade in merchandise-exports.csv"
    imports_path = root / "data/raw/unctad/merchandise_trade/Trade in merchandise-imports.csv"
    inflows_path = root / "data/raw/unctad/fdi/fdi_inflows.xlsx"
    outflows_path = root / "data/raw/unctad/fdi/fdi_outflows.xlsx"

    required = [exports_path, imports_path, inflows_path, outflows_path]
    missing_files = [str(path) for path in required if not path.exists()]
    if missing_files:
        raise FileNotFoundError("Missing input file(s):\n" + "\n".join(missing_files))

    exports = extract_trade_file(exports_path, "exports")
    imports = extract_trade_file(imports_path, "imports")
    trade_years = sorted(set(exports) | set(imports))

    trade_rows = []
    for year in trade_years:
        trade_rows.append({
            "year": year,
            **exports.get(year, {}),
            **imports.get(year, {}),
        })

    inflows = extract_fdi_file(inflows_path)
    outflows = extract_fdi_file(outflows_path)
    fdi_years = sorted(set(inflows) | set(outflows))
    fdi_rows = [
        {
            "year": year,
            "fdi_inflows_million_dollars": inflows.get(year),
            "fdi_outflows_million_dollars": outflows.get(year),
        }
        for year in fdi_years
    ]

    output_dir = root / "data/processed/unctad"
    trade_output = output_dir / "tanzania_merchandise_trade.csv"
    fdi_output = output_dir / "tanzania_fdi.csv"
    audit_output = output_dir / "unctad_extraction_audit.csv"

    trade_fields = [
        "year",
        "exports_value",
        "exports_footnote",
        "exports_missing_value_code",
        "imports_value",
        "imports_footnote",
        "imports_missing_value_code",
    ]
    fdi_fields = [
        "year",
        "fdi_inflows_million_dollars",
        "fdi_outflows_million_dollars",
    ]

    write_csv(trade_output, trade_rows, trade_fields)
    write_csv(fdi_output, fdi_rows, fdi_fields)

    audit_rows = []
    for dataset, years, column in [
        ("Merchandise exports", exports, "exports_value"),
        ("Merchandise imports", imports, "imports_value"),
        ("FDI inflows", inflows, None),
        ("FDI outflows", outflows, None),
    ]:
        vals = list(years.values()) if column is None else [
            row[column] for row in years.values()
        ]
        nonmissing = sum(value is not None for value in vals)
        audit_rows.append({
            "dataset": dataset,
            "country": COUNTRY,
            "first_year": min(years) if years else "",
            "last_year": max(years) if years else "",
            "year_count": len(years),
            "nonmissing_values": nonmissing,
            "missing_values": len(vals) - nonmissing,
            "source_unit": (
                "Millions of US dollars at current prices"
                if dataset.startswith("Merchandise")
                else "Millions of dollars"
            ),
        })

    write_csv(
        audit_output,
        audit_rows,
        [
            "dataset", "country", "first_year", "last_year",
            "year_count", "nonmissing_values", "missing_values", "source_unit",
        ],
    )

    print("UNCTAD Tanzania extraction completed.")
    print(f"Trade: {trade_output} ({len(trade_rows)} years)")
    print(f"FDI:   {fdi_output} ({len(fdi_rows)} years)")
    print(f"Audit: {audit_output}")
    print("Original files in data/raw/unctad were not modified.")


if __name__ == "__main__":
    main()
