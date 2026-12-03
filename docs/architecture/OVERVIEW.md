# TruthTrack Architecture Overview

## Processing Pipeline

1. **Input Ingestion & Security Validation**:
   - **URL**: `validate_safe_url()` blocks non-HTTP(S) schemes, localhost, private IPv4/IPv6 ranges, link-local / cloud metadata endpoints (`169.254.169.254`), embedded credentials, and re-validates every HTTP redirect hop (`follow_redirects=False`).
   - **Upload**: Validates `.pdf` / `.txt` extensions, `%PDF` magic bytes or UTF-8 text integrity, and enforces `MAX_UPLOAD_SIZE_MB` without executing uploaded files.
   - **Direct Text**: Sanitizes control characters and strips embedded `<script>` / `<style>` tags.
2. **Content Extraction & Cleaning**:
   - Removes `<nav>`, `<header>`, `<footer>`, `<aside>`, ads, and cookie banners via `BeautifulSoup` (`lxml`) or extracts text across pages with `PyMuPDF`.
   - Detects language and removes residual boilerplate lines.
3. **NLP Claim Extraction**:
   - Filters out rhetorical questions and opinionated/speculative phrasing.
   - Scores check-worthiness, extracts entities (`PERSON`, `ORG`, `LOCATION`, `DATE`, `NUMBER`), classifies into 11 categories, and deduplicates near-identical claims via TF-IDF cosine + token Jaccard similarity.
4. **Evidence Retrieval & Fact Verification**:
   - Modular adapter layer (`EvidenceRetriever`) queries configured external APIs (`GoogleFactCheck`, `CustomSearch`) and the local primary-source corpus.
   - Weighs independent supporting vs. contradicting sources, flags same-domain non-independence, highlights missing context and verification limitations, and assigns one of 8 verdicts.
5. **Separate Credibility Assessment**:
   - Evaluates publisher transparency, author presence, date presence, citation density, sensationalism, and headline–body consistency independently from claim truth.
