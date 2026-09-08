from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import List, Sequence, Tuple

from build_vectorDB import build_vector_database
from legal_pipeline import LEGAL_TEXTS_DIR, MANIFEST_PATH, RAW_DIR, build_dataset, filter_target_pdfs, load_manifest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORKSPACES_DIR = PROJECT_ROOT / "datasets" / "workspaces"


def workspace_root(name: str) -> Path:
    safe = "".join(ch.lower() if ch.isalnum() else "_" for ch in name).strip("_")
    if not safe:
        safe = "custom_pipeline"
    return WORKSPACES_DIR / safe


def select_targets(
    raw_dir: Path,
    manifest_path: Path,
    only: Sequence[str] | None,
    limit: int | None,
) -> List[Tuple[Path, object]]:
    manifest = load_manifest(manifest_path)
    pdf_files = list(raw_dir.glob("*.pdf"))
    return filter_target_pdfs(pdf_files, manifest=manifest, only=only, limit=limit)


def copy_existing_json_subset(
    *,
    targets: Sequence[Tuple[Path, object]],
    source_legal_dir: Path,
    output_dir: Path,
) -> List[dict]:
    build_summary_path = source_legal_dir / "_build_summary.json"
    build_errors_path = source_legal_dir / "_build_errors.json"
    summaries = json.loads(build_summary_path.read_text(encoding="utf-8")) if build_summary_path.exists() else []
    summary_by_file = {str(item.get("source_file", "")).lower(): item for item in summaries}
    copied_summaries: List[dict] = []
    errors: List[dict] = []

    output_dir.mkdir(parents=True, exist_ok=True)
    for target, _manifest_row in targets:
        src_json = source_legal_dir / f"{target.stem}.json"
        dst_json = output_dir / src_json.name
        if not src_json.exists():
            errors.append(
                {
                    "source_file": target.name,
                    "law_code": target.stem.upper(),
                    "error": "missing_active_json",
                }
            )
            continue
        shutil.copy2(src_json, dst_json)
        summary = summary_by_file.get(target.name.lower())
        if summary:
            copied_summaries.append(summary)

    (output_dir / "_build_summary.json").write_text(
        json.dumps(copied_summaries, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    if build_errors_path.exists():
        try:
            build_errors = json.loads(build_errors_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            build_errors = []
    else:
        build_errors = []
    selected_names = {target.name.lower() for target, _ in targets}
    filtered_errors = [item for item in build_errors if str(item.get("source_file", "")).lower() in selected_names]
    filtered_errors.extend(errors)
    (output_dir / "_build_errors.json").write_text(
        json.dumps(filtered_errors, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return copied_summaries


def main() -> None:
    parser = argparse.ArgumentParser(description="Create an isolated legal-search workspace without touching the main active corpus.")
    parser.add_argument("--name", required=True, help="Workspace name.")
    parser.add_argument("--mode", choices=["reuse", "extract"], default="reuse", help="Reuse active extracted JSONs for speed, or extract fresh from raw PDFs.")
    parser.add_argument("--raw-dir", type=Path, default=RAW_DIR)
    parser.add_argument("--manifest", type=Path, default=MANIFEST_PATH)
    parser.add_argument("--only", nargs="*", help="Optional file names, stems, or law codes to include.")
    parser.add_argument("--limit", type=int, help="Process only the first N matching Acts.")
    parser.add_argument("--device", choices=["auto", "cpu", "cuda"], default="auto")
    args = parser.parse_args()

    root = workspace_root(args.name)
    legal_dir = root / "legal_texts"
    vector_dir = root / "vector_db"
    rules_dir = root / "compliance_rules"
    rules_dir.mkdir(parents=True, exist_ok=True)
    legal_dir.mkdir(parents=True, exist_ok=True)
    vector_dir.mkdir(parents=True, exist_ok=True)

    targets = select_targets(args.raw_dir, args.manifest, args.only, args.limit)
    if not targets:
        raise FileNotFoundError("No matching Acts were found for the requested workspace build.")

    if args.mode == "reuse":
        summaries = copy_existing_json_subset(
            targets=targets,
            source_legal_dir=LEGAL_TEXTS_DIR,
            output_dir=legal_dir,
        )
        if not summaries:
            raise RuntimeError("No reusable extracted JSON files were found for the selected Acts. Try --mode extract.")
    else:
        summaries = build_dataset(
            raw_dir=args.raw_dir,
            manifest_path=args.manifest,
            output_dir=legal_dir,
            only=args.only,
            limit=args.limit,
        )

    vector_summary = build_vector_database(legal_dir, vector_dir, device=args.device)

    workspace_summary = {
        "workspace_name": root.name,
        "workspace_root": str(root),
        "mode": args.mode,
        "acts_processed": len(summaries),
        "sections_extracted": sum(int(item.get("final_sections", 0)) for item in summaries),
        "ocr_pages": sum(int(item.get("ocr_pages", 0)) for item in summaries),
        "flagged_sections": sum(int(item.get("flagged_sections", 0)) for item in summaries),
        "chunks_indexed": int(vector_summary.get("chunks_indexed", 0)),
        "embedding_backend": vector_summary.get("embedding_backend", "unknown"),
        "embedding_device": vector_summary.get("embedding_device", "unknown"),
        "selected_files": [path.name for path, _ in targets],
    }
    (root / "workspace_summary.json").write_text(
        json.dumps(workspace_summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(json.dumps(workspace_summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
