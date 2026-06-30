from typing import List

from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Document


async def get_documents_by_ids(db: AsyncSession, ids: List[int]):
    if not ids:
        return []
    stmt = select(Document).where(Document.id.in_(ids)).order_by(Document.created_date.desc())
    result = await db.execute(stmt)
    return result.scalars().all()


async def get_document_by_id(db: AsyncSession, doc_id: int):
    stmt = select(Document).where(Document.id == doc_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_document(db: AsyncSession, doc: Document):
    db.add(doc)
    await db.commit()
    await db.refresh(doc)
    return doc


async def delete_document(db: AsyncSession, doc_id: int):
    stmt = delete(Document).where(Document.id == doc_id)
    await db.execute(stmt)
    await db.commit()
