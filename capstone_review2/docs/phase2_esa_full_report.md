# Legal AI Research Using Multi Agents

## Capstone Project Phase-2 ESA Report

**Course:** UE23CS320B - Capstone Project Phase-2  
**Programme:** Bachelor of Technology in Computer Science and Engineering  
**Institution:** PES University  
**Semester:** January-May 2026  

**Submitted by:**  
PES2UG23CS303  
PES2UG23CS293  
PES2UG23CS315  
PES2UG23CS281  

**Under the guidance of:**  
Dr./Prof. Guide Name, Department of Computer Science and Engineering, PES University

---

## Certificate

This is to certify that the dissertation entitled **Legal AI Research Using Multi Agents** is a bonafide work carried out by the project team in partial fulfilment of the requirements of UE23CS320B - Capstone Project Phase-2 in the Bachelor of Technology programme in Computer Science and Engineering at PES University during the academic semester January-May 2026.

The work presented in this report has been developed as a local legal research and compliance assistance system using structured legal document extraction, GPU-backed retrieval, multi-agent reasoning, compliance rule generation, grounded citations, and benchmark evaluation.

Guide Signature: ____________________

Head of Department Signature: ____________________

---

## Declaration

We hereby declare that the Capstone Project Phase-2 entitled **Legal AI Research Using Multi Agents** has been carried out by us under the guidance of Dr./Prof. Guide Name and submitted in partial fulfilment of the course requirements for UE23CS320B - Capstone Project Phase-2. The work embodied in this report has not been submitted to any other institution or university for the award of any degree or diploma.

Team Signatures:

PES2UG23CS303 ____________________

PES2UG23CS293 ____________________

PES2UG23CS315 ____________________

PES2UG23CS281 ____________________

---

## Acknowledgement

We express our sincere gratitude to our project guide for continuous support, technical guidance, and constructive feedback throughout Capstone Project Phase-2. We also thank the Department of Computer Science and Engineering, PES University, for providing the academic structure, evaluation milestones, and resources required to complete this phase.

We are thankful to the capstone coordinators and review committee members for their suggestions during the previous reviews. Their feedback helped us improve the project from a basic legal retrieval prototype into a more complete multi-agent legal research system with a larger corpus, better usability, compliance analysis, benchmark comparison, and GPU-backed retrieval.

---

## Abstract

Legal research requires users to identify the correct statute, locate the relevant section, interpret the extracted provision, and verify the source citation. Manual legal search is slow because statutes are long, amendment-heavy, and written in formal legal language. Standard keyword search often fails when the user query uses different wording from the legal text. This project addresses the problem by building a local legal AI research system using multi-agent architecture over a structured corpus of Indian central Acts.

The Phase-2 system converts raw legal PDFs into structured section-level JSON, builds a semantic vector index, and answers user questions through a supervisor-driven multi-agent pipeline. The system uses a Supervisor Agent, Research Agent, Compliance Agent, Summarizer Agent, Rule Engine, Vector Database, and Streamlit user interface. The active corpus currently contains 95 Acts, 7601 extracted sections, and 13520 indexed chunks. Of these, 7516 unique searchable sections are present in the vector metadata after filtering and chunking. The embedding pipeline uses sentence-transformers with CUDA on the laptop GPU, while safe CPU and hashing fallbacks are retained for reliability.

The system supports grounded answers, confidence score, risk level, compliance analysis, local PDF citation access, official law links, rule generation, custom workspace pipelines, and model comparison. The evaluation suite compares the proposed multi-agent model against a legacy baseline and a retrieval-only RAG baseline. Current results show that the proposed model achieves 96.67% Act match rate, 80% Section hit@5, and 0.6892 MRR on the benchmark set, outperforming the baseline systems.

---

## Table of Contents

1. Topics Introduction  
2. Problem Definition  
3. HLD Document as per Guidelines  
4. System Design  
5. Implementation and Pseudocode  
6. Conclusion of Capstone Project Phase-2  
7. Plan of Work for Capstone Project Phase-3  
8. Bibliography / References  
9. User Manual  

---

## List of Tables

Table 1: Functional Modules and Responsibilities  
Table 2: Active Corpus Statistics  
Table 3: Multi-Agent Responsibilities  
Table 4: Benchmark Metrics and Meaning  
Table 5: Model Comparison Results  
Table 6: Phase-3 Work Plan  

## List of Figures

Figure 1: High-Level Multi-Agent Architecture  
Figure 2: Data Preparation Pipeline  
Figure 3: Query-Time Multi-Agent Flow  
Figure 4: Custom Workspace Pipeline Flow  
Figure 5: Evaluation Workflow  
Figure 6: Rule Generation and Compliance Flow  
Figure 7: Dataset Storage Layout  
Figure 8: GPU-Accelerated Retrieval Flow  
Figure 9: Citation Rendering Flow  
Figure 10: Phase-3 Extension Roadmap  

---

## Diagram Pack

The following diagrams are included to make the report presentation-ready. In the final Word/PDF version, these diagrams can be rendered as figures or pasted into diagram tools such as Mermaid Live Editor, draw.io, or Canva.

### Figure 1: High-Level Multi-Agent Architecture

```mermaid
flowchart LR
    U["User"] --> UI["Streamlit User Interface"]
    UI --> S["Supervisor Agent"]
    S --> R["Research Agent"]
    S --> C["Compliance Agent"]
    S --> Z["Summarizer Agent"]
    R --> V["Vector Database"]
    V --> R
    C --> E["Rule Engine"]
    E --> C
    R --> Z
    C --> Z
    Z --> UI
    UI --> O["Final Answer + Confidence + Risk + Citations"]
```

### Figure 2: Data Preparation Pipeline

```mermaid
flowchart TD
    A["Raw Legal PDFs"] --> B["Manifest Metadata"]
    B --> C["Native PDF Text Extraction"]
    C --> D{"Text Strong Enough?"}
    D -- "Yes" --> E["Clean Text"]
    D -- "No" --> F["OCR Fallback"]
    F --> E
    E --> G["Section Header Detection"]
    G --> H["Section Structuring"]
    H --> I["Validation + Deduplication"]
    I --> J["Structured Legal JSON"]
    J --> K["Build Summary + Error Log"]
```

### Figure 3: Query-Time Multi-Agent Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as Streamlit UI
    participant Supervisor
    participant Research as Research Agent
    participant VectorDB as Vector DB
    participant Compliance as Compliance Agent
    participant Rules as Rule Engine
    participant Summarizer
    User->>UI: Ask legal query
    UI->>Supervisor: Forward query
    Supervisor->>Research: Retrieve evidence
    Research->>VectorDB: Semantic search + reranking
    VectorDB-->>Research: Top legal sections
    Supervisor->>Compliance: Check compliance context
    Compliance->>Rules: Match rules and obligations
    Rules-->>Compliance: Matched rules
    Supervisor->>Summarizer: Combine research + compliance
    Summarizer-->>UI: Final grounded answer
    UI-->>User: Answer, confidence, risk, citations
```

### Figure 4: Custom Workspace Pipeline Flow

```mermaid
flowchart TD
    A["User selects workspace name"] --> B["Choose reuse or extract mode"]
    B --> C{"Reuse mode?"}
    C -- "Yes" --> D["Copy existing extracted JSON from active corpus"]
    C -- "No" --> E["Extract selected raw PDFs"]
    D --> F["Build separate vector index"]
    E --> F
    F --> G["Save under datasets/workspaces/name"]
    G --> H["Sidebar shows workspace:name"]
    H --> I["User can query workspace without touching active corpus"]
```

### Figure 5: Evaluation Workflow

```mermaid
flowchart LR
    Q["Benchmark Queries"] --> L["Legacy Baseline"]
    Q --> R["RAG Baseline"]
    Q --> P["Proposed Multi-Agent"]
    L --> M["Metric Calculator"]
    R --> M
    P --> M
    M --> J["model_comparison.json"]
    M --> C["model_comparison.csv"]
    J --> UI["Evaluation Tab"]
    C --> UI
```

### Figure 6: Rule Generation and Compliance Flow

```mermaid
flowchart TD
    A["Selected Dataset"] --> B["Load Legal Sections"]
    B --> C["Filter Compliance-Relevant Sections"]
    C --> D{"Generation Mode"}
    D -- "Fast" --> E["Keyword-based obligation and penalty extraction"]
    D -- "LLM" --> F["Ollama section-by-section rule extraction"]
    E --> G["Normalize Rule JSON"]
    F --> G
    G --> H["Save compliance_rules.json"]
    H --> I["Rule Engine"]
    I --> J["Compliance Agent Output"]
```

### Figure 7: Dataset Storage Layout

```mermaid
flowchart TD
    A["datasets"] --> B["raw"]
    A --> C["legal_texts"]
    A --> D["vector_db"]
    A --> E["compliance_rules"]
    A --> F["baseline"]
    A --> G["workspaces"]
    G --> H["workspace/legal_texts"]
    G --> I["workspace/vector_db"]
    G --> J["workspace/compliance_rules"]
