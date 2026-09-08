from __future__ import annotations

import csv
import functools
import html
import http.server
import json
import re
import socketserver
import subprocess
import sys
import threading
from pathlib import Path
from typing import Dict, List, Tuple
from urllib.parse import quote

PROJECT_ROOT = Path(__file__).resolve().parent
VENDOR_DIR = PROJECT_ROOT / "vendor"
try:
    import streamlit as st
except ModuleNotFoundError:
    if str(VENDOR_DIR) not in sys.path:
        sys.path.append(str(VENDOR_DIR))
    import streamlit as st


SCRIPTS_DIR = PROJECT_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from multi_agent_system import MultiAgentLegalSystem  # noqa: E402
from legal_sources import enrich_manifest_row  # noqa: E402


DATASETS_DIR = PROJECT_ROOT / "datasets"
LEGAL_TEXTS_DIR = DATASETS_DIR / "legal_texts"
VECTOR_DIR = DATASETS_DIR / "vector_db"
RULES_DIR = DATASETS_DIR / "compliance_rules"
BASELINE_DIR = DATASETS_DIR / "baseline" / "datasets"
DOWNLOADS_DIR = Path.home() / "Downloads"
WORKSPACES_DIR = DATASETS_DIR / "workspaces"
MANIFEST_PATH = DATASETS_DIR / "acts_manifest.csv"
EXPANSION_TARGETS_PATH = DATASETS_DIR / "act_expansion_targets.csv"
EXPANSION_TARGETS_75_PATH = DATASETS_DIR / "act_expansion_targets_75.csv"
REPORTS_DIR = PROJECT_ROOT / "reports"
COMPARISON_JSON_PATH = REPORTS_DIR / "model_comparison.json"
COMPARISON_CSV_PATH = REPORTS_DIR / "model_comparison.csv"
PDF_SERVER_PORT = 8765


