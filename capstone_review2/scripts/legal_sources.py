from __future__ import annotations

from typing import Dict
from urllib.parse import quote_plus, urlparse


MANIFEST_FIELDS = [
    "law_code",
    "law_name",
    "category",
    "file_name",
    "source_domain",
    "source_url",
    "download_url",
    "official_status",
    "subcategory",
]

EXPANSION_FIELDS = [
    "law_code",
    "law_name",
    "category",
    "subcategory",
    "priority",
    "expected_file_name",
    "source_domain",
    "source_url",
    "download_url",
    "official_status",
    "notes",
]

INDIACODE_SEARCH_BASE = "https://www.indiacode.nic.in/handle/123456789/1362/simple-search"

SOURCE_OVERRIDES: Dict[str, Dict[str, str]] = {
    "TRAI_ACT": {
        "source_domain": "trai.gov.in",
        "source_url": "https://trai.gov.in/about-us/acts-policies",
        "download_url": "https://trai.gov.in/about-us/acts-policies",
    },
    "CABLE_TV_ACT": {
        "source_domain": "trai.gov.in",
        "source_url": "https://trai.gov.in/about-us/acts-policies",
        "download_url": "https://trai.gov.in/about-us/acts-policies",
    },
    "BANKING_REGULATION_ACT": {
        "source_domain": "rbi.org.in",
        "source_url": "https://www.rbi.org.in/",
        "download_url": "https://www.rbi.org.in/",
    },
    "PAYMENT_SYSTEMS_ACT": {
        "source_domain": "rbi.org.in",
        "source_url": "https://www.rbi.org.in/",
        "download_url": "https://www.rbi.org.in/",
    },
    "SCRA": {
        "source_domain": "sebi.gov.in",
        "source_url": "https://www.sebi.gov.in/",
        "download_url": "https://www.sebi.gov.in/",
    },
    "IRDA_ACT": {
        "source_domain": "irdai.gov.in",
        "source_url": "https://irdai.gov.in/",
        "download_url": "https://irdai.gov.in/",
    },
    "IBBI_REGULATORY_FRAMEWORK": {
        "source_domain": "ibbi.gov.in",
        "source_url": "https://ibbi.gov.in/legal-framework/updated",
        "download_url": "https://ibbi.gov.in/legal-framework/updated",
    },
}


def indiacode_search_url(law_name: str) -> str:
    query = quote_plus(law_name)
    return f"{INDIACODE_SEARCH_BASE}?query={query}&searchradio=acts"


def infer_domain(url: str) -> str:
    parsed = urlparse(url)
    return parsed.netloc.replace("www.", "").strip()


def normalize_category(category: str) -> str:
    return (category or "").strip().lower() or "general"


def default_subcategory(category: str) -> str:
    normalized = normalize_category(category)
    if normalized == "corporate":
        return "commercial-regulatory"
    if normalized == "digital":
        return "technology-data-governance"
    return "general-legal-research"


def official_source_metadata(
    *,
    law_code: str,
    law_name: str,
    category: str,
    source_domain: str = "",
    source_url: str = "",
    download_url: str = "",
    official_status: str = "",
    subcategory: str = "",
) -> Dict[str, str]:
    override = SOURCE_OVERRIDES.get((law_code or "").strip().upper(), {})
    resolved_source_url = source_url.strip() or override.get("source_url", "") or indiacode_search_url(law_name)
    resolved_download_url = download_url.strip() or override.get("download_url", "") or resolved_source_url
    resolved_source_domain = source_domain.strip() or override.get("source_domain", "") or infer_domain(resolved_source_url)
    return {
        "source_domain": resolved_source_domain,
        "source_url": resolved_source_url,
        "download_url": resolved_download_url,
        "official_status": (official_status.strip() or "official"),
        "subcategory": (subcategory.strip() or default_subcategory(category)),
    }


def enrich_manifest_row(row: Dict[str, str]) -> Dict[str, str]:
    file_name = (row.get("file_name") or row.get("expected_file_name") or "").strip()
    enriched = {
        "law_code": (row.get("law_code") or "").strip(),
        "law_name": (row.get("law_name") or "").strip(),
        "category": normalize_category(row.get("category", "")),
        "file_name": file_name,
    }
    enriched.update(
        official_source_metadata(
            law_code=enriched["law_code"],
            law_name=enriched["law_name"],
            category=enriched["category"],
            source_domain=row.get("source_domain", ""),
            source_url=row.get("source_url", ""),
            download_url=row.get("download_url", ""),
            official_status=row.get("official_status", ""),
            subcategory=row.get("subcategory", ""),
        )
    )
    return enriched