```

### Figure 8: GPU-Accelerated Retrieval Flow

```mermaid
flowchart LR
    A["Legal Chunks"] --> B["Sentence-Transformers"]
    B --> C{"CUDA available?"}
    C -- "Yes" --> D["GPU Embedding Generation"]
    C -- "No" --> E["CPU / Hashing Fallback"]
    D --> F["Vector Index"]
    E --> F
    G["User Query"] --> H["Query Embedding"]
    H --> F
    F --> I["Top Evidence"]
```

### Figure 9: Citation Rendering Flow

```mermaid
flowchart LR
    A["Retrieved Chunk"] --> B["Metadata"]
    B --> C["Act Name"]
    B --> D["Section"]
    B --> E["PDF File"]
    B --> F["Page Range"]
    B --> G["Official URL"]
    C --> H["Grounded Citation Card"]
    D --> H
    E --> H
    F --> H
    G --> H
```

### Figure 10: Phase-3 Extension Roadmap

```mermaid
flowchart LR
    A["Phase-2 Prototype"] --> B["More Acts"]
    B --> C["Better Section Linking"]
    C --> D["Report Export"]
    D --> E["Larger Benchmark"]
    E --> F["Domain Filters"]
    F --> G["Production-Ready Legal Research Assistant"]
```

---

# Chapter 1: Topics Introduction

## 1.1 Background

Legal documents are complex information sources containing sections, provisos, explanations, schedules, amendments, and cross-references. A user who needs to answer a legal question must search through long PDFs, identify the correct Act, locate the correct section, and verify the extracted text from a reliable source. This process is time-consuming and error-prone, especially when the user does not know the exact legal wording.

Traditional keyword search can return relevant-looking documents, but it usually does not provide section-aware legal answers. For example, a question about director duties should retrieve Section 166 of the Companies Act, 2013, not merely any section containing the word director. A reliable legal research system therefore requires structured extraction, semantic retrieval, citation traceability, and evidence-grounded answer generation.

## 1.2 Motivation

The motivation for this project came from the limitations observed in basic document search and earlier legal AI prototypes. Many systems produce fluent answers without showing the exact legal source. In legal research, unsupported answers are not acceptable because the user must verify the provision and citation. This project focuses on evidence-backed legal research rather than black-box generation.

During Phase-1, the project began as a smaller legal search pipeline. In Phase-2, the corpus increased to 95 Acts, the retrieval pipeline was moved to GPU-backed embeddings, a multi-agent architecture was added, citations were improved, and benchmark evaluation was introduced.

## 1.3 Objectives

The objectives of the project are:

1. Extract structured legal text from raw PDF statutes.
2. Preserve Act name, section number, title, source file, page range, and official law links.
3. Build a semantic vector index over legal sections and chunks.
4. Use GPU-backed embeddings to improve indexing and query-time retrieval.
5. Implement a Supervisor, Research, Compliance, and Summarizer agent architecture.
6. Generate grounded answers with confidence score, risk level, and citations.
7. Support rule generation and compliance analysis.
8. Provide Streamlit tabs for overview, search, data preparation, rules, evaluation, and architecture.
9. Compare the proposed model against previous baseline systems.
10. Support isolated custom workspace pipelines without affecting the main 95-Act corpus.

## 1.4 Scope

The current Phase-2 scope focuses on Indian central Acts available as PDFs. The system is intended for legal research assistance and academic demonstration. It does not replace professional legal advice. The active corpus contains 95 Acts across corporate law, general legal research, and digital law.

## 1.5 Phase-2 Achievements

The Phase-2 implementation achieved a 95-Act active corpus, 7601 extracted sections, 7516 searchable sections, 13520 indexed chunks, CUDA-backed sentence-transformer embeddings, multi-agent query handling, compliance analysis, confidence scoring, rule generation, custom workspace pipelines, and benchmark comparison.

## 1.6 Evolution from Earlier Reviews

The project started in Phase-1 under the broader title **Intelligent Legal Research and Autonomous Compliance System Using Agentic AI**. The original idea was to design an AI-driven legal research and compliance platform that could help corporates, law firms, legal professionals, students, and common users understand laws and identify compliance gaps. The earlier review documents emphasized that the legal industry faces fragmented regulations, frequent amendments, complex compliance requirements, and high manual effort. These points became the foundation of the Phase-2 implementation.

In the initial stage, the project focused on feasibility, use cases, literature survey, and system planning. The Phase-1 Review-1 presentation identified the need for legal research, regulatory monitoring, compliance mapping, and citation-backed answers. It also proposed a timeline where Phase-1 would focus on background study and problem definition, while Phase-2 would focus on architecture design, dataset collection, preprocessing, semantic search, and prototype implementation.

The Phase-1 End Semester Assessment further refined the project objectives. It mentioned the need to build an AI-based legal research and compliance system for Indian law, enable context-aware semantic search, generate legal summaries with verified citations, automate compliance checks, build an India-centric legal dataset, and implement a multi-agent workflow. These goals directly map to the current Phase-2 system. The current implementation includes a structured Indian-law corpus, semantic search, verified citations, compliance analysis, rule generation, and multi-agent orchestration.

Phase-2 work transformed the idea from a concept into a functional system. Instead of depending only on generic LLM responses, the system now performs deterministic extraction, vector indexing, evidence retrieval, compliance analysis, and benchmark comparison. This progression shows how review feedback was converted into concrete engineering deliverables.

## 1.7 Relation to Previous Work

Previous legal AI systems generally fall into four categories: legal language models, retrieval-augmented generation systems, compliance checking systems, and multi-agent systems. Each category contributes useful ideas, but each also has limitations.

Legal language models such as LEGAL-BERT show that domain-specific pretraining improves performance on legal NLP tasks. However, many such models are trained on Western legal corpora and may not directly support Indian central Acts. Contract datasets such as CUAD are valuable for clause extraction but focus mainly on commercial contracts rather than statutes. Legal retrieval benchmarks such as COLIEE demonstrate the value of hybrid retrieval and entailment, but they do not fully represent the workflow of Indian statutory research.

Retrieval-Augmented Generation reduces hallucinations by grounding answers in retrieved documents. However, RAG systems depend heavily on the quality of the indexed corpus. If the corpus is poorly extracted, the generated answer will still be weak. This project therefore prioritizes legal preprocessing and section-level metadata before answer generation.

Automated compliance checking research shows that rule-based, machine-learning, and hybrid methods can improve speed and consistency in regulated domains. However, formalizing rules manually is expensive. The current project adds both fast deterministic rule generation and optional LLM-based rule generation so the compliance layer can be created from extracted sections.

Multi-agent systems show that dividing work among specialized agents can improve task decomposition and reduce hallucination risk. The project applies this idea through Supervisor, Research, Compliance, and Summarizer agents. Unlike a general multi-agent chatbot, the agents in this system are grounded in retrieved legal evidence and rule-engine outputs.

## 1.8 Real-World Relevance

The system has practical relevance because legal research is required by many user groups. Students and researchers need to understand laws quickly. Legal professionals need to find correct provisions with citations. Corporates need to monitor compliance obligations and identify regulatory risks. Startups and small businesses need accessible explanations of laws without manually reading long statutes. Universities and academic institutions can use such a system for teaching legal informatics, AI governance, and compliance automation.

The project also aligns with the growing LegalTech market. Organizations increasingly need tools that reduce manual legal research time, improve compliance readiness, and provide traceable evidence. A system that combines legal retrieval, citation verification, and compliance analysis can become useful for law firms, compliance teams, corporate legal departments, and educational institutions.

## 1.9 Feasibility

The project is technically feasible because it uses open-source and locally runnable technologies such as Python, Streamlit, PyMuPDF, EasyOCR, sentence-transformers, FAISS, and Ollama. It is operationally feasible because users interact through a web interface and do not need to understand the backend scripts. It is economically feasible because the system can run on a laptop using local datasets and open-source components. It is legally and ethically feasible because the system emphasizes citation-backed outputs and does not claim to replace professional legal advice.

The main feasibility challenge is accuracy. Legal systems require correctness, and a wrong legal answer can be harmful. The project mitigates this risk by grounding answers in retrieved sections, displaying citations, showing confidence scores, preserving source links, and allowing users to open the cited law.

## 1.10 Expected Deliverables

The expected Phase-2 deliverables include:

1. A structured legal corpus generated from raw statute PDFs.
2. A GPU-backed vector database for semantic legal search.
3. A multi-agent legal research pipeline.
4. Compliance analysis with confidence score and risk level.
5. A Streamlit UI for search, data preparation, rules, evaluation, and architecture.
6. Hyperlinked citations and local PDF access.
7. A custom workspace pipeline for isolated experiments.
8. A benchmark comparison report.
9. Project report and ESA presentation content.
10. A clear Phase-3 roadmap.

## 1.11 Suggestions and Progress from Previous Reviews

The Phase-2 ESA template expects the report and presentation to mention suggestions from earlier reviews and show the progress made on them. Based on the previous review documents, the major expectations were a well-defined problem statement, high-level design, data preprocessing, base model implementation, individual contribution, and real-world relevance.

The project addressed these expectations as follows:

| Review Expectation | Phase-2 Progress |
|---|---|
| Well-defined legal AI problem statement | Defined the problem as evidence-backed legal research and compliance analysis over Indian Acts |
| High-level system architecture | Implemented Supervisor, Research, Compliance, and Summarizer agents |
| Data preprocessing | Built PDF extraction, OCR fallback, section detection, cleaning, and JSON structuring |
| Base model implementation | Built semantic search using sentence-transformer embeddings and vector index |
| Citation-backed answers | Added grounded citations, official source links, and local PDF access |
| Compliance automation | Added compliance rule generation, risk level, obligations, and matched rules |
| Evaluation | Added benchmark comparison against legacy and RAG baselines |
| Review-ready UI | Built Streamlit tabs for overview, search, data prep, rules, evaluation, and architecture |

This progress shows that the project moved beyond planning and achieved an implementation-ready Phase-2 prototype. The current system is not only a conceptual architecture; it has working extraction, indexing, search, multi-agent response, compliance analysis, and evaluation.

## 1.12 Literature Survey Summary

The earlier PPTs included a literature survey covering legal language models, legal retrieval, contract datasets, compliance checking, and multi-agent systems. The following summary connects that survey to the current implementation.

### 1.12.1 LEGAL-BERT

LEGAL-BERT demonstrates that models pretrained on legal text can outperform general-purpose language models on legal NLP tasks. Its strength is domain adaptation. However, most legal-domain models are trained on Western legal corpora and are not directly optimized for Indian central Acts. This project addresses that gap by creating an Indian-law corpus from official Indian Acts and using retrieval over that corpus.

### 1.12.2 Retrieval-Augmented Generation

RAG combines a retriever with a generator and reduces hallucination by grounding responses in external documents. The project uses this idea but adapts it for legal research. Instead of retrieving arbitrary documents, it retrieves structured legal sections with citations. The final answer is therefore grounded in Act, section, title, source file, and page metadata.

### 1.12.3 CUAD and Contract Review Datasets

CUAD is an expert-annotated contract review dataset useful for clause extraction and contract analysis. Its limitation is that it focuses mainly on contracts, not statutory legal research. The present project focuses on Indian Acts, which require section detection, statute-level citations, and compliance interpretation.

### 1.12.4 Automated Compliance Checking

Automated compliance checking research shows that hybrid systems combining rules and machine learning can improve consistency and reduce manual effort. The project uses this insight by adding a Rule Engine and compliance rule generation. The Compliance Agent uses retrieved evidence and generated rules to identify risk level, obligations, and penalties.

### 1.12.5 Legal Information Retrieval

Legal information retrieval research shows that legal search benefits from hybrid ranking, domain-specific embeddings, and structured evaluation. The project applies these ideas through vector search, keyword/Act-aware reranking, and benchmark metrics such as Act match rate, Section hit@5, Recall, and MRR.

### 1.12.6 Multi-Agent Systems

Recent multi-agent AI research shows that specialized agents can improve task decomposition and reduce errors compared with one monolithic model. The project applies this principle by separating query routing, evidence retrieval, compliance analysis, and summarization into different agents.

## 1.13 Critical Assessment of Existing Systems

Existing legal AI systems provide useful foundations, but they also have limitations. Legal language models improve legal classification and extraction, but they may not know current Indian statutes unless the corpus is included. RAG systems reduce hallucination, but they depend on the quality of the vector database. Compliance checking systems improve automation, but manual rule formalization can be slow. Multi-agent systems improve task decomposition, but they require grounding to avoid coordinated hallucination.

The present project combines the strengths of these approaches while addressing some limitations. It builds an Indian-law corpus, uses structured extraction, retrieves section-level evidence, applies reranking, adds compliance analysis, and evaluates the system using measurable metrics.

# Chapter 2: Problem Definition

## 2.1 Problem Statement

Legal researchers, students, and professionals need a reliable way to retrieve statutory provisions from large legal corpora. Manual PDF reading is slow and difficult. Keyword search often returns incomplete or irrelevant sections. LLM-only systems may generate answers that sound correct but are not grounded in actual legal provisions. Therefore, there is a need for a legal AI system that can extract legal documents into structured sections, retrieve relevant provisions semantically, analyze compliance context, and produce answers with verifiable citations.

The problem can be stated as follows:

**To design and implement a local multi-agent legal research system that extracts structured legal text from raw Indian Acts, builds a GPU-backed semantic search index, retrieves relevant provisions for user queries, performs compliance analysis, and presents grounded answers with confidence, risk level, citations, and evaluation comparison.**

## 2.2 Challenges

The project addresses several technical and domain-specific challenges:

1. Raw legal PDFs contain inconsistent formatting.
2. Some documents contain scanned or weak-text pages requiring OCR fallback.
3. Section headers may be confused with table-of-contents entries.
4. Amendment fragments may look like valid sections.
5. Long sections must be chunked without losing citation metadata.
6. Retrieval must prioritize correct Act and section.
7. Compliance analysis must remain grounded in evidence.
8. The system must run fast enough for a live review demo.
9. Custom experiments must not overwrite the main corpus.

## 2.3 Need for Multi-Agent Architecture

A single retrieval model is not sufficient for the full workflow. Legal question answering requires separate responsibilities: retrieving law, interpreting evidence, checking compliance risk, and summarizing a response. The project therefore uses a multi-agent architecture. The Supervisor Agent coordinates the workflow. The Research Agent retrieves legal evidence. The Compliance Agent checks obligations, penalties, risk level, and matched rules. The Summarizer Agent produces the final answer.

## 2.4 Expected Outcome

The expected system outcome is a local web application where the user can build legal datasets, create isolated workspaces, ask legal questions, receive structured answers, view confidence and risk level, inspect compliance analysis, open legal citations, and compare model performance with baselines.

## 2.5 User Groups

The project considers multiple user groups:

1. **Law students and researchers:** They need quick access to statutory sections, summaries, and citations for academic work.
2. **Legal professionals:** They need reliable source-backed retrieval to support case preparation and legal drafting.
3. **Corporate compliance teams:** They need to identify obligations, penalties, and possible compliance risks.
4. **Startups and small businesses:** They need plain-language guidance on applicable legal provisions.
5. **Universities and institutions:** They can use the tool for teaching legal informatics, AI-based research, and compliance automation.
6. **General users:** They can use the system to understand rights, obligations, and statutory provisions at a basic research level.

Different user groups have different expectations. A student may value explanation, while a compliance officer may value risk level and obligations. The multi-agent design helps support these different needs by separating research, compliance, and summarization.

## 2.6 Use Cases

### 2.6.1 General Legal Research

A user can ask a question such as "What provisions apply to registration of documents under the Registration Act 1908?" The system retrieves relevant sections, prepares a structured answer, and shows citations. This reduces the need to manually search through the entire Act.

### 2.6.2 Corporate Law Research

A user can ask "What does the Companies Act say about duties of directors?" The system retrieves Section 166 and explains duties such as acting in good faith, exercising due care, avoiding conflicts of interest, and not gaining undue advantage. The answer is grounded in the retrieved Companies Act sections.

### 2.6.3 Compliance Risk Review

A user can enter a scenario such as "A company director failed to disclose interest in a related party transaction. What provisions may apply?" The system retrieves relevant provisions, identifies risk level, displays compliance summary, and shows matched rules if available.

### 2.6.4 Digital Law Research

The system can answer questions related to digital law, cyber law, Aadhaar, data protection, and information technology. This is useful because digital compliance has become important for companies and institutions.

### 2.6.5 Custom Dataset Experiment

A user can create a workspace containing only selected Acts. This allows testing a smaller corpus without changing the main 95-Act system. This use case is useful during review demonstrations, development, and debugging.

## 2.7 Functional Requirements

The functional requirements are:

1. The system shall extract text from raw legal PDFs.
2. The system shall detect and structure legal sections.
3. The system shall preserve source metadata and official links.
4. The system shall build a vector index using embeddings.
5. The system shall use GPU where available for embedding generation.
6. The system shall support user queries through a web interface.
7. The system shall retrieve relevant legal evidence.
8. The system shall generate final answers using multi-agent flow.
9. The system shall display confidence score and risk level.
10. The system shall generate and display compliance rules.
11. The system shall support custom isolated workspaces.
12. The system shall compare model performance against baselines.

## 2.8 Non-Functional Requirements

The non-functional requirements are:

1. **Reliability:** The system should not generate unsupported answers when evidence is missing.
2. **Traceability:** Every answer should be linked to retrieved citations.
3. **Performance:** Query response should be practical for live demonstration.
4. **Maintainability:** Modules should be separated into extraction, retrieval, agents, rules, evaluation, and UI.
5. **Portability:** The system should run locally on a Windows laptop.
6. **Usability:** The UI should be understandable for faculty review and non-technical users.
7. **Extensibility:** New Acts should be added through manifest and raw PDF folders.
8. **Safety:** The project should clarify that outputs are research assistance, not legal advice.

## 2.9 Risk Analysis

The project has technical and domain risks. The first risk is extraction error. If a PDF is scanned or poorly formatted, native extraction may fail. OCR fallback reduces this risk. The second risk is retrieval error. Semantic search may retrieve related but legally incorrect provisions. Act-aware reranking reduces this risk. The third risk is hallucination. Multi-agent summarization may produce unsupported statements if not grounded. The system reduces this by using retrieved evidence and citations.

Another risk is performance. LLM-based rule generation can be slow. The project addresses this by adding fast deterministic rule generation for demos. A final risk is accidental dataset overwrite. The custom workspace pipeline solves this by keeping experimental pipelines separate from the active corpus.

# Chapter 3: HLD Document as per Guidelines

## 3.1 High-Level Architecture

The high-level design is organized into five layers:

1. **Data Layer:** raw legal PDFs, manifest CSV, extracted JSON, source links.
2. **Preprocessing Layer:** PDF extraction, OCR fallback, section detection, text cleaning.
3. **Retrieval Layer:** chunking, embeddings, vector database, reranking.
4. **Agent Layer:** Supervisor, Research, Compliance, Summarizer, Rule Engine.
5. **Application Layer:** Streamlit UI, CLI tools, evaluation reports, custom workspaces.

## 3.2 Architecture Workflow

The workflow is:

1. Raw PDFs are stored in `datasets/raw`.
2. Manifest rows define Act metadata and official source links.
3. The extraction pipeline creates section-level legal JSON.
4. The vector build pipeline chunks legal sections.
5. Sentence-transformer embeddings are generated using CUDA when available.
6. The vector index and metadata are saved.
7. The user asks a question in the UI.
8. The Supervisor Agent coordinates the query.
9. The Research Agent retrieves relevant evidence.
10. The Compliance Agent evaluates risk, obligations, penalties, and matched rules.
11. The Summarizer Agent creates the final response.
12. The UI displays the answer, confidence score, risk level, compliance analysis, citations, and benchmark snapshot.

## 3.3 Main Components

The system contains the following components:

| Component | Purpose |
|---|---|
| Streamlit UI | Main user interface |
| Legal Pipeline | Extracts structured sections from PDFs |
| Vector DB Builder | Creates semantic search index |
| Query System | Performs semantic search and reranking |
| Supervisor Agent | Routes and coordinates the workflow |
| Research Agent | Retrieves evidence and citations |
| Compliance Agent | Performs risk and obligation analysis |
| Summarizer Agent | Produces final answer |
| Rule Engine | Loads and matches generated compliance rules |
| Evaluation Suite | Compares proposed model with baselines |

## 3.4 Dataset Organization

The project dataset is organized as follows:

| Path | Purpose |
|---|---|
| `datasets/raw` | Raw PDF Acts |
| `datasets/legal_texts` | Extracted active legal JSON |
| `datasets/vector_db` | Active vector index |
| `datasets/compliance_rules` | Active generated rules |
| `datasets/baseline` | Restored legacy baseline |
| `datasets/workspaces/<name>` | Isolated custom pipelines |
| `reports` | Evaluation outputs |

This design protects the main 95-Act corpus from accidental overwrites when a user creates a smaller experiment.

# Chapter 4: System Design

## 4.1 Data Preparation Design

The preprocessing system starts from raw PDFs. It extracts native text using PDF parsing. If a page has weak or missing text, OCR fallback is used. The extracted text is normalized and divided into sections using legal-section patterns. Each section is stored with metadata such as law name, law code, section number, title, text, source file, page range, and official source URL.

## 4.2 Vector Index Design

The vector pipeline performs section filtering, chunking, embedding generation, and vector persistence. Long sections are split into smaller semantic chunks. Each chunk keeps its source metadata so final citations can be traced back to the exact Act, section, source file, page range, and official source link.

The embedding backend prefers sentence-transformers on CUDA. If CUDA or the transformer stack is unavailable, the project keeps safe fallbacks so the system can still run.

## 4.3 Query Design

At query time, the system encodes the user question using the same embedding backend used during vector build. The query embedding is searched against the vector index. Results are reranked using semantic similarity, Act alias match, section number match, title overlap, keyword overlap, and legal phrase matching.

The query system also caches query embeddings. This improves repeated queries and makes the evaluation suite faster because the RAG baseline and proposed model often encode the same query.

## 4.4 Multi-Agent Design

| Agent | Responsibility |
|---|---|
| Supervisor Agent | Routes query and coordinates workflow |
| Research Agent | Retrieves evidence and citations |
| Compliance Agent | Determines risk, obligations, penalties, and rule matches |
| Summarizer Agent | Creates final structured legal answer |
| Rule Engine | Loads and validates generated compliance rules |

## 4.5 Compliance Design

Compliance analysis is based on retrieved legal evidence, generated compliance rules, risk keywords, penalties, obligations, and matched legal sections. The UI displays compliance only once to avoid repeated text. The Search tab shows confidence score, risk level, compliance summary, legal answer, benchmark snapshot, and citations.

## 4.6 Custom Workspace Design

The custom workspace pipeline allows the user to build a smaller searchable dataset without changing the main active corpus. Each workspace is stored under `datasets/workspaces/<workspace_name>` and contains its own legal texts, vector database, compliance rules, and summary file.

The recommended mode is `reuse`, which copies already extracted JSON from the active corpus and builds a separate GPU-backed index. This is much faster than extracting PDFs again.

## 4.7 Evaluation Design

The evaluation suite compares three systems:

1. **Legacy Baseline:** previous baseline index.
2. **RAG Baseline:** retrieval-only active index without the full proposed reranking/compliance workflow.
3. **Proposed Multi-Agent:** act-aware retrieval with multi-agent reasoning and compliance context.

The metrics are Act match rate, Section hit@5, Recall@5, Recall@10, Mean Reciprocal Rank, citation correctness rate, and grounded answer rate.

## 4.8 Design Details as per ESA Format

### 4.8.1 Novelty

The novelty of the project lies in combining multiple legal AI components into one working local system. Many prototypes focus only on search or only on summarization. This project includes legal extraction, GPU-backed retrieval, multi-agent orchestration, compliance analysis, rule generation, source-linked citations, isolated workspace creation, and model comparison.

The system is also tailored toward Indian central Acts. The corpus is built from Indian legal PDFs rather than relying only on foreign legal datasets. This improves relevance for Indian law research and makes the project more aligned with the local legal context.

### 4.8.2 Innovativeness

The project is innovative because it treats legal research as an evidence pipeline rather than a single chatbot response. The system first extracts structured sections, indexes them, retrieves evidence, checks compliance context, and then generates the final answer. This layered approach makes the output more transparent.

The custom workspace feature is also an important innovation in the project. It allows a user to create a separate pipeline for a small subset of Acts without damaging the main validated corpus. This makes experimentation safer and faster.

### 4.8.3 Interoperability

The system is designed as a collection of interoperable modules. Extraction outputs JSON. The vector builder consumes JSON. The query system consumes vector metadata. The multi-agent system consumes query results. The UI interacts with all modules through script calls and internal Python classes. Because each module has clear input and output files, the system can be extended without rewriting the entire project.

### 4.8.4 Performance

Performance was improved in multiple ways. The embedding model uses CUDA when available. The query system caches query embeddings. The Streamlit app loads the multi-agent system only when the user runs a query. Rule generation defaults to a fast deterministic mode. Custom workspaces use reuse mode to avoid repeated PDF extraction.

These optimizations are important because the project is intended to run locally on a laptop during review. The system must be fast enough for a live demo while still supporting a large corpus.

### 4.8.5 Security and Ethical Considerations

The system is local-first and does not require uploading legal documents to an external cloud service for the main retrieval workflow. This reduces data exposure. The system also emphasizes that outputs are for research assistance and not a substitute for legal advice. Citations are shown so that users can verify the answer.

Ethically, the project avoids presenting generated text as unquestionable truth. It shows confidence, risk level, and evidence. If relevant provisions are not retrieved, the system should not invent a legal conclusion.

### 4.8.6 Reliability

Reliability is supported through deterministic preprocessing, metadata preservation, error logs, build summaries, and benchmark evaluation. The system includes fallback behavior for embedding backends and handles missing datasets more safely. The Streamlit UI also separates the active dataset from experimental workspaces to prevent accidental corruption of the main corpus.

### 4.8.7 Maintainability

The project is maintainable because responsibilities are separated across scripts. For example, `legal_pipeline.py` handles extraction, `build_vectorDB.py` handles indexing, `query.py` handles retrieval, `multi_agent_system.py` handles agent flow, `rules_generation.py` handles rules, and `app.py` handles the interface. This separation makes it easier to debug, test, and extend.

### 4.8.8 Portability and Resource Utilization

The project runs on a Windows laptop using a Python virtual environment. GPU acceleration is used when available, but CPU fallback is retained. The project uses GPU for the most computationally heavy embedding operations. It does not force every task onto GPU because some tasks, such as manifest syncing and JSON file operations, are file-I/O bound. This balanced approach improves performance while keeping the system stable.

## 4.9 Technology Selection

The technology choices were made based on local execution, availability, and suitability for legal text processing.

| Technology | Reason for Selection |
|---|---|
| Python | Strong ecosystem for NLP, PDF processing, and AI pipelines |
| Streamlit | Fast development of interactive web interface |
| PyMuPDF | Reliable PDF text extraction |
| EasyOCR | OCR fallback for weak-text pages |
| Sentence-Transformers | Semantic embeddings for legal text retrieval |
| CUDA / PyTorch | GPU acceleration for embeddings |
| FAISS / NumPy | Vector similarity search and fallback support |
| Ollama | Optional local LLM support |
| JSON / CSV | Transparent storage for corpus, metadata, and evaluation |

## 4.10 Comparison with Earlier Pipeline

The earlier pipeline was closer to a basic semantic search system. It focused on extracting text and retrieving relevant chunks. The current Phase-2 system adds major improvements:

1. A larger 95-Act corpus.
2. Multi-agent architecture.
3. Compliance analysis.
4. Confidence and risk scoring.
5. Hyperlinked citations.
6. Custom workspace pipelines.
7. Evaluation against baselines.
8. Faster rule generation.
9. GPU-backed embeddings.
10. Clear UI explanation for review.

This makes the current system more complete and easier to present as a capstone project.

# Chapter 5: Implementation and Pseudocode

## 5.1 Implementation Overview

The implementation is divided into independent modules:

| File | Purpose |
|---|---|
| `app.py` | Streamlit user interface |
| `scripts/legal_pipeline.py` | PDF extraction and section structuring |
| `scripts/build_vectorDB.py` | Chunking, embedding generation, vector index creation |
| `scripts/query.py` | Semantic search and reranking |
| `scripts/multi_agent_system.py` | Multi-agent orchestration |
| `scripts/rule_engine.py` | Rule loading and compliance matching |
| `scripts/rules_generation.py` | Fast or LLM-based compliance rule generation |
| `scripts/workspace_pipeline.py` | Isolated custom workspace pipeline |
| `scripts/evaluate_models.py` | Benchmark comparison |
| `scripts/restore_baseline.py` | Restore baseline dataset from zip |
| `scripts/sync_expansion_manifest.py` | Add downloaded expansion PDFs into manifest |

## 5.2 Extraction Pipeline Pseudocode

```text
Input: raw PDFs, acts_manifest.csv
Output: structured legal JSON

