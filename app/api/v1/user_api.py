from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.deps import get_db
from app.crud.user_crud import create_user, get_user_by_username
from app.schema.user_schema import ( UserCreateRequest )

router = APIRouter(prefix="/user", tags=["用户"])


@router.post("/create")
def create(user: UserCreateRequest, db: Session = Depends(get_db)):
    if get_user_by_username(db, user.username):
        raise HTTPException(status_code=409, detail="用户名已存在")
    try:
        db_user = create_user(db, user.username, user.password)
    except IntegrityError as exc:
        if get_user_by_username(db, user.username):
            raise HTTPException(status_code=409, detail="用户名已存在") from exc
        raise

    return {
        "code": 200,
        "msg": "success",
        "data": {
            "id": db_user.id,
            "username": db_user.username
        }
    }
