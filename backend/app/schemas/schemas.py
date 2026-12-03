from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, EmailStr, Field


CLAIM_CATEGORIES = [
    "Politics",
    "Economy",
    "Health",
    "Science",
    "Technology",
    "Environment",
    "Sports",
    "Education",
    "Crime",
    "International Affairs",
    "Social Issues",
]

VERDICT_TYPES = [
    "TRUE",
    "MOSTLY TRUE",
    "PARTIALLY TRUE",
    "MISLEADING",
    "MOSTLY FALSE",
    "FALSE",
    "UNVERIFIED",
    "INSUFFICIENT EVIDENCE",
]


class RegisterRequest(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_.-]+$")
    password: str = Field(..., min_length=8, max_length=128)
    full_name: str = Field(default="", max_length=150)
    organization: str = Field(default="", max_length=150)


class LoginRequest(BaseModel):
    email_or_username: str = Field(..., min_length=2, max_length=255)
    password: str = Field(..., min_length=1, max_length=128)


class ProfileOut(BaseModel):
    full_name: str
    organization: str
    bio: str
    avatar_url: str


class SettingsOut(BaseModel):
    theme: str
    email_notifications: bool
    weekly_digest: bool
    save_history_default: bool
    share_anonymized_metrics: bool
    preferred_language: str


class UserOut(BaseModel):
    id: str
    email: str
    username: str
    role: str
    is_active: bool
    created_at: datetime
    last_login_at: Optional[datetime] = None
    profile: ProfileOut
    settings: SettingsOut


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, max_length=150)
    organization: Optional[str] = Field(default=None, max_length=150)
    bio: Optional[str] = Field(default=None, max_length=1000)
    avatar_url: Optional[str] = Field(default=None, max_length=2048)


class PasswordChangeRequest(BaseModel):
    current_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=8, max_length=128)


class SettingsUpdateRequest(BaseModel):
    theme: Optional[Literal["light", "dark"]] = None
    email_notifications: Optional[bool] = None
    weekly_digest: Optional[bool] = None
    save_history_default: Optional[bool] = None
    share_anonymized_metrics: Optional[bool] = None
    preferred_language: Optional[str] = Field(default=None, max_length=16)


class ArticleUrlRequest(BaseModel):
    url: str = Field(..., min_length=8, max_length=2048)
    auto_verify: bool = True


class ArticleTextRequest(BaseModel):
    title: Optional[str] = Field(default=None, max_length=500)
    text: str = Field(..., min_length=40, max_length=150000)
    author: Optional[str] = Field(default=None, max_length=255)
    source_name: Optional[str] = Field(default=None, max_length=255)
    published_at: Optional[str] = Field(default=None, max_length=64)
    auto_verify: bool = True


class ClaimCreateRequest(BaseModel):
    original_text: str = Field(..., min_length=8, max_length=2000)
    simplified_claim: Optional[str] = Field(default=None, max_length=1000)
    category: str = Field(default="Politics")
    importance: Literal["high", "medium", "low"] = "medium"


class ClaimUpdateRequest(BaseModel):
    original_text: Optional[str] = Field(default=None, min_length=8, max_length=2000)
    simplified_claim: Optional[str] = Field(default=None, min_length=5, max_length=1000)
    category: Optional[str] = None
    importance: Optional[Literal["high", "medium", "low"]] = None


class ClaimPriorityUpdateRequest(BaseModel):
    importance: Literal["high", "medium", "low"]


class ClaimEntityOut(BaseModel):
    id: str
    entity_text: str
    entity_type: str


class EvidenceSourceOut(BaseModel):
    id: str
    title: str
    publisher: str
    url: str
    domain: str
    published_at: Optional[str] = None
    source_tier: str
    credibility_score: float
    is_independent: bool
    independence_note: str
    provider: str


class EvidenceMatchOut(BaseModel):
    id: str
    stance: str
    excerpt: str
    rationale: str
    relevance_score: float
    source: EvidenceSourceOut


class VerificationResultOut(BaseModel):
    id: str
    verdict: str
    confidence_level: str
    confidence_score: float
    explanation: str
    missing_context: str
    limitations: str
    supporting_count: int
    contradicting_count: int
    is_demo_mode: bool
    updated_at: datetime


class ClaimOut(BaseModel):
    id: str
    article_id: str
    claim_code: str
    original_text: str
    simplified_claim: str
    category: str
    importance: str
    importance_score: float
    is_factual: bool
    has_statistics: bool
    numerical_values: List[str]
    dates_mentioned: List[str]
    verification_status: str
    is_user_edited: bool
    position_index: int
    entities: List[ClaimEntityOut] = []
    evidence_matches: List[EvidenceMatchOut] = []
    verification_result: Optional[VerificationResultOut] = None


class SourceCredibilityOut(BaseModel):
    overall_score: float
    rating_label: str
    publisher_transparency: float
    author_availability: bool
    citation_density: float
    sensationalism_score: float
    headline_consistency: float
    publication_date_present: bool
    documentation_present: bool
    indicators: List[Dict[str, Any]]
    assessment_summary: str


class ArticleSummaryOut(BaseModel):
    id: str
    input_type: str
    source_url: Optional[str] = None
    domain: Optional[str] = None
    title: str
    author: Optional[str] = None
    published_at: Optional[str] = None
    language: str
    primary_category: str
    status: str
    summary: str
    word_count: int
    is_public_sample: bool
    is_demo_data: bool
    claims_count: int
    created_at: datetime
    updated_at: datetime
    credibility_score: Optional[float] = None
    overall_verdict: Optional[str] = None


class ArticleDetailOut(ArticleSummaryOut):
    error_message: Optional[str] = None
    raw_text: str = ""
    cleaned_text: str = ""
    extraction_method: str = ""
    claims: List[ClaimOut] = []
    credibility: Optional[SourceCredibilityOut] = None


class SingleClaimCheckRequest(BaseModel):
    claim_text: str = Field(..., min_length=6, max_length=2000)
    context: Optional[str] = Field(default=None, max_length=2000)


class FollowupQuestionRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=1000)


class FollowupAnswerOut(BaseModel):
    claim_id: str
    question: str
    answer: str
    referenced_sources: List[EvidenceSourceOut]
    limitations: str
    is_demo_mode: bool


class HistoryItemOut(BaseModel):
    id: str
    article_id: str
    title_snapshot: str
    category_snapshot: str
    overall_verdict: str
    claims_count: int
    verified_true_count: int
    false_or_misleading_count: int
    unverified_count: int
    credibility_score: float
    created_at: datetime


class BulkDeleteRequest(BaseModel):
    ids: List[str] = Field(..., min_length=1)


class DashboardStatsOut(BaseModel):
    total_articles: int
    total_claims: int
    verified_claims: int
    false_claims: int
    misleading_claims: int
    unverified_claims: int
    verdict_distribution: List[Dict[str, Any]]
    category_breakdown: List[Dict[str, Any]]
    weekly_trends: List[Dict[str, Any]]
    recent_reports: List[ArticleSummaryOut]
    recent_activity: List[Dict[str, Any]]


class PlatformStatsOut(BaseModel):
    total_articles_analyzed: int
    total_claims_checked: int
    verified_claims_count: int
    active_sources_count: int
    demo_mode: bool