for each target PDF:
    load manifest metadata
    extract native page text
    if page text is weak:
        apply OCR fallback
    remove headers, footers, and TOC-like noise
    detect section headings
    collect section body until next section
    validate section text
    attach metadata and source links
    save law JSON
write build summary and error log
```

## 5.3 Vector Index Pseudocode

```text
Input: extracted legal JSON
Output: vector database and metadata

load all legal JSON files
for each valid section:
    split long text into chunks
    preserve Act, section, title, page, and source URL
select embedding backend:
    if CUDA available:
        use sentence-transformers on GPU
    else:
        use CPU or fallback hashing backend
encode all chunks
build vector index
save metadata, embeddings, and build summary
```

## 5.4 Query Pseudocode

```text
Input: user query
Output: ranked legal evidence

load vector metadata and index
encode query using same backend as index
reuse cached query vector if query was already encoded
search vector index for candidate chunks
detect Act mentions and section mentions in query
rerank results using semantic score and legal metadata
return top-k grounded evidence records
```

## 5.5 Multi-Agent Pseudocode

```text
Input: user legal query
Output: final legal answer

Supervisor Agent receives query
Research Agent retrieves evidence from vector database
Research Agent prepares citations
Compliance Agent checks evidence against rule engine
Compliance Agent computes risk level, confidence score, matched rules, obligations, and penalties
Summarizer Agent builds final structured answer
UI displays executive summary, compliance, answer, benchmark snapshot, and citations
```

## 5.6 Rule Generation Pseudocode

```text
Input: selected dataset and section limit
Output: compliance_rules.json

