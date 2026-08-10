# Legal AI Research Using Multi Agents

This project is a capstone implementation of an AI-assisted legal research system over Indian central Acts. It combines semantic retrieval, rule-aware compliance analysis, grounded citations, and a supervisor-driven multi-agent architecture inside a Streamlit application.

## What The System Does

The platform allows a user to:

- search across a legal corpus of Indian Acts
- retrieve section-level evidence from the relevant law
- generate a grounded final legal answer
- show confidence score and compliance risk level
- inspect grounded citations with source metadata
- compare a retrieval-only baseline against the proposed multi-agent pipeline
- create isolated workspaces for custom subsets of Acts without changing the main active corpus

## Current Corpus Snapshot

The current active build contains:

- 95 Acts
- 7601 extracted sections
- 7516 searchable sections in the vector index
- 13520 indexed chunks

These Acts are distributed across corporate, general legal research, and digital-law categories.

## High-Level Architecture

The final system follows a supervisor-driven flow:

1. `Supervisor Agent`
   - receives the user query and routes the process
2. `Research Agent`
   - runs semantic search and gathers relevant legal sections
3. `Compliance Agent`
   - validates the evidence against generated rule records and produces obligations, penalties, confidence, and risk
4. `Summarizer Agent`
   - produces the final user-facing legal answer

Supporting layers:

- `Vector Database`
  - stores embeddings and metadata for semantic search
- `Rule Engine`
  - deterministic compliance validation layer
- `GPU-backed Embedding Backend`
  - uses sentence-transformers on CUDA when available

## Main Modules

### Frontend

- `app.py`
  - main Streamlit application
  - includes Overview, Search, Data Prep, Rules, Evaluation, and Architecture tabs
- `run_streamlit.py`
  - launches the Streamlit UI with safer defaults

### Core Backend

- `scripts/multi_agent_system.py`
  - implements Supervisor, Research, Compliance, and Summarizer agents
- `scripts/query.py`
  - retrieval engine, reranking logic, and query/vector caching
- `scripts/build_vectorDB.py`
  - creates the searchable vector database from extracted sections
- `scripts/legal_pipeline.py`
  - PDF extraction, OCR fallback, cleaning, section detection, and structured JSON creation
- `scripts/rules_generation.py`
  - generates compliance rules from legal sections
- `scripts/rule_engine.py`
  - validates evidence against rule records
- `scripts/evaluate_models.py`
  - evaluates the system on the benchmark set
- `scripts/workspace_pipeline.py`
  - creates isolated workspace datasets for experiments
- `scripts/sync_expansion_manifest.py`
  - syncs newly available Acts into the manifest
- `scripts/legal_sources.py`
  - manages source metadata and official law links
- `scripts/embedding_backend.py`
  - controls sentence-transformer and fallback embedding backends

## Folder Structure

### Data

- `datasets/raw`
  - raw legal PDFs
- `datasets/legal_texts`
  - structured extracted JSON files
- `datasets/vector_db`
  - active embeddings, metadata, and FAISS index
- `datasets/compliance_rules`
  - generated rules and summaries
- `datasets/workspaces`
  - isolated custom workspaces
- `datasets/eval/legal_eval_set.jsonl`
  - benchmark query set

### Reports and Documents

- `reports`
  - benchmark outputs such as `model_comparison.json` and `model_comparison.csv`
- `docs`
  - Phase-2 report drafts, expanded ESA report, and printable report files
- `presentation`
  - slide content, demo script, and generated review presentation
- `presentation_assets`
  - supporting visuals used in documents and slides

## Key Features Added In This Phase

- conversion from a simple legal search pipeline into a true multi-agent architecture
- expansion from the earlier smaller corpus to a 95-Act corpus
- GPU-backed embeddings for faster indexing and retrieval
- query-specific comparison between RAG baseline and proposed multi-agent output
- confidence score and compliance risk level in the UI
- hyperlinked citations to legal sources and local PDF references
- workspace-specific pipelines for safe experiments
- benchmark suite with JSON and CSV outputs

## Benchmarking

The project currently compares:

- `RAG Baseline`
  - semantic retrieval and reranking only
- `Proposed Multi-Agent`
  - retrieval + compliance validation + grounded final answer

Key metrics used:

- Act match rate
- Section hit@5
- Recall@5 / Recall@10
- MRR
- Citation correctness rate
- Grounded answer rate

Generated benchmark outputs:

- `reports/model_comparison.json`
- `reports/model_comparison.csv`

## GPU Support

The project uses GPU where it provides meaningful benefit:

- embedding generation during vector index build
- query encoding for semantic retrieval
- optional LLM-backed components when the environment supports them

You can verify GPU availability with:

```powershell
python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'no-gpu')"
```

## How To Run

Activate the virtual environment:

```powershell
cd C:\Users\nagad\OneDrive\Documents\Playground\capstone_review2
.\venv\Scripts\Activate.ps1
```

Launch the UI:

```powershell
python run_streamlit.py
```

Open:

```text
http://localhost:8501
```

## Command Line Workflows

### Build extracted legal texts

```powershell
python scripts\build_pipeline.py
```

### Build vector database

```powershell
python scripts\build_vectorDB.py --device auto
```

### Run direct retrieval

```powershell
python scripts\query.py --dataset active --query "What does the Companies Act say about duties of directors?" --top-k 5
```

### Run multi-agent legal analysis

```powershell
python scripts\multi_agent_query.py --dataset active --query "A company director failed to disclose interest in a related party transaction. What provisions may apply?"
```

### Generate compliance rules

Fast deterministic mode:

```powershell
python scripts\rules_generation.py --dataset active --mode fast --limit 25
```

### Run the benchmark suite

```powershell
python scripts\evaluate_models.py
```

## Workspace Mode

Workspace mode creates a separate searchable dataset under `datasets/workspaces/<name>` so experiments do not affect the main active corpus.

It is useful when you want to:

- test only selected Acts
- build a smaller demo corpus
- run rule generation on a subset
- compare focused legal domains

## Included Report and Presentation Files

The repository also includes supporting academic material:

- expanded Phase-2 ESA report
- 40-page report variant
- printable HTML report
- PPT content drafts
- generated review presentation
- demo script for faculty presentation

## Notes

- Python environments and heavy vendor caches are intentionally excluded from Git.
- The repository includes the legal datasets, extracted outputs, benchmark reports, and project documents required for the capstone demonstration.
- If you want to rebuild the system from raw Acts, use the scripts inside the `scripts` folder in the sequence documented above.
