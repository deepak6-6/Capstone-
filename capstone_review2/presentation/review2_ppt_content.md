# Review 2 PPT Content

This deck is based on the generated workspace at:
`C:\Users\nagad\OneDrive\Documents\Playground\capstone_review2`

## Slide 1 - Title
- Project: LexScope - Multi-Act Legal Research and Compliance Assistant
- Review: Capstone Project Phase 2 - Review 2
- Team details, guide name, department
- Tagline: Deterministic extraction + local semantic search + evidence-backed responses

Speaker note:
This review focuses on improving preprocessing accuracy, expanding the corpus from one Act to a multi-Act legal dataset, and building a local laptop-friendly demo pipeline.

## Slide 2 - Problem Statement
- Legal documents are lengthy, amendment-heavy, and difficult to search manually
- OCR-based raw extraction creates duplicates, missing titles, and inaccurate section boundaries
- A reliable legal research system must preserve section structure and citations
- Goal: create a local legal research prototype for general law and corporate law

Speaker note:
We moved from a narrow IT Act proof of concept toward a broader legal research system that supports corporate, general, and digital law use cases.

## Slide 3 - Review 1 Feedback and Gaps
- Previous version used OCR text chunks and LLM-based section extraction
- Faculty feedback:
  - avoid duplicate sections
  - improve extraction accuracy
  - preserve correct legal structure
  - present a better interface for using the system
- Risk in the old pipeline:
  - amendment notes treated as standalone sections
  - empty or weak titles
  - inaccurate downstream rules

Speaker note:
The main weakness was using the LLM to infer section boundaries. That made retrieval and compliance generation less trustworthy.

## Slide 4 - Improved Architecture
- Input layer:
  - multi-Act official PDF corpus
- Preprocessing layer:
  - native text extraction first
  - OCR fallback only when needed
  - table-of-contents filtering
  - inline section-header detection
  - section metadata generation
- Retrieval layer:
  - section chunking
  - MiniLM embeddings
  - FAISS vector search
- Response layer:
  - evidence-backed search results
  - optional Ollama summary/rule generation
- UI layer:
  - local Streamlit dashboard

Speaker note:
The most important architectural change is that section detection is now deterministic and the LLM is used only after extraction, not for finding the boundaries.

## Slide 5 - Deterministic Extraction Pipeline
- Step 1: extract page text using PyMuPDF
- Step 2: use OCR only if page text is missing
- Step 3: remove headers, TOC pages, and page-number artifacts
- Step 4: detect section starts using regex patterns such as `3A`, `43A`, `84C`
- Step 5: merge section body until the next valid section
- Step 6: attach metadata:
  - `doc_id`
  - `law_name`
  - `law_code`
  - `section`
  - `title`
  - `text`
  - `source_file`
  - `page_start`
  - `page_end`
  - `validation_flags`
- Step 7: deduplicate and keep the best candidate per section

Speaker note:
This pipeline directly addresses the duplicate and inaccurate section extraction issues pointed out in faculty review.

## Slide 6 - Dataset Expansion
- Total Acts processed: `29`
- Corpus categories:
  - Corporate: `15`
  - General law: `11`
  - Digital law: `3`
- Example laws included:
  - Information Technology Act, 2000
  - Companies Act, 2013
  - Insolvency and Bankruptcy Code, 2016
  - Bharatiya Nyaya Sanhita, 2023
  - Code of Civil Procedure, 1908
  - Arbitration and Conciliation Act, 1996
  - Income-tax Act, 1961
  - Aadhaar Act, 2016

Speaker note:
This moves the system closer to general legal research rather than a single-law demo.

## Slide 7 - Current Results
- Sections extracted: `4203`
- Flagged sections after validation: `25`
- OCR fallback pages used: `1`
- Vector chunks indexed: `7806`
- Outputs saved locally:
  - `datasets/legal_texts/*.json`
  - `datasets/vector_db/legal_index.faiss`
  - `datasets/vector_db/metadata.json`

Speaker note:
The flagged count is intentionally low because the cleaner now removes most false positives before indexing.

## Slide 8 - Search and Demo Results
- Example query: "What does the Companies Act say about duties of directors?"
  - Top result: Companies Act, 2013 - Section 166 - Duties of directors
- Example query: "What are the rules for arbitration agreements?"
  - Top result: Arbitration and Conciliation Act, 1996 - Section 7 - Arbitration agreement
- Example query: "What are the penalties for identity theft?"
  - Relevant results retrieved from Aadhaar Act sections on identity-related penalties
- Every result shows:
  - Act name
  - section number
  - title
  - source file
  - page citation

Speaker note:
The focus of the demo is not just answering queries, but answering with traceable legal citations.

## Slide 9 - UI for Review 2
- Streamlit interface includes:
  - Overview dashboard
  - Semantic Search tab
  - Data Preparation tab
  - Rules/Compliance tab
  - System status tab
- Goals of the UI:
  - easy local demo on a laptop
  - clear evidence display
  - direct access to preprocessing and index-building scripts

Speaker note:
The UI is designed for a review demonstration, so it emphasizes transparency and evidence rather than a black-box chatbot style.

## Slide 10 - Local Deployment on Laptop
- Device target: NVIDIA RTX 3050 laptop
- Local components:
  - PyMuPDF for extraction
  - EasyOCR for fallback
  - MiniLM embeddings
  - FAISS vector database
  - Ollama `llama3:8b` for optional summarization/rule generation
- Fully local workflow:
  - no cloud dependency required for the demo path

Speaker note:
The search path is lightweight enough to run locally. LLM-heavy rule generation is kept optional and can be limited to a few sections for demo stability.

## Slide 11 - Limitations and Next Steps
- Remaining limitations:
  - rule generation over the full corpus is slower on laptop hardware
  - some Acts still need more legal-quality validation for edge cases
  - UI package installation is still required in the final environment
- Next steps:
  - add Act/category filters in final polished UI
  - improve section-level validation for schedules and amendment-heavy documents
  - create exportable legal research reports
  - extend compliance reasoning over selected domains

Speaker note:
Review 2 demonstrates a strong preprocessing and retrieval foundation. The next phase is interface polish and more controlled legal reasoning workflows.

## Slide 12 - Conclusion
- Review 2 objective achieved:
  - improved extraction accuracy
  - duplicate reduction
  - multi-Act dataset expansion
  - working local semantic search
  - review-ready UI layer
- Core message:
  - a reliable legal AI system must start with trustworthy preprocessing and citations

Speaker note:
Our main contribution in this review is shifting from approximate extraction to a more reliable structured legal pipeline.
