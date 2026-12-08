# Инфраструктура

- `uploads/` — локальный volume для файлов кастомных заявок и изображений.
- `nginx/` — конфигурация reverse proxy для Docker Compose.
- `postgres/init/` — init-скрипты Postgres (расширения, роли).

Секреты и реальные значения — только в `.env`, который не коммитится.
В репозитории лежит `.env.example` с заглушками.

На Этапе 2 здесь появится `compose.yaml` в корне проекта и Dockerfile-ы backend/frontend.
