from __future__ import annotations

import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


LEGAL_SUMMARY = PROJECT_ROOT / "datasets" / "legal_texts" / "_build_summary.json"
VECTOR_SUMMARY = PROJECT_ROOT / "datasets" / "vector_db" / "build_summary.json"
MANIFEST = PROJECT_ROOT / "datasets" / "acts_manifest.csv"
OUTPUT = PROJECT_ROOT / "presentation" / "Review_2_LexScope_Capstone.pptx"


BG = RGBColor(243, 237, 227)
PANEL = RGBColor(255, 250, 243)
PRIMARY = RGBColor(59, 44, 30)
ACCENT = RGBColor(157, 92, 37)
MUTED = RGBColor(103, 87, 68)
LIGHT = RGBColor(236, 223, 202)


def read_metrics() -> dict:
    build = json.loads(LEGAL_SUMMARY.read_text(encoding="utf-8"))
    vector = json.loads(VECTOR_SUMMARY.read_text(encoding="utf-8"))
    return {
        "acts": len(build),
        "sections": sum(int(item["final_sections"]) for item in build),
        "flagged": sum(int(item["flagged_sections"]) for item in build),
        "ocr_pages": sum(int(item["ocr_pages"]) for item in build),
        "chunks": int(vector["chunks_indexed"]),
    }


def apply_background(slide) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG

    shape = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, 0, Inches(13.33), Inches(0.45))
    shape.fill.solid()
    shape.fill.fore_color.rgb = ACCENT
    shape.line.fill.background()

    band = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(9.8), Inches(0), Inches(3.53), Inches(7.5))
    band.fill.solid()
    band.fill.fore_color.rgb = LIGHT
    band.line.fill.background()


def add_title(slide, title: str, subtitle: str | None = None) -> None:
    title_box = slide.shapes.add_textbox(Inches(0.65), Inches(0.72), Inches(8.6), Inches(0.7))
    frame = title_box.text_frame
    p = frame.paragraphs[0]
    run = p.add_run()
    run.text = title
    run.font.name = "Georgia"
    run.font.size = Pt(26)
    run.font.bold = True
    run.font.color.rgb = PRIMARY

    if subtitle:
        sub_box = slide.shapes.add_textbox(Inches(0.68), Inches(1.35), Inches(8.4), Inches(0.5))
        sub_frame = sub_box.text_frame
        p = sub_frame.paragraphs[0]
        run = p.add_run()
        run.text = subtitle
        run.font.name = "Calibri"
        run.font.size = Pt(12)
        run.font.color.rgb = MUTED


def add_panel(slide, left: float, top: float, width: float, height: float):
    panel = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    panel.fill.solid()
    panel.fill.fore_color.rgb = PANEL
    panel.line.color.rgb = LIGHT
    panel.line.width = Pt(1.2)
    return panel


def add_bullets(slide, bullets: list[str], left: float, top: float, width: float, height: float, font_size: int = 18) -> None:
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    frame = box.text_frame
    frame.word_wrap = True
    for idx, bullet in enumerate(bullets):
        p = frame.paragraphs[0] if idx == 0 else frame.add_paragraph()
        p.text = bullet
        p.level = 0
        p.font.name = "Calibri"
        p.font.size = Pt(font_size)
        p.font.color.rgb = PRIMARY
        p.space_after = Pt(7)


def add_metric_card(slide, label: str, value: str, left: float, top: float, width: float = 1.9) -> None:
    add_panel(slide, left, top, width, 1.2)
    box = slide.shapes.add_textbox(Inches(left + 0.15), Inches(top + 0.12), Inches(width - 0.3), Inches(0.95))
    frame = box.text_frame
    p = frame.paragraphs[0]
    run = p.add_run()
    run.text = label
    run.font.name = "Calibri"
    run.font.size = Pt(10)
    run.font.bold = True
    run.font.color.rgb = MUTED
    p.alignment = PP_ALIGN.LEFT

    p2 = frame.add_paragraph()
    run2 = p2.add_run()
    run2.text = value
    run2.font.name = "Georgia"
    run2.font.size = Pt(20)
    run2.font.bold = True
    run2.font.color.rgb = ACCENT


