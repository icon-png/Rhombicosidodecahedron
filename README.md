# Ромбоикосододекаэдр

Интернет-магазин коллекционных и кастомных 3D-печатных фигурок.
Учебный командный проект: «Разработка на JavaScript» + «Базы данных».

## Статус

Этап 3 — каталог, поиск, фильтры, карточка товара, корзина и избранное.

Уже работает:

- 22 таблицы, Alembic-миграции, сиды;
- VIEW `v_storefront_products` и `v_sales_analytics`;
- GIN-индексы `pg_trgm` и индексы под фильтры;
- `GET /health`;
- регистрация, логин, refresh, logout, `/auth/me`;
- роли `customer`, `manager`, `admin` и проверки RBAC;
- API каталога с поиском, фильтрами, сортировкой и пагинацией;
- карточка товара с вариантами и остатками;
- корзина и избранное;
- админка товаров, вариантов, цен и остатков;
- React SPA: главная, каталог, карточка, корзина, избранное, вход,
  регистрация, кабинет, админка;
- CI для backend и frontend.

Этап 4: checkout, транзакционное списание остатков, статусы заказов,
кастомные заявки с файлами, отзывы и интерфейс менеджера.

## Стек

- **Backend:** Python 3.12+, FastAPI, SQLAlchemy 2.0 (async), Alembic, Pydantic v2.
- **Frontend:** React 18+, TypeScript (strict), Vite, Tailwind CSS, React Router, TanStack Query.
- **Database:** PostgreSQL 16.
- **Tests:** Pytest, pytest-asyncio, httpx; Vitest, Testing Library.
- **Lint/format:** Ruff; ESLint.
- **Infra:** Docker + Docker Compose.
- **CI:** GitHub Actions (lint, tests, build). CD в рамках проекта не настраивается.

## Структура

```text
backend/    FastAPI, SQLAlchemy, Alembic, tests
frontend/   React SPA
docs/       глоссарий, ERD, ADR, specs, AI-журнал, макеты, защита
infra/      nginx, postgres init, uploads
compose.yaml
.github/    CI, PR-шаблон, CODEOWNERS
```

## Документация

- [Глоссарий](docs/GLOSSARY.md)
- [ER-диаграмма](docs/ERD.md)
- [DBML-схема](docs/schema.dbml)
- [Словарь таблиц](docs/db/dictionary.md)
- [Задачи команды](docs/TEAM_TASKS.md)
- [Handoff и коммиты](docs/HANDOFF.md)
- [AI SDLC](docs/ai/README.md)
- [Макеты](docs/mockups/README.md)

## Запуск через Docker

```bash
docker compose up --build
```

- Frontend: `http://localhost:8080`
- Backend: `http://localhost:8000`
- API docs: `http://localhost:8000/docs`
- Postgres: `localhost:5433`

Backend при старте выполняет `alembic upgrade head` и `python -m scripts.seed`.

## Локальный запуск

### Backend

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate        # Windows PowerShell
pip install -e ".[dev]"

# Отдельный локальный PostgreSQL на порту 55432 с trust-доступом.
# Не трогает ваш системный PostgreSQL на 5432.
powershell -ExecutionPolicy Bypass -File scripts/dev_db.ps1

alembic upgrade head
python -m scripts.seed
python run.py
```

Остановить локальную БД:

```bash
powershell -ExecutionPolicy Bypass -File scripts/dev_db.ps1 -Stop
```

Если хотите использовать свой PostgreSQL, задайте `DATABASE_URL` и
`ALEMBIC_DATABASE_URL` в `.env`.

Проверки:

```bash
ruff check .
ruff format --check .
pytest
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Проверки:

```bash
npm run lint
npm run typecheck
npm run test -- --run
npm run build
```

## Демо-аккаунты

| Роль | Email | Пароль |
|---|---|---|
| admin | `admin@example.com` | `Admin12345!` |
| manager | `manager@example.com` | `Manager12345!` |
| customer | `customer@example.com` | `Customer12345!` |

Пароли можно переопределить переменными `SEED_ADMIN_PASSWORD`,
`SEED_MANAGER_PASSWORD`, `SEED_CUSTOMER_PASSWORD` перед запуском сидов.

## Команда

| Роль | Зона |
|---|---|
| `backend-lead` | API, JWT/RBAC, заказы, CI, Docker |
| `backend-db` | схема БД, миграции, VIEW, триггеры, индексы |
| `frontend-store` | витрина, каталог, корзина, checkout |
| `frontend-cabinet` | UI-кит, кабинет, кастомные заявки, админка |

## AI SDLC

Проект использует Spec-Driven и агентную разработку:

- `AGENTS.md` — правила для агентов;
- `.opencode/skills/` — проектные скиллы;
- `docs/specs/` — спецификации до реализации;
- `docs/ai/sessions/` — журнал сессий;
- каждый участник коммитит свои файлы сам и может объяснить свой модуль.

## Лицензия

Учебный проект, без коммерческого использования.
