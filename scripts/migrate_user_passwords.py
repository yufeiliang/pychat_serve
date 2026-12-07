"""Convert legacy plaintext passwords; preview by default, --apply to commit."""
import argparse

from app.core.database import SessionLocal
from app.core.security import hash_password, password_hasher
from app.models.user import User


def migrate(db, apply=False):
    count = 0
    try:
        for user in db.query(User).all():
            if not user.password or password_hasher.identify(user.password):
                continue
            if user.password.startswith("$"):
                raise ValueError(f"Unsupported password hash for user id {user.id}")
            count += 1
            if apply:
                user.password = hash_password(user.password)
        if apply:
            db.commit()
        return count
    except Exception:
        db.rollback()
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    with SessionLocal() as db:
        count = migrate(db, args.apply)
    print(f"{'Migrated' if args.apply else 'Would migrate'} {count} plaintext passwords")
