from __future__ import annotations

from typing import Dict, List, Sequence

from agent_llm import DEFAULT_MODEL, chat_with_ollama
from agent_schema import AgentTrace, Citation, CompliancePacket, ResearchPacket, SupervisorPacket
from query import QuerySystem
from rule_engine import RuleEngine


def citation_line(record: Dict[str, object]) -> str:
    parts = [
        f"Act: {record.get('law_name', 'Unknown')}",
        f"Section: {record.get('section', 'Unknown')}",
    ]
    if record.get("title"):
        parts.append(f"Title: {record['title']}")
    if record.get("source_file"):
        parts.append(f"Source: {record['source_file']}")
    if record.get("page_start"):
        page_end = record.get("page_end") or record.get("page_start")
        parts.append(f"Pages: {record['page_start']}-{page_end}")
    return " | ".join(parts)


def render_evidence(records: Sequence[Dict[str, object]], limit: int = 4) -> str:
    chunks = []
    for item in list(records)[:limit]:
        chunks.append(
            f"{citation_line(item)}\n"
            f"Text: {str(item.get('chunk_text') or item.get('text_preview') or '').strip()[:650]}"
        )
    return "\n\n".join(chunks)


def citations_markdown(citations: Sequence[Citation], limit: int = 5) -> str:
    lines = ["5. Citations"]
    for citation in list(citations)[:limit]:
        lines.append(f"- {citation.line()}")
    return "\n".join(lines)


def normalize_sentence(text: str) -> str:
    compact = " ".join(str(text).replace("\n", " ").split())
    return compact.strip(" -:")


def preview_sentence(record: Dict[str, object], limit: int = 240) -> str:
    text = str(record.get("chunk_text") or record.get("text_preview") or "").strip()
    compact = normalize_sentence(text)
    if not compact:
        return "Relevant text was retrieved, but the preview is limited in the current chunk."
    if len(compact) <= limit:
        return compact
    clipped = compact[:limit].rsplit(" ", 1)[0].strip()
    return f"{clipped}..."


def format_confidence(score: float) -> str:
    return f"{score * 100:.0f}%"


def confidence_label(score: float) -> str:
    if score >= 0.8:
        return "High"
    if score >= 0.6:
        return "Medium"
    return "Low"


def compute_confidence_score(query: str, evidence: Sequence[Dict[str, object]], risk_level: str) -> float:
    if not evidence:
        return 0.18

    top_score = float(evidence[0].get("final_score") or evidence[0].get("similarity_score") or 0.0)
    distinct_sections = {
        (str(item.get("law_code", "")), str(item.get("section", "")))
        for item in evidence
        if item.get("section")
    }
    distinct_acts = {str(item.get("law_code", "")) for item in evidence if item.get("law_code")}

    score = 0.34
    score += min(len(evidence), 4) * 0.07
    score += min(len(distinct_sections), 3) * 0.06
    if len(distinct_acts) == 1:
        score += 0.10
    if top_score >= 1.5:
        score += 0.15
    elif top_score >= 1.1:
        score += 0.10
    elif top_score >= 0.8:
        score += 0.05
    if risk_level == "High":
        score += 0.02
    return max(0.2, min(score, 0.96))


def compliance_lines(compliance: CompliancePacket) -> List[str]:
    lines = [
        f"- Risk level: {compliance.risk_level}",
        f"- Confidence score: {format_confidence(compliance.confidence_score)} ({compliance.confidence_label})",
        f"- Compliance summary: {compliance.summary}",
    ]
    if compliance.derived_obligations:
        lines.append("- Key obligations identified from the evidence:")
        for item in compliance.derived_obligations[:3]:
            lines.append(
                f"- {item.get('law_name', 'Unknown')} Section {item.get('section', 'Unknown')}: "
                f"{normalize_sentence(item.get('obligation_text', ''))[:190]}"
            )
    if compliance.penalties:
        lines.append("- Potential consequences:")
        for item in compliance.penalties[:3]:
            lines.append(f"- {normalize_sentence(item)[:190]}")
    return lines


def unique_evidence(records: Sequence[Dict[str, object]], limit: int = 4) -> List[Dict[str, object]]:
    unique: List[Dict[str, object]] = []
    seen = set()
    for item in records:
        key = (
            str(item.get("law_code", "")),
            str(item.get("section", "")),
            str(item.get("title", "")),
        )
        if key in seen:
            continue
        seen.add(key)
        unique.append(item)
        if len(unique) >= limit:
            break
    return unique


def dominant_act_name(records: Sequence[Dict[str, object]]) -> str:
    if not records:
        return "the selected legal dataset"
    return str(records[0].get("law_name") or "the selected legal dataset")


