import os

import pytest
from pydantic import ValidationError

# Supply import-time values for the module-level settings instance.
os.environ.setdefault("DATABASE_URL", "sqlite:///./config-test.db")
os.environ.setdefault("JWT_SECRET", "test-only-secret-that-is-at-least-32-chars")

from backend.app.schemas.user import UserCreate, UserLogin


def test_registration_accepts_valid_user_and_normalizes_name():
    user = UserCreate(
        email="student@example.com",
        password="a-secure-password",
        name="  Student Name  ",
    )
    assert user.name == "Student Name"


@pytest.mark.parametrize(
    ("password", "name"),
    [
        ("short", "Student"),
        (" " * 12, "Student"),
        ("x" * 129, "Student"),
        ("a-secure-password", "   "),
        ("a-secure-password", "x" * 101),
    ],
)
def test_registration_rejects_weak_or_unbounded_fields(password, name):
    with pytest.raises(ValidationError):
        UserCreate(
            email="student@example.com",
            password=password,
            name=name,
        )


def test_login_accepts_existing_short_password_but_bounds_input():
    login = UserLogin(email="student@example.com", password="legacy")
    assert login.password == "legacy"

    with pytest.raises(ValidationError):
        UserLogin(email="student@example.com", password="x" * 129)