st.set_page_config(
    page_title="Legal AI Research Using Multi Agents",
    page_icon="LS",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(circle at 10% 15%, rgba(249, 204, 144, 0.35), transparent 24%),
            radial-gradient(circle at 85% 12%, rgba(119, 175, 255, 0.24), transparent 22%),
            radial-gradient(circle at 55% 82%, rgba(255, 240, 211, 0.50), transparent 28%),
            linear-gradient(180deg, #f6f0e5 0%, #eee5d6 45%, #e6ddcf 100%);
        color: #1f1b16;
    }
    [data-testid="stSidebar"] {
        background:
            linear-gradient(180deg, rgba(21, 24, 37, 0.98), rgba(39, 36, 52, 0.98)),
            linear-gradient(120deg, rgba(255,255,255,0.04), rgba(255,255,255,0));
        border-right: 1px solid rgba(255,255,255,0.08);
    }
    [data-testid="stSidebar"] * {
        color: #f4efe7 !important;
    }
    .main .block-container {
        max-width: 1240px;
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    h1, h2, h3 {
        font-family: Georgia, "Times New Roman", serif;
        letter-spacing: 0.01em;
    }
    .hero-card, .metric-card, .result-card {
        border: 1px solid rgba(73, 54, 32, 0.14);
        background: rgba(255, 252, 247, 0.82);
        border-radius: 18px;
        padding: 1rem 1.1rem;
        box-shadow: 0 18px 42px rgba(73, 54, 32, 0.10);
        backdrop-filter: blur(12px);
    }
    .hero-card {
        padding: 1.45rem 1.55rem;
        background:
            linear-gradient(135deg, rgba(255, 252, 247, 0.96), rgba(244, 236, 219, 0.90)),
            radial-gradient(circle at top right, rgba(220, 139, 56, 0.14), transparent 24%);
    }
    .metric-label {
        font-size: 0.82rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #6b5b46;
        margin-bottom: 0.35rem;
    }
    .metric-value {
        font-size: 1.95rem;
        font-weight: 700;
        color: #261e17;
        line-height: 1.1;
    }
    .answer-shell {
        border-radius: 22px;
        padding: 1.35rem 1.45rem;
        background: linear-gradient(160deg, rgba(255,255,255,0.78), rgba(248, 241, 229, 0.78));
        border: 1px solid rgba(100, 72, 31, 0.12);
        box-shadow: 0 18px 46px rgba(78, 55, 24, 0.12);
        margin-bottom: 1.2rem;
    }
    .comparison-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
        gap: 0.95rem;
        margin-top: 0.8rem;
        margin-bottom: 1rem;
    }
    .comparison-card {
        border-radius: 18px;
        padding: 1rem 1.05rem;
        background: rgba(255, 250, 242, 0.84);
        border: 1px solid rgba(105, 80, 39, 0.14);
        box-shadow: 0 10px 26px rgba(92, 70, 34, 0.09);
    }
    .comparison-card.featured {
        background: linear-gradient(145deg, rgba(255, 244, 224, 0.95), rgba(252, 232, 196, 0.92));
        border: 1px solid rgba(192, 125, 21, 0.25);
    }
    .comparison-label {
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #7f6440;
        margin-bottom: 0.35rem;
    }
    .comparison-title {
        font-size: 1.15rem;
        font-weight: 700;
        color: #23180f;
        margin-bottom: 0.35rem;
    }
    .comparison-metric {
        font-size: 1.6rem;
        font-weight: 700;
        color: #c46518;
        line-height: 1.05;
        margin-bottom: 0.25rem;
    }
    .query-banner {
        padding: 0.9rem 1.05rem;
        border-radius: 16px;
        background: linear-gradient(90deg, rgba(34, 34, 53, 0.92), rgba(63, 44, 28, 0.90));
        color: #f8f2ea;
        margin-bottom: 1rem;
        box-shadow: 0 12px 30px rgba(23, 20, 18, 0.16);
    }
    .query-banner strong {
        color: #ffd39d;
    }
    .muted {
        color: #6a5c49;
        font-size: 0.95rem;
    }
    .source-pill {
        display: inline-block;
        margin: 0 0.45rem 0.45rem 0;
        padding: 0.28rem 0.55rem;
        border-radius: 999px;
        background: #efe1ca;
        color: #5a472b;
        font-size: 0.78rem;
        font-weight: 600;
    }
    .stButton > button {
        border-radius: 14px;
        border: none;
        background: linear-gradient(90deg, #d55a2a, #f08a31);
        color: white;
        font-weight: 700;
        box-shadow: 0 10px 24px rgba(213, 90, 42, 0.24);
    }

        /* 🔥 Premium Expander Cards */
    div[data-testid="stExpander"] {
        border: 1px solid rgba(100, 72, 31, 0.12);
        border-radius: 18px;
        background: linear-gradient(160deg, rgba(255,255,255,0.85), rgba(248, 241, 229, 0.85));
        box-shadow: 0 12px 32px rgba(78, 55, 24, 0.10);
        margin-bottom: 0.9rem;
        overflow: hidden;
        transition: all 0.2s ease;
    }

    div[data-testid="stExpander"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 18px 42px rgba(78, 55, 24, 0.16);
    }

    .streamlit-expanderHeader {
        font-size: 1.1rem;
        font-weight: 600;
        color: #2b2118;
    }

    div[data-testid="stExpander"] p {
        margin-bottom: 0.4rem;
    }

    ul {
        padding-left: 1.2rem;
    }
    li {
        margin-bottom: 0.25rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def load_manifest_rows() -> List[Dict[str, str]]:
    if not MANIFEST_PATH.exists():
        return []
    with MANIFEST_PATH.open("r", encoding="utf-8", newline="") as handle:
        return [enrich_manifest_row(row) for row in csv.DictReader(handle)]


def load_expansion_rows() -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    for path in [EXPANSION_TARGETS_PATH, EXPANSION_TARGETS_75_PATH]:
        if not path.exists():
            continue
        with path.open("r", encoding="utf-8", newline="") as handle:
            rows.extend(list(csv.DictReader(handle)))
    return rows


def dataset_paths(dataset: str) -> Dict[str, Path]:
    if dataset.startswith("workspace:"):
        workspace_name = dataset.split(":", 1)[1].strip()
        root = WORKSPACES_DIR / workspace_name
        legal_dir = root / "legal_texts"
        vector_dir = root / "vector_db"
        rules_dir = root / "compliance_rules"
    elif dataset == "baseline":
        root = BASELINE_DIR
        legal_dir = BASELINE_DIR / "legal_texts"
        vector_dir = BASELINE_DIR / "vector_db"
        rules_dir = BASELINE_DIR / "compliance_rules"
    else:
        root = DATASETS_DIR
        legal_dir = LEGAL_TEXTS_DIR
        vector_dir = VECTOR_DIR
        rules_dir = RULES_DIR
    return {
        "root": root,
        "legal_dir": legal_dir,
        "vector_dir": vector_dir,
        "rules_dir": rules_dir,
        "summary_path": legal_dir / "_build_summary.json",
        "errors_path": legal_dir / "_build_errors.json",
        "vector_summary_path": vector_dir / "build_summary.json",
        "rules_summary_path": rules_dir / "rules_summary.json",
        "rules_path": rules_dir / "compliance_rules.json",
        "workspace_summary_path": root / "workspace_summary.json",
    }


def dataset_label(dataset: str) -> str:
    if dataset.startswith("workspace:"):
        return f"Workspace: {dataset.split(':', 1)[1]}"
    return dataset.title()


def available_datasets() -> List[str]:
    datasets = ["active", "baseline"]
    if WORKSPACES_DIR.exists():
        for path in sorted(WORKSPACES_DIR.iterdir()):
            if path.is_dir() and (path / "vector_db").exists() and (path / "legal_texts").exists():
                datasets.append(f"workspace:{path.name}")
    return datasets


def load_build_summary(dataset: str) -> List[Dict[str, object]]:
    path = dataset_paths(dataset)["summary_path"]
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def load_build_errors(dataset: str) -> List[Dict[str, object]]:
    path = dataset_paths(dataset)["errors_path"]
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def load_vector_summary(dataset: str) -> Dict[str, object]:
    path = dataset_paths(dataset)["vector_summary_path"]
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def rules_dir_for_dataset(dataset: str) -> Path:
    return dataset_paths(dataset)["rules_dir"]


def load_rules_summary(dataset: str) -> Dict[str, object]:
    path = rules_dir_for_dataset(dataset) / "rules_summary.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def load_rules_preview(dataset: str) -> List[Dict[str, object]]:
    path = rules_dir_for_dataset(dataset) / "compliance_rules.json"
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))[:8]


def load_model_comparison() -> Dict[str, object]:
    if not COMPARISON_JSON_PATH.exists():
        return {}
    return json.loads(COMPARISON_JSON_PATH.read_text(encoding="utf-8"))


def load_workspace_summary(dataset: str) -> Dict[str, object]:
    path = dataset_paths(dataset)["workspace_summary_path"]
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def load_vector_metadata_stats(dataset: str) -> Dict[str, int]:
    metadata_path = dataset_paths(dataset)["vector_dir"] / "metadata.json"
    if not metadata_path.exists():
        return {"chunk_count": 0, "searchable_sections": 0}
    rows = json.loads(metadata_path.read_text(encoding="utf-8"))
    unique_sections = {
        (
            str(item.get("law_code", "")),
            str(item.get("section", "")),
            str(item.get("title", "")),
        )
        for item in rows
    }
    return {
        "chunk_count": len(rows),
        "searchable_sections": len(unique_sections),
    }


def dataset_vector_revision(dataset: str) -> str:
    vector_folder = dataset_paths(dataset)["vector_dir"]

    parts = []
    for name in ("metadata.json", "build_summary.json", "embeddings.npy", "legal_index.faiss"):
        path = vector_folder / name
        if path.exists():
            parts.append(f"{name}:{int(path.stat().st_mtime_ns)}")
        else:
            parts.append(f"{name}:missing")
    return "|".join(parts)


@st.cache_resource(show_spinner=False)
def load_multi_agent_system(dataset: str, revision: str) -> MultiAgentLegalSystem:
    _ = revision
    return MultiAgentLegalSystem(dataset=dataset)


class QuietProjectFileHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        return


@st.cache_resource(show_spinner=False)
def ensure_pdf_server() -> int:
    handler = functools.partial(QuietProjectFileHandler, directory=str(PROJECT_ROOT))
    try:
        httpd = socketserver.ThreadingTCPServer(("127.0.0.1", PDF_SERVER_PORT), handler)
        httpd.daemon_threads = True
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
    except OSError:
        return PDF_SERVER_PORT
    return PDF_SERVER_PORT


def manifest_counts(rows: List[Dict[str, str]]) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for row in rows:
        category = row.get("category", "unknown")
        counts[category] = counts.get(category, 0) + 1
    return counts


def acts_in_category(rows: List[Dict[str, str]], category: str) -> List[str]:
    return sorted(
        row.get("law_name", "Unknown Act")
        for row in rows
        if row.get("category", "").strip().lower() == category.lower()
    )


def expansion_rows_in_category(rows: List[Dict[str, str]], category: str) -> List[Dict[str, str]]:
    return [
        row for row in rows
        if row.get("category", "").strip().lower() == category.lower()
    ]


def expansion_status(rows: List[Dict[str, str]], manifest_rows: List[Dict[str, str]]) -> Dict[str, List[Dict[str, str]]]:
    manifest_files = {row.get("file_name", "").strip().lower() for row in manifest_rows}
    raw_files = {path.name.lower() for path in (DATASETS_DIR / "raw").glob("*.pdf")}
    ready: List[Dict[str, str]] = []
    missing: List[Dict[str, str]] = []

    for row in rows:
        expected_file = row.get("expected_file_name", "").strip().lower()
        if not expected_file or expected_file in manifest_files:
            continue
        if expected_file in raw_files:
            ready.append(row)
        else:
            missing.append(row)
    return {"ready": ready, "missing": missing}


def workspace_act_options(rows: List[Dict[str, str]]) -> List[Tuple[str, str]]:
    options: List[Tuple[str, str]] = []
    seen = set()
    for row in rows:
        law_code = row.get("law_code", "").strip()
        law_name = row.get("law_name", "").strip() or law_code or "Unknown Act"
        if not law_code or law_code in seen:
            continue
        seen.add(law_code)
        options.append((f"{law_name} [{law_code}]", law_code))
    return options


def render_metric(label: str, value: str, note: str) -> None:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="muted">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_table(rows: List[Dict[str, object]]) -> None:
    if not rows:
        st.info("No rows to display.")
        return

    columns = list(rows[0].keys())
    header = "".join(
        f"<th style='text-align:left;padding:0.6rem;border-bottom:1px solid rgba(73,54,32,0.18);'>{html.escape(str(column))}</th>"
        for column in columns
    )
    body_rows = []
    for row in rows:
        cells = "".join(
            f"<td style='padding:0.55rem;vertical-align:top;border-bottom:1px solid rgba(73,54,32,0.08);'>{html.escape(str(row.get(column, '')))}</td>"
            for column in columns
        )
        body_rows.append(f"<tr>{cells}</tr>")

    st.markdown(
        f"""
        <div class="result-card" style="padding:0.35rem 0.55rem;overflow-x:auto;">
            <table style="width:100%;border-collapse:collapse;font-size:0.94rem;">
                <thead><tr>{header}</tr></thead>
                <tbody>{''.join(body_rows)}</tbody>
            </table>
        </div>
        """,
        unsafe_allow_html=True,
    )


def run_script(script_name: str, args: List[str]) -> subprocess.CompletedProcess:
    command = [sys.executable, str(SCRIPTS_DIR / script_name), *args]
    return subprocess.run(
        command,
        cwd=str(PROJECT_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )


def command_output(result: subprocess.CompletedProcess, *, max_chars: int = 2500) -> str:
    output = (result.stdout or result.stderr or "").strip()
    if len(output) <= max_chars:
        return output
    return output[:max_chars].rstrip() + "\n\n... output shortened for UI speed ..."


def json_from_command_output(result: subprocess.CompletedProcess) -> Dict[str, object]:
    output = (result.stdout or "").strip()
    if not output:
        return {}
    start = output.find("{")
    end = output.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return {}
    try:
        return json.loads(output[start:end + 1])
    except json.JSONDecodeError:
        return {}


def baseline_zip_candidates() -> List[Path]:
    candidates = [
        DOWNLOADS_DIR / "datasets.zip",
        PROJECT_ROOT.parent / "datasets.zip",
        DOWNLOADS_DIR / "capstone_review_2.zip",
    ]
    unique: List[Path] = []
    seen = set()
    for candidate in candidates:
        key = str(candidate).lower()
        if key in seen:
            continue
        seen.add(key)
        unique.append(candidate)
    return unique


def default_baseline_zip_path() -> str:
    for candidate in baseline_zip_candidates():
        if candidate.exists():
            return str(candidate)
    return str(DOWNLOADS_DIR / "datasets.zip")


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


def split_answer_and_citations(answer: str) -> Tuple[str, str]:
    match = re.search(r"\n(\d+)\.\s+Citations\b", answer)
    if not match:
        return answer, ""
    body = answer[: match.start()]
    citations = answer[match.start() + 1 :]
    return body.strip(), citations.strip()


def local_pdf_page_url(record: Dict[str, object]) -> str:
    source_file = str(record.get("source_file") or "").strip()
    if not source_file:
        return ""
    pdf_path = DATASETS_DIR / "raw" / source_file
    if not pdf_path.exists():
        return ""
    port = ensure_pdf_server()
    page_start = record.get("page_start")
    page_suffix = ""
    if page_start not in (None, "", 0, "0"):
        page_suffix = f"#page={page_start}"
    relative = quote(str(pdf_path.relative_to(PROJECT_ROOT)).replace("\\", "/"))
    return f"http://127.0.0.1:{port}/{relative}{page_suffix}"


def official_citation_url(record: Dict[str, object]) -> str:
    return str(record.get("download_url") or record.get("source_url") or "").strip()


def citation_excerpt(record: Dict[str, object]) -> str:
    return str(record.get("excerpt") or record.get("chunk_text") or record.get("text_preview") or "").strip()


def render_citation_cards(rows: List[Dict[str, object]]) -> None:
    if not rows:
        st.info("No grounded citations were available for this answer.")
        return

    cards = []
    for row in rows:
        local_url = local_pdf_page_url(row)
        official_url = official_citation_url(row)
        label = citation_line(row)
        links: List[str] = []
        if local_url:
            links.append(
                f"<a href='{html.escape(local_url, quote=True)}' target='_blank' "
                "style='color:#9a3f20;font-weight:700;text-decoration:none;margin-right:0.9rem;'>Open PDF Page</a>"
            )
        if official_url:
            links.append(
                f"<a href='{html.escape(official_url, quote=True)}' target='_blank' "
                "style='color:#7a5d2d;font-weight:700;text-decoration:none;'>Open Official Law</a>"
            )
        if not links:
            links.append("<span style='color:#8b7d69;'>Citation links unavailable</span>")
        excerpt = citation_excerpt(row)
        excerpt_html = ""
        if excerpt:
            excerpt_html = (
                "<details style='margin-top:0.6rem;'>"
                "<summary style='cursor:pointer;color:#5b4631;font-weight:600;'>Read Retrieved Section Text</summary>"
                f"<div style='margin-top:0.55rem;white-space:pre-wrap;color:#33271c;'>{html.escape(excerpt[:1200])}</div>"
                "</details>"
            )
        cards.append(
            "<div class='result-card' style='margin-bottom:0.7rem;'>"
            f"<div style='font-weight:700;margin-bottom:0.3rem;'>{html.escape(str(row.get('law_name', 'Unknown Act')))}</div>"
            f"<div class='muted' style='margin-bottom:0.4rem;'>{html.escape(label)}</div>"
            f"{''.join(links)}"
            f"{excerpt_html}"
            "</div>"
        )
    st.markdown("".join(cards), unsafe_allow_html=True)


def render_answer_card(answer_text: str) -> None:
    lines = [line.rstrip() for line in answer_text.splitlines()]
    html_parts: List[str] = ["<div class='answer-shell'>"]
    in_list = False
    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            if in_list:
                html_parts.append("</ul>")
                in_list = False
            continue
        if line.startswith("- "):
            if not in_list:
                html_parts.append("<ul>")
                in_list = True
            html_parts.append(f"<li>{html.escape(line[2:])}</li>")
            continue
        if in_list:
            html_parts.append("</ul>")
            in_list = False
        html_parts.append(f"<p style='margin-bottom:0.8rem;'>{html.escape(line)}</p>")
    if in_list:
        html_parts.append("</ul>")
    html_parts.append("</div>")
    st.markdown("".join(html_parts), unsafe_allow_html=True)


def render_rule_table(rows: List[Dict[str, object]]) -> None:
    if not rows:
        st.info("No generated rules are available for the selected dataset yet.")
        return

    table_rows: List[Dict[str, object]] = []
    for row in rows:
        citations = row.get("citations") or []
        first_citation = citations[0] if citations else {}
        table_rows.append(
            {
                "rule_id": row.get("rule_id", ""),
                "law_name": row.get("law_name", ""),
                "section": row.get("related_section", first_citation.get("section", "")),
                "requirement": str(row.get("requirement", ""))[:140],
                "violation_condition": str(row.get("violation_condition", ""))[:140],
                "penalty": str(row.get("penalty", ""))[:100],
                "risk_level": row.get("risk_level", ""),
            }
        )
    render_table(table_rows)


def render_comparison_cards(report: Dict[str, object]) -> None:
    models = report.get("models", {}) if report else {}
    if not models:
        return

    preferred_order = ["legacy_baseline", "rag_baseline", "proposed_model"]
    labels = {
        "legacy_baseline": "Legacy Baseline",
        "rag_baseline": "RAG Baseline",
        "proposed_model": "Proposed Multi-Agent",
    }
    available = [key for key in preferred_order if key in models]
    if not available:
        return

    st.markdown("#### Benchmark Snapshot")
    cols = st.columns(len(available))
    for col, key in zip(cols, available):
        metrics = models[key]
        with col:
            st.markdown(f"**{labels.get(key, key)}**")
            st.metric("Act match rate", f"{float(metrics.get('act_match_rate', 0)) * 100:.0f}%")
            st.caption(f"Section hit@5: {float(metrics.get('section_hit_at_5', 0)) * 100:.0f}%")
            st.caption(f"MRR: {float(metrics.get('mrr', 0)):.3f}")


def render_query_comparison_cards(
    query: str,
    rag_results: List[Dict[str, object]],
    packet: object,
) -> None:
    st.markdown("#### Current Query Comparison")
    st.caption(
        "This comparison is for the current query only. "
        "The Evaluation tab shows whole-benchmark performance across many queries."
    )

    rag_top = rag_results[0] if rag_results else {}
    proposed_top = packet.research.evidence[0] if packet.research.evidence else {}

    rag_top_act = str(rag_top.get("law_name") or "No match")
    rag_top_section = str(rag_top.get("section") or "No section")
    rag_score = float(rag_top.get("final_score") or rag_top.get("similarity_score") or 0.0)

    proposed_top_act = str(proposed_top.get("law_name") or "No grounded result")
    proposed_top_section = str(proposed_top.get("section") or "No section")
    proposed_citation_count = len(packet.research.citations)
    proposed_confidence = f"{packet.compliance.confidence_score * 100:.0f}%"
    proposed_score = (
        float(proposed_top.get("final_score") or proposed_top.get("similarity_score") or 0.0)
        if proposed_top
        else 0.0
    )

    best_model = "Proposed Multi-Agent"
    best_reason = (
        f"It produced a grounded final answer with {proposed_citation_count} citation(s), "
        f"{proposed_confidence} confidence, and compliance analysis."
    )
    if not proposed_top and rag_top:
        best_model = "RAG Baseline"
        best_reason = "It retrieved relevant legal evidence while the multi-agent path did not return a grounded result."
    elif rag_top and proposed_top:
        same_act = rag_top_act == proposed_top_act
        same_section = rag_top_section == proposed_top_section
        if same_act and same_section and rag_score > proposed_score and proposed_citation_count <= 1:
            best_model = "RAG Baseline"
            best_reason = (
                "It retrieved the strongest direct match for this query, and the multi-agent result did not add much extra grounded support."
            )

    st.markdown(
        f"""
        <div class="answer-shell" style="margin-bottom:1rem;">
            <p style="margin:0 0 0.4rem 0;"><strong>Best Model For This Query:</strong> {html.escape(best_model)}</p>
            <p style="margin:0;" class="muted">{html.escape(best_reason)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**RAG Baseline**")
        render_metric(
            "Top Retrieved Act",
            rag_top_act,
            f"Top section: {rag_top_section} | Retrieval score: {rag_score:.3f}",
        )
        st.caption(
            f"Retrieved {len(rag_results)} result(s) for this query using semantic search and reranking only."
        )
        if rag_top:
            rag_preview = citation_excerpt(rag_top)
            if rag_preview:
                st.markdown(f"- Top preview: {rag_preview[:220]}")
    with c2:
        st.markdown("**Proposed Multi-Agent**")
        render_metric(
            "Final Grounded Act",
            proposed_top_act,
            f"Top section: {proposed_top_section} | Confidence: {proposed_confidence}",
        )
        st.caption(
            f"Produced a final answer using retrieval, compliance analysis, and summarization over {proposed_citation_count} citation(s)."
        )
        st.markdown(f"- Risk level: {packet.compliance.risk_level}")
        st.markdown(f"- Grounded citations used: {proposed_citation_count}")


def benchmark_summary_lines(report: Dict[str, object]) -> List[str]:
    models = report.get("models", {}) if report else {}
    proposed = models.get("proposed_model", {})
    rag = models.get("rag_baseline", {})
    legacy = models.get("legacy_baseline", {})
    lines: List[str] = []
    if proposed:
        lines.append(
            "Proposed multi-agent model: "
            f"Act match {float(proposed.get('act_match_rate', 0)) * 100:.0f}%, "
            f"Section hit@5 {float(proposed.get('section_hit_at_5', 0)) * 100:.0f}%, "
            f"MRR {float(proposed.get('mrr', 0)):.3f}"
        )
    if rag:
        lines.append(
            "RAG baseline: "
            f"Act match {float(rag.get('act_match_rate', 0)) * 100:.0f}%, "
            f"Section hit@5 {float(rag.get('section_hit_at_5', 0)) * 100:.0f}%, "
            f"MRR {float(rag.get('mrr', 0)):.3f}"
        )
    if legacy:
        lines.append(
            "Legacy baseline: "
            f"Act match {float(legacy.get('act_match_rate', 0)) * 100:.0f}%, "
            f"Section hit@5 {float(legacy.get('section_hit_at_5', 0)) * 100:.0f}%, "
            f"MRR {float(legacy.get('mrr', 0)):.3f}"
        )
    skipped = report.get("skipped_models", []) if report else []
    if "legacy_baseline" in skipped:
        lines.append(
            "Legacy baseline was excluded because the restored baseline dataset does not contain enough benchmark-compatible law coverage for a fair comparison."
        )
    return lines


manifest_rows = load_manifest_rows()
expansion_rows = load_expansion_rows()
comparison_report = load_model_comparison()
ensure_pdf_server()
category_counts = manifest_counts(manifest_rows)
target_status = expansion_status(expansion_rows, manifest_rows)
workspace_options = workspace_act_options(manifest_rows)
corporate_acts = acts_in_category(manifest_rows, "corporate")
general_acts = acts_in_category(manifest_rows, "general")
digital_acts = acts_in_category(manifest_rows, "digital")
missing_targets = target_status["missing"]
corporate_targets = [row for row in missing_targets if row.get("category", "").strip().lower() == "corporate"]
general_targets = [row for row in missing_targets if row.get("category", "").strip().lower() == "general"]

st.sidebar.title("Legal AI Research")
st.sidebar.caption("Multi-agent legal research prototype")
dataset_options = available_datasets()
pending_dataset = st.session_state.pop("pending_dataset_choice", None)
if pending_dataset in dataset_options:
    st.session_state["dataset_choice"] = pending_dataset
default_dataset = st.session_state.get("dataset_choice", "active")
if default_dataset not in dataset_options:
    default_dataset = "active"
dataset_choice = st.sidebar.selectbox(
    "Search dataset",
    dataset_options,
    index=dataset_options.index(default_dataset),
    format_func=dataset_label,
    key="dataset_choice",
)
pending_notice = st.session_state.pop("pending_workspace_notice", None)
if pending_notice:
    st.sidebar.success(f"Workspace ready: {dataset_label(str(pending_notice))}")
build_summary = load_build_summary(dataset_choice)
build_errors = load_build_errors(dataset_choice)
vector_summary = load_vector_summary(dataset_choice)
rules_summary = load_rules_summary(dataset_choice)
rules_preview = load_rules_preview(dataset_choice)
workspace_summary = load_workspace_summary(dataset_choice)
vector_metadata_stats = load_vector_metadata_stats(dataset_choice)
sections_total = sum(int(item.get("final_sections", 0)) for item in build_summary)
ocr_pages = sum(int(item.get("ocr_pages", 0)) for item in build_summary)
searchable_sections = int(vector_metadata_stats.get("searchable_sections", 0))
st.sidebar.markdown("### Saved Paths")
selected_paths = dataset_paths(dataset_choice)
st.sidebar.code(str(selected_paths["legal_dir"]), language="text")
st.sidebar.code(str(selected_paths["vector_dir"]), language="text")
st.sidebar.code(str(selected_paths["rules_dir"]), language="text")
st.sidebar.code(str(REPORTS_DIR), language="text")

# Pre-load the multi-agent system in background for faster query performance
def _preload_system_background() -> None:
    try:
        _ = load_multi_agent_system(dataset_choice, dataset_vector_revision(dataset_choice))
    except Exception:
        pass

if "system_preload_started" not in st.session_state:
    st.session_state.system_preload_started = False

if not st.session_state.system_preload_started:
    st.session_state.system_preload_started = True
    preload_thread = threading.Thread(target=_preload_system_background, daemon=True)
    preload_thread.start()

st.markdown(
    f"""
    <div class="hero-card">
        <h1 style="margin-bottom:0.35rem;">Legal AI research using multi agents</h1>
        <p class="muted" style="margin-bottom:0.85rem;">
            Supervisor-driven legal research with dedicated Research, Compliance, and Summarizer agents
            built over extracted Acts, semantic search, and local rule validation.
        </p>
        <span class="source-pill">Sections extracted: {sections_total}</span>
        <span class="source-pill">Searchable sections: {searchable_sections}</span>
        <span class="source-pill">Corporate research Acts: {len(corporate_acts)}</span>
        <span class="source-pill">General legal research Acts: {len(general_acts)}</span>
        <span class="source-pill">Digital law Acts: {len(digital_acts)}</span>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_overview, tab_search, tab_prep, tab_rules, tab_evaluation = st.tabs(
    ["Overview", "Search", "Data Prep", "Rules", "Evaluation"]
)

with tab_overview:
    c1, c2, c3 = st.columns(3)
    with c1:
        render_metric("Extracted Sections", str(sections_total), "Structured legal text extracted for the selected dataset")
    with c2:
        render_metric("OCR Fallback Pages", str(ocr_pages), "Pages that needed OCR because native text was weak")
    with c3:
        render_metric("Dataset", dataset_label(dataset_choice), "Current search target inside the interface")
    d1, d2, d3 = st.columns(3)
    with d1:
        render_metric("Searchable Sections", str(searchable_sections), "Sections that survived filtering and are actually present in the vector index")
    with d2:
        render_metric("Chunks Indexed", str(vector_metadata_stats.get("chunk_count", 0)), "Semantic chunks stored in the selected vector database")
    with d3:
        if workspace_summary:
            render_metric("Workspace Mode", str(workspace_summary.get("mode", "reuse")), "How this isolated pipeline was created")
        else:
            render_metric("Corpus Scope", str(len(build_summary)), "Acts present in the selected dataset summary")
    if vector_summary:
        d4, d5, d6 = st.columns(3)
        with d4:
            render_metric("Embedding Backend", str(vector_summary.get("embedding_backend", "unknown")), "Primary embedding engine used for the active index")
        with d5:
            render_metric("Embedding Device", str(vector_summary.get("embedding_device", "unknown")), "Runtime device selected for embedding generation")
        with d6:
            render_metric("Vector Backend", str(vector_summary.get("backend", "unknown")), "Persistence backend for the vector store")

    if dataset_choice == "active":
        st.info(
            "The main active corpus is your regular 95-Act demo system. Use isolated workspaces from the Data Prep tab for experiments so the active corpus stays unchanged."
        )
    elif dataset_choice.startswith("workspace:"):
        st.info(
            "You are viewing an isolated workspace dataset. Queries here do not affect the main active 95-Act corpus."
        )

    st.markdown("### Research Coverage")
    c1, c2, c3 = st.columns(3)
    with c1:
        render_metric("Corporate Acts", str(category_counts.get("corporate", 0)), "Company, finance, tax, insolvency, securities")
    with c2:
        render_metric("General Acts", str(category_counts.get("general", 0)), "Civil, criminal, evidence, property, procedure")
    with c3:
        render_metric("Digital Acts", str(category_counts.get("digital", 0)), "IT, privacy, Aadhaar")

    # ================================
    # 🔥 CLEAN MODERN EXPANDERS
    # ================================

    # 🏢 Corporate
    with st.expander("🏢 Corporate Sector Coverage", expanded=False):
        st.caption("Acts related to company law, finance, tax, insolvency, and compliance")

        st.markdown(
            "\n".join(f"- {name}" for name in corporate_acts)
            or "_No corporate Acts found in manifest._"
        )

    # ⚖️ General
    with st.expander("⚖️ General Legal Research Coverage", expanded=False):
        st.caption("Covers civil, criminal, procedural, and evidence laws")

        st.markdown(
            "\n".join(f"- {name}" for name in general_acts)
            or "_No general Acts found in manifest._"
        )

    # 📦 Build Summary
    with st.expander("📦 Build Summary", expanded=False):
        st.caption("Corpus extraction, OCR usage, and indexing overview")

        if build_summary:
            summary_rows = [
                {
                    "law_name": item.get("law_name"),
                    "law_code": item.get("law_code"),
                    "source_file": item.get("source_file"),
                    "page_count": item.get("page_count"),
                    "ocr_pages": item.get("ocr_pages"),
                    "final_sections": item.get("final_sections"),
                }
                for item in build_summary
            ]
            render_table(summary_rows)
        else:
            st.info("No extraction summary found yet.")

with tab_search:
    st.markdown("### Multi-Agent Legal Research")
    if dataset_choice == "baseline":
        st.info("The baseline dataset is a smaller legacy index. For broader Act coverage, use the active dataset.")
    elif dataset_choice.startswith("workspace:"):
        st.info("This query will run against the selected isolated workspace pipeline.")
    query_text = st.text_input(
        "Ask a legal question",
        placeholder="Example: What does the Companies Act say about duties of directors?",
    )
    top_k = st.slider("Top results", min_value=3, max_value=8, value=5)

    if st.button("Run Multi-Agent Analysis", type="primary", use_container_width=True):
        if not query_text.strip():
            st.warning("Enter a legal query first.")
        else:
            try:
                with st.spinner("Running multi-agent legal analysis..."):
                    system = load_multi_agent_system(dataset_choice, dataset_vector_revision(dataset_choice))
                    rag_results = system.query_system.search(query_text.strip(), top_k=top_k)
                    packet = system.analyze(query_text.strip(), top_k=top_k)
            except Exception as exc:
                st.error(f"Multi-agent analysis failed: {exc}")
            else:
                answer_body, _ = split_answer_and_citations(packet.final_answer)
                st.markdown(
                    f"<div class='query-banner'><strong>Query:</strong> {html.escape(query_text.strip())}</div>",
                    unsafe_allow_html=True,
                )
                st.markdown("#### Executive Summary")
                st.write(packet.executive_summary)
                s1, s2 = st.columns(2)
                with s1:
                    render_metric("Confidence Score", f"{packet.compliance.confidence_score * 100:.0f}%", "Overall confidence from the multi-agent evidence synthesis")
                with s2:
                    render_metric("Risk Level", packet.compliance.risk_level, "Compliance assessment from the Compliance Agent")
                with st.container():
                    st.markdown("#### Compliance Analysis")
                    st.markdown(
                        f"""
                        <div class="answer-shell">
                            <p><strong>Summary:</strong> {html.escape(packet.compliance.summary)}</p>
                            <p><strong>Matched rules:</strong> {len(packet.compliance.matched_rules)} | <strong>Derived obligations:</strong> {len(packet.compliance.derived_obligations)}</p>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                render_query_comparison_cards(query_text.strip(), rag_results, packet)
                st.markdown("#### Legal Answer")
                render_answer_card(answer_body)
                st.markdown("#### Grounded Citations")
                render_citation_cards([citation.__dict__ for citation in packet.research.citations])
                with st.expander("Why Some Retrieval Scores Are Greater Than 1"):
                    st.caption(
                        "Internal retrieval scores are ranking values used by the system. "
                        "Because they combine semantic similarity and keyword boosts, they can be greater than 1."
                    )

with tab_prep:
    st.markdown("## 🛠 Data Preparation")

    st.info(
        "This section converts legal PDFs into a searchable AI system. "
        "Follow the steps below."
    )

    # ================================
    # 🚀 QUICK GUIDE
    # ================================
    with st.expander("🚀 How to Use (Step-by-Step)", expanded=True):
        st.markdown("""
        **Step 1:** Put PDFs inside `datasets/raw/`  
        **Step 2:** Extract Data → converts PDFs to structured sections  
        **Step 3:** Build Index → makes data searchable  
        **Step 4:** Go to Search tab and ask questions  

        ✅ Recommended: Use *Workspace Mode* for testing
        """)

    # ================================
    # 🧪 WORKSPACE (SAFE MODE)
    # ================================
    st.markdown("### 🧪 Workspace Mode (Safe & Recommended)")
    st.caption("Creates a separate dataset without affecting your main system")

    col1, col2 = st.columns(2)

    with col1:
        workspace_name = st.text_input("Workspace Name", value="test_workspace")
        selected_workspace_acts = st.multiselect(
            "Choose Acts for Workspace",
            [label for label, _code in workspace_options],
            placeholder="Choose the Acts you want in this workspace."
        )
        st.caption("Only the selected Acts will be included in this isolated workspace.")

    with col2:
        workspace_mode = st.selectbox(
            "Build Mode",
            ["reuse", "extract"],
            format_func=lambda x: "⚡ Fast (reuse existing data)" if x == "reuse" else "🐢 Slow (re-extract PDFs)"
        )

    if st.button("🚀 Create Workspace", use_container_width=True):
        args = ["--name", workspace_name.strip(), "--mode", workspace_mode, "--device", "auto"]

        selected_codes = [code for label, code in workspace_options if label in selected_workspace_acts]
        if not selected_codes:
            st.warning("Choose at least one Act for the workspace.")
        else:
            args.extend(["--only", *selected_codes])
            result = run_script("workspace_pipeline.py", args)

            if result.returncode == 0:
                st.success("✅ Workspace created!")
                st.info("👉 Go to Search tab and select your workspace from sidebar.")
            else:
                st.error("❌ Failed to create workspace")
                st.code(command_output(result))

    # ================================
    # 📊 EXISTING WORKSPACES
    # ================================
    existing_workspaces = [item for item in available_datasets() if item.startswith("workspace:")]

    if existing_workspaces:
        st.markdown("---")
        st.markdown("### 📊 Existing Workspaces")

        rows = []
        for item in existing_workspaces:
            summary = load_workspace_summary(item)
            rows.append({
                "workspace": item.split(":")[1],
                "acts": summary.get("acts_processed", ""),
                "sections": summary.get("sections_extracted", ""),
                "chunks": summary.get("chunks_indexed", ""),
                "mode": summary.get("mode", "")
            })

        render_table(rows)

    # ================================
    # ❌ ERRORS
    # ================================
    st.markdown("---")
    st.markdown("### ⚠️ Extraction Errors")

    if build_errors:
        render_table(build_errors)
    else:
        st.success("No errors found ✅")
with tab_rules:
    st.markdown("### Compliance Agent + Rule Engine")
    st.write(
        "This tab has two related functions. `Run Compliance Review` analyzes a user scenario using the multi-agent system. "
        "`Run Rule Generation` creates reusable compliance rules from the selected dataset and stores them in the rules folder."
    )
    rule_query = st.text_area(
        "Scenario or research question",
        placeholder="Example: A company director failed to disclose interest in a related party transaction. What provisions may apply?",
        height=110,
    )
    evidence_k = st.slider("Evidence results", min_value=3, max_value=8, value=4, key="evidence_k")
    rules_summary_display = rules_summary
    rules_preview_display = rules_preview
    rules_col1, rules_col2 = st.columns(2)
    with rules_col1:
        if st.button("Run Compliance Review", type="primary", use_container_width=True):
            if not rule_query.strip():
                st.warning("Enter a scenario first.")
            else:
                try:
                    system = load_multi_agent_system(dataset_choice, dataset_vector_revision(dataset_choice))
                    packet = system.analyze(rule_query.strip(), top_k=evidence_k)
                except Exception as exc:
                    st.error(f"Compliance review failed: {exc}")
                else:
                    st.markdown("#### Compliance Summary")
                    st.write(packet.compliance.summary)
                    c1, c2 = st.columns(2)
                    with c1:
                        render_metric("Risk Level", packet.compliance.risk_level, "Compliance assessment from the agent system")
                    with c2:
                        render_metric("Matched Rules", str(len(packet.compliance.matched_rules)), "Rule engine matches loaded for the query")

                    if packet.compliance.penalties:
                        st.markdown("#### Potential Penalties")
                        for item in packet.compliance.penalties:
                            st.markdown(f"- {item}")

                    if packet.compliance.derived_obligations:
                        st.markdown("#### Derived Obligations")
                        for item in packet.compliance.derived_obligations[:6]:
                            st.markdown(
                                f"- **{item.get('law_name', 'Unknown')} Section {item.get('section', 'Unknown')}**: {item.get('obligation_text', '')}"
                            )

                    st.markdown("#### Retrieved Evidence")
                    render_citation_cards(packet.research.evidence[:6])

    with rules_col2:
        only_rules = st.text_input("Rule generation filter", placeholder="Example: THE_INFORMATION_TECHNOLOGY_ACT_2000")
        rule_mode = st.selectbox(
            "Rule generation mode",
            ["fast", "llm"],
            format_func=lambda value: "Fast deterministic rules (recommended)" if value == "fast" else "LLM rules via Ollama (slower)",
        )
        max_rule_sections = 200 if rule_mode == "fast" else 20
        default_rule_sections = 25 if rule_mode == "fast" else 3
        rules_limit = st.number_input(
            "Max sections for rule generation",
            min_value=1,
            max_value=max_rule_sections,
            value=default_rule_sections,
            step=1,
        )
        st.caption(
            "Fast mode avoids repeated LLM calls and is best for demos. LLM mode can use Ollama/GPU but is slower because it reasons section by section."
        )
        if st.button("Run Rule Generation", use_container_width=True):
            args = ["--dataset", dataset_choice, "--limit", str(rules_limit), "--mode", rule_mode]
            if only_rules.strip():
                args.extend(["--only", *only_rules.strip().split()])
            with st.spinner("Generating compliance rules..."):
                result = run_script("rules_generation.py", args)
            st.code(command_output(result), language="text")
            if result.returncode == 0:
                st.cache_data.clear()
                rules_summary_display = load_rules_summary(dataset_choice)
                rules_preview_display = load_rules_preview(dataset_choice)
                st.success("Rule generation command completed.")
                st.info("Generated rules are displayed below in the Rules Summary and Generated Rule Records sections.")
            else:
                st.error("Rule generation command failed.")

    st.markdown("### Latest Rules Summary")
    if rules_summary_display:
        summary_rows = [
            {
                "dataset": rules_summary_display.get("dataset", dataset_choice),
                "mode": rules_summary_display.get("mode", "fast"),
                "rules_generated": rules_summary_display.get("rules_generated", 0),
                "sections_processed": rules_summary_display.get("sections_processed", 0),
                "sections_skipped": rules_summary_display.get("sections_skipped", 0),
                "failed_sections_logged": len(rules_summary_display.get("sections_failed", [])),
            }
        ]
        render_table(summary_rows)
        if rules_summary_display.get("sections_failed"):
            st.markdown("#### Failed Sections")
            render_table(rules_summary_display.get("sections_failed", [])[:10])
    else:
        st.info("No rules summary found yet.")

    if rules_preview_display:
        st.markdown("### Generated Rule Records")
        render_rule_table(rules_preview_display)
        st.caption("Each generated rule is stored in the compliance rules JSON and can later be used by the Compliance Agent.")

with tab_evaluation:
    st.markdown("### Model Comparison")
    skipped_models = comparison_report.get("skipped_models", []) if comparison_report else []
    if "legacy_baseline" in skipped_models:
        st.write(
            "Compare the retrieval-only RAG baseline and the proposed multi-agent system on a shared legal benchmark. "
            "The legacy baseline is hidden because the restored baseline dataset does not contain compatible benchmark law coverage."
        )
    else:
        st.write(
            "Compare the legacy baseline, retrieval-only baseline, and the proposed multi-agent system on a shared legal benchmark."
        )
    st.markdown("#### How Evaluation Works")
    st.markdown(
        "\n".join(
            [
                "1. A fixed legal benchmark set contains gold Act and section answers for multiple query categories.",
                "2. Each model answers the same queries using the same dataset setup.",
                "3. The script checks whether the top retrieved law is correct, whether the correct section appears in the top results, and how highly it is ranked.",
                "4. The report then writes JSON and CSV summaries so we can compare the models directly.",
            ]
        )
    )
    metric_help_rows = [
        {"metric": "Act match rate", "meaning": "How often the model's top law matches the expected Act."},
        {"metric": "Section hit@5", "meaning": "How often the correct section appears within the top 5 retrieved results."},
        {"metric": "Recall@5 / Recall@10", "meaning": "How much of the expected legal evidence is found within the first 5 or 10 results."},
        {"metric": "MRR", "meaning": "How early the correct answer appears in the ranking. Higher is better."},
        {"metric": "Citation correctness rate", "meaning": "Whether the cited law/section metadata matches the benchmark expectation."},
        {"metric": "Grounded answer rate", "meaning": "How often the system answer is supported by retrieved evidence rather than being empty or ungrounded."},
    ]
    render_table(metric_help_rows)

    comparison_report_display = comparison_report
    if st.button("Run Benchmark Suite", use_container_width=True):
        with st.spinner("Running benchmark suite with cached GPU-backed query embeddings..."):
            result = run_script("evaluate_models.py", [])
        st.code(command_output(result), language="text")
        if result.returncode == 0:
            st.cache_data.clear()
            comparison_report_display = load_model_comparison()
            st.success("Benchmark suite completed.")
        else:
            st.error("Benchmark suite failed.")

    if comparison_report_display:
        if "legacy_baseline" in comparison_report_display.get("skipped_models", []):
            st.info("Legacy baseline is excluded because the restored baseline dataset does not overlap meaningfully with the current benchmark laws.")
        render_comparison_cards(comparison_report_display)
        st.markdown("#### Latest Benchmark Report")
        summary_rows = []
        for model_name, metrics in comparison_report_display.get("models", {}).items():
            summary_rows.append(
                {
                    "model": model_name,
                    "queries": metrics.get("query_count"),
                    "act_match_rate": metrics.get("act_match_rate"),
                    "section_hit_at_5": metrics.get("section_hit_at_5"),
                    "recall_at_5": metrics.get("recall_at_5"),
                    "recall_at_10": metrics.get("recall_at_10"),
                    "mrr": metrics.get("mrr"),
                    "citation_correctness_rate": metrics.get("citation_correctness_rate"),
                    "grounded_answer_rate": metrics.get("grounded_answer_rate"),
                }
            )
        render_table(summary_rows)
        st.caption(f"JSON report: {COMPARISON_JSON_PATH}")
        if COMPARISON_CSV_PATH.exists():
            st.caption(f"CSV report: {COMPARISON_CSV_PATH}")
    else:
        st.info("No benchmark report found yet. Run the benchmark suite from this tab or via the CLI.")
