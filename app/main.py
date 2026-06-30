from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db, engine, Base
from app import crud, es
from app.models import Document
from app.schemas import DocumentOut, DocumentCreate, SearchResponse, DeleteResponse

app = FastAPI(
    title="Document search service",
    description="Простой сервис поиска по текстам документов (БД + Elasticsearch)",
    version="1.0.0",
)


@app.on_event("startup")
async def startup():
    # создаем таблицы в БД, если их еще нет
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    # создаем индекс в эластике, если его еще нет
    await es.create_index_if_not_exists()


@app.get("/search", response_model=SearchResponse, summary="Поиск документов по тексту")
async def search_documents(q: str, db: AsyncSession = Depends(get_db)):
    """
    Принимает текстовый запрос q, ищет совпадения по полю text в индексе
    эластика, возвращает первые 20 документов из БД отсортированные
    по дате создания (по убыванию).
    """
    ids = await es.search_ids_by_text(q, size=20)
    documents = await crud.get_documents_by_ids(db, ids)
    return SearchResponse(count=len(documents), items=documents)


@app.post("/documents", response_model=DocumentOut, summary="Добавить документ (для загрузки тестовых данных)")
async def add_document(doc: DocumentCreate, db: AsyncSession = Depends(get_db)):
    existing = await crud.get_document_by_id(db, doc.id)
    if existing:
        raise HTTPException(status_code=400, detail="Документ с таким id уже существует")

    document = Document(
        id=doc.id,
        rubrics=doc.rubrics,
        text=doc.text,
        created_date=doc.created_date,
    )
    created = await crud.create_document(db, document)
    await es.index_document(created.id, created.text)
    return created


@app.delete("/documents/{doc_id}", response_model=DeleteResponse, summary="Удалить документ из БД и индекса по id")
async def remove_document(doc_id: int, db: AsyncSession = Depends(get_db)):
    existing = await crud.get_document_by_id(db, doc_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Документ не найден")

    await crud.delete_document(db, doc_id)
    await es.delete_document_from_index(doc_id)
    return {"status": "ok", "deleted_id": doc_id}
