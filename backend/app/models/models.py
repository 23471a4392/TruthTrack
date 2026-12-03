from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def new_uuid() -> str:
    return str(uuid.uuid4())


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    username: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    role: Mapped[str] = mapped_column(String(32), default="analyst", nullable=False)
    last_login_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    profile: Mapped[Optional["UserProfile"]] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    settings: Mapped[Optional["UserSetting"]] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    articles: Mapped[List["Article"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    history_entries: Mapped[List["AnalysisHistory"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    saved_reports: Mapped[List["SavedReport"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    audit_logs: Mapped[List["AuditLog"]] = relationship(back_populates="user", cascade="all, delete-orphan")


class UserProfile(Base, TimestampMixin):
    __tablename__ = "user_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    full_name: Mapped[str] = mapped_column(String(150), default="", nullable=False)
    organization: Mapped[str] = mapped_column(String(150), default="", nullable=False)
    bio: Mapped[str] = mapped_column(Text, default="", nullable=False)
    avatar_url: Mapped[str] = mapped_column(Text, default="", nullable=False)

    user: Mapped["User"] = relationship(back_populates="profile")


class UserSetting(Base, TimestampMixin):
    __tablename__ = "user_settings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    theme: Mapped[str] = mapped_column(String(20), default="light", nullable=False)
    email_notifications: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    weekly_digest: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    save_history_default: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    share_anonymized_metrics: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    preferred_language: Mapped[str] = mapped_column(String(16), default="en", nullable=False)

    user: Mapped["User"] = relationship(back_populates="settings")


class Article(Base, TimestampMixin):
    __tablename__ = "articles"
    __table_args__ = (
        Index("ix_articles_user_created", "user_id", "created_at"),
        Index("ix_articles_category_public", "primary_category", "is_public_sample"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True
    )
    input_type: Mapped[str] = mapped_column(String(20), nullable=False)  # url | text | pdf | txt | claim
    source_url: Mapped[Optional[str]] = mapped_column(String(2048), nullable=True)
    domain: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    author: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    published_at: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    language: Mapped[str] = mapped_column(String(16), default="en", nullable=False)
    primary_category: Mapped[str] = mapped_column(String(64), default="Politics", nullable=False)
    status: Mapped[str] = mapped_column(
        String(32), default="extracted", nullable=False
    )  # queued | processing | extracted | verified | failed
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    word_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_public_sample: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_demo_data: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    user: Mapped[Optional["User"]] = relationship(back_populates="articles")
    content: Mapped[Optional["ArticleContent"]] = relationship(
        back_populates="article", uselist=False, cascade="all, delete-orphan"
    )
    claims: Mapped[List["Claim"]] = relationship(
        back_populates="article", cascade="all, delete-orphan", order_by="Claim.position_index"
    )
    credibility: Mapped[Optional["SourceCredibility"]] = relationship(
        back_populates="article", uselist=False, cascade="all, delete-orphan"
    )
    history_entries: Mapped[List["AnalysisHistory"]] = relationship(
        back_populates="article", cascade="all, delete-orphan"
    )
    saved_reports: Mapped[List["SavedReport"]] = relationship(
        back_populates="article", cascade="all, delete-orphan"
    )


class ArticleContent(Base, TimestampMixin):
    __tablename__ = "article_contents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    article_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("articles.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    cleaned_text: Mapped[str] = mapped_column(Text, nullable=False)
    file_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    extraction_method: Mapped[str] = mapped_column(String(64), default="text_input", nullable=False)

    article: Mapped["Article"] = relationship(back_populates="content")


class Claim(Base, TimestampMixin):
    __tablename__ = "claims"
    __table_args__ = (Index("ix_claims_article_category", "article_id", "category"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    article_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("articles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    claim_code: Mapped[str] = mapped_column(String(32), nullable=False)
    original_text: Mapped[str] = mapped_column(Text, nullable=False)
    simplified_claim: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(64), default="Politics", nullable=False, index=True)
    importance: Mapped[str] = mapped_column(String(20), default="medium", nullable=False)  # high | medium | low
    importance_score: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)
    is_factual: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    has_statistics: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    numerical_values: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    dates_mentioned: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    verification_status: Mapped[str] = mapped_column(
        String(32), default="pending", nullable=False
    )  # pending | verified | failed
    is_user_edited: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    position_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    article: Mapped["Article"] = relationship(back_populates="claims")
    entities: Mapped[List["ClaimEntity"]] = relationship(
        back_populates="claim", cascade="all, delete-orphan"
    )
    analysis: Mapped[Optional["ClaimAnalysis"]] = relationship(
        back_populates="claim", uselist=False, cascade="all, delete-orphan"
    )
    evidence_matches: Mapped[List["EvidenceMatch"]] = relationship(
        back_populates="claim", cascade="all, delete-orphan"
    )
    verification_result: Mapped[Optional["VerificationResult"]] = relationship(
        back_populates="claim", uselist=False, cascade="all, delete-orphan"
    )


class ClaimEntity(Base, TimestampMixin):
    __tablename__ = "claim_entities"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    claim_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("claims.id", ondelete="CASCADE"), nullable=False, index=True
    )
    entity_text: Mapped[str] = mapped_column(String(255), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(50), nullable=False)  # PERSON | ORG | LOCATION | DATE | NUMBER

    claim: Mapped["Claim"] = relationship(back_populates="entities")


class ClaimAnalysis(Base, TimestampMixin):
    __tablename__ = "claim_analyses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    claim_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("claims.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    factual_assertion: Mapped[str] = mapped_column(Text, default="", nullable=False)
    search_queries: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    similarity_top_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    provider_used: Mapped[str] = mapped_column(String(64), default="local_nlp", nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)

    claim: Mapped["Claim"] = relationship(back_populates="analysis")


class EvidenceSource(Base, TimestampMixin):
    __tablename__ = "evidence_sources"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    publisher: Mapped[str] = mapped_column(String(255), nullable=False)
    url: Mapped[str] = mapped_column(String(2048), nullable=False, index=True)
    domain: Mapped[str] = mapped_column(String(255), nullable=False)
    published_at: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    source_tier: Mapped[str] = mapped_column(String(32), default="secondary", nullable=False)  # primary | secondary | factcheck
    credibility_score: Mapped[float] = mapped_column(Float, default=0.8, nullable=False)
    is_independent: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    independence_note: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    provider: Mapped[str] = mapped_column(String(64), default="local_corpus", nullable=False)

    matches: Mapped[List["EvidenceMatch"]] = relationship(back_populates="source", cascade="all, delete-orphan")


class EvidenceMatch(Base, TimestampMixin):
    __tablename__ = "evidence_matches"
    __table_args__ = (Index("ix_evidence_matches_claim_stance", "claim_id", "stance"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    claim_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("claims.id", ondelete="CASCADE"), nullable=False, index=True
    )
    source_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("evidence_sources.id", ondelete="CASCADE"), nullable=False, index=True
    )
    stance: Mapped[str] = mapped_column(String(24), nullable=False)  # supporting | contradicting | neutral
    excerpt: Mapped[str] = mapped_column(Text, nullable=False)
    rationale: Mapped[str] = mapped_column(Text, nullable=False)
    relevance_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    claim: Mapped["Claim"] = relationship(back_populates="evidence_matches")
    source: Mapped["EvidenceSource"] = relationship(back_populates="matches")


class VerificationResult(Base, TimestampMixin):
    __tablename__ = "verification_results"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    claim_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("claims.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    verdict: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    confidence_level: Mapped[str] = mapped_column(String(20), nullable=False)  # high | medium | low
    confidence_score: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)
    explanation: Mapped[str] = mapped_column(Text, nullable=False)
    missing_context: Mapped[str] = mapped_column(Text, default="", nullable=False)
    limitations: Mapped[str] = mapped_column(Text, nullable=False)
    supporting_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    contradicting_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_demo_mode: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    claim: Mapped["Claim"] = relationship(back_populates="verification_result")


class SourceCredibility(Base, TimestampMixin):
    __tablename__ = "source_credibility"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    article_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("articles.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    overall_score: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)
    rating_label: Mapped[str] = mapped_column(String(48), default="Moderate Transparency", nullable=False)
    publisher_transparency: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)
    author_availability: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    citation_density: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    sensationalism_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    headline_consistency: Mapped[float] = mapped_column(Float, default=75.0, nullable=False)
    publication_date_present: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    documentation_present: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    indicators: Mapped[List[dict]] = mapped_column(JSON, default=list, nullable=False)
    assessment_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)

    article: Mapped["Article"] = relationship(back_populates="credibility")


class AnalysisHistory(Base, TimestampMixin):
    __tablename__ = "analysis_history"
    __table_args__ = (Index("ix_history_user_created", "user_id", "created_at"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    article_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("articles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title_snapshot: Mapped[str] = mapped_column(String(500), nullable=False)
    category_snapshot: Mapped[str] = mapped_column(String(64), nullable=False)
    overall_verdict: Mapped[str] = mapped_column(String(32), default="UNVERIFIED", nullable=False, index=True)
    claims_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    verified_true_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    false_or_misleading_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    unverified_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    credibility_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    user: Mapped["User"] = relationship(back_populates="history_entries")
    article: Mapped["Article"] = relationship(back_populates="history_entries")


class SavedReport(Base, TimestampMixin):
    __tablename__ = "saved_reports"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True
    )
    article_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("articles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    report_format: Mapped[str] = mapped_column(String(16), default="json", nullable=False)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    payload: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    user: Mapped[Optional["User"]] = relationship(back_populates="saved_reports")
    article: Mapped["Article"] = relationship(back_populates="saved_reports")


class AuditLog(Base, TimestampMixin):
    __tablename__ = "audit_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    action: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    resource_type: Mapped[str] = mapped_column(String(64), nullable=False)
    resource_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    ip_address: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    details: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    user: Mapped[Optional["User"]] = relationship(back_populates="audit_logs")
