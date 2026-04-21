import argparse
import json
from pathlib import Path

from legal_pipeline import DATASETS_DIR, LEGAL_TEXTS_DIR, MANIFEST_PATH, RAW_DIR, build_dataset


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Deterministic multi-Act legal text extraction pipeline."
    )
    parser.add_argument("--raw-dir", type=Path, default=RAW_DIR)
    parser.add_argument("--manifest", type=Path, default=MANIFEST_PATH)
    parser.add_argument("--output-dir", type=Path, default=LEGAL_TEXTS_DIR)
    parser.add_argument("--only", nargs="*", help="Optional file names, stems, or law codes to process.")
    parser.add_argument("--limit", type=int, help="Process only the first N matching PDFs.")
    args = parser.parse_args()

    summaries = build_dataset(
        raw_dir=args.raw_dir,
        manifest_path=args.manifest,
        output_dir=args.output_dir,
        only=args.only,
        limit=args.limit,
    )

    total_sections = sum(int(item["final_sections"]) for item in summaries)
    flagged_sections = sum(int(item["flagged_sections"]) for item in summaries)
    ocr_pages = sum(int(item["ocr_pages"]) for item in summaries)

    print("\nDeterministic build complete.")
    print(f"Acts processed      : {len(summaries)}")
    print(f"Sections extracted  : {total_sections}")
    print(f"Flagged sections    : {flagged_sections}")
    print(f"OCR fallback pages  : {ocr_pages}")
    print(f"Summary file        : {args.output_dir / '_build_summary.json'}")


if __name__ == "__main__":
    main()
