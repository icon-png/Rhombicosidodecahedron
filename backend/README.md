# Backend

Каркас появится на Этапе 2.

Планируемая структура:

- `app/main.py` — FastAPI-приложение.
- `app/core/` — конфиг, безопасность, ошибки, логирование.
- `app/db/` — сессии, базовый класс, enum-ы, SQLAlchemy-модели.
- `app/schemas/` — Pydantic v2-схемы.
- `app/api/v1/` — REST-эндпоинты.
- `app/services/` — бизнес-логика, включая транзакцию заказа.
- `app/repositories/` — доступ к данным.
- `app/integrations/` — storage, mock-платежи.
- `alembic/` — миграции.
- `tests/` — unit/integration/e2e.
- `scripts/` — сиды и `EXPLAIN`.

Правила:

- async SQLAlchemy 2.0;
- Pydantic v2;
- Ruff + Pytest;
- никаких секретов в коде;
- критичная логика — через тесты.
