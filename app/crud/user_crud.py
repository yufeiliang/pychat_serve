from sqlalchemy.orm import Session

from app.models.user import User
from app.core.security import hash_password


def create_user(db: Session, username: str, password: str):
    user = User(username=username, password=hash_password(password))

    db.add(user)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(user)

    return user


def get_user(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_username(db: Session, username: str):
    return db.query(User).filter(User.username == username).first()
