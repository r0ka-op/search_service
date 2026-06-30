from sqlalchemy import Column, Integer, Text, DateTime
from sqlalchemy.dialects.postgresql import ARRAY

from app.database import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    rubrics = Column(ARRAY(Text), nullable=True)
    text = Column(Text, nullable=False)
    created_date = Column(DateTime, nullable=False)
