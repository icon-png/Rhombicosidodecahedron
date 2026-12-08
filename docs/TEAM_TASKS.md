# Команда и задачи

Версия: 0.1 (Этап 1)
Методология: Spec-Driven + вертикальные срезы + TDD для критичной логики.
Git: `main` (стабильная) + `develop` (интеграция) + `feature/*`.

## 1. Роли

| Роль | Участник | Зона ответственности |
|---|---|---|
| `backend-lead` | TBD | FastAPI, JWT/RBAC, заказы, платежи, CI, Docker, безопасность |
| `backend-db` | TBD | Схема БД, Alembic, ORM-модели, VIEW, триггеры, индексы, сиды, EXPLAIN |
| `frontend-store` | TBD | Витрина, каталог, поиск, фильтры, карточка, корзина, избранное, checkout |
| `frontend-cabinet` | TBD | UI-система, макеты, личный кабинет, кастомные заявки, админка, интерфейс менеджера |

Все участники: тесты к своему коду, документация к своему модулю, ревью PR друг друга.

## 2. Карта владения файлами

| Зона | Владелец |
|---|---|
| `backend/app/core/**`, `backend/app/api/v1/endpoints/{auth,users,orders,payments}.py`, `backend/app/services/{auth_service,order_service,payment_service}.py`, `compose.yaml`, `.github/**`, `infra/**` | backend-lead |
| `backend/app/db/**`, `backend/alembic/**`, `backend/scripts/**`, `docs/ERD.md`, `docs/schema.dbml`, `docs/db/**` | backend-db |
| `frontend/src/features/{catalog,product,cart,favorites,checkout}/**`, `frontend/src/pages/{Home,Catalog,Product,Cart,Favorites,Checkout}.tsx`, `frontend/src/api/endpoints/{catalog,cart,favorites,orders}.ts` | frontend-store |
| `frontend/src/components/{ui,layout}/**`, `frontend/src/app/**`, `frontend/src/features/{auth,cabinet,custom-orders,admin,manager}/**`, `frontend/src/pages/{Login,Register,Cabinet,CustomOrder,Admin*,Manager*}.tsx`, `frontend/src/api/{client.ts,queryKeys.ts}`, `frontend/src/types/**`, `docs/mockups/**` | frontend-cabinet |

Общие файлы (`backend/app/schemas/**`, `backend/app/api/deps.py`, `frontend/src/api/endpoints/auth.ts`)
закрепляются за `backend-lead` и `frontend-cabinet` соответственно; изменения в них —
через PR с ревью владельца.

## 3. Этапы и задачи

### Этап 1 — подготовка

| ID | Задача | Владелец | Результат |
|---|---|---|---|
| `DOC-01` | Глоссарий и решения по бизнес-логике | все | `docs/GLOSSARY.md` |
| `DB-01` | ER-диаграмма и DBML | backend-db | `docs/ERD.md`, `docs/schema.dbml` |
| `DOC-02` | Словарь таблиц | backend-db | `docs/db/dictionary.md` |
| `TEAM-01` | Задачи, handoff, карта вклада | backend-lead | `docs/TEAM_TASKS.md`, `docs/HANDOFF.md` |
| `AI-01` | AGENTS.md, skills, журнал AI-сессий | backend-lead + все | `AGENTS.md`, `.opencode/skills/`, `docs/ai/` |
| `FE-01` | Макеты и UI-кит | frontend-cabinet | `docs/mockups/` |
| `FE-02` | Карта маршрутов и экранов витрины | frontend-store | `docs/mockups/wireframes.md` |
| `CI-01` | Каркас CI (lint/test/build) | backend-lead | `.github/workflows/ci.yml` |

### Этап 2 — БД и каркасы

| ID | Задача | Владелец | Результат |
|---|---|---|---|
| `DB-02` | SQLAlchemy-модели | backend-db | `backend/app/db/models/**` |
| `DB-03` | Alembic + первая миграция | backend-db | `backend/alembic/versions/**` |
| `DB-04` | Сиды и демо-данные | backend-db | `backend/scripts/seed.py` |
| `BE-01` | Каркас FastAPI, конфиг, `/health` | backend-lead | `backend/app/main.py`, `core/` |
| `BE-02` | JWT + RBAC | backend-lead | `core/security.py`, `api/v1/endpoints/auth.py` |
| `FE-03` | Каркас React, роутер, провайдеры | frontend-cabinet | `frontend/src/app/**` |
| `FE-04` | Дизайн-система и layout | frontend-cabinet | `frontend/src/components/{ui,layout}/**` |
| `FE-05` | Каркас каталога и API-клиент | frontend-store | `features/catalog/**`, `api/client.ts` |

