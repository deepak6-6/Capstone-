# Review 2 Demo Script

## Demo Goal
Show that the project now performs accurate multi-Act extraction, semantic legal search, and evidence-backed responses on a local laptop.

## Before Demo
1. Activate the existing environment:
   `& 'C:\Users\nagad\OneDrive\Desktop\capstone\.venv\Scripts\Activate.ps1'`
2. Move into the safe workspace:
   `cd C:\Users\nagad\OneDrive\Documents\Playground\capstone_review2`
3. Start the UI:
   `python -m streamlit run app.py`

## Demo Flow

### 1. Overview
- Show total Acts processed: `29`
- Show sections extracted: `4203`
- Show flagged sections: `25`
- Show chunks indexed: `7806`
- Mention that this is now a multi-Act corpus across corporate, general, and digital law

### 2. Data Preparation
- Open the Data Prep tab
- Explain that the previous approach used OCR chunks + LLM section detection
- Explain the improved deterministic flow:
  - native text extraction
  - OCR fallback only when required
  - TOC filtering
  - regex-based section parsing
  - deduplication and validation

### 3. Search Query 1
- Query:
  `What does the Companies Act say about duties of directors?`
- Expected highlight:
  - Companies Act, 2013
  - Section 166
  - Duties of directors

### 4. Search Query 2
- Query:
  `What are the rules for arbitration agreements?`
- Expected highlight:
  - Arbitration and Conciliation Act, 1996
  - Section 7
  - Arbitration agreement

### 5. Search Query 3
- Query:
  `What are the penalties for identity theft?`
- Explain that the system returns relevant identity-related penalty sections with citations

### 6. Compliance / Summary
- Open the Rules tab
- Use a short scenario:
  `A company director failed to disclose interest in a related party transaction. What provisions may apply?`
- Show:
  - retrieved evidence
  - local LLM summary
  - citations used in the response

## What to Say During Questions
- If asked why preprocessing changed:
  - "Faculty feedback showed that our old extraction created duplicate and inaccurate sections, so we replaced LLM section discovery with deterministic parsing."
- If asked why this matters:
  - "Better section extraction improves both search relevance and downstream compliance reasoning."
- If asked about scale:
  - "The current corpus covers 29 Acts and can be extended further using the same manifest-driven pipeline."
- If asked about deployment:
  - "The full prototype runs locally on a laptop. Search is lightweight, while rule generation is best demonstrated on selected sections."