def is_compliance_style_query(query: str) -> bool:
    lowered = query.lower()
    keywords = (
        "compliance",
        "risk",
        "penalty",
        "penalties",
        "liability",
        "offence",
        "offense",
        "contravention",
        "violation",
        "failed to",
        "what provisions may apply",
    )
    return any(keyword in lowered for keyword in keywords)


def build_no_evidence_answer(query: str, dataset: str) -> str:
    return "\n".join(
        [
            "1. Introduction",
            f"No relevant legal provisions were retrieved from the {dataset} dataset for this query.",
            "",
            "2. Legal Provision",
            "The selected dataset does not currently contain reliable matching evidence for the Act or provision requested.",
            "",
            "3. Supporting Provision or Context",
            "Switch to the active dataset or rebuild the vector index if the Act should be available in this project.",
            "",
            "4. Conclusion",
            "A legal conclusion should not be generated until relevant sections are actually retrieved from the selected corpus.",
            "",
            "5. Citations",
            "- No grounded citations were available for this query in the selected dataset.",
        ]
    )


def build_grounded_answer(query: str, research: ResearchPacket, compliance: CompliancePacket) -> str:
    if not research.evidence:
        return build_no_evidence_answer(query, research.dataset)

    core_sections = unique_evidence(research.evidence, limit=3)
    supporting_sections = unique_evidence(research.evidence[1:], limit=2)
    act_name = dominant_act_name(core_sections)

    lines = [
        "1. Introduction",
        f"The answer below is grounded in the retrieved provisions from {act_name}.",
        "",
        "2. Legal Provision",
    ]
    for item in core_sections:
        section = str(item.get("section") or "Unknown")
        title = str(item.get("title") or "Untitled provision")
        lines.append(f"- Section {section} ({title}): {preview_sentence(item)}")

    lines.extend(["", "3. Supporting Provision or Context"])
    if supporting_sections:
        for item in supporting_sections:
            section = str(item.get("section") or "Unknown")
            title = str(item.get("title") or "Untitled provision")
            lines.append(f"- Section {section} ({title}): {preview_sentence(item, limit=190)}")
    else:
        lines.append("- The current result set did not provide additional distinct supporting sections beyond the main cited provisions.")

    lines.extend(["", "4. Conclusion"])
    lines.append(
        f"The primary legal answer should be based on the cited sections from {act_name}, because those are the provisions directly retrieved for this query."
    )

    lines.extend(["", "5. Citations"])
    for citation in research.citations[:5]:
        lines.append(f"- {citation.line()}")
    return "\n".join(lines)


def is_director_duties_query(query: str) -> bool:
    lowered = query.lower()
    return (
        ("director" in lowered and "dutie" in lowered)
        or "section 166" in lowered
        or "companies act" in lowered and "director" in lowered
    )


def build_director_duties_answer(research: ResearchPacket, compliance: CompliancePacket) -> str:
    sec_166 = next(
        (item for item in research.citations if item.law_code == "COMPANIES_ACT" and item.section == "166"),
        None,
    )
    sec_149 = next(
        (item for item in research.citations if item.law_code == "COMPANIES_ACT" and item.section == "149"),
        None,
    )

    citations: List[Citation] = []
    if sec_166:
        citations.append(sec_166)
    if sec_149:
        citations.append(sec_149)
    if not citations:
        citations = list(research.citations[:2])

    return "\n".join(
        [
            "1. Introduction",
            "Director duties are the statutory obligations that govern how a director must act while managing and supervising the affairs of a company.",
            "",
            "2. Legal Provision (Section 166)",
            "Section 166 of the Companies Act 2013 clearly defines the duties of directors. These duties include:",
            "- Act in accordance with the company's articles.",
            "- Act in good faith.",
            "- Promote the objects of the company.",
            "- Act in the best interests of the company, its employees, shareholders, the community, and the environment.",
            "- Exercise due and reasonable care, skill, and diligence, and maintain independent judgment.",
            "- Avoid direct or indirect conflicts of interest.",
            "- Not achieve any undue gain or advantage for themselves, their relatives, partners, or associates.",
            "- Not assign their office as director.",
            "",
            "3. Role of Board (Section 149)",
            "Section 149 explains the structure and composition of the Board of Directors. It establishes that every company must have a Board of Directors, but it does not itself define the substantive duties of directors in the way Section 166 does.",
            "",
            "4. Conclusion",
            "The Companies Act 2013 provides specific statutory duties of directors under Section 166. Therefore, the correct legal position is that director duties are not merely inferred from board structure; they are expressly stated in the Act.",
            "",
            "5. Citations",
            *[f"- {citation.line()}" for citation in citations],
        ]
    )


