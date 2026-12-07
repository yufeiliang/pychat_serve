import unittest

from fastapi import FastAPI
from fastapi.testclient import TestClient
from jose import jwt
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.v1.auth_api import router as auth_router
from app.api.v1.user_api import router as user_router
from app.config import settings
from app.core.database import Base
from app.core.deps import get_db
from app.core.security import create_access_token, verify_password
from app.models.user import User
from scripts.migrate_user_passwords import migrate


class AuthTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite://", connect_args={"check_same_thread": False},
                                    poolclass=StaticPool)
        self.addCleanup(self.engine.dispose)
        Base.metadata.create_all(self.engine)
        self.sessions = sessionmaker(bind=self.engine)
        app = FastAPI()
        app.include_router(auth_router, prefix="/api")
        app.include_router(user_router, prefix="/api")

        def db_override():
            with self.sessions() as db:
                yield db

        app.dependency_overrides[get_db] = db_override
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def register(self):
        return self.client.post("/api/user/create", json={
            "username": "alice", "password": "test-pass-123"})

    def login(self, password="test-pass-123", username="alice"):
        return self.client.post("/api/auth/login", json={
            "username": username, "password": password})

    def test_registration_login_and_me(self):
        self.assertEqual(self.register().status_code, 200)
        with self.sessions() as db:
            stored = db.query(User).one().password
            self.assertNotEqual(stored, "test-pass-123")
            self.assertLessEqual(len(stored), 100)
            self.assertTrue(verify_password("test-pass-123", stored))
        response = self.login()
        self.assertEqual(response.status_code, 200)
        token = response.json()["data"]["access_token"]
        response = self.client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        self.assertEqual(response.json()["data"], {"id": 1, "username": "alice"})
        self.assertNotIn("password", str(response.json()))

    def test_duplicate_and_invalid_registration(self):
        self.register()
        self.assertEqual(self.register().status_code, 409)
        for username, password in [(" ", "test-pass-123"), ("alice2", "short")]:
            response = self.client.post("/api/user/create", json={
                "username": username, "password": password})
            self.assertEqual(response.status_code, 422)

    def test_wrong_password_and_unknown_user(self):
        self.register()
        wrong = self.login(password="incorrect")
        unknown = self.login(username="unknown")
        self.assertEqual(wrong.status_code, 401)
        self.assertEqual(unknown.status_code, 401)
        self.assertEqual(wrong.json(), unknown.json())

    def test_invalid_tokens_and_deleted_user(self):
        self.register()
        self.assertEqual(self.client.get("/api/auth/me").status_code, 401)
        missing_exp = jwt.encode({"sub": "1", "type": "access"},
                                 settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
        for token in ["invalid", missing_exp, create_access_token({"sub": "1"}, -1),
                      create_access_token({"sub": "admin"}),
                      create_access_token({"sub": "99999999999999999999"})]:
            response = self.client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
            self.assertEqual(response.status_code, 401)
        token = self.login().json()["data"]["access_token"]
        with self.sessions() as db:
            db.query(User).delete()
            db.commit()
        self.assertEqual(self.client.get("/api/auth/me", headers={
            "Authorization": f"Bearer {token}"}).status_code, 401)

    def test_legacy_password_migration_is_explicit_and_idempotent(self):
        with self.sessions() as db:
            db.add(User(username="alice", password="test-pass-123"))
            db.commit()
            self.assertEqual(migrate(db), 1)
            self.assertEqual(db.query(User).one().password, "test-pass-123")
        self.assertEqual(self.login().status_code, 401)
        with self.sessions() as db:
            self.assertEqual(migrate(db, apply=True), 1)
            self.assertEqual(migrate(db, apply=True), 0)
        self.assertEqual(self.login().status_code, 200)


if __name__ == "__main__":
    unittest.main()
