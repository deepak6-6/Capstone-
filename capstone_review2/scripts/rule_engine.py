from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, List, Sequence, Set


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ACTIVE_RULES = PROJECT_ROOT / "datasets" / "compliance_rules" / "compliance_rules.json"
BASELINE_RULES = PROJECT_ROOT / "datasets" / "baseline" / "datasets" / "compliance_rules" / "compliance_rules.json"
WORKSPACES_DIR = PROJECT_ROOT / "datasets" / "workspaces"

TOKEN_RE = re.compile(r"[a-z0-9]+")
SENTENCE_RE = re.compile(r"(?<=[.;])\s+")
COMPLIANCE_TERMS = ("shall", "must", "liable", "punishable", "penalty", "fine", "imprisonment", "required")
HIGH_RISK_TERMS = ("imprisonment", "fraud", "money laundering", "punishable")
MEDIUM_RISK_TERMS = ("penalty", "fine", "liable", "required", "must", "shall")


def tokenize(text: str) -> Set[str]:
    return {match.group(0) for match in TOKEN_RE.finditer(text.lower())}


def rules_path_for_dataset(dataset: str) -> Path:
    if dataset.startswith("workspace:"):
        workspace_name = dataset.split(":", 1)[1].strip()
        return WORKSPACES_DIR / workspace_name / "compliance_rules" / "compliance_rules.json"
    return BASELINE_RULES if dataset == "baseline" else ACTIVE_RULES


class RuleEngine:
    def __init__(self, dataset: str = "active") -> None:
        self.dataset = dataset
        self.rules = self._load_rules()

    def _load_rules(self) -> List[Dict[str, object]]:
        rules_path = rules_path_for_dataset(self.dataset)
        if not rules_path.exists():
            return []
        return json.loads(rules_path.read_text(encoding="utf-8"))

    def _score_rule(self, query_tokens: Set[str], rule: Dict[str, object], evidence_laws: Set[str]) -> float:
        text = " ".join(
            [
                str(rule.get("law_name", "")),
                str(rule.get("related_section", "")),
                str(rule.get("requirement", "")),
                str(rule.get("violation_condition", "")),
                str(rule.get("penalty", "")),
            ]
        )
        tokens = tokenize(text)
        overlap = len(query_tokens & tokens)
        law_bonus = 0.6 if str(rule.get("law_name", "")) in evidence_laws else 0.0
        return overlap + law_bonus

    def _derive_obligations(self, evidence: Sequence[Dict[str, object]]) -> List[Dict[str, object]]:
        derived: List[Dict[str, object]] = []
        for record in evidence:
            text = str(record.get("chunk_text") or record.get("text_preview") or "").strip()
            if not text:
                continue

            for sentence in SENTENCE_RE.split(text):
                cleaned = sentence.strip()
                lowered = cleaned.lower()
                if len(cleaned) < 40:
                    continue
                if not any(term in lowered for term in COMPLIANCE_TERMS):
                    continue

                derived.append(
                    {
                        "law_name": record.get("law_name", ""),
                        "law_code": record.get("law_code", ""),
                        "section": record.get("section", ""),
                        "title": record.get("title", ""),
                        "obligation_text": cleaned[:400],
                        "citation": {
                            "source_file": record.get("source_file", ""),
                            "source_url": record.get("source_url", ""),
                            "download_url": record.get("download_url", ""),
                            "page_start": record.get("page_start"),
                            "page_end": record.get("page_end"),
                            "chunk_id": record.get("chunk_id", ""),
                        },
                    }
                )
                if len(derived) >= 8:
                    return derived
        return derived

    def _penalties_from_content(
        self,
        matched_rules: Sequence[Dict[str, object]],
        derived_obligations: Sequence[Dict[str, object]],
    ) -> List[str]:
        penalties: List[str] = []
        for rule in matched_rules:
            penalty = str(rule.get("penalty", "")).strip()
            if penalty and penalty not in penalties:
                penalties.append(penalty)

        for item in derived_obligations:
            text = str(item.get("obligation_text", "")).strip()
            lowered = text.lower()
            if any(term in lowered for term in ("penalty", "fine", "imprisonment", "liable")) and text not in penalties:
                penalties.append(text[:220])

        return penalties[:6]

    def _risk_level(
        self,
        query: str,
        matched_rules: Sequence[Dict[str, object]],
        derived_obligations: Sequence[Dict[str, object]],
    ) -> str:
        combined = " ".join(
            [
                query,
                " ".join(str(rule.get("penalty", "")) for rule in matched_rules),
                " ".join(str(item.get("obligation_text", "")) for item in derived_obligations),
            ]
        ).lower()

        if any(term in combined for term in HIGH_RISK_TERMS):
            return "High"
        if any(term in combined for term in MEDIUM_RISK_TERMS):
            return "Medium"
        return "Low"

    def validate(self, query: str, evidence: Sequence[Dict[str, object]], top_k: int = 5) -> Dict[str, object]:
        query_tokens = tokenize(query)
        evidence_laws = {str(record.get("law_name", "")) for record in evidence if record.get("law_name")}
        scored_rules = []
        for rule in self.rules:
            score = self._score_rule(query_tokens, rule, evidence_laws)
            if score > 0:
                scored_rules.append((score, rule))

        scored_rules.sort(key=lambda item: item[0], reverse=True)
        matched_rules = [rule for _, rule in scored_rules[:top_k]]
        derived_obligations = self._derive_obligations(evidence)
        penalties = self._penalties_from_content(matched_rules, derived_obligations)
        risk_level = self._risk_level(query, matched_rules, derived_obligations)

        return {
            "matched_rules": matched_rules,
            "derived_obligations": derived_obligations,
            "penalties": penalties,
            "risk_level": risk_level,
            "rules_loaded": len(self.rules),
        }
