from uuid import uuid4

from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.db.enums import UserRole
from app.db.models.user import User

PASSWORD = "Customer12345!"


async def _register(client: AsyncClient, email: str) -> None:
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": PASSWORD,
            "full_name": "Тестовый пользователь",
            "phone": "+79990000000",
        },
    )
    assert response.status_code == 201, response.text


async def _login(client: AsyncClient, email: str) -> str:
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": PASSWORD},
    )
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


async def test_register_login_me_refresh_logout(client: AsyncClient) -> None:
    email = f"user-{uuid4().hex[:8]}@example.com"
    await _register(client, email)

    access_token = await _login(client, email)
    assert client.cookies.get("refresh_token") is not None

    response = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert response.status_code == 200
    assert response.json()["email"] == email
    assert response.json()["role"] == "customer"

    response = await client.post("/api/v1/auth/refresh")
    assert response.status_code == 200
    assert response.json()["access_token"]

    response = await client.post("/api/v1/auth/logout")
    assert response.status_code == 200
    assert client.cookies.get("refresh_token") is None

    response = await client.post("/api/v1/auth/refresh")
    assert response.status_code == 401


async def test_duplicate_email_is_rejected(client: AsyncClient) -> None:
    email = f"dup-{uuid4().hex[:8]}@example.com"
    await _register(client, email)

    response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": email.upper(),
            "password": PASSWORD,
            "full_name": "Другой пользователь",
        },
    )
    assert response.status_code == 409


async def test_wrong_password_is_rejected(client: AsyncClient) -> None:
    email = f"wrong-{uuid4().hex[:8]}@example.com"
    await _register(client, email)

    response = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "not-the-password"},
    )
    assert response.status_code == 401


async def test_customer_cannot_access_admin(client: AsyncClient) -> None:
    email = f"customer-{uuid4().hex[:8]}@example.com"
    await _register(client, email)
    access_token = await _login(client, email)
    headers = {"Authorization": f"Bearer {access_token}"}

    response = await client.get("/api/v1/admin/ping", headers=headers)
    assert response.status_code == 403

    response = await client.get("/api/v1/customer/ping", headers=headers)
    assert response.status_code == 200


async def test_admin_can_access_admin(
    client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    email = f"admin-{uuid4().hex[:8]}@example.com"
    db_session.add(
        User(
            email=email,
            password_hash=hash_password(PASSWORD),
            full_name="Администратор",
            role=UserRole.ADMIN,
        )
    )
    await db_session.commit()

    access_token = await _login(client, email)
    headers = {"Authorization": f"Bearer {access_token}"}

    response = await client.get("/api/v1/admin/ping", headers=headers)
    assert response.status_code == 200
    assert response.json()["role"] == "admin"

    response = await client.get("/api/v1/manager/ping", headers=headers)
    assert response.status_code == 200
