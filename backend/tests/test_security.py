import jwt
import pytest

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)


def test_password_hash_roundtrip() -> None:
    password_hash = hash_password("Secret12345!")
    assert password_hash != "Secret12345!"
    assert verify_password("Secret12345!", password_hash)
    assert not verify_password("wrong-password", password_hash)


def test_access_token_contains_role_and_type() -> None:
    token = create_access_token(42, "customer")
    payload = decode_token(token, expected_type="access")

    assert payload["sub"] == "42"
    assert payload["role"] == "customer"
    assert payload["type"] == "access"


def test_refresh_token_cannot_be_used_as_access() -> None:
    token = create_refresh_token(42, "customer")
    with pytest.raises(jwt.InvalidTokenError):
        decode_token(token, expected_type="access")