load selected legal sections
filter compliance-relevant sections
if mode is fast:
    extract obligation sentence using legal keywords
    extract penalty sentence using penalty keywords
    assign risk level deterministically
else if mode is llm:
    send section to Ollama
    parse JSON rule response
normalize rule fields
save compliance rules and summary
```

Fast mode was added because repeated LLM calls made rule generation slow during review demos. LLM mode remains available for richer rule extraction when time permits.

## 5.7 Custom Workspace Pseudocode

```text
Input: workspace name, mode, limit, optional law filter
Output: isolated workspace dataset

create datasets/workspaces/<name>
select matching Acts from manifest
if mode is reuse:
    copy existing extracted JSON from active corpus
else:
    extract selected PDFs from raw documents
build separate vector index using device=auto
write workspace_summary.json
allow sidebar selection as workspace:<name>
```

## 5.8 Evaluation Pseudocode

```text
Input: legal_eval_set.jsonl
Output: model_comparison.json and model_comparison.csv

load benchmark queries
for each model:
    run all queries
    compare top results against expected Act and sections
    compute act match, section hit, recall, MRR, citation correctness
write JSON and CSV reports
display comparison in UI
```

## 5.9 Current Corpus Statistics

| Metric | Value |
|---|---:|
| Acts processed | 95 |
| Extracted sections | 7601 |
| Searchable sections | 7516 |
| Indexed chunks | 13520 |
| OCR fallback pages | 84 |
| Embedding backend | sentence-transformers |
| Embedding device | cuda |

## 5.10 Benchmark Results

| Model | Act Match | Section Hit@5 | MRR |
|---|---:|---:|---:|
| Legacy Baseline | 0.00% | 0.00% | 0.0000 |
| RAG Baseline | 68.33% | 40.00% | 0.3183 |
| Proposed Multi-Agent | 96.67% | 80.00% | 0.6892 |

The proposed model performs better because it combines semantic retrieval with act-aware reranking and multi-agent evidence synthesis.

## 5.11 Individual Contribution

| Member | Module | Work Done |
|---|---|---|
| PES2UG23CS303 | Data Pipeline | Extraction, OCR fallback, preprocessing, structuring legal text |
| PES2UG23CS293 | Retrieval + Compliance | Embeddings, vector search, reranking, compliance validation |
| PES2UG23CS315 | Multi-Agent Architecture | Supervisor, Research, Compliance, Summarizer agents |
| PES2UG23CS281 | UI & System Integration | Streamlit interface, integration, testing, issue fixing |

## 5.12 Detailed Module Explanation

### 5.12.1 Legal Corpus Preparation Module

The legal corpus preparation module is responsible for converting raw statutory PDFs into a structured dataset that can be used by downstream retrieval and reasoning components. This module is important because the quality of the final answer depends directly on the quality of the extracted legal text. If the section boundaries are incorrect, then the retrieval model may index incomplete or unrelated chunks. If page numbers are not preserved, the citation system cannot provide reliable source verification.

The module begins with a manifest file that maps each PDF to its law name, law code, category, source domain, official source URL, and expected filename. The manifest is useful because filenames alone are not enough to preserve legal identity. For example, different downloaded Acts may have inconsistent file names, but the manifest provides a stable law code for indexing and citation.

The extraction pipeline uses native PDF text extraction first. This is faster and usually more accurate than OCR for text-based PDFs. OCR fallback is used only when a page has weak native text. This design avoids unnecessary OCR computation and makes the pipeline more efficient. The extraction pipeline also skips table-of-contents-like pages where possible, because those pages often contain section numbers and titles that can be mistaken for actual legal provisions.

After text extraction, the pipeline detects section headers using legal patterns. Indian Acts often contain numbered sections such as 1, 2, 3A, 43A, and 166. The system groups the body text under each detected section until the next section begins. Each section is then cleaned, validated, and saved with metadata.

The final output of this module is a set of JSON files under `datasets/legal_texts`. Each JSON file corresponds to one Act and contains section-level entries. This format makes the dataset easy to inspect, debug, index, and reuse in custom workspaces.

### 5.12.2 Vector Indexing Module

The vector indexing module converts structured legal sections into searchable embeddings. Legal sections can be long, so the system splits them into smaller chunks before embedding. Chunking improves retrieval because a query usually matches a specific part of a section rather than the entire Act.

Each chunk stores both text and metadata. The metadata includes law name, law code, section number, title, page range, source file, and official source link. This is necessary because a vector database only retrieves vectors and IDs; without metadata, the system would not be able to show meaningful citations.

The embedding backend uses sentence-transformers when available. In the current Phase-2 setup, embeddings are generated on CUDA using the NVIDIA RTX 3050 laptop GPU. This improves vector build speed and allows the system to handle a larger corpus. The project also includes safe fallbacks. If CUDA or transformer dependencies fail, the system can use CPU or hashing-based embeddings to remain runnable.

The active vector database contains 13520 indexed chunks. The build summary records the embedding backend, embedding device, vector backend, number of chunks, and skipped sections. This makes the system transparent during review because the user can verify whether the index was actually built using GPU.

### 5.12.3 Query and Reranking Module

The query module retrieves candidate chunks from the vector database. It first encodes the user query and searches for semantically similar chunks. However, semantic similarity alone is not enough for legal research. A semantically similar chunk from the wrong Act can be misleading. Therefore, the project adds legal-aware reranking.

The reranking layer checks whether the query mentions a specific Act, legal alias, or section number. If the query mentions the Companies Act, the system gives priority to chunks from the Companies Act. If the query mentions Section 166, the system boosts that section. It also considers title overlap and keyword overlap.

This improves answers for practical legal queries. For example, the query "What does the Companies Act say about duties of directors?" should return Section 166, not general board-related provisions. The reranking module helps the system place Section 166 at the top.

The query system also includes a query-vector cache. This means if the same query is encoded again, the system can reuse the vector instead of recomputing it. This is useful in evaluation because multiple baselines may run the same query.

### 5.12.4 Multi-Agent Orchestration Module

The multi-agent module transforms the project from a simple retrieval system into a coordinated legal research pipeline. The Supervisor Agent acts as the controller. It receives the user query and coordinates the Research Agent, Compliance Agent, and Summarizer Agent.

The Research Agent retrieves evidence from the vector database. It does not produce unsupported answers. Instead, it gathers citations and evidence chunks. The Compliance Agent then examines the evidence for obligations, penalties, risk signals, and matched rule records. The Summarizer Agent uses these outputs to create a final answer.

This structure improves explainability because each part of the output can be traced to a responsible component. The UI can show confidence score, risk level, compliance summary, legal answer, and citations separately. This is better than a single black-box model response.

### 5.12.5 Compliance Rule Engine

The compliance rule engine stores reusable legal rules extracted from sections. The rule format contains rule ID, law name, related section, requirement, violation condition, penalty, risk level, and citation metadata.

Originally, rule generation using an LLM was slow because each section required a separate model call. In the current version, fast deterministic rule generation was added. Fast mode identifies compliance-relevant sentences using legal keywords such as "shall", "must", "liable", "punishable", "penalty", and "fine". It extracts likely obligations and penalties and assigns a risk level. This makes rule generation practical during demos.

LLM mode remains available for deeper extraction when time permits. This hybrid design balances speed and quality. During a review, fast mode can show that the rule engine works. During offline processing, LLM mode can be used for richer rule generation.

### 5.12.6 Streamlit Interface Module

The Streamlit interface is divided into six tabs: Overview, Search, Data Prep, Rules, Evaluation, and Architecture. The Overview tab shows corpus statistics and GPU/index information. The Search tab runs multi-agent legal analysis. The Data Prep tab supports main-corpus maintenance and isolated workspace creation. The Rules tab generates and displays compliance rules. The Evaluation tab explains and runs benchmark comparison. The Architecture tab explains agent responsibilities.

The UI was improved to be presentation-friendly. It shows answer cards, confidence and risk cards, citation cards, benchmark metrics, and dataset paths. It also avoids showing raw internal logs unless an operation fails. This makes the demo easier to explain to faculty.

### 5.12.7 Custom Workspace Module

The custom workspace module solves an important project-management problem. If a user rebuilds the main active corpus with a small limit, the regular 95-Act corpus could be affected. To avoid this, custom pipelines are stored separately under `datasets/workspaces/<name>`.

The workspace supports two modes. Reuse mode copies existing extracted JSON from the active corpus and builds a separate vector index. Extract mode reprocesses selected PDFs from raw documents. Reuse mode is recommended because it is much faster.

After a workspace is created, the sidebar shows it as `workspace:<name>`. The user can then ask questions against that workspace without changing the active dataset. This is useful for experiments, demos, and debugging.

## 5.13 Testing and Verification

The project was verified using both CLI commands and UI workflows. The checks included syntax validation, fast rule generation, workspace query execution, GPU detection, active corpus count verification, and benchmark execution.

The active corpus verification confirmed:

- 95 Acts in the active build summary.
- 7601 extracted sections.
- 7516 searchable sections in vector metadata.
- 13520 indexed chunks.
- CUDA available on NVIDIA RTX 3050 6GB Laptop GPU.

Fast rule generation was tested on a workspace dataset and successfully generated rules without requiring the Ollama Python package at startup. This confirms that the fast rule path is independent of the slow LLM path.

Benchmark evaluation was run successfully and generated `model_comparison.json` and `model_comparison.csv`. The benchmark completed with the proposed model outperforming both baselines.

## 5.14 Error Handling and Reliability

Several reliability improvements were made during Phase-2. The vector system checks embedding dimensions before search to prevent matrix mismatch errors. The app avoids changing Streamlit widget state after widget creation, preventing dataset-selector runtime errors. The baseline restore workflow uses a configurable zip path instead of assuming a fixed location. The rule generator now avoids importing Ollama unless LLM mode is selected.

The project also keeps build summaries and error logs. These files help diagnose whether extraction, indexing, or rule generation failed. For example, `_build_errors.json` records extraction failures, while `build_summary.json` records vector backend and embedding device details.

## 5.15 Limitations

The current system has some limitations. It is a research prototype and not a substitute for a legal professional. Exact section-level PDF opening may still depend on PDF page numbering and browser behavior. OCR-heavy documents can still introduce extraction noise. LLM-based rule generation is slower than deterministic rule generation. Some remaining planned Acts were not downloaded and are therefore not part of the active 95-Act corpus.

Despite these limitations, the system demonstrates a strong Phase-2 foundation. It supports a large local legal corpus, grounded citations, compliance analysis, GPU-backed retrieval, and measurable evaluation.

## 5.16 Discussion

The most important design decision in this project is to separate legal evidence retrieval from answer generation. Instead of asking a model to answer directly from memory, the system first retrieves legal provisions and then generates an answer based on those provisions. This reduces hallucination risk and improves citation quality.

The second important design decision is to use agents as functional modules rather than treating the system as a single chatbot. This makes the architecture easier to explain, test, and extend. Each agent has a clear role. The Research Agent retrieves evidence, the Compliance Agent analyzes risk, and the Summarizer Agent prepares the final answer.

The third important design decision is to provide custom workspaces. This allows the project to support experimentation without breaking the main demo system. During a review, this is especially useful because the main 95-Act corpus can remain stable while smaller pipelines are created for demonstration.

## 5.17 Project Progress Against Phase-2 ESA Expectations

The Phase-2 ESA template expects at least 20% implementation progress. The current project has progressed beyond a minimal prototype and includes multiple integrated modules. The following points summarize the implementation progress:

1. **Corpus Preparation:** Raw legal PDFs were collected and organized with manifest metadata.
2. **Extraction Pipeline:** Legal PDFs are converted into structured section-level JSON.
3. **Vector Indexing:** Legal sections are chunked and indexed for semantic retrieval.
4. **GPU Support:** Sentence-transformer embeddings run on CUDA when available.
5. **Multi-Agent Architecture:** Supervisor, Research, Compliance, and Summarizer agents are implemented.
6. **Compliance Engine:** Rule generation and rule matching are available.
7. **User Interface:** A Streamlit app supports search, data prep, rules, evaluation, and architecture explanation.
8. **Evaluation:** Baseline and proposed models are compared using benchmark metrics.
9. **Custom Workspaces:** Users can build separate experimental pipelines without affecting the main corpus.
10. **Report and Presentation:** ESA report and PPT content are prepared according to the template.

This level of implementation demonstrates that the project is not limited to research planning. It has working software components that can be executed, demonstrated, and evaluated.

## 5.18 Phase-Wise Timeline

The previous Review-1 PPT defined a phase-wise timeline. The updated timeline is:

| Phase | Weeks | Work |
|---|---|---|
| Phase-1 Initial Study | Weeks 1-2 | Background study of LegalTech, AI, RAG, and compliance automation |
| Phase-1 Problem Definition | Week 2 | Finalized problem statement and scope |
| Phase-1 Literature Survey | Weeks 3-5 | Studied LEGAL-BERT, RAG, CUAD, legal IR, compliance checking, and multi-agent systems |
| Phase-1 Review Preparation | Week 6 | Prepared initial architecture and feasibility study |
| Phase-2 Architecture | Weeks 7-8 | Designed multi-agent architecture, retrieval pipeline, and compliance engine |
| Phase-2 Dataset Work | Weeks 8-10 | Collected Acts, extracted PDFs, cleaned sections, built JSON corpus |
| Phase-2 Retrieval Implementation | Weeks 10-12 | Built vector database, embeddings, reranking, and query system |
| Phase-2 UI and Agents | Weeks 12-14 | Built Streamlit app, multi-agent flow, rules, citations, and evaluation |
| Phase-2 ESA | Current | Final report, presentation, demo, and benchmark explanation |
| Phase-3 Planned | Future | More Acts, richer evaluation, report export, better section-level citation |

## 5.19 Team-Wise Technical Effort

The project work was divided into four major layers so that each team member had a clear ownership area:

1. **Data Pipeline:** raw PDF organization, OCR fallback, extraction quality, and legal text structuring.
2. **Retrieval and Compliance:** embeddings, vector search, reranking, compliance validation, and rules.
3. **Multi-Agent Architecture:** Supervisor, Research, Compliance, and Summarizer agent design.
4. **UI and Integration:** Streamlit interface, backend integration, testing, environment repair, and demo flow.

This division matches the actual system architecture and makes the project easier to explain during the review. It also shows that the project is not a single-script implementation but a multi-module software system.

## 5.20 Real-World Application

The system can be applied in multiple real-world contexts:

1. **Law Firms:** Lawyers can use it to quickly identify statutory provisions and citations.
2. **Corporate Compliance:** Compliance teams can use it to detect obligations and possible risk areas.
3. **Startups:** Founders can use it to understand basic statutory requirements before consulting legal professionals.
4. **Academic Research:** Students can use it to study statutes and compare legal provisions.
5. **Government and Institutions:** Institutions can use it for legal education and public legal awareness.

The long-term product vision could be a LegalTech platform that supports subscription-based legal research, compliance monitoring, and policy mapping. However, the current capstone implementation remains an academic prototype.

## 5.21 Why the Proposed System is Better Than Baselines

The legacy baseline has limited coverage and weaker retrieval. The retrieval-only RAG baseline improves semantic matching but does not fully use act-aware reranking, compliance context, and multi-agent synthesis. The proposed model performs better because it combines:

1. better corpus coverage,
2. structured legal metadata,
3. semantic retrieval,
4. act-aware reranking,
5. compliance rule matching,
6. confidence and risk scoring,
7. grounded answer formatting.

This is reflected in the benchmark results where the proposed model achieves higher Act match, Section hit@5, and MRR.

# Chapter 6: Conclusion of Capstone Project Phase-2

The Phase-2 project successfully evolved from a legal retrieval prototype into a multi-agent legal research system. The system now supports a 95-Act corpus, structured legal extraction, GPU-backed embeddings, act-aware retrieval, compliance analysis, grounded citations, rule generation, custom workspace pipelines, and benchmark comparison.

The main contribution of this phase is the integration of multiple components into a usable local research workflow. The system does not simply generate answers; it retrieves evidence, validates context, computes confidence and risk, and gives the user access to the underlying legal source. This makes the output more transparent and suitable for academic demonstration.

The evaluation results show that the proposed multi-agent system performs better than the legacy baseline and retrieval-only RAG baseline. The custom workspace feature is also important because it allows experimentation without damaging the main validated corpus.

# Chapter 7: Plan of Work for Capstone Project Phase-3

The planned work for Phase-3 includes:

1. Add the remaining missing Acts to move closer to the full planned corpus.
2. Improve citation precision so local PDF links open closer to the exact section.
3. Add richer legal report generation from query outputs.
4. Expand the benchmark set with more corporate, general, and digital law queries.
5. Improve rule generation quality using a hybrid fast + LLM workflow.
6. Add domain filters for corporate, general, digital, criminal, property, tax, and regulatory law.
7. Add answer export to PDF or DOCX.
8. Perform more extensive testing on OCR-heavy and amendment-heavy Acts.

# Chapter 8: Bibliography / References

1. India Code, Digital Repository of Laws, Government of India.
2. Legislative Department, Government of India, List of Central Acts.
3. Securities and Exchange Board of India official Acts and Regulations portal.
4. Reserve Bank of India official regulatory and Act references.
5. Telecom Regulatory Authority of India Acts and Policies.
6. Insurance Regulatory and Development Authority of India official legal resources.
7. IP India official intellectual property law resources.
8. Sentence-Transformers documentation for semantic embeddings.
9. FAISS documentation for vector similarity search.
10. PyMuPDF documentation for PDF text extraction.
11. EasyOCR documentation for OCR fallback.
12. Streamlit documentation for web application development.
13. Ollama documentation for local LLM execution.

# Chapter 9: User Manual

## 9.1 Start the Application

```powershell
cd C:\Users\nagad\OneDrive\Documents\Playground\capstone_review2
.\venv\Scripts\Activate.ps1
python run_streamlit.py
```

Open `http://localhost:8501`.

