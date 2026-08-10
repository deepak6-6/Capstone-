import csv
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import fitz
import numpy as np
from tqdm import tqdm

from legal_sources import enrich_manifest_row

try:
    import easyocr
    import torch
except ImportError:  # pragma: no cover - handled at runtime
    easyocr = None
    torch = None


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASETS_DIR = PROJECT_ROOT / "datasets"
RAW_DIR = DATASETS_DIR / "raw"
LEGAL_TEXTS_DIR = DATASETS_DIR / "legal_texts"
MANIFEST_PATH = DATASETS_DIR / "acts_manifest.csv"

HEADER_RE = re.compile(r"^\s*(?:\d+\[)?(?:(?:section|sec)\s+)?(\d+[A-Z]?)\]?\s*[\.\)]\s*(.+?)\s*$", re.IGNORECASE)
MULTISPACE_RE = re.compile(r"\s+")
AMENDMENT_PATTERNS = (
    "subs. by",
    "ins. by",
    "omitted",
    "substituted by",
    "w.e.f",
    "serial number",
)
TOC_MARKERS = (
    "arrangement of sections",
    "table of contents",
    "contents",
)
FOOTNOTE_LINE_RE = re.compile(
    r"^\s*\d+\.\s*(?:subs?\. by|ins\. by|omitted|substituted by|w\.e\.f|vide notification|see gazette|clause .* omitted|\d{1,2}(?:st|nd|rd|th)?\s+[A-Za-z]+.*(?:notification|gazette))",
    re.IGNORECASE,
)
PAGE_NUMBER_LINE_RE = re.compile(r"^\s*\d+\s*$")
CHAPTER_LINE_RE = re.compile(r"^\s*chapter\s+[ivxlcdm]+\s*$", re.IGNORECASE)
ALL_CAPS_HEADING_RE = re.compile(r"^[A-Z][A-Z0-9 ,\-\[\]\(\)&/]{8,}$")
INLINE_FOOTNOTE_RE = re.compile(
    r"\s+\d+\.\s+[^.]{0,160}(?:vide notification|see gazette|g\.s\.r\.|subs?\. by|ins\. by|substituted by|omitted by|w\.e\.f\.)[^.]*\.",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class ActManifestRow:
    law_code: str
    law_name: str
    category: str
    file_name: str
    source_domain: str = ""
    source_url: str = ""
    download_url: str = ""
    official_status: str = "official"
    subcategory: str = ""


def ensure_directories() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    LEGAL_TEXTS_DIR.mkdir(parents=True, exist_ok=True)


def load_manifest(manifest_path: Path = MANIFEST_PATH) -> Dict[str, ActManifestRow]:
    rows: Dict[str, ActManifestRow] = {}
    if not manifest_path.exists():
        return rows

    with manifest_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            enriched = enrich_manifest_row(row)
            file_name = enriched["file_name"]
            rows[file_name] = ActManifestRow(
                law_code=enriched["law_code"],
                law_name=enriched["law_name"],
                category=enriched["category"],
                file_name=file_name,
                source_domain=enriched["source_domain"],
                source_url=enriched["source_url"],
                download_url=enriched["download_url"],
                official_status=enriched["official_status"],
                subcategory=enriched["subcategory"],
            )
    return rows


def normalize_whitespace(text: str) -> str:
    text = text.replace("\x0c", " ")
    text = text.replace("ﬁ", "fi").replace("ﬂ", "fl")
    text = text.replace("—", "-").replace("–", "-")
    text = text.replace(" .", ".")
    text = text.replace(" ,", ",")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def normalize_line(text: str) -> str:
    text = normalize_whitespace(text)
    text = text.replace("|", " ")
    text = MULTISPACE_RE.sub(" ", text)
    return text.strip()


def looks_like_toc_page(page_text: str) -> bool:
    lowered = page_text.lower()
    normalized_start = re.sub(r"^\s*\d+\s*", "", lowered)
    if any(marker in lowered for marker in TOC_MARKERS):
        return True

    first_window = normalized_start[:250]
    section_hits = len(re.findall(r"(?m)^\s*(?:\d+\[)?\d+[A-Z]?\]?\.", page_text))
    has_subclauses = bool(re.search(r"\(\d+\)|\([a-z]{1,3}\)", page_text))

    if len(page_text) < 3000 and normalized_start.startswith("sections") and section_hits >= 8:
        return True
    if "sections" in first_window and section_hits >= 6 and not has_subclauses:
        return True
    if section_hits >= 14 and not has_subclauses:
        return True
    if len(page_text) < 1400 and "the first schedule" in lowered and section_hits >= 5:
        return True
    return False


def is_amendment_fragment(text: str) -> bool:
    lowered = text.lower()
    return any(pattern in lowered for pattern in AMENDMENT_PATTERNS)


def looks_like_amendment_only(text: str) -> bool:
    lowered = normalize_line(text).lower()
    if not lowered:
        return False
    if lowered.startswith(
        (
            "subs. by",
            "ins. by",
            "substituted by",
            "omitted by",
            "omitted",
            "clause ",
            "serial number",
        )
    ):
        return True
    return len(lowered) < 120 and is_amendment_fragment(lowered)


def should_skip_body_line(line: str) -> bool:
    if not line:
        return True
    if PAGE_NUMBER_LINE_RE.match(line):
        return True
    if FOOTNOTE_LINE_RE.match(line):
        return True
    if CHAPTER_LINE_RE.match(line):
        return True
    if line.lower().startswith("the first schedule"):
        return True
    if ALL_CAPS_HEADING_RE.match(line) and " " in line:
        return True
    return False


def clean_section_text(text: str) -> str:
    cleaned = normalize_whitespace(text)
    cleaned = INLINE_FOOTNOTE_RE.sub(" ", cleaned)
    cleaned = re.sub(r"\s+\d+\s+\((?=[a-z]{1,3}\))", " (", cleaned)
    cleaned = re.sub(r"\s+\d+\s+\[(?=[A-Za-z])", " [", cleaned)
    cleaned = re.sub(r"\b\d+\* ?(?:\* ?){2,}", " ", cleaned)
    cleaned = re.sub(r"\s+\[[A-Z][A-Z \-]{6,}\]\s*$", "", cleaned)
    cleaned = re.sub(r"\s{2,}", " ", cleaned)
    return cleaned.strip()


def expand_inline_section_headers(text: str) -> str:
    expanded = normalize_whitespace(text)
    expanded = re.sub(
        r"(?<!\n)\s+(?=(?:\d+\[)?\d+[A-Z]?\.\s*(?:[A-Z\[]))",
        "\n",
        expanded,
    )
    return expanded


def split_title_and_inline_body(text: str) -> Tuple[str, str]:
    patterns = [
        r"^(?P<title>.+?)\s*\.\s*-\s*(?P<body>.+)$",
        r"^(?P<title>.+?)\s*:\s*-\s*(?P<body>.+)$",
        r"^(?P<title>.+?)\s*-\s*(?P<body>\(.+)$",
        r"^(?P<title>.+?)\s*-\s*(?P<body>[A-Z].+)$",
    ]
    for pattern in patterns:
        match = re.match(pattern, text)
        if match:
            return match.group("title").strip(" .-:"), match.group("body").strip()
    return text.strip(" .-:"), ""


def is_false_section_header(section: str, title: str, inline_body: str) -> bool:
    combined = normalize_line(" ".join(part for part in [title, inline_body] if part))
    lowered = combined.lower()

    if not combined:
        return True
    if section.isdigit() and int(section) > 500:
        return True
    if combined.startswith("["):
        return True
    if is_amendment_fragment(combined):
        return True
    if lowered.startswith(
        (
            "ins. by",
            "subs. by",
            "substituted by",
            "omitted by",
            "clause ",
            "serial number",
            "the words",
            "the figures",
            "for the words",
            "in sub-section",
            "in clause",
        )
    ):
        return True
    if any(token in lowered for token in ("notification", "w.e.f", "gazette", "air ", "supreme court", "g.s.r.")):
        return True
    if re.search(r"\b\d{4}\b", combined) and len(combined) > 90:
        return True
    if section.isdigit() and len(combined.split()) <= 2 and "omitted" not in lowered:
        return True
    return False


def canonical_section(section: str) -> str:
    return re.sub(r"\s+", "", (section or "").upper())


def section_numeric_value(section: str) -> Optional[int]:
    match = re.match(r"^(\d+)", canonical_section(section))
    if not match:
        return None
    return int(match.group(1))


def section_sort_key(section: str) -> Tuple[int, str]:
    match = re.match(r"^(\d+)([A-Z]?)$", canonical_section(section))
    if not match:
        return (10**9, canonical_section(section))
    return (int(match.group(1)), match.group(2))


class OCRReader:
    def __init__(self) -> None:
        if easyocr is None or torch is None:
            raise RuntimeError("easyocr and torch are required for OCR fallback.")
        self._reader = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

    def read_page(self, pixmap: fitz.Pixmap) -> str:
        if self._reader is None:
            self._reader = easyocr.Reader(["en"], gpu=(self.device == "cuda"))
        img = np.frombuffer(pixmap.samples, dtype=np.uint8).reshape(
            pixmap.height,
            pixmap.width,
            pixmap.n,
        )
        lines = self._reader.readtext(
            img,
            detail=0,
            paragraph=False,
            batch_size=8,
        )
        return "\n".join(normalize_line(line) for line in lines if normalize_line(line))


def extract_pages(pdf_path: Path) -> List[Dict[str, object]]:
    doc = fitz.open(pdf_path)
    pages: List[Dict[str, object]] = []
    ocr_reader: Optional[OCRReader] = None
    ocr_available = easyocr is not None and torch is not None

    for page_number, page in enumerate(doc, start=1):
        native_text = normalize_whitespace(page.get_text("text"))
        used_ocr = len(native_text) < 80

        if used_ocr:
            if ocr_available:
                if ocr_reader is None:
                    ocr_reader = OCRReader()
                pix = page.get_pixmap(dpi=220)
                page_text = ocr_reader.read_page(pix)
            else:
                # Keep the pipeline running even when OCR dependencies are missing.
                page_text = native_text
                used_ocr = False
        else:
            page_text = native_text

        page_text = normalize_whitespace(page_text)
        pages.append(
            {
                "page": page_number,
                "text": page_text,
                "used_ocr": used_ocr,
                "skip_for_sections": looks_like_toc_page(page_text),
            }
        )

    doc.close()
    return pages


def iter_section_candidates(pages: Sequence[Dict[str, object]]) -> List[Dict[str, object]]:
    candidates: List[Dict[str, object]] = []
    current: Optional[Dict[str, object]] = None

    def flush_current() -> None:
        nonlocal current
        if not current:
            return

        body = clean_section_text(" ".join(current.pop("_body_parts", [])))  # type: ignore[arg-type]
        current["text"] = body
        current["title"] = normalize_line(str(current.get("title", "")))
        current["page_end"] = current.get("page_end", current["page_start"])
        candidates.append(current)
        current = None

    for page_info in pages:
        if page_info["skip_for_sections"]:
            continue

        page_number = int(page_info["page"])
        raw_text = expand_inline_section_headers(str(page_info["text"]))
        lines = [
            normalize_line(line)
            for line in raw_text.splitlines()
            if normalize_line(line) and not should_skip_body_line(normalize_line(line))
        ]

        for line in lines:
            header_match = HEADER_RE.match(line)
            if header_match:
                section = canonical_section(header_match.group(1))
                title, inline_body = split_title_and_inline_body(header_match.group(2))
                candidate_number = section_numeric_value(section)
                current_number = section_numeric_value(str(current["section"])) if current else None

                if (
                    current
                    and candidate_number is not None
                    and current_number is not None
                    and candidate_number < current_number
                    and (current_number - candidate_number) > 1
                ):
                    current_body = normalize_whitespace(" ".join(current.get("_body_parts", [])))
                    if len(current_body) < 40 or (current_number - candidate_number) >= 20:
                        flush_current()
                    else:
                        current["page_end"] = page_number
                        current["_body_parts"].append(line)  # type: ignore[index]
                        continue
                if is_false_section_header(section, title, inline_body):
                    if current:
                        current["page_end"] = page_number
                        current["_body_parts"].append(line)  # type: ignore[index]
                    continue

                flush_current()
                current = {
                    "section": section,
                    "title": title,
                    "page_start": page_number,
                    "page_end": page_number,
                    "_body_parts": [inline_body] if inline_body else [],
                }
                continue

            if current:
                current["page_end"] = page_number
                current["_body_parts"].append(line)  # type: ignore[index]

    flush_current()
    return candidates


def add_validation_flags(section: Dict[str, object]) -> List[str]:
    flags: List[str] = []
    title = str(section.get("title", "")).strip()
    text = str(section.get("text", "")).strip()

    if not title:
        flags.append("empty_title")
    if not text:
        flags.append("empty_text")
    elif len(text) < 80:
        flags.append("short_text")
    if looks_like_amendment_only(text):
        flags.append("amendment_fragment")
    if title and looks_like_amendment_only(title):
        flags.append("title_looks_like_amendment")

    return flags


def section_quality_score(section: Dict[str, object]) -> int:
    title = str(section.get("title", "")).strip()
    text = str(section.get("text", "")).strip()
    flags = set(section.get("validation_flags", []))

    score = 0
    score += min(len(text), 5000) // 25
    score += 40 if title else 0
    score += 15 if len(title.split()) >= 2 else 0
    score -= 60 if "empty_text" in flags else 0
    score -= 35 if "short_text" in flags else 0
    score -= 40 if "amendment_fragment" in flags else 0
    score -= 25 if "title_looks_like_amendment" in flags else 0
    return score


def deduplicate_sections(
    sections: Iterable[Dict[str, object]],
    law_name: str,
    law_code: str,
    source_file: str,
    manifest_row: Optional[ActManifestRow] = None,
) -> List[Dict[str, object]]:
    best_by_section: Dict[str, Dict[str, object]] = {}

    for raw_section in sections:
        normalized = {
            "doc_id": f"{law_code}_{canonical_section(str(raw_section.get('section', 'UNKNOWN')))}",
            "law_name": law_name,
            "law_code": law_code,
            "section": canonical_section(str(raw_section.get("section", "UNKNOWN"))),
            "title": normalize_line(str(raw_section.get("title", ""))),
            "text": clean_section_text(str(raw_section.get("text", ""))),
            "source_file": source_file,
            "source_domain": manifest_row.source_domain if manifest_row else "",
            "source_url": manifest_row.source_url if manifest_row else "",
            "download_url": manifest_row.download_url if manifest_row else "",
            "official_status": manifest_row.official_status if manifest_row else "official",
            "subcategory": manifest_row.subcategory if manifest_row else "",
            "page_start": int(raw_section.get("page_start", 0) or 0),
            "page_end": int(raw_section.get("page_end", 0) or 0),
        }
        normalized["validation_flags"] = add_validation_flags(normalized)
        key = str(normalized["section"])

        incumbent = best_by_section.get(key)
        if incumbent is None or section_quality_score(normalized) > section_quality_score(incumbent):
            best_by_section[key] = normalized

    ordered = sorted(best_by_section.values(), key=lambda item: section_sort_key(str(item["section"])))
    return ordered


def parse_pdf_to_sections(pdf_path: Path, manifest_row: Optional[ActManifestRow] = None) -> Dict[str, object]:
    law_name = manifest_row.law_name if manifest_row else pdf_path.stem.replace("_", " ").title()
    law_code = manifest_row.law_code if manifest_row else pdf_path.stem.upper()

    pages = extract_pages(pdf_path)
    raw_sections = iter_section_candidates(pages)
    deduped = deduplicate_sections(
        raw_sections,
        law_name=law_name,
        law_code=law_code,
        source_file=pdf_path.name,
        manifest_row=manifest_row,
    )

    summary = {
        "law_name": law_name,
        "law_code": law_code,
        "source_file": pdf_path.name,
        "source_domain": manifest_row.source_domain if manifest_row else "",
        "source_url": manifest_row.source_url if manifest_row else "",
        "download_url": manifest_row.download_url if manifest_row else "",
        "official_status": manifest_row.official_status if manifest_row else "official",
        "subcategory": manifest_row.subcategory if manifest_row else "",
        "page_count": len(pages),
        "ocr_pages": sum(1 for page in pages if page["used_ocr"]),
        "toc_pages_skipped": sum(1 for page in pages if page["skip_for_sections"]),
        "raw_section_candidates": len(raw_sections),
        "final_sections": len(deduped),
        "flagged_sections": sum(1 for sec in deduped if sec["validation_flags"]),
    }

    return {"summary": summary, "sections": deduped}


def filter_target_pdfs(
    pdf_files: Sequence[Path],
    manifest: Dict[str, ActManifestRow],
    only: Optional[Sequence[str]] = None,
    limit: Optional[int] = None,
) -> List[Tuple[Path, Optional[ActManifestRow]]]:
    selected: List[Tuple[Path, Optional[ActManifestRow]]] = []
    wanted = {item.lower() for item in only or []}

    for pdf_path in sorted(pdf_files, key=lambda path: path.name.lower()):
        manifest_row = manifest.get(pdf_path.name)
        if wanted:
            candidates = {
                pdf_path.name.lower(),
                pdf_path.stem.lower(),
                manifest_row.law_code.lower() if manifest_row else "",
            }
            if not any(candidate in wanted for candidate in candidates):
                continue

        selected.append((pdf_path, manifest_row))

    if limit is not None:
        selected = selected[:limit]
    return selected


def build_dataset(
    raw_dir: Path = RAW_DIR,
    manifest_path: Path = MANIFEST_PATH,
    output_dir: Path = LEGAL_TEXTS_DIR,
    only: Optional[Sequence[str]] = None,
    limit: Optional[int] = None,
) -> List[Dict[str, object]]:
    ensure_directories()
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest = load_manifest(manifest_path)
    pdf_files = list(raw_dir.glob("*.pdf"))
    targets = filter_target_pdfs(pdf_files, manifest=manifest, only=only, limit=limit)

    if not targets:
        raise FileNotFoundError(f"No PDF files found in {raw_dir}")

    summaries: List[Dict[str, object]] = []
    errors: List[Dict[str, object]] = []
    for pdf_path, manifest_row in tqdm(targets, desc="Building legal texts"):
        try:
            result = parse_pdf_to_sections(pdf_path, manifest_row=manifest_row)
            output_file = output_dir / f"{pdf_path.stem}.json"
            with output_file.open("w", encoding="utf-8") as handle:
                json.dump(result["sections"], handle, indent=2, ensure_ascii=False)
            summaries.append(result["summary"])
        except Exception as exc:  # pragma: no cover - surfaced in build artifacts
            errors.append(
                {
                    "source_file": pdf_path.name,
                    "law_code": manifest_row.law_code if manifest_row else pdf_path.stem.upper(),
                    "error": str(exc),
                }
            )

    summary_path = output_dir / "_build_summary.json"
    with summary_path.open("w", encoding="utf-8") as handle:
        json.dump(summaries, handle, indent=2, ensure_ascii=False)
    errors_path = output_dir / "_build_errors.json"
    with errors_path.open("w", encoding="utf-8") as handle:
        json.dump(errors, handle, indent=2, ensure_ascii=False)

    return summaries
