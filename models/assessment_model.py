from typing import Dict
from sqlalchemy import Column, Integer,ForeignKey,String,Boolean,DateTime,Text
from sqlalchemy.orm import relationship
from models.base import Base
from sqlalchemy.types import Enum as SAEnum
from enum import Enum
from datetime import datetime

class AssessmentType(str, Enum):
    MCQ = "mcq"
    SUBJECTIVE = "subjective"

class AssessmentStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class Assessment(Base):
    __tablename__ = "assessments"

    assessment_id = Column(Integer, primary_key=True, index=True)
    user_id= Column(Integer, ForeignKey('users.id', ondelete="CASCADE"), nullable=False, index=True)
    assessment_type = Column(SAEnum(AssessmentType), nullable=False)
    question_count = Column(Integer, nullable=False)
    status = Column(
        SAEnum(AssessmentStatus),
        nullable=False,
        default=AssessmentStatus.PENDING,
    )
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship(
        "User",
        back_populates="assessments"
    )
    assessment_documents = relationship(
    "AssessmentDocument",
    back_populates="assessment"
    )
    questions=relationship("Question",back_populates="assessment")



class AssessmentDocument(Base):
    __tablename__ = "assessment_documents"

    assessment_id = Column(
        Integer,
        ForeignKey("assessments.assessment_id"),
        primary_key=True
    )

    document_id = Column(
        Integer,
        ForeignKey("doc_files.file_id"),
        primary_key=True
    )
    document = relationship(
        "DocFile",
        back_populates="assessment_documents"
    )
    assessment = relationship(
    "Assessment",
    back_populates="assessment_documents"
    )
