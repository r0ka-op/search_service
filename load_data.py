"""
Скрипт для загрузки тестового csv файла в БД и в индекс эластика.

Запуск:
    python load_data.py path/to/data.csv

Ожидаемые колонки в csv: text, created_date, rubrics
(если в csv есть колонка id - она используется, если нет - id генерируется
как порядковый номер строки в файле)
rubrics - рубрики разделены запятой внутри одной ячейки, например: "спорт,новости"
(также понимает формат "['спорт', 'новости']", если csv выгружен из pandas)
"""
import asyncio
import ast
import csv
import sys
from datetime import datetime

from app.database import async_session, engine, Base
from app.models import Document
from app import es


def parse_rubrics(raw: str):
    raw = (raw or "").strip()
    if not raw:
        return []
    # иногда rubrics выгружены как строка-список питона, типа "['спорт', 'политика']"
    if raw.startswith("[") and raw.endswith("]"):
        try:
            parsed = ast.literal_eval(raw)
            return [str(r).strip() for r in parsed if str(r).strip()]
        except (ValueError, SyntaxError):
            pass
    return [r.strip() for r in raw.split(",") if r.strip()]


def parse_date(raw: str) -> datetime:
    raw = raw.strip()
    try:
        return datetime.fromisoformat(raw)
    except ValueError:
        pass
    # на случай если дата не в iso формате, пробуем самые частые варианты
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%d.%m.%Y %H:%M:%S", "%d.%m.%Y"):
        try:
            return datetime.strptime(raw, fmt)
        except ValueError:
            continue
    raise ValueError(f"Не получилось распарсить дату: {raw!r}")


async def load(csv_path: str):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await es.create_index_if_not_exists()

    async with async_session() as session:
        with open(csv_path, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            count = 0
            for i, row in enumerate(reader, start=1):
                rubrics = parse_rubrics(row.get("rubrics"))

                created_date = parse_date(row["created_date"])

                # в csv нет своего id, поэтому генерируем порядковый номер сами
                doc_id = int(row["id"]) if row.get("id") else i

                doc = Document(
                    id=doc_id,
                    rubrics=rubrics,
                    text=row["text"],
                    created_date=created_date,
                )
                session.add(doc)
                await es.index_document(doc.id, doc.text)
                count += 1

            await session.commit()
            print(f"Загружено документов: {count}")

    await es.es_client.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Использование: python load_data.py path/to/data.csv")
        sys.exit(1)

    asyncio.run(load(sys.argv[1]))
