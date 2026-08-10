# Legal AI Research Using Multi Agents

This repository contains our capstone project for legal research over Indian Acts using a multi-agent architecture, semantic retrieval, compliance analysis, grounded citations, and benchmark-based evaluation.

The main project lives in [capstone_review2](/C:/Users/nagad/OneDrive/Documents/Playground/capstone_review2).

## Project Summary

The system is designed to help users search across a curated corpus of Indian legal Acts and receive:

- grounded legal answers
- section-level citations
- confidence score
- risk level
- compliance analysis
- query-specific comparison between a retrieval-only baseline and the proposed multi-agent system

The project supports both a full active corpus and isolated custom workspaces so experiments do not affect the main production-style dataset.

## Main Features

- Multi-agent legal research flow
  - Supervisor Agent
  - Research Agent
  - Compliance Agent
  - Summarizer Agent
- Semantic legal retrieval using vector embeddings
- GPU-backed sentence-transformer embeddings on CUDA when available
- Compliance rule generation and validation
- Hyperlinked citations to local PDFs and official legal sources
- Workspace-specific pipelines for controlled experiments
- Benchmark evaluation against a retrieval-only RAG baseline
- Streamlit interface for search, data preparation, rules, evaluation, and architecture walkthrough

## Current Project Snapshot

- Active corpus: 95 Acts
- Extracted sections: 7601
- Searchable sections: 7516
- Indexed chunks: 13520
- Embedding backend: sentence-transformers
- Embedding device: CUDA-enabled GPU when available

## Repository Layout

- [capstone_review2](/C:/Users/nagad/OneDrive/Documents/Playground/capstone_review2)
  - complete codebase, datasets, reports, UI, and scripts
- [capstone_review2/docs](/C:/Users/nagad/OneDrive/Documents/Playground/capstone_review2/docs)
  - ESA report drafts and final report files
- [capstone_review2/presentation](/C:/Users/nagad/OneDrive/Documents/Playground/capstone_review2/presentation)
  - presentation content, demo script, and generated PPT
- [capstone_review2/reports](/C:/Users/nagad/OneDrive/Documents/Playground/capstone_review2/reports)
  - benchmark comparison reports

## Quick Start

```powershell
cd C:\Users\nagad\OneDrive\Documents\Playground\capstone_review2
.\venv\Scripts\Activate.ps1
python run_streamlit.py
```

Then open:

```text
http://localhost:8501
```

## Command Line Usage

Build the extracted legal corpus:

```powershell
python scripts\build_pipeline.py
```

Build the vector database:

```powershell
python scripts\build_vectorDB.py --device auto
```

Run a direct retrieval query:

```powershell
python scripts\query.py --dataset active --query "What does the Companies Act say about duties of directors?" --top-k 5
```

Run the multi-agent system:

```powershell
python scripts\multi_agent_query.py --dataset active --query "A company director failed to disclose interest in a related party transaction. What provisions may apply?"
```

Run the benchmark suite:

```powershell
python scripts\evaluate_models.py
```

## Benchmarking

The repository compares:

- RAG Baseline
  - retrieval-only legal search
- Proposed Multi-Agent
  - retrieval + compliance analysis + structured final answer

Generated reports:

- [capstone_review2/reports/model_comparison.json](/C:/Users/nagad/OneDrive/Documents/Playground/capstone_review2/reports/model_comparison.json)
- [capstone_review2/reports/model_comparison.csv](/C:/Users/nagad/OneDrive/Documents/Playground/capstone_review2/reports/model_comparison.csv)

## Documents Included

- Final Phase-2 report
- Expanded 40-page ESA-aligned report
- ESA PPT content
- Generated review presentation
- Demo script

## Notes

- Python environments and vendor caches are intentionally excluded from Git.
- The repository includes the legal corpus and generated outputs required for the capstone demonstration.
- The active UI and core implementation are inside the `capstone_review2` folder.
