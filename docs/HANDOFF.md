# Handoff: как забирать код и коммитить

Версия: 0.1 (Этап 1)

## 1. Главное правило

Код пишется ИИ по этапам, но **каждый участник коммитит свои файлы сам**, под своим
GitHub-аккаунтом. Нельзя:

- коммитить от имени другого участника;
- использовать чужие токены, пароли или SSH-ключи;
- добавлять в репозиторий секреты.

Это нужно для честной истории вклада, защиты проекта и безопасности.

## 2. Подготовка участника

```bash
git config user.name "Имя Фамилия"
git config user.email "github-email@example.com"
```

Репозиторий должен быть публичным, все 4 участника добавлены как collaborators.

## 3. Цикл работы с этапом

1. Получить handoff от ИИ: список файлов, команды, критерии приёмки.
2. Обновить `develop`:
   ```bash
   git switch develop
   git pull origin develop
   ```
3. Создать ветку:
   ```bash
   git switch -c feature/BE-02-jwt-rbac
   ```
4. Добавить **только свои** файлы:
   ```bash
   git add backend/app/core/security.py
   git add backend/app/api/v1/endpoints/auth.py
   ```
5. Проверить, что не добавлено лишнее:
   ```bash
   git status
   git diff --cached
   ```
6. Запустить проверки (пример для backend):
   ```bash
   cd backend
   ruff check .
   pytest
   ```
   Для frontend:
   ```bash
   cd frontend
   npm run lint
   npm run typecheck
   npm run test -- --run
   npm run build
   ```
7. Сделать осмысленный коммит:
   ```bash
   git commit -m "feat(auth): add JWT login and RBAC dependencies"
   ```
8. Отправить ветку и открыть PR:
   ```bash
   git push -u origin feature/BE-02-jwt-rbac
   ```
9. Пройти ревью, исправить замечания, дождаться зелёного CI.
10. Смержить PR в `develop` (через squash или merge — по правилам репозитория).

## 4. Что входит в handoff этапа

- ID задач и владельцы.
- Точный список файлов.
- Команды запуска.
- Критерии приёмки.
- Демо-сценарий.
- 5 вопросов для защиты по модулю.

Шаблон:

```markdown
## Этап N

### Задача <ID> — <название>
Владелец: ...
Файлы:
- ...

Проверка:
- ...

Демо:
- ...

Вопросы на защите:
1. ...
```

## 5. Карта этапов

| Этап | Что выдаётся | Кто забирает |
|---|---|---|
| 1 | docs, структура, CI, AGENTS, skills | все |
| 2 | модели, миграции, сиды, FastAPI/React каркасы, JWT | backend-db, backend-lead, frontend-cabinet |
| 3 | каталог, поиск, фильтры, карточка, корзина, админка товаров | frontend-store, backend-lead, backend-db |
| 4 | checkout, статусы, кастомные заявки, файлы, отзывы | backend-lead, frontend-store, frontend-cabinet |
| 5 | тесты, EXPLAIN, безопасность | все |
| 6 | README, отчёт по БД, статистика, защита | все |

## 6. Этап 1 — карта файлов

| Файл | Владелец | Что делать |
|---|---|---|
| `docs/GLOSSARY.md` | все | прочитать, поправить термины |
| `docs/ERD.md`, `docs/schema.dbml` | backend-db | проверить схему, открыть в dbdiagram.io |
| `docs/db/dictionary.md` | backend-db | дополнить на Этапе 2 |
| `docs/TEAM_TASKS.md`, `docs/HANDOFF.md` | backend-lead | сверить задачи |
| `docs/adr/**` | backend-lead | проверить решения |
| `docs/specs/000-template.md` | все | использовать для фич |
| `docs/ai/**` | все | дописывать свои AI-сессии |
| `docs/mockups/**` | frontend-cabinet, frontend-store | макеты и маршруты |
| `AGENTS.md` | backend-lead | проверить команды и правила |
| `.opencode/skills/**` | backend-lead | не удалять, дополнять |
| `.github/**` | backend-lead | включить CI после создания репо |
| `README.md`, `.gitignore`, `.editorconfig`, `.env.example` | backend-lead | проверить |

## 7. Демо и защита

На защите каждый участник показывает свой срез и отвечает на вопросы. Минимум:

- что делает модуль;
- какие таблицы/эндпоинты/экраны он затрагивает;
- какое решение было спорным и почему;
- как проверить работу;
- какой вклад внёс лично.

`docs/defense/<name>.md` заполняется к Этапу 6. Если участник не может объяснить
AI-сгенерированный код — это риск для команды; владелец обязан разобраться и
сделать хотя бы небольшое осмысленное изменение.

## 8. Этап 2 — карта файлов

| Зона | Файлы | Владелец |
|---|---|---|
| Модели и миграции | `backend/app/db/models/**`, `backend/alembic/**` | backend-db |
| Сиды | `backend/scripts/seed.py` | backend-db |
| Конфиг/секьюрити | `backend/app/core/**` | backend-lead |
| Auth/RBAC | `backend/app/api/**`, `backend/app/schemas/**`, `backend/app/services/**` | backend-lead |
| Backend entrypoint | `backend/app/main.py`, `backend/pyproject.toml` | backend-lead |
| Docker/CI | `compose.yaml`, `backend/Dockerfile`, `frontend/Dockerfile`, `.github/**` | backend-lead |
| UI-каркас | `frontend/src/app/**`, `frontend/src/components/**`, `frontend/src/features/auth/**`, `frontend/src/pages/{Login,Register,Cabinet,Admin,NotFound}*.tsx` | frontend-cabinet |
| Витрина-заглушка | `frontend/src/pages/{Home,Catalog,Cart}Page.tsx`, `frontend/src/lib/format.ts` | frontend-store |

Проверка Этапа 2:

```bash
cd backend
ruff check .
pytest

cd ../frontend
npm run lint
npm run typecheck
npm run test -- --run
npm run build
```

Демо:

1. `docker compose up --build`.
2. Открыть `http://localhost:8080`.
3. Войти как `admin@example.com` / `Admin12345!`.
4. Открыть `/admin` — проверить RBAC.
5. Войти как `customer@example.com` и убедиться, что `/admin` недоступен.
