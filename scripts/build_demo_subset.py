﻿import argparse
import csv
import json
import re
from pathlib import Path
from typing import Dict, List, Sequence

from build_vectorDB import build_vector_database

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASETS_DIR = PROJECT_ROOT / 'datasets'
SOURCE_LEGAL_DIR = DATASETS_DIR / 'legal_texts'
SOURCE_MANIFEST = DATASETS_DIR / 'acts_manifest.csv'
DEMO_ROOT = DATASETS_DIR / 'demo_subset'
DEMO_LEGAL_DIR = DEMO_ROOT / 'legal_texts'
DEMO_VECTOR_DIR = DEMO_ROOT / 'vector_db'
DEMO_SUMMARY_PATH = DEMO_ROOT / 'demo_summary.json'

DEFAULT_DEMO_ACTS = [
    'IT_ACT',
    'AADHAAR_ACT',
    'DPDP_ACT',
    'COMPANIES_ACT',
    'ARBITRATION_ACT',
    'SEBI_ACT',
    'FEMA',
    'CONSUMER_ACT',
    'CONTRACT_ACT',
    'PMLA',
]

INLINE_SECTION_RE = re.compile(r'[\]\.;:]\s+\d+[A-Z]?\.\s+[A-Z]')
ENCODING_NOISE_RE = re.compile(r'[â€œâ€â€˜â€™]')


def load_manifest() -> Dict[str, Dict[str, str]]:
    rows: Dict[str, Dict[str, str]] = {}
    with SOURCE_MANIFEST.open('r', encoding='utf-8', newline='') as handle:
        for row in csv.DictReader(handle):
            rows[row['file_name'].strip()] = row
    return rows


def suspicious_flags(section: dict) -> List[str]:
    flags = list(section.get('validation_flags', []))
    title = str(section.get('title', '')).strip()
    text = str(section.get('text', '')).strip()
    page_start = int(section.get('page_start') or 0)
    page_end = int(section.get('page_end') or 0)
    page_span = max(0, page_end - page_start)
    combined = ' '.join(part for part in [title, text[:300]] if part)

    if page_span > 12:
        flags.append('page_span_too_large')
    if INLINE_SECTION_RE.search(combined):
        flags.append('inline_section_header')
    if ENCODING_NOISE_RE.search(title):
        flags.append('title_encoding_noise')
    return sorted(set(flags))


def filter_sections(sections: Sequence[dict]) -> List[dict]:
    filtered: List[dict] = []
    for section in sections:
        combined_flags = suspicious_flags(section)
        if combined_flags:
            continue
        filtered.append(section)
    return filtered


def write_demo_summary(summary: dict) -> None:
    DEMO_ROOT.mkdir(parents=True, exist_ok=True)
    with DEMO_SUMMARY_PATH.open('w', encoding='utf-8') as handle:
        json.dump(summary, handle, indent=2, ensure_ascii=False)


def build_demo_subset(act_codes: Sequence[str]) -> dict:
    manifest = load_manifest()
    DEMO_LEGAL_DIR.mkdir(parents=True, exist_ok=True)
    DEMO_VECTOR_DIR.mkdir(parents=True, exist_ok=True)

    for path in DEMO_LEGAL_DIR.glob('*.json'):
        path.unlink()

    selected_codes = {code.upper() for code in act_codes}
    act_summaries: List[dict] = []
    total_original = 0
    total_kept = 0

    for json_path in sorted(SOURCE_LEGAL_DIR.glob('*.json')):
        if json_path.name.startswith('_'):
            continue

        source_name = json_path.with_suffix('.pdf').name
        manifest_row = manifest.get(source_name)
        if not manifest_row:
            continue
        if manifest_row['law_code'].upper() not in selected_codes:
            continue

        with json_path.open('r', encoding='utf-8') as handle:
            sections = json.load(handle)

        filtered = filter_sections(sections)
        total_original += len(sections)
        total_kept += len(filtered)
        output_path = DEMO_LEGAL_DIR / json_path.name
        with output_path.open('w', encoding='utf-8') as handle:
            json.dump(filtered, handle, indent=2, ensure_ascii=False)

        act_summaries.append(
            {
                'law_code': manifest_row['law_code'],
                'law_name': manifest_row['law_name'],
                'category': manifest_row['category'],
                'source_json': json_path.name,
                'sections_original': len(sections),
                'sections_kept': len(filtered),
                'sections_removed': len(sections) - len(filtered),
            }
        )

    vector_summary = build_vector_database(DEMO_LEGAL_DIR, DEMO_VECTOR_DIR)
    summary = {
        'dataset_root': str(DEMO_ROOT),
        'selected_law_codes': sorted(selected_codes),
        'acts_included': len(act_summaries),
        'sections_original': total_original,
        'sections_kept': total_kept,
        'sections_removed': total_original - total_kept,
        'acts': act_summaries,
        'vector_summary': vector_summary,
    }
    write_demo_summary(summary)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description='Build a high-confidence demo subset and its vector index.')
    parser.add_argument('--acts', nargs='*', default=DEFAULT_DEMO_ACTS)
    args = parser.parse_args()

    summary = build_demo_subset(args.acts)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
