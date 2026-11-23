from typing import Dict
from sqlalchemy import Column, Integer,ForeignKey,String,Boolean,DateTime
from sqlalchemy.orm import relationship
from models.base import Base
from sqlalchemy.types import Enum as SAEnum
from enum import Enum
from datetime import datetime
from sqlalchemy.types import JSON

class Topics(Base):
    __tablename__="topics"
    topic_id=Column(Integer, primary_key=True, autoincrement=True, index=True)

    document_id = Column(
        Integer,
        ForeignKey("doc_files.file_id",ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    topic_name=Column(String(255), nullable=False)
    keywords = Column(JSON, nullable=False)

    chunk_ids = Column(JSON, nullable=False)

    chunk_count = Column(Integer, nullable=False)
    
    created_at=Column(
        DateTime,
        default=datetime.utcnow
    )