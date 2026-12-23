# FastAPI + ORM (SQLAlchemy + Alembic + PostgreSQL)

Практическая работа «Разработка API на Python с FastAPI и SQLAlchemy».
**Пакетный менеджер: `uv`** (вместо Poetry из методических указаний).

## Структура проекта

```
fastapi_orm/
├── pyproject.toml              # зависимости, управляемые uv
├── uv.lock
├── alembic.ini                 # строка подключения к PostgreSQL
├── alembic/
│   ├── env.py                  # target_metadata = Base.metadata
│   └── versions/               # миграции (сгенерированы autogenerate)
├── config.py                   # DBSettings, get_session(), get_db()
├── models.py                   # ORM-модели Role и User
├── response_models.py          # Pydantic-схемы UserResponse / UserCreate
├── api.py                      # FastAPI-приложение и 4 эндпоинта
├── main.py                     # точка входа (uvicorn, порт 8000)
└── seed.py                     # заполнение трёх ролей
```

## База данных PostgreSQL

- Сервер: `localhost:5432`
- База: `fastapi_orm`
- Пользователь: `orm_user`, пароль: `orm123`
- Строка подключения: `postgresql+psycopg2://orm_user:orm123@localhost:5432/fastapi_orm`

Её можно переопределить через переменную окружения `DATABASE_URL` или файл `.env` (см. `.env.example`).

## Установка и запуск (uv)

```powershell
pip install uv
uv init fastapi_orm
cd fastapi_orm
uv add fastapi uvicorn sqlalchemy psycopg2-binary alembic pydantic-settings pydantic
uv run alembic revision --autogenerate -m "create roles and users"
uv run alembic upgrade head
uv run python seed.py
uv run python main.py
```

Swagger: **http://127.0.0.1:8000/docs**, ReDoc: **http://127.0.0.1:8000/redoc**

> В методичке указан `psycopg2`, но для Python 3.12 на Windows используется
> `psycopg2-binary` (не требует сборки из исходников). Остальные шаги те же,
> только вместо `poetry add` / `poetry shell` применяются `uv add` / `uv run`.

## Методы API

| Метод | Endpoint | Параметры | Описание |
|---|---|---|---|
| GET | `/users/{user_id}` | path `user_id` | Получить пользователя вместе с ролью (`UserResponse`) |
| POST | `/users` | query `name`, `role` | Добавить пользователя; роль ищется по названию (`UserCreate`), 201 |
| PUT | `/users/{user_id}` | path `user_id`, query `name?`, `role?` | Обновить имя и/или роль (`UserResponse`) |
| DELETE | `/users/{user_id}` | path `user_id` | Удалить пользователя по id |

Роли в справочнике: `пользователь`, `админ`, `помощник`.

Примеры для Swagger (**Try it out → Execute**):
- `POST /users?name=Иван&role=админ`
- `PUT /users/1?name=Иван Петров&role=помощник`
- `GET /users/1`
- `DELETE /users/1`

## Отличия от методички (для защиты)
- `uv` вместо `poetry`: `uv init`, `uv add`, `uv run` — зависимости фиксируются в `uv.lock`.
- Сессия открывается через зависимость `get_db()` с `try/finally`, чтобы не было утечек соединений.
- При отсутствии пользователя или несуществующей роли возвращается `404` / `400` вместо `null` / падения.
- `seed.py` один раз заполняет справочник ролей (3 роли из п. 5 методички).
