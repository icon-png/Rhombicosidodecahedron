# ADR 0001. Выбор стека

Статус: принято
Дата: 2026-12-06

## Контекст

Учебный командный проект: интернет-магазин коллекционных и кастомных 3D-печатных фигурок.
Защита одновременно по «Разработке на JavaScript» и «Базам данных». Команда из 4 человек,
уровень участников разный. Нужны быстрый старт, понятная структура и артефакты для отчёта.

## Решение

- **Backend:** Python 3.12+, FastAPI, SQLAlchemy 2.0 (async), Alembic, Pydantic v2.
- **Frontend:** React 18+, TypeScript strict, Vite, Tailwind CSS, React Router, TanStack Query.
- **DB:** PostgreSQL 16.
- **Tests:** Pytest + pytest-asyncio + httpx; Vitest + Testing Library.
- **Lint/format:** Ruff (backend), ESLint + Prettier (frontend).
- **Infra:** Docker + Docker Compose; CI — GitHub Actions.
- **Auth:** JWT + RBAC (`customer`, `manager`, `admin`).

## Почему

- FastAPI + Pydantic дают быстрый REST API и автодокументацию OpenAPI.
- SQLAlchemy 2.0 async + Alembic закрывают требования по ORM и миграциям.
- PostgreSQL умеет VIEW, триггеры, `pg_trgm`, `SELECT ... FOR UPDATE` — всё нужно по курсу БД.
- React + TypeScript + TanStack Query — привычный стек для SPA-витрины.
- Docker Compose позволяет запустить стек одной командой и упрощает проверку.
- GitHub Actions бесплатен для публичных репозиториев и закрывает требование CI.

## Последствия

- Нужно аккуратно работать с async SQLAlchemy и Alembic (sync-движок для миграций).
- Два языка в проекте: Python и TypeScript; нужны чёткие границы API.
- Локальное хранение файлов упрощает демо, но для продакшена понадобится S3-совместимое
  хранилище; абстракция `storage_service` позволит заменить реализацию.
- CD (реальный деплой) в рамках решения не обязателен; CI остаётся.