### Этап 3 — каталог и корзина

| ID | Задача | Владелец |
|---|---|---|
| `DB-05` | VIEW витрины и аналитики, индексы | backend-db |
| `BE-03` | API каталога, фильтры, поиск | backend-lead |
| `BE-04` | API корзины и избранного | backend-lead |
| `FE-06` | Каталог, поиск, фильтры | frontend-store |
| `FE-07` | Карточка товара, корзина, избранное | frontend-store |
| `FE-08` | Админка товаров и вариантов | frontend-cabinet |

Статус на 2026-12-08: `DB-05`, `BE-03`, `BE-04`, `FE-06`, `FE-07`, `FE-08`
выполнены. Этап 3 закрыт, кроме загрузки изображений товара.

### Этап 4 — заказы, кастом, отзывы

| ID | Задача | Владелец |
|---|---|---|
| `DB-06` | Триггеры истории статусов и рейтинга | backend-db |
| `BE-05` | Checkout в транзакции, mock-оплата | backend-lead |
| `BE-06` | Кастомные заявки и загрузка файлов | backend-lead |
| `FE-09` | Checkout и статусы заказа | frontend-store |
| `FE-10` | Кабинет, кастомные заявки, загрузка файлов | frontend-cabinet |
| `FE-11` | Интерфейс менеджера: заказы, заявки, отзывы | frontend-cabinet |
| `BE-07` | API отзывов | backend-lead |

### Этап 5 — качество и оптимизация

| ID | Задача | Владелец |
|---|---|---|
| `QA-01` | Pytest: unit/integration/e2e | backend-lead + backend-db |
| `QA-02` | Тесты фронтенда | frontend-store + frontend-cabinet |
| `DB-07` | `EXPLAIN ANALYZE`, оптимизация | backend-db |
| `SEC-01` | Аудит безопасности | backend-lead |
| `CI-02` | Финальная настройка CI | backend-lead |

### Этап 6 — документация и защита

| ID | Задача | Владелец |
|---|---|---|
| `DOC-03` | README, обоснование стека | backend-lead |
| `DOC-04` | Отчёт по БД, SQL, словарь | backend-db |
| `DOC-05` | Статистика вклада GitHub | backend-lead |
| `DEF-01` | Презентация и демо | все |
| `DEF-02` | Ответы по своим модулям | каждый |

## 4. Definition of Done

Задача считается выполненной, если:

- [ ] код соответствует стеку и структуре;
- [ ] `ruff check` и `pytest` проходят (backend);
- [ ] `eslint`, `tsc --noEmit`, `npm run build` проходят (frontend);
- [ ] есть тесты на новую логику;
- [ ] обновлены docs/спецификация;
- [ ] PR прошёл ревью хотя бы одного участника;
- [ ] CI зелёный;
- [ ] автор может объяснить код на защите.

## 5. Правила веток и PR

- Ветка: `feature/<TASK-ID>-<short-slug>`, например `feature/BE-02-jwt-rbac`.
- Коммиты: Conventional Commits (`feat`, `fix`, `docs`, `test`, `refactor`, `chore`).
- PR: один task ID, описание, скриншоты для UI, список проверок.
- Ревью-пары: `backend-lead ↔ backend-db`, `frontend-store ↔ frontend-cabinet`.
- Сквозные фичи (заказ, кастом) ревьюят по одному человеку с backend и frontend.
- Прямые пуши в `main`/`develop` запрещены после включения branch protection.

## 6. Распределение вклада

Код пишется ИИ по этапам, но **каждый участник сам коммитит свои файлы** под своим
GitHub-аккаунтом. Нельзя коммитить чужие файлы от имени другого человека и нельзя
передавать токены/пароли. Подробный процесс — в `docs/HANDOFF.md`.

Ориентир по вкладу:

- не менее 1 PR в неделю с каждого участника;
- не менее 1 ревью в неделю с каждого участника;
- каждый этап — минимум один тест или документ от каждого владельца;
- в конце — `docs/defense/<name>.md` с ответами по своим модулям.
