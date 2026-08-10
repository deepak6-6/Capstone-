# Phase 2 ESA PPT Final Content

## Slide 1: Title

**Legal AI Research Using Multi Agents**  
UE23CS320B - Capstone Project Phase-2  
PES University  
Team: PES2UG23CS303, PES2UG23CS293, PES2UG23CS315, PES2UG23CS281

## Slide 2: Outline

- Problem and motivation
- Review improvements
- System architecture
- Data preparation and corpus
- Multi-agent query flow
- Compliance and rules
- Evaluation and comparison
- Demo flow
- Individual contribution
- Phase-3 plan

## Slide 3: Abstract

- Legal research system over Indian central Acts
- Active corpus: 95 Acts
- Extracted sections: 7601
- Searchable sections: 7516
- Indexed chunks: 13520
- Uses GPU-backed sentence-transformer embeddings
- Provides confidence, risk level, compliance analysis, and grounded citations

## Slide 4: Problem Statement

- Legal Acts are lengthy and difficult to search manually
- Keyword search may miss the correct section
- LLM-only answers can hallucinate without citations
- Need a grounded legal research system with source-backed answers

## Slide 5: Review Improvements

- Expanded corpus from 29 Acts to 95 Acts
- Converted the project into a multi-agent architecture
- Added GPU-backed vector indexing
- Added compliance analysis, confidence score, and risk level
- Added citation links and local PDF access
- Added benchmark comparison against baseline systems
- Added isolated custom workspace pipelines

## Slide 6: High-Level Architecture

- User Interface: Streamlit
- Supervisor Agent: routes the query
- Research Agent: retrieves legal evidence
- Compliance Agent: checks obligations, penalties, risk
- Summarizer Agent: generates final answer
- Vector DB: stores legal embeddings
- Rule Engine: validates compliance rules

## Slide 7: Data Preparation

- Raw PDFs stored in `datasets/raw`
- Extraction pipeline creates structured JSON
- OCR fallback used for weak text pages
- Sections are detected and cleaned
- Source links and page ranges are preserved
- Active corpus output stored in `datasets/legal_texts`

## Slide 8: Retrieval Pipeline

- Legal sections are chunked
- Sentence-transformer embeddings generated on CUDA
- Vector index stored in `datasets/vector_db`
- Query embedding uses the same backend
- Act-aware reranking improves correct law/section retrieval
- Query vector cache improves repeated evaluation speed

## Slide 9: Multi-Agent Flow

1. User asks legal question
2. Supervisor Agent routes the query
3. Research Agent retrieves evidence
4. Compliance Agent calculates risk, obligations, and matched rules
5. Summarizer Agent creates structured answer
6. UI displays answer, confidence, compliance, and citations

## Slide 10: Compliance and Rule Generation

- Compliance Agent shows risk level and confidence score
- Rule Engine matches generated compliance rules
- Fast deterministic rule generation added for demo speed
- LLM rule generation remains optional through Ollama
- Rules are displayed directly in the UI

## Slide 11: Custom Workspace Pipeline

- Used for experiments without touching the main 95-Act corpus
- Stored under `datasets/workspaces/<name>`
- Reuse mode copies existing extracted JSON
- Separate vector index is built for each workspace
- User can select `workspace:<name>` from sidebar and ask questions

## Slide 12: Evaluation

- Benchmark compares three systems:
- Legacy baseline
- RAG baseline
- Proposed multi-agent model
- Metrics: Act match, Section hit@5, Recall@5, Recall@10, MRR, citation correctness, grounded answer rate

## Slide 13: Model Comparison

| Model | Act Match | Section Hit@5 | MRR |
|---|---:|---:|---:|
| Legacy Baseline | 0% | 0% | 0.000 |
| RAG Baseline | 68% | 40% | 0.318 |
| Proposed Multi-Agent | 97% | 80% | 0.689 |

## Slide 14: Demo Flow

1. Show Overview tab and corpus stats
2. Show Architecture tab and agent roles
3. Run query: `What does the Companies Act say about duties of directors?`
4. Explain confidence score and risk level
5. Open citations
6. Generate fast rules from Rules tab
7. Show Evaluation tab comparison
8. Create or show isolated workspace from Data Prep

## Slide 15: Individual Contribution

| Member | Module | Work Done |
|---|---|---|
| PES2UG23CS303 | Data Pipeline | Extraction, OCR fallback, preprocessing, structuring legal text |
| PES2UG23CS293 | Retrieval + Compliance | Embeddings, vector search, reranking, compliance validation |
| PES2UG23CS315 | Multi-Agent Architecture | Supervisor, Research, Compliance, Summarizer agents |
| PES2UG23CS281 | UI & System Integration | Streamlit interface, integration, testing, issue fixing |

## Slide 16: Conclusion

- Built a complete legal research pipeline
- Expanded to 95 Acts
- Enabled GPU-backed embeddings
- Implemented multi-agent architecture
- Added compliance analysis and grounded citations
- Proposed model performs better than baselines

## Slide 17: Phase-3 Plan

- Add remaining Acts
- Improve exact section-level PDF linking
- Add answer export to PDF/DOCX
- Expand benchmark dataset
- Improve rule-generation quality
- Add domain filters and richer dashboard charts

## Slide 18: References

- India Code
- Legislative Department, Government of India
- SEBI, RBI, TRAI, IRDAI official sources
- Sentence-Transformers
- FAISS
- PyMuPDF
- Streamlit
- Ollama

