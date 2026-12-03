export type VerdictType =
  | "TRUE"
  | "MOSTLY TRUE"
  | "PARTIALLY TRUE"
  | "MISLEADING"
  | "MOSTLY FALSE"
  | "FALSE"
  | "UNVERIFIED"
  | "INSUFFICIENT EVIDENCE";

export interface UserProfile {
  full_name: string;
  organization: string;
  bio: string;
  avatar_url: string;
}

export interface UserSettings {
  theme: "light" | "dark";
  email_notifications: boolean;
  weekly_digest: boolean;
  save_history_default: boolean;
  share_anonymized_metrics: boolean;
  preferred_language: string;
}

export interface User {
  id: string;
  email: string;
  username: string;
  role: string;
  is_active: boolean;
  created_at: string;
  last_login_at?: string | null;
  profile: UserProfile;
  settings: UserSettings;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface ClaimEntity {
  id: string;
  entity_text: string;
  entity_type: string;
}

export interface EvidenceSource {
  id: string;
  title: string;
  publisher: string;
  url: string;
  domain: string;
  published_at?: string | null;
  source_tier: "primary" | "secondary" | "factcheck" | string;
  credibility_score: number;
  is_independent: boolean;
  independence_note: string;
  provider: string;
}

export interface EvidenceMatch {
  id: string;
  stance: "supporting" | "contradicting" | "neutral" | string;
  excerpt: string;
  rationale: string;
  relevance_score: number;
  source: EvidenceSource;
}

export interface VerificationResult {
  id: string;
  verdict: VerdictType;
  confidence_level: "high" | "medium" | "low";
  confidence_score: number;
  explanation: string;
  missing_context: string;
  limitations: string;
  supporting_count: number;
  contradicting_count: number;
  is_demo_mode: boolean;
  updated_at: string;
}

export interface Claim {
  id: string;
  article_id: string;
  claim_code: string;
  original_text: string;
  simplified_claim: string;
  category: string;
  importance: "high" | "medium" | "low";
  importance_score: number;
  is_factual: boolean;
  has_statistics: boolean;
  numerical_values: string[];
  dates_mentioned: string[];
  verification_status: string;
  is_user_edited: boolean;
  position_index: number;
  entities: ClaimEntity[];
  evidence_matches: EvidenceMatch[];
  verification_result?: VerificationResult | null;
}

export interface CredibilityIndicator {
  key: string;
  label: string;
  status: "good" | "warn" | "low";
  detail: string;
}

export interface SourceCredibility {
  overall_score: number;
  rating_label: string;
  publisher_transparency: number;
  author_availability: boolean;
  citation_density: number;
  sensationalism_score: number;
  headline_consistency: number;
  publication_date_present: boolean;
  documentation_present: boolean;
  indicators: CredibilityIndicator[];
  assessment_summary: string;
}

export interface ArticleSummary {
  id: string;
  input_type: string;
  source_url?: string | null;
  domain?: string | null;
  title: string;
  author?: string | null;
  published_at?: string | null;
  language: string;
  primary_category: string;
  status: string;
  summary: string;
  word_count: number;
  is_public_sample: boolean;
  is_demo_data: boolean;
  claims_count: number;
  created_at: string;
  updated_at: string;
  credibility_score?: number | null;
  overall_verdict?: VerdictType | string | null;
}

export interface ArticleDetail extends ArticleSummary {
  error_message?: string | null;
  raw_text: string;
  cleaned_text: string;
  extraction_method: string;
  claims: Claim[];
  credibility?: SourceCredibility | null;
}

export interface HistoryItem {
  id: string;
  article_id: string;
  title_snapshot: string;
  category_snapshot: string;
  overall_verdict: string;
  claims_count: number;
  verified_true_count: number;
  false_or_misleading_count: number;
  unverified_count: number;
  credibility_score: number;
  created_at: string;
}

export interface DashboardStats {
  total_articles: number;
  total_claims: number;
  verified_claims: number;
  false_claims: number;
  misleading_claims: number;
  unverified_claims: number;
  verdict_distribution: { verdict: string; count: number }[];
  category_breakdown: { category: string; count: number }[];
  weekly_trends: { date: string; full_date: string; articles: number; claims: number }[];
  recent_reports: ArticleSummary[];
  recent_activity: {
    id: string;
    action: string;
    resource_type: string;
    resource_id?: string | null;
    created_at: string;
    details: Record<string, unknown>;
  }[];
}

export interface PlatformStats {
  total_articles_analyzed: number;
  total_claims_checked: number;
  verified_claims_count: number;
  active_sources_count: number;
  demo_mode: boolean;
}

export interface ProviderStatus {
  demo_mode: boolean;
  providers: Record<
    string,
    {
      configured: boolean;
      mode: string;
      description: string;
    }
  >;
}

export interface ExplorerResponse {
  demo_mode: boolean;
  news_provider_configured: boolean;
  articles: ArticleSummary[];
  disputed_claims: Claim[];
  recently_verified_claims: Claim[];
  trending_topics: { topic: string; claims_count: number }[];
}

export interface FollowupAnswer {
  claim_id: string;
  question: string;
  answer: string;
  referenced_sources: EvidenceSource[];
  limitations: string;
  is_demo_mode: boolean;
}

export const CLAIM_CATEGORIES = [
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
] as const;

export const VERDICT_OPTIONS = [
  "TRUE",
  "MOSTLY TRUE",
  "PARTIALLY TRUE",
  "MISLEADING",
  "MOSTLY FALSE",
  "FALSE",
  "UNVERIFIED",
  "INSUFFICIENT EVIDENCE",
] as const;
