import os

import pytest
from pydantic import ValidationError

# Provide import-time values for the module-level settings instance.
os.environ.setdefault("DATABASE_URL", "sqlite:///./config-test.db")
os.environ.setdefault("JWT_SECRET", "test-only-secret-that-is-at-least-32-chars")

from backend.app.core.config import Settings


def make_settings(**overrides):
    values = {
        "DATABASE_URL": "sqlite:///./config-test.db",
        "JWT_SECRET": "a" * 64,
    }
    values.update(overrides)
    return Settings(_env_file=None, **values)


def test_settings_accept_a_long_unique_secret():
    settings = make_settings()
    assert settings.JWT_SECRET == "a" * 64


@pytest.mark.parametrize(
    "secret",
    [
        "short",
        " " * 40,
        "replace-with-a-random-secret-generated-for-this-installation",
        "change-this-in-local-env-and-do-not-use-it",
    ],
)
def test_settings_reject_weak_or_placeholder_secrets(secret):
    with pytest.raises(ValidationError):
        make_settings(JWT_SECRET=secret)


@pytest.mark.parametrize("lifetime", [0, -1, 1441])
def test_settings_rejects_unsafe_token_lifetimes(lifetime):
    with pytest.raises(ValidationError):
        make_settings(JWT_EXPIRE_MINUTES=lifetime)
