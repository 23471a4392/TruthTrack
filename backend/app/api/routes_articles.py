from __future__ import annotations

import re
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import JSONResponse, Response
from sqlalchemy.orm import Session

from app.api.deps import (
    get_authorized_article,
    get_optional_user,
    serialize_article_detail,
    serialize_claim,
)
from app.core.config import get_settings
from app.core.security import enforce_rate_limit, sanitize_text
from app.database.session import SessionLocal, get_db
from app.models.models import Article, Claim, ClaimEntity, SavedReport, User
from app.schemas.schemas import (
    ArticleDetailOut,
    ArticleTextRequest,
    ArticleUrlRequest,
    CLAIM_CATEGORIES,
    ClaimCreateRequest,
    ClaimOut,
    ClaimPriorityUpdateRequest,
    ClaimUpdateRequest,
    EvidenceSourceOut,
    FollowupAnswerOut,
    FollowupQuestionRequest,
    SingleClaimCheckRequest,
)
from app.services.article_extraction.extractor import (
    ArticleExtractionError,
    ExtractedArticle,
    extract_from_direct_text,
    extract_from_html,
    extract_from_pdf,
    extract_from_txt,
    fetch_url_safely,
)
from app.services.claim_extraction.extractor import classify_category, extract_entities, simplify_claim_text
from app.services.fact_verification.verifier import answer_claim_followup
from app.services.pipeline import (
    add_manual_claim,
    persist_extracted_article,
    sync_history_snapshot,
    verify_and_persist_claim,
)
from app.services.report_generation.reporter import build_json_report, build_pdf_report

router = APIRouter(tags=["Articles, Claims & Reports"])


def _background_verify_article(article_id: str) -> None:
    db = SessionLocal()
    try:
        article = db.query(Article).filter(Article.id == article_id).first()
        if not article:
            return
        for claim in article.claims:
            verify_and_persist_claim(db, claim, article_domain=article.domain)
        article.status = "verified"
        sync_history_snapshot(db, article)
        db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()


@router.post("/articles/analyze-url", response_model=ArticleDetailOut, status_code=status.HTTP_201_CREATED)
def analyze_article_url(
    payload: ArticleUrlRequest,
    request: Request,
    background_tasks: BackgroundTasks,
    async_mode: bool = False,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    enforce_rate_limit(request, scope="analyze", limit=30)
    try:
        final_url, html = fetch_url_safely(payload.url)
        extracted = extract_from_html(html, final_url)
    except ArticleExtractionError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc

    article = persist_extracted_article(
        db=db,
        extracted=extracted,
        input_type="url",
        user=current_user,
        auto_verify=False if async_mode else payload.auto_verify,
    )
    if async_mode and payload.auto_verify:
        article.status = "processing"
        db.commit()
        background_tasks.add_task(_background_verify_article, article.id)
        db.refresh(article)

    return serialize_article_detail(article)


@router.post("/articles/analyze-text", response_model=ArticleDetailOut, status_code=status.HTTP_201_CREATED)
def analyze_article_text(
    payload: ArticleTextRequest,
    request: Request,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    enforce_rate_limit(request, scope="analyze", limit=40)
    try:
        extracted = extract_from_direct_text(
            text=payload.text,
            title=payload.title,
            author=payload.author,
            source_name=payload.source_name,
            published_at=payload.published_at,
        )
    except ArticleExtractionError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc

    article = persist_extracted_article(
        db=db,
        extracted=extracted,
        input_type="text",
        user=current_user,
        auto_verify=payload.auto_verify,
    )
    return serialize_article_detail(article)


@router.post("/articles/upload", response_model=ArticleDetailOut, status_code=status.HTTP_201_CREATED)
async def upload_article_document(
    request: Request,
    file: UploadFile = File(...),
    auto_verify: bool = Form(True),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    enforce_rate_limit(request, scope="upload", limit=20)
    settings = get_settings()
    filename = (file.filename or "document.txt").strip()
    lower_name = filename.lower()
    if not (lower_name.endswith(".pdf") or lower_name.endswith(".txt")):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file type. Only .pdf and .txt documents are accepted.",
        )

    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    file_bytes = await file.read(max_bytes + 1)
    if len(file_bytes) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_MB} MB.",
        )
    if not file_bytes:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty.")

    try:
        if lower_name.endswith(".pdf"):
            if not file_bytes.startswith(b"%PDF"):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid PDF file header. Please upload a genuine PDF document.",
                )
            extracted = extract_from_pdf(file_bytes, filename)
            input_type = "pdf"
        else:
            if b"\x00" in file_bytes[:1024]:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Binary content detected inside .txt file.",
                )
            extracted = extract_from_txt(file_bytes, filename)
            input_type = "txt"
    except ArticleExtractionError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc

    article = persist_extracted_article(
        db=db,
        extracted=extracted,
        input_type=input_type,
        user=current_user,
        auto_verify=auto_verify,
    )
    return serialize_article_detail(article)


