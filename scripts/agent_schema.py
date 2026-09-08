from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List


@dataclass
class Citation:
    law_name: str
    law_code: str
    section: str
    title: str
    source_file: str
    excerpt: str = ""
    source_domain: str = ""
    source_url: str = ""
    download_url: str = ""
    page_start: Any = None
    page_end: Any = None
    chunk_id: str = ""

    @classmethod
    def from_record(cls, record: Dict[str, Any]) -> "Citation":
        return cls(
            law_name=str(record.get("law_name", "")),
            law_code=str(record.get("law_code", "")),
            section=str(record.get("section", "")),
            title=str(record.get("title", "")),
            source_file=str(record.get("source_file", "")),
            excerpt=str(record.get("chunk_text") or record.get("text_preview") or ""),
            source_domain=str(record.get("source_domain", "")),
            source_url=str(record.get("source_url", "")),
            download_url=str(record.get("download_url", "")),
            page_start=record.get("page_start"),
            page_end=record.get("page_end"),
            chunk_id=str(record.get("chunk_id", "")),
        )

    def preferred_url(self) -> str:
        return self.download_url or self.source_url

    def line(self) -> str:
        parts = [
            f"Act: {self.law_name or 'Unknown'}",
            f"Section: {self.section or 'Unknown'}",
        ]
        if self.title:
            parts.append(f"Title: {self.title}")
        if self.source_file:
            parts.append(f"Source: {self.source_file}")
        if self.page_start:
            page_end = self.page_end or self.page_start
            parts.append(f"Pages: {self.page_start}-{page_end}")
        return " | ".join(parts)


@dataclass
class AgentTrace:
    agent_name: str
    action: str
    details: str


@dataclass
class ResearchPacket:
    query: str
    dataset: str
    answer: str
    evidence: List[Dict[str, Any]] = field(default_factory=list)
    citations: List[Citation] = field(default_factory=list)
    used_llm: bool = False
    notes: List[str] = field(default_factory=list)


@dataclass
class CompliancePacket:
    query: str
    summary: str
    risk_level: str
    confidence_score: float = 0.0
    confidence_label: str = "Low"
    matched_rules: List[Dict[str, Any]] = field(default_factory=list)
    derived_obligations: List[Dict[str, Any]] = field(default_factory=list)
    penalties: List[str] = field(default_factory=list)
    used_llm: bool = False
    notes: List[str] = field(default_factory=list)


@dataclass
class SupervisorPacket:
    query: str
    dataset: str
    final_answer: str
    executive_summary: str
    research: ResearchPacket
    compliance: CompliancePacket
    trace: List[AgentTrace] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "query": self.query,
            "dataset": self.dataset,
            "final_answer": self.final_answer,
            "executive_summary": self.executive_summary,
            "research": asdict(self.research),
            "compliance": asdict(self.compliance),
            "trace": [asdict(item) for item in self.trace],
        }
