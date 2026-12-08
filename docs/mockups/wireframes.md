# Карта экранов и пользовательские потоки

Версия: 0.1 (Этап 1)

## 1. Навигация витрины

```mermaid
flowchart TD
    Home[Главная] --> Catalog[Каталог]
    Catalog --> Product[Карточка товара]
    Product --> Cart[Корзина]
    Product --> Favorites[Избранное]
    Cart --> Checkout[Оформление заказа]
    Checkout --> Pay[Mock-оплата]
    Pay --> Orders[Мои заказы]
    Home --> Login[Вход]
    Login --> Cabinet[Личный кабинет]
    Cabinet --> Orders
    Cabinet --> Custom[Кастомные заявки]
    Cabinet --> Reviews[Мои отзывы]
```

## 2. Каталог и фильтры

```mermaid
flowchart LR
    Catalog[Каталог] --> Filters[Фильтры]
    Filters --> Universe[Вселенная]
    Filters --> Category[Категория]
    Filters --> Material[Материал]
    Filters --> Size[Размер]
    Filters --> Price[Цена]
    Filters --> InStock[В наличии]
    Filters --> Rating[Рейтинг]
    Filters --> Tags[Теги]
    Catalog --> Search[Поиск]
    Catalog --> Sort[Сортировка]
    Catalog --> Grid[Сетка товаров]
```

## 3. Checkout

```mermaid
flowchart TD
    Cart[Корзина] --> CheckStock{Остаток есть?}
    CheckStock -- нет --> OutOfStock[Показать 409 и обновить корзину]
    CheckStock -- да --> Address[Адрес и получение]
    Address --> Confirm[Подтверждение]
    Confirm --> CreateOrder[Создать заказ в транзакции]
    CreateOrder --> Payment[Mock-оплата]
    Payment --> Paid[Статус paid]
    Paid --> History[История статусов]
```

## 4. Кастомная заявка

```mermaid
flowchart TD
    New[Новая заявка] --> Upload[Загрузка STL/OBJ/изображений]
    Upload --> Quote[Менеджер выставляет цену]
    Quote --> Approve{Клиент согласен?}
    Approve -- нет --> Cancel[Отмена]
    Approve -- да --> Order[Создать заказ is_custom]
    Order --> Pay[Mock-оплата]
    Pay --> Production[in_production]
    Production --> Completed[completed]
```

## 5. Роли и экраны

| Экран | Гость | customer | manager | admin |
|---|---|---|---|---|
| Витрина | да | да | да | да |
| Карточка товара | да | да | да | да |
| Корзина | нет | да | да | да |
| Checkout | нет | да | да | да |
| Кабинет | нет | да | да | да |
| Кастомная заявка | нет | да | да | да |
| Менеджерские экраны | нет | нет | да | да |
| Админские экраны | нет | нет | нет | да |

## 6. Компоненты UI-кита

- `Button` (primary, secondary, ghost, danger).
- `Input`, `Textarea`, `Select`, `Checkbox`, `Radio`.
- `Card`, `ProductCard`, `VariantSelector`.
- `Badge` для статусов заказа и заявки.
- `Modal`, `Drawer`, `Toast`.
- `Table`, `Pagination`, `EmptyState`, `Skeleton`, `ErrorState`.
- `UploadDropzone` для `.stl/.obj/images`.
- `Price`, `RatingStars`, `QuantityStepper`.
