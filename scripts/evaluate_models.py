from __future__ import annotations

import csv
import json
from pathlib import Path
from statistics import mean
from typing import Dict, Iterable, List, Sequence, Tuple

from query import QuerySystem


PROJECT_ROOT = Path(__file__).resolve().parents[1]
EVAL_SET_PATH = PROJECT_ROOT / "datasets" / "eval" / "legal_eval_set.jsonl"
REPORTS_DIR = PROJECT_ROOT / "reports"
JSON_REPORT_PATH = REPORTS_DIR / "model_comparison.json"
CSV_REPORT_PATH = REPORTS_DIR / "model_comparison.csv"
_LEGACY_SYSTEM: QuerySystem | None = None
_ACTIVE_SYSTEM: QuerySystem | None = None


def load_eval_set(path: Path = EVAL_SET_PATH) -> List[Dict[str, object]]:
    if not path.exists():
        raise FileNotFoundError(f"Evaluation set not found: {path}")
    rows: List[Dict[str, object]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            stripped = line.strip()
            if stripped:
                rows.append(json.loads(stripped))
    return rows


def legacy_system() -> QuerySystem:
    global _LEGACY_SYSTEM
    if _LEGACY_SYSTEM is None:
        _LEGACY_SYSTEM = QuerySystem(dataset="baseline")
    return _LEGACY_SYSTEM


def active_system() -> QuerySystem:
    global _ACTIVE_SYSTEM
    if _ACTIVE_SYSTEM is None:
        _ACTIVE_SYSTEM = QuerySystem(dataset="active")
    return _ACTIVE_SYSTEM


def baseline_law_codes() -> set[str]:
    try:
        system = legacy_system()
    except Exception:
        return set()
    return {
        str(item.get("law_code", "")).strip().upper()
        for item in getattr(system, "metadata", [])
        if str(item.get("law_code", "")).strip()
    }


def legacy_baseline_usable(rows: Sequence[Dict[str, object]]) -> bool:
    laws = baseline_law_codes()
    if not laws:
        return False
    expected = {str(item["expected_law_code"]).strip().upper() for item in rows}
    return bool(laws & expected)


def canonical_section(value: object) -> str:
    return str(value or "").strip().upper().replace(" ", "")


def is_relevant(record: Dict[str, object], law_code: str, expected_sections: Sequence[str]) -> bool:
    record_law = str(record.get("law_code", "")).strip().upper()
    record_section = canonical_section(record.get("section", ""))
    return record_law == law_code and record_section in {canonical_section(item) for item in expected_sections}


def section_recall(records: Sequence[Dict[str, object]], law_code: str, expected_sections: Sequence[str], top_k: int) -> float:
    expected = {canonical_section(item) for item in expected_sections}
    if not expected:
        return 0.0
    hits = {
        canonical_section(record.get("section", ""))
        for record in records[:top_k]
        if str(record.get("law_code", "")).strip().upper() == law_code
    }
    return len(expected & hits) / len(expected)


def reciprocal_rank(records: Sequence[Dict[str, object]], law_code: str, expected_sections: Sequence[str], top_k: int = 10) -> float:
    for index, record in enumerate(records[:top_k], start=1):
        if is_relevant(record, law_code, expected_sections):
            return 1.0 / index
    return 0.0


def citation_correct(citations: Sequence[Dict[str, object]], law_code: str, expected_sections: Sequence[str]) -> float:
    return 1.0 if any(is_relevant(item, law_code, expected_sections) for item in citations[:5]) else 0.0


def semantic_baseline_results(system: QuerySystem, query: str, top_k: int = 10) -> List[Dict[str, object]]:
    query_vec = system._encode_query(query)
    if system.backend == "faiss" and system.index is not None:
        scores, indices = system.index.search(query_vec, top_k)
    else:
        if system.embeddings is None:
            return []
        similarity = (system.embeddings @ query_vec[0]).astype("float32")
        order = similarity.argsort()[::-1][:top_k]
        scores = [similarity[order]]
        indices = [order]
    results: List[Dict[str, object]] = []
    for score, idx in zip(scores[0], indices[0]):
        if idx < 0 or idx >= len(system.metadata):
            continue
        record = dict(system.metadata[int(idx)])
        record["similarity_score"] = float(score)
        results.append(record)
    return results


def run_legacy_baseline(query: str) -> Tuple[List[Dict[str, object]], List[Dict[str, object]], bool]:
    system = legacy_system()
    results = system.search(query, top_k=10)
    return results, results, bool(results)


def run_rag_baseline(query: str) -> Tuple[List[Dict[str, object]], List[Dict[str, object]], bool]:
    system = active_system()
    results = semantic_baseline_results(system, query, top_k=10)
    return results, results, bool(results)


def run_proposed_model(query: str) -> Tuple[List[Dict[str, object]], List[Dict[str, object]], bool]:
    system = active_system()
    results = system.search(query, top_k=10)
    grounded = bool(results)
    return results, results, grounded


def evaluate_model(
    name: str,
    rows: Sequence[Dict[str, object]],
    runner,
) -> Dict[str, object]:
    details: List[Dict[str, object]] = []
    act_match_scores: List[float] = []
    section_hit_scores: List[float] = []
    recall_5_scores: List[float] = []
    recall_10_scores: List[float] = []
    mrr_scores: List[float] = []
    citation_scores: List[float] = []
    grounded_scores: List[float] = []

    for item in rows:
        query = str(item["query"])
        expected_law_code = str(item["expected_law_code"]).strip().upper()
        expected_sections = [canonical_section(section) for section in item.get("expected_sections", [])]
        results, citations, grounded = runner(query)

        act_match = 1.0 if results and str(results[0].get("law_code", "")).strip().upper() == expected_law_code else 0.0
        section_hit = 1.0 if any(is_relevant(record, expected_law_code, expected_sections) for record in results[:5]) else 0.0
        recall_at_5 = section_recall(results, expected_law_code, expected_sections, top_k=5)
        recall_at_10 = section_recall(results, expected_law_code, expected_sections, top_k=10)
        rr = reciprocal_rank(results, expected_law_code, expected_sections, top_k=10)
        citation_score = citation_correct(citations, expected_law_code, expected_sections)

        act_match_scores.append(act_match)
        section_hit_scores.append(section_hit)
        recall_5_scores.append(recall_at_5)
        recall_10_scores.append(recall_at_10)
        mrr_scores.append(rr)
        citation_scores.append(citation_score)
        grounded_scores.append(1.0 if grounded else 0.0)

        details.append(
            {
                "model": name,
                "query_id": item["query_id"],
                "category": item["category"],
                "query": query,
                "expected_law_code": expected_law_code,
                "expected_sections": expected_sections,
                "top_law_code": str(results[0].get("law_code", "")) if results else "",
                "top_section": str(results[0].get("section", "")) if results else "",
                "act_match": act_match,
                "section_hit_at_5": section_hit,
                "recall_at_5": recall_at_5,
                "recall_at_10": recall_at_10,
                "mrr": rr,
                "citation_correct": citation_score,
                "grounded_answer": 1.0 if grounded else 0.0,
            }
        )

    return {
        "query_count": len(rows),
        "act_match_rate": round(mean(act_match_scores), 4),
        "section_hit_at_5": round(mean(section_hit_scores), 4),
        "recall_at_5": round(mean(recall_5_scores), 4),
        "recall_at_10": round(mean(recall_10_scores), 4),
        "mrr": round(mean(mrr_scores), 4),
        "citation_correctness_rate": round(mean(citation_scores), 4),
        "grounded_answer_rate": round(mean(grounded_scores), 4),
        "details": details,
    }


def write_reports(report: Dict[str, object]) -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    JSON_REPORT_PATH.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    fieldnames = [
        "model",
        "query_id",
        "category",
        "query",
        "expected_law_code",
        "expected_sections",
        "top_law_code",
        "top_section",
        "act_match",
        "section_hit_at_5",
        "recall_at_5",
        "recall_at_10",
        "mrr",
        "citation_correct",
        "grounded_answer",
    ]
    with CSV_REPORT_PATH.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for model_report in report["models"].values():
            for row in model_report["details"]:
                normalized = dict(row)
                normalized["expected_sections"] = ",".join(normalized["expected_sections"])
                writer.writerow(normalized)


def summarize_for_console(report: Dict[str, object]) -> str:
    lines = []
    for model_name, metrics in report["models"].items():
        lines.append(
            f"{model_name}: act_match={metrics['act_match_rate']}, "
            f"section_hit@5={metrics['section_hit_at_5']}, recall@5={metrics['recall_at_5']}, "
            f"mrr={metrics['mrr']}, grounded={metrics['grounded_answer_rate']}"
        )
    return "\n".join(lines)


def main() -> None:
    rows = load_eval_set()
    models = {
        "rag_baseline": evaluate_model("rag_baseline", rows, run_rag_baseline),
        "proposed_model": evaluate_model("proposed_model", rows, run_proposed_model),
    }
    skipped_models: List[str] = []
    if legacy_baseline_usable(rows):
        models["legacy_baseline"] = evaluate_model("legacy_baseline", rows, run_legacy_baseline)
    else:
        skipped_models.append("legacy_baseline")
    report = {
        "eval_set_path": str(EVAL_SET_PATH),
        "query_count": len(rows),
        "models": models,
        "skipped_models": skipped_models,
    }
    write_reports(report)
    print(summarize_for_console(report))
    print(f"\nJSON report: {JSON_REPORT_PATH}")
    print(f"CSV report : {CSV_REPORT_PATH}")


if __name__ == "__main__":
    main()
