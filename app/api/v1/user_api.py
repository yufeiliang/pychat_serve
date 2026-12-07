from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_db
from app.crud.user_crud import create_user
from app.models.user import User
from app.schema.user_schema import ( UserCreateRequest )

router = APIRouter(prefix="/user", tags=["用户"])


@router.post("/create")
def create(user: UserCreateRequest, db: Session = Depends(get_db)):
    db_user = create_user(db, user.username, user.password)

    return {
        "code": 200,
        "msg": "success",
        "data": {
            "id": db_user.id,
            "username": db_user.username
        }
    }