## 9.2 Check GPU

```powershell
python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'no-gpu')"
```

## 9.3 Build the Main Active Corpus

```powershell
python scripts\build_pipeline.py
python scripts\build_vectorDB.py --device auto
```

## 9.4 Create a Custom Workspace

```powershell
python scripts\workspace_pipeline.py --name demo_workspace --mode reuse --limit 10 --device auto
```

Then select `workspace:demo_workspace` from the sidebar and ask questions in the Search tab.

## 9.5 Ask Demo Questions

```text
What does the Companies Act say about duties of directors?
```

```text
A company director failed to disclose interest in a related party transaction. What provisions may apply?
```

```text
What does the Advocates Act 1961 say about advocates?
```

## 9.6 Generate Rules

Use the Rules tab and choose Fast deterministic rules for demo speed. CLI:

```powershell
python scripts\rules_generation.py --dataset active --limit 25 --mode fast
```

## 9.7 Run Evaluation

```powershell
python scripts\evaluate_models.py
```

Reports are saved in `reports/model_comparison.json` and `reports/model_comparison.csv`.

## 9.8 Presentation Demo Flow

1. Show Overview: 95 Acts, 7601 extracted sections, 7516 searchable sections, 13520 indexed chunks.
2. Show Architecture: Supervisor, Research, Compliance, Summarizer agents.
3. Run the Companies Act director duties query.
4. Explain confidence score, risk level, compliance analysis, and citations.
5. Open citation links.
6. Show Rules tab and generate fast rules.
7. Show Evaluation tab and benchmark comparison.
8. Show Data Prep tab and explain isolated workspace pipelines.

