from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Dict, Iterable, List

from legal_sources import EXPANSION_FIELDS, MANIFEST_FIELDS, enrich_manifest_row

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASETS_DIR = PROJECT_ROOT / "datasets"
MANIFEST_PATH = DATASETS_DIR / "acts_manifest.csv"
EXPANSION_PATH = DATASETS_DIR / "act_expansion_targets.csv"
EXPANSION_75_PATH = DATASETS_DIR / "act_expansion_targets_75.csv"
RAW_DIR = DATASETS_DIR / "raw"


def load_rows(path: Path) -> List[Dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def write_manifest(path: Path, rows: List[Dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=MANIFEST_FIELDS)
        writer.writeheader()
        for row in rows:
            enriched = enrich_manifest_row(row)
            writer.writerow({field: enriched.get(field, "") for field in MANIFEST_FIELDS})


def load_expansion_sets(paths: Iterable[Path]) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    for path in paths:
        path_rows = load_rows(path)
        for row in path_rows:
            normalized = dict(row)
            if not normalized.get("expected_file_name") and normalized.get("file_name"):
                normalized["expected_file_name"] = normalized["file_name"]
            rows.append(normalized)
    return rows


def deduplicate_expansion_rows(
    rows: Iterable[Dict[str, str]],
    raw_files: set[str],
) -> List[Dict[str, str]]:
    deduped: Dict[str, Dict[str, str]] = {}
    for row in rows:
        key = (
            row.get("law_code", "").strip().upper()
            or row.get("law_name", "").strip().lower()
            or row.get("expected_file_name", "").strip().lower()
        )
        current = deduped.get(key)
        expected_file = row.get("expected_file_name", "").strip().lower()
        exists_in_raw = bool(expected_file and expected_file in raw_files)
        row_priority = 2 if exists_in_raw else 1

        if current is None:
            deduped[key] = dict(row)
            deduped[key]["_priority"] = str(row_priority)
            continue

        current_priority = int(current.get("_priority", "0"))
        if row_priority > current_priority:
            deduped[key] = dict(row)
            deduped[key]["_priority"] = str(row_priority)

    cleaned: List[Dict[str, str]] = []
    for row in deduped.values():
        normalized = dict(row)
        normalized.pop("_priority", None)
        cleaned.append(normalized)
    return cleaned


def sync_manifest(
    manifest_path: Path = MANIFEST_PATH,
    expansion_path: Path = EXPANSION_PATH,
    raw_dir: Path = RAW_DIR,
) -> Dict[str, object]:
    manifest_rows = [enrich_manifest_row(row) for row in load_rows(manifest_path)]
    expansion_paths = [path for path in [expansion_path, EXPANSION_75_PATH] if path.exists()]
    existing_files = {row.get("file_name", "").strip().lower() for row in manifest_rows}
    raw_files = {path.name.lower() for path in raw_dir.glob("*.pdf")}
    expansion_rows = deduplicate_expansion_rows(load_expansion_sets(expansion_paths), raw_files)

    added: List[Dict[str, str]] = []
    missing_files: List[Dict[str, str]] = []

    for row in expansion_rows:
        expected_file = row.get("expected_file_name", "").strip()
        expected_file_lower = expected_file.lower()
        if not expected_file:
            continue
        if expected_file_lower not in raw_files:
            missing_files.append(row)
            continue
        if expected_file_lower in existing_files:
            continue

        manifest_rows.append(
            enrich_manifest_row(
                {
                    "law_code": row.get("law_code", "").strip(),
                    "law_name": row.get("law_name", "").strip(),
                    "category": row.get("category", "").strip(),
                    "subcategory": row.get("subcategory", "").strip(),
                    "file_name": expected_file,
                    "source_domain": row.get("source_domain", "").strip(),
                    "source_url": row.get("source_url", "").strip(),
                    "download_url": row.get("download_url", "").strip(),
                    "official_status": row.get("official_status", "").strip(),
                }
            )
        )
        existing_files.add(expected_file_lower)
        added.append(row)

    write_manifest(manifest_path, manifest_rows)
    summary = {
        "manifest_path": str(manifest_path),
        "expansion_paths": [str(path) for path in expansion_paths],
        "raw_dir": str(raw_dir),
        "added_count": len(added),
        "added_targets": added,
        "missing_file_count": len(missing_files),
        "missing_targets": missing_files,
        "final_manifest_count": len(manifest_rows),
    }
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Sync expansion-target Acts into acts_manifest.csv when PDFs exist.")
    parser.add_argument("--manifest", type=Path, default=MANIFEST_PATH)
    parser.add_argument("--targets", type=Path, default=EXPANSION_PATH)
    parser.add_argument("--raw-dir", type=Path, default=RAW_DIR)
    args = parser.parse_args()

    summary = sync_manifest(
        manifest_path=args.manifest,
        expansion_path=args.targets,
        raw_dir=args.raw_dir,
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
