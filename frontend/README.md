# Frontend

Каркас появится на Этапе 2.

Планируемая структура:

- `src/app/` — роутер и провайдеры.
- `src/pages/` — страницы.
- `src/features/` — вертикальные срезы: auth, catalog, product, cart, favorites,
  checkout, cabinet, custom-orders, admin, manager.
- `src/components/ui/` — дизайн-система.
- `src/components/layout/` — layout и навигация.
- `src/api/` — клиент, query keys, эндпоинты.
- `src/types/` — типы API и домена.
- `src/lib/` — утилиты.
- `src/styles/` — Tailwind и глобальные стили.

Правила:

- React 18+, TypeScript strict, Vite, Tailwind, React Router, TanStack Query.
- ESLint + Prettier.
- Компоненты не знают о fetch напрямую — только через `api/`.
- Состояния загрузки/ошибки/пустого списка обязательны.
- Русский UI, английские идентификаторы.