## Appendix A: Acronyms

| Acronym | Meaning |
|---|---|
| AI | Artificial Intelligence |
| CUDA | Compute Unified Device Architecture |
| FAISS | Facebook AI Similarity Search |
| HLD | High Level Design |
| LLM | Large Language Model |
| MRR | Mean Reciprocal Rank |
| OCR | Optical Character Recognition |
| RAG | Retrieval-Augmented Generation |
| UI | User Interface |

## Appendix B: Review Message

The project is not just a chatbot. It is a complete legal research pipeline with structured extraction, GPU-backed retrieval, multi-agent reasoning, compliance analysis, citations, and benchmark evaluation.

## Appendix C: Detailed Test Cases

### C.1 GPU Availability Test

**Objective:** Verify whether the laptop GPU is available to the Python environment.  
**Command:** `python -c "import torch; print(torch.cuda.is_available())"`  
**Expected Result:** The command should return `True`.  
**Observed Result:** CUDA was detected with NVIDIA GeForce RTX 3050 6GB Laptop GPU.  
**Importance:** This test confirms that the embedding pipeline can use GPU acceleration for sentence-transformer embeddings.

### C.2 Active Corpus Count Test

**Objective:** Verify that the active corpus contains the expected extracted legal data.  
**Expected Result:** 95 Acts, 7601 extracted sections, 7516 searchable sections, and 13520 chunks.  
**Importance:** This ensures that the UI overview reflects the actual active corpus and not stale partial-build values.

