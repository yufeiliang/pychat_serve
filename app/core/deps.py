from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.security import verify_token
from app.crud.user_crud import get_user


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


auth_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(auth_scheme),
    db: Session = Depends(get_db),
):
    unauthorized = HTTPException(
        status_code=401, detail="请登录，Token 无效或已过期",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise unauthorized
    payload = verify_token(credentials.credentials)
    if not payload:
        raise unauthorized
    subject = payload.get("sub", "")
    if not subject.isascii() or not subject.isdigit() or len(subject) > 10:
        raise unauthorized
    user_id = int(subject)
    if not 0 < user_id <= 2_147_483_647:
        raise unauthorized
    user = get_user(db, user_id)
    if user is None:
        raise unauthorized
    return {"id": user.id, "username": user.username}
