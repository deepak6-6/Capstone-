# Legal AI Research Using Multi Agents
## Capstone Project Phase 2 Report Draft

### Front Matter
- Title: Legal AI Research Using Multi Agents
- Course: UE23CS320B Capstone Project Phase-2
- Team: Fill member names and SRNs from your group
- Guide: Fill guide name/designation
- Semester: January-May 2026

## Abstract
This project presents a legal research and compliance assistance system built over a corpus of Indian central Acts. The system converts raw legal PDFs into structured sections, indexes them with semantic embeddings, and answers user queries through a supervisor-driven multi-agent architecture consisting of Research, Compliance, and Summarizer agents. In the current Phase 2 implementation, the active corpus contains 95 Acts, 7601 extracted sections, and 13520 indexed chunks. The retrieval pipeline uses GPU-backed sentence-transformer embeddings on an NVIDIA RTX 3050 laptop GPU. The user interface provides grounded citations, local PDF-page access, official law links, compliance analysis, confidence score, and benchmark comparison against legacy and RAG baselines. Experimental results show that the proposed multi-agent system outperforms baseline systems on Act match rate, Section hit@5, and MRR.

## Chapter 1 Introduction
### 1.1 Background
Legal research is time-consuming because users must locate the correct statute, identify the relevant section, interpret cross-references, and verify compliance implications. Traditional keyword search often fails when legal terminology differs from the user?s query. This motivates a system that combines semantic retrieval, structured citations, compliance reasoning, and user-friendly legal evidence access.

### 1.2 Motivation
The project was motivated by the need to support fast legal research across corporate law, general legal research, and digital law. The team aimed to move beyond plain search by introducing a multi-agent pipeline that can retrieve laws, evaluate compliance-related implications, and present grounded answers with supporting citations.

### 1.3 Objectives
- Build a structured legal corpus from raw statute PDFs.
- Support semantic legal search over multiple law domains.
- Introduce a supervisor-driven multi-agent architecture.
- Generate grounded answers with citations and compliance analysis.
- Compare the proposed system with previous baseline approaches.
- Provide a usable Streamlit-based legal research interface.

### 1.4 Scope
The current Phase 2 system focuses on Indian central Acts. The active corpus currently contains 95 Acts. The project supports legal search, evidence retrieval, compliance-oriented interpretation, benchmark evaluation, and section-level citation navigation.

## Chapter 2 Problem Definition
### 2.1 Problem Statement
Users performing legal research often struggle to locate the correct provisions, compare similar Acts, and understand compliance-related implications from large statute PDFs. Existing search systems either rely on manual reading or provide weak retrieval without grounded legal interpretation. Therefore, there is a need for a legal AI system that can extract structured legal text, retrieve semantically relevant provisions, evaluate compliance context, and produce traceable answers.

### 2.2 Challenges
- Raw legal PDFs contain inconsistent formatting.
- Some pages require OCR fallback.
- Legal sections must be segmented accurately.
- Retrieval must prioritize correct Act and section rather than only semantic similarity.
- Compliance analysis must remain grounded in evidence.
- Citations should be easy to verify from source documents.

## Chapter 3 Data
### 3.1 Overview
The project uses Indian central legal Acts in PDF format. These are categorized into corporate law, general legal research, and digital law.

### 3.2 Dataset Statistics
- Active corpus: 95 Acts
- Extracted sections: 7601
- OCR fallback pages: 84
- Indexed chunks: 13520

### 3.3 Data Preprocessing
The preprocessing pipeline performs:
- PDF text extraction
- OCR fallback for weak-text pages
- cleaning and normalization
- section header detection
- structured JSON generation
- metadata enrichment with source links

## Chapter 4 Design Details
### 4.1 Novelty
The project combines legal text extraction, GPU-backed semantic retrieval, multi-agent orchestration, compliance reasoning, and grounded citation delivery in one workflow.

### 4.2 Innovativeness
The system not only retrieves relevant laws but also integrates a dedicated compliance layer and benchmark reporting against baselines.

### 4.3 Interoperability
The system is modular and integrates data extraction, vector indexing, rule validation, multi-agent orchestration, CLI queries, and Streamlit UI.

### 4.4 Performance
Embedding generation runs on GPU using sentence-transformers with CUDA. Query-time retrieval uses a prebuilt vector store for low latency.