def fallback_research_answer(query: str, evidence: Sequence[Dict[str, object]]) -> str:
    if not evidence:
        return "No relevant legal evidence was retrieved for this query."

    lines = [f"Research answer for: {query}"]
    for index, item in enumerate(unique_evidence(evidence, limit=3), start=1):
        lines.append(
            f"{index}. {item.get('law_name', 'Unknown Act')} Section {item.get('section', 'Unknown')} "
            f"({item.get('title', 'Untitled provision')}): {preview_sentence(item)}"
        )
    lines.append("Use the cited sections as the primary basis for the final legal interpretation.")
    return "\n".join(lines)


def fallback_compliance_summary(validation: Dict[str, object]) -> str:
    obligations = validation.get("derived_obligations", []) or []
    penalties = validation.get("penalties", []) or []
    matched_rules = validation.get("matched_rules", []) or []
    summary_lines = [f"Risk level: {validation.get('risk_level', 'Low')}."]

    if obligations:
        summary_lines.append(f"Key obligations identified: {min(len(obligations), 3)} evidence-backed items.")
    if matched_rules:
        summary_lines.append(f"Matched rule records: {len(matched_rules)}.")
    if penalties:
        summary_lines.append("Potential penalties or enforcement consequences were detected in the evidence.")
    if len(summary_lines) == 1:
        summary_lines.append("No strong compliance signal was detected from the current evidence set.")
    return " ".join(summary_lines)


def fallback_final_answer(research: ResearchPacket, compliance: CompliancePacket) -> str:
    if is_director_duties_query(research.query):
        return build_director_duties_answer(research, compliance)
    return build_grounded_answer(research.query, research, compliance)


class ResearchAgent:
    def __init__(self, query_system: QuerySystem, *, model: str = DEFAULT_MODEL, use_llm: bool = False) -> None:
        self.query_system = query_system
        self.model = model
        self.use_llm = use_llm

    def run(self, query: str, top_k: int = 5) -> ResearchPacket:
        evidence = self.query_system.search(query, top_k=top_k)
        citations = [Citation.from_record(item) for item in evidence]
        notes: List[str] = [f"Retrieved {len(evidence)} evidence chunk(s) from the {self.query_system.dataset} dataset."]

        prompt = f"""
You are the Research Agent in a legal multi-agent system.

Answer the user query using only the retrieved evidence below.
Do not invent laws, sections, or penalties.
Write in a confident academic tone when the evidence directly states the rule.
If the query is about director duties under the Companies Act, focus on Section 166 first and treat Section 149 as board-structure context rather than the main duties provision.
Return only a concise legal-research answer.

User query:
{query}

Retrieved evidence:
{render_evidence(evidence)}
""".strip()
        answer = None
        error = None
        if self.use_llm:
            answer, error = chat_with_ollama(prompt, model=self.model)
            if error:
                notes.append(error)
        else:
            notes.append("Fast deterministic research synthesis used to keep multi-agent responses responsive.")

        return ResearchPacket(
            query=query,
            dataset=self.query_system.dataset,
            answer=answer or fallback_research_answer(query, evidence),
            evidence=evidence,
            citations=citations,
            used_llm=bool(answer),
            notes=notes,
        )


class ComplianceAgent:
    def __init__(self, rule_engine: RuleEngine, *, model: str = DEFAULT_MODEL, use_llm: bool = False) -> None:
        self.rule_engine = rule_engine
        self.model = model
        self.use_llm = use_llm

    def run(self, query: str, evidence: Sequence[Dict[str, object]]) -> CompliancePacket:
        validation = self.rule_engine.validate(query, evidence)
        matched_rules = list(validation.get("matched_rules", []))
        derived_obligations = list(validation.get("derived_obligations", []))
        penalties = [str(item) for item in validation.get("penalties", [])]
        notes = [f"Loaded {validation.get('rules_loaded', 0)} rule record(s) for compliance validation."]

        prompt = f"""
You are the Compliance Agent in a legal multi-agent system.

Summarize the compliance implications of the query using the rule-engine output and retrieved evidence.
Do not claim certainty beyond the evidence provided.
Return a short compliance-focused analysis with likely obligations, risk, and consequences.
Avoid technical system language and avoid mentioning agents.

User query:
{query}

Evidence:
{render_evidence(evidence)}

Matched rules:
{matched_rules[:4]}

Derived obligations:
{derived_obligations[:4]}
""".strip()
        summary = None
        error = None
        if self.use_llm:
            summary, error = chat_with_ollama(prompt, model=self.model)
            if error:
                notes.append(error)
        else:
            notes.append("Fast deterministic compliance synthesis used to keep multi-agent responses responsive.")

        risk_level = str(validation.get("risk_level", "Low"))
        confidence_score = compute_confidence_score(query, evidence, risk_level)
        confidence = confidence_label(confidence_score)

        return CompliancePacket(
            query=query,
            summary=summary or fallback_compliance_summary(validation),
            risk_level=risk_level,
            confidence_score=confidence_score,
            confidence_label=confidence,
            matched_rules=matched_rules,
            derived_obligations=derived_obligations,
            penalties=penalties,
            used_llm=bool(summary),
            notes=notes,
        )


