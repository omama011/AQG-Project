from typing import Dict
from sqlalchemy import Column, Integer,ForeignKey,String,Boolean,DateTime,Text
from sqlalchemy.orm import relationship
from models.base import Base
from sqlalchemy.types import Enum as SAEnum
from enum import Enum
from datetime import datetime

class FileTypeEnum(str, Enum):
    PDF = "pdf"
    DOCX = "docx"
    DOC = "doc"
    # XLSX = ".xlsx"
    # XLS = ".xls"
    # CSV = ".csv"
    TXT = "txt"


class DocumentProcessingStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class DocFile(Base):
    __tablename__ = "doc_files"

    file_id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    user_id= Column(Integer, ForeignKey('users.id', ondelete="CASCADE"), nullable=False, index=True)
    original_filename = Column(String(255), nullable=False)
    stored_filename = Column(String(255), nullable=False) 
    file_extension = Column(SAEnum(FileTypeEnum, name="file_type_enum"), nullable=False)
    file_size = Column(Integer, nullable=False)  # Size in bytes
    file_path = Column(String(500), nullable=False)  
    is_processed = Column(
        Boolean,
        default=False
    )
    processing_status = Column(
        SAEnum(DocumentProcessingStatus, name="document_processing_status"),
        nullable=False,
        default=DocumentProcessingStatus.PENDING,
    )
    processing_error = Column(Text, nullable=True)

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    user = relationship(
        "User",
        back_populates="documents"
    )
    # assessment=relationship(
    #     "DocFile",
    #     back_populates="doc"
    # )
    assessment_documents = relationship(
    "AssessmentDocument",
    back_populates="document"
)
    
