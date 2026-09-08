# Phase 2 ESA PPT Content Draft

## Slide 1 Title Slide
- Project Title: Legal AI Research Using Multi Agents
- Project ID: fill from course allocation
- Guide: fill guide name
- Team: fill names and SRNs

## Slide 2 Outline
- Abstract
- Suggestions from Review 1
- Suggestions from Review 2
- Analysis and Critique of Research / Relevance / Real-world Application
- High Level Design
- Design Methodology
- Project Progress
- Data Preprocessing and Base Model Implementation
- Individual Contribution
- References

## Slide 3 Abstract
- Legal research system for Indian central Acts
- Current active corpus contains 95 Acts
- Uses extraction + semantic retrieval + multi-agent reasoning
- Provides confidence, risk level, and grounded citations
- GPU-backed embedding pipeline improves indexing performance

## Slide 4 Suggestions from Review 1
- Added clearer problem framing
- Expanded Act coverage from 29 to 95
- Improved UI clarity and grounded citations
- Added benchmark-based evaluation

## Slide 5 Suggestions from Review 2
- Converted pipeline into supervisor-driven multi-agent architecture
- Added confidence score and compliance analysis
- Added source hyperlinks and local PDF-page citation access
- Improved dataset organization and evaluation workflow

## Slide 6 Analysis and Critique / Relevance / Real-world Application
- Existing systems often return generic or weakly grounded answers
- Our system improves evidence traceability and compliance relevance
- Useful for legal research support, academic analysis, and statute navigation
- Real-world value: faster legal lookup, better evidence traceability, easier compliance review

## Slide 7 High Level Design
- User Interface
- Supervisor Agent
- Research Agent
- Compliance Agent
- Summarizer Agent
- Vector DB
- Rule Engine
- Official law source links

## Slide 8 Design Methodology
- Raw PDF collection
- Structured extraction with OCR fallback
- Section-aware chunking
- GPU-backed embeddings
- Act-aware reranking
- Multi-agent orchestration
- Compliance rule validation
- Streamlit delivery

## Slide 9 Project Progress
- 95 Acts built
- 7601 sections extracted
- 13520 chunks indexed
- GPU embeddings enabled
- Multi-agent architecture integrated
- Benchmark comparison completed

## Slide 10 Individual Contribution
- Member 1: Data pipeline and extraction
- Member 2: Retrieval and compliance engine
- Member 3: Multi-agent architecture
- Member 4: UI, integration, testing

## Slide 11 Any Other Information
- Confidence score and risk level shown in output
- Grounded citations link to official law source and local PDF page
- Deterministic fast path used for demo responsiveness

## Slide 12 Timeline
- Phase 1: problem selection, initial corpus, early retrieval pipeline
- Phase 2: multi-agent conversion, corpus expansion, GPU support, benchmarks
- Phase 3: remaining Act additions, stronger evaluation, richer report generation

## Slide 13 Conclusion
- Built a usable legal AI prototype over Indian central Acts
- Improved retrieval quality over baseline systems
- Added compliance reasoning and grounded evidence access
- Achieved strong Phase 2 implementation progress

## Slide 14 References
- India Code
- RBI
- SEBI
- TRAI
- IRDAI
- IP India
- Sentence-Transformers
- FAISS

## Slide 15 Thank You
- Demo query suggestion: What does the Companies Act say about duties of directors?
- Demo query suggestion: A company director failed to disclose interest in a related party transaction. What provisions may apply?
