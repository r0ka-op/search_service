from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class DocumentBase(BaseModel):
    rubrics: Optional[List[str]] = None
    text: str
    created_date: datetime


class DocumentCreate(DocumentBase):
    id: int


class DocumentOut(DocumentBase):
    id: int

    class Config:
        orm_mode = True


class SearchResponse(BaseModel):
    count: int
    items: List[DocumentOut]


class DeleteResponse(BaseModel):
    status: str
    deleted_id: int
