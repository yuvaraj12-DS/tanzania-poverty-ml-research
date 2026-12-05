
from pathlib import Path
import re

from pypdf import PdfReader


PROJECT_ROOT = Path(__file__).resolve().parents[1]

NPS_PDF = (
    PROJECT_ROOT
    / "references"
    / "nps"
    / "nps_wave5_household_individual_questionnaire.pdf"
)

DHS_DO = (
    PROJECT_ROOT
    / "references"
    / "undp_ophi"
    / "Tanzania_DHS_2022_MPI_2024.do"
)

OUTPUT_DIR = PROJECT_ROOT / "outputs" / "reports"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

KEYWORDS = {
    "Nutrition": [
        "height", "weight", "anthropometry",
        "nutrition", "stunting", "wasting", "underweight"
    ],
    "Child mortality": [
        "death", "died", "birth history",
        "child mortality", "survival"
    ],
    "Years of schooling": [
        "years of schooling", "highest grade",
        "education", "completed", "schooling"
    ],
    "School attendance": [
        "attend school", "currently attending",
        "school attendance", "enrolled"
    ],
    "Cooking fuel": [
        "cooking fuel", "fuel used", "cook",
        "firewood", "charcoal"
    ],
    "Sanitation": [
        "toilet", "latrine", "sanitation",
        "flush", "pit latrine"
    ],
    "Drinking water": [
        "drinking water", "water source",
        "water collection", "water supply"
    ],
    "Electricity": [
        "electricity", "electric power", "lighting"
    ],
    "Housing": [
        "floor material", "roof material",
        "wall material", "dwelling"
    ],
    "Assets": [
        "household assets", "owns", "ownership",
        "radio", "television", "bicycle",
        "motorcycle", "refrigerator", "car"
    ],
}


def extract_pdf_text(pdf_path):
    if not pdf_path.exists():
        print(f"PDF NOT FOUND: {pdf_path}")
        return ""

    reader = PdfReader(str(pdf_path))
    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        pages.append(f"\n[PAGE {page_number}]\n{text}")

    print(f"PDF pages extracted: {len(reader.pages)}")
    return "\n".join(pages)


def extract_do_text(do_path):
    if not do_path.exists():
        print(f"DO FILE NOT FOUND: {do_path}")
        return ""

    return do_path.read_text(
        encoding="utf-8",
        errors="replace"
    )


def find_keyword_context(text, keywords, context=180):
    results = []
    lower_text = text.lower()

    for keyword in keywords:
        pattern = re.escape(keyword.lower())

        for match in re.finditer(pattern, lower_text):
            start = max(0, match.start() - context)
            end = min(len(text), match.end() + context)

            excerpt = text[start:end]
            results.append((keyword, excerpt))

            if len(results) >= 12:
                return results

    return results


def audit_source(source_name, text):
    lines = []
    lines.append("=" * 75)
    lines.append(source_name)
    lines.append("=" * 75)

    if not text.strip():
        lines.append("No text extracted.")
        return "\n".join(lines)

    for indicator, keywords in KEYWORDS.items():
        lines.append(f"\nINDICATOR: {indicator}")

        matches = find_keyword_context(text, keywords)

        if not matches:
            lines.append("No keyword matches found.")
            continue

        for keyword, excerpt in matches:
            clean_excerpt = " ".join(excerpt.split())
            lines.append(f"\nKeyword: {keyword}")
            lines.append(clean_excerpt)

    return "\n".join(lines)


def main():
    print("MPI QUESTIONNAIRE AUDIT")
    print("=" * 75)

    nps_text = extract_pdf_text(NPS_PDF)
    dhs_text = extract_do_text(DHS_DO)

    nps_report = audit_source(
        "NPS WAVE 5 QUESTIONNAIRE",
        nps_text
    )

    dhs_report = audit_source(
        "UNDP/OPHI TANZANIA DHS MPI PROGRAMME",
        dhs_text
    )

    report = (
        nps_report
        + "\n\n"
        + dhs_report
    )

    output_file = OUTPUT_DIR / "mpi_questionnaire_keyword_audit.txt"
    output_file.write_text(report, encoding="utf-8")

    print("\n" + "=" * 75)
    print("AUDIT COMPLETED")
    print("=" * 75)
    print(f"Report saved to: {output_file}")
    print(f"NPS text extracted: {bool(nps_text)}")
    print(f"DHS programme extracted: {bool(dhs_text)}")


if __name__ == "__main__":
    main()
