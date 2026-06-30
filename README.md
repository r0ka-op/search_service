# Поисковик по документам

Тестовое задание. Поиск по тексту документов через FastAPI + Postgres + Elasticsearch.

## Стек

- FastAPI (async)
- PostgreSQL (через SQLAlchemy + asyncpg)
- Elasticsearch 8
- Docker / docker-compose

## Структура БД

Таблица `documents`:
- id
- rubrics (массив строк)
- text
- created_date

## Структура индекса

Индекс `documents`:
- id
- text

## Как запустить

Перед первым запуском скопируй `.env.example` в `.env` (там логин/пароль от базы и адреса сервисов):

```bash
cp .env.example .env
```

Дальше поднимаем всё через докер:

```bash
docker-compose up --build
```

Когда все три контейнера поднялись - сервис на `http://localhost:8000`.
Swagger - `http://localhost:8000/docs`.

Если порт 5432 у тебя уже занят (например стоит свой постгрес) - либо останови его,
либо поменяй порт в `docker-compose.yml` и в `.env`.

## Локальное окружение

Если нужно запускать скрипты или тесты не из докера (загрузка csv, `pytest`), понадобится
локальное окружение с зависимостями. Нужен Python 3.11+.

```bash
# создаём виртуальное окружение
python -m venv .venv

# активируем
#   Linux / macOS:
source .venv/bin/activate
#   Windows (PowerShell):
.venv\Scripts\Activate.ps1

# ставим зависимости
pip install -r requirements.txt
```

Сам сервис (`app`) при этом удобнее держать в докере, а из локального окружения
дёргать `load_data.py` и тесты. Учтите, что в `.env` для локального запуска адреса
должны указывать на `localhost`, а не на имена контейнеров.

## Загрузка данных из csv

```bash
python load_data.py posts.csv
```

Колонки в csv: `text`, `created_date`, `rubrics`. Если в csv нет колонки `id` - id
генерируется сам, по порядку строк.

Скрипт читает настройки из `.env` (DATABASE_URL и ES_URL), так что если запускаешь
его не из докера, а просто локально - проверь что в `.env` указан правильный адрес
(`localhost`, а не `postgres`/`elasticsearch` как для контейнеров).

## Эндпоинты


### GET /search?q=текст запроса

Ищет по полю `text` в эластике, забирает первые 20 совпадений, достает их из базы и
отдает отсортированными по `created_date` (сначала самые новые).

Пример:
```
GET /search?q=центральный замок
```

### POST /documents

Добавляет документ в базу и в индекс. Сделано в первую очередь для удобства тестирования
(чтобы не лазить руками в базу), но в целом штатная ручка.

### DELETE /documents/{id}

Удаляет документ из базы и из индекса по id. Если документа нет - вернет 404.

Полная openapi спецификация лежит в `docs.json`, ее же можно посмотреть в Swagger UI
по адресу `/docs`.


## Тесты

Сервис должен быть запущен (`docker-compose up`), тесты дергают его по http:

```bash
pip install -r requirements.txt
pytest tests/
```
