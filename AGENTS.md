# AGENTS.md — правила проекта «Ромбоикосододекаэдр»

## 1. Что это за проект

Интернет-магазин коллекционных и кастомных 3D-печатных фигурок.
Учебный проект по двум дисциплинам: «Разработка на JavaScript» и «Базы данных».
Команда: 4 человека. Методология: Spec-Driven + вертикальные срезы + TDD для критичной логики.

## 2. Стек (строго)

- Backend: Python 3.12+, FastAPI, SQLAlchemy 2.0 async, Alembic, Pydantic v2, Pytest, Ruff.
- Frontend: React 18+, TypeScript strict, Vite, Tailwind CSS, React Router, TanStack Query, ESLint.
- DB: PostgreSQL 16.
- Infra: Docker + Docker Compose.
- CI: GitHub Actions. CD в рамках проекта не настраивается.
- Секреты: только `.env`, который не коммитится.

## 3. Структура

```text
backend/    FastAPI, SQLAlchemy, Alembic, tests
frontend/   React SPA
docs/       GLOSSARY, ERD, DBML, ADR, specs, AI-журнал, макеты, защита
infra/      nginx, postgres init, uploads
.github/    CI, PR-шаблон, CODEOWNERS
```

## 4. Команды

Появятся на Этапе 2. Целевые команды:

```bash
# весь стек
docker compose up --build

# backend
cd backend
powershell -ExecutionPolicy Bypass -File scripts/dev_db.ps1
alembic upgrade head
python -m scripts.seed
python run.py
ruff check .
ruff format --check .
pytest

# frontend
cd frontend
npm run lint
npm run typecheck
npm run test -- --run
npm run build
```

## 5. Правила работы

1. Сначала изучай проект и документы, потом предлагай изменения.
2. Не меняй секреты, `.env`, ключи и файлы вне проекта.
3. Не коммить и не пушить без явной просьбы.
4. Не коммить от имени других участников и не использовать чужие токены.
5. Критичная логика (auth, checkout, списание остатков, фильтры) — через тесты.
6. Каждая существенная фича — через `docs/specs/`.
7. Каждое архитектурное решение — через `docs/adr/`.
8. Обновляй документацию вместе с кодом.
9. Перед PR: линтеры и тесты должны проходить.
10. В конце работы: список изменённых файлов, что изменилось, как проверить.

## 6. Git

- Ветки: `main`, `develop`, `feature/<TASK-ID>-<slug>`.
- Коммиты: Conventional Commits (`feat`, `fix`, `docs`, `test`, `refactor`, `chore`).
- PR: один task ID, описание, проверки, скриншоты для UI.
- Ревью-пары: `backend-lead ↔ backend-db`, `frontend-store ↔ frontend-cabinet`.
- Прямые пуши в `main`/`develop` запрещены после branch protection.

## 7. Зоны ответственности

| Зона | Владелец |
|---|---|
| Backend core/auth/orders/payments, CI, Docker | backend-lead |
| DB schema/migrations/views/triggers/indexes/seeds | backend-db |
| Storefront/catalog/cart/favorites/checkout | frontend-store |
| UI kit/cabinet/custom orders/admin/manager | frontend-cabinet |

Полная карта — `docs/TEAM_TASKS.md`.

## 8. AI SDLC

- `docs/ai/` — журнал сессий; после значимой сессии добавляй запись.
- `.opencode/skills/` — проектные и сторонние скиллы.
- ИИ не коммитит за участников: каждый коммитит свои файлы сам.
- Не оставляй код, который владелец не может объяснить.
- Не вставляй в промпты секреты и персональные данные.

## 9. Definition of Done

- [ ] код соответствует стеку и структуре;
- [ ] тесты добавлены и проходят;
- [ ] линтеры/типы/сборка проходят;
- [ ] docs/спецификация обновлены;
- [ ] PR прошёл ревью;
- [ ] CI зелёный;
- [ ] автор может объяснить код.

## 10. Ссылки

- `docs/GLOSSARY.md` — термины и бизнес-правила.
- `docs/ERD.md` — схема БД.
- `docs/TEAM_TASKS.md` — задачи.
- `docs/HANDOFF.md` — процесс раздачи кода.
- `docs/ai/README.md` — AI SDLC.