### C.3 Direct Query Test

**Objective:** Verify direct retrieval without the UI.  
**Command:** `python scripts\query.py --dataset active --query "What does the Companies Act say about duties of directors?" --top-k 3`  
**Expected Result:** The top results should include Companies Act 2013 Section 166.  
**Importance:** This validates retrieval quality and act-aware reranking.

### C.4 Multi-Agent Query Test

**Objective:** Verify the complete multi-agent flow.  
**Command:** `python scripts\multi_agent_query.py --dataset active --query "What does the Companies Act say about duties of directors?"`  
**Expected Result:** The output should contain executive summary, confidence score, risk level, final answer, and citations.  
**Importance:** This confirms that the Supervisor, Research, Compliance, and Summarizer agents are connected correctly.

### C.5 Fast Rule Generation Test

**Objective:** Verify fast compliance rule generation without waiting for LLM calls.  
**Command:** `python scripts\rules_generation.py --dataset active --limit 25 --mode fast`  
**Expected Result:** Rules should be generated and stored in `datasets/compliance_rules/compliance_rules.json`.  
**Importance:** This makes the Rules tab responsive during demos.

### C.6 LLM Rule Generation Test

**Objective:** Verify optional deeper rule generation using Ollama.  
**Command:** `python scripts\rules_generation.py --dataset active --limit 3 --mode llm`  
**Expected Result:** Rules should be generated if Ollama and the selected model are available.  
**Importance:** This mode provides richer extraction but is slower, so it is not the default demo mode.

