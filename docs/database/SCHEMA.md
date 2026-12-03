# TruthTrack Database Schema

Normalized relational schema (SQLite for local dev, PostgreSQL-compatible via SQLAlchemy 2.0 + Alembic):

1. `users` — Core credentials (`id`, `email`, `username`, `hashed_password`, `role`, `is_active`, `last_login_at`).
2. `user_profiles` — Researcher metadata (`full_name`, `organization`, `bio`, `avatar_url`).
3. `user_settings` — Persisted UI/notification/privacy preferences (`theme`, `email_notifications`, `weekly_digest`, `save_history_default`, `share_anonymized_metrics`, `preferred_language`).
4. `articles` — Article & standalone claim submissions (`input_type`, `source_url`, `domain`, `title`, `author`, `published_at`, `language`, `primary_category`, `status`, `summary`, `word_count`, `is_public_sample`, `is_demo_data`).
5. `article_contents` — Raw and boilerplate-stripped text (`raw_text`, `cleaned_text`, `file_name`, `extraction_method`).
6. `claims` — Extracted and user-curated factual statements (`claim_code`, `original_text`, `simplified_claim`, `category`, `importance`, `importance_score`, `has_statistics`, `numerical_values`, `dates_mentioned`, `verification_status`).
7. `claim_entities` — Extracted named entities (`entity_text`, `entity_type`).
8. `claim_analyses` — NLP/similarity query metadata (`factual_assertion`, `search_queries`, `similarity_top_score`, `provider_used`).
9. `evidence_sources` — Deduplicated external/corpus references (`title`, `publisher`, `url`, `domain`, `published_at`, `source_tier`, `credibility_score`, `is_independent`, `independence_note`, `provider`).
10. `evidence_matches` — Claim-to-source stance mapping (`stance`, `excerpt`, `rationale`, `relevance_score`).
11. `verification_results` — Final verdict (`verdict`, `confidence_level`, `confidence_score`, `explanation`, `missing_context`, `limitations`, `supporting_count`, `contradicting_count`, `is_demo_mode`).
12. `source_credibility` — Article-level transparency assessment (`overall_score`, `rating_label`, `publisher_transparency`, `author_availability`, `citation_density`, `sensationalism_score`, `headline_consistency`, `indicators`).
13. `analysis_history` — Per-user saved analysis snapshots for fast filtering/search (`title_snapshot`, `category_snapshot`, `overall_verdict`, `claims_count`, `credibility_score`).
14. `saved_reports` — Audit trail of generated PDF/JSON downloads (`report_format`, `title`, `payload`).
15. `audit_logs` — Security and activity audit trail (`action`, `resource_type`, `resource_id`, `ip_address`, `details`).
