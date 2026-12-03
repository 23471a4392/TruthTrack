from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Optional
from urllib.parse import urljoin, urlparse

import pymupdf
import httpx
from bs4 import BeautifulSoup

from app.core.security import SSRFError, sanitize_text, validate_safe_url

MAX_HTML_BYTES = 3 * 1024 * 1024
MAX_REDIRECTS = 5

BOILERPLATE_PATTERNS = [
    r"^advertisement$",
    r"^sponsored content$",
    r"^read more:.*$",
    r"^subscribe to .*$",
    r"^sign up for our newsletter.*$",
    r"^all rights reserved\.?$",
    r"^follow us on .*$",
    r"^share this article.*$",
    r"^cookie policy.*$",
]

STOPWORD_LANGS = {
    "en": {"the", "and", "that", "with", "for", "from", "was", "were", "have", "this", "which", "said"},
    "es": {"el", "la", "los", "las", "que", "con", "para", "por", "una", "como", "pero", "sobre"},
    "fr": {"le", "la", "les", "des", "que", "dans", "pour", "avec", "une", "sur", "est", "sont"},
    "de": {"der", "die", "das", "und", "mit", "für", "von", "auf", "eine", "ist", "sind", "nicht"},
}


class ArticleExtractionError(Exception):
    """Raised when an article cannot be fetched or parsed cleanly."""


@dataclass
class ExtractedArticle:
    title: str
    author: Optional[str]
    domain: Optional[str]
    published_at: Optional[str]
    language: str
    raw_text: str
    cleaned_text: str
    summary: str
    word_count: int
    extraction_method: str
    source_url: Optional[str] = None
    file_name: Optional[str] = None


def detect_language(text: str) -> str:
    if not text:
        return "en"
    if re.search(r"[\u0900-\u097F]", text):
        return "hi"
    tokens = set(re.findall(r"\b[a-zA-ZÀ-ÿ]{2,}\b", text.lower())[:300])
    if not tokens:
        return "en"
    best_lang = "en"
    best_hits = 0
    for lang, words in STOPWORD_LANGS.items():
        hits = len(tokens & words)
        if hits > best_hits:
            best_hits = hits
            best_lang = lang
    return best_lang if best_hits >= 2 else "en"


def clean_article_text(text: str) -> str:
    cleaned = sanitize_text(text)
    lines = []
    for raw_line in cleaned.splitlines():
        line = re.sub(r"\s+", " ", raw_line).strip()
        if len(line) < 3:
            continue
        lower = line.lower()
        if any(re.match(pat, lower) for pat in BOILERPLATE_PATTERNS):
            continue
        lines.append(line)
    return "\n\n".join(lines)


def build_summary(cleaned_text: str, max_sentences: int = 3) -> str:
    sentences = re.split(r"(?<=[.!?])\s+", cleaned_text.replace("\n", " "))
    meaningful = [s.strip() for s in sentences if len(s.strip()) > 30]
    if not meaningful:
        return cleaned_text[:350]
    return " ".join(meaningful[:max_sentences])[:650]


