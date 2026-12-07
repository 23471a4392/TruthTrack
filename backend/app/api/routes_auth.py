from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.api.deps import bearer_scheme, get_current_user, serialize_user
from app.core.token_blacklist import token_blacklist
from app.core.username_policy import validate_username_policy
from app.core.security import (
    create_access_token,
    decode_access_token,
    enforce_rate_limit,
    hash_password,
    sanitize_text,
    validate_password_strength,
    verify_password,
)
from app.database.session import get_db
from app.models.models import AnalysisHistory, Article, AuditLog, User, UserProfile, UserSetting
from app.schemas.schemas import (
    LoginRequest,
    PasswordChangeRequest,
    ProfileUpdateRequest,
    RegisterRequest,
    SettingsUpdateRequest,
    TokenResponse,
    UserOut,
)

router = APIRouter(prefix="/auth", tags=["Authentication & Account"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    enforce_rate_limit(request, scope="auth_register", limit=20)

    pw_err = validate_password_strength(payload.password)
    if pw_err:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=pw_err)

    email_norm = payload.email.strip().lower()
    try:
        username_norm = validate_username_policy(payload.username)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc

    existing = (
        db.query(User)
        .filter(or_(User.email == email_norm, User.username == username_norm))
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with that email or username already exists.",
        )

    user = User(
        email=email_norm,
        username=username_norm,
        hashed_password=hash_password(payload.password),
        role="analyst",
        is_active=True,
        last_login_at=datetime.now(timezone.utc),
    )
    db.add(user)
    db.flush()

    db.add(
        UserProfile(
            user_id=user.id,
            full_name=sanitize_text(payload.full_name, 150),
            organization=sanitize_text(payload.organization, 150),
        )
    )
    db.add(UserSetting(user_id=user.id))
    db.add(
        AuditLog(
            user_id=user.id,
            action="user_registered",
            resource_type="user",
            resource_id=user.id,
            ip_address=request.client.host if request.client else None,
        )
    )
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id)
    return TokenResponse(access_token=token, user=serialize_user(user))


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    enforce_rate_limit(request, scope="auth_login", limit=25)

    identifier = payload.email_or_username.strip().lower()
    user = (
        db.query(User)
        .filter(or_(User.email == identifier, User.username == identifier))
        .first()
    )
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email/username or password.",
        )
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is disabled.")

    user.last_login_at = datetime.now(timezone.utc)
    db.add(
        AuditLog(
            user_id=user.id,
            action="user_login",
            resource_type="user",
            resource_id=user.id,
            ip_address=request.client.host if request.client else None,
        )
    )
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id)
    return TokenResponse(access_token=token, user=serialize_user(user))


@router.post("/logout")
def logout(request: Request, credentials=Depends(bearer_scheme), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if credentials and credentials.credentials:
        payload = decode_access_token(credentials.credentials)
        token_blacklist.revoke(str(payload.get("jti", "")), float(payload.get("exp", 0)))
    db.add(
        AuditLog(
            user_id=current_user.id,
            action="user_logout",
            resource_type="user",
            resource_id=current_user.id,
            ip_address=request.client.host if request.client else None,
        )
    )
    db.commit()
    return {"message": "Signed out successfully."}


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return serialize_user(current_user)


@router.put("/profile", response_model=UserOut)
def update_profile(
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = current_user.profile
    if not profile:
        profile = UserProfile(user_id=current_user.id)
        db.add(profile)

    if payload.full_name is not None:
        profile.full_name = sanitize_text(payload.full_name, 150)
    if payload.organization is not None:
        profile.organization = sanitize_text(payload.organization, 150)
    if payload.bio is not None:
        profile.bio = sanitize_text(payload.bio, 1000)
    if payload.avatar_url is not None:
        avatar = payload.avatar_url.strip()
        if avatar and not (avatar.startswith("https://") or avatar.startswith("http://") or avatar.startswith("data:image/")):
            raise HTTPException(status_code=400, detail="Avatar URL must use http(s) or a valid image data URI.")
        profile.avatar_url = avatar[:2048]

    db.commit()
    db.refresh(current_user)
    return serialize_user(current_user)


@router.put("/password")
def change_password(
    payload: PasswordChangeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(payload.current_password, current_user.hashed_password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect.")

    if payload.new_password == payload.current_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="New password must be different from your current password.")
    pw_err = validate_password_strength(payload.new_password)
    if pw_err:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=pw_err)

    current_user.hashed_password = hash_password(payload.new_password)
    db.add(
        AuditLog(
            user_id=current_user.id,
            action="password_changed",
            resource_type="user",
            resource_id=current_user.id,
        )
    )
    db.commit()
    return {"message": "Password updated successfully."}


@router.put("/settings", response_model=UserOut)
def update_settings(
    payload: SettingsUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sett = current_user.settings
    if not sett:
        sett = UserSetting(user_id=current_user.id)
        db.add(sett)

    for field in (
        "theme",
        "email_notifications",
        "weekly_digest",
        "save_history_default",
        "share_anonymized_metrics",
        "preferred_language",
    ):
        val = getattr(payload, field)
        if val is not None:
            setattr(sett, field, val)

    db.commit()
    db.refresh(current_user)
    return serialize_user(current_user)


@router.get("/export")
def export_user_data(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user_articles = db.query(Article).filter(Article.user_id == current_user.id).all()
    history = db.query(AnalysisHistory).filter(AnalysisHistory.user_id == current_user.id).all()
    return {
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "account": serialize_user(current_user).model_dump(),
        "articles_count": len(user_articles),
        "history": [
            {
                "id": h.id,
                "article_id": h.article_id,
                "title": h.title_snapshot,
                "category": h.category_snapshot,
                "overall_verdict": h.overall_verdict,
                "claims_count": h.claims_count,
                "credibility_score": h.credibility_score,
                "created_at": h.created_at.isoformat(),
            }
            for h in history
        ],
    }


@router.delete("/account")
def delete_account(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.delete(current_user)
    db.commit()
    return {"message": "Account and all private records permanently deleted."}
