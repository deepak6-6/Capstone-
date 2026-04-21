# Legal AI Research Using Multi Agents

This workspace is a refactored legal research system built around a multi-agent architecture for corporate-sector and general legal research.

## Multi-agent architecture

The project now follows this flow:

- `Supervisor Agent`
  - receives the user query and coordinates the pipeline
- `Research Agent`
  - retrieves relevant legal sections from the vector database and prepares a grounded legal answer
- `Compliance Agent`
  - validates the retrieved evidence against generated rules and evidence-derived obligations
- `Summarizer Agent`
  - combines research + compliance outputs into the final answer for the user
- `Rule Engine`
  - deterministic validation layer over the rule corpus and evidence snippets

Core files:

- `scripts/multi_agent_system.py`
  - supervisor, research, compliance, and summarizer agents
- `scripts/rule_engine.py`
  - deterministic compliance validation
- `scripts/multi_agent_query.py`
  - CLI for the multi-agent system
- `app.py`
  - Streamlit UI powered by the new multi-agent flow

## What is included

- `datasets/baseline/datasets/...`
  - restored from the previous `datasets.zip`
  - use this for the immediate fallback demo
- `datasets/raw/*.pdf`
  - the downloaded multi-Act corpus
- `datasets/acts_manifest.csv`
  - law code, law name, category, and file mapping
- `datasets/act_expansion_targets.csv`
  - planned future corporate/general Acts that can be synced into the manifest when PDFs are added
- `datasets/act_expansion_targets_75.csv`
  - curated official-source acquisition sheet for 75 additional Acts with category, subcategory, and official links
- `datasets/eval/legal_eval_set.jsonl`
  - 60-query benchmark for legacy baseline, retrieval-only baseline, and proposed model comparison
- `scripts/build_pipeline.py`
  - deterministic multi-Act extraction
- `scripts/build_vectorDB.py`
  - vector index builder over validated sections
- `scripts/query.py`
  - semantic search over active or baseline datasets
- `scripts/rules_generation.py`
  - compliance rule generation from validated sections
- `scripts/sync_expansion_manifest.py`
  - syncs ready expansion targets into `acts_manifest.csv`
- `scripts/evaluate_models.py`
  - runs the benchmark suite and writes `reports/model_comparison.json` and `reports/model_comparison.csv`
- `app.py`
  - Streamlit review dashboard for overview, search, data prep, rules, and model comparison
- `presentation/review2_ppt_content.md`
  - slide-by-slide Review-2 PPT content
- `presentation/review2_demo_script.md`
  - short live-demo flow for faculty review

## Where the extracted data is saved

- Structured legal JSON:
  - `C:\Users\nagad\OneDrive\Documents\Playground\capstone_review2\datasets\legal_texts`
- Active vector index:
  - `C:\Users\nagad\OneDrive\Documents\Playground\capstone_review2\datasets\vector_db`
- Generated rules:
  - `C:\Users\nagad\OneDrive\Documents\Playground\capstone_review2\datasets\compliance_rules`

## Recommended runtime

Reuse the existing virtual environment from the original project:

```powershell
& 'C:\Users\nagad\OneDrive\Desktop\capstone\.venv\Scripts\Activate.ps1'
```

## Run the multi-agent system

```powershell
cd C:\Users\nagad\OneDrive\Documents\Playground\capstone_review2
python scripts\multi_agent_query.py --dataset active --query "What does the Companies Act say about duties of directors?"
```

You can also run against the baseline dataset:

```powershell
python scripts\multi_agent_query.py --dataset baseline --query "What are the penalties for identity theft?"
```

If you need to restore the old zip again:

```powershell
python scripts\restore_baseline.py C:\Users\nagad\Downloads\datasets.zip
```

## Build the extracted corpus and vector DB

```powershell
cd C:\Users\nagad\OneDrive\Documents\Playground\capstone_review2
python scripts\build_pipeline.py
python scripts\build_vectorDB.py
python scripts\multi_agent_query.py --query "What does the Companies Act say about directors?"
```

Current validated build snapshot:

- Acts processed: `29`
- Sections extracted: `4203`
- Indexed chunks: `7806`
- Corporate Acts in manifest: `15`
- General Acts in manifest: `11`
- Digital Acts in manifest: `3`

## Generate compliance rules after extraction

```powershell
python scripts\rules_generation.py
```

For a small demo run first:

```powershell
python scripts\rules_generation.py --only THE_INFORMATION_TECHNOLOGY_ACT_2000 --limit 5
```

## Streamlit UI

Install the missing UI packages if needed:

```powershell
pip install -r requirements_review2.txt
```

Then launch:

```powershell
python -m streamlit run app.py
```

Citation links in the UI now open the official law source recorded in the manifest/vector metadata.

## GPU-enabled embeddings and OCR

This workspace now supports GPU-backed embeddings and OCR when the Python environment has CUDA-enabled PyTorch.

Verify GPU visibility:

```powershell
python -c "import torch; print(torch.__version__); print(torch.cuda.is_available()); print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'cpu')"
```

Rebuild the vector database with automatic device selection:

```powershell
python scripts\build_vectorDB.py --device auto
```

If CUDA is unavailable, the project safely falls back to CPU.

## Extend the number of Acts

The repo now includes a built-in extension workflow for corporate and general legal research.

1. Put the new PDF into `datasets/raw`
2. Add or edit its row in `datasets/act_expansion_targets.csv` or `datasets/act_expansion_targets_75.csv`
3. Sync ready targets into the manifest:

```powershell
python scripts\sync_expansion_manifest.py
```

4. Rebuild extraction and the vector index:

```powershell
python scripts\build_pipeline.py
python scripts\build_vectorDB.py
```

## Useful targeted runs

Process only one Act:

```powershell
python scripts\build_pipeline.py --only IT_ACT
```

Process a small pilot set first:

```powershell
python scripts\build_pipeline.py --limit 5
```

Rebuild the vector DB after extraction:

```powershell
python scripts\build_vectorDB.py
```

## Benchmark and model comparison

Run the benchmark suite:

```powershell
python scripts\evaluate_models.py
```

Outputs:

- `reports/model_comparison.json`
- `reports/model_comparison.csv`

Current benchmark compares:

- `legacy_baseline`
  - restored baseline dataset flow
- `rag_baseline`
  - retrieval-only semantic baseline on the active dataset
- `proposed_model`
  - act-aware retrieval and grounded citation pipeline on the active dataset