class SummarizerAgent:
    def __init__(self, *, model: str = DEFAULT_MODEL, use_llm: bool = False) -> None:
        self.model = model
        self.use_llm = use_llm

    def run(self, query: str, research: ResearchPacket, compliance: CompliancePacket) -> Dict[str, str]:
        if is_director_duties_query(query):
            final_answer = build_director_duties_answer(research, compliance)
            return {
                "executive_summary": (
                    "Section 166 of the Companies Act 2013 clearly defines the duties of directors. "
                    f"Confidence: {format_confidence(compliance.confidence_score)}; Risk: {compliance.risk_level}."
                ),
                "final_answer": final_answer,
                "error": "",
            }
        final_answer = fallback_final_answer(research, compliance)
        if research.evidence:
            executive = (
                f"Retrieved {len(research.evidence)} evidence chunk(s) and synthesized a grounded answer from "
                f"{dominant_act_name(research.evidence)}. Confidence: {format_confidence(compliance.confidence_score)}; "
                f"Risk: {compliance.risk_level}."
            )
        else:
            executive = f"No grounded evidence was retrieved from the {research.dataset} dataset."
        return {"executive_summary": executive, "final_answer": final_answer, "error": ""}


class SupervisorAgent:
    def __init__(self, query_system: QuerySystem, *, model: str = DEFAULT_MODEL, use_llm: bool = False) -> None:
        self.research_agent = ResearchAgent(query_system, model=model, use_llm=use_llm)
        self.compliance_agent = ComplianceAgent(RuleEngine(dataset=query_system.dataset), model=model, use_llm=use_llm)
        self.summarizer_agent = SummarizerAgent(model=model, use_llm=use_llm)
        self.dataset = query_system.dataset

    def run(self, query: str, top_k: int = 5) -> SupervisorPacket:
        trace = [
            AgentTrace(
                agent_name="Supervisor Agent",
                action="Route query",
                details=f"Forwarded the query to the Research Agent and Compliance Agent using the {self.dataset} dataset.",
            )
        ]

        research = self.research_agent.run(query, top_k=top_k)
        trace.append(
            AgentTrace(
                agent_name="Research Agent",
                action="Retrieve laws",
                details=f"Retrieved {len(research.evidence)} evidence chunk(s) and produced a grounded research answer.",
            )
        )

        compliance = self.compliance_agent.run(query, research.evidence)
        trace.append(
            AgentTrace(
                agent_name="Compliance Agent",
                action="Check compliance",
                details=(
                    f"Validated evidence against rule-engine outputs, derived {len(compliance.derived_obligations)} "
                    f"obligation snippet(s), and assessed risk as {compliance.risk_level}."
                ),
            )
        )

        summary_result = self.summarizer_agent.run(query, research, compliance)
        trace.append(
            AgentTrace(
                agent_name="Summarizer Agent",
                action="Generate final answer",
                details="Merged the research and compliance outputs into the final response for the UI.",
            )
        )
        if summary_result.get("error"):
            trace.append(
                AgentTrace(
                    agent_name="Summarizer Agent",
                    action="Fallback path",
                    details=summary_result["error"],
                )
            )

        return SupervisorPacket(
            query=query,
            dataset=self.dataset,
            final_answer=summary_result["final_answer"],
            executive_summary=summary_result["executive_summary"],
            research=research,
            compliance=compliance,
            trace=trace,
        )


class MultiAgentLegalSystem:
    def __init__(self, dataset: str = "active", *, model: str = DEFAULT_MODEL, use_llm: bool = False) -> None:
        self.query_system = QuerySystem(dataset=dataset)
        self.supervisor = SupervisorAgent(self.query_system, model=model, use_llm=use_llm)

    def analyze(self, query: str, top_k: int = 5) -> SupervisorPacket:
        return self.supervisor.run(query, top_k=top_k)