### C.7 Workspace Pipeline Test

**Objective:** Verify isolated workspace creation.  
**Command:** `python scripts\workspace_pipeline.py --name demo_workspace --mode reuse --limit 10 --device auto`  
**Expected Result:** A new workspace should be created under `datasets/workspaces/demo_workspace`.  
**Importance:** This confirms that experiments do not overwrite the main active corpus.

### C.8 Workspace Query Test

**Objective:** Verify that a user can ask questions against a custom workspace.  
**Command:** `python scripts\multi_agent_query.py --dataset workspace:demo_workspace --query "What does the Advocates Act 1961 say about advocates?"`  
**Expected Result:** The answer should be generated using only the selected workspace data.  
**Importance:** This validates independent workspace querying.

### C.9 Benchmark Test

**Objective:** Verify model comparison generation.  
**Command:** `python scripts\evaluate_models.py`  
**Expected Result:** Reports should be generated in `reports/model_comparison.json` and `reports/model_comparison.csv`.  
**Importance:** This proves that model comparison is reproducible.

### C.10 UI Search Test

**Objective:** Verify the Streamlit search page.  
**Steps:** Start the app, open Search tab, enter a legal query, and click Run Multi-Agent Analysis.  
**Expected Result:** The UI should show executive summary, confidence, risk level, compliance analysis, legal answer, benchmark snapshot, and citations.  
**Importance:** This validates the final user-facing workflow.

## Appendix D: Data Dictionary

### D.1 Manifest Fields

| Field | Meaning |
|---|---|
| `law_code` | Stable internal identifier for an Act |
| `law_name` | Human-readable name of the Act |
| `category` | Corporate, general, or digital law category |
| `file_name` | PDF filename expected in `datasets/raw` |
| `source_domain` | Official source domain |
| `source_url` | Official source or search page |
| `download_url` | Download or source URL for citation |
| `official_status` | Whether the source is official |
| `subcategory` | More specific legal domain |

### D.2 Extracted Section Fields

| Field | Meaning |
|---|---|
| `law_name` | Name of the Act |
| `law_code` | Internal Act code |
| `section` | Section number |
| `title` | Section title |
| `text` | Full extracted section text |
| `source_file` | Original PDF filename |
| `page_start` | Starting PDF page |
| `page_end` | Ending PDF page |
| `validation_flags` | Extraction quality flags |

### D.3 Vector Metadata Fields

| Field | Meaning |
|---|---|
| `chunk_id` | Unique chunk identifier |
| `chunk_text` | Text indexed into vector database |
| `law_name` | Act name attached to chunk |
| `law_code` | Act code attached to chunk |
| `section` | Source section number |
| `title` | Source section title |
| `source_file` | Source PDF |
| `page_start` | Start page |
| `page_end` | End page |
| `source_url` | Official source link |
| `download_url` | Official download/source link |

### D.4 Rule Fields

| Field | Meaning |
|---|---|
| `rule_id` | Unique rule identifier |
| `law_name` | Law from which rule is generated |
| `related_section` | Related legal section |
| `requirement` | Compliance requirement |
| `violation_condition` | Condition that may violate the rule |
| `penalty` | Possible penalty or consequence |
| `risk_level` | Low, Medium, or High |
| `citations` | Source citation metadata |

## Appendix E: UI Walkthrough

### E.1 Overview Tab

The Overview tab is used to explain the system status. It shows the selected dataset, extracted sections, OCR fallback pages, searchable sections, indexed chunks, embedding backend, embedding device, and vector backend. During the review, this tab should be shown first because it proves that the active corpus has been built.

### E.2 Search Tab

The Search tab is the main demonstration area. The user enters a legal query and clicks Run Multi-Agent Analysis. The output shows an executive summary, confidence score, risk level, compliance analysis, benchmark snapshot, legal answer, and grounded citations. This tab demonstrates the full multi-agent architecture.

### E.3 Data Prep Tab

The Data Prep tab supports two workflows. The first workflow maintains the main active corpus. The second workflow creates isolated workspaces. The workspace workflow is safer for demos because it does not affect the main 95-Act corpus.

### E.4 Rules Tab

The Rules tab shows compliance review and rule generation. Fast deterministic rule generation is recommended during live demos because it avoids long LLM calls. LLM rule generation remains available for deeper offline processing.

### E.5 Evaluation Tab

The Evaluation tab explains benchmark metrics and shows comparison between the legacy baseline, RAG baseline, and proposed multi-agent model. It is used to prove that the proposed model performs better than previous approaches.

### E.6 Architecture Tab

The Architecture tab explains where agents are used. It should be used during the viva to explain that the system is not only a search engine. It has Supervisor, Research, Compliance, and Summarizer agents.

## Appendix F: Demo Script

### F.1 Opening Statement

"Our project is Legal AI Research Using Multi Agents. It is a local legal research system built over Indian central Acts. It extracts legal PDFs into structured sections, builds a GPU-backed vector database, and answers legal queries using a multi-agent architecture."

### F.2 Corpus Explanation

"The active corpus currently contains 95 Acts. The extraction pipeline produced 7601 sections. After vector filtering and chunking, 7516 searchable sections and 13520 chunks are available in the index. The embedding backend uses sentence-transformers on CUDA."

### F.3 Architecture Explanation

"The Supervisor Agent coordinates the workflow. The Research Agent retrieves legal evidence. The Compliance Agent checks obligations, penalties, risk level, and matched rules. The Summarizer Agent produces the final structured answer."

### F.4 Query Demo

Use this query:

```text
What does the Companies Act say about duties of directors?
```

Explain that the system retrieves Section 166 of the Companies Act and gives a structured answer with citations.

### F.5 Compliance Demo

Use this query:

```text
A company director failed to disclose interest in a related party transaction. What provisions may apply?
```

Explain confidence score, risk level, compliance analysis, matched rules, and grounded citations.

### F.6 Workspace Demo

"If we want to test a smaller dataset, we do not rebuild the main corpus. We create an isolated workspace. The workspace has its own legal texts, vector index, and rules. It appears in the sidebar and can be queried separately."

### F.7 Evaluation Demo

"The Evaluation tab compares three systems: legacy baseline, RAG baseline, and proposed multi-agent system. The proposed model achieved the highest Act match, Section hit@5, and MRR."

### F.8 Closing Statement

"The main contribution of our Phase-2 work is that we moved from simple retrieval to a complete evidence-backed legal research system with multi-agent reasoning, compliance analysis, GPU retrieval, custom pipelines, and measurable evaluation."

## Appendix G: Benchmark Metric Explanation

### G.1 Act Match Rate

Act match rate measures whether the top retrieved result belongs to the correct Act. This is important because legal answers from the wrong Act can mislead the user even if the text appears semantically related.

### G.2 Section Hit@5

Section Hit@5 checks whether the expected section appears within the top five retrieved results. This metric is useful because legal research systems may show multiple citations, and the correct section should appear near the top.

### G.3 Recall@5 and Recall@10

Recall measures how much expected evidence is retrieved within the top results. If a query has multiple relevant sections, recall checks how many of them are found.

### G.4 Mean Reciprocal Rank

Mean Reciprocal Rank measures how early the first correct result appears. A higher MRR indicates that the correct evidence appears closer to rank one.

### G.5 Citation Correctness

Citation correctness checks whether the cited Act and section match the benchmark expectation. In legal AI, citation correctness is critical because users must verify the answer from the source.

### G.6 Grounded Answer Rate

Grounded answer rate checks whether the system generated an answer supported by retrieved evidence. This reduces hallucination risk.

## Appendix H: Detailed Phase-3 Roadmap

### H.1 Corpus Expansion

The next phase should add the remaining missing Acts and improve coverage across corporate law, general law, digital law, criminal law, property law, regulatory law, and tax law.

### H.2 Better Citation Navigation

The citation system currently provides local PDF and official source links. The next improvement is to make links open closer to the exact section location inside the PDF and highlight the retrieved section text.

### H.3 Richer Report Generation

The system can be extended to export query results as legal research reports. These reports can include user query, retrieved sections, compliance summary, confidence score, risk level, and citations.

### H.4 Larger Benchmark

The benchmark set should be expanded to include more queries from each legal domain. This will make evaluation more reliable and help identify weak areas.

### H.5 UI Improvements

Future UI improvements include charts, domain filters, saved query history, export buttons, and improved citation panels.

### H.6 Rule Quality Improvement

The hybrid rule generation approach can be improved by using fast deterministic rules for initial extraction and LLM refinement for selected high-value sections.