@router.get("/articles/{article_id}", response_model=ArticleDetailOut)
def get_article_detail(
    article_id: str,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    article = get_authorized_article(db, article_id, current_user, require_owner=False)
    return serialize_article_detail(article)


@router.post("/articles/{article_id}/claims", response_model=ClaimOut, status_code=status.HTTP_201_CREATED)
def create_article_claim(
    article_id: str,
    payload: ClaimCreateRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    article = get_authorized_article(db, article_id, current_user, require_owner=bool(current_user))
    if article.user_id and (not current_user or article.user_id != current_user.id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied.")

    cat = payload.category if payload.category in CLAIM_CATEGORIES else classify_category(payload.original_text)
    claim = add_manual_claim(
        db=db,
        article=article,
        original_text=sanitize_text(payload.original_text, 2000),
        simplified_claim=sanitize_text(payload.simplified_claim, 1000) if payload.simplified_claim else None,
        category=cat,
        importance=payload.importance,
    )
    return serialize_claim(claim)


@router.put("/articles/{article_id}/claims/{claim_id}", response_model=ClaimOut)
def update_article_claim(
    article_id: str,
    claim_id: str,
    payload: ClaimUpdateRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    article = get_authorized_article(db, article_id, current_user, require_owner=False)
    if article.user_id and (not current_user or article.user_id != current_user.id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied.")

    claim = db.query(Claim).filter(Claim.id == claim_id, Claim.article_id == article.id).first()
    if not claim:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Claim not found.")

    if payload.original_text is not None:
        claim.original_text = sanitize_text(payload.original_text, 2000)
        if payload.simplified_claim is None:
            claim.simplified_claim = simplify_claim_text(claim.original_text)
        entities, numbers, dates = extract_entities(claim.original_text)
        claim.numerical_values = numbers
        claim.dates_mentioned = dates
        claim.has_statistics = bool(numbers)
        db.query(ClaimEntity).filter(ClaimEntity.claim_id == claim.id).delete()
        for ent_text, ent_type in entities:
            db.add(ClaimEntity(claim_id=claim.id, entity_text=ent_text, entity_type=ent_type))
        claim.verification_status = "pending"

    if payload.simplified_claim is not None:
        claim.simplified_claim = sanitize_text(payload.simplified_claim, 1000)
        claim.verification_status = "pending"

    if payload.category is not None and payload.category in CLAIM_CATEGORIES:
        claim.category = payload.category

    if payload.importance is not None:
        claim.importance = payload.importance
        claim.importance_score = 0.85 if payload.importance == "high" else (0.65 if payload.importance == "medium" else 0.4)

    claim.is_user_edited = True
    sync_history_snapshot(db, article)
    db.commit()
    db.refresh(claim)
    return serialize_claim(claim)


@router.patch("/articles/{article_id}/claims/{claim_id}/priority", response_model=ClaimOut)
def update_claim_priority(
    article_id: str,
    claim_id: str,
    payload: ClaimPriorityUpdateRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    article = get_authorized_article(db, article_id, current_user, require_owner=False)
    if article.user_id and (not current_user or article.user_id != current_user.id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied.")

    claim = db.query(Claim).filter(Claim.id == claim_id, Claim.article_id == article.id).first()
    if not claim:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Claim not found.")

    claim.importance = payload.importance
    claim.importance_score = 0.85 if payload.importance == "high" else (0.65 if payload.importance == "medium" else 0.4)
    claim.is_user_edited = True
    db.commit()
    db.refresh(claim)
    return serialize_claim(claim)


@router.delete("/articles/{article_id}/claims/{claim_id}")
def delete_article_claim(
    article_id: str,
    claim_id: str,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    article = get_authorized_article(db, article_id, current_user, require_owner=False)
    if article.user_id and (not current_user or article.user_id != current_user.id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied.")

    claim = db.query(Claim).filter(Claim.id == claim_id, Claim.article_id == article.id).first()
    if not claim:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Claim not found.")

    db.delete(claim)
    db.flush()
    sync_history_snapshot(db, article)
    db.commit()
    return {"message": "Claim removed."}


@router.post("/articles/{article_id}/verify", response_model=ArticleDetailOut)
def verify_article_claims(
    article_id: str,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    article = get_authorized_article(db, article_id, current_user, require_owner=False)
    if article.user_id and (not current_user or article.user_id != current_user.id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied.")

    for claim in article.claims:
        verify_and_persist_claim(db, claim, article_domain=article.domain)

    article.status = "verified"
    sync_history_snapshot(db, article)
    db.commit()
    db.refresh(article)
    return serialize_article_detail(article)


@router.post("/claims/verify-single", response_model=ArticleDetailOut, status_code=status.HTTP_201_CREATED)
def verify_single_claim(
    payload: SingleClaimCheckRequest,
    request: Request,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    enforce_rate_limit(request, scope="verify_claim", limit=45)
    claim_text = sanitize_text(payload.claim_text, 2000)
    if len(claim_text) < 6:
        raise HTTPException(status_code=422, detail="Please enter a meaningful statement to verify.")

    # Ensure trailing punctuation so extraction treats it cleanly
    sentence = claim_text if claim_text[-1] in ".!?" else f"{claim_text}."
    full_text = sentence if not payload.context else f"{sentence}\n\n{sanitize_text(payload.context, 2000)}"

    extracted = ExtractedArticle(
        title=f"Claim Check: {claim_text[:110]}",
        author=current_user.profile.full_name if (current_user and current_user.profile and current_user.profile.full_name) else None,
        domain="standalone-claim",
        published_at=None,
        language="en",
        raw_text=full_text,
        cleaned_text=full_text,
        summary=claim_text,
        word_count=len(full_text.split()),
        extraction_method="single_claim_submission",
    )
    article = persist_extracted_article(
        db=db,
        extracted=extracted,
        input_type="claim",
        user=current_user,
        auto_verify=True,
    )
    # Guarantee the exact user claim exists even if short
    if not article.claims:
        c = add_manual_claim(db, article, claim_text, claim_text, classify_category(claim_text), "high")
        verify_and_persist_claim(db, c)
        article.status = "verified"
        sync_history_snapshot(db, article)
        db.commit()
        db.refresh(article)

    return serialize_article_detail(article)


@router.post("/claims/{claim_id}/followup", response_model=FollowupAnswerOut)
def followup_claim_question(
    claim_id: str,
    payload: FollowupQuestionRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    claim = db.query(Claim).filter(Claim.id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Claim not found.")

    get_authorized_article(db, claim.article_id, current_user, require_owner=False)
    vr = claim.verification_result
    verdict = vr.verdict if vr else "UNVERIFIED"
    explanation = vr.explanation if vr else "No verification result recorded yet."
    missing_context = vr.missing_context if vr else ""
    limitations = vr.limitations if vr else "Run verification first."

    answer, is_demo = answer_claim_followup(
        claim_text=claim.simplified_claim,
        verdict=verdict,
        explanation=explanation,
        missing_context=missing_context,
        limitations=limitations,
        evidence_items=claim.evidence_matches,
        question=sanitize_text(payload.question, 1000),
    )

    return FollowupAnswerOut(
        claim_id=claim.id,
        question=payload.question,
        answer=answer,
        referenced_sources=[
            EvidenceSourceOut(
                id=m.source.id,
                title=m.source.title,
                publisher=m.source.publisher,
                url=m.source.url,
                domain=m.source.domain,
                published_at=m.source.published_at,
                source_tier=m.source.source_tier,
                credibility_score=m.source.credibility_score,
                is_independent=m.source.is_independent,
                independence_note=m.source.independence_note,
                provider=m.source.provider,
            )
            for m in claim.evidence_matches
        ],
        limitations=limitations,
        is_demo_mode=is_demo,
    )


@router.get("/articles/{article_id}/report/json")
def download_report_json(
    article_id: str,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    article = get_authorized_article(db, article_id, current_user, require_owner=False)
    report_data = build_json_report(article)

    db.add(
        SavedReport(
            user_id=current_user.id if current_user else None,
            article_id=article.id,
            report_format="json",
            title=article.title,
            payload=report_data,
        )
    )
    db.commit()

    safe_slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", article.title.lower())[:50].strip("-") or "report"
    return JSONResponse(
        content=report_data,
        headers={"Content-Disposition": f'attachment; filename="truthtrack-{safe_slug}.json"'},
    )


@router.get("/articles/{article_id}/report/pdf")
def download_report_pdf(
    article_id: str,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    article = get_authorized_article(db, article_id, current_user, require_owner=False)
    report_data = build_json_report(article)
    pdf_bytes = build_pdf_report(report_data)

    db.add(
        SavedReport(
            user_id=current_user.id if current_user else None,
            article_id=article.id,
            report_format="pdf",
            title=article.title,
            payload={"generated_at": report_data["generated_at"]},
        )
    )
    db.commit()

    safe_slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", article.title.lower())[:50].strip("-") or "report"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="truthtrack-{safe_slug}.pdf"'},
    )
