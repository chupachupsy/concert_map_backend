# concert_map_backend

## Создание группы и вступление

Операции используют PostgreSQL из `DATABASE_URL`. Концерт должен уже находиться
в таблице `events`: `event_id` — внутренний ID, не `kudago_id`.
Нужна актуальная схема БД (`alembic upgrade head`). Новые миграции для этих
эндпоинтов не требуются.

### POST /api/db/groups/

Создаёт группу по заданным параметрам и заявку первого участника.

```json
{
  "event_id": 2,
  "departure_city": "Минск",
  "shared_accommodation": true,
  "average_age": "20–30",
  "max_people_count": 5,
  "user": {
    "id": 123456789,
    "nickname": "nikita",
    "telegram_url": "https://t.me/nikita",
    "city": "Минск"
  }
}
```

Обязательны `event_id`, `user.id` и непустой `user.nickname`.
`shared_accommodation` по умолчанию `false`, остальные параметры группы —
`null`. Можно также передать `telegram_invite_url`. Параметры сохраняются в
новую группу; поиск подходящего концерта или существующей группы не выполняется.
`max_people_count` — положительное число с учётом создателя; `null` означает
отсутствие лимита. `current_people_count` вычисляет сервер.

### POST /api/db/groups/{group_id}/applications

```json
{
  "user": {
    "id": 987654321,
    "nickname": "anna",
    "city": "Минск"
  }
}
```

Создаёт заявку в существующую группу. Концерт определяется по группе.
В обоих запросах пользователь создаётся только при отсутствии `users.id`;
данные существующего пользователя не перезаписываются.

Оба эндпоинта возвращают `201` и объект с полными данными `group` и
`application` (`id`, `event_id`, `user_id`, `group_id`). Все изменения
сохраняются одной транзакцией. Ошибка откатывает создание пользователя,
группы, заявки и изменение счётчика участников.

- `404` — концерт или группа не найдены.
- `409` — группа заполнена или у пользователя уже есть заявка на этот концерт
  (в том числе в другую группу, согласно ограничению БД).
- `422` — некорректное тело запроса или ID.

Примеры для HTTP-клиента: `tests/endpoints.http`. Swagger UI: `/docs`.

## Тесты

```sh
python -m pip install -r requirements.txt
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/concerts \
TEST_DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/concerts_test \
python -m pytest -q
```

Интеграционные тесты создают и удаляют отдельную случайную схему в тестовой
PostgreSQL-базе; пользователю БД нужны права на создание схем. Без
`TEST_DATABASE_URL` эти тесты пропускаются. Проверяются сохранение связей,
повторное использование пользователя, откат транзакций, лимит мест и
параллельные запросы.
