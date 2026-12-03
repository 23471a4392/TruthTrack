from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.database.session import Base, SessionLocal, engine
from app.models.models import Article, User, UserProfile, UserSetting
from app.services.article_extraction.extractor import ExtractedArticle, build_summary, clean_article_text
from app.services.pipeline import persist_extracted_article

SAMPLE_ARTICLES = [
    {
        "title": "Global Temperatures and Renewable Power Hit Historic Benchmarks in 2023–2024",
        "author": "Elena Vance, Environment Desk",
        "domain": "sample.truthtrack.local",
        "published_at": "2025-01-14",
        "text": (
            "World Meteorological Organization data confirms 2024 as the warmest year on record at about 1.55°C above pre-industrial levels. "
            "NASA analysis also confirmed 2023 as the warmest year since modern recordkeeping began in 1880. "
            "According to the International Energy Agency, global annual renewable capacity additions increased by almost 50% to nearly 510 gigawatts in 2023, led by solar PV. "
            "Human activities, principally through greenhouse gas emissions, have unequivocally caused global warming according to the IPCC AR6 synthesis report."
        ),
    },
    {
        "title": "Demographic Shift: India Surpasses China as World's Most Populous Nation",
        "author": "Arjun Mehta, Global Affairs",
        "domain": "sample.truthtrack.local",
        "published_at": "2024-06-18",
        "text": (
            "India has the world's largest population with over 1.425 billion residents, surpassing China according to United Nations DESA projections. "
            "Meanwhile, World Bank figures indicate nearly 700 million people worldwide still live in extreme poverty on less than $2.15 per day. "
            "UNESCO Institute for Statistics reports global adult literacy stands near 87%, with 754 million adults still lacking basic reading and writing skills."
        ),
    },
    {
        "title": "Viral Health & Science Myths Under Scrutiny: Vaccines, Antibiotics, and Climate Claims",
        "author": "Dr. Clara Lin, Health & Science Verification",
        "domain": "sample.truthtrack.local",
        "published_at": "2024-11-05",
        "text": (
            "Childhood vaccines including MMR cause autism in young children, according to a widely shared social media post. "
            "Another viral thread claims antibiotics cure viral infections like the common cold and influenza rapidly. "
            "A third post asserts that global warming is a hoax and Earth is actually cooling rather than warming."
        ),
    },
    {
        "title": "Global Economic Outlook & AI Compute Expansion in 2024",
        "author": "Marcus Sterling, Markets & Tech",
        "domain": "sample.truthtrack.local",
        "published_at": "2024-10-25",
        "text": (
            "The International Monetary Fund projects global economic growth to hold steady at 3.2 percent in 2024 and 2025 while headline inflation declines toward 5.8 percent. "
            "According to the Stanford AI Index Report 2024, industry produced 51 notable machine learning models in 2023 compared to 15 from academia."
        ),
    },
]


def seed_database(db: Session) -> None:
    if db.query(User).count() == 0:
        demo_user = User(
            email="demo@truthtrack.local",
            username="demo_analyst",
            hashed_password=hash_password("TruthTrack2026!"),
            role="analyst",
            is_active=True,
        )
        db.add(demo_user)
        db.flush()
        db.add(
            UserProfile(
                user_id=demo_user.id,
                full_name="Mira Kapoor",
                organization="TruthTrack Investigative Desk",
                bio="Senior fact-checking researcher focusing on climate, public health, and macroeconomic claims.",
                avatar_url="",
            )
        )
        db.add(UserSetting(user_id=demo_user.id, theme="light", email_notifications=True, save_history_default=True))
        db.commit()
        db.refresh(demo_user)
    else:
        demo_user = db.query(User).filter(User.email == "demo@truthtrack.local").first()

    if db.query(Article).filter(Article.is_public_sample.is_(True)).count() == 0:
        for sample in SAMPLE_ARTICLES:
            cleaned = clean_article_text(sample["text"])
            extracted = ExtractedArticle(
                title=sample["title"],
                author=sample["author"],
                domain=sample["domain"],
                published_at=sample["published_at"],
                language="en",
                raw_text=sample["text"],
                cleaned_text=cleaned,
                summary=build_summary(cleaned),
                word_count=len(cleaned.split()),
                extraction_method="demo_seed_corpus",
            )
            persist_extracted_article(
                db=db,
                extracted=extracted,
                input_type="text",
                user=demo_user,
                auto_verify=True,
                is_public_sample=True,
                is_demo_data=True,
            )


def init_database() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