def add_note_box(slide, title: str, lines: list[str], left: float, top: float, width: float, height: float) -> None:
    add_panel(slide, left, top, width, height)
    head = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.12), Inches(width - 0.36), Inches(0.35))
    hp = head.text_frame.paragraphs[0]
    hr = hp.add_run()
    hr.text = title
    hr.font.name = "Calibri"
    hr.font.bold = True
    hr.font.size = Pt(12)
    hr.font.color.rgb = ACCENT
    add_bullets(slide, lines, left + 0.14, top + 0.42, width - 0.28, height - 0.55, font_size=15)


def build_presentation() -> Path:
    metrics = read_metrics()
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    slides = [
        {
            "title": "LexScope",
            "subtitle": "Capstone Project Phase 2 - Review 2",
            "bullets": [
                "Multi-Act legal research and compliance assistant",
                "Deterministic preprocessing, local semantic search, and evidence-backed responses",
            ],
        },
        {
            "title": "Problem Statement",
            "subtitle": "Why preprocessing quality matters in legal AI",
            "bullets": [
                "Legal documents are lengthy, amendment-heavy, and difficult to search manually.",
                "OCR chunking without structure creates duplicates, missing titles, and wrong section boundaries.",
                "Reliable legal research requires section-level accuracy and citations.",
            ],
        },
        {
            "title": "Review 1 Feedback",
            "subtitle": "What faculty asked us to improve",
            "bullets": [
                "Avoid duplicate sections in the extracted dataset.",
                "Improve accuracy of preprocessing and section structure.",
                "Show a clearer interface for running and demonstrating the project.",
                "Keep outputs traceable to the legal source.",
            ],
        },
        {
            "title": "Improved Architecture",
            "subtitle": "From OCR-first prototype to structured local pipeline",
            "bullets": [
                "Input layer: multi-Act official PDF corpus.",
                "Preprocessing layer: native text, OCR fallback, TOC filtering, regex section parsing.",
                "Retrieval layer: section chunking, MiniLM embeddings, FAISS search.",
                "Response layer: search results, local summarization, compliance-style reasoning.",
                "UI layer: Streamlit dashboard for demo and control.",
            ],
        },
        {
            "title": "Deterministic Extraction Pipeline",
            "subtitle": "Replacing LLM section discovery with rule-based parsing",
            "bullets": [
                "Extract page text with PyMuPDF and use OCR only when needed.",
                "Remove TOC pages, page artifacts, and amendment-style noise.",
                "Detect section starts such as 3A, 43A, 69A, and 84C using regex.",
                "Merge section body until the next valid section.",
                "Store metadata: law name, section, title, text, source file, and page span.",
                "Deduplicate by section and keep the best validated candidate.",
            ],
        },
        {
            "title": "Dataset Expansion",
            "subtitle": "From one Act to a broader legal research corpus",
            "bullets": [
                "Corporate law corpus: Companies Act, IBC, FEMA, RBI Act, SEBI Act, Income-tax Act, and more.",
                "General law corpus: CPC, Contract Act, Transfer of Property Act, BNSS, BNS, BSA, and others.",
                "Digital law corpus: IT Act, DPDP Act, Aadhaar Act.",
                "Manifest-driven ingestion allows the same pipeline to scale across Acts.",
            ],
        },
        {
            "title": "Current Results",
            "subtitle": "Validated outputs from the new workspace build",
            "bullets": [
                f"Acts processed: {metrics['acts']}",
                f"Sections extracted: {metrics['sections']}",
                f"Flagged sections after validation: {metrics['flagged']}",
                f"OCR fallback pages used: {metrics['ocr_pages']}",
                f"Embedding chunks indexed: {metrics['chunks']}",
            ],
        },
        {
            "title": "Search Demo Results",
            "subtitle": "Evidence-backed semantic retrieval",
            "bullets": [
                "Companies Act query returns Section 166 - Duties of directors.",
                "Arbitration query returns Section 7 - Arbitration agreement.",
                "Identity theft query returns relevant Aadhaar penalty sections.",
                "Each result shows Act name, section, title, source file, and pages.",
            ],
        },
        {
            "title": "Review 2 UI",
            "subtitle": "Local dashboard for faculty demo",
            "bullets": [
                "Overview tab for corpus size, extraction counts, and index status.",
                "Search tab for semantic legal queries with citations.",
                "Data Prep tab for running extraction and FAISS build.",
                "Rules tab for targeted local LLM-based compliance summarization.",
                "System tab for paths, commands, and environment visibility.",
            ],
        },
        {
            "title": "Local Deployment",
            "subtitle": "Designed around the laptop demo environment",
            "bullets": [
                "Runs locally with PyMuPDF, EasyOCR, MiniLM, FAISS, and Ollama.",
                "Search path is lightweight enough for laptop use.",
                "LLM-heavy rule generation is kept targeted for demo stability.",
                "No cloud dependency is required for the main review path.",
            ],
        },
        {
            "title": "Limitations And Next Steps",
            "subtitle": "What remains after Review 2",
            "bullets": [
                "Full-corpus rule generation is slower on laptop hardware.",
                "Some Acts still need deeper legal validation for edge cases and schedules.",
                "Next step is polished reporting and richer Act/category filters in the UI.",
                "Future work includes exportable research reports and domain-specific compliance flows.",
            ],
        },
        {
            "title": "Conclusion",
            "subtitle": "Core takeaway from Review 2",
            "bullets": [
                "We improved preprocessing accuracy and duplicate handling.",
                "We expanded the project to a multi-Act legal research corpus.",
                "We now have a local evidence-backed search system and review-ready UI.",
                "Reliable legal AI starts with trustworthy structured extraction.",
            ],
        },
    ]

    for idx, spec in enumerate(slides):
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        apply_background(slide)
        add_title(slide, spec["title"], spec.get("subtitle"))
        add_panel(slide, 0.62, 1.85, 8.45, 4.85)
        add_bullets(slide, spec["bullets"], 0.88, 2.08, 7.95, 4.45)

        if idx == 0:
            add_metric_card(slide, "Acts", str(metrics["acts"]), 9.95, 1.2)
            add_metric_card(slide, "Sections", str(metrics["sections"]), 9.95, 2.6)
            add_metric_card(slide, "Chunks", str(metrics["chunks"]), 9.95, 4.0)
        elif idx == 6:
            add_metric_card(slide, "Flagged", str(metrics["flagged"]), 9.95, 1.2)
            add_metric_card(slide, "OCR Pages", str(metrics["ocr_pages"]), 9.95, 2.6)
            add_metric_card(slide, "Chunks", str(metrics["chunks"]), 9.95, 4.0)
        elif idx == 7:
            add_note_box(
                slide,
                "Sample Queries",
                [
                    "What does the Companies Act say about duties of directors?",
                    "What are the rules for arbitration agreements?",
                    "What are the penalties for identity theft?",
                ],
                9.72,
                1.2,
                3.0,
                3.0,
            )
        elif idx == 8:
            add_note_box(
                slide,
                "UI Files",
                [
                    "app.py",
                    "run_streamlit.py",
                    "datasets/legal_texts/",
                    "datasets/vector_db/",
                ],
                9.72,
                1.2,
                3.0,
                2.7,
            )
        else:
            add_note_box(
                slide,
                "Review 2",
                [
                    "Safe workspace build",
                    "Local-only execution",
                    "Evidence-backed legal retrieval",
                ],
                9.72,
                1.2,
                3.0,
                2.5,
            )

    prs.save(OUTPUT)
    return OUTPUT


if __name__ == "__main__":
    output_path = build_presentation()
    print(output_path)
