from collections.abc import Generator

from fastapi import Depends, Header, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.session import SessionLocal
from app.models.user import User
from app.core.config import settings
from app.core.errors import ApiError
from app.services.auth import decode_supabase_token
from app.services.users import get_or_create_authenticated_user, get_or_create_demo_user


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    db: Session = Depends(get_db),
    authorization: str | None = Header(default=None),
) -> User:
    if settings.preview_read_only and not settings.invite_only:
        raise ApiError("只读预览需要邀请名单", status.HTTP_503_SERVICE_UNAVAILABLE)
    if not settings.uses_supabase_auth:
        if settings.invite_only:
            raise ApiError("邀请模式需要独立登录", status.HTTP_503_SERVICE_UNAVAILABLE)
        return get_or_create_demo_user(db)

    if not authorization or not authorization.startswith("Bearer "):
        raise ApiError("请先登录后再访问", status.HTTP_401_UNAUTHORIZED)

    token = authorization.removeprefix("Bearer ").strip()
    if not token:
        raise ApiError("请先登录后再访问", status.HTTP_401_UNAUTHORIZED)

    identity = decode_supabase_token(token)
    if settings.invite_only and identity.subject not in settings.invited_subjects:
        raise ApiError("此账号尚未获邀参加预发布", status.HTTP_403_FORBIDDEN)
    if settings.preview_read_only:
        # Even a GET normally syncs profile metadata. Never provision or update here.
        user = db.scalar(select(User).where(User.auth_subject == identity.subject))
        if user is None:
            raise ApiError("只读预览需要已关联的账号", status.HTTP_403_FORBIDDEN)
        return user
    return get_or_create_authenticated_user(
        db,
        auth_subject=identity.subject,
        email=identity.email,
        display_name=identity.display_name,
        avatar_url=identity.avatar_url,
    )


def get_file_storage(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    from app.services.file_storage import managed_file_store
    with managed_file_store(db) as store:
        yield store