### 4.5 Security
The system uses local project files, structured citations, and source-linked outputs. No blind answer is produced without retrieval.

### 4.6 Reliability
The pipeline includes OCR fallback, deterministic extraction, and benchmark evaluation.

### 4.7 Maintainability
The codebase is separated into extraction, indexing, query, rules, agents, and UI modules.

### 4.8 Portability
The system runs locally on a Windows laptop using a Python virtual environment and Streamlit.

### 4.9 Reusability
The vector database and rules can be rebuilt as new Acts are added.

### 4.10 Resource Utilization
GPU is used for embeddings; CPU-safe fallbacks remain available.

## Chapter 5 High Level System Design
### 5.1 System Architecture
The architecture contains:
- User Interface
- Supervisor Agent
- Research Agent
- Compliance Agent
- Summarizer Agent
- Vector Database
- Rule Engine
- Local language model interface

### 5.2 Workflow
1. User enters a legal query.
2. Supervisor Agent routes the query.
3. Research Agent retrieves relevant legal provisions from the vector database.
4. Compliance Agent evaluates obligations, penalties, and risk using rule-engine outputs.
5. Summarizer Agent composes the final answer.
6. UI displays answer, confidence, risk level, and grounded citations.

## Chapter 6 Technologies Used
- Python
- Streamlit
- PyMuPDF
- EasyOCR
- Sentence-Transformers
- FAISS / NumPy vector backend
- Ollama
- JSON / CSV-based metadata pipeline

## Chapter 7 Implementation and Pseudocode
### 7.1 Extraction Pipeline
Input: raw PDF + manifest metadata
Output: structured legal JSON
Steps:
1. Load manifest and source metadata.
2. Extract native PDF text.
3. Apply OCR fallback if required.
4. Detect section headers.
5. Clean and normalize section text.
6. Save structured legal JSON.

### 7.2 Vector Indexing Pipeline
1. Load legal JSON files.
2. Filter and chunk legal sections.
3. Generate embeddings.
4. Build vector index.
5. Save metadata and embedding summary.

### 7.3 Multi-Agent Query Pipeline
1. Accept user query.
2. Supervisor routes to agents.
3. Research Agent retrieves evidence.
4. Compliance Agent computes obligations, penalties, and risk.
5. Summarizer produces grounded answer.
6. UI renders citations and evidence access.

## Chapter 8 Results and Evaluation
### 8.1 Functional Outcome
The system currently supports 95 Acts and returns grounded answers with confidence score, risk level, citation links, and local section preview.

### 8.2 Benchmark Comparison
Current benchmark results:
- Legacy baseline: Act match 0%, Section hit@5 0%, MRR 0.000
- RAG baseline: Act match 68%, Section hit@5 40%, MRR 0.318
- Proposed multi-agent model: Act match 97%, Section hit@5 80%, MRR 0.689

### 8.3 Interpretation
The proposed model performs substantially better than the baseline systems in retrieving the correct Act and relevant sections.

## Chapter 9 Conclusion of Capstone Project Phase 2
The project successfully evolved from a legal retrieval pipeline into a supervisor-driven multi-agent legal research system. The current system supports a much larger Act corpus, GPU-backed embeddings, compliance-oriented analysis, and grounded citations. The Phase 2 goals of corpus expansion, agent integration, and baseline comparison have been achieved.

## Chapter 10 Plan of Work for Capstone Project Phase 3
- Add the remaining planned Acts to reach the full target corpus.
- Improve section-level linking and citation precision.
- Extend benchmark dataset and evaluation metrics.
- Improve compliance rule coverage.
- Add richer legal report generation and downloadable outputs.
- Strengthen UI explanation and presentation views.

## References / Bibliography
Use IEEE format and include:
- India Code
- RBI / SEBI / TRAI / IRDAI / IP India official sources
- Sentence-Transformers documentation
- FAISS documentation
- Any research papers you used in literature review

## Appendix A Definitions, Acronyms, and Abbreviations
- RAG: Retrieval-Augmented Generation
- OCR: Optical Character Recognition
- MRR: Mean Reciprocal Rank
- UI: User Interface
- JSON: JavaScript Object Notation
- FAISS: Facebook AI Similarity Search

## Appendix B User Manual
1. Activate venv.
2. Run extraction and vector build.
3. Start Streamlit UI.
4. Ask a legal query.
5. Review confidence, risk, compliance, and citations.