def compute_text_metrics(cleaned_text: str, words_per_minute: int = 220) -> dict:
    """Compute word count, sentence count, average sentence length, and reading time estimate."""
    if not cleaned_text or not cleaned_text.strip():
        return {"word_count": 0, "sentence_count": 0, "avg_sentence_words": 0.0, "reading_time_minutes": 0}
    words = re.findall(r"\b\w+\b", cleaned_text)
    sentences = [s.strip() for s in re.split(r"[.!?]+", cleaned_text) if len(s.strip()) >= 3]
    word_count = len(words)
    sentence_count = max(len(sentences), 1)
    reading_minutes = max(1, (word_count + words_per_minute - 1) // words_per_minute) if word_count > 0 else 0
    return {
        "word_count": word_count,
        "sentence_count": sentence_count,
        "avg_sentence_words": round(word_count / sentence_count, 1),
        "reading_time_minutes": reading_minutes,
    }


def fetch_url_safely(url: str) -> tuple[str, str]:
    try:
        current_url = validate_safe_url(url, resolve_dns=True)
    except SSRFError as exc:
        raise ArticleExtractionError(f"Blocked unsafe URL: {exc}") from exc

    headers = {
        "User-Agent": "TruthTrackBot/1.0 (+https://truthtrack.local/verifier; investigative research)",
        "Accept": "text/html,application/xhtml+xml,text/plain;q=0.9,*/*;q=0.8",
    }

    try:
        with httpx.Client(timeout=12.0, follow_redirects=False) as client:
            for _ in range(MAX_REDIRECTS + 1):
                resp = client.get(current_url, headers=headers)
                if resp.status_code in {301, 302, 303, 307, 308}:
                    location = resp.headers.get("location")
                    if not location:
                        raise ArticleExtractionError("URL returned an incomplete redirect response.")
                    next_url = urljoin(current_url, location)
                    try:
                        current_url = validate_safe_url(next_url, resolve_dns=True)
                    except SSRFError as exc:
                        raise ArticleExtractionError(f"Blocked unsafe redirect target: {exc}") from exc
                    continue

                if resp.status_code >= 400:
                    raise ArticleExtractionError(
                        f"Could not retrieve URL (HTTP {resp.status_code}). The publisher may block automated access — please paste the article text directly."
                    )

                content_type = resp.headers.get("content-type", "").lower()
                if "pdf" in content_type:
                    raise ArticleExtractionError(
                        "The URL points to a PDF file. Please download it and use the Upload Document option."
                    )
                if len(resp.content) > MAX_HTML_BYTES:
                    raise ArticleExtractionError("Target page exceeds maximum supported size (3 MB).")
                return current_url, resp.text
        raise ArticleExtractionError("Too many redirects while trying to retrieve the article.")
    except ArticleExtractionError:
        raise
    except httpx.TimeoutException as exc:
        raise ArticleExtractionError(
            "The target website timed out. You can copy and paste the article text directly instead."
        ) from exc
    except httpx.RequestError as exc:
        raise ArticleExtractionError(
            f"Unable to connect to the article URL ({exc.__class__.__name__}). Paste the article text directly to analyze it."
        ) from exc


def extract_from_html(html: str, url: str) -> ExtractedArticle:
    soup = BeautifulSoup(html, "lxml")

    # Parse JSON-LD metadata before stripping scripts
    ld_title: Optional[str] = None
    ld_author: Optional[str] = None
    ld_date: Optional[str] = None
    for script in soup.find_all("script", attrs={"type": "application/ld+json"}):
        try:
            payload = json.loads(script.string or "{}")
            items = payload if isinstance(payload, list) else [payload]
            for item in items:
                if isinstance(item, dict):
                    ld_title = ld_title or item.get("headline") or item.get("name")
                    ld_date = ld_date or item.get("datePublished")
                    author_obj = item.get("author")
                    if isinstance(author_obj, dict):
                        ld_author = ld_author or author_obj.get("name")
                    elif isinstance(author_obj, list) and author_obj and isinstance(author_obj[0], dict):
                        ld_author = ld_author or author_obj[0].get("name")
        except Exception:
            continue

    # Remove non-article noise elements
    for tag in soup(["script", "style", "noscript", "nav", "header", "footer", "aside", "form", "svg", "iframe"]):
        tag.decompose()

    noise_keywords = ("nav", "menu", "sidebar", "footer", "header", "cookie", "advert", "promo", "subscribe", "comment", "related")
    for el in list(soup.find_all(True)):
        attrs_text = " ".join(
            [str(el.get("id", "")), " ".join(el.get("class", []) if isinstance(el.get("class"), list) else []), str(el.get("role", ""))]
        ).lower()
        if any(k in attrs_text for k in noise_keywords) and el.name not in {"body", "html", "article", "main"}:
            el.decompose()

    def meta_content(attr_name: str, attr_val: str) -> Optional[str]:
        tag = soup.find("meta", attrs={attr_name: attr_val})
        if tag and tag.get("content"):
            return sanitize_text(str(tag["content"]), 300)
        return None

    title = (
        meta_content("property", "og:title")
        or meta_content("name", "twitter:title")
        or ld_title
        or (sanitize_text(soup.find("h1").get_text(" ", strip=True), 400) if soup.find("h1") else None)
        or (sanitize_text(soup.title.get_text(" ", strip=True), 400) if soup.title else None)
        or "Untitled Article"
    )

    author = (
        meta_content("name", "author")
        or meta_content("property", "article:author")
        or ld_author
    )
    if not author:
        byline = soup.find(class_=re.compile(r"(byline|author)", re.I))
        if byline:
            author = sanitize_text(byline.get_text(" ", strip=True), 150)

    published_at = (
        meta_content("property", "article:published_time")
        or meta_content("name", "publish-date")
        or meta_content("name", "date")
        or ld_date
    )
    if not published_at:
        time_tag = soup.find("time")
        if time_tag:
            published_at = sanitize_text(str(time_tag.get("datetime") or time_tag.get_text(strip=True)), 64)

    # Select main content container
    container = soup.find("article") or soup.find("main")
    if not container:
        best_div = None
        best_len = 0
        for candidate in soup.find_all(["div", "section"]):
            p_text = " ".join(p.get_text(" ", strip=True) for p in candidate.find_all("p", recursive=True))
            if len(p_text) > best_len:
                best_len = len(p_text)
                best_div = candidate
        container = best_div or soup.body or soup

    paragraphs = [
        p.get_text(" ", strip=True)
        for p in container.find_all(["p", "h2", "h3", "li"])
        if len(p.get_text(" ", strip=True)) >= 25
    ]
    raw_text = "\n\n".join(paragraphs) if paragraphs else container.get_text("\n", strip=True)
    cleaned_text = clean_article_text(raw_text)

    if len(cleaned_text) < 80:
        raise ArticleExtractionError(
            "Extracted text was too short to analyze reliably (possible paywall or JavaScript-only page). Please paste the article text directly."
        )

    domain = urlparse(url).hostname
    if domain and domain.startswith("www."):
        domain = domain[4:]

    return ExtractedArticle(
        title=title,
        author=author,
        domain=domain,
        published_at=published_at,
        language=detect_language(cleaned_text),
        raw_text=sanitize_text(raw_text),
        cleaned_text=cleaned_text,
        summary=build_summary(cleaned_text),
        word_count=len(cleaned_text.split()),
        extraction_method="html_article_parser",
        source_url=url,
    )


def extract_from_pdf(file_bytes: bytes, filename: str) -> ExtractedArticle:
    try:
        doc = pymupdf.open(stream=file_bytes, filetype="pdf")
    except Exception as exc:
        raise ArticleExtractionError("Invalid or corrupted PDF document.") from exc

    pages_text = []
    title_from_meta = sanitize_text((doc.metadata or {}).get("title", ""), 300)
    try:
        for page in doc:
            txt = page.get_text("text")
            if txt:
                pages_text.append(txt)
    finally:
        doc.close()

    raw_text = "\n\n".join(pages_text)
    cleaned_text = clean_article_text(raw_text)
    if len(cleaned_text) < 40:
        raise ArticleExtractionError(
            "No extractable text found in PDF (it may be a scanned image PDF). Please paste the text directly."
        )

    first_line = cleaned_text.splitlines()[0][:180] if cleaned_text.splitlines() else filename
    title = title_from_meta if len(title_from_meta) > 5 else first_line

    return ExtractedArticle(
        title=title,
        author=sanitize_text((doc.metadata or {}).get("author", ""), 150) or None,
        domain="uploaded-pdf",
        published_at=None,
        language=detect_language(cleaned_text),
        raw_text=sanitize_text(raw_text),
        cleaned_text=cleaned_text,
        summary=build_summary(cleaned_text),
        word_count=len(cleaned_text.split()),
        extraction_method="pymupdf_pdf_parser",
        file_name=filename,
    )


def extract_from_txt(file_bytes: bytes, filename: str) -> ExtractedArticle:
    try:
        raw_text = file_bytes.decode("utf-8")
    except UnicodeDecodeError:
        raw_text = file_bytes.decode("latin-1", errors="replace")

    cleaned_text = clean_article_text(raw_text)
    if len(cleaned_text) < 40:
        raise ArticleExtractionError("Uploaded text file must contain at least 40 characters of readable content.")

    lines = cleaned_text.splitlines()
    title = lines[0][:180] if len(lines) > 1 and len(lines[0]) < 140 else filename.rsplit(".", 1)[0]
    return ExtractedArticle(
        title=title,
        author=None,
        domain="uploaded-txt",
        published_at=None,
        language=detect_language(cleaned_text),
        raw_text=sanitize_text(raw_text),
        cleaned_text=cleaned_text,
        summary=build_summary(cleaned_text),
        word_count=len(cleaned_text.split()),
        extraction_method="plain_text_parser",
        file_name=filename,
    )


def extract_from_direct_text(
    text: str,
    title: Optional[str] = None,
    author: Optional[str] = None,
    source_name: Optional[str] = None,
    published_at: Optional[str] = None,
) -> ExtractedArticle:
    cleaned_text = clean_article_text(text)
    if len(cleaned_text) < 40:
        raise ArticleExtractionError("Article text is too short to analyze (minimum 40 characters).")

    inferred_title = sanitize_text(title or "", 400)
    if not inferred_title:
        first_line = cleaned_text.splitlines()[0]
        inferred_title = first_line[:140] + ("..." if len(first_line) > 140 else "")

    return ExtractedArticle(
        title=inferred_title,
        author=sanitize_text(author or "", 150) or None,
        domain=sanitize_text(source_name or "", 150) or "direct-text",
        published_at=sanitize_text(published_at or "", 64) or None,
        language=detect_language(cleaned_text),
        raw_text=sanitize_text(text),
        cleaned_text=cleaned_text,
        summary=build_summary(cleaned_text),
        word_count=len(cleaned_text.split()),
        extraction_method="direct_text_input",
    )
