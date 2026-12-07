from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.core.deps import get_current_user, get_db
from app.core.security import create_access_token, hash_password, verify_password
from app.crud.user_crud import get_user_by_username
from app.schema.user_schema import LoginRequest

router = APIRouter(prefix="/auth", tags=["认证"])
_dummy_hash = hash_password("unused-dummy-password")


@router.post("/login")
def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    user = get_user_by_username(db, credentials.username)
    valid = verify_password(credentials.password, user.password if user else _dummy_hash)
    if not user or not valid:
        raise HTTPException(status_code=401, detail="用户名或密码错误",
                            headers={"WWW-Authenticate": "Bearer"})
    token = create_access_token({"sub": str(user.id)})
    return {
        "code": 200, "msg": "success",
        "data": {
            "access_token": token, "token_type": "bearer",
            "expires_in": settings.JWT_EXPIRE_MINUTES * 60,
            "user": {"id": user.id, "username": user.username},
        },
    }


@router.get("/me")
def me(user=Depends(get_current_user)):
    return {"code": 200, "msg": "success", "data": user}
